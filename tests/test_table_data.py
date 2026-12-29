"""Projection, compatibility and isolation checks for recognized tables."""

from dataclasses import FrozenInstanceError
from unittest.mock import patch

import pytest
import pymupdf
from pymupdf.table import CellTextSpan, TableCell, TableData, _LayoutTable


def sample():
    return TableData((10, 10, 200, 180), (
        TableCell(0, 0, "Area", row_span=2, column_header=True),
        TableCell(0, 1, "Sales | €", col_span=2, column_header=True),
        TableCell(1, 1, "Q1", column_header=True),
        TableCell(1, 2, "Q2", column_header=True),
        TableCell(2, 0, "East", row_span=2, row_header=True),
        TableCell(2, 1, "A & B", (80, 110, 117, 138), spans=(
            CellTextSpan("A & "), CellTextSpan("B", bold=True, italic=True))),
        TableCell(2, 2, "<b>PDF</b>", column_header=False),
        TableCell(3, 1, "C\nD", column_header=False),
        TableCell(3, 2, "", column_header=False),
    ))


@pytest.mark.parametrize("html_first", (True, False))
def test_separate_formats_and_snapshots(html_first):
    data = sample()
    if html_first:
        data.to_html()
        assert "texts" not in vars(data) and "boxes" not in vars(data)
    pipe = data.to_markdown()
    if not html_first:
        assert "_html" not in vars(data) and "boxes" not in vars(data)
    assert pipe.startswith("|Area|Sales \\| €<br>Q1|Sales \\| €<br>Q2|\n|---|---|---|")
    assert "|East|A & **_B_**|<b>PDF</b>|\n||C<br>D||" in pipe
    assert "A &amp; B|&lt;b&gt;PDF&lt;/b&gt;" in data.to_markdown(clean=True)
    assert "|East|C<br>D||" in data.to_markdown(fill_empty=True)
    markup = data.to_html()
    assert '<th scope="col" colspan="2">Sales | €</th>' in markup
    assert '<th scope="row" rowspan="2">East</th>' in markup
    assert "A &amp; <strong><em>B</em></strong>" in markup
    assert "&lt;b&gt;PDF&lt;/b&gt;" in markup
    assert data.to_markdown() == pipe
    bbox, rendered, rows, cols, boxes, texts = data.as_tuple()
    assert (tuple(bbox), rendered, rows, cols) == (data.bbox, markup, 4, 3)
    assert texts[3] == [None, "C\nD", ""]
    texts[2][1] = "changed"
    boxes[2][1][0] = -200
    assert data.extract()[2][1] == "A & B"
    assert data.cell_boxes()[2][1][0] == 80
    assert data[:4] == (bbox, markup, 4, 3)
    assert data[-1] == data.extract()
    with pytest.raises(FrozenInstanceError):
        data.cells[0].text = "changed"


def test_native_markdown_avoids_repeated_pdf_reads(monkeypatch):
    with pymupdf.open() as doc:
        page = doc.new_page()
        page.insert_text((24, 60), "A & B")
        data = TableData((10, 10, 200, 90), (
            TableCell(0, 0, "Value", column_header=True),
            TableCell(1, 0, "A & B", (15, 39, 160, 79)),
        ))
        table = _LayoutTable(page, data)
        with patch.object(page, "get_textpage", wraps=page.get_textpage) as read:
            assert table.extract() == [["Value"], ["A & B"]]
            assert table.header.names == ["Value"]
            assert read.call_count == 0 and "_html" not in vars(data)
            first = table.to_markdown()
            assert "A & B" in first
            assert "A &amp; B" in table.to_markdown(clean=True)
            assert read.call_count == 1
            assert "_html" not in vars(data)
    assert table.to_markdown() == first
    assert table.to_html() == data.to_html()


def test_no_column_header_and_no_synthetic_fill():
    table = TableData((0, 0, 10, 10), (
        TableCell(0, 0, "Item", row_header=True),
        TableCell(0, 2, "10", column_header=False),
    ))
    assert table.to_markdown(fill_empty=True) == "||||\n|---|---|---|\n|Item||10|\n\n"
    assert '<th scope="row">Item</th>' in table.to_html()


@pytest.mark.parametrize("position", [dict(row=-1), dict(col=-1), dict(row_span=0), dict(col_span=-1)])
def test_invalid_anchors(position):
    options = dict(row=0, col=0, text="value")
    with pytest.raises(ValueError):
        TableCell(**(options | position))
