"""Lossless fast PNG export, including the native fallback."""
import struct

import pymupdf


def test_fast_png(tmp_path):
    path = tmp_path / "out.png"
    for cs in (pymupdf.csGRAY, pymupdf.csRGB):
        for width, height in ((1, 1), (17, 41), (1275, 1650)):
            samples = bytes(range(256)) * ((width * height * cs.n + 255) // 256)
            pix = pymupdf.Pixmap(cs, width, height, samples[:width * height * cs.n], 0)
            pix.set_dpi(150, 300)
            encoded = pix.tobytes("png-fast")
            assert pix._fast_png() is not None
            assert pymupdf.Pixmap(encoded).samples == pix.samples
            assert encoded[37:41] == b"pHYs"
            assert struct.unpack(">IIB", encoded[41:50]) == (5906, 11811, 1)
            pix.save(path, output="png-fast")
            assert path.read_bytes() == encoded


def test_fast_png_fallback(tmp_path):
    pix = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 17, 29), 1)
    pix.clear_with()
    assert pix._fast_png() is None
    assert pix.tobytes("png-fast") == pix.tobytes("png")
    path = tmp_path / "alpha.png"
    pix.save(path, output="png-fast")
    assert path.read_bytes() == pix.tobytes("png")
