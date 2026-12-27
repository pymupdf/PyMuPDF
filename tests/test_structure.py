import pymupdf
import pytest


def test_drop_structure_tree():
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text((72, 72), "Tagged text")

    catalog = doc.pdf_catalog()
    struct_tree = doc.get_new_xref()
    doc.update_object(struct_tree, "<</Type/StructTreeRoot/Kids[]>>")
    doc.xref_set_key(catalog, "StructTreeRoot", f"{struct_tree} 0 R")
    before = page.get_pixmap().samples

    doc.drop_structure_tree()

    assert doc.xref_get_key(catalog, "StructTreeRoot")[0] == "null"
    assert page.get_pixmap().samples == before
    assert "Tagged text" in page.get_text()

    reopened = pymupdf.open(stream=doc.tobytes(), filetype="pdf")
    assert reopened.xref_get_key(reopened.pdf_catalog(), "StructTreeRoot")[0] == "null"


def test_drop_structure_tree_non_pdf():
    doc = pymupdf.open(stream=b"not an image", filetype="txt")
    with pytest.raises(ValueError, match="not a PDF"):
        doc.drop_structure_tree()
