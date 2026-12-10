"""API tests: python -m pytest server/tests (the ONNX models in server/weights are used)."""

import io
import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import create_app  # noqa: E402
from filters import FILTERS  # noqa: E402


def make_image(w=320, h=240, alpha=False, fmt="PNG", exif=None):
    y, x = np.mgrid[0:h, 0:w]
    rgb = np.stack([x * 255 // (w - 1), y * 255 // (h - 1), np.full_like(x, 160)], -1).astype(np.uint8)
    rgb[h // 4 : h // 2, w // 4 : w // 2] //= 2  # a darker patch
    arr = rgb
    if alpha:
        a = np.full((h, w, 1), 255, np.uint8)
        a[:, : w // 3] = 0
        arr = np.concatenate([rgb, a], -1)
    buf = io.BytesIO()
    kwargs = {"exif": exif} if exif is not None else {}
    Image.fromarray(arr).save(buf, fmt, **kwargs)
    return buf.getvalue()


def decode(resp):
    return Image.open(io.BytesIO(resp.data))


def post(client, path, image=None, filename="photo.png", **fields):
    data = dict(fields)
    if image is not None:
        data["image"] = (io.BytesIO(image), filename)
    return client.post(path, data=data, content_type="multipart/form-data")


@pytest.fixture(scope="module")
def app(tmp_path_factory):
    application = create_app(web_dir=tmp_path_factory.mktemp("no-web-build"))
    application.testing = True
    return application


@pytest.fixture()
def client(app):
    return app.test_client()


def make_variant(app, **kwargs):
    other = create_app(engine=app.config["DESHADE_ENGINE"], **kwargs)
    other.testing = True
    return other.test_client()


# --------------------------------------------------------------------------- health
def test_health(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200
    body = resp.get_json()
    assert body["status"] == "ok"
    assert body["filters"] == sorted(FILTERS)
    assert body["models"]["shadow"]["file"] == "shadow_lite_L.onnx"
    assert body["models"]["matte"]["file"] == "matte_lite_L.onnx"


@pytest.mark.parametrize("value, expected", [("0", False), ("off", False), ("1", True), ("yes", True)])
def test_flip_setting(monkeypatch, tmp_path, value, expected):
    monkeypatch.setenv("DESHADE_FLIP", value)
    engine = create_app(web_dir=tmp_path).config["DESHADE_ENGINE"]
    assert engine.info()["flip"] is expected


def test_engine_defaults(monkeypatch, tmp_path):
    import app as app_module

    monkeypatch.delenv("DESHADE_FLIP", raising=False)
    monkeypatch.delenv("DESHADE_MATTE_SIZE", raising=False)
    info = create_app(web_dir=tmp_path).config["DESHADE_ENGINE"].info()
    assert info["flip"] is app_module.FLIP_DEFAULT
    assert info["matte_size"] == app_module.MATTE_SIZE_DEFAULT


def test_matte_size_setting(monkeypatch, tmp_path):
    monkeypatch.setenv("DESHADE_MATTE_SIZE", "288")
    application = create_app(web_dir=tmp_path)
    assert application.config["DESHADE_ENGINE"].info()["matte_size"] == 288
    application.testing = True
    resp = post(application.test_client(), "/remove_bg", make_image())
    assert resp.status_code == 200, resp.data


# --------------------------------------------------------------------------- models
def test_remove_shadow_keeps_the_size(client):
    resp = post(client, "/remove_shadow", make_image())
    assert resp.status_code == 200, resp.data
    assert resp.mimetype == "image/jpeg"
    assert decode(resp).size == (320, 240)
    assert float(resp.headers["X-Processing-Time"]) >= 0
    assert resp.headers["X-Image-Size"] == "320x240"


def test_remove_shadow_png(client):
    resp = post(client, "/remove_shadow", make_image(), format="png")
    assert resp.mimetype == "image/png"
    assert decode(resp).mode == "RGB"


def test_remove_shadow_honours_exif_orientation(client):
    exif = Image.Exif()
    exif[0x0112] = 6  # stored sideways: shown rotated by 90 degrees
    resp = post(client, "/remove_shadow", make_image(fmt="JPEG", exif=exif), "photo.jpg")
    assert decode(resp).size == (240, 320)


def test_remove_bg_is_transparent(client):
    resp = post(client, "/remove_bg", make_image())
    assert resp.status_code == 200, resp.data
    assert resp.mimetype == "image/png"
    out = decode(resp)
    assert out.mode == "RGBA" and out.size == (320, 240)


def test_remove_bg_as_jpeg_is_on_white(client):
    resp = post(client, "/remove_bg", make_image(), format="jpeg")
    assert resp.mimetype == "image/jpeg"
    assert decode(resp).mode == "RGB"


@pytest.mark.parametrize("mode", ["color", "blur", "black"])
def test_remove_bg_backgrounds(client, mode):
    resp = post(client, "/remove_bg", make_image(), mode=mode, color="#3366ff")
    assert resp.status_code == 200, resp.data
    assert decode(resp).mode == "RGB"


@pytest.mark.parametrize("fields", [{"mode": "sparkles"}, {"mode": "color", "color": "blue-ish"}])
def test_remove_bg_rejects_bad_options(client, fields):
    resp = post(client, "/remove_bg", make_image(), **fields)
    assert resp.status_code == 400
    assert "error" in resp.get_json()


# ----------------------------------------------------------------------- adjustment
def test_adjust_zero_is_identity(client):
    src = make_image()
    resp = post(client, "/adjust_image", src, brightness="0", contrast="0", format="png")
    assert resp.status_code == 200, resp.data
    assert np.array_equal(np.asarray(decode(resp)), np.asarray(Image.open(io.BytesIO(src))))


def test_adjust_brightness_brightens(client):
    src = np.asarray(Image.open(io.BytesIO(make_image()))).astype(float)
    resp = post(client, "/adjust_image", make_image(), brightness="40", contrast="0", format="png")
    out = np.asarray(decode(resp)).astype(float)
    assert out.mean() > src.mean() + 25


def test_adjust_contrast_spreads_values(client):
    src = np.asarray(Image.open(io.BytesIO(make_image()))).astype(float)
    resp = post(client, "/adjust_image", make_image(), brightness="0", contrast="50", format="png")
    assert np.asarray(decode(resp)).astype(float).std() > src.std() * 1.2


def test_adjust_keeps_transparency(client):
    src = make_image(alpha=True)
    resp = post(client, "/adjust_image", src, brightness="20", contrast="10")
    out = decode(resp)
    assert resp.mimetype == "image/png" and out.mode == "RGBA"
    assert np.array_equal(np.asarray(out)[..., 3], np.asarray(Image.open(io.BytesIO(src)))[..., 3])


def test_adjust_values_are_clamped(client):
    resp = post(client, "/adjust_image", make_image(), brightness="1e9", contrast="-500")
    assert resp.status_code == 200


@pytest.mark.parametrize("value", ["abc", "nan", "inf"])
def test_adjust_rejects_non_numbers(client, value):
    resp = post(client, "/adjust_image", make_image(), brightness=value, contrast="0")
    assert resp.status_code == 400


# -------------------------------------------------------------------------- filters
@pytest.mark.parametrize("name", sorted(FILTERS))
def test_every_filter(client, name):
    resp = post(client, "/apply_filter", make_image(), filter=name)
    assert resp.status_code == 200, resp.data
    assert resp.mimetype == "image/jpeg"
    assert decode(resp).size == (320, 240)


@pytest.mark.parametrize("name", ["grayscale", "sepia", "juno"])
def test_filter_keeps_transparency(client, name):
    resp = post(client, "/apply_filter", make_image(alpha=True), filter=name)
    out = decode(resp)
    assert out.mode == "RGBA"
    assert (np.asarray(out)[:, :50, 3] == 0).all()


def test_unknown_filter(client):
    resp = post(client, "/apply_filter", make_image(), filter="vintage")
    assert resp.status_code == 400
    assert "grayscale" in resp.get_json()["error"]


# ------------------------------------------------------------------------ bad input
@pytest.mark.parametrize("path", ["/remove_shadow", "/remove_bg", "/adjust_image"])
def test_missing_image(client, path):
    resp = post(client, path)
    assert resp.status_code == 400
    assert "image" in resp.get_json()["error"]


def test_not_an_image(client):
    resp = post(client, "/remove_shadow", b"definitely not a picture", "notes.txt")
    assert resp.status_code == 400
    assert "not an image" in resp.get_json()["error"]


def test_bad_format(client):
    resp = post(client, "/remove_shadow", make_image(), format="gif")
    assert resp.status_code == 400


def test_upload_too_large(app):
    small = make_variant(app, max_upload_mb=1)
    resp = post(small, "/remove_shadow", b"\0" * (2 * 1024 * 1024))
    assert resp.status_code == 413
    assert "MB" in resp.get_json()["error"]


def test_too_many_pixels_is_refused(app):
    tiny = make_variant(app, max_pixels=10_000)  # refused above 4 x 10,000 pixels
    resp = post(tiny, "/remove_shadow", make_image())
    assert resp.status_code == 400
    assert "too many pixels" in resp.get_json()["error"]


def test_large_images_are_downscaled(app):
    small = make_variant(app, max_pixels=20_000)
    resp = post(small, "/remove_shadow", make_image())
    w, h = decode(resp).size
    assert w * h <= 20_000 and abs(w / h - 320 / 240) < 0.02


# ----------------------------------------------------------------------------- CORS
def test_cors_headers(client):
    resp = client.get("/api/health", headers={"Origin": "http://localhost:8081"})
    assert resp.headers["Access-Control-Allow-Origin"] == "*"
    assert "X-Processing-Time" in resp.headers["Access-Control-Expose-Headers"]


def test_cors_allow_list(app):
    strict = make_variant(app, cors_origins="https://deshade.example")
    ok = strict.get("/api/health", headers={"Origin": "https://deshade.example"})
    assert ok.headers["Access-Control-Allow-Origin"] == "https://deshade.example"
    other = strict.get("/api/health", headers={"Origin": "https://elsewhere.example"})
    assert "Access-Control-Allow-Origin" not in other.headers


# ------------------------------------------------------------------------ web build
def test_without_web_build(client):
    resp = client.get("/")
    assert resp.status_code == 404
    assert "build:web" in resp.get_json()["error"]


def test_serves_the_web_build(app, tmp_path):
    web = tmp_path / "dist"
    (web / "bundles").mkdir(parents=True)
    (web / "index.html").write_text("<!DOCTYPE html><title>DeShade AI</title>")
    (web / "bundles" / "web-123.js").write_text("console.log(1)")
    (tmp_path / "secret.txt").write_text("private")
    site = make_variant(app, web_dir=web)

    assert b"DeShade AI" in site.get("/").data
    assert site.get("/bundles/web-123.js").data == b"console.log(1)"
    assert b"DeShade AI" in site.get("/some/screen").data  # single-page fallback
    assert site.get("/bundles/missing.js").status_code == 404
    assert site.get("/api/nothing").status_code == 404
    assert site.get("/api/health").get_json()["status"] == "ok"
    leaked = site.get("/%2e%2e/secret.txt")
    assert leaked.status_code == 404 and b"private" not in leaked.data
