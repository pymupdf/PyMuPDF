"""Bulk redaction must preserve annotation order without repeated xref scans."""

import gc

import pymupdf


def test_bulk_redaction_releases_page_before_gc():
    with pymupdf.open() as doc:
        page = doc.new_page()
        for y in (30, 60, 90):
            page.add_redact_annot((10, y, 50, y + 10))
        was_enabled = gc.isenabled()
        gc.disable()
        try:
            assert page.apply_redactions()
            page = doc.reload_page(page)
            assert not page.annot_xrefs()
        finally:
            if was_enabled:
                gc.enable()


def test_bulk_redaction_snapshot(monkeypatch):
    with pymupdf.open() as doc:
        page = doc.new_page()
        page.insert_text((50, 50), "remove me")
        page.add_text_annot((350, 100), "keep this note")
        page.add_redact_annot((10, 25, 200, 65), text="first", fill=(1, 1, 1))
        page.add_rect_annot((200, 160, 245, 185))
        page.add_redact_annot((20, 80, 200, 120), text="second", fill=(1, 0, 0))
        for n in range(200):
            page.add_redact_annot((12, 200 + n, 40, 201 + n))

        def unexpected_scan(*args):
            raise AssertionError("Each lookup would restart at the first annotation")

        monkeypatch.setattr(pymupdf, "JM_get_annot_by_xref", unexpected_scan)
        assert page.apply_redactions()
        assert page.get_text().split() == ["first", "second"]
        assert [a[1] for a in page.annot_xrefs() if a[1] != pymupdf.PDF_ANNOT_POPUP] == [
            pymupdf.PDF_ANNOT_TEXT, pymupdf.PDF_ANNOT_SQUARE,
        ]
        assert not page.apply_redactions()


def test_bulk_redaction_overlapping_fills():
    with pymupdf.open() as doc:
        page = doc.new_page()
        page.add_redact_annot((10, 10, 120, 120), fill=(1, 0, 0))
        page.add_redact_annot((60, 60, 180, 180), fill=(0, 0, 1))
        assert page.apply_redactions()
        image = page.get_pixmap()
        assert image.pixel(40, 40) == (255, 0, 0)
        assert image.pixel(90, 90) == (0, 0, 255)
