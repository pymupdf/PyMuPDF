import pymupdf


def make_tagged_page():
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text((72, 72), "Tagged text")

    catalog = doc.pdf_catalog()
    struct_tree = doc.get_new_xref()
    doc.update_object(struct_tree, "<</Type/StructTreeRoot/Kids[]>>")
    doc.xref_set_key(catalog, "StructTreeRoot", f"{struct_tree} 0 R")
    return doc, page, doc.xref_get_key(catalog, "StructTreeRoot")


def test_render_without_structure_tree_processing():
    doc, page, struct_tree = make_tagged_page()
    catalog = doc.pdf_catalog()

    pix = page.get_pixmap(structure=False)
    displaylist = page.get_displaylist(structure=False)

    assert pix.width > 0
    assert displaylist.rect == page.rect
    assert doc.xref_get_key(catalog, "StructTreeRoot") == struct_tree
    assert "Tagged text" in page.get_text()


def test_render_processes_structure_tree_by_default():
    doc, page, struct_tree = make_tagged_page()
    catalog = doc.pdf_catalog()

    page.get_pixmap()
    page.get_displaylist()

    assert doc.xref_get_key(catalog, "StructTreeRoot") == struct_tree
