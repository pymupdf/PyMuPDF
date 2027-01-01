"""
Copyright (C) 2023 Artifex Software, Inc.

This file is part of PyMuPDF.

PyMuPDF is free software: you can redistribute it and/or modify it under the
terms of the GNU Affero General Public License as published by the Free
Software Foundation, either version 3 of the License, or (at your option)
any later version.

PyMuPDF is distributed in the hope that it will be useful, but WITHOUT ANY
WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS
FOR A PARTICULAR PURPOSE. See the GNU Affero General Public License for more
details.

You should have received a copy of the GNU Affero General Public License
along with MuPDF. If not, see <https://www.gnu.org/licenses/agpl-3.0.en.html>

Alternative licensing terms are available from the licensor.
For commercial licensing, see <https://www.artifex.com/> or contact
Artifex Software, Inc., 39 Mesa Street, Suite 108A, San Francisco,
CA 94129, USA, for further information.

---------------------------------------------------------------------

Immutable logical table cells shared by the layout and document APIs.

Spans are half-open ranges on the logical grid. Only an anchor owns a
value. A covered position, a genuine gap and an empty anchor are distinct.
This module has no dependency on a layout provider or a live PDF page.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from functools import cached_property
import html
from typing import Any


_INLINE = (
    ("bold", "strong", "**"),
    ("italic", "em", "_"),
    ("underline", "u", None),
    ("strike", "s", "~~"),
    ("mono", "code", "`"),
    ("sup", "sup", None),
    ("highlight", "mark", None),
)


@dataclass(frozen=True, slots=True)
class CellTextSpan:
    """A piece of cell text with uniform formatting, before escaping."""

    text: str
    bold: bool = False
    italic: bool = False
    underline: bool = False
    strike: bool = False
    mono: bool = False
    sup: bool = False
    highlight: bool = False

    @property
    def styled(self):
        return (self.bold or self.italic or self.underline or self.strike
                or self.mono or self.sup or self.highlight)

    def render(self, *, markdown=False):
        core = self.text.strip()
        if not core:
            return self.text
        result = core if markdown else html.escape(core)
        for attr, tag, marker in reversed(_INLINE):
            if getattr(self, attr):
                if markdown and marker:
                    result = marker + result + marker
                else:
                    result = f"<{tag}>{result}</{tag}>"
        left = self.text[:len(self.text) - len(self.text.lstrip())]
        right = self.text[len(self.text.rstrip()):]
        return left + result + right


@dataclass(frozen=True, slots=True)
class TableCell:
    """A normalized anchor, with optional page coordinates and inline styling."""

    row: int
    col: int
    text: str
    bbox: tuple | None = None
    row_span: int = 1
    col_span: int = 1
    column_header: bool | None = None
    row_header: bool | None = None
    row_section: bool | None = None
    fillable: bool | None = None
    spans: tuple[CellTextSpan, ...] = ()

    def __post_init__(self):
        if min(self.row, self.col) < 0 or min(self.row_span, self.col_span) < 1:
            raise ValueError("Invalid table cell position or span")
        if self.bbox is not None and not isinstance(self.bbox, tuple):
            object.__setattr__(self, "bbox", tuple(map(float, self.bbox)))
        if not isinstance(self.spans, tuple):
            object.__setattr__(self, "spans", tuple(self.spans))

    def content(self, *, markdown=False):
        if self.spans:
            return "".join(s.render(markdown=markdown) for s in self.spans).strip()
        return self.text if markdown else html.escape(self.text.strip())


@dataclass(frozen=True)
class TableData(Sequence):
    """Detached table. The six legacy values are also available by index.

    The HTML, boxes and text matrices are independent lazy projections.
    Each mutable public result is a fresh snapshot.
    """

    bbox: tuple
    cells: tuple[TableCell, ...]

    def __post_init__(self):
        if not self.cells:
            raise ValueError("Empty table")
        object.__setattr__(self, "bbox", tuple(self.bbox))
        object.__setattr__(self, "cells", tuple(self.cells))

    @cached_property
    def row_count(self):
        return max(c.row + c.row_span for c in self.cells)

    @cached_property
    def col_count(self):
        return max(c.col + c.col_span for c in self.cells)

    def _matrix(self, attr):
        rows = [[None] * self.col_count for _ in range(self.row_count)]
        for cell in self.cells:
            rows[cell.row][cell.col] = getattr(cell, attr)
        return tuple(map(tuple, rows))

    @cached_property
    def texts(self):
        return self._matrix("text")

    @cached_property
    def boxes(self):
        return self._matrix("bbox")

    def extract(self):
        return [list(row) for row in self.texts]

    def cell_boxes(self):
        return [[None if box is None else list(box) for box in row] for row in self.boxes]

    @cached_property
    def _html(self):
        return render_cells(self.cells, merge_spans=True, mark_header_holes=True,
                            cell_html=TableCell.content)

    def to_html(self):
        return self._html

    def to_markdown(self, *, fill_empty=False, clean=False):
        rows = self.texts
        if clean:
            rows = [[html.escape(t) if t is not None else None for t in row] for row in rows]
        return _layout_table_markdown(rows, self.cells, fill_empty=fill_empty, clean=clean)

    def _rect(self):
        from pymupdf import Rect
        return Rect(self.bbox)

    def as_tuple(self):
        return (self._rect(), self.to_html(), self.row_count, self.col_count,
                self.cell_boxes(), self.extract())

    def __len__(self):
        return 6

    def __getitem__(self, key):
        if isinstance(key, slice):
            return tuple(self[i] for i in range(*key.indices(6)))
        return (self._rect, self.to_html, lambda: self.row_count, lambda: self.col_count,
                self.cell_boxes, self.extract)[key]()


def _layout_header_depth(cells):
    """Count leading column header rows. Row labels do not start a header."""
    if not any(c.column_header is not None or c.row_header is not None for c in cells):
        return 1  # Older providers have no header flags.
    headers = {r for c in cells if c.column_header
               for r in range(c.row, c.row + c.row_span)}
    depth = 0
    while depth in headers:
        depth += 1
    return depth


def _layout_column_names(rows, cells, depth, separator):
    if not depth:
        return [""] * len(rows[0])
    if depth == 1:
        return list(rows[0])
    headings = [list(row) for row in rows[:depth]]
    for c in cells:
        if c.row < depth - 1 and c.col_span > 1:
            for col in range(c.col + 1, c.col + c.col_span):
                if not headings[c.row][col]:
                    headings[c.row][col] = headings[c.row][c.col]
    return [separator.join(filter(None, col)) for col in zip(*headings)]


def _layout_inline_markdown(markup):
    """Translate the provider's inline tags before unescaping literal PDF text."""
    for tag, marker in (("strong", "**"), ("em", "_"), ("code", "`"), ("s", "~~")):
        markup = markup.replace(f"<{tag}>", marker).replace(f"</{tag}>", marker)
    return html.unescape(markup)


def _layout_table_markdown(texts, cells=(), *, fill_empty=False, clean=False):
    """Project the model grid into a pipe table without reading the page again."""
    def escape(text):
        text = text or ""
        return text.replace("|", r"\|").replace("\r\n", "\n").replace("\r", "\n").replace("\n", "<br>")

    rows = [[escape(value) for value in row] for row in texts]
    if not clean:
        for c in cells:
            if isinstance(c, TableCell):
                if any(span.styled for span in c.spans) and texts[c.row][c.col] == c.text:
                    rows[c.row][c.col] = escape(c.content(markdown=True))
                continue
            # Compatibility with older providers carrying resolved HTML.
            markup = getattr(c, "inline_html", None)
            if markup and texts[c.row][c.col] == c.text:
                rows[c.row][c.col] = escape(_layout_inline_markdown(markup))
    depth = _layout_header_depth(cells)
    heading = _layout_column_names(rows, cells, depth, "<br>")
    if fill_empty:
        for c in cells:
            if c.row < depth or c.col_span == c.row_span == 1:
                continue
            for r in range(c.row, c.row + c.row_span):
                for j in range(c.col, c.col + c.col_span):
                    if texts[r][j] is None:
                        rows[r][j] = rows[c.row][c.col]
    rows[:depth] = [heading, ["---"] * len(heading)]
    return "".join("|" + "|".join(row) + "|\n" for row in rows) + "\n"


def _cell_content(cell: Any, cell_html=None) -> str:
    """Escaped html of one cell: the styled text when cell_html gives it,
    otherwise the plain cell text."""
    if cell_html is not None:
        h = cell_html(cell)
        if h is not None:
            return h
    return html.escape(cell.text.strip())


def _is_cell_level(cells: list[Any]) -> bool:
    """True if every cell has a unique anchor and no two cells overlap."""
    seen = set()
    for c in cells:
        rs = max(1, getattr(c, "row_span", 1))
        cs = max(1, getattr(c, "col_span", 1))
        for r in range(c.row, c.row + rs):
            for k in range(c.col, c.col + cs):
                if (r, k) in seen:
                    return False
                seen.add((r, k))
    return True


def _render_table_spans(cells: list[Any], mark_header_holes: bool = False,
                        cell_html=None) -> str:
    """HTML table with rowspan / colspan (cells must pass _is_cell_level).
    mark_header_holes: a hole in a header row is written as an empty <th>."""
    n_rows = max(c.row + max(1, getattr(c, "row_span", 1)) for c in cells)
    n_cols = max(c.col + max(1, getattr(c, "col_span", 1)) for c in cells)
    has_flags = any(getattr(c, "column_header", None) is not None
                    or getattr(c, "row_header", None) is not None for c in cells)

    anchor: dict = {}
    covered = [[False] * n_cols for _ in range(n_rows)]
    for c in cells:
        anchor[(c.row, c.col)] = c
        for r in range(c.row, c.row + max(1, getattr(c, "row_span", 1))):
            for k in range(c.col, c.col + max(1, getattr(c, "col_span", 1))):
                covered[r][k] = True

    hdr_rows = set()
    if mark_header_holes and has_flags:
        for c in cells:
            if getattr(c, "column_header", None) and not getattr(c, "row_header", None):
                hdr_rows.update(range(c.row, c.row + max(1, getattr(c, "row_span", 1))))

    def _tag(cell, r: int) -> str:
        if has_flags:
            if cell is None and r in hdr_rows:
                return "th scope=\"col\""
            if cell is not None and getattr(cell, "column_header", None):
                return "th scope=\"col\""
            if cell is not None and getattr(cell, "row_header", None):
                return "th scope=\"row\""
            return "td"
        return "th" if r == 0 else "td"

    lines = ["<table>"]
    for r in range(n_rows):
        lines.append("  <tr>")
        for k in range(n_cols):
            cell = anchor.get((r, k))
            if cell is None:
                if not covered[r][k]:           # hole in the grid
                    tag = _tag(None, r)
                    lines.append(f"    <{tag}></{tag.split()[0]}>")
                continue
            tag = _tag(cell, r)
            attrs = ""
            rs = max(1, getattr(cell, "row_span", 1))
            cs = max(1, getattr(cell, "col_span", 1))
            if rs > 1:
                attrs += f' rowspan="{rs}"'
            if cs > 1:
                attrs += f' colspan="{cs}"'
            text = _cell_content(cell, cell_html)
            lines.append(f"    <{tag}{attrs}>{text}</{tag.split()[0]}>")
        lines.append("  </tr>")
    lines.append("</table>")
    return "\n".join(lines)


def render_cells(cells: list[Any], merge_spans: bool = True,
                  mark_header_holes: bool = False,
                  cell_html=None) -> str:
    """
    Renders table cells into an HTML table.

    cell_html: optional callable(cell) -> html string or None. A string is
    written as the content of the cell (it must be escaped already, with
    inline style tags); None writes the plain cell text.

    Spans:
      * merge_spans=True and the cells are cell level (every cell has its
        own (row, col) anchor and the covered areas do not overlap, as
        ViGraphTable returns them): merged cells are written with
        rowspan / colspan and the covered positions are not written.
      * Otherwise (merge_spans=False, or bbox level cells of the other
        grid extractors): merged cells are replicated across all spanned
        positions (text and header flags).

    Header cells:
      * If the cells carry header flags (CellInfo.column_header /
        row_header, filled by ViGraphTable; None = unknown), a cell with
        column_header is written as <th scope="col"> and one with
        row_header as <th scope="row">.  Every other cell is <td>.  A
        table without any column_header cell therefore has no header row.
      * Without header flags (other grid extractors) row 0 is the header
        row (th), the remaining rows are data rows (td).
    """
    if not cells:
        return ""

    if merge_spans and _is_cell_level(cells):
        return _render_table_spans(cells, mark_header_holes,
                                                cell_html)

    n_rows = max(c.row + (c.row_span if hasattr(c, "row_span") else 1) for c in cells)
    n_cols = max(c.col + (c.col_span if hasattr(c, "col_span") else 1) for c in cells)

    grid: list[list[str]] = [[""] * n_cols for _ in range(n_rows)]
    col_hdr = [[False] * n_cols for _ in range(n_rows)]
    row_hdr = [[False] * n_cols for _ in range(n_rows)]
    has_flags = any(getattr(c, "column_header", None) is not None
                    or getattr(c, "row_header", None) is not None for c in cells)
    hole = [[True] * n_cols for _ in range(n_rows)]

    for cell in cells:
        r_start = cell.row
        c_start = cell.col
        r_span  = getattr(cell, "row_span", 1)
        c_span  = getattr(cell, "col_span", 1)
        text    = _cell_content(cell, cell_html)
        is_col  = bool(getattr(cell, "column_header", None))
        is_row  = bool(getattr(cell, "row_header", None))
        for r in range(r_start, r_start + r_span):
            for c in range(c_start, c_start + c_span):
                if 0 <= r < n_rows and 0 <= c < n_cols:
                    hole[r][c] = False
                    col_hdr[r][c] = col_hdr[r][c] or is_col
                    row_hdr[r][c] = row_hdr[r][c] or is_row
                    if text:
                        prev = grid[r][c]
                        grid[r][c] = (prev + " " + text).strip() if prev else text

    if mark_header_holes and has_flags:
        for r in range(n_rows):
            if any(col_hdr[r]):
                for c in range(n_cols):
                    if hole[r][c]:
                        col_hdr[r][c] = True

    def _tag(r: int, c: int) -> str:
        if has_flags:
            if col_hdr[r][c]:
                return "th scope=\"col\""
            if row_hdr[r][c]:
                return "th scope=\"row\""
            return "td"
        return "th" if r == 0 else "td"

    lines = ["<table>"]
    for r in range(n_rows):
        lines.append("  <tr>")
        for c in range(n_cols):
            tag = _tag(r, c)
            lines.append(f"    <{tag}>{grid[r][c]}</{tag.split()[0]}>")
        lines.append("  </tr>")
    lines.append("</table>")
    return "\n".join(lines)
