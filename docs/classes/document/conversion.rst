.. include:: ../../header.rst

.. raw:: html

    <script>
        document.getElementById("headerSearchWidget").action = '../../search.html';
    </script>


.. |PyMuPDFLayoutMode_Ignored| raw:: html

    <cite style="font-size:12px;color:#c0c0c0;background:transparent;border:1px solid #c0c0c0;border-radius:5px;padding:3px;"><a href="../../functions.html#use_layout">use_layout()</a> must be <span style="font-family:monospace;">False</span></cite>

.. |PyMuPDFLayoutMode_Valid| raw:: html

    <span></span>

.. |PyMuPDFLayoutMode_EmptyList| raw:: html

    <cite style="font-size:12px;color:#c0c0c0;background:transparent;border:1px solid #c0c0c0;border-radius:5px;padding:3px;">Only if <a href="../../functions.html#use_layout">use_layout()</a> is <span style="font-family:monospace;">False</span></cite>

.. |PyMuPDFLayoutMode_Unavailable| raw:: html

    <cite style="font-size:12px;color:#c0c0c0;background:transparent;border:1px solid #c0c0c0;border-radius:5px;padding:3px;">Only if <a href="../../functions.html#use_layout">use_layout()</a> is <span style="font-family:monospace;">False</span></cite>


.. _Document_Conversion:

===================================
Document: converting and extracting
===================================

.. highlight:: python

Methods of :ref:`Document` for converting a whole document to Markdown, JSON, text, chunks or PDF, and for extracting text, images, fonts and other content from individual pages by page number.

For the other :ref:`Document` methods and attributes, see :doc:`index`.


Converting the document
-----------------------

Convert the whole document to an output format.

.. class:: Document
    :no-index:

    .. method:: to_markdown(detect_bg_color: bool = True, \
        dpi: int = 150, \
        embed_images: bool = False, \
        extract_words: bool = False, \
        filename: str = "", \
        fontsize_limit: float = 3, \
        footer: bool = True, \
        force_ocr: bool = False, \
        force_text: bool = True, \
        graphics_limit: int = None, \
        hdr_info: Any = None, \
        header: bool = True, \
        ignore_alpha: bool = False, \
        ignore_code: bool = False, \
        ignore_graphics: bool = False, \
        ignore_images: bool = False, \
        image_format: str = "png", \
        image_path: str = "", \
        image_size_limit: float = 0.05, \
        invisible_text: str = None, \
        margins: float | list = 0, \
        ocr_dpi: int = 150, \
        ocr_function: callable = None, \
        ocr_language: str = "eng", \
        page_chunks: bool = False, \
        page_height: float = None, \
        page_separators: bool = False, \
        page_width: float = 612, \
        pages: list | range | None = None, \
        show_progress: bool = False, \
        table_output: str | None = None, \
        table_strategy: str = "lines_strict", \
        use_chart: bool = False, \
        use_glyphs: bool = False, \
        use_ocr: bool = True, \
        write_images: bool = False) -> str | list[dict]

        |new_in_v2_0|

        Reads the pages of the file and outputs the text of its pages in |Markdown| format. How this should happen in detail can be influenced by a number of parameters. Please note that **support for building page chunks** from the |Markdown| text is supported.

        :arg bool detect_bg_color: |PyMuPDFLayoutMode_Ignored| does a simple check for the general background color of the pages (default is ``True``). If any text or vector has this color it will be ignored. May increase detection accuracy.

        :arg int dpi: specify the desired image resolution in dots per inch. Relevant only if `write_images=True` or `embed_images=True`. Default value is 150.

        :arg bool embed_images: like `write_images`, but images will be included in the markdown text as base64-encoded strings. Mutually exclusive with `write_images` and ignores `image_path`. This may drastically increase the size of your markdown text.

        :arg bool extract_words: |PyMuPDFLayoutMode_Ignored| a value of `True` enforces `page_chunks=True` and adds key "words" to each page dictionary. Its value is a list of words as delivered by PyMuPDF's `Page` method `get_text("words")`. The sequence of the words in this list is the same as the extracted text.

        :arg str filename: Overwrites or sets the desired image file name of written images. Useful when the document is provided as a memory object (which has no inherent file name).

        :arg float fontsize_limit: |PyMuPDFLayoutMode_Ignored| limit the font size to consider for text extraction. If the font size is lower than what is set then the text won't be considered for extraction. Default is `3`, meaning only text with a font size `>= 3` will be considered for extraction.

        :arg bool footer: |PyMuPDFLayoutMode_Valid| boolean to switch on/off page footer content. This parameter controls whether to include or omit footer text from all the document pages. Useful if the document has repetitive footer content which doesn't add any value to the overall extraction data. Default is `True` meaning that footer content will be considered.

        :arg bool force_ocr: |PyMuPDFLayoutMode_Valid| if `True`, OCR will be applied to all pages regardless of their content.

            This may be useful for documents which are known to be image-based and thus profit from OCR, but which do not meet the default criteria for applying OCR. Default is `False` meaning that OCR will only be applied to pages which meet the default criteria.

            .. warning::

                Requires that either one of the :doc:`default supported OCR engines <../../ocr/index>` is installed or `ocr_function` specifies a callable OCR function. Otherwise, an exception will be raised.

        :arg bool force_text: generate text output even when overlapping images / graphics. This text then appears after the respective image.

        :arg int graphics_limit: |PyMuPDFLayoutMode_Ignored| use this to limit dealing with excess amounts of vector graphics elements. Scientific documents, or pages simulating text via graphics commands may contain tens of thousands of these objects. As vector graphics are analyzed for multiple purposes, runtime may quickly become intolerable. With this parameter, all vector graphics will be ignored if their count exceeds the threshold.

        :arg hdr_info: |PyMuPDFLayoutMode_Ignored| use this if you want to provide your own header detection logic. This may be a callable or an object having a method named `get_header_id`. It must accept a text span (a span dictionary as contained in :meth:`~.extractDICT`) and a keyword parameter "page" (which is the owning :ref:`Page <page>` object). It must return a string "" or up to 6 "#" characters followed by 1 space. If omitted (`None`), a full document scan will be performed to find the most popular font sizes and derive header levels based on them. To completely avoid this behavior specify `hdr_info=lambda s, page=None: ""` or `hdr_info=False`.

        :arg bool header: |PyMuPDFLayoutMode_Valid| boolean to switch on/off page header content. This parameter controls whether we want to include or omit the header content from all the document pages. Useful if the document has repetitive header content which doesn't add any value to the overall extraction data. Default is `True` meaning that header content will be considered.

        :arg bool ignore_alpha: |PyMuPDFLayoutMode_Ignored| if ``True`` includes text even when completely transparent. Default is ``False``: transparent text will be ignored which usually increases detection accuracy.

        :arg bool ignore_code: if `True` then mono-spaced text lines do not receive special formatting. Code blocks will no longer be generated. This value is set to `True` if `extract_words=True` is used.

        :arg bool ignore_graphics: |PyMuPDFLayoutMode_Ignored| (New in v.0.0.20) Disregard vector graphics on the page. This may help detecting text correctly when pages are very crowded (often the case for documents representing presentation slides). Also speeds up processing time. This automatically prevents table detection.

        :arg bool ignore_images: |PyMuPDFLayoutMode_Ignored| (New in v.0.0.20) Disregard images on the page. This may help detecting text correctly when pages are very crowded (often the case for documents representing presentation slides). Also speeds up processing time.

        :arg str image_format: specify the desired image format via its extension. Default is "png" (portable network graphics). Another popular format may be "jpg". Possible values are all :ref:`supported output formats <Supported_File_Types>`.

        :arg str image_path: store images in this folder. Relevant if `write_images=True`. Default is the path of the script directory.

        :arg float image_size_limit: |PyMuPDFLayoutMode_Ignored| this must be a ``0 <= value < 1``. Images are ignored if `width / page.rect.width <= image_size_limit` or `height / page.rect.height <= image_size_limit`. For instance, the default value 0.05 means that to be considered for inclusion, an image's width and height must be larger than 5% of the page's width and height, respectively.

        :arg str invisible_text: |PyMuPDFLayoutMode_Valid| how to handle invisible text, for example the hidden text layer of a scanned page. One of:

          - ``"KEEP_UNLESS_VISIBLE_TEXT_EXISTS"`` -- include invisible text only if the page has no visible text. This is what happens if you omit the argument (``None``).
          - ``"KEEP"`` -- always include invisible text.
          - ``"IGNORE"`` -- exclude invisible text.

          This is applied after any OCR. To keep a page's original text layer without running OCR again, also pass ``use_ocr=False``. Requires :ref:`PyMuPDF Layout <pymupdf_and_layout>`: a value other than ``None`` or ``"KEEP_UNLESS_VISIBLE_TEXT_EXISTS"`` raises ``ValueError`` without it. |new_in_v2_3|

        :arg float,list margins: |PyMuPDFLayoutMode_Ignored| a float or a sequence of 2 or 4 floats specifying page borders. Only objects inside the margins will be considered for output.

            * `margin=f` yields `(f, f, f, f)` for `(left, top, right, bottom)`.
            * `(top, bottom)` yields  `(0, top, 0, bottom)`.
            * To always read full pages **(default)**, use `margins=0`.

        :arg int ocr_dpi: |PyMuPDFLayoutMode_Valid| specify the desired image resolution in dots per inch for applying OCR to the intermediate image of the page. Default value is 150. Only relevant if the page has been determined to profit from OCR (no or few text, most of the page covered by images or character-like vectors, etc.). Larger values do not usually increase the OCR precision. There also is a risk of over-sharpening the image which may decrease OCR precision. So the default value should probably be sufficiently high - in many cases you should see satisfactory results already with values of 150 or 200. Be aware that processing time and memory requirements grow quadratically with this value (an O(ocr_dpi²) impact).

        :arg callable ocr_function: |PyMuPDFLayoutMode_Valid| if you want to provide your own :ref:`OCR function <ocr_custom_adaptor>`, specify it here. If omitted (`None`), one of the available built-in OCR engines will be used.

        :arg str ocr_language: |PyMuPDFLayoutMode_Valid| specify the language to be used by the Tesseract OCR engine. Default is "eng" (English). Make sure that the respective language data files are installed. Remember to use correct Tesseract language codes. Multiple languages can be specified by concatenating the respective codes with a plus sign "+", for example "eng+deu" for English and German. If RapidOCR is used for text recognition, the codes of some languages select a RapidOCR recognition model, see :ref:`OCR Language Support <ocr_language_support>`. *(New in v2.2)*

        :arg bool page_chunks: if `True` the output will be a list of `Document.page_count` dictionaries (one per page). Each dictionary has the following structure:

            - **"metadata"** - a dictionary consisting of the document's metadata :attr:`Document.metadata`, enriched with additional keys **"file_path"** (the file name), **"page_count"** (number of pages in document), and **"page_number"** (1-based page number).

            - **"toc_items"** - a list of Table of Contents items pointing to this page. Each item of this list has the format `[lvl, title, pagenumber]`, where `lvl` is the hierarchy level, `title` a string and `pagenumber` as a 1-based page number.

            - **"tables"** - |PyMuPDFLayoutMode_EmptyList| a list of tables on this page. Each item is a dictionary with keys "bbox", "row_count" and "col_count". Key "bbox" is a `pymupdf.Rect` in tuple format of the table's position on the page.

            - **"images"** - |PyMuPDFLayoutMode_EmptyList| a list of images on the page. This a copy of page method :meth:`Page.get_image_info`.

            - **"graphics"** - |PyMuPDFLayoutMode_EmptyList| a list of vector graphics rectangles on the page. This is a list of boundary boxes of clustered vector graphics as delivered by method :meth:`Page.cluster_drawings`.

            - **"text"** - page content as |Markdown| text.

            - **"words"** - |PyMuPDFLayoutMode_EmptyList| if `extract_words=True` was used. This is a list of tuples `(x0, y0, x1, y1, "wordstring", bno, lno, wno)` as delivered by `page.get_text("words")`. The **sequence** of these tuples however is the same as produced in the markdown text string and thus honors multi-column text. This is also true for text in tables: words are extracted in the sequence of table row cells.

            - **"text"** - page content as |Markdown| text.

            .. _document_page_boxes:

            - **"page_boxes"** - |PyMuPDFLayoutMode_Valid| a list of dictionaries representing the layout boundary boxes. Each dictionary has the following structure::

                {
                    "index": int,              # 0-based integer index of the box in reading sequence
                    "class": str,              # one of "text", "picture", "table", etc. See: https://pymupdf.readthedocs.io/en/latest/classes/document/conversion.html#pymupdf-boxclasses
                    "bbox": (x0, y0, x1, y1),  # the "bbox" key contains the boundary box coordinates on the page in points (1/72 inch), rounded to integers, origin at the top-left corner of the unrotated page
                    "pos": (start, stop),      # 0-based integers: bbox_text = chunk["text"][start:stop]
                }

            See: :ref:`box classes <pymupdf-boxclasses>`

        :arg float page_height: specify a desired page height. For relevance see the `page_width` parameter. If using the default `None`, the document will appear as one large page with a width of `page_width`. Consequently in this case, no markdown page separators will occur (except the final one), respectively only one page chunk will be returned.

        :arg bool page_separators: if ``True`` inserts a string ``--- end of page=n ---`` at the end of each page output. Intended for debugging purposes. The page number is 0-based. The separator string is wrapped with line breaks. Default is ``False``.

        :arg float page_width: specify a desired page width. This is ignored for documents with a fixed page width like PDF, XPS etc. **Reflowable** documents however, like e-books, office [#f2]_ or text files have no fixed page dimensions. They by default are assumed to have Letter format width (612) and an **unlimited** page height. This means that the **full document is treated as one large page.**

        :arg list pages: optional, the pages to consider for output (caution: specify 0-based page numbers). If omitted (`None`) all pages are processed. Any Python sequence with integer items is accepted. The sequence is sorted and processed to only contain unique items.

        :arg bool show_progress: Default is `False`. A value of `True` displays a progress bar as pages are being converted. Package `tqdm <https://pypi.org/project/tqdm/>`_ is used if installed, otherwise the built-in text based progress bar is used.

        :arg str table_output: specify how HTML tables should be rendered. Options are `"html"` or `None`. Default is `None` which defaults to Markdown output.

        :arg str table_strategy: |PyMuPDFLayoutMode_Ignored| see: :meth:`table detection strategy <Page.find_tables>`. Default is `"lines_strict"` which ignores background colors. In some occasions, other strategies may be more successful, for example `"lines"` which uses all vector graphics objects for detection.

        :arg bool use_chart: |PyMuPDFLayoutMode_Valid| extract the data of charts as tables. Default is ``False``. Requires :ref:`PyMuPDF Layout <pymupdf_and_layout>` and the separately installed `pymupdf-chart <https://pypi.org/project/pymupdf-chart/>`_ package (``python -m pip install pymupdf-chart``). If ``True`` and the package is not installed, ``ValueError`` is raised. |new_in_v2_3|

        :arg bool use_glyphs: |PyMuPDFLayoutMode_Ignored| (New in v.0.0.19) Default is `False`. A value of `True` will use the glyph number of the characters instead of the character itself if the font does not store the Unicode value.

        :arg bool use_ocr: |PyMuPDFLayoutMode_Valid| use :ref:`OCR capability <ocr-index>` to help analyse the page. This will OCR pages as determined by the default criteria.

        :arg bool write_images: when encountering images or vector graphics, images will be created from the respective page area and stored in the specified folder. |Markdown| references will be generated pointing to these images. Any text contained in these areas will not be included in the text output (but appear as part of the images). Therefore, if for instance your document has text written on full page images, make sure to set this parameter to `False`.

            If using :ref:`PyMuPDF Layout <pymupdf_and_layout>`, boundary boxes that are classified as "picture" by the layout module will be treated as images - independent from the mixture of text, images or vector graphics they may be covering. If `force_text=True` is used, text will still be extracted from these areas and included in the output after the respective image reference.

        :returns: str | list[dict] - Either a string of the combined text of all selected document pages, or a list of dictionaries if `page_chunks=True`.

        .. note::

            See :doc:`../../grounding` for real examples using ``to_markdown`` and further details on how to ground information within a document.


    .. method:: to_chunks(**kwargs) -> ChunkedDocument

        |new_in_v2_0|

        Creates retrieval-oriented chunks from a document.

        Chunk boundaries are determined from layout information, including box boundaries, page breaks, vertical gaps, font changes, and structural hints. Token limits guide chunk assembly but are not guarantees: indivisible content, such as a preserved table, may exceed ``max_tokens``.

        :arg int max_tokens: target maximum number of tokens per chunk. Default is ``400``.

        :arg int min_tokens: minimum size used when merging small neighboring chunks. Default is ``120``. A value of ``0`` disables this minimum-size behavior.

        :arg float breakpoint_threshold: boundary score threshold used when splitting chunks. Default is ``0.5``.

        :arg bool merge_small_chunks: whether to merge chunks that are below ``min_tokens`` with neighboring chunks. Default is ``True``.

        :arg str table_mode: ``"preserve"`` keeps table content together as one chunk; ``"isolate"`` prevents tables from being merged into neighboring chunks. Default is ``"preserve"``.

        :arg str table_output: controls the output format for tables. ``"html"`` preserves HTML structure, including merged cells, while engines without HTML support fall back to Markdown. Default is ``"markdown"``.

        :arg bool respect_section_starts: whether to keep a chunk starting a detected section separate from the preceding section when merging to meet token budgets. Default is ``True``.

        :arg str header_footer_mode: controls handling of page headers and footers. ``"exclude"`` omits them from chunk text, ``"auto"`` omits repeated headers and footers, and ``"include"`` retains them. Default is ``"exclude"``. The element registry in the result retains the parsed layout elements in all modes.

        :arg str sentence_splitter: sentence splitting mode: ``"default"`` or ``"multilingual"`` (for additional CJK support). Default is ``"default"``.

        :arg tokenizer: token-counting strategy. Use ``None`` for the default character-based estimate, a callable accepting text and returning an integer token count, or a ``tiktoken`` encoding name. Default is ``None``.

        :arg dict weights: optional overrides for the layout boundary-score weights. The default ``None`` uses the built-in weights for box boundaries, box classes, page breaks, vertical and horizontal gaps, font changes, headings, headers and footers, lists, tables, and captions.

        The enum-valued arguments accept only the values listed above. ``max_tokens`` must be a positive integer and ``min_tokens`` a non-negative integer; unknown keyword arguments raise :exc:`TypeError` and invalid values raise :exc:`ValueError`.

        :returns: a :class:`ChunkedDocument`, a sequence of :class:`Chunk` objects with document-level element, table, figure, and section views. It also provides joined text, ID-based lookup, diagnostics, JSON-safe export, and reassembly with different chunk-budget parameters.

        .. note::

            See :doc:`../../grounding` for real examples using ``to_chunks`` and further details on how to ground information within a document.


    .. method:: to_json(**kwargs) -> str

        |new_in_v2_0|

        Parses the document and the specified pages and converts the result into a :ref:`JSON formatted string <json_output_structure>`.

        Each parsed page has width, height and boxes; each box has x0, y0, x1, y1 in points from the top-left corner of the unrotated page, and a boxclass.

        Unlike :meth:`to_markdown`, :meth:`to_json` box coordinates are unrounded floats for greater precision.

        :arg bool use_ocr: |PyMuPDFLayoutMode_Valid| use :ref:`OCR capability <pymupdf_layout_ocr_support>` to help analyse the page.

        :arg str ocr_language: |PyMuPDFLayoutMode_Valid| specify the language to be used by the Tesseract OCR engine. Default is "eng" (English). Make sure that the respective language data files are installed. Remember to use correct Tesseract language codes. Multiple languages can be specified by concatenating the respective codes with a plus sign "+", for example "eng+deu" for English and German. If RapidOCR is used for text recognition, the codes of some languages select a RapidOCR recognition model, see :ref:`OCR Language Support <ocr_language_support>`. *(New in v2.2)*

        :arg int ocr_dpi: |PyMuPDFLayoutMode_Valid| specify the desired image resolution in dots per inch for applying OCR to the intermediate image of the page. Default value is 150. Only relevant if the page has been determined to profit from OCR (no or few text, most of the page covered by images or character-like vectors, etc.). Large values may increase the OCR precision but increase memory requirements and processing time. There also is a risk of over-sharpening the image which may decrease OCR precision. So the default value should probably be sufficiently high.

        :arg int image_dpi: specify the desired image resolution in dots per inch. Default value is 150. Only relevant if one of the parameters `write_images=True` or `embed_images=True` is used.

        :arg str image_format: specify the desired image format via its extension. Default is "png" (portable network graphics). Another popular format may be "jpg". Possible values are all :ref:`supported output formats <Supported_File_Types>`. Only relevant if one of the parameters `write_images=True` or `embed_images=True` is used.

        :arg str image_path: store images in this folder. Relevant if `write_images=True`. Default is the path of the script directory. Page areas classified as "picture" will be written as image files to the specified location. The image file names will be of the format `{image_path}/{filename}-pagenumber-image_number.{image_format}`.

        :arg bool force_text: generate text output for text that is written upon areas that are classified as "picture" by the layout module. This may be especially be useful when picture content is not stored.

        :arg bool show_progress: display a progress bar during processing.

        :arg bool embed_images: store image binaries for "picture" boundary boxes. Base64-encoded images are included in the JSON output. Ignores `image_path` if used. This may drastically increase the size of your JSON text.

        :arg bool write_images: store image files "picture" boundary boxes. When encountering images, image files will be created from the respective page area and stored in the specified folder. Any text contained in these areas will still be included in the text output.

        :arg list pages: optional, the pages to consider for output (caution: specify 0-based page numbers). If omitted (`None`) all pages are processed. Specify any valid Python sequence containing integers between `0` and `page_count - 1`.

        :arg str table_output: specify how HTML tables should be rendered. Options are `"html"` or `None`. Default is `None` which defaults to Markdown output.

        :arg str invisible_text: |PyMuPDFLayoutMode_Valid| how to handle invisible text, for example the hidden text layer of a scanned page. One of:

          - ``"KEEP_UNLESS_VISIBLE_TEXT_EXISTS"`` -- include invisible text only if the page has no visible text. This is what happens if you omit the argument (``None``).
          - ``"KEEP"`` -- always include invisible text.
          - ``"IGNORE"`` -- exclude invisible text.

          This is applied after any OCR. To keep a page's original text layer without running OCR again, also pass ``use_ocr=False``. |new_in_v2_3|

        :arg bool use_chart: |PyMuPDFLayoutMode_Valid| extract the data of charts as tables. Default is ``False``. Requires :ref:`PyMuPDF Layout <pymupdf_and_layout>` and the separately installed `pymupdf-chart <https://pypi.org/project/pymupdf-chart/>`_ package (``python -m pip install pymupdf-chart``). If ``True`` and the package is not installed, ``ValueError`` is raised. |new_in_v2_3|

        .. _json_output_structure:

        :rtype: str - A JSON string representing the structured output of the document. See :doc:`../../json-schema` for the full JSON output structure and further details on each field.

        .. note::

            See :doc:`../../grounding` for real examples using ``to_json`` and further details on how to ground information within a document.


    .. method:: to_text(**kwargs) -> str

        |new_in_v2_0|

        Reads the pages of the file and outputs the text of its pages in plain text (|TXT|) format.

        :arg Document,str doc: the file, to be specified either as a file path string, or as a |PyMuPDF| :class:`Document` (created via `pymupdf.open`). In order to use `pathlib.Path` specifications, Python file-like objects, documents in memory etc. you **must** use a |PyMuPDF| :class:`Document`.

        :arg bool use_ocr: |PyMuPDFLayoutMode_Valid| use :ref:`OCR capability <pymupdf_layout_ocr_support>` to help analyse the page.

        :arg str ocr_language: |PyMuPDFLayoutMode_Valid| specify the language to be used by the Tesseract OCR engine. Default is "eng" (English). Make sure that the respective language data files are installed. Remember to use correct Tesseract language codes. Multiple languages can be specified by concatenating the respective codes with a plus sign "+", for example "eng+deu" for English and German. If RapidOCR is used for text recognition, the codes of some languages select a RapidOCR recognition model, see :ref:`OCR Language Support <ocr_language_support>`. *(New in v2.2)*

        :arg int ocr_dpi: |PyMuPDFLayoutMode_Valid| specify the desired image resolution in dots per inch for applying OCR to the intermediate image of the page. Default value is 150. Only relevant if the page has been determined to profit from OCR (no or few text, most of the page covered by images or character-like vectors, etc.). Large values may increase the OCR precision but increase memory requirements and processing time. There also is a risk of over-sharpening the image which may decrease OCR precision. So the default value should probably be sufficiently high.

        :arg bool header: boolean to switch on/off page header content. This parameter controls whether to include or omit the header content from all the document pages. Useful if the document has repetitive header content which doesn't add any value to the overall extraction data. Default is `True` meaning that header content will be written.

        :arg bool footer: boolean to switch on/off page footer content. This parameter controls whether to include or omit the footer content from all the document pages. Useful if the document has repetitive footer content which doesn't add any value to the overall extraction data. Default is `True` meaning that footer content will be written.

        :arg bool ignore_code: if `True` then mono-spaced text lines do not receive special formatting. No blocks will be written and text lines will be written continuously.

        :arg list pages: optional, the pages to consider for output (caution: specify 0-based page numbers). If omitted (`None`) all pages are processed. Any Python sequence with integer items is accepted. The sequence is sorted and processed to only contain unique items.

        :arg bool force_text: generate text output also when overlapping images / graphics. This text then appears after the respective image reference. Images (i.e. "picture" areas) however will not be written to the text output but appear as a text line in the output like `==> picture [width x height] <==`.

        :arg bool show_progress: Default is `False`. A value of `True` displays a progress bar as pages are being converted. Package `tqdm <https://pypi.org/project/tqdm/>`_ is used if installed, otherwise the built-in text based progress bar is used.

        :arg str invisible_text: |PyMuPDFLayoutMode_Valid| how to handle invisible text, for example the hidden text layer of a scanned page. One of:

          - ``"KEEP_UNLESS_VISIBLE_TEXT_EXISTS"`` -- include invisible text only if the page has no visible text. This is what happens if you omit the argument (``None``).
          - ``"KEEP"`` -- always include invisible text.
          - ``"IGNORE"`` -- exclude invisible text.

          This is applied after any OCR. To keep a page's original text layer without running OCR again, also pass ``use_ocr=False``. |new_in_v2_3|

        :arg bool page_chunks: if `True` the output will be a list of `Document.page_count` dictionaries (one per page). Each dictionary has the following structure:

            - **"metadata"** - a dictionary consisting of the document's metadata :attr:`Document.metadata`, enriched with additional keys **"file_path"** (the file name), **"page_count"** (number of pages in document), and **"page_number"** (1-based page number).

            - **"toc_items"** - a list of Table of Contents items pointing to this page. Each item of this list has the format `[lvl, title, pagenumber]`, where `lvl` is the hierarchy level, `title` a string and `pagenumber` as a 1-based page number.

            - **"tables"** - empty list.
            - **"images"** - empty list.
            - **"graphics"** - empty list.
            - **"words"** - empty list.

            - **"text"** - page content as plain text.

            - **"page_boxes"** - a list of dictionaries representing the layout boundary boxes. Each dictionary has the following structure::

                {
                    "index": int,              # 0-based integer index of the box in reading sequence
                    "class": str,              # one of "text", "picture", "table", etc.
                    "bbox": [x0, y0, x1, y1],  # boundary box coordinates
                    "pos": (start, stop),      # 0-based integers: bbox_text = chunk["text"][start:stop]
                }

            See: :ref:`box classes <pymupdf-boxclasses>`


    .. index::
        pair: from_page; Document.convert_to_pdf
        pair: to_page; Document.convert_to_pdf
        pair: rotate; Document.convert_to_pdf

    .. method:: convert_to_pdf(from_page=0, to_page=-1, rotate=0)

        Create a PDF version of the current document and write it to memory. **All document types** are supported. The parameters have the same meaning as in :meth:`insert_pdf`. In essence, you can restrict the conversion to a page subset, specify page rotation, and revert page sequence.

        :arg int from_page: first page to copy (0-based). Default is first page.

        :arg int to_page: last page to copy (0-based). Default is last page.

        :arg int rotate: rotation angle. Default is 0 (no rotation). Should be *n * 90* with an integer n (not checked).

        :rtype: bytes
        :returns: a Python *bytes* object containing a PDF file image. It is created by internally using `tobytes(garbage=4, deflate=True)`. See :meth:`tobytes`. You can output it directly to disk or open it as a PDF. Here are some examples::

            >>> # convert an XPS file to PDF
            >>> xps = pymupdf.open("some.xps")
            >>> pdfbytes = xps.convert_to_pdf()
            >>>
            >>> # either do this -->
            >>> pdf = pymupdf.open("pdf", pdfbytes)
            >>> pdf.save("some.pdf")
            >>>
            >>> # or this -->
            >>> pdfout = open("some.pdf", "wb")
            >>> pdfout.tobytes(pdfbytes)
            >>> pdfout.close()

            >>> # copy image files to PDF pages
            >>> # each page will have image dimensions
            >>> doc = pymupdf.open()                     # new PDF
            >>> imglist = [ ... image file names ...] # e.g. a directory listing
            >>> for img in imglist:
                    imgdoc=pymupdf.open(img)           # open image as a document
                    pdfbytes=imgdoc.convert_to_pdf()  # make a 1-page PDF of it
                    imgpdf=pymupdf.open("pdf", pdfbytes)
                    doc.insert_pdf(imgpdf)             # insert the image PDF
            >>> doc.save("allmyimages.pdf")

        .. note:: The method uses the same logic as the *mutool convert* CLI. This works very well in most cases -- however, beware of the following limitations.

        * Image files: perfect, no issues detected. However, image transparency is ignored. If you need that (like for a watermark), use :meth:`Page.insert_image` instead. Otherwise, this method is recommended for its much better performance.
        * XPS: appearance very good. Links work fine, outlines (bookmarks) are lost, but can easily be recovered [#f2]_.
        * EPUB, CBZ, FB2: similar to XPS.
        * SVG: medium. Roughly comparable to `svglib <https://github.com/deeplook/svglib>`_.


Extracting page content
-----------------------

Read the content of a page by its page number, without loading a :ref:`Page` object yourself.

.. class:: Document
    :no-index:

    .. method:: get_page_text(pno, option="text", clip=None, flags=None, textpage=None, sort=False)

        Extracts the text of a page given its page number *pno* (zero-based). Invokes :meth:`Page.get_text`.

        :arg int pno: page number, 0-based, any value `-∞ < pno < page_count`.
        :arg str option: the desired output format, e.g. "text", "words", "blocks", "dict" -- see :meth:`Page.get_text`.
        :arg rect_like clip: restrict extraction to this area of the page.

        For other parameter refer to the page method.

        :rtype: str, list, dict
        :returns: the page's content, exactly as returned by :meth:`Page.get_text` for the given *option*.


    .. method:: search_page_for(pno, text, quads=False, clip=None, flags=None, textpage=None)

        Search for "text" on page number "pno". Works exactly like the corresponding :meth:`Page.search_for`. Any integer `-∞ < pno < page_count` is acceptable.

        :arg int pno: page number, 0-based, any value `-∞ < pno < page_count`.
        :arg str text: the text to search for.
        :arg bool quads: return :ref:`Quad` objects instead of :ref:`Rect` objects.
        :arg rect_like clip: only search within this area of the page.
        :arg int flags: control the text extraction used for searching. If omitted (`None`), `TEXT_DEHYPHENATE | TEXT_PRESERVE_LIGATURES | TEXT_PRESERVE_WHITESPACE | TEXT_MEDIABOX_CLIP` is used.
        :arg textpage: an existing :ref:`TextPage` of the page to reuse.

        :rtype: list
        :returns: a list of :ref:`Rect` (or :ref:`Quad` if `quads=True`) objects, each surrounding one occurrence of *text*.


    .. method:: get_page_pixmap(pno: int, *, matrix: matrix_like = Identity, dpi=None, colorspace: Colorspace = csRGB, clip: rect_like = None, alpha: bool = False, annots: bool = True)

        Creates a pixmap from page *pno* (zero-based). Invokes :meth:`Page.get_pixmap`.

        All parameters except `pno` are *keyword-only.*

        :arg int pno: page number, 0-based in `-∞ < pno < page_count`.

        :rtype: :ref:`Pixmap`


    .. method:: get_page_images(pno, full=False)

        PDF only: Return a list of all images (directly or indirectly) referenced by the page.

        :arg int pno: page number, 0-based, `-∞ < pno < page_count`.
        :arg bool full: whether to also include the referencer's :data:`xref` (which is zero if this is the page).

        :rtype: list

        :returns: a list of images **referenced** by this page. Each item looks like:

            `(xref, smask, width, height, bpc, colorspace, alt_colorspace, name, filter, referencer)`

            * ``xref`` (*int*) is the image object number
            * ``smask`` (*int*) is the object number of its soft-mask image
            * ``width`` (*int*) is the image width
            * ``height`` (*int*) is the image height
            * ``bpc`` (*int*) denotes the number of bits per component (normally 8)
            * ``colorspace`` (*str*) a string naming the colorspace (like **DeviceRGB**)
            * ``alt_colorspace`` (*str*) is any alternate colorspace depending on the value of **colorspace**
            * ``name`` (*str*) is the symbolic name by which the image is referenced
            * ``filter`` (*str*) is the decode filter of the image (:ref:`AdobeManual`, pp. 22).
            * ``referencer`` (*int*) the :data:`xref` of the referencer. Zero if directly referenced by the page. Only present if *full=True*.

        .. note:: In general, this is not the list of images that are **actually displayed**. This method only parses several PDF objects to collect references to embedded images. It does not analyse the page's :data:`contents`, where all the actual image display commands are defined. To get this information, please use :meth:`Page.get_image_info`. Also have a look at the discussion in section :ref:`textpagedict`.


    .. method:: get_page_xobjects(pno)

        PDF only: Return a list of all XObjects referenced by a page.

        :arg int pno: page number, 0-based, `-∞ < pno < page_count`.

        :rtype: list
        :returns: a list of (non-image) XObjects. These objects typically represent pages *embedded* (not copied) from other PDFs. For example, :meth:`Page.show_pdf_page` will create this type of object. An item of this list has the following layout: `(xref, name, invoker, bbox)`, where

        * **xref** (*int*) is the XObject's :data:`xref`.
        * **name** (*str*) is the symbolic name to reference the XObject.
        * **invoker** (*int*) the :data:`xref` of the invoking XObject or zero if the page directly invokes it.
        * **bbox** (:ref:`Rect`) the boundary box of the XObject's location on the page **in untransformed coordinates**. To get actual, non-rotated page coordinates, multiply with the page's transformation matrix :attr:`Page.transformation_matrix`. *(Changed in v18.11)* the bbox is now formatted as :ref:`Rect`.


    .. method:: get_page_fonts(pno, full=False)

        PDF only: Return a list of all fonts (directly or indirectly) referenced by the page object definition.

        :arg int pno: page number, 0-based, `-∞ < pno < page_count`.
        :arg bool full: whether to also include the referencer's :data:`xref`. If ``True``, the returned items are one entry longer. Use this option if you need to know, whether the page directly references the font. In this case the last entry is 0. If the font is referenced by an `/XObject` of the page, you will find its :data:`xref` here.

        :rtype: list

        :returns: a list of fonts referenced by the object definition of the page. Each entry looks like:

        `(xref, ext, type, basefont, name, encoding, referencer)`

            * ``xref`` (*int*) is the font object number (may be zero if the PDF uses one of the builtin fonts directly)
            * ``ext`` (*str*) font file extension (e.g. "ttf", see :ref:`FontExtensions`)
            * ``type`` (*str*) is the font type (like "Type1" or "TrueType" etc.)
            * ``basefont`` (*str*) is the base font name,
            * ``name`` (*str*) is the symbolic name, by which the font is referenced
            * ``encoding`` (*str*) the font's character encoding if different from its built-in encoding (:ref:`AdobeManual`, p. 254):
            * ``referencer`` (*int* optional) the :data:`xref` of the referencer. Zero if directly referenced by the page, otherwise the xref of an XObject. Only present if *full=True*.

        Example::

            >>> pprint(doc.get_page_fonts(0, full=False))
            [(12, 'ttf', 'TrueType', 'FNUUTH+Calibri-Bold', 'R8', ''),
            (13, 'ttf', 'TrueType', 'DOKBTG+Calibri', 'R10', ''),
            (14, 'ttf', 'TrueType', 'NOHSJV+Calibri-Light', 'R12', ''),
            (15, 'ttf', 'TrueType', 'NZNDCL+CourierNewPSMT', 'R14', ''),
            (16, 'ttf', 'Type0', 'MNCSJY+SymbolMT', 'R17', 'Identity-H'),
            (17, 'cff', 'Type1', 'UAEUYH+Helvetica', 'R20', 'WinAnsiEncoding'),
            (18, 'ttf', 'Type0', 'ECPLRU+Calibri', 'R23', 'Identity-H'),
            (19, 'ttf', 'Type0', 'TONAYT+CourierNewPSMT', 'R27', 'Identity-H')]

        .. note::
            * This list has no duplicate entries: the combination of :data:`xref`, *name* and *referencer* is unique.
            * In general, this is a true superset of the fonts actually in use by this page. The PDF creator may e.g. have specified some global list, of which each page make only partial use.
            * Be aware that font names returned by some variants of :meth:`Page.get_text` (respectively :ref:`TextPage` methods) need not (exactly) equal the base font name shown here. Reasons for any differences include:

            - This method always shows any subset prefixes (the pattern ``ABCDEF+``), whereas text extractions do not do this by default.
            - Text extractions use the base library to access the font name, which has a length cap of 31 bytes and generally interrogates the font file binary to access the name. Method ``get_page_fonts()`` however looks at the PDF definition source.
            - Text extractions work for all supported document types in exactly the same way -- not just for PDFs. Consequently they do not contain PDF-specifics.


    .. method:: Document.extract_image(xref)

        PDF Only: Extract data and meta information of an image stored in the document. The output can directly be used to be stored as an image file, as input for PIL, :ref:`Pixmap` creation, etc. This method avoids using pixmaps wherever possible to present the image in its original format (e.g. as JPEG).

        :arg int xref: :data:`xref` of an image object. If this is not in `range(1, doc.xref_length())`, or the object is no image, a `ValueError` is raised.

        :rtype: dict
        :returns: a dictionary with the following keys

        * *ext* (*str*) image type (e.g. *'jpeg'*), usable as image file extension
        * *smask* (*int*) :data:`xref` number of a stencil (/SMask) image or zero
        * ``width`` (*int*) image width
        * ``height`` (*int*) image height
        * *colorspace* (*int*) the image's *colorspace.n* number.
        * *cs-name* (*str*) the image's *colorspace.name*.
        * *xres* (*int*) resolution in x direction. Please also see :data:`resolution`.
        * *yres* (*int*) resolution in y direction. Please also see :data:`resolution`.
        * *image* (*bytes*) image data, usable as image file content

        >>> d = doc.extract_image(1373)
        >>> d
        {'ext': 'png', 'smask': 2934, 'width': 5, 'height': 629, 'colorspace': 3, 'xres': 96,
        'yres': 96, 'cs-name': 'DeviceRGB',
        'image': b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x05\ ...'}
        >>> imgout = open(f"image.{d['ext']}", "wb")
        >>> imgout.write(d["image"])
        102
        >>> imgout.close()

        .. note:: There is a functional overlap with *pix = pymupdf.Pixmap(doc, xref)*, followed by a *pix.tobytes()*. Main differences are that extract_image, **(1)** does not always deliver PNG image formats, **(2)** is **very** much faster with non-PNG images, **(3)** usually results in much less disk storage for extracted images. Look at the following example images within the same PDF.

        * xref 1268 is a PNG -- Comparable execution time and identical output:: text


            In [23]: %timeit pix = pymupdf.Pixmap(doc, 1268);pix.tobytes()
            10.8 ms ± 52.4 µs per loop (mean ± std. dev. of 7 runs, 100 loops each)
            In [24]: len(pix.tobytes())
            Out[24]: 21462

            In [25]: %timeit img = doc.extract_image(1268)
            10.8 ms ± 86 µs per loop (mean ± std. dev. of 7 runs, 100 loops each)
            In [26]: len(img["image"])
            Out[26]: 21462

        * xref 1186 is a JPEG -- :meth:`Document.extract_image` is **many times faster** and produces a **much smaller** output (2.48 MB vs. 0.35 MB):: text

            In [27]: %timeit pix = pymupdf.Pixmap(doc, 1186);pix.tobytes()
            341 ms ± 2.86 ms per loop (mean ± std. dev. of 7 runs, 1 loop each)
            In [28]: len(pix.tobytes())
            Out[28]: 2599433

            In [29]: %timeit img = doc.extract_image(1186)
            15.7 µs ± 116 ns per loop (mean ± std. dev. of 7 runs, 100000 loops each)
            In [30]: len(img["image"])
            Out[30]: 371177


    .. method:: Document.extract_font(xref, info_only=False, named=None)

        PDF Only: Return an embedded font file's data and appropriate file extension. This can be used to store the font as an external file. The method does not throw exceptions (other than via checking for PDF and valid :data:`xref`).

        :arg int xref: PDF object number of the font to extract.
        :arg bool info_only: only return font information, not the buffer. To be used for information-only purposes, avoids allocation of large buffer areas.
        :arg bool named: If true, a dictionary with the following keys is returned: 'name' (font base name), 'ext' (font file extension), 'type' (font type), 'content' (font file content).

        :rtype: tuple,dict
        :returns: a tuple `(basename, ext, type, content)`, where *ext* is a 3-byte suggested file extension (*str*), *basename* is the font's name (*str*), *type* is the font's type (e.g. "Type1") and *content* is a bytes object containing the font file's content (or *b""*). For possible extension values and their meaning see :ref:`FontExtensions`. Return details on error:

            * `("", "", "", b"")` -- invalid xref or xref is not a (valid) font object.
            * `(basename, "n/a", "Type1", b"")` -- *basename* is not embedded and thus cannot be extracted. This is the case for e.g. the :ref:`Base-14-Fonts` and Type 3 fonts.

        Example:

        >>> # store font as an external file
        >>> name, ext, _, content = doc.extract_font(4711)
        >>> # assuming content is not None:
        >>> ofile = open(name + "." + ext, "wb")
        >>> ofile.write(content)
        >>> ofile.close()

        .. warning:: The basename is returned unchanged from the PDF. So it may contain characters (such as blanks) which may disqualify it as a filename for your operating system. Take appropriate action.

        .. note::
            * The returned *basename* in general is **not** the original file name, but it probably has some similarity.
            * If parameter `named == True`, a dictionary with the following keys is returned: `{'name': 'T1', 'ext': 'n/a', 'type': 'Type3', 'content': b''}`.


    .. method:: has_links()


    .. method:: has_annots()

        PDF only: Check whether there are links, resp. annotations anywhere in the document.

        :returns: ``True`` / ``False``. As opposed to fields, which are also stored in a central place of a PDF document, the existence of links / annotations can only be detected by parsing each page. These methods are tuned to do this efficiently and will immediately return, if the answer is ``True`` for a page. For PDFs with many thousand pages however, an answer may take some time [#f6]_ if no link, resp. no annotation is found.


.. _pymupdf-boxclasses:

.. note::

    **About box classes**

    If `page_chunks = True` the return objects for :meth:`Document.to_markdown` & :meth:`Document.to_text` contains a list of dictionaries representing the layout boundary boxes `page_boxes`, within that a key ``class`` indicates the type of box content therein.
    Each box also has ``bbox`` and ``pos``; see :ref:`page_boxes <document_page_boxes>` in :meth:`Document.to_markdown`.

    The return object for :meth:`Document.to_json` contains a similar key called ``boxclass``.

    The possible string values are for this ``class`` / ``boxclass`` key are:

    .. code-block:: bash

        text
        picture
        table
        caption
        title
        section-header
        page-header
        page-footer
        list-item
        footnote
        formula


Examples
----------------

**Extract all page-referenced images of a PDF into separate PNG files**::

 for i in range(doc.page_count):
     imglist = doc.get_page_images(i)
     for img in imglist:
         xref = img[0]                  # xref number
         pix = pymupdf.Pixmap(doc, xref)   # make pixmap from image
         if pix.n - pix.alpha < 4:      # can be saved as PNG
             pix.save(f"p{i}-{xref}.png")
         else:                          # CMYK: must convert first
             pix0 = pymupdf.Pixmap(pymupdf.csRGB, pix)
             pix0.save(f"p{i}-{xref}.png")
             pix0 = None                # free Pixmap resources
         pix = None                     # free Pixmap resources


.. rubric:: Footnotes

.. [#f2] However, you **can** use :meth:`Document.get_toc` and :meth:`Page.get_links` (which are available for all document types) and copy this information over to the output PDF. See demo `convert.py <https://github.com/pymupdf/PyMuPDF-Utilities/blob/master/examples/convert-document/convert.py>`_.

.. [#f6] For a ``False`` the **complete document** must be scanned. Both methods **do not load pages,** but only scan object definitions. This makes them at least 10 times faster than application-level loops (where total response time roughly equals the time for loading all pages). For the :ref:`AdobeManual` (756 pages) and the Pandas documentation (over 3070 pages) -- both have no annotations -- the method needs about 11 ms for the answer ``False``. So response times will probably become significant only well beyond this order of magnitude.

.. include:: ../../footer.rst
