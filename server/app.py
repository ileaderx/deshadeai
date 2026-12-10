"""DeShade AI server.

The endpoints are those of the original Keras server (``model/server.py``), so the
mobile app and the web app use the same API:

    POST /remove_shadow  image -> shadow-free image (same size as the input)
    POST /remove_bg      image [mode, color] -> image without its background (transparent PNG)
    POST /adjust_image   image, brightness, contrast (-100..100) -> adjusted image
    POST /apply_filter   image, filter -> filtered image
    GET  /api/health     models, limits and filter names

Every POST also accepts ``format`` (png, jpeg or webp). Errors are JSON ``{"error": ...}``.
The models are the lightweight DeShade networks run with ONNX Runtime (no GPU needed); when
the web build exists (``npm run build:web`` writes ``../dist``) it is served from ``/``.

Run:  python app.py [--host 0.0.0.0] [--port 5000]
"""

from __future__ import annotations

import argparse
import io
import logging
import os
import threading
import time
from pathlib import Path

import numpy as np
from flask import Flask, jsonify, request, send_file, send_from_directory
from PIL import Image, ImageOps, UnidentifiedImageError
from werkzeug.exceptions import HTTPException

from deshade import __version__
from deshade.inference import DeShade, composite, encode_image, load_image
from filters import FILTERS, adjust, apply_filter

HERE = Path(__file__).resolve().parent
log = logging.getLogger("deshade")

FORMATS = {"png": "image/png", "jpeg": "image/jpeg", "webp": "image/webp"}
# Average each prediction with the one for the mirrored photo (DESHADE_FLIP) and run background
# removal at 320x320 (DESHADE_MATTE_SIZE, a multiple of 32): both measured to be more accurate with
# the models in server/weights (README, "Models").
FLIP_DEFAULT = True
MATTE_SIZE_DEFAULT = 320
BACKGROUNDS = ("transparent", "color", "blur", "black")


class BadRequest(ValueError):
    """Invalid input: answered with 400 and the message."""


def _env_int(name: str, default: int) -> int:
    value = os.environ.get(name)
    return int(value) if value else default


def _env_flag(name: str, default: bool) -> bool:
    value = (os.environ.get(name) or "").strip().lower()
    return default if not value else value not in ("0", "false", "no", "off")


def create_app(
    engine: DeShade | None = None,
    web_dir: str | os.PathLike | None = None,
    max_upload_mb: int | None = None,
    max_pixels: int | None = None,
    cors_origins: str | None = None,
) -> Flask:
    """Build the application. Settings left as ``None`` come from the environment:
    DESHADE_WEIGHTS, DESHADE_THREADS, DESHADE_FLIP (FLIP_DEFAULT), DESHADE_MATTE_SIZE
    (MATTE_SIZE_DEFAULT), DESHADE_WEB_DIR, DESHADE_MAX_UPLOAD_MB (20), DESHADE_MAX_PIXELS
    (16000000), DESHADE_CONCURRENCY (1) and DESHADE_CORS_ORIGINS (*)."""
    if engine is None:
        weights = Path(os.environ.get("DESHADE_WEIGHTS", HERE / "weights"))
        engine = DeShade(
            str(weights / "shadow_lite_L.onnx"),
            str(weights / "matte_lite_L.onnx"),
            threads=_env_int("DESHADE_THREADS", 0) or None,
            flip=_env_flag("DESHADE_FLIP", FLIP_DEFAULT),
            matte_size=_env_int("DESHADE_MATTE_SIZE", MATTE_SIZE_DEFAULT),
        )
    web_dir = Path(web_dir or os.environ.get("DESHADE_WEB_DIR", HERE.parent / "dist"))
    max_upload_mb = max_upload_mb or _env_int("DESHADE_MAX_UPLOAD_MB", 20)
    max_pixels = max_pixels or _env_int("DESHADE_MAX_PIXELS", 16_000_000)
    cors_origins = cors_origins or os.environ.get("DESHADE_CORS_ORIGINS", "*")
    allowed_origins = {o.strip() for o in cors_origins.split(",") if o.strip()}
    # Larger files are refused before decoding (a small file can hold a huge image).
    max_decode_pixels = 4 * max_pixels
    # One model run at a time: each run already uses every core.
    model_slots = threading.BoundedSemaphore(_env_int("DESHADE_CONCURRENCY", 1))

    app = Flask(__name__, static_folder=None)
    app.config["MAX_CONTENT_LENGTH"] = max_upload_mb * 1024 * 1024
    app.config["DESHADE_ENGINE"] = engine

    # ------------------------------------------------------------------ helpers
    def read_upload(keep_alpha: bool):
        """The uploaded ``image`` as a uint8 array (RGB, or RGBA when ``keep_alpha`` and the
        file is transparent), upright according to EXIF and at most ``max_pixels``."""
        file = request.files.get("image")
        if file is None:
            raise BadRequest("send the picture in a multipart field named 'image'")
        data = file.read()
        if not data:
            raise BadRequest("the uploaded image is empty")
        too_large = f"the image has too many pixels; the limit is {max_decode_pixels:,}"
        try:
            with Image.open(io.BytesIO(data)) as probe:
                w, h = probe.size
            if w * h > max_decode_pixels:
                raise BadRequest(f"{too_large} and this one is {w}x{h}")
            if not keep_alpha:
                return load_image(data, max_pixels)
            im = ImageOps.exif_transpose(Image.open(io.BytesIO(data)))
            transparent = im.mode in ("RGBA", "LA", "PA") or "transparency" in im.info
            im = im.convert("RGBA" if transparent else "RGB")
            if im.width * im.height > max_pixels:
                s = (max_pixels / (im.width * im.height)) ** 0.5
                im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
            return np.asarray(im)
        except Image.DecompressionBombError as exc:
            raise BadRequest(too_large) from exc
        except (UnidentifiedImageError, OSError, SyntaxError) as exc:
            raise BadRequest("the file is not an image that can be read") from exc

    def form_number(name: str, lo: float, hi: float) -> float:
        raw = request.form.get(name, "0").strip() or "0"
        try:
            value = float(raw)
        except ValueError as exc:
            raise BadRequest(f"'{name}' must be a number") from exc
        if not np.isfinite(value):
            raise BadRequest(f"'{name}' must be a finite number")
        return float(min(hi, max(lo, value)))

    def output_format(default: str) -> str:
        fmt = (request.form.get("format") or default).strip().lower()
        fmt = "jpeg" if fmt == "jpg" else fmt
        if fmt not in FORMATS:
            raise BadRequest(f"'format' must be one of {', '.join(FORMATS)}")
        return fmt

    def image_response(arr: np.ndarray, fmt: str, name: str, started: float):
        if fmt == "jpeg" and arr.ndim == 3 and arr.shape[2] == 4:
            fmt = "png"  # JPEG cannot keep transparency
        body = encode_image(arr, fmt, quality=92)
        ext = "jpg" if fmt == "jpeg" else fmt
        resp = send_file(io.BytesIO(body), mimetype=FORMATS[fmt], download_name=f"{name}.{ext}")
        elapsed = (time.perf_counter() - started) * 1e3
        resp.headers["X-Processing-Time"] = f"{elapsed:.0f}"
        resp.headers["X-Image-Size"] = f"{arr.shape[1]}x{arr.shape[0]}"
        resp.headers["Cache-Control"] = "no-store"
        log.info("%s %dx%d %s %.0f ms", request.path, arr.shape[1], arr.shape[0], fmt, elapsed)
        return resp

    # ---------------------------------------------------------------- endpoints
    @app.get("/api/health")
    def health():
        return jsonify(
            status="ok",
            version=__version__,
            models=engine.info(),
            filters=sorted(FILTERS),
            backgrounds=list(BACKGROUNDS),
            formats=list(FORMATS),
            limits={"upload_mb": max_upload_mb, "max_pixels": max_pixels},
        )

    @app.post("/remove_shadow")
    def remove_shadow():
        t0 = time.perf_counter()
        fmt = output_format("jpeg")
        img = read_upload(keep_alpha=False)
        with model_slots:
            out = engine.remove_shadow(img).image
        return image_response(out, fmt, "deshade", t0)

    @app.post("/remove_bg")
    def remove_bg():
        t0 = time.perf_counter()
        fmt = output_format("png")
        mode = (request.form.get("mode") or "transparent").strip().lower()
        if mode not in BACKGROUNDS:
            raise BadRequest(f"'mode' must be one of {', '.join(BACKGROUNDS)}")
        color = request.form.get("color") or "#ffffff"
        if mode == "transparent" and fmt == "jpeg":
            mode, color = "color", "#ffffff"
        img = read_upload(keep_alpha=False)
        with model_slots:
            alpha = engine.matte(img).alpha
        try:
            out = composite(img, alpha, mode, color=color)
        except (ValueError, TypeError) as exc:
            raise BadRequest("'color' must be a hex colour such as #ffffff") from exc
        return image_response(out, fmt, "no-background", t0)

    @app.post("/adjust_image")
    def adjust_image():
        t0 = time.perf_counter()
        brightness = form_number("brightness", -100, 100)
        contrast = form_number("contrast", -100, 100)
        img = read_upload(keep_alpha=True)
        fmt = output_format("png" if img.shape[2] == 4 else "jpeg")
        out = adjust(Image.fromarray(img), brightness, contrast)
        return image_response(np.asarray(out), fmt, "adjusted", t0)

    @app.post("/apply_filter")
    def filter_image():
        t0 = time.perf_counter()
        name = (request.form.get("filter") or "").strip().lower()
        if name not in FILTERS:
            raise BadRequest(f"'filter' must be one of {', '.join(sorted(FILTERS))}")
        img = read_upload(keep_alpha=True)
        fmt = output_format("png" if img.shape[2] == 4 else "jpeg")
        out = apply_filter(Image.fromarray(img), name)
        return image_response(np.asarray(out), fmt, name, t0)

    # ------------------------------------------------------------------- errors
    @app.errorhandler(BadRequest)
    def bad_request(exc):
        return jsonify(error=str(exc)), 400

    @app.errorhandler(HTTPException)
    def http_error(exc):
        if exc.code == 413:
            return jsonify(error=f"the file is larger than {max_upload_mb} MB"), 413
        return jsonify(error=exc.description), exc.code

    @app.errorhandler(Exception)
    def server_error(exc):
        log.exception("unhandled error on %s", request.path)
        return jsonify(error="the server could not process this image"), 500

    # --------------------------------------------------------------------- CORS
    @app.after_request
    def cors(resp):
        origin = request.headers.get("Origin")
        if origin and ("*" in allowed_origins or origin in allowed_origins):
            resp.headers["Access-Control-Allow-Origin"] = "*" if "*" in allowed_origins else origin
            resp.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
            resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
            resp.headers["Access-Control-Expose-Headers"] = "X-Processing-Time, X-Image-Size"
            if "*" not in allowed_origins:
                resp.headers["Vary"] = "Origin"
        return resp

    # ------------------------------------------------------------ web build
    @app.get("/", defaults={"path": ""})
    @app.get("/<path:path>")
    def web(path: str):
        if not (web_dir / "index.html").is_file():
            return jsonify(
                error="the web app is not built: run 'npm run build:web' in the project folder",
                api="/api/health",
            ), 404
        if path and (web_dir / path).is_file():
            return send_from_directory(web_dir, path)
        if path.startswith("api/") or Path(path).suffix:
            return jsonify(error="not found"), 404
        return send_from_directory(web_dir, "index.html")

    return app


def main():
    parser = argparse.ArgumentParser(description="DeShade AI server")
    parser.add_argument("--host", default=os.environ.get("HOST", "0.0.0.0"))
    parser.add_argument("--port", type=int, default=_env_int("PORT", 5000))
    parser.add_argument("--threads", type=int, default=4, help="request threads (waitress)")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    app = create_app()
    log.info("DeShade AI %s on http://%s:%d", __version__, args.host, args.port)
    try:
        from waitress import serve
    except ImportError:
        log.warning("waitress is not installed: using Flask's development server")
        app.run(host=args.host, port=args.port, threaded=True)
    else:
        serve(app, host=args.host, port=args.port, threads=args.threads)


if __name__ == "__main__":
    main()
