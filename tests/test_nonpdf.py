"""
* Check EPUB document is no PDF
* Check page access using (chapter, page) notation
* Re-layout EPUB ensuring a previous location is memorized
"""
import os

import pymupdf
import pytest

scriptdir = os.path.abspath(os.path.dirname(__file__))
filename = os.path.join(scriptdir, "resources", "Bezier.epub")
doc = pymupdf.open(filename)


def test_isnopdf():
    assert not doc.is_pdf


def test_pageids():
    assert doc.chapter_count == 7
    assert doc.last_location == (6, 1)
    assert doc.prev_location((6, 0)) == (5, 11)
    assert doc.next_location((5, 11)) == (6, 0)
    # Check page numbers have no gaps:
    i = 0
    for chapter in range(doc.chapter_count):
        for cpno in range(doc.chapter_page_count(chapter)):
            assert doc.page_number_from_location((chapter, cpno)) == i
            i += 1

def test_layout():
    """Memorize a page location, re-layout with ISO-A4, assert pre-determined location."""
    loc = doc.make_bookmark((5, 11))
    doc.layout(pymupdf.Rect(pymupdf.paper_rect("a4")))
    assert doc.find_bookmark(loc) == (5, 6)


def test_page_xref():
    """A non-PDF document has no page xrefs: 0, as for other PDF-only queries."""
    assert doc[0].xref == 0
    assert doc.page_xref(0) == 0


def test_page_xref_pdf():
    """PDF documents: page numbers are normalised and range checked."""
    pdf = pymupdf.open()
    for _ in range(3):
        pdf.new_page()
    xrefs = [pdf.page_xref(i) for i in range(3)]
    assert all(xref > 0 for xref in xrefs)
    assert len(set(xrefs)) == 3
    assert [page.xref for page in pdf] == xrefs
    assert pdf.page_xref(-1) == xrefs[2]
    assert pdf.page_xref(-3) == xrefs[0]
    with pytest.raises(ValueError, match="bad page number"):
        pdf.page_xref(3)
    pdf.close()
    with pytest.raises(ValueError, match="document closed"):
        pdf.page_xref(0)
