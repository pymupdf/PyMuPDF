"""Contract between Page.find_tables and a layout provider with cell results."""

from pathlib import Path
from types import SimpleNamespace

import pymupdf
import pytest


def _output():
    # Two cells in the same logical row have different baselines. Two
    # different rows have different left edges for the same logical column.
    rect = pymupdf.Rect(10, 10, 190, 150)
    boxes = [
        [(20, 15, 155, 35), None],
        [(22, 40, 65, 74), (110, 42, 165, 78)],
        [(24, 85, 66, 95), (113, 84, 162, 100)],
    ]
    text = [["Totals", None], ["A | B", "1"], ["C & D", "2"]]
    html = ('<table><tr><th colspan="2">Totals</th></tr>'
            '<tr><td>A | B</td><td>1</td></tr><tr><td>C &amp; D</td><td>2</td></tr></table>')
    return rect, html, 3, 2, boxes, text


def _provider(monkeypatch, outputs):
    provider = SimpleNamespace(page_table_outputs=lambda page: outputs)
    monkeypatch.setitem(pymupdf._optional_cache, "layout", provider)
    monkeypatch.setattr(pymupdf, "_get_layout", lambda page, **kwargs: [])
    monkeypatch.setattr(pymupdf, "_layout_enabled", True)


@pytest.mark.parametrize("options", [
    {"strategy": "lines_strict"},
    {"vertical_strategy": "lines_strict", "horizontal_strategy": "lines_strict"},
])
def test_strict_grid_bypasses_layout(monkeypatch, options):
    _provider(monkeypatch, [])

    def unexpected(*args, **kwargs):
        pytest.fail("explicit strict lines consulted the layout model")

    monkeypatch.setattr(pymupdf, "_get_layout", unexpected)
    with pymupdf.open() as doc:
        page = doc.new_page()
        for row in pymupdf.make_table((20, 20, 260, 140), rows=2, cols=2):
            for cell in row:
                page.draw_rect(cell)
                page.insert_text((cell.x0 + 5, cell.y0 + 20), "test")
        assert page.find_tables(**options)[0].extract() == [["test"] * 2] * 2


def test_recognized_sections_without_line_detection(monkeypatch):
    provider = pymupdf._optional_import("layout")
    if not hasattr(provider, "page_table_data") or not pymupdf._layout_enabled:
        pytest.skip("requires a complete cell provider")

    def unexpected(*args, **kwargs):
        pytest.fail("model table projection requested geometric reconstruction")

    for name in ("make_chars", "make_edges", "make_table_from_bbox"):
        monkeypatch.setattr(pymupdf.table, name, unexpected)
    source = Path(__file__).parent / "resources/test_4017.pdf"
    with pymupdf.open(source) as doc:
        page = doc[0]
        page.get_layout()
        normal = page.layout_information
        page.get_layout(return_raw=True)
        groups = page.layout_information
        assert normal == [g["group_bbox"][:4] + [g["class_name"]] for g in groups]
        assert len(page.find_tables().tables) == 7
        for group in groups:
            if "table_output" in group:
                data = group["table_output"]
                assert data.row_count == group["table_result"]["n_rows"]
                assert data.col_count == group["table_result"]["n_cols"]
                # ViGraph's raw output uses this spelling.
                assert all(0 <= i < len(group["indicies"])  # codespell:ignore
                           for c in group["table_cells"] for i in c.bbox_indices)


@pytest.mark.parametrize("mode", ["html", "markdown"])
def test_section_headings_render_once(mode):
    provider = pymupdf._optional_import("layout")
    if not hasattr(provider, "page_table_data") or not pymupdf._layout_enabled:
        pytest.skip("requires a complete cell provider")
    # The first 4LLM import disables quad corrections process-wide. Restore
    # the caller's setting before exercising the renderer, in either test order.
    previous = pymupdf.TOOLS.unset_quad_corrections()
    try:
        llm = pytest.importorskip("pymupdf4llm")
    finally:
        pymupdf.TOOLS.unset_quad_corrections(previous)
    source = Path(__file__).parent / "resources/test_4017.pdf"
    with pymupdf.open(source) as doc:
        md = llm.to_markdown(doc, table_output=mode, show_progress=False, use_ocr=False)
    assert md.count("Miscellaneous Information") == md.count("Account Balances") == 1
    assert md.index("Miscellaneous Information") < md.index("Aggregate Principal Balance")
    assert md.index("Totals") < md.index("Account Balances") < md.index("Interest Cash")


def test_complete_tables_preserve_logical_cells(monkeypatch):
    output = _output()
    _provider(monkeypatch, [output])

    def unexpected(*args, **kwargs):
        pytest.fail("completed tables must not run the geometric detector")

    monkeypatch.setattr(pymupdf.table, "make_chars", unexpected)
    monkeypatch.setattr(pymupdf.table, "make_edges", unexpected)
    monkeypatch.setattr(pymupdf.table.TableFinder, "get_edges", unexpected)
    with pymupdf.open() as doc:
        page = doc.new_page()
        finder = page.find_tables()
        assert isinstance(finder, pymupdf.table.TableFinder)
        tab = finder[0]
        assert isinstance(tab, pymupdf.table.Table)
        assert finder[-1] is tab
        assert tab.bbox == tuple(output[0])
        assert (tab.row_count, tab.col_count) == (3, 2)
        assert tab.cells == finder.cells == [c for row in output[4] for c in row if c]
        assert [r.cells for r in tab.rows] == output[4]
        assert tab.header.names == ["Totals", None]
        assert tab.extract() == output[5]
        assert tab.to_html() == output[1]
        assert "C &amp; D" in tab.to_markdown(clean=True)
        assert r"A \| B" in tab.to_markdown()
        tab.extract()[0][0] = "changed"
        tab.rows[0].cells[0] = None
        assert tab.extract() == output[5]
        assert tab.rows[0].cells == output[4][0]


def test_empty_layout_tables_are_authoritative(monkeypatch):
    _provider(monkeypatch, [])
    with pymupdf.open() as doc:
        page = doc.new_page()
        for row in pymupdf.make_table((20, 20, 260, 140), rows=2, cols=2):
            for cell in row:
                page.draw_rect(cell)
                page.insert_text((cell.x0 + 5, cell.y0 + 20), "test")
        found = page.find_tables()
        assert found.tables == found.cells == []
        with pytest.raises(IndexError):
            found[-1]
        assert page.find_tables(use_layout=False).tables
        monkeypatch.setattr(pymupdf, "_layout_enabled", False)
        assert page.find_tables().tables


@pytest.mark.parametrize("options", [
    {"strategy": "lines"}, {"vertical_strategy": "text"}, {"paths": []},
    {"clip": (0, 0, 150, 150)}, {"add_boxes": []}, {"add_lines": []},
    {"snap_y_tolerance": 2}, {"text_tolerance": 4}, {"use_layout": False},
    {"vertical_lines": [20, 80]}, {"refine": True},
])
def test_explicit_geometric_options_preserved(monkeypatch, options):
    _provider(monkeypatch, [_output()])
    with pymupdf.open() as doc:
        page = doc.new_page()
        assert page.find_tables(**options).tables == []


def test_union_keeps_borderless_table_and_refined_spans():
    out = _output()
    with pymupdf.open() as doc:
        page = doc.new_page()
        cells = [
            SimpleNamespace(row=i, col=j, row_end=i+1, col_span=2 if i == 0 else 1,
                            row_span=1, text=t, column_header=i == 0, row_header=False,
                            row_section=False)
            for i, row in enumerate(out[5]) for j, t in enumerate(row) if t is not None
        ]
        page.layout_information = [
            dict(class_name="table", group_bbox=list(out[0]), table_output=out, table_cells=cells)
        ]
        tab, = page.find_tables(union=True, refine=True).tables
        assert tab.to_html() == out[1]
        assert tab.extract() == out[5]
        assert tab.placements[0][0].colspan == 2
        assert tab.placements[0][0].tag == "th"
        assert tab.header_rows == 1
        assert not page.find_tables(use_layout=False, union=True).tables


def test_no_implicit_result_cache(monkeypatch):
    _provider(monkeypatch, [])
    calls = []

    def predict(page):
        if page.layout_information is None:
            calls.append(page.get_text())
            page.layout_information = []
        return []

    monkeypatch.setattr(pymupdf._optional_cache["layout"], "page_table_outputs", predict)
    with pymupdf.open() as doc:
        page = doc.new_page()
        page.find_tables()
        page.insert_text((20, 50), "new")
        page.find_tables()
        assert calls == ["", "new\n"]


def test_union_uses_original_glyph_heights(monkeypatch):
    output = _output()
    _provider(monkeypatch, [output])
    heights = []

    def predict(page, *, return_raw):
        assert return_raw
        heights.append(pymupdf.TOOLS.set_small_glyph_heights())
        return [dict(class_name="table", group_bbox=list(output[0]), table_output=output)]

    monkeypatch.setattr(pymupdf, "_get_layout", predict)
    with pymupdf.open() as doc:
        page = doc.new_page()
        before = pymupdf.TOOLS.set_small_glyph_heights()
        assert page.find_tables(union=True)[0].extract() == output[5]
        assert heights == [before]
        assert page.layout_information is None
        assert pymupdf.TOOLS.set_small_glyph_heights() == before


def test_provider_error_restores_page_state(monkeypatch):
    _provider(monkeypatch, [])

    def predict(page):
        page.layout_information = []
        raise RuntimeError("layout error")

    monkeypatch.setattr(pymupdf._optional_cache["layout"], "page_table_outputs", predict)
    with pymupdf.open() as doc:
        page = doc.new_page()
        assert page.find_tables() is None
        assert page.layout_information is None


def test_rotated_table_does_not_edit_document(monkeypatch):
    _provider(monkeypatch, [_output()])
    with pymupdf.open() as doc:
        page = doc.new_page()
        page.insert_text((50, 60), "original")
        page.set_rotation(90)
        before = (page.read_contents(), page.rotation, doc.xref_length())
        table = page.find_tables()[0]
        assert table.extract() == _output()[5]
        assert (page.read_contents(), page.rotation, doc.xref_length()) == before


def test_layout_chinese_tables(monkeypatch):
    if not pymupdf._layout_enabled or not pymupdf._layout_available():
        pytest.skip("layout disabled or unavailable")
    layout = pymupdf._optional_import("layout")
    if not hasattr(layout, "page_table_outputs"):
        pytest.skip("requires completed layout tables")
    path = Path(__file__).parent / "resources" / "chinese-tables.pdf"
    with pymupdf.open(path) as doc:
        page = doc[0]
        first, second = page.find_tables().tables
        assert (first.row_count, first.col_count) == (5, 5)
        assert first.header.names[0] == "年份"
        assert first.header.cells == first.rows[0].cells
        assert first.extract()[-1][:2] == ["2020", "AA+"]
        assert (second.row_count, second.col_count) == (12, 5)
        assert second.extract()[-1][-3:] == ["46,265.00", "46,265.00", "0.00"]
        assert page.layout_information is None
        outputs = layout.page_table_outputs(page)
        prepared = page.layout_information

        def unexpected(*args, **kwargs):
            pytest.fail("precomputed raw groups must not run inference again")

        monkeypatch.setattr(pymupdf, "_get_layout", unexpected)
        cached = page.find_tables().tables
        assert page.layout_information is prepared
        assert len(cached) == len(outputs) == 2
        for table, output in zip(cached, outputs):
            assert table.extract() == output[5]
            assert table.to_html() == output[1]


def test_layout_markdown_uses_predicted_spans_without_reading_pdf(monkeypatch):
    data = [["Area", "Sales | €", None], [None, "Q1", "Q2"],
            ["East", "A&B", "1"], [None, "C\nD", None]]
    bbox = (10, 10, 220, 120)
    boxes = [[bbox if s else None for s in row] for row in data]
    markup = '<table><tr><th rowspan="2">Area</th><th colspan="2">Sales | €</th></tr></table>'
    out = (bbox, markup, 4, 3, boxes, data)
    cells = [
        SimpleNamespace(row=i, col=j, row_end=i+span, row_span=span, col_span=width,
                        column_header=i < 2, row_header=i >= 2 and j == 0)
        for i, j, span, width in [(0,0,2,1), (0,1,1,2), (1,1,1,1), (1,2,1,1),
                                  (2,0,2,1), (2,1,1,1), (2,2,1,1), (3,1,1,1)]
    ]
    _provider(monkeypatch, [out])
    with pymupdf.open() as doc:
        page = doc.new_page()
        page.layout_information = [
            dict(class_name="table", group_bbox=bbox, table_output=out, table_cells=cells)
        ]
        tab = page.find_tables()[0]
    # The source page is closed. The model supplied the full table.
    title = "|Area|Sales \\| €<br>Q1|Sales \\| €<br>Q2|\n|---|---|---|\n"
    assert tab.to_markdown() == title + "|East|A&B|1|\n|East|C<br>D||\n\n"
    assert tab.to_markdown(clean=True, fill_empty=False) == (
        title + "|East|A&amp;B|1|\n||C<br>D||\n\n"
    )
    assert tab.extract() == data
    assert tab.to_html() == markup


def test_layout_markdown_does_not_use_row_label_as_column_header():
    cells = [SimpleNamespace(row=0, col=0, row_header=True, column_header=False,
                             col_span=1, row_span=1)]
    md = pymupdf.table._layout_table_markdown([["North", "7"], ["South", "8"]], cells)
    assert md == "|||\n|---|---|\n|North|7|\n|South|8|\n\n"


@pytest.mark.parametrize("depth", [0, 1, 2])
def test_layout_headers_in_pandas_and_markdown(depth):
    pytest.importorskip("pandas")
    box = (20, 30, 220, 130)
    values = [["Year", None], ["Q1", "Q2"], ["10", "20"]]
    boxes = [[box if value else None for value in row] for row in values]
    cells = [
        SimpleNamespace(row=r, col=c, column_header=r < depth, row_header=False,
                        row_span=1, col_span=2 if r == 0 else 1)
        for r, row in enumerate(values) for c, value in enumerate(row) if value
    ]
    with pymupdf.open() as doc:
        page = doc.new_page()
        table = pymupdf.table._LayoutTable(page, (box, "", 3, 2, boxes, values), cells)
    assert table.header_rows == depth
    assert table.extract() == values
    frame = table.to_pandas()
    assert frame.shape == (3 - depth, 2)
    assert frame.iloc[0, 0] == values[depth][0]
    if depth == 0:
        assert table.header.bbox is None
        assert list(frame.columns) == ["Col0", "Col1"]
        assert table.to_markdown().startswith("|||\n|---|---|\n|Year|Year|")
    if depth == 2:
        assert list(frame.columns) == ["Year\nQ1", "Year\nQ2"]
        assert table.to_markdown().startswith("|Year<br>Q1|Year<br>Q2|")


def test_layout_placements_keep_real_gaps():
    box = (20, 30, 220, 130)
    values = [[None, "Title", None], ["Region", "Q1", "Q2"], [None, None, "10"]]
    boxes = [[box if value else None for value in row] for row in values]
    cells = [
        SimpleNamespace(row=r, col=c, text=value, column_header=r < 2 and value != "Region",
                        row_header=value == "Region", row_section=False,
                        row_span=2 if value == "Region" else 1, col_span=2 if value == "Title" else 1)
        for r, row in enumerate(values) for c, value in enumerate(row) if value
    ]
    with pymupdf.open() as doc:
        table = pymupdf.table._LayoutTable(doc.new_page(), (box, "", 3, 3, boxes, values), cells)
        table._set_placements(cells)
        assert [[c.text for c in row] for row in table.placements] == [
            ["", "Title"], ["Region", "Q1", "Q2"], ["", "10"]
        ]
        assert table.placements[0][1].colspan == 2
        assert table.placements[1][0].rowspan == 2
        assert pymupdf.table._refine_placement_grid_width(table.placements) == table.col_count


def test_model_styles_are_not_inferred_from_literal_pdf_tags():
    data = [["Key", "Value"], ["x|y", "<code>plain</code>"]]
    cell = SimpleNamespace(row=1, col=0, row_span=1, col_span=1,
                           column_header=None, row_header=None, text="x|y",
                           inline_html="<strong><code>x|y</code></strong>")
    md = pymupdf.table._layout_table_markdown(data, [cell])
    assert r"|**`x\|y`**|<code>plain</code>|" in md
    assert "**" not in pymupdf.table._layout_table_markdown(data, [cell], clean=True)
    assert data[1] == ["x|y", "<code>plain</code>"]
