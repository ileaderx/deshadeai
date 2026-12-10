"""Brightness/contrast adjustment and the colour filters of the DeShade AI app.

The filters are those of the original Flask server (model/server.py); sepia is computed with
NumPy instead of a Python loop over pixels. Transparent images keep their alpha channel.
"""

from __future__ import annotations

import numpy as np
from PIL import Image, ImageEnhance


def _split_alpha(image: Image.Image):
    if image.mode in ("RGBA", "LA"):
        return image.convert("RGB"), image.getchannel("A")
    return image.convert("RGB"), None


def _merge_alpha(image: Image.Image, alpha):
    if alpha is None:
        return image
    out = image.convert("RGBA")
    out.putalpha(alpha)
    return out


def adjust(image: Image.Image, brightness: float, contrast: float) -> Image.Image:
    """``brightness`` and ``contrast`` range from -100 to 100; 0 leaves the image unchanged.

    Contrast scales the distance from mid-grey by 1 + contrast/100 (-100 gives flat grey,
    +100 doubles it); brightness then adds up to 100 grey levels (negative values darken)."""
    rgb, alpha = _split_alpha(image)
    a = np.asarray(rgb, dtype=np.float32)
    a = (a - 128.0) * (1.0 + contrast / 100.0) + 128.0 + brightness
    out = Image.fromarray(np.clip(np.rint(a), 0, 255).astype(np.uint8))
    return _merge_alpha(out, alpha)


def _scale_channels(image: Image.Image, r: float = 1.0, g: float = 1.0, b: float = 1.0) -> Image.Image:
    rr, gg, bb = image.split()
    return Image.merge("RGB", (rr.point(lambda i: i * r), gg.point(lambda i: i * g), bb.point(lambda i: i * b)))


def _grayscale(image):
    return image.convert("L")


def _sepia(image):
    m = np.array([[0.393, 0.769, 0.189], [0.349, 0.686, 0.168], [0.272, 0.534, 0.131]], np.float32)
    out = np.asarray(image, dtype=np.float32) @ m.T
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def _clarendon(image):
    return _scale_channels(ImageEnhance.Contrast(image).enhance(1.5), 1.5, 1.0, 0.7)


def _valencia(image):
    return _scale_channels(ImageEnhance.Color(image).enhance(1.5), 1.2, 1.0, 0.8)


def _xpro(image):
    return _scale_channels(ImageEnhance.Contrast(image).enhance(1.5), 1.2, 0.9, 0.7)


def _lark(image):
    return _scale_channels(ImageEnhance.Contrast(image).enhance(1.3), 1.1, 1.1, 1.3)


def _juno(image):
    return _scale_channels(ImageEnhance.Contrast(image).enhance(1.4), 1.3, 1.1, 0.9)


def _gingham(image):
    return _scale_channels(ImageEnhance.Contrast(image).enhance(0.8), 0.9, 1.1, 1.3)


FILTERS = {
    "grayscale": _grayscale,
    "sepia": _sepia,
    "clarendon": _clarendon,
    "valencia": _valencia,
    "xpro": _xpro,
    "lark": _lark,
    "juno": _juno,
    "gingham": _gingham,
}


def apply_filter(image: Image.Image, name: str) -> Image.Image:
    """Apply one of ``FILTERS`` (KeyError for an unknown name)."""
    fn = FILTERS[name]
    rgb, alpha = _split_alpha(image)
    out = fn(rgb)
    if alpha is not None and out.mode == "L":
        out = out.convert("RGB")
    return _merge_alpha(out, alpha)
