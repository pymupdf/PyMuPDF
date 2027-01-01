.. include:: ../../header.rst

.. raw:: html

    <script>
        document.getElementById("headerSearchWidget").action = '../../search.html';
    </script>


.. _Page_Tables:

============
Page: tables
============

.. highlight:: python

Find tables on a page with :meth:`Page.find_tables` and work with the results: the :ref:`TableFinder`, :ref:`Table`, :ref:`TableHeader` and :ref:`TableRow` classes. Tables can be exported to Python lists, Markdown or pandas DataFrames.

For the other :ref:`Page` methods and attributes, see :doc:`index`.


Finding tables
--------------

.. class:: Page
   :no-index:

   .. method:: find_tables(clip=None, strategy=None, vertical_strategy=None, horizontal_strategy=None, vertical_lines=None, horizontal_lines=None, snap_tolerance=None, snap_x_tolerance=None, snap_y_tolerance=None, join_tolerance=None, join_x_tolerance=None, join_y_tolerance=None, edge_min_length=3, min_words_vertical=3, min_words_horizontal=1, intersection_tolerance=None, intersection_x_tolerance=None, intersection_y_tolerance=None, text_tolerance=None, text_x_tolerance=None, text_y_tolerance=None, add_lines=None, add_boxes=None, paths=None, use_layout=True, union=False, refine=False)

      Find tables on the page. When the installed layout analyzer supplies complete tables (ViGraph), ``page.find_tables()`` uses its table regions, logical cells and text directly. An empty result means no tables were recognized. This method does not run OCR.

      PyMuPDF Lite and installations without a complete table provider use geometric detection. To request geometric detection explicitly, specify a ``strategy``, a clip, lines, boxes, paths, non-default geometric settings or ``refine=True``. For example, ``page.find_tables(strategy="lines")`` retains layout filtering and ``page.find_tables(use_layout=False)`` runs independently of the layout analyzer.

      :arg rect_like clip: specify a region to consider within the page rectangle and ignore the rest. Default is the full page.

      :arg str strategy: Request a **table detection** strategy. Valid values are "lines", "lines_strict" and "text".

         The default geometric strategy is **"lines"**, which uses all vector graphics on the page to detect grid lines.

         Strategy **"lines_strict"** ignores borderless rectangle vector graphics. Sometimes single text pieces have background colors which may lead to false columns or lines. This strategy ignores them and can thus increase detection precision.
         Setting this strategy on both axes explicitly uses the ruled grid without consulting layout predictions. Set ``union=True`` to request fusion with layout results.

         If **"text"** is specified, text positions are used to generate "virtual" column and / or row boundaries. Use `min_words_*` to request the number of words for considering their coordinates.

         Use parameters `vertical_strategy` and `horizontal_strategy` **instead** for a more fine-grained treatment of the dimensions.

      :arg sequence[float] horizontal_lines: y-coordinates of rows. If provided, there will be no attempt to identify additional table rows. This influences table detection.

      :arg sequence[float] vertical_lines: x-coordinates of columns. If provided, there will be no attempt to identify additional table columns. This influences table detection.

      :arg int min_words_vertical: relevant for vertical strategy option "text": at least this many words must coincide to establish a **virtual column** boundary.

      :arg int min_words_horizontal: relevant for horizontal strategy option "text": at least this many words must coincide to establish a **virtual row** boundary.

      :arg float snap_tolerance: Any two horizontal lines whose y-values differ by no more than this value will be **snapped** into one. Accordingly for vertical lines. Default is 3. Separate values can be specified instead for the dimensions, using `snap_x_tolerance` and `snap_y_tolerance`.

      :arg float join_tolerance: Any two lines will be **joined** to one if the end and the start points differ by no more than this value (in points). Default is 3. Instead of this value, separate values can be specified for the dimensions using `join_x_tolerance` and `join_y_tolerance`.

      :arg float edge_min_length: Ignore a line if its length does not exceed this value (points). Default is 3.

      :arg float intersection_tolerance: When combining lines into cell borders, orthogonal lines must be within this value (points) to be considered intersecting. Default is 3. Instead of this value, separate values can be specified for the dimensions using `intersection_x_tolerance` and `intersection_y_tolerance`.

      :arg float text_tolerance: Characters will be combined into words only if their distance is no larger than this value (points). Default is 3. Instead of this value, separate values can be specified for the dimensions using `text_x_tolerance` and `text_y_tolerance`.

      :arg tuple,list add_lines: Specify a list of "lines" (i.e. pairs of :data:`point_like` objects) as **additional**, "virtual" vector graphics. These lines may help with table and / or cell detection and will not otherwise influence the detection strategy. Especially, in contrast to parameters `horizontal_lines` and `vertical_lines`, they will not prevent detecting rows or columns in other ways. These lines will be treated exactly like "real" vector graphics in terms of joining, snapping, intersecting, minimum length and containment in the `clip` rectangle. Similarly, lines not parallel to any of the coordinate axes will be ignored.

      :arg tuple,list add_boxes: Specify a list of rectangles (:data:`rect_like` objects) as **additional**, "virtual" vector graphics. These rectangles may help with table and / or cell detection and will not otherwise influence the detection strategy. Especially, in contrast to parameters `horizontal_lines` and `vertical_lines`, they will not prevent detecting rows or columns in other ways. These rectangles will be treated exactly like "real" vector graphics in terms of joining, snapping, intersecting, minimum length and containment in the `clip` rectangle.

      :arg list paths: list of vector graphics in the format as returned be :meth:`Page.get_drawings`. Using this parameter will prevent the method to extract vector graphics itself. This is useful if the vector graphics are already available. This can save execution time significantly.

      :arg bool use_layout: allow completed layout tables by default and use layout regions to filter geometric candidates when geometric detection is requested. Set to `False` to disable layout analysis. Existing raw layout results on an unrotated page are reused. If you prepared these results yourself, refresh them after editing the page.

      :arg bool union: combine available layout tables with line-based candidates. A candidate matching a layout table one-to-one can replace its grid, candidates contained in one layout table can split it, and other candidates are appended. Layout tables retained unchanged keep their original text and HTML. Default is `False`.

      :arg bool refine: split rows and columns of geometric grids using page text and background shading, then reconstruct merged cells and header rows. In union mode, retained layout tables use the analyzer's own span information. Default is `False`.

      .. image:: ../../images/img-findtables.*

      :returns: a `TableFinder` object that has the following significant attributes:

         * `cells`: a list of **all bboxes** on the page, that have been identified as table cells (across all tables). Each cell is a :data:`rect_like` tuple `(x0, y0, x1, y1)` of coordinates or `None`.
         * `tables`: a list of `Table` objects. This is `[]` if the page has no tables. Single tables can be found as items of this list. But the `TableFinder` object itself is also a sequence of its tables. This means that if `tabs` is a `TableFinder` object, then table "n" is delivered by `tabs.tables[n]` as well as by the shorter `tabs[n]`.


         * The `Table` object has the following attributes:

           * ``bbox``: the bounding box of the table as a tuple `(x0, y0, x1, y1)`.
           * ``cells``: bounding boxes of the table's cells (list of tuples). For completed layout tables these boxes bound cell content and can differ from the ruled grid. Use ``rows[i].cells`` for logical column positions, including ``None`` for missing boxes.
           * ``extract()``: return cell text as a list of rows. Positions covered by a merged cell may be ``None``. Passing text extraction options requests character grouping from the page instead of the recognized text.
           * ``to_html()``: return an HTML table. Completed layout tables retain the analyzer's HTML, including merged cells and styles.
           * ``to_markdown()``: this method returns the table as a **string in markdown format** (compatible to Github). Markdown viewers can render the string as a table. This output is optimized for **small token** sizes, which is especially beneficial for LLM/RAG feeds. Pandas DataFrames (see method `to_pandas()` below) offer an equivalent markdown table output which however is better readable for the human eye. Any line breaks (``\n``) in cells are replaced by HTML line breaks tags `<br>`.
           * `to_pandas()`: this method returns the table as a `pandas <https://pypi.org/project/pandas/>`_ `DataFrame <https://pandas.pydata.org/docs/reference/frame.html>`_. DataFrames are very versatile objects allowing a plethora of table manipulation methods and outputs to almost 20 well-known formats, among them Excel files, CSV, JSON, markdown-formatted tables and more. `DataFrame.to_markdown()` generates a Github-compatible markdown format optimized for human readability. This method however requires the package `tabulate <https://pypi.org/project/tabulate/>`_ to be installed in addition to pandas itself.
           * ``header``: a `TableHeader` object containing header information. For completed layout tables, consecutive column header rows form a single header with newline-separated names. A table explicitly recognized without a header has empty names and no header box. All rows are then included in the DataFrame.
           * ``col_count``: an integer containing the number of table columns.
           * ``row_count``: an integer containing the number of table rows.
           * ``rows``: a list of `TableRow` objects containing two attributes, ``bbox`` is the boundary box of the row, and `cells` is a list of table cells contained in this row.

         * The `TableHeader` object has the following attributes:

           * ``bbox``: the bounding box of the header.
           * `cells`: a list of bounding boxes containing the name of the respective column.
           * `names`: a list of strings containing the text of each of the cell bboxes. They represent the column names -- which are used when exporting the table to pandas DataFrames, markdown, etc.
           * `external`: a bool indicating whether the header bbox is outside the table body (`True`) or not. Table headers are never identified by the `TableFinder` logic. Therefore, if `external` is true, then the header cells are not part of any cell identified by `TableFinder`. If `external == False`, then the first table row is the header.

         Please have a look at these `Jupyter notebooks <https://github.com/pymupdf/PyMuPDF-Utilities/tree/master/table-analysis>`_, which cover standard situations like multiple tables on one page or joining table fragments across multiple pages.

         .. caution:: The lifetime of the `TableFinder` object, as well as that of all its tables **equals the lifetime of the page**. If the page object is deleted or reassigned, all tables are no longer valid.

            The only way to keep table content beyond the page's availability is to **extract it** via methods `Table.to_markdown()`, `Table.to_pandas()` or a copy of `Table.extract()` (e.g. `Table.extract()[:]`).

         .. note::

            Once a table has been extracted to a **Pandas DataFrame** with `to_pandas()` it is easy to convert to other file types with the **Pandas API**:

            - table to Markdown, use `to_markdown <https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_markdown.html#pandas.DataFrame.to_markdown>`_
            - table to JSON, use: `to_json <https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_json.html>`_
            - table to Excel, use: `to_excel <https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_excel.html>`_
            - table to CSV, use: `to_csv <https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_csv.html>`_
            - table to HTML, use: `to_html <https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_html.html>`_
            - table to SQL, use: `to_sql <https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_sql.html>`_


      |history_begin|

      * New in v1.23.0
      * Changed in v1.23.19: new argument `add_lines`.

      |history_end|


Table classes
-------------

The `TableFinder` class is returned by :meth:`Page.find_tables` and has related classes as follows:


.. class:: TableFinder

   An object always returned by :meth:`Page.find_tables`. Attributes of interest:

   .. attribute:: tables

      A list of :class:`Table` objects, each of which represents a table found on the page. An empty list if no tables are found.

   .. attribute:: page

      A reference to the :ref:`Page` object.

      :type: :ref:`Page`


.. class:: Table

   An object representing a table found on the page.


   .. attribute:: page

      A back-reference to the owning page.

      :type: :ref:`Page`

   .. attribute:: cells

      An array of `Rect` objects for each cell in the table.

      :type: list


   .. attribute:: header

      A `TableHeader` object.

      :type: `TableHeader`


   .. attribute:: bbox

      The bounding box of all cells of the table header.


      :type: :ref:`Rect`


   .. attribute:: row_count

      Number of rows in the table.

      :type: int


   .. attribute:: col_count

      Number of columns in the table.

      :type: int


   .. attribute:: rows

      An array of `TableRow` objects for each row in the table.

      :type: list


   .. method:: extract()

      Extracts table cell text data into a list.
      On a completed layout table, a merged cell stores its text at the
      top-left position. Covered positions and gaps are represented by
      ``None``. An empty recognized cell stores the empty string.

      :rtype: list

   .. method:: to_html()

      Return a standalone HTML table. Completed layout tables preserve
      merged cells, row and column header roles and any recognized inline
      styles. Calling this method is independent of Markdown generation.
      Geometric tables use span placements when available.

      :rtype: str

   .. method:: to_markdown(clean=False, fill_empty=True)

      Extracts table data into Markdown text format. For a completed layout
      table, leading column headers share a single Markdown header row, with
      levels separated by ``<br>``. If the model explicitly reports no column
      headers, the Markdown header is empty and the first data row is retained.
      Use ``Table.to_html()`` for the original header roles and merged cells.
      A completed layout table checks PDF line breaks and formatting against
      the recognized text on the first call with a live page. It reuses
      these results for later calls. Find the table again after editing the page.

      :arg bool clean: If ``True`` then markdown syntax is removed from cell content.
      :arg bool fill_empty: With recognized cell spans, repeat the anchor text
         in covered body slots if ``True``. Other missing cells stay empty.
         Geometric tables approximate spans using adjacent cells as before.

      :rtype: str


   .. method:: to_pandas()

      Return a `pandas DataFrame <https://pypi.org/project/pandas/>`_ `DataFrame <https://pandas.pydata.org/docs/reference/frame.html>`_ version of the table.

      :rtype: pandas.DataFrame


.. class:: TableHeader


   Dedicated class for table headers.

   .. attribute:: bbox

      The bounding box of the union of cells belonging to the table header, given as a tuple (x0, y0, x1, y1). This rectangle contains all table header cells.

      :type: :ref:`Rect`

   .. attribute:: cells

      A list of tuples for each bbox of a column header.

      :type: list

   .. attribute:: names

      A list of strings with column header text.

      :type: list

   .. attribute:: external

      A boolean indicating whether the header is outside the table cells.

      :type: `bool`


.. class:: TableRow

   Dedicated class for table rows.


.. include:: ../../footer.rst
