"""The filters match those of the original server (model/server.py)."""

import sys
from pathlib import Path

import numpy as np
import pytest
from PIL import Image, ImageEnhance

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from filters import FILTERS, adjust, apply_filter  # noqa: E402


@pytest.fixture()
def photo():
    rng = np.random.default_rng(1)
    return Image.fromarray(rng.integers(0, 256, (24, 32, 3), dtype=np.uint8))


def original_sepia(image):  # the per-pixel loop of the original server
    image = image.copy()
    pixels = image.load()
    for i in range(image.width):
        for j in range(image.height):
            r, g, b = pixels[i, j]
            tr = int(0.393 * r + 0.769 * g + 0.189 * b)
            tg = int(0.349 * r + 0.686 * g + 0.168 * b)
            tb = int(0.272 * r + 0.534 * g + 0.131 * b)
            pixels[i, j] = (min(tr, 255), min(tg, 255), min(tb, 255))
    return image


def original_clarendon(image):
    image = ImageEnhance.Contrast(image).enhance(1.5)
    r, g, b = image.split()
    return Image.merge("RGB", (r.point(lambda i: i * 1.5), g, b.point(lambda i: i * 0.7)))


def original_valencia(image):
    image = ImageEnhance.Color(image).enhance(1.5)
    r, g, b = image.split()
    return Image.merge("RGB", (r.point(lambda i: i * 1.2), g, b.point(lambda i: i * 0.8)))


def test_sepia_matches_the_original_loop(photo):
    ours = np.asarray(apply_filter(photo, "sepia")).astype(int)
    theirs = np.asarray(original_sepia(photo)).astype(int)
    assert np.abs(ours - theirs).max() <= 1  # float32 rounding only


@pytest.mark.parametrize("name, original", [("clarendon", original_clarendon), ("valencia", original_valencia)])
def test_filters_match_the_original(photo, name, original):
    assert np.array_equal(np.asarray(apply_filter(photo, name)), np.asarray(original(photo)))


def test_grayscale(photo):
    assert apply_filter(photo, "grayscale").mode == "L"


def test_every_filter_keeps_the_size(photo):
    for name in FILTERS:
        assert apply_filter(photo, name).size == photo.size


def test_adjust(photo):
    src = np.asarray(photo).astype(int)
    assert np.array_equal(np.asarray(adjust(photo, 0, 0)), np.asarray(photo))
    assert (np.asarray(adjust(photo, 0, -100)) == 128).all()  # no contrast left: mid-grey
    brighter = np.asarray(adjust(photo, 30, 0)).astype(int)
    assert np.array_equal(brighter, np.minimum(src + 30, 255))
    darker = np.asarray(adjust(photo, -30, 0)).astype(int)
    assert np.array_equal(darker, np.maximum(src - 30, 0))


def test_adjust_keeps_alpha(photo):
    rgba = photo.convert("RGBA")
    rgba.putalpha(77)
    out = adjust(rgba, 10, 10)
    assert out.mode == "RGBA" and (np.asarray(out)[..., 3] == 77).all()


def test_unknown_filter(photo):
    with pytest.raises(KeyError):
        apply_filter(photo, "vintage")
