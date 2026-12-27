"""
Check some low-level PDF object manipulations:
1. Set page rotation and compare with string in object definition.
2. Set page rotation via string manipulation and compare with result of
   proper page property.
3. Read the PDF trailer and verify it has the keys "/Root", "/ID", etc.
"""
import pymupdf
import os

import pytest

scriptdir = os.path.abspath(os.path.dirname(__file__))
resources = os.path.join(scriptdir, "resources")
filename = os.path.join(resources, "001003ED.pdf")


def test_rotation1():
    doc = pymupdf.open()
    page = doc.new_page()
    page.set_rotation(270)
    assert doc.xref_get_key(page.xref, "Rotate") == ("int", "270")


def test_rotation2():
    doc = pymupdf.open()
    page = doc.new_page()
    doc.xref_set_key(page.xref, "Rotate", "270")
    assert page.rotation == 270


def test_trailer():
    """Access PDF trailer information."""
    doc = pymupdf.open(filename)
    xreflen = doc.xref_length()
    _, xreflen_str = doc.xref_get_key(-1, "Size")
    assert xreflen == int(xreflen_str)
    trailer_keys = doc.xref_get_keys(-1)
    assert "ID" in trailer_keys
    assert "Root" in trailer_keys


def test_valid_name():
    """Verify correct PDF names in method xref_set_key."""
    doc = pymupdf.open()
    page = doc.new_page()

    # testing name in "key": confirm correct spec is accepted
    doc.xref_set_key(page.xref, "Rotate", "90")
    assert page.rotation == 90

    # check wrong spec is detected
    error_generated = False
    try:
        # illegal char in name (white space)
        doc.xref_set_key(page.xref, "my rotate", "90")
    except ValueError as e:
        assert str(e) == "bad 'key'"
        error_generated = True
    assert error_generated

    # test name in "value": confirm correct spec is accepted
    doc.xref_set_key(page.xref, "my_rotate/something", "90")
    assert doc.xref_get_key(page.xref, "my_rotate/something") == ("int", "90")
    doc.xref_set_key(page.xref, "my_rotate", "/90")
    assert doc.xref_get_key(page.xref, "my_rotate") == ("name", "/90")

    # check wrong spec is detected
    error_generated = False
    try:
        # no slash inside name allowed
        doc.xref_set_key(page.xref, "my_rotate", "/9/0")
    except ValueError as e:
        assert str(e) == "bad 'value'"
        error_generated = True
    assert error_generated


@pytest.mark.parametrize("path", ["Example/Choice", "Nested/Example/Choice", "Example/Nested/Choice"])
@pytest.mark.parametrize("existing", [True, False])
def test_xref_set_key_rejects_indirect_parent(path, existing):
    with pymupdf.open() as doc:
        parent = doc.new_page().xref
        child = doc.get_new_xref()
        value = "<< /Choice (first) >>" if existing else "<< >>"
        child_key = "Choice"
        if path.startswith("Example/Nested/"):
            value = f"<< /Nested {value} >>"
            child_key = "Nested/Choice"
        doc.update_object(child, value)
        if path.startswith("Nested/"):
            doc.xref_set_key(parent, "Nested", f"<< /Example {child} 0 R >>")
        else:
            doc.xref_set_key(parent, "Example", f"{child} 0 R")
        before = doc.xref_object(child)
        with pytest.raises(Exception, match="path to 'Choice' has indirects"):
            doc.xref_set_key(parent, path, "(second)")
        assert doc.xref_object(child) == before
        with pymupdf.open(stream=doc.tobytes(), filetype="pdf") as reopened:
            assert reopened.xref_object(child) == before
        # Editing the referenced object directly remains supported.
        doc.xref_set_key(child, child_key, "(second)")
        assert doc.xref_get_key(child, child_key) == ("string", "second")


def test_xref_set_key_direct_parent_and_indirect_leaf():
    with pymupdf.open() as doc:
        parent = doc.new_page().xref
        child = doc.get_new_xref()
        doc.update_object(child, "<< /Choice (first) >>")
        doc.xref_set_key(parent, "Nested/Example", f"{child} 0 R")
        # The leaf itself can be indirect; replacing the reference is valid.
        doc.xref_set_key(parent, "Nested/Example", "(replacement)")
        assert doc.xref_get_key(parent, "Nested/Example") == ("string", "replacement")
        doc.xref_set_key(parent, "Direct/Choice", "(first)")
        doc.xref_set_key(parent, "Direct/Choice", "(second)")
        assert doc.xref_get_key(parent, "Direct/Choice") == ("string", "second")
        assert doc.xref_get_key(child, "Choice") == ("string", "first")
