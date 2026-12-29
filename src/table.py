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
Portions of this code have been ported from pdfplumber, see
https://pypi.org/project/pdfplumber/.

The ported code is under the following MIT license:

---------------------------------------------------------------------
The MIT License (MIT)

Copyright (c) 2015, Jeremy Singer-Vine

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
---------------------------------------------------------------------
Also see here: https://github.com/jsvine/pdfplumber/blob/stable/LICENSE.txt
---------------------------------------------------------------------

The porting mainly pertains to files "table.py" and relevant parts of
"utils/text.py" within pdfplumber's repository on Github.
With respect to "text.py", we have removed functions or features that are not
used by table processing. Examples are:

* the text search function
* simple text extraction
* text extraction by lines

Original pdfplumber code does neither detect, nor identify table headers.
This PyMuPDF port adds respective code to the 'Table' class as method '_get_header'.
This is implemented as new class TableHeader with the properties:
* bbox: A tuple for the header's bbox
* cells: A tuple for each bbox of a column header
* names: A list of strings with column header text
* external: A bool indicating whether the header is outside the table cells.

"""

import inspect
import itertools
import string
import html
from collections.abc import Sequence
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass
from operator import itemgetter
import weakref
import pymupdf
from pymupdf import mupdf

# The opt-in refine, cell-span and layout-union stages live in sibling modules,
# re-imported here to keep the public pymupdf.table.* surface unchanged.
# _table_union imports find_tables back from this module, so it is imported
# lazily inside find_tables() instead, to avoid an import cycle.
from pymupdf._table_refine import (
    refine_grid_structure,
    refine_grid_rows,
    _refine_cells_to_grid,
    _refine_grid_to_cells,
    _refine_page_words,
)
from pymupdf._table_data import (
    TableData,
    _layout_header_depth,
    _layout_column_names,
    _layout_table_markdown,
)
from pymupdf._table_spans import (
    resolve_spans,
    SpanCell,
    _span_select_words_in_rect,
    _span_word_line_tuple,
    _span_words_to_line_text,
)
# Header semantics and HTML serialization live in the _table_headers sibling.
from pymupdf._table_headers import (
    HeaderRegion,
    extend_header_leaf_labels,
    find_header_region,
    collapse_cell_ws,
    render_table_html,
)

# Public re-exports used by callers of pymupdf.table.
from pymupdf._table_data import CellTextSpan, TableCell  # noqa: F401  # pylint: disable=unused-import
from pymupdf._table_refine import refine_grid  # noqa: F401  # pylint: disable=unused-import

# -------------------------------------------------------------------
# Start of PyMuPDF interface code
# -------------------------------------------------------------------

# pylint: disable=no-name-in-module

_EDGES_VAR = ContextVar("pymupdf_table_edges", default=None)
_CHARS_VAR = ContextVar("pymupdf_table_chars", default=None)


def _get_table_drawings(page, *, native=False):
    """The page's vector drawings, shared within one find_tables() call.

    One call reads them up to ``1 + 2T`` times -- once to build edges, and once
    per refined table for shaded rows and for border lines -- and each read walks
    the whole content stream. find_tables() therefore puts an empty cache on the
    page for the duration of the call and removes it again, so nothing outlives
    the call: a page whose content stream is rewritten between calls cannot be
    served a stale extraction. Calling the public refine helpers directly, with
    no find_tables() around them, extracts afresh exactly as before.

    ``native=True`` returns per-path copies of the mutated members: make_edges
    extends path rects, normalizes rectangle items and appends a closing line, so
    the other consumers must not see its edits. Point and Quad values stay shared
    because make_edges only reads them.
    """
    cache = getattr(page, "_table_drawings_cache", None)
    if cache is None:
        paths = page.get_drawings()
    else:
        if not cache:
            cache.append(page.get_drawings())
        paths = cache[0]
    if not native:
        return paths
    return [
        dict(
            path,
            rect=pymupdf.Rect(path["rect"]),
            items=[
                (item[0], pymupdf.Rect(item[1]), *item[2:]) if item[0] == "re" else item
                for item in path["items"]
            ],
        )
        for path in paths
    ]


class _TableStateList:
    """List-like proxy for per-call table extraction state."""

    def __init__(self, var):
        self._var = var

    def _list(self):
        value = self._var.get()
        if value is None:
            value = []
            self._var.set(value)
        return value

    def append(self, item):
        return self._list().append(item)

    def clear(self):
        return self._list().clear()

    def extend(self, items):
        return self._list().extend(items)

    def __bool__(self):
        return bool(self._list())

    def __getitem__(self, item):
        return self._list()[item]

    def __iter__(self):
        return iter(self._list())

    def __len__(self):
        return len(self._list())

    def __setitem__(self, key, value):
        self._list()[key] = value


EDGES = _TableStateList(_EDGES_VAR)  # vector graphics from PyMuPDF
CHARS = _TableStateList(_CHARS_VAR)  # text characters from PyMuPDF
TEXT_BOLD = mupdf.FZ_STEXT_BOLD
TEXT_STRIKEOUT = mupdf.FZ_STEXT_STRIKEOUT

FLAGS = (
    0
    | pymupdf.TEXTFLAGS_TEXT
    | pymupdf.TEXT_COLLECT_STYLES
    | pymupdf.TEXT_MEDIABOX_CLIP
)
def textpage_flags():
    if pymupdf._layout_available() and pymupdf._layout_enabled:
        return FLAGS | pymupdf.TEXT_ACCURATE_BBOXES
    return FLAGS

# needed by mupdf function fz_find_table_within_bounds().
TABLE_DETECTOR_FLAGS = (
    0
    | pymupdf.TEXT_ACCURATE_BBOXES
    | pymupdf.TEXT_SEGMENT
    | pymupdf.TEXT_COLLECT_VECTORS
    | pymupdf.TEXT_MEDIABOX_CLIP
)
white_spaces = set(string.whitespace)  # for checking white space only cells


def rect_in_rect(inner, outer):
    """Check whether rectangle 'inner' is fully inside rectangle 'outer'."""
    return (
        1
        and inner[0] >= outer[0]
        and inner[1] >= outer[1]
        and inner[2] <= outer[2]
        and inner[3] <= outer[3]
    )


def chars_in_rect(CHARS, rect):
    """Check whether any of the chars in CHAR are inside rectangle 'rect'."""
    # NB: 'rect' (e.g. from page.get_drawings()) and c["x0"]/c["x1"] are in
    # top-down page space; c["top"]/c["bottom"] are the top-down counterparts
    # of c["y0"]/c["y1"], which are in PDF-native (bottom-up) space instead.
    return any(
        1
        and rect[0] <= c["x0"]
        and c["x1"] <= rect[2]
        and rect[1] <= c["top"]
        and rect[3] >= c["bottom"]
        for c in CHARS
    )


def _iou(r1, r2):
    """Compute intersection over union of two rectangles."""
    ix = max(0, min(r1[2], r2[2]) - max(r1[0], r2[0]))
    iy = max(0, min(r1[3], r2[3]) - max(r1[1], r2[1]))
    intersection = ix * iy  # intersection area
    if not intersection:
        return 0
    area1 = (r1[2] - r1[0]) * (r1[3] - r1[1])
    area2 = (r2[2] - r2[0]) * (r2[3] - r2[1])
    return intersection / (area1 + area2 - intersection)


def intersects_words_h(bbox, y, word_rects) -> bool:
    """Check whether any of the words in bbox are cut through by
    horizontal line y.
    """
    return any(r.y0 < y < r.y1 for r in word_rects if rect_in_rect(r, bbox))


def get_table_dict_from_rect(textpage, rect):
    """Extract MuPDF table structure information from a given rectangle."""
    table_dict = {}
    pymupdf.extra.make_table_dict(textpage.this.m_internal, table_dict, rect)
    return table_dict


def make_table_from_bbox(textpage, word_rects, rect):
    """Detect table structure within a given rectangle."""
    cells = []  # table cells as (x0,y0,x1,y1) tuples

    # calls fz_find_table_within_bounds
    block = get_table_dict_from_rect(textpage, rect)
    # No table structure found if not a grid block
    if block.get("type") != mupdf.FZ_STEXT_BLOCK_GRID:
        return cells
    bbox = pymupdf.Rect(block["bbox"])  # resulting table bbox

    # lists of (pos,uncertainty) tuples
    xpos = sorted(block["xpos"], key=lambda x: x[0])
    ypos = sorted(block["ypos"], key=lambda y: y[0])

    # maximum uncertainties in x and y directions
    xmaxu, ymaxu = block["max_uncertain"]

    # Modify ypos to remove uncertain positions, and y positions
    # that cut through words.
    nypos = []
    for y, yunc in ypos:
        if yunc > 0:  # allow no uncertain y values
            continue
        if intersects_words_h(bbox, y, word_rects):
            continue  # allow no y that cuts through words
        if nypos and (y - nypos[-1] < 3):
            nypos[-1] = y  # snap close positions
        else:
            nypos.append(y)

    # New max y uncertainty: 35% of remaining y positions.
    # Omit x positions that intersect too many words, otherwise
    # only remove x for the affected cells.
    ymaxu = max(0, round((len(nypos) - 2) * 0.35))

    # Exclude x positions with too high uncertainty
    # (we allow more uncertainty in x direction)
    nxpos = [x[0] for x in xpos if x[1] <= ymaxu]
    if bbox.x1 > nxpos[-1] + 3:
        nxpos.append(bbox.x1)  # ensure right table border

    # Compose cells from the remaining x and y positions.
    for i in range(len(nypos) - 1):
        row_box = pymupdf.Rect(bbox.x0, nypos[i], bbox.x1, nypos[i + 1])
        # Sub-select words in this row and sort them by left coordinate
        row_words = sorted(
            [r for r in word_rects if rect_in_rect(r, row_box)], key=lambda r: r.x0
        )
        # Sub-select x values that do not cut through words
        this_xpos = [x for x in nxpos if not any(r.x0 < x < r.x1 for r in row_words)]
        for j in range(len(this_xpos) - 1):
            cell = pymupdf.Rect(this_xpos[j], nypos[i], this_xpos[j + 1], nypos[i + 1])
            if not cell.is_empty:  # valid cell
                cells.append(tuple(cell))
    # Add new table to TableFinder tables
    return cells


def extract_cells(textpage, cell, markdown=False, *, clean=False):
    """Extract text from a rect-like 'cell' as plain or MD styled text.

    This function should ultimately be used to extract text from a table cell.
    Markdown output will only work correctly if extraction flag bit
    TEXT_COLLECT_STYLES is set.

    Args:
        textpage: A PyMuPDF TextPage object. Must have been created with
            TEXTFLAGS_TEXT | TEXT_COLLECT_STYLES.
        cell: A tuple (x0, y0, x1, y1) defining the cell's bbox.
        markdown: If True, return text formatted for Markdown.
        clean: With markdown=True, HTML-escape source text without escaping
            generated line breaks and formatting.

    Returns:
        A string with the text extracted from the cell.
    """
    return _cell_text(textpage.extractRAWDICT()["blocks"], cell, markdown, clean)


def _cell_text(blocks, cell, markdown, clean):
    return _compose_cell(_cell_fragments(blocks, cell), markdown, clean)


def _cell_fragments(blocks, cell):
    """Select each PDF character once, independent of output formatting."""
    cell_rect = pymupdf.Rect(cell)
    for block in blocks:
        if block["type"] != 0:
            continue
        block_bbox = block["bbox"]
        if (
            0
            or block_bbox[0] > cell[2]
            or block_bbox[2] < cell[0]
            or block_bbox[1] > cell[3]
            or block_bbox[3] < cell[1]
        ):
            continue  # skip block outside cell
        for line in block["lines"]:
            lbbox = line["bbox"]
            if (
                0
                or lbbox[0] > cell[2]
                or lbbox[2] < cell[0]
                or lbbox[1] > cell[3]
                or lbbox[3] < cell[1]
            ):
                continue  # skip line outside cell

            yield None  # a possible line break, even for an empty line

            # strikeout detection only works with horizontal text
            horizontal = line["dir"] == (0, 1) or line["dir"] == (1, 0)

            for span in line["spans"]:
                sbbox = span["bbox"]
                if (
                    0
                    or sbbox[0] > cell[2]
                    or sbbox[2] < cell[0]
                    or sbbox[1] > cell[3]
                    or sbbox[3] < cell[1]
                ):
                    continue  # skip spans outside cell

                # only include chars with more than 50% bbox overlap.
                # A char with an empty bbox (e.g. second character of an expanded
                # ligature with quad corrections unset, or a zero-width combining mark)
                # has no area; fall back to testing if its origin is inside the cell:
                # issue #5185.
                span_text = ""
                for char in span["chars"]:
                    this_char = char["c"]
                    bbox = pymupdf.Rect(char["bbox"])
                    if bbox.is_empty:
                        in_cell = pymupdf.Point(char["origin"]) in cell_rect
                    else:
                        in_cell = abs(bbox & cell_rect) > 0.5 * abs(bbox)

                    if in_cell:
                        span_text += this_char
                    elif this_char in white_spaces:
                        span_text += " "

                if not span_text:
                    continue  # skip empty span

                yield span_text, span, horizontal


def _compose_cell(fragments, markdown, clean):
    text = ""
    for fragment in fragments:
        if fragment is None:
            if text:
                text += "<br>" if markdown else "\n"
            continue
        span_text, span, horizontal = fragment
        if not markdown:  # no MD styling
            text += span_text
            continue

        prefix = ""
        suffix = ""
        if horizontal and span["char_flags"] & TEXT_STRIKEOUT:
            prefix += "~~"
            suffix = "~~" + suffix
        if span["char_flags"] & TEXT_BOLD:
            prefix += "**"
            suffix = "**" + suffix
        if span["flags"] & pymupdf.TEXT_FONT_ITALIC:
            prefix += "_"
            suffix = "_" + suffix
        if span["flags"] & pymupdf.TEXT_FONT_MONOSPACED:
            prefix += "`"
            suffix = "`" + suffix

        if len(span["chars"]) > 2:
            span_text = span_text.rstrip()

        # Escape source text before it is combined with generated markup.
        if clean:
            span_text = html.escape(span_text)

        # if span continues previous styling: extend cell text
        if (ls := len(suffix)) and text.endswith(suffix):
            text = text[:-ls] + span_text + suffix
        else:  # append the span with new styling
            if not span_text.strip():
                text += " "
            else:
                text += prefix + span_text + suffix

    return text.strip()


# -------------------------------------------------------------------
# End of PyMuPDF interface code
# -------------------------------------------------------------------


class UnsetFloat(float):
    pass


NON_NEGATIVE_SETTINGS = [
    "snap_tolerance",
    "snap_x_tolerance",
    "snap_y_tolerance",
    "join_tolerance",
    "join_x_tolerance",
    "join_y_tolerance",
    "edge_min_length",
    "min_words_vertical",
    "min_words_horizontal",
    "intersection_tolerance",
    "intersection_x_tolerance",
    "intersection_y_tolerance",
]


TABLE_STRATEGIES = ["lines", "lines_strict", "text", "explicit"]
UNSET = UnsetFloat(0)
DEFAULT_SNAP_TOLERANCE = 3
DEFAULT_JOIN_TOLERANCE = 3
DEFAULT_MIN_WORDS_VERTICAL = 3
DEFAULT_MIN_WORDS_HORIZONTAL = 1
DEFAULT_X_TOLERANCE = 3
DEFAULT_Y_TOLERANCE = 3
DEFAULT_X_DENSITY = 7.25
DEFAULT_Y_DENSITY = 13
bbox_getter = itemgetter("x0", "top", "x1", "bottom")


LIGATURES = {
    "ﬀ": "ff",
    "ﬃ": "ffi",
    "ﬄ": "ffl",
    "ﬁ": "fi",
    "ﬂ": "fl",
    "ﬆ": "st",
    "ﬅ": "st",
}


def to_list(collection) -> list:
    if isinstance(collection, list):
        return collection
    elif isinstance(collection, Sequence):
        return list(collection)
    elif hasattr(collection, "to_dict"):
        res = collection.to_dict("records")  # pragma: nocover
        return res
    else:
        return list(collection)


class TextMap:
    """
    A TextMap maps each unicode character in the text to an individual `char`
    object (or, in the case of layout-implied whitespace, `None`).
    """

    def __init__(self, tuples=None) -> None:
        self.tuples = tuples
        self.as_string = "".join(map(itemgetter(0), tuples))

    def match_to_dict(
        self,
        m,
        main_group: int = 0,
        return_groups: bool = True,
        return_chars: bool = True,
    ) -> dict:
        subset = self.tuples[m.start(main_group) : m.end(main_group)]
        chars = [c for (text, c) in subset if c is not None]
        x0, top, x1, bottom = objects_to_bbox(chars)

        result = {
            "text": m.group(main_group),
            "x0": x0,
            "top": top,
            "x1": x1,
            "bottom": bottom,
        }

        if return_groups:
            result["groups"] = m.groups()

        if return_chars:
            result["chars"] = chars

        return result


class WordMap:
    """
    A WordMap maps words->chars.
    """

    def __init__(self, tuples) -> None:
        self.tuples = tuples

    def to_textmap(
        self,
        layout: bool = False,
        layout_width=0,
        layout_height=0,
        layout_width_chars: int = 0,
        layout_height_chars: int = 0,
        x_density=DEFAULT_X_DENSITY,
        y_density=DEFAULT_Y_DENSITY,
        x_shift=0,
        y_shift=0,
        y_tolerance=DEFAULT_Y_TOLERANCE,
        use_text_flow: bool = False,
        presorted: bool = False,
        expand_ligatures: bool = True,
    ) -> TextMap:
        """
        Given a list of (word, chars) tuples (i.e., a WordMap), return a list of
        (char-text, char) tuples (i.e., a TextMap) that can be used to mimic the
        structural layout of the text on the page(s), using the following approach:

        - Sort the words by (doctop, x0) if not already sorted.

        - Calculate the initial doctop for the starting page.

        - Cluster the words by doctop (taking `y_tolerance` into account), and
          iterate through them.

        - For each cluster, calculate the distance between that doctop and the
          initial doctop, in points, minus `y_shift`. Divide that distance by
          `y_density` to calculate the minimum number of newlines that should come
          before this cluster. Append that number of newlines *minus* the number of
          newlines already appended, with a minimum of one.

        - Then for each cluster, iterate through each word in it. Divide each
          word's x0, minus `x_shift`, by `x_density` to calculate the minimum
          number of characters that should come before this cluster.  Append that
          number of spaces *minus* the number of characters and spaces already
          appended, with a minimum of one. Then append the word's text.

        - At the termination of each line, add more spaces if necessary to
          mimic `layout_width`.

        - Finally, add newlines to the end if necessary to mimic to
          `layout_height`.

        Note: This approach currently works best for horizontal, left-to-right
        text, but will display all words regardless of orientation. There is room
        for improvement in better supporting right-to-left text, as well as
        vertical text.
        """
        _textmap = []

        if not len(self.tuples):
            return TextMap(_textmap)

        expansions = LIGATURES if expand_ligatures else {}

        if layout:
            if layout_width_chars:
                if layout_width:
                    raise ValueError(
                        "`layout_width` and `layout_width_chars` cannot both be set."
                    )
            else:
                layout_width_chars = int(round(layout_width / x_density))

            if layout_height_chars:
                if layout_height:
                    raise ValueError(
                        "`layout_height` and `layout_height_chars` cannot both be set."
                    )
            else:
                layout_height_chars = int(round(layout_height / y_density))

            blank_line = [(" ", None)] * layout_width_chars
        else:
            blank_line = []

        num_newlines = 0

        words_sorted_doctop = (
            self.tuples
            if presorted or use_text_flow
            else sorted(self.tuples, key=lambda x: float(x[0]["doctop"]))
        )

        first_word = words_sorted_doctop[0][0]
        doctop_start = first_word["doctop"] - first_word["top"]

        for i, ws in enumerate(
            cluster_objects(
                words_sorted_doctop, lambda x: float(x[0]["doctop"]), y_tolerance
            )
        ):
            y_dist = (
                (ws[0][0]["doctop"] - (doctop_start + y_shift)) / y_density
                if layout
                else 0
            )
            num_newlines_prepend = max(
                # At least one newline, unless this iis the first line
                int(i > 0),
                # ... or as many as needed to get the imputed "distance" from the top
                round(y_dist) - num_newlines,
            )

            for i in range(num_newlines_prepend):
                if not len(_textmap) or _textmap[-1][0] == "\n":
                    _textmap += blank_line
                _textmap.append(("\n", None))

            num_newlines += num_newlines_prepend

            line_len = 0

            line_words_sorted_x0 = (
                ws
                if presorted or use_text_flow
                else sorted(ws, key=lambda x: float(x[0]["x0"]))
            )

            for word, chars in line_words_sorted_x0:
                x_dist = (word["x0"] - x_shift) / x_density if layout else 0
                num_spaces_prepend = max(min(1, line_len), round(x_dist) - line_len)
                _textmap += [(" ", None)] * num_spaces_prepend
                line_len += num_spaces_prepend

                for c in chars:
                    letters = expansions.get(c["text"], c["text"])
                    for letter in letters:
                        _textmap.append((letter, c))
                        line_len += 1

            # Append spaces at end of line
            if layout:
                _textmap += [(" ", None)] * (layout_width_chars - line_len)

        # Append blank lines at end of text
        if layout:
            num_newlines_append = layout_height_chars - (num_newlines + 1)
            for i in range(num_newlines_append):
                if i > 0:
                    _textmap += blank_line
                _textmap.append(("\n", None))

            # Remove terminal newline
            if _textmap[-1] == ("\n", None):
                _textmap = _textmap[:-1]

        return TextMap(_textmap)


def _line_top(obj):
    """Vertical position used to group chars and words into text lines.

    make_chars() stores "line_top" for every char: the top of the text line
    computed from the char's baseline and font metrics, i.e. where the quad
    correction with small glyph heights would put the top of the char box. It
    is the same for every char on a line whether or not quad corrections are
    on. The bbox top ("doctop") is used for objects that do not carry it.
    """
    return obj.get("line_top", obj["doctop"])


def _line_x0(obj):
    """Left edge used to group rotated (non-upright) chars and words into lines:
    the metric-derived "line_x0" stored by make_chars() for vertical lines, else
    the bbox left edge ("x0")."""
    return obj.get("line_x0", obj["x0"])


def _line_x1(obj):
    """Right edge used to order the lines of a rotated cell, same source."""
    return obj.get("line_x1", obj["x1"])


class WordExtractor:
    def __init__(
        self,
        x_tolerance=DEFAULT_X_TOLERANCE,
        y_tolerance=DEFAULT_Y_TOLERANCE,
        keep_blank_chars: bool = False,
        use_text_flow=False,
        horizontal_ltr=True,  # Should words be read left-to-right?
        vertical_ttb=False,  # Should vertical words be read top-to-bottom?
        extra_attrs=None,
        split_at_punctuation=False,
        expand_ligatures=True,
    ):
        self.x_tolerance = x_tolerance
        self.y_tolerance = y_tolerance
        self.keep_blank_chars = keep_blank_chars
        self.use_text_flow = use_text_flow
        self.horizontal_ltr = horizontal_ltr
        self.vertical_ttb = vertical_ttb
        self.extra_attrs = [] if extra_attrs is None else extra_attrs

        # Note: string.punctuation = '!"#$%&\'()*+,-./:;<=>?@[\\]^_`{|}~'
        self.split_at_punctuation = (
            string.punctuation
            if split_at_punctuation is True
            else (split_at_punctuation or "")
        )

        self.expansions = LIGATURES if expand_ligatures else {}

    def merge_chars(self, ordered_chars: list):
        x0, top, x1, bottom = objects_to_bbox(ordered_chars)
        line_tops = [c["line_top"] for c in ordered_chars if "line_top" in c]
        line_x0s = [c["line_x0"] for c in ordered_chars if "line_x0" in c]
        line_x1s = [c["line_x1"] for c in ordered_chars if "line_x1" in c]
        doctop_adj = ordered_chars[0]["doctop"] - ordered_chars[0]["top"]
        upright = ordered_chars[0]["upright"]
        direction = 1 if (self.horizontal_ltr if upright else self.vertical_ttb) else -1

        matrix = ordered_chars[0]["matrix"]

        rotation = 0
        if not upright and matrix[1] < 0:
            ordered_chars = reversed(ordered_chars)
            rotation = 270

        if matrix[0] < 0 and matrix[3] < 0:
            rotation = 180
        elif matrix[1] > 0:
            rotation = 90

        word = {
            "text": "".join(
                self.expansions.get(c["text"], c["text"]) for c in ordered_chars
            ),
            "x0": x0,
            "x1": x1,
            "top": top,
            "doctop": top + doctop_adj,
            "bottom": bottom,
            "upright": upright,
            "direction": direction,
            "rotation": rotation,
        }

        for key in self.extra_attrs:
            word[key] = ordered_chars[0][key]

        if line_tops:  # like the word top, the smallest of its chars
            word["line_top"] = min(line_tops)
        if line_x0s:  # like the word's x0 and x1
            word["line_x0"] = min(line_x0s)
            word["line_x1"] = max(line_x1s)

        return word

    def char_begins_new_word(
        self,
        prev_char,
        curr_char,
    ) -> bool:
        """This method takes several factors into account to determine if
        `curr_char` represents the beginning of a new word:

        - Whether the text is "upright" (i.e., non-rotated)
        - Whether the user has specified that horizontal text runs
          left-to-right (default) or right-to-left, as represented by
          self.horizontal_ltr
        - Whether the user has specified that vertical text the text runs
          top-to-bottom (default) or bottom-to-top, as represented by
          self.vertical_ttb
        - The x0, top, x1, and bottom attributes of prev_char and
          curr_char
        - The self.x_tolerance and self.y_tolerance settings. Note: In
          this case, x/y refer to those directions for non-rotated text.
          For vertical text, they are flipped. A more accurate terminology
          might be "*intra*line character distance tolerance" and
          "*inter*line character distance tolerance"

        An important note: The *intra*line distance is measured from the
        *end* of the previous character to the *beginning* of the current
        character, while the *inter*line distance is measured from the
        *top* of the previous character to the *top* of the next
        character. The reasons for this are partly repository-historical,
        and partly logical, as successive text lines' bounding boxes often
        overlap slightly (and we don't want that overlap to be interpreted
        as the two lines being the same line).

        The upright-ness of the character determines the attributes to
        compare, while horizontal_ltr/vertical_ttb determine the direction
        of the comparison.
        """

        # Note: Due to the grouping step earlier in the process,
        # curr_char["upright"] will always equal prev_char["upright"].
        if curr_char["upright"]:
            x = self.x_tolerance
            y = self.y_tolerance
            ay = _line_top(prev_char)
            cy = _line_top(curr_char)
            if self.horizontal_ltr:
                ax = prev_char["x0"]
                bx = prev_char["x1"]
                cx = curr_char["x0"]
            else:
                ax = -prev_char["x1"]
                bx = -prev_char["x0"]
                cx = -curr_char["x1"]

        else:
            x = self.y_tolerance
            y = self.x_tolerance
            ay = _line_x0(prev_char)
            cy = _line_x0(curr_char)
            if self.vertical_ttb:
                ax = prev_char["top"]
                bx = prev_char["bottom"]
                cx = curr_char["top"]
            else:
                ax = -prev_char["bottom"]
                bx = -prev_char["top"]
                cx = -curr_char["bottom"]

        return bool(
            # Intraline test
            (cx < ax)
            or (cx > bx + x)
            # Interline test
            or (cy > ay + y)
        )

    def iter_chars_to_words(self, ordered_chars):
        current_word: list = []

        def start_next_word(new_char=None):
            nonlocal current_word

            if current_word:
                yield current_word

            current_word = [] if new_char is None else [new_char]

        for char in ordered_chars:
            text = char["text"]

            if not self.keep_blank_chars and text.isspace():
                yield from start_next_word(None)

            elif text in self.split_at_punctuation:
                yield from start_next_word(char)
                yield from start_next_word(None)

            elif current_word and self.char_begins_new_word(current_word[-1], char):
                yield from start_next_word(char)

            else:
                current_word.append(char)

        # Finally, after all chars processed
        if current_word:
            yield current_word

    def iter_sort_chars(self, chars):
        def upright_key(x) -> int:
            return -int(x["upright"])

        for upright_cluster in cluster_objects(list(chars), upright_key, 0):
            upright = upright_cluster[0]["upright"]
            cluster_key = _line_top if upright else _line_x0

            # Cluster by line
            subclusters = cluster_objects(
                upright_cluster, cluster_key, self.y_tolerance
            )

            for sc in subclusters:
                # Sort within line
                sort_key = "x0" if upright else "doctop"
                to_yield = sorted(sc, key=itemgetter(sort_key))

                # Reverse order if necessary
                if not (self.horizontal_ltr if upright else self.vertical_ttb):
                    yield from reversed(to_yield)
                else:
                    yield from to_yield

    def iter_extract_tuples(self, chars):
        ordered_chars = chars if self.use_text_flow else self.iter_sort_chars(chars)

        grouping_key = itemgetter("upright", *self.extra_attrs)
        grouped_chars = itertools.groupby(ordered_chars, grouping_key)

        for keyvals, char_group in grouped_chars:
            for word_chars in self.iter_chars_to_words(char_group):
                yield (self.merge_chars(word_chars), word_chars)

    def extract_wordmap(self, chars) -> WordMap:
        return WordMap(list(self.iter_extract_tuples(chars)))

    def extract_words(self, chars: list) -> list:
        words = list(word for word, word_chars in self.iter_extract_tuples(chars))
        return words


def extract_words(chars: list, **kwargs) -> list:
    return WordExtractor(**kwargs).extract_words(chars)


TEXTMAP_KWARGS = inspect.signature(WordMap.to_textmap).parameters.keys()
WORD_EXTRACTOR_KWARGS = inspect.signature(WordExtractor).parameters.keys()


def chars_to_textmap(chars: list, **kwargs) -> TextMap:
    kwargs.update({"presorted": True})

    extractor = WordExtractor(
        **{k: kwargs[k] for k in WORD_EXTRACTOR_KWARGS if k in kwargs}
    )
    wordmap = extractor.extract_wordmap(chars)
    textmap = wordmap.to_textmap(
        **{k: kwargs[k] for k in TEXTMAP_KWARGS if k in kwargs}
    )

    return textmap


def extract_text(chars: list, **kwargs) -> str:
    chars = to_list(chars)
    if len(chars) == 0:
        return ""

    if kwargs.get("layout"):
        return chars_to_textmap(chars, **kwargs).as_string
    else:
        y_tolerance = kwargs.get("y_tolerance", DEFAULT_Y_TOLERANCE)
        extractor = WordExtractor(
            **{k: kwargs[k] for k in WORD_EXTRACTOR_KWARGS if k in kwargs}
        )
        words = extractor.extract_words(chars)
        if words:
            rotation = words[0]["rotation"]  # rotation cannot change within a cell
        else:
            rotation = 0

        if rotation == 90:
            words.sort(key=lambda w: (_line_x1(w), -w["top"]))
            lines = " ".join([w["text"] for w in words])
        elif rotation == 270:
            words.sort(key=lambda w: (-_line_x1(w), w["top"]))
            lines = " ".join([w["text"] for w in words])
        else:
            lines = cluster_objects(words, _line_top, y_tolerance)
            lines = "\n".join(" ".join(word["text"] for word in line) for line in lines)
            if rotation == 180:  # needs extra treatment
                lines = "".join([(c if c != "\n" else " ") for c in reversed(lines)])

        return lines


def collate_line(
    line_chars: list,
    tolerance=DEFAULT_X_TOLERANCE,
) -> str:
    coll = ""
    last_x1 = None
    for char in sorted(line_chars, key=itemgetter("x0")):
        if (last_x1 is not None) and (char["x0"] > (last_x1 + tolerance)):
            coll += " "
        last_x1 = char["x1"]
        coll += char["text"]
    return coll


def dedupe_chars(chars: list, tolerance=1) -> list:
    """
    Removes duplicate chars — those sharing the same text, fontname, size,
    and positioning (within `tolerance`) as other characters in the set.
    """
    key = itemgetter("fontname", "size", "upright", "text")
    pos_key = itemgetter("doctop", "x0")

    def yield_unique_chars(chars: list):
        sorted_chars = sorted(chars, key=key)
        for grp, grp_chars in itertools.groupby(sorted_chars, key=key):
            for y_cluster in cluster_objects(
                list(grp_chars), itemgetter("doctop"), tolerance
            ):
                for x_cluster in cluster_objects(
                    y_cluster, itemgetter("x0"), tolerance
                ):
                    yield sorted(x_cluster, key=pos_key)[0]

    deduped = yield_unique_chars(chars)
    return sorted(deduped, key=chars.index)


def line_to_edge(line):
    edge = dict(line)
    edge["orientation"] = "h" if (line["top"] == line["bottom"]) else "v"
    return edge


def rect_to_edges(rect) -> list:
    top, bottom, left, right = [dict(rect) for x in range(4)]
    top.update(
        {
            "object_type": "rect_edge",
            "height": 0,
            "y0": rect["y1"],
            "bottom": rect["top"],
            "orientation": "h",
        }
    )
    bottom.update(
        {
            "object_type": "rect_edge",
            "height": 0,
            "y1": rect["y0"],
            "top": rect["top"] + rect["height"],
            "doctop": rect["doctop"] + rect["height"],
            "orientation": "h",
        }
    )
    left.update(
        {
            "object_type": "rect_edge",
            "width": 0,
            "x1": rect["x0"],
            "orientation": "v",
        }
    )
    right.update(
        {
            "object_type": "rect_edge",
            "width": 0,
            "x0": rect["x1"],
            "orientation": "v",
        }
    )
    return [top, bottom, left, right]


def curve_to_edges(curve) -> list:
    point_pairs = zip(curve["pts"], curve["pts"][1:])
    return [
        {
            "object_type": "curve_edge",
            "x0": min(p0[0], p1[0]),
            "x1": max(p0[0], p1[0]),
            "top": min(p0[1], p1[1]),
            "doctop": min(p0[1], p1[1]) + (curve["doctop"] - curve["top"]),
            "bottom": max(p0[1], p1[1]),
            "width": abs(p0[0] - p1[0]),
            "height": abs(p0[1] - p1[1]),
            "orientation": "v" if p0[0] == p1[0] else ("h" if p0[1] == p1[1] else None),
        }
        for p0, p1 in point_pairs
    ]


def obj_to_edges(obj) -> list:
    t = obj["object_type"]
    if "_edge" in t:
        return [obj]
    elif t == "line":
        return [line_to_edge(obj)]
    else:
        return {"rect": rect_to_edges, "curve": curve_to_edges}[t](obj)


def filter_edges(
    edges,
    orientation=None,
    edge_type=None,
    min_length=1,
) -> list:
    if orientation not in ("v", "h", None):
        raise ValueError("Orientation must be 'v' or 'h'")

    def test(e) -> bool:
        dim = "height" if e["orientation"] == "v" else "width"
        et_correct = e["object_type"] == edge_type if edge_type is not None else True
        orient_correct = orientation is None or e["orientation"] == orientation
        return bool(et_correct and orient_correct and (e[dim] >= min_length))

    return list(filter(test, edges))


def cluster_list(xs, tolerance=0) -> list:
    if tolerance == 0:
        return [[x] for x in sorted(xs)]
    if len(xs) < 2:
        return [[x] for x in sorted(xs)]
    groups = []
    xs = list(sorted(xs))
    current_group = [xs[0]]
    last = xs[0]
    for x in xs[1:]:
        if x <= (last + tolerance):
            current_group.append(x)
        else:
            groups.append(current_group)
            current_group = [x]
        last = x
    groups.append(current_group)
    return groups


def make_cluster_dict(values, tolerance) -> dict:
    clusters = cluster_list(list(set(values)), tolerance)

    nested_tuples = [
        [(val, i) for val in value_cluster] for i, value_cluster in enumerate(clusters)
    ]

    return dict(itertools.chain(*nested_tuples))


def cluster_objects(xs, key_fn, tolerance) -> list:
    if not callable(key_fn):
        key_fn = itemgetter(key_fn)

    values = map(key_fn, xs)
    cluster_dict = make_cluster_dict(values, tolerance)

    get_0, get_1 = itemgetter(0), itemgetter(1)

    cluster_tuples = sorted(((x, cluster_dict.get(key_fn(x))) for x in xs), key=get_1)

    grouped = itertools.groupby(cluster_tuples, key=get_1)

    return [list(map(get_0, v)) for k, v in grouped]


def move_object(obj, axis: str, value):
    assert axis in ("h", "v")
    if axis == "h":
        new_items = [
            ("x0", obj["x0"] + value),
            ("x1", obj["x1"] + value),
        ]
    if axis == "v":
        new_items = [
            ("top", obj["top"] + value),
            ("bottom", obj["bottom"] + value),
        ]
        if "doctop" in obj:
            new_items += [("doctop", obj["doctop"] + value)]
        if "y0" in obj:
            new_items += [
                ("y0", obj["y0"] - value),
                ("y1", obj["y1"] - value),
            ]
    return obj.__class__(tuple(obj.items()) + tuple(new_items))


def snap_objects(objs, attr: str, tolerance) -> list:
    axis = {"x0": "h", "x1": "h", "top": "v", "bottom": "v"}[attr]
    list_objs = list(objs)
    clusters = cluster_objects(list_objs, itemgetter(attr), tolerance)
    avgs = [sum(map(itemgetter(attr), cluster)) / len(cluster) for cluster in clusters]
    snapped_clusters = [
        [move_object(obj, axis, avg - obj[attr]) for obj in cluster]
        for cluster, avg in zip(clusters, avgs)
    ]
    return list(itertools.chain(*snapped_clusters))


def snap_edges(
    edges,
    x_tolerance=DEFAULT_SNAP_TOLERANCE,
    y_tolerance=DEFAULT_SNAP_TOLERANCE,
):
    """
    Given a list of edges, snap any within `tolerance` pixels of one another
    to their positional average.
    """
    by_orientation = {"v": [], "h": []}
    for e in edges:
        by_orientation[e["orientation"]].append(e)

    snapped_v = snap_objects(by_orientation["v"], "x0", x_tolerance)
    snapped_h = snap_objects(by_orientation["h"], "top", y_tolerance)
    return snapped_v + snapped_h


def resize_object(obj, key: str, value):
    assert key in ("x0", "x1", "top", "bottom")
    old_value = obj[key]
    diff = value - old_value
    new_items = [
        (key, value),
    ]
    if key == "x0":
        assert value <= obj["x1"]
        new_items.append(("width", obj["x1"] - value))
    elif key == "x1":
        assert value >= obj["x0"]
        new_items.append(("width", value - obj["x0"]))
    elif key == "top":
        assert value <= obj["bottom"]
        new_items.append(("doctop", obj["doctop"] + diff))
        new_items.append(("height", obj["height"] - diff))
        if "y1" in obj:
            new_items.append(("y1", obj["y1"] - diff))
    elif key == "bottom":
        assert value >= obj["top"]
        new_items.append(("height", obj["height"] + diff))
        if "y0" in obj:
            new_items.append(("y0", obj["y0"] - diff))
    return obj.__class__(tuple(obj.items()) + tuple(new_items))


def join_edge_group(edges, orientation: str, tolerance=DEFAULT_JOIN_TOLERANCE):
    """
    Given a list of edges along the same infinite line, join those that
    are within `tolerance` pixels of one another.
    """
    if orientation == "h":
        min_prop, max_prop = "x0", "x1"
    elif orientation == "v":
        min_prop, max_prop = "top", "bottom"
    else:
        raise ValueError("Orientation must be 'v' or 'h'")

    sorted_edges = list(sorted(edges, key=itemgetter(min_prop)))
    joined = [sorted_edges[0]]
    for e in sorted_edges[1:]:
        last = joined[-1]
        if e[min_prop] <= (last[max_prop] + tolerance):
            if e[max_prop] > last[max_prop]:
                # Extend current edge to new extremity
                joined[-1] = resize_object(last, max_prop, e[max_prop])
        else:
            # Edge is separate from previous edges
            joined.append(e)

    return joined


def merge_edges(
    edges,
    snap_x_tolerance,
    snap_y_tolerance,
    join_x_tolerance,
    join_y_tolerance,
):
    """
    Using the `snap_edges` and `join_edge_group` methods above,
    merge a list of edges into a more "seamless" list.
    """

    def get_group(edge):
        if edge["orientation"] == "h":
            return ("h", edge["top"])
        else:
            return ("v", edge["x0"])

    if snap_x_tolerance > 0 or snap_y_tolerance > 0:
        edges = snap_edges(edges, snap_x_tolerance, snap_y_tolerance)

    _sorted = sorted(edges, key=get_group)
    edge_groups = itertools.groupby(_sorted, key=get_group)
    edge_gen = (
        join_edge_group(
            items, k[0], (join_x_tolerance if k[0] == "h" else join_y_tolerance)
        )
        for k, items in edge_groups
    )
    edges = list(itertools.chain(*edge_gen))
    return edges


def bbox_to_rect(bbox) -> dict:
    """
    Return the rectangle (i.e a dict with keys "x0", "top", "x1",
    "bottom") for an object.
    """
    return {"x0": bbox[0], "top": bbox[1], "x1": bbox[2], "bottom": bbox[3]}


def objects_to_rect(objects) -> dict:
    """
    Given an iterable of objects, return the smallest rectangle (i.e. a
    dict with "x0", "top", "x1", and "bottom" keys) that contains them
    all.
    """
    return bbox_to_rect(objects_to_bbox(objects))


def merge_bboxes(bboxes):
    """
    Given an iterable of bounding boxes, return the smallest bounding box
    that contains them all.
    """
    x0, top, x1, bottom = zip(*bboxes)
    return (min(x0), min(top), max(x1), max(bottom))


def objects_to_bbox(objects):
    """
    Given an iterable of objects, return the smallest bounding box that
    contains them all.
    """
    return merge_bboxes(map(bbox_getter, objects))


def words_to_edges_h(words, word_threshold: int = DEFAULT_MIN_WORDS_HORIZONTAL):
    """
    Find (imaginary) horizontal lines that connect the tops
    of at least `word_threshold` words.
    """
    by_top = cluster_objects(words, itemgetter("top"), 1)
    large_clusters = filter(lambda x: len(x) >= word_threshold, by_top)
    rects = list(map(objects_to_rect, large_clusters))
    if len(rects) == 0:
        return []
    min_x0 = min(map(itemgetter("x0"), rects))
    max_x1 = max(map(itemgetter("x1"), rects))

    edges = []
    for r in rects:
        edges += [
            # Top of text
            {
                "x0": min_x0,
                "x1": max_x1,
                "top": r["top"],
                "bottom": r["top"],
                "width": max_x1 - min_x0,
                "orientation": "h",
            },
            # For each detected row, we also add the 'bottom' line.  This will
            # generate extra edges, (some will be redundant with the next row
            # 'top' line), but this catches the last row of every table.
            {
                "x0": min_x0,
                "x1": max_x1,
                "top": r["bottom"],
                "bottom": r["bottom"],
                "width": max_x1 - min_x0,
                "orientation": "h",
            },
        ]

    return edges


def get_bbox_overlap(a, b):
    a_left, a_top, a_right, a_bottom = a
    b_left, b_top, b_right, b_bottom = b
    o_left = max(a_left, b_left)
    o_right = min(a_right, b_right)
    o_bottom = min(a_bottom, b_bottom)
    o_top = max(a_top, b_top)
    o_width = o_right - o_left
    o_height = o_bottom - o_top
    if o_height >= 0 and o_width >= 0 and o_height + o_width > 0:
        return (o_left, o_top, o_right, o_bottom)
    else:
        return None


def words_to_edges_v(words, word_threshold: int = DEFAULT_MIN_WORDS_VERTICAL):
    """
    Find (imaginary) vertical lines that connect the left, right, or
    center of at least `word_threshold` words.
    """
    # Find words that share the same left, right, or centerpoints
    by_x0 = cluster_objects(words, itemgetter("x0"), 1)
    by_x1 = cluster_objects(words, itemgetter("x1"), 1)

    def get_center(word):
        return float(word["x0"] + word["x1"]) / 2

    by_center = cluster_objects(words, get_center, 1)
    clusters = by_x0 + by_x1 + by_center

    # Find the points that align with the most words
    sorted_clusters = sorted(clusters, key=lambda x: -len(x))
    large_clusters = filter(lambda x: len(x) >= word_threshold, sorted_clusters)

    # For each of those points, find the bboxes fitting all matching words
    bboxes = list(map(objects_to_bbox, large_clusters))

    # Iterate through those bboxes, condensing overlapping bboxes
    condensed_bboxes = []
    for bbox in bboxes:
        overlap = any(get_bbox_overlap(bbox, c) for c in condensed_bboxes)
        if not overlap:
            condensed_bboxes.append(bbox)

    if not condensed_bboxes:
        return []

    condensed_rects = map(bbox_to_rect, condensed_bboxes)
    sorted_rects = list(sorted(condensed_rects, key=itemgetter("x0")))

    max_x1 = max(map(itemgetter("x1"), sorted_rects))
    min_top = min(map(itemgetter("top"), sorted_rects))
    max_bottom = max(map(itemgetter("bottom"), sorted_rects))

    return [
        {
            "x0": b["x0"],
            "x1": b["x0"],
            "top": min_top,
            "bottom": max_bottom,
            "height": max_bottom - min_top,
            "orientation": "v",
        }
        for b in sorted_rects
    ] + [
        {
            "x0": max_x1,
            "x1": max_x1,
            "top": min_top,
            "bottom": max_bottom,
            "height": max_bottom - min_top,
            "orientation": "v",
        }
    ]


def edges_to_intersections(edges, x_tolerance=1, y_tolerance=1) -> dict:
    """
    Given a list of edges, return the points at which they intersect
    within `tolerance` pixels.
    """
    intersections = {}
    v_edges, h_edges = [
        list(filter(lambda x: x["orientation"] == o, edges)) for o in ("v", "h")
    ]
    for v in sorted(v_edges, key=itemgetter("x0", "top")):
        for h in sorted(h_edges, key=itemgetter("top", "x0")):
            if (
                (v["top"] <= (h["top"] + y_tolerance))
                and (v["bottom"] >= (h["top"] - y_tolerance))
                and (v["x0"] >= (h["x0"] - x_tolerance))
                and (v["x0"] <= (h["x1"] + x_tolerance))
            ):
                vertex = (v["x0"], h["top"])
                if vertex not in intersections:
                    intersections[vertex] = {"v": [], "h": []}
                intersections[vertex]["v"].append(v)
                intersections[vertex]["h"].append(h)
    return intersections


def obj_to_bbox(obj):
    """
    Return the bounding box for an object.
    """
    return bbox_getter(obj)


def intersections_to_cells(intersections):
    """
    Given a list of points (`intersections`), return all rectangular "cells"
    that those points describe.

    `intersections` should be a dictionary with (x0, top) tuples as keys,
    and a list of edge objects as values. The edge objects should correspond
    to the edges that touch the intersection.
    """

    def edge_connects(p1, p2) -> bool:
        def edges_to_set(edges):
            return set(map(obj_to_bbox, edges))

        if p1[0] == p2[0]:
            common = edges_to_set(intersections[p1]["v"]).intersection(
                edges_to_set(intersections[p2]["v"])
            )
            if len(common):
                return True

        if p1[1] == p2[1]:
            common = edges_to_set(intersections[p1]["h"]).intersection(
                edges_to_set(intersections[p2]["h"])
            )
            if len(common):
                return True
        return False

    points = list(sorted(intersections.keys()))
    n_points = len(points)

    def find_smallest_cell(points, i: int):
        if i == n_points - 1:
            return None
        pt = points[i]
        rest = points[i + 1 :]
        # Get all the points directly below and directly right
        below = [x for x in rest if x[0] == pt[0]]
        right = [x for x in rest if x[1] == pt[1]]
        for below_pt in below:
            if not edge_connects(pt, below_pt):
                continue

            for right_pt in right:
                if not edge_connects(pt, right_pt):
                    continue

                bottom_right = (right_pt[0], below_pt[1])

                if (
                    (bottom_right in intersections)
                    and edge_connects(bottom_right, right_pt)
                    and edge_connects(bottom_right, below_pt)
                ):
                    return (pt[0], pt[1], bottom_right[0], bottom_right[1])
        return None

    cell_gen = (find_smallest_cell(points, i) for i in range(len(points)))
    return list(filter(None, cell_gen))


def cells_to_tables(page, cells) -> list:
    """
    Given a list of bounding boxes (`cells`), return a list of tables that
    hold those cells most simply (and contiguously).
    """

    def bbox_to_corners(bbox) -> tuple:
        x0, top, x1, bottom = bbox
        return ((x0, top), (x0, bottom), (x1, top), (x1, bottom))

    remaining_cells = list(cells)

    # Iterate through the cells found above, and assign them
    # to contiguous tables

    current_corners = set()
    current_cells = []

    tables = []
    while len(remaining_cells):
        initial_cell_count = len(current_cells)
        for cell in list(remaining_cells):
            cell_corners = bbox_to_corners(cell)
            # If we're just starting a table ...
            if len(current_cells) == 0:
                # ... immediately assign it to the empty group
                current_corners |= set(cell_corners)
                current_cells.append(cell)
                remaining_cells.remove(cell)
            else:
                # How many corners does this table share with the current group?
                corner_count = sum(c in current_corners for c in cell_corners)

                # If touching on at least one corner...
                if corner_count > 0:
                    # ... assign it to the current group
                    current_corners |= set(cell_corners)
                    current_cells.append(cell)
                    remaining_cells.remove(cell)

        # If this iteration did not find any more cells to append...
        if len(current_cells) == initial_cell_count:
            # ... start a new cell group
            tables.append(list(current_cells))
            current_corners.clear()
            current_cells.clear()

    # Once we have exhausting the list of cells ...

    # ... and we have a cell group that has not been stored
    if len(current_cells):
        # ... store it.
        tables.append(list(current_cells))

    # PyMuPDF modification:
    # Remove tables without text or having only 1 column.
    # The text probe scans the current call's CHARS: the module-global
    # TEXTPAGE it used to pass to page.get_textbox() was never assigned, so
    # every probe built and walked a fresh full-page TextPage per candidate.
    # The overlap test mirrors JM_rects_overlap() (strict), and a candidate
    # counts as texty iff it overlaps a non-whitespace character.
    text_bboxes = None

    def has_text(r):
        nonlocal text_bboxes
        if text_bboxes is None:  # built once, only if a candidate survives
            text_bboxes = [
                (c["x0"], c["top"], c["x1"], c["bottom"])
                for c in CHARS
                if c["text"] not in white_spaces
            ]
        rx0, rtop, rx1, rbottom = r
        for x0, top, x1, bottom in text_bboxes:
            if x0 < rx1 and x1 > rx0 and top < rbottom and bottom > rtop:
                return True
        return False

    for i in range(len(tables) - 1, -1, -1):
        r = pymupdf.EMPTY_RECT()
        x1_vals = set()
        x0_vals = set()
        for c in tables[i]:
            r |= c
            x1_vals.add(c[2])
            x0_vals.add(c[0])
        if (
            len(x1_vals) < 2
            or len(x0_vals) < 2
            or not has_text(r)
        ):
            del tables[i]

    # Sort the tables top-to-bottom-left-to-right based on the value of the
    # topmost-and-then-leftmost coordinate of a table.
    _sorted = sorted(tables, key=lambda t: min((c[1], c[0]) for c in t))
    return _sorted


class CellGroup:
    def __init__(self, cells):
        self.cells = cells
        if not any(cells):  # row fully covered by a rowspan
            self.bbox = None
            return
        self.bbox = (
            min(map(itemgetter(0), filter(None, cells))),
            min(map(itemgetter(1), filter(None, cells))),
            max(map(itemgetter(2), filter(None, cells))),
            max(map(itemgetter(3), filter(None, cells))),
        )


class TableRow(CellGroup):
    pass


class TableHeader:
    """PyMuPDF extension containing the identified table header."""

    def __init__(self, bbox, cells, names, above):
        self.bbox = bbox
        self.cells = cells
        self.names = names
        self.external = above


def _cells_to_rows(cells):
    """Canonical row order and None gap slots for a flat cell list.

    Each row holds one slot per distinct cell x0 on the table, so a gap and a
    span both appear as None. Shared by Table.rows and the union stage, which
    needs the same grid before a Table exists."""
    _sorted = sorted(cells, key=itemgetter(1, 0))
    xs = list(sorted(set(map(itemgetter(0), cells))))
    rows = []
    for y, row_cells in itertools.groupby(_sorted, itemgetter(1)):
        xdict = {cell[0]: cell for cell in row_cells}
        row = TableRow([xdict.get(x) for x in xs])
        rows.append(row)
    return rows


_NO_HEADER_YET = object()  # Table.header has not been computed yet


class Table:
    def __init__(self, page, cells, bbox=None):
        self.page = page
        self.textpage = None
        self._chars = None
        self.cells = cells
        # Explicit reported-bbox override; None means bbox is computed from
        # cells. Layout and union tables may have a separate reported region.
        self._bbox = bbox
        self._header = _NO_HEADER_YET
        # The header rules read the page through the two global text-extraction
        # toggles that were in force when this table was detected, so a header
        # computed on first access has to put them back. Both are plain getters.
        self._header_flags = (
            bool(pymupdf.TOOLS.set_small_glyph_heights()),
            bool(pymupdf.TOOLS.unset_quad_corrections()),
        )
        # Filled by find_tables(refine=True): placements is a row-major grid of
        # tagged SpanCell colspan/rowspan placements (None otherwise); header_rows
        # is the leading header-row count, section_rows the section-label rows.
        self.placements = None
        self.header_rows = 0
        self.section_rows = ()

    @property
    def bbox(self):
        if self._bbox is not None:
            return tuple(self._bbox)
        c = self.cells
        return (
            min(map(itemgetter(0), c)),
            min(map(itemgetter(1), c)),
            max(map(itemgetter(2), c)),
            max(map(itemgetter(3), c)),
        )

    @property
    def header(self):  # PyMuPDF extension
        """The identified table header, computed on first access.

        Identifying it renders the top row twice, so tables whose header is never
        read -- every table serialized through placements, and every candidate a
        later stage discards -- must not pay for it at construction time. The
        header rules re-read the page, so the two global text-extraction toggles
        of the detecting call are restored for the duration (see __init__): the
        result is then the one an eager computation would have produced."""
        if self._header is _NO_HEADER_YET:
            small, quads = self._header_flags
            old_small = bool(pymupdf.TOOLS.set_small_glyph_heights())
            old_quads = bool(pymupdf.TOOLS.unset_quad_corrections())
            pymupdf.TOOLS.set_small_glyph_heights(small)
            pymupdf.TOOLS.unset_quad_corrections(quads)
            try:
                self._header = self._get_header()
            finally:
                pymupdf.TOOLS.set_small_glyph_heights(old_small)
                pymupdf.TOOLS.unset_quad_corrections(old_quads)
        return self._header

    @header.setter
    def header(self, value):
        self._header = value

    @property
    def rows(self) -> list:
        return _cells_to_rows(self.cells)

    @property
    def row_count(self) -> int:  # PyMuPDF extension
        return len(self.rows)

    @property
    def col_count(self) -> int:  # PyMuPDF extension
        return max([len(r.cells) for r in self.rows])

    def extract(self, **kwargs) -> list:
        chars = self._chars if self._chars is not None else CHARS
        table_arr = []

        def char_in_bbox(char, bbox) -> bool:
            v_mid = (char["top"] + char["bottom"]) / 2
            h_mid = (char["x0"] + char["x1"]) / 2
            x0, top, x1, bottom = bbox
            return bool(
                (h_mid >= x0) and (h_mid < x1) and (v_mid >= top) and (v_mid < bottom)
            )

        for row in self.rows:
            arr = []
            if row.bbox is None:
                table_arr.append([None] * len(row.cells))
                continue
            row_chars = [char for char in chars if char_in_bbox(char, row.bbox)]

            for cell in row.cells:
                if cell is None:
                    cell_text = None
                else:
                    cell_chars = [
                        char for char in row_chars if char_in_bbox(char, cell)
                    ]

                    if len(cell_chars):
                        kwargs["x_shift"] = cell[0]
                        kwargs["y_shift"] = cell[1]
                        if "layout" in kwargs:
                            kwargs["layout_width"] = cell[2] - cell[0]
                            kwargs["layout_height"] = cell[3] - cell[1]
                        cell_text = extract_text(cell_chars, **kwargs)
                    else:
                        cell_text = ""
                arr.append(cell_text)
            table_arr.append(arr)

        return table_arr

    def _markdown_cells(self, clean):
        blocks = self.textpage.extractRAWDICT()["blocks"]
        return [
            [_cell_text(blocks, cell, True, clean) if cell is not None else None
             for cell in row.cells]
            for row in self.rows
        ]

    def to_markdown(self, clean=False, fill_empty=True):
        """Output table content as a string in Github-markdown format.

        If "clean" then markdown syntax is removed from cell content.
        If "fill_empty" then cell content None is replaced by the values
        above (columns) or left (rows) in an effort to approximate row and
        columns spans.

        """
        output = "|"
        rows = self.row_count
        cols = self.col_count

        cells = self._markdown_cells(clean)

        if fill_empty:  # fill "None" cells where possible

            # for rows, copy content from left to right
            for j in range(rows):
                for i in range(cols - 1):
                    if cells[j][i + 1] is None:
                        cells[j][i + 1] = cells[j][i]

            # for columns, copy top to bottom
            for i in range(cols):
                for j in range(rows - 1):
                    if cells[j + 1][i] is None:
                        cells[j + 1][i] = cells[j][i]

        # generate header string and MD separator
        for i, name in enumerate(self.header.names):
            if not name:  # generate a name if empty
                name = f"Col{i+1}"
            if clean:
                name = html.escape(name)
            name = name.replace("\n", "<br>")  # use HTML line breaks
            output += name + "|"

        output += "\n"
        # insert GitHub header line separator
        output += "|" + "|".join("---" for i in range(self.col_count)) + "|\n"

        # skip first row in details if header is part of the table
        j = 0 if self.header.external else 1

        # iterate over detail rows
        for row in cells[j:]:
            line = "|"
            for i, cell in enumerate(row):
                # replace None cells with empty string
                # use HTML line break tag
                if cell is None:
                    cell = ""
                line += cell + "|"
            line += "\n"
            output += line
        return output + "\n"

    def to_html(self):
        """Output the table as an HTML ``<table>`` string.

        With span placements (from ``find_tables(refine=True)``) each
        placement's colspan/rowspan and th/td tag are honoured and a
        section-label row collapses to one spanning ``<th>``. Otherwise a flat
        td-only table is built from :meth:`extract`.
        """
        if self.placements is not None:
            return render_table_html(self.placements, self.section_rows)
        # No placements: flat td-only grid from extract().
        rows = [
            [
                SpanCell(bbox=None, text=(cell or ""), colspan=1, rowspan=1)
                for cell in row
            ]
            for row in self.extract()
        ]
        return render_table_html(rows)

    def _data_rows(self):
        rows = self.extract()
        return rows if self.header.external else rows[1:]

    def to_pandas(self, **kwargs):
        """Return a pandas DataFrame version of the table."""
        try:
            import pandas as pd
        except ModuleNotFoundError:
            pymupdf.message("Package 'pandas' is not installed")
            raise

        pd_dict = {}
        extract = self._data_rows()
        names = list(self.header.names)
        hdr_len = len(names)
        # ensure uniqueness of column names
        for i in range(hdr_len):
            name = names[i]
            if not name:
                names[i] = f"Col{i}"
        if hdr_len != len(set(names)):
            for i in range(hdr_len):
                name = names[i]
                if name != f"Col{i}":
                    names[i] = f"{i}-{name}"

        for i in range(hdr_len):
            key = names[i]
            value = []
            for j in range(len(extract)):
                value.append(extract[j][i])
            pd_dict[key] = value

        return pd.DataFrame(pd_dict)

    def _get_header(self, y_tolerance=3):
        """Identify the table header.

        *** PyMuPDF extension. ***

        Starting from the first line above the table upwards, check if it
        qualifies to be part of the table header.

        Criteria include:
        * A one-line table never has an extra header.
        * Column borders must not intersect any word. If this happens, all
          text of this line and above of it is ignored.
        * No excess inter-line distance: If a line further up has a distance
          of more than 1.5 times of its font size, it will be ignored and
          all lines above of it.
        * Must have same text properties.
        * Starting with the top table line, a bold text property cannot change
          back to non-bold.

        If not all criteria are met (or there is no text above the table),
        the first table row is assumed to be the header.
        """
        page = self.page
        y_delta = y_tolerance

        def top_row_bg_color(self):
            """
            Compare top row background color with color of same-sized bbox
            above. If different, return True indicating that the original
            table top row is already the header.
            """
            bbox0 = pymupdf.Rect(self.rows[0].bbox)
            bboxt = bbox0 + (0, -bbox0.height, 0, -bbox0.height)  # area above
            top_color0 = page.get_pixmap(clip=bbox0).color_topusage()[1]
            top_colort = page.get_pixmap(clip=bboxt).color_topusage()[1]
            if top_color0 != top_colort:
                return True  # top row is header
            return False

        def row_has_bold(bbox):
            """Check if a row contains some bold text.

            If e.g. true for the top row, then it will be used as (internal)
            column header row if any of the following is true:
            * the previous (above) text line has no bold span
            * the second table row text has no bold span

            Returns True if any spans are bold else False.
            """
            # This table's own character snapshot, so a lazily computed header
            # reads the same characters an eager one would have.
            chars = self._chars if self._chars is not None else CHARS
            return any(
                c["bold"]
                for c in chars
                if rect_in_rect((c["x0"], c["top"], c["x1"], c["bottom"]), bbox)
            )

        try:
            row = self.rows[0]
            cells = row.cells
            bbox = pymupdf.Rect(row.bbox)
        except IndexError:  # this table has no rows
            return None

        # return this if we determine that the top row is the header
        header_top_row = TableHeader(bbox, cells, self.extract()[0], False)

        # 1-line tables have no extra header
        if len(self.rows) < 2:
            return header_top_row

        # 1-column tables have no extra header
        if len(cells) < 2:
            return header_top_row

        # assume top row is the header if second row is empty
        row2 = self.rows[1]  # second row
        if all(c is None for c in row2.cells):  # no valid cell bboxes in row2
            return header_top_row

        # Special check: is top row bold?
        top_row_bold = row_has_bold(bbox)

        # assume top row is header if it is bold and any cell
        # of 2nd row is non-bold
        if top_row_bold and not row_has_bold(row2.bbox):
            return header_top_row

        if top_row_bg_color(self):
            # if area above top row has a different background color,
            # then top row is already the header
            return header_top_row

        # column coordinates (x1 values) in top row
        col_x = [c[2] if c is not None else None for c in cells[:-1]]

        # clip = page area above the table
        # We will inspect this area for text qualifying as column header.
        clip = +bbox  # take row 0 bbox
        clip.y0 = 0  # start at top of page
        clip.y1 = bbox.y0  # end at top of table

        blocks = page.get_text("dict", clip=clip, flags=pymupdf.TEXTFLAGS_TEXT)[
            "blocks"
        ]
        # non-empty, non-superscript spans above table, sorted descending by y1
        spans = sorted(
            [
                s
                for b in blocks
                for l in b["lines"]
                for s in l["spans"]
                if not (
                    white_spaces.issuperset(s["text"])
                    or s["flags"] & pymupdf.TEXT_FONT_SUPERSCRIPT
                )
            ],
            key=lambda s: s["bbox"][3],
            reverse=True,
        )

        select = []  # y1 coordinates above, sorted descending
        line_heights = []  # line heights above, sorted descending
        line_bolds = []  # bold indicator per line above, same sorting

        # walk through the spans and fill above 3 lists
        for i in range(len(spans)):
            s = spans[i]
            y1 = s["bbox"][3]  # span bottom
            h = y1 - s["bbox"][1]  # span bbox height
            bold = s["flags"] & pymupdf.TEXT_FONT_BOLD

            # use first item to start the lists
            if i == 0:
                select.append(y1)
                line_heights.append(h)
                line_bolds.append(bold)
                continue

            # get previous items from the 3 lists
            y0 = select[-1]
            h0 = line_heights[-1]
            bold0 = line_bolds[-1]

            # if fitting in height of previous span, modify bbox
            if y0 - y1 <= y_delta or abs((y0 - h0) - s["bbox"][1]) <= y_delta:
                s["bbox"] = (s["bbox"][0], y0 - h0, s["bbox"][2], y0)
                spans[i] = s
                line_heights[-1] = min(h0, h)
                if bold:
                    line_bolds[-1] = bold
                continue
            if bold0 and not bold:
                break  # stop if switching from bold to non-bold
            if y0 - y1 > 1.5 * h0:
                break  # stop if distance to previous line too large
            select.append(y1)
            line_heights.append(h)
            line_bolds.append(bold)

        if select == []:  # nothing above the table?
            return header_top_row

        select = select[:5]  # accept up to 5 lines for an external header

        # assume top row as header if text above is too far away
        if bbox.y0 - select[0] >= line_heights[0]:
            return header_top_row

        # accept top row as header if bold, but line above is not
        if top_row_bold and not line_bolds[0]:
            return header_top_row

        if spans == []:  # nothing left above the table, return top row
            return header_top_row

        # re-compute clip above table
        nclip = pymupdf.EMPTY_RECT()
        for s in [s for s in spans if s["bbox"][3] >= select[-1]]:
            nclip |= s["bbox"]
        if not nclip.is_empty:
            clip = nclip

        clip.y1 = bbox.y0  # make sure we still include every word above

        # Confirm that no word in clip is intersecting a column separator
        word_rects = [pymupdf.Rect(w[:4]) for w in page.get_text("words", clip=clip)]
        word_tops = sorted(list(set([r[1] for r in word_rects])), reverse=True)

        select = []

        # exclude lines with words that intersect a column border
        for top in word_tops:
            intersecting = [
                (x, r)
                for x in col_x
                if x is not None
                for r in word_rects
                if r[1] == top and r[0] < x and r[2] > x
            ]
            if intersecting == []:
                select.append(top)
            else:  # detected a word crossing a column border
                break

        if select == []:  # nothing left over: return first row
            return header_top_row

        hdr_bbox = +clip  # compute the header cells
        hdr_bbox.y0 = select[-1]  # hdr_bbox top is smallest top coord of words
        hdr_cells = [
            (c[0], hdr_bbox.y0, c[2], hdr_bbox.y1) if c is not None else None
            for c in cells
        ]

        # adjust left/right of header bbox
        hdr_bbox.x0 = self.bbox[0]
        hdr_bbox.x1 = self.bbox[2]

        # column names: no line breaks, no excess spaces
        hdr_names = [
            (
                page.get_textbox(c).replace("\n", " ").replace("  ", " ").strip()
                if c is not None
                else ""
            )
            for c in hdr_cells
        ]
        return TableHeader(tuple(hdr_bbox), hdr_cells, hdr_names, True)


@dataclass
class TableSettings:
    vertical_strategy: str = "lines"
    horizontal_strategy: str = "lines"
    explicit_vertical_lines: list = None
    explicit_horizontal_lines: list = None
    snap_tolerance: float = DEFAULT_SNAP_TOLERANCE
    snap_x_tolerance: float = UNSET
    snap_y_tolerance: float = UNSET
    join_tolerance: float = DEFAULT_JOIN_TOLERANCE
    join_x_tolerance: float = UNSET
    join_y_tolerance: float = UNSET
    edge_min_length: float = 3
    min_words_vertical: float = DEFAULT_MIN_WORDS_VERTICAL
    min_words_horizontal: float = DEFAULT_MIN_WORDS_HORIZONTAL
    intersection_tolerance: float = 3
    intersection_x_tolerance: float = UNSET
    intersection_y_tolerance: float = UNSET
    text_settings: dict = None

    def __post_init__(self) -> "TableSettings":
        """Clean up user-provided table settings.

        Validates that the table settings provided consists of acceptable values and
        returns a cleaned up version. The cleaned up version fills out the missing
        values with the default values in the provided settings.

        TODO: Can be further used to validate that the values are of the correct
            type. For example, raising a value error when a non-boolean input is
            provided for the key ``keep_blank_chars``.

        :param table_settings: User-provided table settings.
        :returns: A cleaned up version of the user-provided table settings.
        :raises ValueError: When an unrecognised key is provided.
        """

        for setting in NON_NEGATIVE_SETTINGS:
            if (getattr(self, setting) or 0) < 0:
                raise ValueError(f"Table setting '{setting}' cannot be negative")

        for orientation in ["horizontal", "vertical"]:
            strategy = getattr(self, orientation + "_strategy")
            if strategy not in TABLE_STRATEGIES:
                raise ValueError(
                    f"{orientation}_strategy must be one of"
                    f'{{{",".join(TABLE_STRATEGIES)}}}'
                )

        if self.text_settings is None:
            self.text_settings = {}

        # This next section is for backwards compatibility
        for attr in ["x_tolerance", "y_tolerance"]:
            if attr not in self.text_settings:
                self.text_settings[attr] = self.text_settings.get("tolerance", 3)

        if "tolerance" in self.text_settings:
            del self.text_settings["tolerance"]
        # End of that section

        for attr, fallback in [
            ("snap_x_tolerance", "snap_tolerance"),
            ("snap_y_tolerance", "snap_tolerance"),
            ("join_x_tolerance", "join_tolerance"),
            ("join_y_tolerance", "join_tolerance"),
            ("intersection_x_tolerance", "intersection_tolerance"),
            ("intersection_y_tolerance", "intersection_tolerance"),
        ]:
            if getattr(self, attr) is UNSET:
                setattr(self, attr, getattr(self, fallback))

        return self

    @classmethod
    def resolve(cls, settings=None):
        if settings is None:
            return cls()
        elif isinstance(settings, cls):
            return settings
        elif isinstance(settings, dict):
            core_settings = {}
            text_settings = {}
            for k, v in settings.items():
                if k[:5] == "text_":
                    text_settings[k[5:]] = v
                else:
                    core_settings[k] = v
            core_settings["text_settings"] = text_settings
            return cls(**core_settings)
        else:
            raise ValueError(f"Cannot resolve settings: {settings}")


@contextmanager
def _table_page(page):
    """Find tables in displayed coordinates without changing the source PDF."""
    if not page.rotation:
        yield page
        return
    with pymupdf.open() as doc:
        doc.insert_pdf(page.parent, from_page=page.number, to_page=page.number)
        view = doc[0]
        view.remove_rotation()
        yield view


class _LayoutTable(Table):
    """A completed layout table. Its cell boxes bound text, not grid lines."""

    def __init__(self, page, output, model_cells=()):
        self._data = output if isinstance(output, TableData) else None
        if self._data is not None:
            bbox, markup = output.bbox, None
            rows, cols = output.row_count, output.col_count
            self._grid, self._texts = output.boxes, output.texts
            model_cells = output.cells
        else:
            bbox, markup, rows, cols, boxes, texts = output
            self._grid = tuple(tuple(tuple(c) if c is not None else None for c in row) for row in boxes)
            self._texts = tuple(tuple(row) for row in texts)
        if not rows or not cols or len(self._grid) != rows or len(self._texts) != rows or any(
            len(row) != cols for row in self._grid + self._texts
        ):
            raise ValueError("Invalid layout table dimensions")
        cells = [cell for row in self._grid for cell in row if cell is not None]
        super().__init__(page, cells, bbox=tuple(bbox))
        self._markup = markup
        self._overrides = None
        self._model_cells = model_cells
        self.header_rows = _layout_header_depth(model_cells)

    def _set_placements(self, cells):
        """Keep model spans when an explicit union retains this primary."""
        # SpanCell positions are implicit. Pad real gaps, but skip positions
        # already covered by a merged cell so later anchors stay in their column.
        anchors = {(c.row, c.col): c for c in cells}
        covered_until = [0] * self.col_count
        self.placements = []
        for i, row in enumerate(self._grid):
            placements = []
            for j, box in enumerate(row):
                if i < covered_until[j]:
                    continue
                cell = anchors.get((i, j))
                if cell is None:
                    tag = "th" if i < self.header_rows else "td"
                    placements.append(SpanCell(None, "", 1, 1, tag=tag))
                    continue
                for k in range(j, j + cell.col_span):
                    covered_until[k] = i + cell.row_span
                is_header = cell.column_header or cell.row_header or cell.row_section or i < self.header_rows
                placements.append(SpanCell(
                    box, cell.text, cell.col_span, cell.row_span, tag="th" if is_header else "td"
                ))
            self.placements.append(placements)
        self.section_rows = tuple(sorted({c.row for c in cells if c.row_section}))

    @property
    def rows(self):
        # Reconstructing rows by equal x/y coordinates destroys irregular
        # alignments and merges. Return independent lists, like Table.rows.
        return [TableRow(list(row)) for row in self._grid]

    @property
    def row_count(self):
        return len(self._grid)

    @property
    def col_count(self):
        return len(self._grid[0])

    def _get_header(self, y_tolerance=3):
        depth = self.header_rows
        names = _layout_column_names(self._texts, self._model_cells, depth, "\n")
        if depth == 0:
            return TableHeader(None, [None] * self.col_count, names, False)
        boxes = [CellGroup(col).bbox for col in zip(*self._grid[:depth])]
        return TableHeader(CellGroup(boxes).bbox, boxes, names, False)

    def _data_rows(self):
        return self.extract()[self.header_rows:]

    def extract(self, **kwargs):
        if not kwargs:
            return [list(row) for row in self._texts]
        # Explicit character grouping options request the text extractor.
        # Keep the snapshot local and leave any outer find_tables state alone.
        if self._chars is None:
            token = _CHARS_VAR.set([])
            try:
                with _table_page(self.page) as view:
                    self.textpage = make_chars(view)
                self._chars = list(CHARS)
            finally:
                _CHARS_VAR.reset(token)
        return super().extract(**kwargs)

    def _native_markdown_overrides(self):
        """Snapshot only PDF formatting that differs from the model grid.

        Use the same PDF fragments for plain-text verification, normal and
        clean Markdown. Never store the page-sized RAWDICT on the table.
        """
        if self._overrides is not None:
            return self._overrides
        if self.page.parent is None or self.page.parent.is_closed:
            return {}
        changes = {}
        blocks = None
        for i in range(1, self.row_count):
            for j, box in enumerate(self._grid[i]):
                text = self._texts[i][j]
                if text is None or not box:
                    continue
                if blocks is None:
                    with _table_page(self.page) as view:
                        blocks = view.get_textpage(flags=textpage_flags()).extractRAWDICT()["blocks"]
                pieces = tuple(_cell_fragments(blocks, box))
                plain = _compose_cell(pieces, False, False)
                if plain.split() != text.split():
                    continue
                normal = _compose_cell(pieces, True, False)
                escaped = normal if html.escape(plain) == plain else _compose_cell(pieces, True, True)
                if normal != text or escaped != html.escape(text):
                    changes[i, j] = (normal, escaped)
        self._overrides = changes
        return changes

    def to_markdown(self, clean=False, fill_empty=True):
        """Retain native line breaks and character styles on matching text."""
        changes = self._native_markdown_overrides()
        if not changes and self._data is not None:
            return self._data.to_markdown(clean=clean, fill_empty=fill_empty)
        rows = self.extract()
        if clean:
            for row in rows:
                for j, text in enumerate(row):
                    if text is not None:
                        row[j] = html.escape(text)
        for (i, j), variants in changes.items():
            rows[i][j] = variants[bool(clean)]
        return _layout_table_markdown(rows, self._model_cells, fill_empty=fill_empty, clean=clean)

    def to_html(self):
        return self._data.to_html() if self._data is not None else self._markup


class TableFinder:
    """
    Given a PDF page, find plausible table structures.

    Largely borrowed from Anssi Nurminen's master's thesis:
    http://dspace.cc.tut.fi/dpub/bitstream/handle/123456789/21520/Nurminen.pdf?sequence=3

    ... and inspired by Tabula:
    https://github.com/tabulapdf/tabula-extractor/issues/16
    """

    def __init__(self, page, settings=None, *, cell_group_filter=None, _tables=None):
        self.page = weakref.proxy(page)
        self.textpage = None
        self.settings = TableSettings.resolve(settings)
        if _tables is not None:
            self.tables = _tables
            self.cells = [cell for table in _tables for cell in table.cells]
            self.edges = []
            self.intersections = {}
            return
        self.edges = self.get_edges()
        self.intersections = edges_to_intersections(
            self.edges,
            self.settings.intersection_x_tolerance,
            self.settings.intersection_y_tolerance,
        )
        self.cells = intersections_to_cells(self.intersections)
        groups = cells_to_tables(self.page, self.cells)
        if cell_group_filter is not None:
            # Internal hook: the union stage decides admission on the cell groups,
            # so a rejected candidate never becomes a Table at all.
            groups = cell_group_filter(self.page, groups)
        self.tables = [Table(self.page, group) for group in groups]

    def get_edges(self) -> list:
        settings = self.settings

        for orientation in ["vertical", "horizontal"]:
            strategy = getattr(settings, orientation + "_strategy")
            if strategy == "explicit":
                lines = getattr(settings, "explicit_" + orientation + "_lines")
                if len(lines) < 2:
                    raise ValueError(
                        f"If {orientation}_strategy == 'explicit', "
                        f"explicit_{orientation}_lines "
                        f"must be specified as a list/tuple of two or more "
                        f"floats/ints."
                    )

        v_strat = settings.vertical_strategy
        h_strat = settings.horizontal_strategy

        if v_strat == "text" or h_strat == "text":
            words = extract_words(CHARS, **(settings.text_settings or {}))
        else:
            words = []

        v_explicit = []
        for desc in settings.explicit_vertical_lines or []:
            if isinstance(desc, dict):
                for e in obj_to_edges(desc):
                    if e["orientation"] == "v":
                        v_explicit.append(e)
            else:
                v_explicit.append(
                    {
                        "x0": desc,
                        "x1": desc,
                        "top": self.page.rect[1],
                        "bottom": self.page.rect[3],
                        "height": self.page.rect[3] - self.page.rect[1],
                        "orientation": "v",
                    }
                )

        if v_strat == "lines":
            v_base = filter_edges(EDGES, "v")
        elif v_strat == "lines_strict":
            v_base = filter_edges(EDGES, "v", edge_type="line")
        elif v_strat == "text":
            v_base = words_to_edges_v(words, word_threshold=settings.min_words_vertical)
        elif v_strat == "explicit":
            v_base = []
        else:
            v_base = []

        v = v_base + v_explicit

        h_explicit = []
        for desc in settings.explicit_horizontal_lines or []:
            if isinstance(desc, dict):
                for e in obj_to_edges(desc):
                    if e["orientation"] == "h":
                        h_explicit.append(e)
            else:
                h_explicit.append(
                    {
                        "x0": self.page.rect[0],
                        "x1": self.page.rect[2],
                        "width": self.page.rect[2] - self.page.rect[0],
                        "top": desc,
                        "bottom": desc,
                        "orientation": "h",
                    }
                )

        if h_strat == "lines":
            h_base = filter_edges(EDGES, "h")
        elif h_strat == "lines_strict":
            h_base = filter_edges(EDGES, "h", edge_type="line")
        elif h_strat == "text":
            h_base = words_to_edges_h(
                words, word_threshold=settings.min_words_horizontal
            )
        elif h_strat == "explicit":
            h_base = []
        else:
            h_base = []

        h = h_base + h_explicit

        edges = list(v) + list(h)

        edges = merge_edges(
            edges,
            snap_x_tolerance=settings.snap_x_tolerance,
            snap_y_tolerance=settings.snap_y_tolerance,
            join_x_tolerance=settings.join_x_tolerance,
            join_y_tolerance=settings.join_y_tolerance,
        )

        return filter_edges(edges, min_length=settings.edge_min_length)

    def __getitem__(self, i):
        tcount = len(self.tables)
        if i >= tcount or i < -tcount:
            raise IndexError("table not on page")
        return self.tables[i]


"""
Start of PyMuPDF interface code.
The following functions are executed when "page.find_tables()" is called.

* make_chars: Fills the CHARS list with text character information extracted
              via "rawdict" text extraction. Items in CHARS are formatted
              as expected by the table code.
* make_edges: Fills the EDGES list with vector graphic information extracted
              via "get_drawings". Items in EDGES are formatted as expected
              by the table code.

The lists CHARS and EDGES are used to replace respective document access
of pdfplumber or, respectively pdfminer.
The table code has been modified to use these lists instead of accessing
page information themselves.
"""


# -----------------------------------------------------------------------------
# Extract all page characters to fill the CHARS list
# -----------------------------------------------------------------------------
def make_chars(page, clip=None):
    """Extract text as "rawdict" to fill CHARS."""
    chars = CHARS._list()  # bind once: avoid per-append proxy overhead below
    page_number = page.number + 1
    page_height = page.rect.height
    ctm = page.transformation_matrix
    TEXTPAGE = page.get_textpage(clip=clip, flags=textpage_flags())
    blocks = page.get_text("rawdict", textpage=TEXTPAGE)["blocks"]
    doctop_base = page_height * page.number
    for block in blocks:
        for line in block["lines"]:
            ldir = line["dir"]  # = (cosine, sine) of angle
            ldir = (round(ldir[0], 4), round(ldir[1], 4))
            matrix = pymupdf.Matrix(ldir[0], -ldir[1], ldir[1], ldir[0], 0, 0)
            if ldir[1] == 0:
                upright = True
            else:
                upright = False
            for span in sorted(line["spans"], key=lambda s: s["bbox"][0]):
                fontname = span["font"]
                fontsize = span["size"]
                # Line top relative to the baseline: the normalised ascender
                # times the font size, which is what the quad correction with
                # small glyph heights uses for the top of every char box.
                # With quad corrections off each char keeps its exact glyph
                # box instead, so a "." starts far below the digits around
                # it; grouping by this value keeps such chars on their line.
                # Vertical lines (page rotated by 90 or 270 degrees) stack along
                # x; for them the two box edges along x are derived the same way
                # ("line_x0", "line_x1"). The normalised ascender and descender
                # add up to the font size, so the descender side is the rest.
                asc = span.get("ascender", 0.8)
                dsc = span.get("descender", -0.2)
                if asc < 1e-3:  # glyphless font, same fallback as the quad correction
                    asc, dsc = 0.9, -0.1
                line_ascent = fontsize * (asc / (asc - dsc) if asc - dsc > 0 else 0.8)
                span_bold = bool(
                    span["flags"] & pymupdf.TEXT_FONT_BOLD or span["char_flags"] & 8
                )
                color = pymupdf.sRGB_to_pdf(span["color"])
                for char in sorted(span["chars"], key=lambda c: c["bbox"][0]):
                    bbox = pymupdf.Rect(char["bbox"])
                    bbox_ctm = bbox * ctm
                    origin = pymupdf.Point(char["origin"]) * ctm
                    matrix.e = origin.x
                    matrix.f = origin.y
                    text = char["c"]
                    char_dict = {
                        "adv": bbox.x1 - bbox.x0 if upright else bbox.y1 - bbox.y0,
                        "bottom": bbox.y1,
                        "doctop": bbox.y0 + doctop_base,
                        "line_top": char["origin"][1] - line_ascent + doctop_base,
                        "fontname": fontname,
                        "height": bbox.y1 - bbox.y0,
                        "matrix": tuple(matrix),
                        "ncs": "DeviceRGB",
                        "non_stroking_color": color,
                        "non_stroking_pattern": None,
                        "object_type": "char",
                        "page_number": page_number,
                        "size": fontsize if upright else bbox.y1 - bbox.y0,
                        "stroking_color": color,
                        "stroking_pattern": None,
                        "bold": span_bold,
                        "text": text,
                        "top": bbox.y0,
                        "upright": upright,
                        "width": bbox.x1 - bbox.x0,
                        "x0": bbox.x0,
                        "x1": bbox.x1,
                        "y0": bbox_ctm.y0,
                        "y1": bbox_ctm.y1,
                    }
                    if not upright and ldir[0] == 0:
                        ox = char["origin"][0]
                        if ldir[1] > 0:  # glyph top points to +x
                            char_dict["line_x0"] = ox - (fontsize - line_ascent)
                            char_dict["line_x1"] = ox + line_ascent
                        else:  # glyph top points to -x
                            char_dict["line_x0"] = ox - line_ascent
                            char_dict["line_x1"] = ox + (fontsize - line_ascent)
                    chars.append(char_dict)
    return TEXTPAGE


# ------------------------------------------------------------------------
# Extract all page vector graphics to fill the EDGES list.
# We are ignoring Bézier curves completely and are converting everything
# else to lines.
# ------------------------------------------------------------------------
def _is_line_like(rect, min_length):
    """Whether a rectangle is thin enough to be a simulated line."""
    return (rect.width <= min_length and rect.width < rect.height) or (
        rect.height <= min_length and rect.height < rect.width
    )


def _is_batched_rule(rect, min_length):
    """Whether a rectangle inside a large fill path is a simulated line.

    A path's aggregate bbox is no evidence about its individual items, so a thin
    rectangle batched into a large fill can still be a grid rule. A thin *and
    short* one cannot: dot screens and vector-drawn glyph fragments consist of
    rectangles that are small in both directions, and a few hundred of them snap
    and join into one long spurious edge. A rule reaches at least the minimum
    edge length along its length, which is the same bound filter_edges() applies
    to the finished edges."""
    return _is_line_like(rect, min_length) and max(rect.width, rect.height) > min_length


def make_edges(page, clip=None, tset=None, paths=None, add_lines=None, add_boxes=None):
    edges = EDGES._list()  # bind once: avoid per-append proxy overhead below
    snap_x = tset.snap_x_tolerance
    snap_y = tset.snap_y_tolerance
    min_length = tset.edge_min_length
    lines_strict = (
        tset.vertical_strategy == "lines_strict"
        or tset.horizontal_strategy == "lines_strict"
    )
    page_height = page.rect.height
    doctop_basis = page.number * page_height
    page_number = page.number + 1
    prect = page.rect
    if page.rotation in (90, 270):
        w, h = prect.br
        prect = pymupdf.Rect(0, 0, h, w)
    if clip is not None:
        clip = pymupdf.Rect(clip)
    else:
        clip = prect

    def are_neighbors(r1, r2):
        """Detect whether r1, r2 are neighbors.

        Defined as:
        The minimum distance between points of r1 and points of r2 is not
        larger than some delta.

        This check supports empty rect-likes and thus also lines.

        Note:
        This type of check is MUCH faster than native Rect containment checks.
        """
        if (  # check if x-coordinates of r1 are within those of r2
            r2.x0 - snap_x <= r1.x0 <= r2.x1 + snap_x
            or r2.x0 - snap_x <= r1.x1 <= r2.x1 + snap_x
        ) and (  # ... same for y-coordinates
            r2.y0 - snap_y <= r1.y0 <= r2.y1 + snap_y
            or r2.y0 - snap_y <= r1.y1 <= r2.y1 + snap_y
        ):
            return True

        # same check with r1 / r2 exchanging their roles (this is necessary!)
        if (
            r1.x0 - snap_x <= r2.x0 <= r1.x1 + snap_x
            or r1.x0 - snap_x <= r2.x1 <= r1.x1 + snap_x
        ) and (
            r1.y0 - snap_y <= r2.y0 <= r1.y1 + snap_y
            or r1.y0 - snap_y <= r2.y1 <= r1.y1 + snap_y
        ):
            return True
        return False

    def clean_graphics(npaths=None):
        """Detect and join rectangles of "connected" vector graphics."""
        if npaths is None:
            allpaths = _get_table_drawings(page, native=True)
        else:  # accept passed-in vector graphics
            allpaths = npaths[:]  # paths relevant for table detection
        paths = []
        bbox_paths = []  # paths that may contribute an enveloping bbox
        for p in allpaths:
            # If only looking at lines, we ignore fill-only paths, except
            # simulated lines (i.e. small width or height) -- including the ones
            # batched inside a large path. Some producers put hundreds of thin
            # grid rules into a single fill path, whose aggregate bbox is large
            # although every relevant item in it is a simulated line. A path's
            # bbox is not evidence about its individual items, so drop the path
            # and keep those items (see _is_batched_rule). They contribute no
            # enveloping bbox: bbox_paths holds only the paths whose own rect is
            # real graphics.
            # A fill+stroke path whose stroke has the same color as its fill
            # (both opaque) draws no visible border either, so it is treated
            # like a fill-only path, e.g. white redaction boxes: issue #5175.
            is_invisible_fs = (
                p["type"] == "fs"
                and p.get("fill") == p.get("color")
                and p.get("fill_opacity") == 1
                and p.get("stroke_opacity") == 1
            )
            if (
                lines_strict
                and (p["type"] == "f" or is_invisible_fs)
                and p["rect"].width > snap_x
                and p["rect"].height > snap_y
            ):
                line_items = [
                    item
                    for item in p["items"]
                    if item[0] == "re" and _is_batched_rule(item[1].normalize(), min_length)
                ]
                if line_items:
                    line_path = p.copy()
                    line_path["items"] = line_items
                    paths.append(line_path)
                continue
            paths.append(p)
            bbox_paths.append(p)

        # start with all vector graphics rectangles
        prects = sorted(set([p["rect"] for p in bbox_paths]), key=lambda r: (r.y1, r.x0))
        new_rects = []  # the final list of joined rectangles
        # ----------------------------------------------------------------
        # Strategy: Join rectangles that "almost touch" each other.
        # Extend first rectangle with any other that is a "neighbor".
        # Then move it to the final list and continue with the rest.
        # ----------------------------------------------------------------
        while prects:  # the algorithm will empty this list
            prect0 = prects[0]  # copy of first rectangle (performance reasons!)
            repeat = True
            while repeat:  # this loop extends first rect in list
                repeat = False  # set to true again if some other rect touches
                for i in range(len(prects) - 1, 0, -1):  # run backwards
                    if are_neighbors(prect0, prects[i]):  # close enough to rect 0?
                        prect0 |= prects[i].tl  # extend rect 0
                        prect0 |= prects[i].br  # extend rect 0
                        del prects[i]  # delete this rect
                        repeat = True  # keep checking the rest

            # move rect 0 over to result list if there is some text in it
            if chars_in_rect(CHARS, prect0):
                # contains text, so accept it as a table bbox candidate
                new_rects.append(prect0)
            del prects[0]  # remove from rect list

        return new_rects, paths

    bboxes, paths = clean_graphics(npaths=paths)

    def is_parallel(p1, p2):
        """Check if line is roughly axis-parallel."""
        if abs(p1.x - p2.x) <= snap_x or abs(p1.y - p2.y) <= snap_y:
            return True
        return False

    def make_line(p, p1, p2, clip):
        """Given 2 points, make a line dictionary for table detection."""
        if not is_parallel(p1, p2):  # only accepting axis-parallel lines
            return {}
        # compute the extremal values
        x0 = min(p1.x, p2.x)
        x1 = max(p1.x, p2.x)
        y0 = min(p1.y, p2.y)
        y1 = max(p1.y, p2.y)

        # check for outside clip
        if x0 > clip.x1 or x1 < clip.x0 or y0 > clip.y1 or y1 < clip.y0:
            return {}

        if x0 < clip.x0:
            x0 = clip.x0  # adjust to clip boundary

        if x1 > clip.x1:
            x1 = clip.x1  # adjust to clip boundary

        if y0 < clip.y0:
            y0 = clip.y0  # adjust to clip boundary

        if y1 > clip.y1:
            y1 = clip.y1  # adjust to clip boundary

        width = x1 - x0  # from adjusted values
        height = y1 - y0  # from adjusted values
        if width == height == 0:
            return {}  # nothing left to deal with
        line_dict = {
            "x0": x0,
            "y0": page_height - y0,
            "x1": x1,
            "y1": page_height - y1,
            "width": width,
            "height": height,
            "pts": [(x0, y0), (x1, y1)],
            "linewidth": p["width"],
            "stroke": True,
            "fill": False,
            "evenodd": False,
            "stroking_color": p["color"] if p["color"] else p["fill"],
            "non_stroking_color": None,
            "object_type": "line",
            "page_number": page_number,
            "stroking_pattern": None,
            "non_stroking_pattern": None,
            "top": y0,
            "bottom": y1,
            "doctop": y0 + doctop_basis,
        }
        return line_dict

    for p in paths:
        items = p["items"]  # items in this path

        # if 'closePath', add a line from last to first point
        if p["closePath"] and items[0][0] == "l" and items[-1][0] == "l":
            items.append(("l", items[-1][2], items[0][1]))

        for i in items:
            if i[0] not in ("l", "re", "qu"):
                continue  # ignore anything else

            if i[0] == "l":  # a line
                p1, p2 = i[1:]
                line_dict = make_line(p, p1, p2, clip)
                if line_dict:
                    edges.append(line_to_edge(line_dict))

            elif i[0] == "re":
                # A rectangle: decompose into 4 lines, but filter out
                # the ones that simulate a line
                rect = i[1].normalize()  # normalize the rectangle

                if _is_line_like(rect, min_length):  # simulates a single line
                    if rect.width < rect.height:  # a vertical one
                        x = abs(rect.x1 + rect.x0) / 2  # take middle value for x
                        p1 = pymupdf.Point(x, rect.y0)
                        p2 = pymupdf.Point(x, rect.y1)
                    else:  # a horizontal one
                        y = abs(rect.y1 + rect.y0) / 2  # take middle value for y
                        p1 = pymupdf.Point(rect.x0, y)
                        p2 = pymupdf.Point(rect.x1, y)
                    line_dict = make_line(p, p1, p2, clip)
                    if line_dict:
                        edges.append(line_to_edge(line_dict))
                    continue

                line_dict = make_line(p, rect.tl, rect.bl, clip)
                if line_dict:
                    edges.append(line_to_edge(line_dict))

                line_dict = make_line(p, rect.bl, rect.br, clip)
                if line_dict:
                    edges.append(line_to_edge(line_dict))

                line_dict = make_line(p, rect.br, rect.tr, clip)
                if line_dict:
                    edges.append(line_to_edge(line_dict))

                line_dict = make_line(p, rect.tr, rect.tl, clip)
                if line_dict:
                    edges.append(line_to_edge(line_dict))

            else:  # must be a quad
                # we convert it into (up to) 4 lines
                ul, ur, ll, lr = i[1]

                line_dict = make_line(p, ul, ll, clip)
                if line_dict:
                    edges.append(line_to_edge(line_dict))

                line_dict = make_line(p, ll, lr, clip)
                if line_dict:
                    edges.append(line_to_edge(line_dict))

                line_dict = make_line(p, lr, ur, clip)
                if line_dict:
                    edges.append(line_to_edge(line_dict))

                line_dict = make_line(p, ur, ul, clip)
                if line_dict:
                    edges.append(line_to_edge(line_dict))

    path = {"color": (0, 0, 0), "fill": None, "width": 1}
    for bbox in bboxes:  # add the border lines for all enveloping bboxes
        line_dict = make_line(path, bbox.tl, bbox.tr, clip)
        if line_dict:
            edges.append(line_to_edge(line_dict))

        line_dict = make_line(path, bbox.bl, bbox.br, clip)
        if line_dict:
            edges.append(line_to_edge(line_dict))

        line_dict = make_line(path, bbox.tl, bbox.bl, clip)
        if line_dict:
            edges.append(line_to_edge(line_dict))

        line_dict = make_line(path, bbox.tr, bbox.br, clip)
        if line_dict:
            edges.append(line_to_edge(line_dict))

    if add_lines is not None:  # add user-specified lines
        assert isinstance(add_lines, (tuple, list))
    else:
        add_lines = []
    for p1, p2 in add_lines:
        p1 = pymupdf.Point(p1)
        p2 = pymupdf.Point(p2)
        line_dict = make_line(path, p1, p2, clip)
        if line_dict:
            edges.append(line_to_edge(line_dict))

    if add_boxes is not None:  # add user-specified rectangles
        assert isinstance(add_boxes, (tuple, list))
    else:
        add_boxes = []
    for box in add_boxes:
        r = pymupdf.Rect(box)
        line_dict = make_line(path, r.tl, r.bl, clip)
        if line_dict:
            edges.append(line_to_edge(line_dict))
        line_dict = make_line(path, r.bl, r.br, clip)
        if line_dict:
            edges.append(line_to_edge(line_dict))
        line_dict = make_line(path, r.br, r.tr, clip)
        if line_dict:
            edges.append(line_to_edge(line_dict))
        line_dict = make_line(path, r.tr, r.tl, clip)
        if line_dict:
            edges.append(line_to_edge(line_dict))


def page_rotation_set0(page):
    """Nullify page rotation.

    To correctly detect tables, page rotation must be zero.
    This function performs the necessary adjustments and returns information
    for reverting this changes.
    """
    mediabox = page.mediabox
    rot = page.rotation  # contains normalized rotation value
    # need to derotate the page's content
    mb = page.mediabox  # current mediabox

    if rot == 90:
        # before derotation, shift content horizontally
        mat0 = pymupdf.Matrix(1, 0, 0, 1, mb.y1 - mb.x1 - mb.x0 - mb.y0, 0)
    elif rot == 270:
        # before derotation, shift content vertically
        mat0 = pymupdf.Matrix(1, 0, 0, 1, 0, mb.x1 - mb.y1 - mb.y0 - mb.x0)
    else:
        mat0 = pymupdf.Matrix(1, 0, 0, 1, -2 * mb.x0, -2 * mb.y0)

    # prefix with derotation matrix
    mat = mat0 * page.derotation_matrix
    cmd = b"%g %g %g %g %g %g cm " % tuple(mat)
    xref = pymupdf.TOOLS._insert_contents(page, cmd, 0)

    # swap x- and y-coordinates
    if rot in (90, 270):
        x0, y0, x1, y1 = mb
        mb.x0 = y0
        mb.y0 = x0
        mb.x1 = y1
        mb.y1 = x1
        page.set_mediabox(mb)

    page.set_rotation(0)

    # refresh the page to apply these changes
    doc = page.parent
    pno = page.number
    page = doc[pno]
    return page, xref, rot, mediabox


def page_rotation_reset(page, xref, rot, mediabox):
    """Reset page rotation to original values.

    To be used before we return tables."""
    doc = page.parent  # document of the page
    doc.update_stream(xref, b" ")  # remove de-rotation matrix
    page.set_mediabox(mediabox)  # set mediabox to old value
    page.set_rotation(rot)  # set rotation to old value
    pno = page.number
    page = doc[pno]  # update page info
    return page


# ---------------------------------------------------------------------------
# find_tables(refine=True) reconstruction glue.
#
# Resolve a merged-cell placement grid (falling back to a flat 1x1 grid when
# span resolution changes the column count), determine the header/body split,
# and tag each placement td/th. Built on resolve_spans, find_header_region and
# the refine_* stages; only reached when refine=True.
# ---------------------------------------------------------------------------
def _refine_placement_grid_width(placements):
    """Column extent of a placement grid after resolving colspan/rowspan."""
    occupied = set()
    max_col = 0
    for row_idx, row in enumerate(placements):
        col_idx = 0
        for placement in row:
            while (row_idx, col_idx) in occupied:
                col_idx += 1
            for dr in range(placement.rowspan):
                for dc in range(placement.colspan):
                    occupied.add((row_idx + dr, col_idx + dc))
            col_idx += placement.colspan
            max_col = max(max_col, col_idx)
    return max_col


def _refine_flat_placement_grid(page, cells, col_count):
    """Flat fallback grid: one 1x1 SpanCell per slot, padded to ``col_count``.

    Selects words per cell by center-point and synthesizes each cell's line text
    ("" for a gap), using the same word source and line builder as resolve_spans.
    Used when span resolution changes the column count."""
    page_words = _refine_page_words(page)
    grid = []
    for row in cells:
        out = []
        for cell in row:
            if cell is None:
                out.append(SpanCell(bbox=None, text="", colspan=1, rowspan=1))
            else:
                rect = pymupdf.Rect(cell)
                line_words = [
                    _span_word_line_tuple(word)
                    for _, word in _span_select_words_in_rect(page_words, rect, page=page)
                ]
                out.append(
                    SpanCell(
                        bbox=tuple(rect),
                        text=_span_words_to_line_text(line_words),
                        colspan=1,
                        rowspan=1,
                    )
                )
        while len(out) < col_count:
            out.append(SpanCell(bbox=None, text="", colspan=1, rowspan=1))
        grid.append(out)
    return grid


def _refine_placement_or_flat_grid(page, cells, *, strict_colspan=False, header_row_count=None):
    """The reconstructed cell grid: resolved SpanCell placements, or the flat 1x1
    fallback when span resolution changes the column count (grid width != col
    count). ``strict_colspan``/``header_row_count`` pass straight to resolve_spans."""
    col_count = max((len(row) for row in cells), default=0)
    placements = resolve_spans(
        page, cells, header_row_count=header_row_count, strict_colspan=strict_colspan
    )
    if _refine_placement_grid_width(placements) == col_count:
        return placements
    return _refine_flat_placement_grid(page, cells, col_count)


def _refine_placements_text_grid(grid):
    """Row-major whitespace-collapsed cell text -- the ``[[text]]`` header rules read."""
    return [[collapse_cell_ws(cell.text) for cell in row] for row in grid]


def _refine_tag_grid(grid, top_header_rows):
    """Set each placement's HTML tag in place: cells in the top header rows
    become ``th``; every other cell becomes ``td``."""
    for row_idx, row in enumerate(grid):
        for cell in row:
            cell.tag = "th" if row_idx < top_header_rows else "td"
    return grid


def _refine_model_grid(page, cells):
    """The merge-preserved model grid plus the header counts derived from it.

    Returns ``(grid, header_rows, body_start)``. ``grid`` is None when span
    resolution or the header rules fail. ``header_rows`` is the header finder's
    own count, where 0 means it found no header row at all; ``body_start`` is
    that count clamped to [1, rows], which is what the row splitter needs. One
    resolve_spans pass serves both the header/body boundary and the repeated-
    header split check, so the split costs no extra pass.
    """
    try:
        grid = _refine_placement_or_flat_grid(page, cells)
        region = find_header_region(_refine_placements_text_grid(grid))
    except Exception:
        return None, 0, 1
    header_rows = int(region.top_header_rows)
    return grid, header_rows, (max(1, min(header_rows, len(cells))) if cells else 0)


def _refine_body_start_row(page, cells):
    """Header/body boundary: resolve the merge-preserved placement grid once and
    ask the header finder how many leading rows are header, clamped to [1, rows]."""
    grid, _header_rows, body_start = _refine_model_grid(page, cells)
    return 1 if grid is None else body_start


def _refine_repeated_leading_header_cuts(rows, header_rows):
    """Rows at which an exactly repeated leading header splits a stacked table.

    Several tables printed one under another with no gap are detected as one
    grid, and the giveaway is that their shared header row recurs verbatim. The
    signature is the first row that carries at least two non-empty cells in a
    grid at least two columns wide and is not purely numeric or punctuation; it
    must also be a leading row -- inside the header region the header rules found,
    or within the first three rows, because that finder is conservative and a
    title row and a units row often precede the real header. A repeat further down
    is data, not a header. Repeats are matched on case- and whitespace-normalized
    text only: no fuzzy matching.

    A header signature also carries the grid's column structure, so it must hold
    at least half as many placements as the widest row: a row of a few spanning
    cells is a group header -- a sub-header such as "From- / To-" under an
    eight-column header, which recurs inside one table -- and not the header.

    A repeat is accepted as a cut only if the result really looks like a stack of
    tables rather than a table that happens to repeat a row: every segment must
    hold at least one row below its own signature row. That single structural
    invariant rejects both adjacent duplicate header rows (one header, not a cut)
    and a trailing repeat with no records under it, and it needs no row-count
    constant. Each cut row opens its segment by construction; the first segment
    may carry a title row above the signature. Returns the cut row indices, or ()
    for no split.
    """
    normalized = [
        tuple(collapse_cell_ws(text).casefold() for text in row) for row in rows
    ]
    if not normalized:
        return ()
    width = max(len(row) for row in normalized)
    if width < 2:
        return ()
    # Every candidate signature is a leading row, so the scan is bounded; the
    # first such row that actually recurs is the one that splits.
    for index in range(min(max(int(header_rows), 3), len(normalized))):
        signature = normalized[index]
        if len(signature) * 2 < width:
            continue  # a few spanning cells: a group header, not the header
        nonempty = [text for text in signature if text]
        if len(nonempty) < 2:
            continue
        if not any(char.isalpha() for text in nonempty for char in text):
            continue  # a repeated all-numeric row is data, not a header
        repeats = [
            row_index
            for row_index in range(index + 1, len(normalized))
            if normalized[row_index] == signature
        ]
        if not repeats:
            continue
        signature_rows = [index, *repeats]
        segment_ends = [*repeats, len(normalized)]
        if all(end - start >= 2 for start, end in zip(signature_rows, segment_ends)):
            return tuple(repeats)
        return ()
    return ()


def _refine_build_placements(page, working, body_start):
    """Resolve the final placement grid (strict colspan, header boundary known),
    run header rules on its own text grid, complete the header under spanning
    header cells from the grid's spans, tag cells -> (tagged grid, region)."""
    grid = _refine_placement_or_flat_grid(
        page, working, strict_colspan=True, header_row_count=body_start
    )
    region = find_header_region(_refine_placements_text_grid(grid))
    # The text-grid rules cannot see spans. A row added here holds at least two
    # labels, so it is never a section row and the section rows stand.
    depth = extend_header_leaf_labels(grid, region.top_header_rows)
    region = HeaderRegion(depth, region.section_header_rows)
    tagged = _refine_tag_grid(grid, region.top_header_rows)
    return tagged, region


def _refine_grid_tables(page, tab):
    """Refine one detected table's grid and yield the resulting tagged tables.

    Order: structural split (shaded rows + under-segmented columns), the model
    grid that carries both the header/body boundary and the repeated-header split
    decision, then per segment the body-row split, the final merged-cell
    placement grid and the td/th tagging. A grid whose leading header row recurs
    verbatim is several tables printed under one another and yields one table per
    segment; that is the ordinary case of one segment, which yields exactly the
    table the unsplit path produced.
    """
    grid = _refine_cells_to_grid(tab.cells)
    # The reported bbox (a union grid-ref table's layout box, else the cells'
    # union) bounds the shaded-rectangle search.
    working = refine_grid_structure(page, grid, table_bbox=tab.bbox)
    model_grid, header_rows, body_start = _refine_model_grid(page, working)
    if model_grid is None:
        body_start = 1
        cuts = ()
    else:
        # The model grid has one row per row of `working`, so its cut indices
        # index `working` directly.
        cuts = _refine_repeated_leading_header_cuts(
            _refine_placements_text_grid(model_grid), header_rows
        )
    if cuts:
        boundaries = (0, *cuts, len(working))
        segments = [working[start:end] for start, end in zip(boundaries, boundaries[1:])]
    else:
        segments = [working]
    was_split = len(segments) > 1
    for segment in segments:
        # A split segment has its own header region; without a split this is the
        # boundary the model grid already produced.
        start = _refine_body_start_row(page, segment) if was_split else body_start
        segment = refine_grid_rows(page, segment, header_row_count=start)
        flat = _refine_grid_to_cells(segment)
        if not flat and was_split:
            continue  # an all-gap segment produces no table of its own
        # Preserve an explicit reported-bbox override (union grid-ref tables): the
        # refined grid must not change the reported region. A split does change
        # it, so each segment reports its own cells.
        new_tab = Table(page, flat, bbox=None if was_split else tab._bbox) if flat else tab
        # Build the tagged model on `segment` directly, not on the re-gridded
        # new_tab.cells, so placements match the refined grid.
        placements, region = _refine_build_placements(page, segment, start)
        new_tab.placements = placements
        new_tab.header_rows = region.top_header_rows
        new_tab.section_rows = region.section_header_rows
        yield new_tab


def find_tables(
    page,
    clip=None,
    vertical_strategy: str = "lines",
    horizontal_strategy: str = "lines",
    vertical_lines: list = None,
    horizontal_lines: list = None,
    snap_tolerance: float = DEFAULT_SNAP_TOLERANCE,
    snap_x_tolerance: float = None,
    snap_y_tolerance: float = None,
    join_tolerance: float = DEFAULT_JOIN_TOLERANCE,
    join_x_tolerance: float = None,
    join_y_tolerance: float = None,
    edge_min_length: float = 3,
    min_words_vertical: float = DEFAULT_MIN_WORDS_VERTICAL,
    min_words_horizontal: float = DEFAULT_MIN_WORDS_HORIZONTAL,
    intersection_tolerance: float = 3,
    intersection_x_tolerance: float = None,
    intersection_y_tolerance: float = None,
    text_tolerance=3,
    text_x_tolerance=3,
    text_y_tolerance=3,
    strategy=None,  # offer abbreviation
    add_lines=None,  # user-specified lines
    add_boxes=None,  # user-specified rectangles
    paths=None,  # accept vector graphics as parameter
    use_layout: bool = True,  # use complete layout tables or gate geometric candidates
    union: bool = False,  # opt-in: fuse layout grids with line-based candidates
    refine: bool = False,  # opt-in: refine each detected table's cell grid
    _cell_group_filter=None,  # internal: union admission, before Table construction
):
    """Detect and extract tables on a page.

    use_layout: by default use complete layout tables when available.
    With a legacy analyzer or custom geometry settings, layout regions gate
    line-based detection. Set False for independent geometric detection.
    Explicit lines_strict on both axes uses only the requested line grid
    unless union is requested.

    union: if True (requires the layout analyzer), detect tables by fusing the
    layout analyzer's table grids with the line-based finder's candidates -- a
    candidate matching a layout table 1:1 can replace its grid, candidates
    contained in one layout table can split it, and unowned candidates are
    appended -- returning the fused tables in layout order then appended order.
    Off by default. Needs the raw layout form: when page.layout_information is
    None or in normalized form it is computed with page.get_layout(return_raw=True);
    existing raw groups are reused. Surviving completed layout tables keep their
    own text, spans and HTML.

    refine: if True, refine each detected table's cell grid before building the
    Table -- splitting rows/columns the line grid merged (using page text and
    background shading) -- then reconstruct its merged-cell structure and header
    semantics. The tagged grid is attached as Table.placements (a row-major grid
    of SpanCell colspan/rowspan placements, each carrying its td/th tag; None on
    the default path), the header meta as Table.header_rows/section_rows, and
    Table.to_html() serializes it. Off by default. A grid whose column count the
    span resolution cannot preserve falls back to a flat one-cell-per-slot
    placement grid. A refined grid whose leading header row recurs verbatim is
    split into one table per recurrence: that is several tables printed under one
    another which the line grid detected as one.
    """
    pymupdf._warn_layout_once()
    _CHARS_VAR.set([])
    _EDGES_VAR.set([])
    # Ask the optional provider before changing page rotation or text
    # extraction flags. An empty model result is conclusive. Never discard
    # caller-supplied hints, including empty lists such as paths=[].
    use_layout = use_layout and pymupdf._layout_enabled
    # Strict line detection must neither discard a ruled grid on a missed
    # layout box nor replace it with a text grid on a partial match.
    if not union and (strategy == "lines_strict" or (
        strategy is None and vertical_strategy == horizontal_strategy == "lines_strict"
    )):
        use_layout = False
    allow_layout = use_layout and not union and not refine and _cell_group_filter is None
    default_lines = (
        allow_layout and strategy is None and vertical_strategy == horizontal_strategy == "lines"
        and all(value is None for value in (
            clip, vertical_lines, horizontal_lines, add_lines, add_boxes, paths,
            snap_x_tolerance, snap_y_tolerance, join_x_tolerance, join_y_tolerance,
            intersection_x_tolerance, intersection_y_tolerance,
        ))
    )
    default_geometry = (
        default_lines and snap_tolerance == DEFAULT_SNAP_TOLERANCE
        and join_tolerance == DEFAULT_JOIN_TOLERANCE
        and edge_min_length == intersection_tolerance == 3
    )
    if (
        default_geometry and min_words_vertical == DEFAULT_MIN_WORDS_VERTICAL
        and min_words_horizontal == DEFAULT_MIN_WORDS_HORIZONTAL
        and text_tolerance == text_x_tolerance == text_y_tolerance == 3
    ):
        layout = pymupdf._optional_import("layout")
        provider = getattr(layout, "page_table_data", None) or getattr(layout, "page_table_outputs", None)
        if callable(provider) and callable(pymupdf._get_layout):
            # Reuse explicitly prepared raw layout, but do not leave an
            # implicit cache that would be stale after an edit to this page.
            try:
                with _table_page(page) as view:
                    previous = view.layout_information
                    try:
                        outputs = provider(view)
                        if outputs is not None:
                            # Match the provider's original payloads, not boxes
                            # that can overlap or have identical coordinates.
                            cells = {id(g["table_output"]): g.get("table_cells") or ()
                                     for g in view.layout_information or ()
                                     if isinstance(g, dict) and g.get("table_output") is not None}
                            tables = [_LayoutTable(page, out, cells.get(id(out), ())) for out in outputs]
                            return TableFinder(page, _tables=tables)
                    finally:
                        view.layout_information = previous
            except Exception as e:
                pymupdf.message("find_tables: exception occurred: %s" % str(e))
                return None

    old_small = bool(pymupdf.TOOLS.set_small_glyph_heights())  # save old value
    if page.rotation != 0:
        page, old_xref, old_rot, old_mediabox = page_rotation_set0(page)
    else:
        old_xref, old_rot, old_mediabox = None, None, None

    # Share one drawings extraction for the duration of this call (see
    # _get_table_drawings). A nested call -- the union path runs one -- finds the
    # cache already there and must neither replace nor remove it.
    owns_drawings = getattr(page, "_table_drawings_cache", None) is None
    if owns_drawings:
        try:
            page._table_drawings_cache = []
        except Exception:
            owns_drawings = False

    if snap_x_tolerance is None:
        snap_x_tolerance = UNSET
    if snap_y_tolerance is None:
        snap_y_tolerance = UNSET
    if join_x_tolerance is None:
        join_x_tolerance = UNSET
    if join_y_tolerance is None:
        join_y_tolerance = UNSET
    if intersection_x_tolerance is None:
        intersection_x_tolerance = UNSET
    if intersection_y_tolerance is None:
        intersection_y_tolerance = UNSET
    if strategy is not None:
        vertical_strategy = strategy
        horizontal_strategy = strategy

    settings = {
        "vertical_strategy": vertical_strategy,
        "horizontal_strategy": horizontal_strategy,
        "explicit_vertical_lines": vertical_lines,
        "explicit_horizontal_lines": horizontal_lines,
        "snap_tolerance": snap_tolerance,
        "snap_x_tolerance": snap_x_tolerance,
        "snap_y_tolerance": snap_y_tolerance,
        "join_tolerance": join_tolerance,
        "join_x_tolerance": join_x_tolerance,
        "join_y_tolerance": join_y_tolerance,
        "edge_min_length": edge_min_length,
        "min_words_vertical": min_words_vertical,
        "min_words_horizontal": min_words_horizontal,
        "intersection_tolerance": intersection_tolerance,
        "intersection_x_tolerance": intersection_x_tolerance,
        "intersection_y_tolerance": intersection_y_tolerance,
        "text_tolerance": text_tolerance,
        "text_x_tolerance": text_x_tolerance,
        "text_y_tolerance": text_y_tolerance,
    }

    old_quad_corrections = pymupdf.TOOLS.unset_quad_corrections()
    previous_layout = page.layout_information
    try:
        # Union must see the same input as the default provider. Only the
        # geometric detector needs the reduced character bounding boxes.
        if union and use_layout and (previous_layout is None or any(
            not isinstance(group, dict) for group in previous_layout
        )):
            page.get_layout(return_raw=True)
        pymupdf.TOOLS.set_small_glyph_heights(True)
        if union:
            # Union path: fuse layout grids with line-based candidates instead
            # of the ordinary use_layout gating. It builds its own tables (and,
            # via a nested find_tables, its own char list), so the make_chars/
            # make_edges/TableFinder setup below is skipped; TEXTPAGE comes from
            # the nested finder. Imported here, not at module top, to avoid an
            # import cycle: _table_union imports find_tables back from this module.
            from pymupdf._table_union import _find_tables_union
            tbf = _find_tables_union(
                page, add_lines=add_lines, add_boxes=add_boxes, use_layout=use_layout, refine=refine
            )
            TEXTPAGE = tbf.textpage
        else:
            boxes = []
            if use_layout:
                # Layout results depend on the quad correction setting.
                # Importing pymupdf4llm disables corrections globally, so do
                # the same here to be independent of that import.
                pymupdf.TOOLS.unset_quad_corrections(True)
                page.get_layout()
                if page.layout_information:
                    pymupdf.TOOLS.unset_quad_corrections(True)
                    boxes = [
                        pymupdf.Rect(b[:4]) for b in page.layout_information if b[-1] == "table"
                    ]

                if not boxes and page.layout_information is not None:
                    # layout was executed but found no tables
                    # make sure we exit quickly with an empty TableFinder
                    tbf = TableFinder(page)
                    return tbf

            tset = TableSettings.resolve(settings=settings)
            page.table_settings = tset

            TEXTPAGE = make_chars(page, clip=clip)  # create character list of page
            make_edges(
                page,
                clip=clip,
                tset=tset,
                paths=paths,
                add_lines=add_lines,
                add_boxes=add_boxes,
            )  # create lines and curves

            tbf = TableFinder(page, settings=tset, cell_group_filter=_cell_group_filter)
            tbf.textpage = TEXTPAGE  # store textpage for later use
            if boxes:
                # only keep Finder tables that match a layout box
                tbf.tables = [
                    tab
                    for tab in tbf.tables
                    if any(_iou(tab.bbox, r) >= 0.6 for r in boxes)
                ]
            # build the complementary list of layout table boxes
            my_boxes = [
                r for r in boxes if all(_iou(r, tab.bbox) < 0.6 for tab in tbf.tables)
            ]
            if my_boxes:
                word_rects = [pymupdf.Rect(w[:4]) for w in TEXTPAGE.extractWORDS()]
                tp2 = page.get_textpage(flags=TABLE_DETECTOR_FLAGS)
            for rect in my_boxes:
                cells = make_table_from_bbox(tp2, word_rects, rect)  # pylint: disable=E0606
                if cells:
                    tbf.tables.append(Table(page, cells))
        if refine:
            # Grid refinement + reconstruction. Runs while the page is still
            # derotated (before the finally block resets rotation) so word and
            # vector coordinates match the detected cells. Order: structural
            # split (shaded rows + under-segmented columns), resolve the header/
            # body boundary, split over-merged body rows, resolve the final
            # merged-cell placement grid (strict colspan) and tag each placement
            # td/th. The tagged grid is attached as .placements, the header meta
            # as .header_rows/.section_rows.
            refined_tables = []
            for tab in tbf.tables:
                if isinstance(tab, _LayoutTable):
                    # Layout boxes enclose words, not a ruled cell grid.
                    refined_tables.append(tab)
                else:
                    refined_tables.extend(_refine_grid_tables(page, tab))
            tbf.tables = refined_tables
        if old_xref is not None:
            # The header rules read the page itself -- a pixmap of the top row
            # and the text above the table -- in the detected cells' coordinate
            # system. On a derotated page that system disappears when the finally
            # block restores the rotation, so resolve the header now. Pages that
            # were not rotated keep the lazy header.
            for table in tbf.tables:
                table._header = table._get_header()
    except Exception as e:
        pymupdf.message("find_tables: exception occurred: %s" % str(e))
        return None
    finally:
        if union:
            page.layout_information = previous_layout
        if owns_drawings:  # before the rotation reset rebinds `page`
            try:
                del page._table_drawings_cache
            except Exception:
                pass
        pymupdf.TOOLS.set_small_glyph_heights(old_small)
        if old_xref is not None:
            page = page_rotation_reset(page, old_xref, old_rot, old_mediabox)
        pymupdf.TOOLS.unset_quad_corrections(old_quad_corrections)

    # Snapshot the page's characters onto each table so a later find_tables()
    # call's CHARS reset cannot leak into this table's extract(). One shallow
    # copy shared per call.
    chars = list(CHARS)
    for table in tbf.tables:
        table.textpage = TEXTPAGE
        table._chars = chars
    return tbf
