.. include:: ../header.rst

.. raw:: html

    <script>
        document.getElementById("headerSearchWidget").action = '../search.html';
    </script>


.. |PyMuPDFLayoutMode_Ignored| raw:: html

    <cite style="font-size:12px;color:#c0c0c0;background:transparent;border:1px solid #c0c0c0;border-radius:5px;padding:3px;"><a href="../functions.html#use_layout">use_layout()</a> must be <span style="font-family:monospace;">False</span></cite>

.. |PyMuPDFLayoutMode_Valid| raw:: html

    <span></span>

.. |PyMuPDFLayoutMode_EmptyList| raw:: html

    <cite style="font-size:12px;color:#c0c0c0;background:transparent;border:1px solid #c0c0c0;border-radius:5px;padding:3px;">Only if <a href="../functions.html#use_layout">use_layout()</a> is <span style="font-family:monospace;">False</span></cite>

.. |PyMuPDFLayoutMode_Unavailable| raw:: html

    <cite style="font-size:12px;color:#c0c0c0;background:transparent;border:1px solid #c0c0c0;border-radius:5px;padding:3px;">Only if <a href="../functions.html#use_layout">use_layout()</a> is <span style="font-family:monospace;">False</span></cite>


.. Add this method when it is released in v2.2
      .. method:: get_form_fields(repair=False, verbose=False)

      * New in v2.2

      PDF only: Return all form fields as a :class:`FormFields` object. If :data:`repair` is ``True``, attempt to repair any inconsistencies in the form fields. If :data:`verbose` is ``True``, print information about any repairs recommended or performed.

      :arg bool repair: attempt to repair any inconsistencies in the form fields. Default is ``False``.
      :arg bool verbose: print information about recommended or performed repairs. Default is ``False``.
      :rtype: :ref:`FormFields`
      :returns: a ``FormFields`` object containing information about all form fields and widgets of the PDF.


.. _Document:

================
Document
================

.. highlight:: python

This class represents a document. It can be constructed from a file or from memory.

There is an alias :meth:`open` for this class, i.e. `pymupdf.Document(...)` and `pymupdf.open(...)` do exactly the same thing.

For details on **embedded files** refer to Appendix 3.

.. note::

  Starting with v1.17.0, a new page addressing mechanism for **EPUB files only** is supported. This document type is internally organized in chapters such that pages can most efficiently be found by their so-called "location". The location is a tuple *(chapter, pno)* consisting of the chapter number and the page number **in that chapter**. Both numbers are zero-based.

  While it is still possible to locate a page via its (absolute) number, doing so may mean that the complete EPUB document must be laid out before the page can be addressed. This may have a significant performance impact if the document is very large. Using the page's *(chapter, pno)* prevents this from happening.

  To maintain a consistent API, PyMuPDF supports the page *location* syntax for **all file types** -- documents without this feature simply have just one chapter. :meth:`Document.load_page` and the equivalent index access now also support a *location* argument.

  There are a number of methods for converting between page numbers and locations, for determining the chapter count, the page count per chapter, for computing the next and the previous locations, and the last page location of a document.

======================================= ==========================================================
**Method / Attribute**                  **Short Description**
======================================= ==========================================================
:meth:`Document.add_layer`              PDF only: make new optional content configuration
:meth:`Document.add_ocg`                PDF only: add new optional content group
:meth:`Document.apply_css`              Markdown only: apply CSS stylesheet to Markdown content
:meth:`Document.authenticate`           gain access to an encrypted document
:meth:`Document.bake`                   PDF only: make annotations / fields permanent content
:meth:`Document.can_save_incrementally` check if incremental save is possible
:meth:`Document.chapter_page_count`     number of pages in chapter
:meth:`Document.close`                  close the document
:meth:`Document.convert_to_pdf`         write a PDF version to memory
:meth:`Document.copy_page`              PDF only: copy a page reference
:meth:`Document.del_toc_item`           PDF only: remove a single TOC item
:meth:`Document.delete_page`            PDF only: delete a page
:meth:`Document.delete_pages`           PDF only: delete multiple pages
:meth:`Document.embfile_add`            PDF only: add a new embedded file from buffer
:meth:`Document.embfile_count`          PDF only: number of embedded files
:meth:`Document.embfile_del`            PDF only: delete an embedded file entry
:meth:`Document.embfile_get`            PDF only: extract an embedded file buffer
:meth:`Document.embfile_info`           PDF only: metadata of an embedded file
:meth:`Document.embfile_names`          PDF only: list of embedded files
:meth:`Document.embfile_upd`            PDF only: change an embedded file
:meth:`Document.extract_font`           PDF only: extract a font by :data:`xref`
:meth:`Document.extract_image`          PDF only: extract an embedded image by :data:`xref`
:meth:`Document.ez_save`                PDF only: :meth:`Document.save` with different defaults
:meth:`Document.find_bookmark`          retrieve page location after laid out document
:meth:`Document.fullcopy_page`          PDF only: duplicate a page
:meth:`Document.get_form_fields`        PDF only: retrieve all form fields as a FormFields object
:meth:`Document.get_layer`              PDF only: lists of OCGs in ON, OFF, RBGroups
:meth:`Document.get_layers`             PDF only: list of optional content configurations
:meth:`Document.get_oc`                 PDF only: get OCG /OCMD xref of image / form xobject
:meth:`Document.get_ocgs`               PDF only: info on all optional content groups
:meth:`Document.get_ocmd`               PDF only: retrieve definition of an :data:`OCMD`
:meth:`Document.get_outline_xrefs`      PDF only: list of :data:`xref` numbers of all TOC items
:meth:`Document.get_page_fonts`         PDF only: list of fonts referenced by a page
:meth:`Document.get_page_images`        PDF only: list of images referenced by a page
:meth:`Document.get_page_labels`        PDF only: list of page label definitions
:meth:`Document.get_page_numbers`       PDF only: get page numbers having a given label
:meth:`Document.get_page_pixmap`        create a pixmap of a page by page number
:meth:`Document.get_page_text`          extract the text of a page by page number
:meth:`Document.get_page_xobjects`      PDF only: list of XObjects referenced by a page
:meth:`Document.get_sigflags`           PDF only: determine signature state
:meth:`Document.get_toc`                extract the table of contents
:meth:`Document.get_xml_metadata`       PDF only: read the XML metadata
:meth:`Document.has_annots`             PDF only: check if PDF contains any annots
:meth:`Document.has_links`              PDF only: check if PDF contains any links
:meth:`Document.insert_page`            PDF only: insert a new page
:meth:`Document.insert_pdf`             PDF only: insert pages from another PDF
:meth:`Document.insert_file`            PDF only: insert pages from arbitrary document
:meth:`Document.journal_can_do`         PDF only: which journal actions are possible
:meth:`Document.journal_enable`         PDF only: enables journalling for the document
:meth:`Document.journal_load`           PDF only: load journal from a file
:meth:`Document.journal_op_name`        PDF only: return name of a journalling step
:meth:`Document.journal_position`       PDF only: return journalling status
:meth:`Document.journal_redo`           PDF only: redo current operation
:meth:`Document.journal_save`           PDF only: save journal to a file
:meth:`Document.journal_start_op`       PDF only: start an "operation" giving it a name
:meth:`Document.journal_stop_op`        PDF only: end current operation
:meth:`Document.journal_undo`           PDF only: undo current operation
:meth:`Document.layer_ui_configs`       PDF only: list of optional content intents
:meth:`Document.layout`                 re-paginate the document (if supported)
:meth:`Document.load_page`              read a page
:meth:`Document.make_bookmark`          create a page pointer in reflowable documents
:meth:`Document.move_page`              PDF only: move a page to different location in doc
:meth:`Document.need_appearances`       PDF only: get/set `/NeedAppearances` property
:meth:`Document.new_page`               PDF only: insert a new empty page
:meth:`Document.next_location`          return (chapter, pno) of following page
:meth:`Document.page_cropbox`           PDF only: the unrotated page rectangle
:meth:`Document.page_xref`              PDF only: :data:`xref` of a page number
:meth:`Document.pages`                  iterator over a page range
:meth:`Document.pdf_catalog`            PDF only: :data:`xref` of catalog (root)
:meth:`Document.pdf_trailer`            PDF only: trailer source
:meth:`Document.prev_location`          return (chapter, pno) of preceding page
:meth:`Document.rewrite_images`         PDF only: rewrite / extra compression for images
:meth:`Document.recalculate_form`       PDF only: recalculate form fields with /AA/C JS code
:meth:`Document.recolor`                PDF only: execute :meth:`Page.recolor` for all pages
:meth:`Document.reload_page`            PDF only: provide a new copy of a page
:meth:`Document.resolve_names`          PDF only: Convert destination names into a Python dict
:meth:`Document.save`                   PDF only: save the document
:meth:`Document.saveIncr`               PDF only: save the document incrementally
:meth:`Document.scrub`                  PDF only: remove sensitive data
:meth:`Document.search_page_for`        search for a string on a page
:meth:`Document.select`                 PDF only: select a subset of pages
:meth:`Document.set_layer_ui_config`    PDF only: set OCG visibility temporarily
:meth:`Document.set_layer`              PDF only: mass changing OCG states
:meth:`Document.set_markinfo`           PDF only: set the MarkInfo values
:meth:`Document.set_metadata`           PDF only: set the metadata
:meth:`Document.set_oc`                 PDF only: attach OCG/OCMD to image / form xobject
:meth:`Document.set_ocmd`               PDF only: create or update an :data:`OCMD`
:meth:`Document.set_page_labels`        PDF only: add/update page label definitions
:meth:`Document.set_pagemode`           PDF only: set the PageMode
:meth:`Document.set_pagelayout`         PDF only: set the PageLayout
:meth:`Document.set_toc_item`           PDF only: change a single TOC item
:meth:`Document.set_toc`                PDF only: set the table of contents (TOC)
:meth:`Document.set_xml_metadata`       PDF only: create or update document XML metadata
:meth:`Document.subset_fonts`           PDF only: create font subsets
:meth:`Document.switch_layer`           PDF only: activate OC configuration
:meth:`Document.to_chunks`              PDF, Image & Office documents: split the document into retrieval-ready chunks
:meth:`Document.to_json`                PDF, Image & Office documents: convert the document to JSON
:meth:`Document.to_markdown`            PDF, Image & Office documents: convert the document to Markdown
:meth:`Document.to_text`                PDF, Image & Office documents: convert the document to plain text
:meth:`Document.tobytes`                PDF only: writes document to memory
:meth:`Document.xref_copy`              PDF only: copy a PDF dictionary to another :data:`xref`
:meth:`Document.xref_get_key`           PDF only: get the value of a dictionary key
:meth:`Document.xref_get_keys`          PDF only: list the keys of object at :data:`xref`
:meth:`Document.xref_object`            PDF only: get the definition source of :data:`xref`
:meth:`Document.xref_set_key`           PDF only: set the value of a dictionary key
:meth:`Document.xref_stream_raw`        PDF only: raw stream source at :data:`xref`
:meth:`Document.xref_xml_metadata`      PDF only: :data:`xref` of XML metadata
:attr:`Document.chapter_count`          number of chapters
:attr:`Document.FormFonts`              PDF only: list of global widget fonts
:attr:`Document.is_closed`              has document been closed?
:attr:`Document.is_dirty`               PDF only: has document been changed yet?
:attr:`Document.is_encrypted`           document (still) encrypted?
:attr:`Document.is_fast_webaccess`      is PDF linearized?
:attr:`Document.is_form_pdf`            is this a Form PDF?
:attr:`Document.is_pdf`                 is this a PDF?
:attr:`Document.is_reflowable`          is this a reflowable document?
:attr:`Document.is_repaired`            PDF only: has this PDF been repaired during open?
:attr:`Document.last_location`          (chapter, pno) of last page
:attr:`Document.metadata`               metadata
:attr:`Document.markinfo`               PDF MarkInfo value
:attr:`Document.name`                   filename of document
:attr:`Document.needs_pass`             require password to access data?
:attr:`Document.outline`                first `Outline` item
:attr:`Document.page_count`             number of pages
:attr:`Document.permissions`            permissions to access the document with the user password.
:attr:`Document.pagemode`               PDF PageMode value
:attr:`Document.pagelayout`             PDF PageLayout value
:attr:`Document.version_count`          PDF count of versions
======================================= ==========================================================

**Class API**

.. class:: Document

    .. index::
        pair: filename; open
        pair: stream; open
        pair: filetype; open
        pair: rect; open
        pair: width; open
        pair: height; open
        pair: fontsize; open
        pair: open; Document
        pair: filename; Document
        pair: stream; Document
        pair: filetype; Document
        pair: rect; Document
        pair: width; Document
        pair: height; Document
        pair: fontsize; Document

    .. method:: __init__(self, filename=None, stream=None, filetype=None, rect=None, width=0, height=0, fontsize=11, archive=None)

        Create a ``Document`` object.

        * With default parameters, a **new empty PDF** document will be created.
        * If ``stream`` is given, then the document is created from memory.
        * If ``stream`` is `None`, then a document is created from the file given by ``filename``.

        :arg str,pathlib filename: A UTF-8 string or ``pathlib.Path`` object containing a file path. The document type is always determined from the file content.  The ``filetype`` parameter is ignored, except when content inspection was unsuccessful. This is regularly the case for plain text types like "txt", "html", "xml" etc. with a wrong or missing file extension.

        :arg bytes,bytearray,BytesIO stream: A memory area containing file data. The document type is always detected from the data content. The ``filetype`` parameter is ignored, except when content inspection was unsuccessful. This is regularly the case for plain text types like "txt", "html", "xml" etc.

        :arg str filetype: A string specifying the type of document. This is only ever needed when file content inspection fails. Text types like "txt", "html", "xml" etc. cannot be disambiguated by their content. When such files are provided in memory or being provided with the wrong file extension, this parameter **must** be used.

        :arg rect_like rect: A rectangle specifying the desired page size. This parameter is only meaningful for documents with a variable page layout ("reflowable" documents), like e-books, MD or HTML, and ignored otherwise. If specified, it must be a non-empty, finite rectangle with top-left coordinates (0, 0). Together with parameter :data:`fontsize`, each page will be accordingly laid out and hence also determine the number of pages.

        :arg float width: May be used together with ``height`` as an alternative to ``rect`` to specify layout information.

        :arg float height: May be used together with ``width`` as an alternative to ``rect`` to specify layout information.

        :arg float fontsize: the default :data:`fontsize` for reflowable document types. This parameter is ignored if none of the parameters ``rect`` or ``width`` and ``height`` are specified. Will be used to calculate the page layout.

        :arg Archive archive: An optional :ref:`Archive` object to use as a source for resources like fonts and images. *(new in v1.28.0)*

        :raises TypeError: if the *type* of any parameter does not conform.
        :raises FileNotFoundError: if the file / path cannot be found. Re-implemented as subclass of `RuntimeError`.
        :raises EmptyFileError: if the file / path is empty or the `bytes` object in memory has zero length. A subclass of `FileDataError` and `RuntimeError`.
        :raises ValueError: if an unknown file type is explicitly specified.
        :raises FileDataError: if the document has an invalid structure for the given type -- or is no file at all (but e.g. a folder). A subclass of `RuntimeError`.

        :return: A document object. If the document cannot be created, an exception is raised in the above sequence. Note that PyMuPDF-specific exceptions, `FileNotFoundError`, `EmptyFileError` and `FileDataError` are intercepted if you check for `RuntimeError`.

        In case of problems you can see more detail in the internal messages store: `print(pymupdf.TOOLS.mupdf_warnings())` (which will be emptied by this call, but you can also prevent this -- consult :meth:`Tools.mupdf_warnings`).


        Overview of possible forms, note: :meth:`open` is a synonym of :meth:`Document`::

            # from a file
            doc = pymupdf.open("some.xps")
            # handle wrong extension
            doc = pymupdf.open("some.file", filetype="xps")  # assert expected type
            doc = pymupdf.open("some.file", filetype="txt")  # treat as plain text

            # from memory
            doc = pymupdf.open(stream=mem_area)  # works for any supported type
            doc = pymupdf.open(stream=unknown_type, filetype="txt")  # treat as plain text

            # new empty PDF
            doc = pymupdf.open()
            doc = pymupdf.open(None)
            doc = pymupdf.open("")

        .. note::

            Raster images with a wrong (but supported) file extension **are no problem**. MuPDF will determine the correct image type when file **content** is actually accessed and will process it without complaint.

            See :ref:`supported file types <Supported_File_Types>` for more information.

        The Document class can be also be used as a **context manager**. Exiting the content manager will close the document automatically.

            >>> import pymupdf
            >>> with pymupdf.open(...) as doc:
                    for page in doc: print(f"page {page.number}")
            page 0
            page 1
            page 2
            page 3
            >>> doc.is_closed
            True
            >>>


    .. method:: get_oc(xref)

        * New in v1.18.4

        Return the cross reference number of an :data:`OCG` or :data:`OCMD` attached to an image or form xobject.

        :arg int xref: the :data:`xref` of an image or form xobject. Valid such cross reference numbers are returned by :meth:`Document.get_page_images`, resp. :meth:`Document.get_page_xobjects`. For invalid numbers, an exception is raised.
        :rtype: int
        :returns: the cross reference number of an optional contents object or zero if there is none.

    .. method:: set_oc(xref, oc)

        * New in v1.18.4

        If :data:`xref` represents an image or form xobject, set or remove the cross reference number *oc* of an optional contents object.

        :arg int xref: the :data:`xref` of an image or form xobject [#f5]_. Valid such cross reference numbers are returned by :meth:`Document.get_page_images`, resp. :meth:`Document.get_page_xobjects`. For invalid numbers, an exception is raised.
        :arg int oc: the :data:`xref` number of an :data:`OCG` / :data:`OCMD`. If not zero, an invalid reference raises an exception. If zero, any OC reference is removed.


    .. method:: recalculate_form()

        * New in v2.2

        PDF only: Recalculate the form fields of the document. All form fields containing cross-field calculation code (JavaScript) will be updated by executing their scripts.


    .. method:: get_form_fields(repair=False, verbose=False)

        * New in v2.2

        PDF only: Return all form fields and widgets as a :class:`FormFields` object.

        :arg bool repair: attempt to repair any inconsistencies in the form fields. Default is ``False``. If ``True``, field-widgets and flat fields or |RBGs| will be converted to standard parent-child structures. See the footnotes in the :ref:`FormFields` section for explanations.
        :arg bool verbose: print information about recommended or performed repairs. Default is ``False``.
        :rtype: :class:`FormFields`
        :returns: a ``FormFields`` object.


    .. method:: get_layers()

        * New in v1.18.3

        Show optional layer configurations. There always is a standard one, which is not included in the response.

        >>> for item in doc.get_layers(): print(item)
        {'number': 0, 'name': 'my-config', 'creator': ''}
        >>> # use 'number' as config identifier in add_ocg

    .. method:: add_layer(name, creator=None, on=None)

        * New in v1.18.3

        Add an optional content configuration. Layers serve as a collection of ON / OFF states for optional content groups and allow fast visibility switches between different views on the same document.

        :arg str name: arbitrary name.
        :arg str creator: (optional) creating software.
        :arg sequ on: a sequence of OCG :data:`xref` numbers which should be set to ON when this layer gets activated. All OCGs not listed here will be set to OFF.


    .. method:: switch_layer(config, as_default=False)

        * New in v1.18.3

        Switch to a document view as defined by the optional layer's configuration number. This is temporary, except if established as default.

        :arg int config: config number (the ``"number"`` value of an item) as returned by :meth:`Document.get_layers`.
        :arg bool as_default: make this the default configuration.

        Activates the ON / OFF states of OCGs as defined in the identified layer. If ``as_default=True``, then additionally all layers, including the standard one, are merged and the result is written back to the standard layer, and **all optional layers are deleted**.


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
        use_glyphs: bool = False, \
        use_ocr: bool = True, \
        write_images: bool = False) -> str | list[dict]

        * New in v2.0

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

                Requires that either one of the :doc:`default supported OCR engines <../ocr/index>` is installed or `ocr_function` specifies a callable OCR function. Otherwise, an exception will be raised.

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

        :arg float,list margins: |PyMuPDFLayoutMode_Ignored| a float or a sequence of 2 or 4 floats specifying page borders. Only objects inside the margins will be considered for output.

            * `margin=f` yields `(f, f, f, f)` for `(left, top, right, bottom)`.
            * `(top, bottom)` yields  `(0, top, 0, bottom)`.
            * To always read full pages **(default)**, use `margins=0`.

        :arg int ocr_dpi: |PyMuPDFLayoutMode_Valid| specify the desired image resolution in dots per inch for applying OCR to the intermediate image of the page. Default value is 150. Only relevant if the page has been determined to profit from OCR (no or few text, most of the page covered by images or character-like vectors, etc.). Larger values do not usually increase the OCR precision. There also is a risk of over-sharpening the image which may decrease OCR precision. So the default value should probably be sufficiently high - in many cases you should see satisfactory results already with values of 150 or 200. Be aware that processing time and memory requirements grow quadratically with this value (an O(ocr_dpi²) impact).

        :arg callable ocr_function: |PyMuPDFLayoutMode_Valid| if you want to provide your own :ref:`OCR function <ocr_custom_adaptor>`, specify it here. If omitted (`None`), one of the available built-in OCR engines will be used.

        :arg str ocr_language: |PyMuPDFLayoutMode_Valid| specify the language to be used by the Tesseract OCR engine. Default is "eng" (English). Make sure that the respective language data files are installed. Remember to use correct Tesseract language codes. Multiple languages can be specified by concatenating the respective codes with a plus sign "+", for example "eng+deu" for English and German. If RapidOCR is used for text recognition, the codes of some languages select a RapidOCR recognition model, see :ref:`OCR Language Support <ocr_language_support>`. *(new in v2.2)*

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
                    "class": str,              # one of "text", "picture", "table", etc. See: https://pymupdf.readthedocs.io/en/latest/classes/document.html#pymupdf-boxclasses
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

        :arg bool use_glyphs: |PyMuPDFLayoutMode_Ignored| (New in v.0.0.19) Default is `False`. A value of `True` will use the glyph number of the characters instead of the character itself if the font does not store the Unicode value.

        :arg bool use_ocr: |PyMuPDFLayoutMode_Valid| use :ref:`OCR capability <ocr-index>` to help analyse the page. This will OCR pages as determined by the default criteria.

        :arg bool write_images: when encountering images or vector graphics, images will be created from the respective page area and stored in the specified folder. |Markdown| references will be generated pointing to these images. Any text contained in these areas will not be included in the text output (but appear as part of the images). Therefore, if for instance your document has text written on full page images, make sure to set this parameter to `False`.

            If using :ref:`PyMuPDF Layout <pymupdf-layout>`, boundary boxes that are classified as "picture" by the layout module will be treated as images - independent from the mixture of text, images or vector graphics they may be covering. If `force_text=True` is used, text will still be extracted from these areas and included in the output  after the respective image reference.

        :returns: str | list[dict] - Either a string of the combined text of all selected document pages, or a list of dictionaries if `page_chunks=True`.

        .. note::

            See :doc:`../grounding` for real examples using ``to_markdown`` and further details on how to ground information within a document.


    .. method:: to_chunks(**kwargs) -> ChunkedDocument

        * New in v2.0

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

            See :doc:`../grounding` for real examples using ``to_chunks`` and further details on how to ground information within a document.


    .. method:: to_json(**kwargs) -> str

        * New in v2.0

        Parses the document and the specified pages and converts the result into a :ref:`JSON formatted string <json_output_structure>`.

        Each parsed page has width, height and boxes; each box has x0, y0, x1, y1 in points from the top-left corner of the unrotated page, and a boxclass.

        Unlike :meth:`to_markdown`, :meth:`to_json` box coordinates are unrounded floats for greater precision.

        :arg bool use_ocr: |PyMuPDFLayoutMode_Valid| use :ref:`OCR capability <pymupdf_layout_ocr_support>` to help analyse the page.

        :arg str ocr_language: |PyMuPDFLayoutMode_Valid| specify the language to be used by the Tesseract OCR engine. Default is "eng" (English). Make sure that the respective language data files are installed. Remember to use correct Tesseract language codes. Multiple languages can be specified by concatenating the respective codes with a plus sign "+", for example "eng+deu" for English and German. If RapidOCR is used for text recognition, the codes of some languages select a RapidOCR recognition model, see :ref:`OCR Language Support <ocr_language_support>`. *(new in v2.2)*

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

        .. _json_output_structure:

        :rtype: str - A JSON string representing the structured output of the document. See :doc:`../json-schema` for the full JSON output structure and further details on each field.

        .. note::

            See :doc:`../grounding` for real examples using ``to_json`` and further details on how to ground information within a document.

    .. method:: to_text(**kwargs) -> str

        * New in v2.0

        Reads the pages of the file and outputs the text of its pages in plain text (|TXT|) format.

        :arg Document,str doc: the file, to be specified either as a file path string, or as a |PyMuPDF| :class:`Document` (created via `pymupdf.open`). In order to use `pathlib.Path` specifications, Python file-like objects, documents in memory etc. you **must** use a |PyMuPDF| :class:`Document`.

        :arg bool use_ocr: |PyMuPDFLayoutMode_Valid| use :ref:`OCR capability <pymupdf_layout_ocr_support>` to help analyse the page.

        :arg str ocr_language: |PyMuPDFLayoutMode_Valid| specify the language to be used by the Tesseract OCR engine. Default is "eng" (English). Make sure that the respective language data files are installed. Remember to use correct Tesseract language codes. Multiple languages can be specified by concatenating the respective codes with a plus sign "+", for example "eng+deu" for English and German. If RapidOCR is used for text recognition, the codes of some languages select a RapidOCR recognition model, see :ref:`OCR Language Support <ocr_language_support>`. *(new in v2.2)*

        :arg int ocr_dpi: |PyMuPDFLayoutMode_Valid| specify the desired image resolution in dots per inch for applying OCR to the intermediate image of the page. Default value is 150. Only relevant if the page has been determined to profit from OCR (no or few text, most of the page covered by images or character-like vectors, etc.). Large values may increase the OCR precision but increase memory requirements and processing time. There also is a risk of over-sharpening the image which may decrease OCR precision. So the default value should probably be sufficiently high.

        :arg bool header: boolean to switch on/off page header content. This parameter controls whether to include or omit the header content from all the document pages. Useful if the document has repetitive header content which doesn't add any value to the overall extraction data. Default is `True` meaning that header content will be written.

        :arg bool footer: boolean to switch on/off page footer content. This parameter controls whether to include or omit the footer content from all the document pages. Useful if the document has repetitive footer content which doesn't add any value to the overall extraction data. Default is `True` meaning that footer content will be written.

        :arg bool ignore_code: if `True` then mono-spaced text lines do not receive special formatting. No blocks will be written and text lines will be written continuously.

        :arg list pages: optional, the pages to consider for output (caution: specify 0-based page numbers). If omitted (`None`) all pages are processed. Any Python sequence with integer items is accepted. The sequence is sorted and processed to only contain unique items.

        :arg bool force_text: generate text output also when overlapping images / graphics. This text then appears after the respective image reference. Images (i.e. "picture" areas) however will not be written to the text output but appear as a text line in the output like `==> picture [width x height] <==`.

        :arg bool show_progress: Default is `False`. A value of `True` displays a progress bar as pages are being converted. Package `tqdm <https://pypi.org/project/tqdm/>`_ is used if installed, otherwise the built-in text based progress bar is used.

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


    .. method:: add_ocg(name, config=-1, on=True, intent="View", usage="Artwork")

        * New in v1.18.3

        Add an optional content group. An OCG is the most important unit of information to determine object visibility. For a PDF, in order to be regarded as having optional content, at least one OCG must exist.

        :arg str name: arbitrary name. Will show up in supporting PDF viewers.
        :arg int config: layer configuration number. Default -1 is the standard configuration.
        :arg bool on: standard visibility status for objects pointing to this OCG.
        :arg str,list intent: a string or list of strings declaring the visibility intents. There are two PDF standard values to choose from: "View" and "Design". Default is "View". Correct **spelling is important**.
        :arg str usage: another influencer for OCG visibility. This will become part of the OCG's `/Usage` key. There are two PDF standard values to choose from: "Artwork" and "Technical". Default is "Artwork". Please only change when required.

        :returns: :data:`xref` of the created OCG. Use as entry for `oc` parameter in supporting objects.

        .. note:: Multiple OCGs with identical parameters may be created. This will not cause problems. Garbage option 3 of :meth:`Document.save` will get rid of any duplicates.


    .. method:: set_ocmd(xref=0, ocgs=None, policy="AnyOn", ve=None)

        * New in v1.18.4

        Create or update an :data:`OCMD`, **Optional Content Membership Dictionary.**

        :arg int xref: :data:`xref` of the OCMD to be updated, or 0 for a new OCMD.
        :arg list ocgs: a sequence of :data:`xref` numbers of existing :data:`OCG` PDF objects.
        :arg str policy: one of "AnyOn" (default), "AnyOff", "AllOn", "AllOff" (mixed or lower case).
        :arg list ve: a "visibility expression". This is a list of arbitrarily nested other lists -- see explanation below. Use as an alternative to the combination *ocgs* / *policy* if you need to formulate more complex conditions.
        :rtype: int
        :returns: :data:`xref` of the OCMD. Use as `oc=xref` parameter in supporting objects, and respectively in :meth:`Document.set_oc` or :meth:`Annot.set_oc`.

        .. note::

            Like an OCG, an OCMD has a visibility state ON or OFF, and it can be used like an OCG. In contrast to an OCG, the OCMD state is determined by evaluating the state of one or more OCGs via special forms of **boolean expressions.** If the expression evaluates to true, the OCMD state is ON and OFF for false.

            There are two ways to formulate OCMD visibility:

            1. Use the combination of *ocgs* and *policy*: The *policy* value is interpreted as follows:

               - AnyOn -- (default) true if at least one OCG is ON.
               - AnyOff -- true if at least one OCG is OFF.
               - AllOn -- true if all OCGs are ON.
               - AllOff -- true if all OCGs are OFF.

               Suppose you want two PDF objects be displayed exactly one at a time (if one is ON, then the other one must be OFF):

               Solution: use an **OCG** for object 1 and an **OCMD** for object 2. Create the OCMD via `set_ocmd(ocgs=[xref], policy="AllOff")`, with the :data:`xref` of the OCG.

            2. Use the **visibility expression** *ve*: This is a list of two or more items. The **first item** is a logical keyword: one of the strings **"and"**, **"or"**, or **"not"**. The **second** and all subsequent items must either be an integer or another list. An integer must be the :data:`xref` number of an OCG. A list must again have at least two items starting with one of the boolean keywords. This syntax is a bit awkward, but quite powerful:

               - Each list must start with a logical keyword.
               - If the keyword is a **"not"**, then the list must have exactly two items. If it is **"and"** or **"or"**, any number of other items may follow.
               - Items following the logical keyword may be either integers or again a list. An *integer* must be the xref of an OCG. A *list* must conform to the previous rules.

               **Examples:**

               - `set_ocmd(ve=["or", 4, ["not", 5], ["and", 6, 7]])`. This delivers ON if the following is true: **"4 is ON, or 5 is OFF, or 6 and 7 are both ON"**.
               - `set_ocmd(ve=["not", xref])`. This has the same effect as the OCMD example created under 1.

               For more details and examples see page 224 of :ref:`AdobeManual`. Also do have a look at example scripts `here <https://github.com/pymupdf/PyMuPDF-Utilities/tree/master/optional-content>`_.

               Visibility expressions, `/VE`, are part of PDF specification version 1.6. So not all PDF viewers / readers may already support this feature and hence will react in some standard way for those cases.


    .. method:: get_ocmd(xref)

        * New in v1.18.4

        Retrieve the definition of an :data:`OCMD`.

        :arg int xref: the :data:`xref` of the OCMD.
        :rtype: dict
        :returns: a dictionary with the keys :data:`xref`, *ocgs*, *policy* and *ve*.


    .. method:: get_layer(config=-1)

        * New in v1.18.3

        List of optional content groups by status in the specified configuration. This is a dictionary with lists of cross reference numbers for OCGs that occur in the arrays `/ON`, `/OFF` or in some radio button group (`/RBGroups`).

        :arg int config: the configuration layer (default is the standard config layer).

        >>> pprint(doc.get_layer())
        {'off': [8, 9, 10], 'on': [5, 6, 7], 'rbgroups': [[7, 10]]}
        >>>

    .. method:: set_layer(config, *, on=None, off=None, basestate=None, rbgroups=None, locked=None)

        * New in v1.18.3

        * Changed in v1.22.5: Support list of *locked* OCGs.

        Mass status changes of optional content groups. **Permanently** sets the status of OCGs.

        :arg int config: desired configuration layer, choose -1 for the default one.
        :arg list on: list of :data:`xref` of OCGs to set ON. Replaces previous values. An empty list will cause no OCG being set to ON anymore. Should be specified if `basestate="ON"` is used.
        :arg list off: list of :data:`xref` of OCGs to set OFF. Replaces previous values. An empty list will cause no OCG being set to OFF anymore. Should be specified if `basestate="OFF"` is used.
        :arg str basestate: state of OCGs that are not mentioned in *on* or *off*. Possible values are "ON", "OFF" or "Unchanged". Upper / lower case possible.
        :arg list rbgroups: a list of lists. Replaces previous values. Each sublist should contain two or more OCG xrefs. OCGs in the same sublist are handled like buttons in a radio button group: setting one to ON automatically sets all other group members to OFF.
        :arg list locked: a list of OCG xref number that cannot be changed by the user interface.

        Values `None` will not change the corresponding PDF array.

        >>> doc.set_layer(-1, basestate="OFF")  # only changes the base state
        >>> pprint(doc.get_layer())
        {'basestate': 'OFF', 'off': [8, 9, 10], 'on': [5, 6, 7], 'rbgroups': [[7, 10]]}


    .. method:: get_ocgs()

        * New in v1.18.3

        Details of all optional content groups. This is a dictionary of dictionaries like this (key is the OCG's :data:`xref`):

        >>> pprint(doc.get_ocgs())
        {13: {'on': True,
                'intent': ['View', 'Design'],
                'name': 'Circle',
                'usage': 'Artwork'},
        14: {'on': True,
                'intent': ['View', 'Design'],
                'name': 'Square',
                'usage': 'Artwork'},
        15: {'on': False, 'intent': ['View'], 'name': 'Square', 'usage': 'Artwork'}}
        >>>

    .. method:: layer_ui_configs()

        * New in v1.18.3

        Show the visibility status of optional content that is modifiable by the user interface of supporting PDF viewers.

            * Only reports items contained in the currently selected layer configuration.

            * The meaning of the dictionary keys is as follows:

                - *depth:* item's nesting level in the `/Order` array
                - *locked:* true if cannot be changed via user interfaces
                - *number:* running sequence number
                - *on:* item state
                - *text:* text string or name field of the originating OCG
                - *type:* one of "label" (set by a text string), "checkbox" (set by a single OCG) or "radiobox" (set by a set of connected OCGs)

    .. method:: set_layer_ui_config(number, action=0)

        * New in v1.18.3

        Modify OC visibility status of content groups. This is analog to what supporting PDF viewers would offer.

        Please note that visibility is **not** a property stored with the OCG. It is not even information necessarily present in the PDF document at all. Instead, the current visibility is **temporarily** set using the user interface of some supporting PDF consumer software. The same type of functionality is offered by this method.

        To make **permanent** changes, use :meth:`Document.set_layer`.

        :arg int,str number: either the sequence number of the item in list :meth:`Document.layer_ui_configs` or the "text" of one of these items.
        :arg int action: `PDF_OC_ON` = set on (default), `PDF_OC_TOGGLE` = toggle on/off, `PDF_OC_OFF` = set off.


    .. method:: authenticate(password)

        Decrypts the document with the string *password*. If successful, document data can be accessed. For PDF documents, the "owner" and the "user" have different privileges, and hence different passwords may exist for these authorization levels. The method will automatically establish the appropriate (owner or user) access rights for the provided password.

        :arg str password: owner or user password.

        :rtype: int
        :returns: a positive value if successful, zero otherwise (the string does not match either password). If positive, the indicator :attr:`Document.is_encrypted` is set to ``False``. **Positive** return codes carry the following information detail:

        * 1 => authenticated, but the PDF has neither owner nor user passwords.
          `needs_pass` will be False, and authentication was not required.
        * 2 => authenticated with the **user** password.
        * 4 => authenticated with the **owner** password.
        * 6 => authenticated and both passwords are equal -- probably a rare situation.

        .. note::

            The document may be protected by an owner, but **not** by a user password.
            
            Detect this situation via `doc.authenticate("") == 2`.
            
            This allows opening and reading the document without authentication but,
            depending on the :attr:`Document.permissions` value, other actions may be prohibited.
            
            However PyMuPDF (like MuPDF) in this case **ignores those restrictions**.
            So, -- in contrast to any PDF viewers
            -- you can for example extract text and add or modify content,
            even if the respective user password permission flags
            `PDF_PERM_COPY`, `PDF_PERM_MODIFY`, `PDF_PERM_ANNOTATE`,
            etc. are set off!
            
            It is your responsibility building a legally compliant application where applicable.   

    .. method:: get_page_numbers(label, only_one=False)

        * New in v 1.18.6

        PDF only: Return a list of page numbers that have the specified label -- note that labels may not be unique in a PDF. This implies a sequential search through **all page numbers** to compare their labels.

        .. note:: Implementation detail -- pages are **not loaded** for this purpose.

        :arg str label: the label to look for, e.g. "vii" (Roman number 7).
        :arg bool only_one: stop after first hit. Useful e.g. if labelling is known to be unique, or there are many pages, etc. The default will check every page number.
        :rtype: list
        :returns: list of page numbers that have this label. Empty if none found, no labels defined, etc.


    .. method:: get_page_labels()

        * New in v1.18.7

        PDF only: Extract the list of page label definitions. Typically used for modifications before feeding it into :meth:`Document.set_page_labels`.

        :returns: a list of dictionaries as defined in :meth:`Document.set_page_labels`.

    .. method:: set_page_labels(labels)

        * New in v1.18.6

        PDF only: Add or update the page label definitions of the PDF.

        :arg list labels: a list of dictionaries. Each dictionary defines a label building rule and a 0-based "start" page number. That start page is the first for which the label definition is valid. Each dictionary has up to 4 items and looks like `{'startpage': int, 'prefix': str, 'style': str, 'firstpagenum': int}` and has the following items.

            - `startpage`: (int) the first page number (0-based) to apply the label rule. This key **must be present**. The rule is applied to all subsequent pages until either end of document or superseded by the rule with the next larger page number.
            - `prefix`: (str) an arbitrary string to start the label with, e.g. "A-". Default is "".
            - `style`: (str) the numbering style. Available are "D" (decimal), "r"/"R" (Roman numbers, lower / upper case), and "a"/"A" (lower / upper case alphabetical numbering: "a" through "z", then "aa" through "zz", etc.). Default is "". If "", no numbering will take place and the pages in that range will receive the same label consisting of the `prefix` value. If prefix is also omitted, then the label will be "".
            - `firstpagenum`: (int) start numbering with this value. Default is 1, smaller values are ignored.

        For example::

            [{'startpage': 6, 'prefix': 'A-', 'style': 'D', 'firstpagenum': 10},
            {'startpage': 10, 'prefix': '', 'style': 'D', 'firstpagenum': 1}]

        will generate the labels "A-10", "A-11", "A-12", "A-13", "1", "2", "3", ... for pages 6, 7 and so on until end of document. Pages 0 through 5 will have the label "".


    .. method:: make_bookmark(loc)

        * New in v.1.17.3

        Return a page pointer in a reflowable document. After re-layouting the document, the result of this method can be used to find the new location of the page.

        .. note:: Do not confuse with items of a table of contents, TOC.

        :arg list,tuple loc: page location. Must be a valid *(chapter, pno)*.

        :rtype: pointer
        :returns: a long integer in pointer format. To be used for finding the new location of the page after re-layouting the document. Do not touch or re-assign.


    .. method:: find_bookmark(bm)

        * New in v.1.17.3

        Return the new page location after re-layouting the document.

        :arg pointer bm: created by :meth:`Document.make_bookmark`.

        :rtype: tuple
        :returns: the new (chapter, pno) of the page.


    .. method:: chapter_page_count(chapter)

        * New in v.1.17.0

        Return the number of pages of a chapter.

        :arg int chapter: the 0-based chapter number.

        :rtype: int
        :returns: number of pages in chapter. Relevant only for document types with chapter support (EPUB currently).


    .. method:: next_location(page_id)

        * New in v.1.17.0

        Return the location of the following page.

        :arg tuple page_id: the current page id. This must be a tuple *(chapter, pno)* identifying an existing page.

        :returns: The tuple of the following page, i.e. either *(chapter, pno + 1)* or *(chapter + 1, 0)*, **or** the empty tuple *()* if the argument was the last page. Relevant only for document types with chapter support (EPUB currently).


    .. method:: prev_location(page_id)

        * New in v.1.17.0

        Return the locator of the preceding page.

        :arg tuple page_id: the current page id. This must be a tuple *(chapter, pno)* identifying an existing page.

        :returns: The tuple of the preceding page, i.e. either *(chapter, pno - 1)* or the last page of the preceding chapter, **or** the empty tuple *()* if the argument was the first page. Relevant only for document types with chapter support (EPUB currently).


    .. method:: load_page(page_id)

        * Changed in v1.17.0: For document types supporting a so-called "chapter structure" (like EPUB), pages can also be loaded via the combination of chapter number and relative page number, instead of the absolute page number. This should **significantly speed up access** for large documents.

        Create a :ref:`Page` object for further processing (like rendering, text searching, etc.).

        :arg int,tuple page_id: *(Changed in v1.17.0)*

            Either a 0-based page number, or a tuple *(chapter, pno)*. For an **integer**, any `-∞ < page_id < page_count` is acceptable. While page_id is negative, :attr:`page_count` will be added to it. For example: to load the last page, you can use *doc.load_page(-1)*. After this you have page.number = doc.page_count - 1.

            For a tuple, *chapter* must be in range :attr:`Document.chapter_count`, and *pno* must be in range :meth:`Document.chapter_page_count` of that chapter. Both values are 0-based. Using this notation, :attr:`Page.number` will equal the given tuple. Relevant only for document types with chapter support (EPUB currently).

        :rtype: :ref:`Page`

    .. note::

        Documents also follow the Python sequence protocol with page numbers as indices: *doc.load_page(n) == doc[n]*.

        For **absolute page numbers** only, expressions like *"for page in doc: ..."* and *"for page in reversed(doc): ..."* will successively yield the document's pages. Refer to :meth:`Document.pages` which allows processing pages as with slicing.

        You can also use index notation with the new chapter-based page identification: use *page = doc[(5, 2)]* to load the third page of the sixth chapter.

        To maintain a consistent API, for document types not supporting a chapter structure (like PDFs), :attr:`Document.chapter_count` is 1, and pages can also be loaded via tuples *(0, pno)*. See this [#f3]_ footnote for comments on performance improvements.


    .. method:: rewrite_images(dpi_threshold=None, dpi_target=0, quality=0, lossy=True, lossless=True, bitonal=True, color=True, gray=True, set_to_gray=False, options=None)

        * New in v1.26.1

        PDF only: Walk through all images and rewrite them according to the specified parameters. This is useful for reducing file size, changing image formats, or converting color spaces.

        The typical usage is extra compression of images for significantly reducing the file size of the PDF. When setting quality and the dpi parameters to positive values and accepting defaults for the rest, the following will happen:

        * Lossy and lossless images will be rewritten as JPEG images (FZ_RECOMPRESS_JPEG) as far as technically possible.

        * Bitonal (monochrome) images will be rewritten in FAX format (FZ_RECOMPRESS_FAX).

        * Subsampling method is **FZ_SUBSAMPLE_AVERAGE** (see below).

        :arg int dpi_target: target DPI value for the resampled images. Ignored if `dpi_threshold` is `None`, otherwise must be less than `dpi_threshold` and positive.

        :arg int dpi_threshold: If None (the default) no resampling takes place. Otherwise images with a DPI value larger than this will be resampled to `dpi_target` (which must be less than `dpi_threshold`).

        :arg int quality: desired target JPEG quality, a value between 0 and 100. 0 means no quality change, 100 means best quality.

        :arg bool lossy: include lossy image types (e.g. JPEG).

        :arg bool lossless: include lossless image types (e.g. PNG).

        :arg bool bitonal: include black-and-white images (e.g. FAX).

        :arg bool color: include colored images.

        :arg bool gray: include grayscale images.

        :arg bool set_to_gray: if True, the PDF will be converted to grayscale by executing :meth:`Document.recolor` before all image processing. Please note that this will also change text and vector graphics to grayscale -- not just the images.

        :arg dict options: This parameter is intended for expert users. Except ``set_to_gray``, all other parameters are ignored. It must be an object prepared in the following way: ``options = pymupdf.mupdf.PdfImageRewriterOptions()``. Then attributes of this object can be set to achieve fine-grained control. Following are the adjustable attributes of the ``options`` object and their default (do nothing) values.

        ::

            options.bitonal_image_recompress_method = FZ_RECOMPRESS_NEVER
            options.bitonal_image_recompress_quality = None
            options.bitonal_image_subsample_method = FZ_SUBSAMPLE_AVERAGE
            options.bitonal_image_subsample_threshold = 0
            options.bitonal_image_subsample_to = 0
            options.color_lossless_image_recompress_method = FZ_RECOMPRESS_NEVER
            options.color_lossless_image_recompress_quality = None
            options.color_lossless_image_subsample_method = FZ_SUBSAMPLE_AVERAGE
            options.color_lossless_image_subsample_threshold = 0
            options.color_lossless_image_subsample_to = 0
            options.color_lossy_image_recompress_method = FZ_RECOMPRESS_NEVER
            options.color_lossy_image_recompress_quality = None
            options.color_lossy_image_subsample_method = FZ_SUBSAMPLE_AVERAGE
            options.color_lossy_image_subsample_threshold = 0
            options.color_lossy_image_subsample_to = 0
            options.gray_lossless_image_recompress_method = FZ_RECOMPRESS_NEVER
            options.gray_lossless_image_recompress_quality = None
            options.gray_lossless_image_subsample_method = FZ_SUBSAMPLE_AVERAGE
            options.gray_lossless_image_subsample_threshold = 0
            options.gray_lossless_image_subsample_to = 0
            options.gray_lossy_image_recompress_method = FZ_RECOMPRESS_NEVER
            options.gray_lossy_image_recompress_quality = None
            options.gray_lossy_image_subsample_method = FZ_SUBSAMPLE_AVERAGE
            options.gray_lossy_image_subsample_threshold = 0
            options.gray_lossy_image_subsample_to = 0

        The ``*_recompress_method`` attributes may be one of the values **FZ_RECOMPRESS_NEVER (0), FZ_RECOMPRESS_SAME (1), FZ_RECOMPRESS_LOSSLESS (2), FZ_RECOMPRESS_JPEG (3), FZ_RECOMPRESS_J2K (4), FZ_RECOMPRESS_FAX (5)**. Value FZ_RECOMPRESS_NEVER will skip this image type altogether and FZ_RECOMPRESS_SAME will not change the type. The other values will execute type conversions (as far as technically possible).

        The ``*_quality`` values are strings of integers from "0" to "100" or ``None``.

        The ``*_subsample_method`` attributes are either **FZ_SUBSAMPLE_AVERAGE (0)** or **FZ_SUBSAMPLE_BICUBIC (1)** and refer to how a pixel value is derived from its neighboring pixels during subsampling. For some background see `this Wikipedia article about bicubic interpolation <https://en.wikipedia.org/wiki/Bicubic_interpolation>`_.

        Attributes ``*_subsample_threshold`` excludes images from subsampling which have a lower DPI. Participating images will be subsampled to the DPI values given by the ``*_subsample_to`` values. Values of 0 mean that no subsampling will take place.

        The ``*_subsample_threshold`` values should be chosen notably larger than the ``*_subsample_to`` values to ensure that there are enough size savings. After all, every subsampling inevitably incurs quality losses.

        An example for a good choice is ``threshold=100`` and ``to=72``.


    .. method:: recolor(components=1)

        * New in v1.26.0

        PDF only: Change the color component counts for all object types text, images and vector graphics for all pages.

        :arg int components: desired color space indicated by the number of color components: 1 = DeviceGRAY, 3 = DeviceRGB, 4 = DeviceCMYK.

        The typical use case is 1 (DeviceGRAY) which converts the PDF to grayscale.


    .. method:: reload_page(page)

        * New in v1.16.10

        PDF only: Provide a new copy of a page after finishing and updating all pending changes.

        :arg page: page object.
        :type page: :ref:`Page`

        :rtype: :ref:`Page`

        :returns: a new copy of the same page. All pending updates (e.g. to annotations or widgets) will be finalized and a fresh copy of the page will be loaded.

        .. note:: In a typical use case, a page :ref:`Pixmap` should be taken after annotations / widgets have been added or changed. To force all those changes being reflected in the page structure, this method re-instates a fresh copy while keeping the object hierarchy "document -> page -> annotations/widgets" intact.


    .. method:: resolve_names()

        PDF only: Convert destination names into a Python dict.

        :returns:
            A dictionary with the following layout:

            * *key*: (str) the name.
            * *value*: (dict) with the following layout:
                * "page":  target page number (0-based). If no page number found -1.
                * "to": (x, y) target point on page. Currently in PDF coordinates,
                  i.e. point (0,0) is the bottom-left of the page.
                * "zoom": (float) the zoom factor.
                * "dest": (str) only present if the target location on the page has
                  not been provided as "/XYZ" or if no page number was found.

            Examples::

                {
                    '__bookmark_1': {'page': 0, 'to': (0.0, 541.0), 'zoom': 0.0},
                    '__bookmark_2': {'page': 0, 'to': (0.0, 481.45), 'zoom': 0.0},
                }

            or::

                {
                    '21154a7c20684ceb91f9c9adc3b677c40': {'page': -1, 'dest': '/XYZ 15.75 1486 0'},
                    ...
                }

        All names found in the catalog under keys "/Dests" and "/Names/Dests" are
        included.

        * New in v1.23.6


    .. method:: page_cropbox(pno)

        * New in v1.17.7

        PDF only: Return the unrotated page rectangle -- **without loading the page** (via :meth:`Document.load_page`). This is meant for internal purpose requiring best possible performance.

        :arg int pno: 0-based page number.

        :returns: :ref:`Rect` of the page like :meth:`Page.rect`, but ignoring any rotation.

    .. method:: page_xref(pno)

        * New in v1.17.7

        PDF only: Return the :data:`xref` of the page -- **without loading the page** (via :meth:`Document.load_page`). This is meant for internal purpose requiring best possible performance.

        :arg int pno: 0-based page number.

        :returns: :data:`xref` of the page like :attr:`Page.xref`.

    .. method:: pages(start=None, [stop=None, [step=None]])

        * New in v1.16.4

        A generator for a range of pages. Parameters have the same meaning as in the built-in function *range()*. Intended for expressions of the form *"for page in doc.pages(start, stop, step): ..."*.

        :arg int start: start iteration with this page number. Default is zero, allowed values are `-∞ < start < page_count`. While this is negative, :attr:`page_count` is added **before** starting the iteration.
        :arg int stop: stop iteration at this page number. Default is :attr:`page_count`, possible are `-∞ < stop <= page_count`. Larger values are **silently replaced** by the default. Negative values will cyclically emit the pages in reversed order. As with the built-in *range()*, this is the first page **not** returned.
        :arg int step: stepping value. Defaults are 1 if start < stop and -1 if start > stop. Zero is not allowed.

        :returns: a generator iterator over the document's pages. Some examples:

            * "doc.pages()" emits all pages.
            * "doc.pages(4, 9, 2)" emits pages 4, 6, 8.
            * "doc.pages(0, None, 2)" emits all pages with even numbers.
            * "doc.pages(-2)" emits the last two pages.
            * "doc.pages(-1, -1)" emits all pages in reversed order.
            * "doc.pages(-1, -10)" always emits 10 pages in reversed order, starting with the last page -- **repeatedly** if the document has less than 10 pages. So for a 4-page document the following page numbers are emitted: 3, 2, 1, 0, 3, 2, 1, 0, 3, 2, 1, 0, 3.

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

    .. method:: get_toc(simple=True)

        Creates a table of contents (TOC) out of the document's outline chain.

        :arg bool simple: Indicates whether a simple or a detailed TOC is required. If ``False``, each item of the list also contains a dictionary with :ref:`linkDest` details for each outline entry.

        :rtype: list

        :returns: a list of lists. Each entry has the form *[lvl, title, page, dest]*. Its entries have the following meanings:

        * *lvl* -- hierarchy level (positive *int*). The first entry is always 1. Entries in a row are either **equal**, **increase** by 1, or **decrease** by any number.
        * *title* -- title (*str*)
        * *page* -- 1-based source page number (*int*). `-1` if no destination or outside document.
        * *dest* -- (*dict*) included only if *simple=False*. Contains details of the TOC item as follows:

            - kind: destination kind, see :ref:`linkDest Kinds`.
            - file: filename if kind is :data:`LINK_GOTOR` or :data:`LINK_LAUNCH`.
            - page: target page, 0-based, :data:`LINK_GOTOR` or :data:`LINK_GOTO` only.
            - to: position on target page (:ref:`Point`).
            - zoom: (float) zoom factor on target page.
            - xref: :data:`xref` of the item (0 if no PDF).
            - color: item color in PDF RGB format `(red, green, blue)`, or omitted (always omitted if no PDF).
            - bold: true if bold item text or omitted. PDF only.
            - italic: true if italic item text, or omitted. PDF only.
            - collapse: true if sub-items are folded, or omitted. PDF only.
            - nameddest: target name if kind=4. PDF only. (New in 1.23.7.)


    .. method:: xref_get_keys(xref)

        * New in v1.18.7

        PDF only: Return the PDF dictionary keys of the :data:`dictionary` object provided by its xref number.

        :arg int xref: the :data:`xref`. *(Changed in v1.18.10)* Use `-1` to access the special dictionary "PDF trailer".

        :rtype: list

        :returns: a list of dictionary keys present in object :data:`xref`. Examples:

        >>> from pprint import pprint
        >>> import pymupdf
        >>> doc=pymupdf.open("pymupdf.pdf")
        >>> xref = doc.page_xref(0)  # xref of page 0
        >>> pprint(doc.xref_get_keys(xref))  # primary level keys of a page
        ['Type', 'Contents', 'Resources', 'MediaBox', 'Parent']
        >>> pprint(doc.xref_get_keys(-1))  # primary level keys of the trailer
        ['Type', 'Index', 'Size', 'W', 'Root', 'Info', 'ID', 'Length', 'Filter']
        >>>


    .. method:: xref_get_key(xref, key)

        * New in v1.18.7

        PDF only: Return type and value of a PDF dictionary key of a :data:`dictionary` object given by its xref.

        :arg int xref: the :data:`xref`. *Changed in v1.18.10:* Use `-1` to access the special dictionary "PDF trailer".

        :arg str key: the desired PDF key. Must **exactly** match (case-sensitive) one of the keys contained in :meth:`Document.xref_get_keys`.

        :rtype: tuple

        :returns: A tuple (type, value) of strings, where type is one of "xref", "array", "dict", "int", "float", "null", "bool", "name", "string" or "unknown" (should not occur). Independent of "type", the value of the key is **always** formatted as a string -- see the following example -- and (almost always) a faithful reflection of what is stored in the PDF. In most cases, the format of the value string also gives a clue about the key type:

        * A "name" always starts with a "/" slash.
        * An "xref" always ends with " 0 R".
        * An "array" is always enclosed in "[...]" brackets.
        * A "dict" is always enclosed in "<<...>>" brackets.
        * A "bool", resp. "null" always equal either "true", "false", resp. "null".
        * "float" and "int" are represented by their string format -- and are thus not always distinguishable.
        * A "string" is converted to UTF-8 and may therefore deviate from what is stored in the PDF. For example, the PDF key "Author" may have a value of "<FEFF004A006F0072006A00200058002E0020004D0063004B00690065>" in the file, but the method will return `('string', 'Jorj X. McKie')`.

        >>> for key in doc.xref_get_keys(xref):
                print(key, "=" , doc.xref_get_key(xref, key))
        Type = ('name', '/Page')
        Contents = ('xref', '1297 0 R')
        Resources = ('xref', '1296 0 R')
        MediaBox = ('array', '[0 0 612 792]')
        Parent = ('xref', '1301 0 R')
        >>> #
        >>> # Now same thing for the PDF trailer.
        >>> # It has no xref, so -1 must be used instead.
        >>> #
        >>> for key in doc.xref_get_keys(-1):
                print(key, "=", doc.xref_get_key(-1, key))
        Type = ('name', '/XRef')
        Index = ('array', '[0 8802]')
        Size = ('int', '8802')
        W = ('array', '[1 3 1]')
        Root = ('xref', '8799 0 R')
        Info = ('xref', '8800 0 R')
        ID = ('array', '[<DC9D56A6277EFFD82084E64F9441E18C><DC9D56A6277EFFD82084E64F9441E18C>]')
        Length = ('int', '21111')
        Filter = ('name', '/FlateDecode')
        >>>


    .. method:: xref_set_key(xref, key, value)

        * New in v1.18.7, changed in v 1.18.13
        * Changed in v1.19.4: remove a key "physically" if set to "null".

        PDF only: Set (add, update, delete) the value of a PDF key for the :data:`dictionary` object given by its xref.

        .. caution:: This is an expert function: if you do not know what you are doing, there is a high risk to render (parts of) the PDF unusable. Please do consult :ref:`AdobeManual` about object specification formats (page 18) and the structure of special dictionary types like page objects.

        :arg int xref: the :data:`xref`. *Changed in v1.18.13:* To update the PDF trailer, specify -1.
        :arg str key: the desired PDF key (without leading "/"). Must not be empty. Any valid PDF key -- whether already present in the object (which will be overwritten) -- or new. It is possible to use PDF path notation like `"Resources/ExtGState"` -- which sets the value for key `"/ExtGState"` as a sub-object of `"/Resources"`.
        :arg str value: the value for the key. It must be a non-empty string and, depending on the desired PDF object type, the following rules must be observed. There is some syntax checking, but **no type checking** and no checking if it makes sense PDF-wise, i.e. **no semantics checking**. Upper / lower case is important!

        **Setting values for different PDF object types:**

        * **xref** -- must be provided as `"nnn 0 R"` with a valid :data:`xref` number nnn of the PDF. The suffix "`0 R`" is required to be recognizable as an xref by PDF applications.
        * **array** -- a string like `"[a b c d e f]"`. The brackets are required. Array items must be separated by at least one space (not commas like in Python). An empty array `"[]"` is possible and *equivalent* to removing the key. Array items may be any PDF objects, like dictionaries, xrefs, other arrays, etc. Like in Python, array items may be of different types.
        * **dict** -- a string like `"<< ... >>"`. The brackets are required and must enclose a valid PDF dictionary definition. The empty dictionary `"<<>>"` is possible and *equivalent* to removing the key.
        * **int** -- an integer formatted **as a string**.
        * **float** -- a float formatted **as a string**. Scientific notation (with exponents) is **not allowed by PDF**.
        * **null** -- the string `"null"`. This is the PDF equivalent to Python's `None` and causes the key to be ignored -- however not necessarily removed, resp. removed on saves with garbage collection. *Changed in v1.19.4:* If the key is no path hierarchy (i.e. contains no slash "/"), then it will be completely removed.
        * **bool** -- one of the strings `"true"` or `"false"`.
        * **name** -- a valid PDF name with a leading slash like this: `"/PageLayout"`. See page 16 of the :ref:`AdobeManual`.
        * **string** -- a valid PDF string. **All PDF strings must be enclosed by brackets**. Denote the empty string as `"()"`. Depending on its content, the possible brackets are

        - "(...)" for ASCII-only text. Reserved PDF characters must be backslash-escaped and non-ASCII characters must be provided as 3-digit backslash-escaped octals -- including leading zeros. Example: 12 = 0x0C must be encoded as `\014`.
        - "<...>" for hex-encoded text. Every character must be represented by two hex-digits (lower or upper case).

        - If in doubt, we **strongly recommend** to use :meth:`get_pdf_str`! This function automatically generates the right brackets, escapes, and overall format. It will for example do conversions like these:

            >>> # because of the € symbol, the following yields UTF-16BE BOM
            >>> pymupdf.get_pdf_str("Pay in $ or €.")
            '<feff00500061007900200069006e002000240020006f0072002020ac002e>'
            >>> # escapes for brackets and non-ASCII
            >>> pymupdf.get_pdf_str("Prices in EUR (USD also accepted). Areas are in m².")
            '(Prices in EUR \\(USD also accepted\\). Areas are in m\\262.)'


    .. method:: get_page_pixmap(pno: int, *, matrix: matrix_like = Identity, dpi=None, colorspace: Colorspace = csRGB, clip: rect_like = None, alpha: bool = False, annots: bool = True)

        Creates a pixmap from page *pno* (zero-based). Invokes :meth:`Page.get_pixmap`.

        All parameters except `pno` are *keyword-only.*

        :arg int pno: page number, 0-based in `-∞ < pno < page_count`.

        :rtype: :ref:`Pixmap`

    .. method:: get_page_xobjects(pno)

        * New in v1.16.13
        * Changed in v1.18.11

        PDF only: Return a list of all XObjects referenced by a page.

        :arg int pno: page number, 0-based, `-∞ < pno < page_count`.

        :rtype: list
        :returns: a list of (non-image) XObjects. These objects typically represent pages *embedded* (not copied) from other PDFs. For example, :meth:`Page.show_pdf_page` will create this type of object. An item of this list has the following layout: `(xref, name, invoker, bbox)`, where

        * **xref** (*int*) is the XObject's :data:`xref`.
        * **name** (*str*) is the symbolic name to reference the XObject.
        * **invoker** (*int*) the :data:`xref` of the invoking XObject or zero if the page directly invokes it.
        * **bbox** (:ref:`Rect`) the boundary box of the XObject's location on the page **in untransformed coordinates**. To get actual, non-rotated page coordinates, multiply with the page's transformation matrix :attr:`Page.transformation_matrix`. *Changed in v.18.11:* the bbox is now formatted as :ref:`Rect`.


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

    .. method:: get_page_text(pno, option="text", clip=None, flags=None, textpage=None, sort=False)

        Extracts the text of a page given its page number *pno* (zero-based). Invokes :meth:`Page.get_text`.

        :arg int pno: page number, 0-based, any value `-∞ < pno < page_count`.
        :arg str option: the desired output format, e.g. "text", "words", "blocks", "dict" -- see :meth:`Page.get_text`.
        :arg rect_like clip: restrict extraction to this area of the page.

        For other parameter refer to the page method.

        :rtype: str, list, dict
        :returns: the page's content, exactly as returned by :meth:`Page.get_text` for the given *option*.

    .. index::
        pair: fontsize; Document.layout
        pair: rect; Document.layout
        pair: width; Document.layout
        pair: height; Document.layout

    .. method:: layout(rect=None, width=0, height=0, fontsize=11)

        Re-paginate ("reflow") the document based on the given page dimension and fontsize. This only affects some document types like e-books and HTML. Ignored if not supported. Supported documents have ``True`` in property :attr:`is_reflowable`.

        :arg rect_like rect: desired page size. Must be finite, not empty and start at point (0, 0).
        :arg float width: use it together with ``height`` as alternative to ``rect``.
        :arg float height: use it together with ``width`` as alternative to ``rect``.
        :arg float fontsize: the desired default fontsize.

    .. method:: select(pyliste)

        PDF only: Keeps only those pages of the document whose numbers occur in the list. Empty sequences or elements outside `range(doc.page_count)` will cause a *ValueError*. For more details see remarks at the bottom or this chapter.

        :arg sequence pyliste: The sequence (see :ref:`SequenceTypes`) of page numbers (zero-based) to be included. Pages not in the sequence will be deleted (from memory) and become unavailable until the document is reopened. **Page numbers can occur multiple times and in any order:** the resulting document will reflect the sequence exactly as specified.

        .. note::

            * Page numbers in the sequence need not be unique nor be in any particular order. This makes the method a versatile utility to e.g. select only the even or the odd pages or meeting some other criteria and so forth.

            * On a technical level, the method will always create a new :data:`pagetree`.

            * When dealing with only a few pages, methods :meth:`copy_page`, :meth:`move_page`, :meth:`delete_page` are easier to use. In fact, they are also **much faster** -- by at least one order of magnitude when the document has many pages.


    .. method:: set_metadata(m)

        PDF only: Sets or updates the metadata of the document as specified in *m*, a Python dictionary.

        :arg dict m: A dictionary with the same keys as *metadata* (see below). All keys are optional. A PDF's format and encryption method cannot be set or changed and will be ignored. If any value should not contain data, do not specify its key or set the value to `None`. If you use *{}* all metadata information will be cleared to the string *"none"*. If you want to selectively change only some values, modify a copy of *doc.metadata* and use it as the argument. Arbitrary unicode values are possible if specified as UTF-8-encoded.

        *(Changed in v1.18.4)* Empty values or "none" are no longer written, but completely omitted.

    .. method:: get_xml_metadata()

        PDF only: Get the document XML metadata.

        :rtype: str
        :returns: XML metadata of the document. Empty string if not present or not a PDF.

    .. method:: set_xml_metadata(metadata)

        PDF only: Sets or updates XML metadata of the document.

        :arg str metadata: the new XML metadata. Should be XML syntax, however no checking is done by this method and any string is accepted.


    .. method:: set_pagelayout(pagelayout)

        * New in v1.22.2

        PDF only: Set the `/PageLayout`.

        :arg str pagelayout: one of the strings "SinglePage", "OneColumn", "TwoColumnLeft", "TwoColumnRight", "TwoPageLeft", "TwoPageRight". Lower case is supported.


    .. method:: set_pagemode(pagemode)

        * New in v1.22.2

        PDF only: Set the `/PageMode`.

        :arg str pagemode: one of the strings "UseNone", "UseOutlines", "UseThumbs", "FullScreen", "UseOC", "UseAttachments". Lower case is supported.


    .. method:: set_markinfo(markinfo)

        * New in v1.22.2

        PDF only: Set the `/MarkInfo` values.

        :arg dict markinfo: a dictionary like this one: `{"Marked": False, "UserProperties": False, "Suspects": False}`. This dictionary contains information about the usage of Tagged PDF conventions. For details please see the `PDF specifications <https://opensource.adobe.com/dc-acrobat-sdk-docs/standards/pdfstandards/pdf/PDF32000_2008.pdf>`_.


    .. method:: set_toc(toc, collapse=1)

        PDF only: Replaces the **complete current outline** tree (table of contents) with the one provided as the argument. After successful execution, the new outline tree can be accessed as usual via :meth:`Document.get_toc` or via :attr:`Document.outline`. Like with other output-oriented methods, changes become permanent only via :meth:`save` (incremental save supported). Internally, this method consists of the following two steps. For a demonstration see example below.

        - Step 1 deletes all existing bookmarks.

        - Step 2 creates a new TOC from the entries contained in *toc*.

        :arg sequence toc:

            A list / tuple with **all bookmark entries** that should form the new table of contents. Output variants of :meth:`get_toc` are acceptable. To completely remove the table of contents specify an empty sequence or None. Each item must be a list with the following format.

            * [lvl, title, page [, dest]] where

            - **lvl** is the hierarchy level (int > 0) of the item, which **must be 1** for the first item and at most 1 larger than the previous one.

            - **title** (str) is the title to be displayed. It is assumed to be UTF-8-encoded (relevant for multibyte code points only).

            - **page** (int) is the target page number **(attention: 1-based)**. Must be in valid range if positive. Set it to -1 if there is no target, or the target is external.

            - **dest** (optional) is a dictionary or a number. If a number, it will be interpreted as the desired height (in points) this entry should point to on the page. Use a dictionary (like the one given as output by `get_toc(False)`) for a detailed control of the bookmark's properties, see :meth:`Document.get_toc` for a description.

        :arg int collapse: *(new in v1.16.9)* controls the hierarchy level beyond which outline entries should initially show up collapsed. The default 1 will hence only display level 1, higher levels must be unfolded using the PDF viewer. To unfold everything, specify either a large integer, 0 or None.

        :rtype: int
        :returns: the number of inserted, resp. deleted items.

        Changed in v1.23.8: Destination 'to' coordinates should now be in the
        same coordinate system as those returned by `get_toc()` (internally they
        are now transformed with `page.cropbox` and `page.rotation_matrix`). So
        for example `set_toc(get_toc())` now gives unchanged destination 'to'
        coordinates.

    .. method:: get_outline_xrefs()

        PDF only: Return the :data:`xref` numbers of all outline (TOC) items. This is mainly used for internal purposes.

        :rtype: list
        :returns: a list of :data:`xref` numbers, in the same sequence as the items of :meth:`Document.get_toc`. So the :data:`xref` of the TOC item with index ``idx`` is ``doc.get_outline_xrefs()[idx]``. Empty if not a PDF or if there is no outline.

    .. method:: del_toc_item(idx)

        * New in v1.17.7
        * Changed in v1.18.14: no longer remove the item's text, but show it grayed-out.

        PDF only: Remove this TOC item. This is a high-speed method, which **disables** the respective item, but leaves the overall TOC structure intact. Physically, the item still exists in the TOC tree, but is shown grayed-out and will no longer point to any destination.

        This also implies that you can reassign the item to a new destination using :meth:`Document.set_toc_item`, when required.

        :arg int idx: the index of the item in list :meth:`Document.get_toc`.


    .. method:: set_toc_item(idx, dest_dict=None, kind=None, pno=None, uri=None, title=None, to=None, filename=None, zoom=0)

        * New in v1.17.7
        * Changed in v1.18.6

        PDF only: Changes the TOC item identified by its index. Change the item **title**, **destination**, **appearance** (color, bold, italic) or collapsing sub-items -- or to remove the item altogether.

        Use this method if you need specific changes for selected entries only and want to avoid replacing the complete TOC. This is beneficial especially when dealing with large table of contents.

        :arg int idx: the index of the entry in the list created by :meth:`Document.get_toc`.
        :arg dict dest_dict: the new destination. A dictionary like the last entry of an item in `doc.get_toc(False)`. Using this as a template is recommended. When given, **all other parameters are ignored** -- except title.
        :arg int kind: the link kind, see :ref:`linkDest Kinds`. If :data:`LINK_NONE`, then all remaining parameter will be ignored, and the TOC item will be removed -- same as :meth:`Document.del_toc_item`. If None, then only the title is modified and the remaining parameters are ignored. All other values will lead to making a new destination dictionary using the subsequent arguments.
        :arg int pno: the 1-based page number, i.e. a value 1 <= pno <= doc.page_count. Required for LINK_GOTO.
        :arg str uri: the URL text. Required for LINK_URI.
        :arg str title: the desired new title. None if no change.
        :arg point_like to: (optional) points to a coordinate on the target page. Relevant for LINK_GOTO. If omitted, a point near the page's top is chosen.
        :arg str filename: required for LINK_GOTOR and LINK_LAUNCH.
        :arg float zoom: use this zoom factor when showing the target page.

        **Example use:** Change the TOC of the SWIG manual to achieve this:

        Collapse everything below top level and show the chapter on Python support in red, bold and italic::

            >>> import pymupdf
            >>> doc=pymupdf.open("SWIGDocumentation.pdf")
            >>> toc = doc.get_toc(False)  # we need the detailed TOC
            >>> # list of level 1 indices and their titles
            >>> lvl1 = [(i, item[1]) for i, item in enumerate(toc) if item[0] == 1]
            >>> for i, title in lvl1:
                    d = toc[i][3]  # get the destination dict
                    d["collapse"] = True  # collapse items underneath
                    if "Python" in title:  # show the 'Python' chapter
                        d["color"] = (1, 0, 0)  # in red,
                        d["bold"] = True  # bold and
                        d["italic"] = True  # italic
                    doc.set_toc_item(i, dest_dict=d)  # update this toc item
            >>> doc.save("NEWSWIG.pdf",garbage=3,deflate=True)

        In the previous example, we have changed only 42 of the 1240 TOC items of the file.

    .. method:: bake(*, annots=True, widgets=True)

        * New in v1.24.2

        PDF only: Convert annotations and / or widgets to become permanent parts of the pages. The PDF **will be changed** by this method. If `widgets` is `True`, the document will also no longer be a "Form PDF".

        All pages will look the same, but will no longer have annotations, respectively fields. The visible parts will be converted to standard text, vector graphics or images as required.

        The method may thus be a viable **alternative for PDF-to-PDF conversions** using :meth:`Document.convert_to_pdf`.

        Please consider that annotations are complex objects and may consist of more data "underneath" their visual appearance. Examples are "Text" and "FileAttachment" annotations. When "baking in" annotations / widgets with this method, all this underlying information (attached files, comments, associated PopUp annotations, etc.) will be lost and be removed on next garbage collection.

        Use this feature for instance for :meth:`Page.show_pdf_page` (which supports neither annotations nor widgets) when the source pages should look exactly the same in the target.


        :arg bool annots: convert annotations.
        :arg bool widgets: convert fields / widgets. After execution, the document will no longer be a "Form PDF".


    .. method:: can_save_incrementally()

        * New in v1.16.0

        Check whether the document can be saved incrementally. Use it to choose the right option without encountering exceptions.

    .. method:: repair()

        Repair document.

        * Slow for large documents.
        * Does nothing on non-PDF documents.
        * New in v1.27.1

    .. method:: scrub(attached_files=True, clean_pages=True, embedded_files=True, hidden_text=True, javascript=True, metadata=True, redactions=True, redact_images=0, remove_links=True, reset_fields=True, reset_responses=True, thumbnails=True, xml_metadata=True)

        * New in v1.16.14

        PDF only: Remove potentially sensitive data from the PDF. This function is inspired by the similar "Sanitize" function in Adobe Acrobat products. The process is configurable by a number of options.

        :arg bool attached_files: Search for 'FileAttachment' annotations and remove the file content.
        :arg bool clean_pages: Remove any comments from page painting sources. If this option is set to ``False``, then this is also done for *hidden_text* and *redactions*.
        :arg bool embedded_files: Remove embedded files.
        :arg bool hidden_text: Remove OCRed text and invisible text [#f7]_.
        :arg bool javascript: Remove JavaScript sources.
        :arg bool metadata: Remove PDF standard metadata.
        :arg bool redactions: Apply redaction annotations.
        :arg int redact_images: how to handle images if applying redactions. One of 0 (ignore), 1 (blank out overlaps) or 2 (remove).
        :arg bool remove_links: Remove all links.
        :arg bool reset_fields: Reset all form fields to their defaults.
        :arg bool reset_responses: Remove all responses from all annotations.
        :arg bool thumbnails: Remove thumbnail images from pages.
        :arg bool xml_metadata: Remove XML metadata.


    .. method:: save(filename, garbage=0, clean=False, deflate=False, deflate_images=False, deflate_fonts=False, incremental=False, ascii=False, expand=0, linear=False, no_new_id=False, appearance=False, pretty=False, encryption=PDF_ENCRYPT_NONE, permissions=4095, owner_pw=None, user_pw=None, preserve_metadata=True, use_objstms=0, compression_effort=0, raise_on_repair=False, reproducible=False)

        PDF documents are saved in their **current state**.

        Non-PDF documents are saved in PDF format. *(new in v1.28.0)*

        :arg str,Path,fp filename: The file path, `pathlib.Path` or file object to save to. A file object must have been created before via `open(...)` or `io.BytesIO()`. Choosing `io.BytesIO()` is similar to :meth:`Document.tobytes` below, which equals the `getvalue()` output of an internally created `io.BytesIO()`.

        :arg int garbage: Do garbage collection. Positive values exclude "incremental".

        * 0 = none
        * 1 = remove unused (unreferenced) objects.
        * 2 = in addition to 1, compact the :data:`xref` table.
        * 3 = in addition to 2, merge duplicate objects.
        * 4 = in addition to 3, check :data:`stream` objects for duplication. This may be slow because such data are typically large.

        :arg bool clean: Clean and sanitize content streams [#f1]_. Corresponds to "mutool clean -sc".

        :arg int deflate: Deflate (compress) uncompressed streams. See: :ref:`Compressing Files <CompressingFiles>` for full details on this parameter.

        :arg bool deflate_images: *(new in v1.18.3)* Deflate (compress) uncompressed image streams [#f4]_.
        :arg bool deflate_fonts: *(new in v1.18.3)* Deflate (compress) uncompressed fontfile streams [#f4]_.

        :arg bool incremental: Only save changes to the PDF. Excludes "garbage" and "linear". Can only be used if *filename* is a string or a `pathlib.Path` and equal to :attr:`Document.name`. Cannot be used for files that are decrypted or repaired and also in some other cases. To be sure, check :meth:`Document.can_save_incrementally`. If this is false, saving to a new file is required.

        :arg bool ascii: convert binary data to ASCII.

        :arg int expand: Decompress objects. Generates versions that can be better read by some other programs and will lead to larger files.

        * 0 = none
        * 1 = images
        * 2 = fonts
        * 255 = all

        :arg bool linear: Save a linearised version of the document. This option creates a file format for improved performance for Internet access. Excludes "incremental" and "use_objstms".

        :arg bool pretty: Prettify the document source for better readability. PDF objects will be reformatted to look like the default output of :meth:`Document.xref_object`.

        :arg bool no_new_id: Suppress the update of the file's `/ID` field. If the file happens to have no such field at all, also suppress creation of a new one. Default is `False`, so every save will lead to an updated file identification.

        :arg bool appearance: (re)create the appearance streams of annotations and widgets while saving.

        :arg int permissions: *(new in v1.16.0)* Set the desired permission levels for the ``user`` password. See :ref:`PermissionCodes` for possible values. Default is granting all.

        :arg int encryption: *(new in v1.16.0)* set the desired encryption method. See :ref:`EncryptionMethods` for possible values.

        :arg str owner_pw: *(new in v1.16.0)* set the document's owner password. *(Changed in v1.18.3)* If not provided, the user password is taken if provided. The string length must not exceed 40 characters.

        :arg str user_pw: *(new in v1.16.0)* set the document's user password. The string length must not exceed 40 characters.

        :arg bool preserve_metadata: keep the document's metadata unchanged during the clean-up steps of saving (MuPDF write option `do_preserve_metadata`). Default is ``True``.

        :arg int use_objstms: *(new in v1.24.0)* compression option that converts eligible PDF object definitions to information that is stored in some other object's :data:`stream` data. Depending on the `deflate` parameter value, the converted object definitions will be compressed -- which can lead to very significant file size reductions.

            See: :ref:`Compressing Files <CompressingFiles>` for full details on this parameter.

        :arg int compression_effort:

        * 0 for default
        * 1 for minimum effort.
        * 100 for maximum effort.

        See: :ref:`Compressing Files <CompressingFiles>` for full details on this parameter.

        :arg bool raise_on_repair: *(new in v1.27.0)* If true we raise an exception if the save caused a repair.
            This is useful because repairs can cause changes to be lost.

        :arg bool reproducible: *(new in v1.28.2)* aim for reproducible (deterministic) output: the MuPDF version banner and `/Producer` value are not written. Combine with `no_new_id=True` if the file identifier should not change either.

        Also see `Document.repair()`.

        .. warning::

            The method does not check, whether a file of that name already exists, will hence not ask for confirmation, and overwrite the file. It is your responsibility as a programmer to handle this.


        .. note::

            **File size reduction**

              1. Use the save options like `garbage=3|4, deflate=True, use_objstms=True|1`. Do not touch the default values `expand=False|0, clean=False|0, incremental=False|0, linear=False|0`.
              This is a "lossless" file size reduction. There is a convenience version of this method with these values set by default, :meth:`Document.ez_save` -- please see below.

              2. "Lossy" file size reduction in essence must give up something with respect to images, like (a) remove all images (b) replace images by their grayscale versions (c) reduce image resolutions. Find examples in the `PyMuPDF Utilities "replace-image" folder <https://github.com/pymupdf/PyMuPDF-Utilities/tree/master/examples/replace-image>`_.

              See: :ref:`Compressing Files <CompressingFiles>` for more.



    .. method:: ez_save(filename, garbage=3, clean=False, deflate=True, deflate_images=True, deflate_fonts=True, incremental=False, ascii=False, expand=False, linear=False, pretty=False, encryption=PDF_ENCRYPT_NONE, permissions=4095, owner_pw=None, user_pw=None, no_new_id=True, preserve_metadata=True, use_objstms=1, compression_effort=0, raise_on_repair=False, reproducible=False)

        * New in v1.18.11

        PDF only: The same as :meth:`Document.save` but with changed defaults `garbage=3, deflate=True, deflate_images=True, deflate_fonts=True, no_new_id=True, use_objstms=1`. All parameters have the same meaning as in :meth:`Document.save`. Note that the positional parameter sequence differs from :meth:`Document.save` (parameter `appearance` is not supported), so please use keywords for everything except `filename`.

    .. method:: saveIncr()

        PDF only: saves the document incrementally. This is a convenience abbreviation for ``doc.save(doc.name, incremental=True, encryption=PDF_ENCRYPT_KEEP)``.

    .. note::

        Saving incrementally may be required if the document contains verified signatures which would be invalidated by saving to a new file.


    .. method:: tobytes(garbage=0, clean=False, deflate=False, deflate_images=False, deflate_fonts=False, incremental=False, ascii=False, expand=0, linear=False, no_new_id=False, appearance=False, pretty=False, encryption=PDF_ENCRYPT_NONE, permissions=4095, owner_pw=None, user_pw=None, preserve_metadata=True, use_objstms=0, compression_effort=0, raise_on_repair=False, reproducible=False)

        * Changed in v1.18.7
        * Changed in v1.19.0
        * Changed in v1.24.1

        PDF only: Writes the **current content of the document** to a bytes object instead of to a file. Obviously, you should be wary about memory requirements. The meanings of the parameters exactly equal those in :meth:`save`. Chapter :ref:`FAQ` contains an example for using this method as a pre-processor to `pdfrw <https://pypi.python.org/pypi/pdfrw/0.3>`_.

        *(Changed in v1.16.0)* for extended encryption support.

        :rtype: bytes
        :returns: a bytes object containing the complete document.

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

    .. index::
        pair: append; Document.insert_pdf
        pair: join; Document.insert_pdf
        pair: merge; Document.insert_pdf
        pair: from_page; Document.insert_pdf
        pair: to_page; Document.insert_pdf
        pair: start_at; Document.insert_pdf
        pair: rotate; Document.insert_pdf
        pair: links; Document.insert_pdf
        pair: annots; Document.insert_pdf
        pair: widgets; Document.insert_pdf
        pair: join_duplicates; Document.insert_pdf
        pair: show_progress; Document.insert_pdf

    .. method:: insert_pdf(docsrc, *, from_page=-1, to_page=-1, start_at=-1, rotate=-1, links=True, annots=True, widgets=True, join_duplicates=False, show_progress=0, final=1)

        PDF only: Copy the page range **[from_page, to_page]** (including both) of PDF document *docsrc* into the current one. Inserts will start with page number *start_at*. Value -1 indicates default values. All pages thus copied will be rotated as specified. Links, annotations and widgets can be excluded in the target, see below. All page numbers are 0-based.

        :arg docsrc: An opened PDF *Document* which must not be the current document. However, it may refer to the same underlying file.
        :type docsrc: *Document*

        :arg int from_page: First page number in *docsrc*. Default is zero.

        :arg int to_page: Last page number in *docsrc* to copy. Defaults to last page.

        :arg int start_at: First copied page, will become page number *start_at* in the target. Default -1 appends the page range to the end. If zero, the page range will be inserted before current first page.

        :arg int rotate: All copied pages will be rotated by the provided value (degrees, integer multiple of 90).

        :arg bool links: Choose whether (internal and external) links should be included in the copy. Default is `True`. *Named* links (:data:`LINK_NAMED`) and internal links to outside the copied page range are **always excluded**.

        :arg bool annots: choose whether annotations should be included in the copy.

        :arg bool widgets: choose whether annotations should be included in the copy. If `True` and at least one of the source pages contains form fields, the target PDF will be turned into a Form PDF (if not already being one). *(New in version 2.0)* Method :meth:`Page.repair_flat_rbgs()` will be invoked internally for all pages of the source PDF to ensure proper handling of flat Radio Button Groups.

        :arg bool join_duplicates: *(New in version 1.25.5)* Choose how to handle duplicate root field names in the source pages. This parameter is ignored if `widgets=False`.

        Default is ``False`` which will add unifying strings to the name of those source root fields which have a duplicate in the target. For instance, if "name" already occurs in the target, the source widget's name will be changed to "name [text]" with a suitably chosen string "text".

        If ``True``, root fields with duplicate names in source and target will be converted to so-called "Kids" of a "Parent" object (which lists all kid widgets in a PDF array). This will effectively turn those kids into instances of the "same" widget: if e.g. one of the kids is changed, then all its instances will automatically inherit this change -- no matter on which page they happen to be displayed.

        :arg int show_progress: *(new in v1.17.7)* specify an interval size greater zero to see progress messages on `sys.stdout`. After each interval, a message like `Inserted 30 of 47 pages.` will be printed.

        :arg int final: *(new in v1.18.0)* controls whether the list of already copied objects should be **dropped** after this method, default ``True``. Set it to 0 except for the last one of multiple insertions from the same source PDF. This saves target file size and speeds up execution considerably.

    .. note::

        1. This is a page-based method. Document-level information of source documents is therefore mostly ignored. Examples include Optional Content, Embedded Files, `StructureElem`, table of contents, page labels, metadata, named destinations (and other named entries) and some more.

        2. If `from_page > to_page`, pages will be **copied in reverse order**. If `0 <= from_page == to_page`, then one page will be copied.

        3. `docsrc` TOC entries **will not be copied**. It is easy however, to recover a table of contents for the resulting document. Look at the examples below and at program `join.py <https://github.com/pymupdf/PyMuPDF-Utilities/blob/master/examples/join-documents/join.py>`_ in the *examples* directory: it can join PDF documents and at the same time piece together respective parts of the tables of contents.


    .. index::
        pair: append; Document.insert_file
        pair: join; Document.insert_file
        pair: merge; Document.insert_file
        pair: from_page; Document.insert_file
        pair: to_page; Document.insert_file
        pair: start_at; Document.insert_file
        pair: rotate; Document.insert_file
        pair: links; Document.insert_file
        pair: annots; Document.insert_file
        pair: show_progress; Document.insert_file

    .. method:: insert_file(infile, from_page=-1, to_page=-1, start_at=-1, rotate=-1, links=True, annots=True, show_progress=0, final=1)

        * New in v1.22.0

        PDF only: Add an arbitrary supported document to the current PDF. Opens "infile" as a document, converts it to a PDF and then invokes :meth:`Document.insert_pdf`. Parameters are the same as for that method. Among other things, this features an easy way to append images as full pages to an output PDF.

        :arg multiple infile: the input document to insert. May be a filename specification as is valid for creating a :ref:`Document` or a :ref:`Pixmap`.


    .. index::
        pair: width; Document.new_page
        pair: height; Document.new_page

    .. method:: new_page(pno=-1, width=595, height=842)

        PDF only: Insert an empty page.

        :arg int pno: page number index (zero-indexed) at which to insert page. Special values -1 and *doc.page_count* insert **after** the last page.

        :arg float width: page width.
        :arg float height: page height.

        :rtype: :ref:`Page`
        :returns: the created page object. Be aware that the page numbers of pages after the inserted one will have changed after method execution. For the same reason, **all existing page objects will be invalidated.** Using them will lead to exceptions.

    .. index::
        pair: fontsize; Document.insert_page
        pair: width; Document.insert_page
        pair: height; Document.insert_page
        pair: fontname; Document.insert_page
        pair: fontfile; Document.insert_page
        pair: color; Document.insert_page

    .. method:: insert_page(pno, text=None, fontsize=11, width=595, height=842, fontname="helv", fontfile=None, color=(0,))

        PDF only: Insert a new page and insert some text. Convenience function which combines :meth:`Document.new_page` and (parts of) :meth:`Page.insert_text`.

        :arg int pno: page number index (zero-indexed) at which to insert page. Special values -1 and `doc.page_count` insert **after** the last page.

            Changed in v1.14.12
            This is now a positional parameter

        For the other parameters, please consult the aforementioned methods.

        :rtype: int
        :returns: the result of :meth:`Page.insert_text` (number of successfully inserted lines).

    .. method:: delete_page(pno=-1)

        PDF only: Delete a page given by its 0-based number in `-∞ < pno < page_count`.

        * Changed in v1.18.14: support Python's `del` statement.

        :arg int pno: the page to be deleted. Negative number count backwards from the end of the document (like with indices). Default is the last page.

    .. method:: delete_pages(*args, **kw)

        * Changed in v1.18.13: more flexibility specifying pages to delete.
        * Changed in v1.18.14: support Python's `del` statement.

        PDF only: Delete multiple pages given as 0-based numbers.

        **Format 1:** Use keywords. Represents the old format. A contiguous range of pages is removed.
        * "from_page": first page to delete. Zero if omitted.
        * "to_page": last page to delete. Last page in document if omitted. Must not be less then "from_page".

        **Format 2:** Two page numbers as positional parameters. Handled like Format 1.

        **Format 3:** One positional integer parameter. Equivalent to :meth:`Page.delete_page`.

        **Format 4:** One positional parameter of type *list*, *tuple* or *range()* of page numbers. The items of this sequence may be in any order and may contain duplicates.

        **Format 5:** *(New in v1.18.14)* Using the Python `del` statement and index / slice notation is now possible.

        .. note::

            *(Changed in v1.14.17, optimized in v1.17.7)* In an effort to maintain a valid PDF structure, this method and :meth:`delete_page` will also deactivate items in the table of contents which point to deleted pages. "Deactivation" here means, that the bookmark will point to nowhere and the title will be shown grayed-out by supporting PDF viewers. The overall TOC structure is left intact.

            It will also remove any **links on remaining pages** which point to a deleted one. This action may have an extended response time for documents with many pages.

            Following examples will all delete pages 500 through 519:

            * `doc.delete_pages(500, 519)`
            * `doc.delete_pages(from_page=500, to_page=519)`
            * `doc.delete_pages((500, 501, 502, ... , 519))`
            * `doc.delete_pages(range(500, 520))`
            * `del doc[500:520]`
            * `del doc[(500, 501, 502, ... , 519)]`
            * `del doc[range(500, 520)]`

            For the :ref:`AdobeManual` the above takes about 0.6 seconds, because the remaining 1290 pages must be cleaned from invalid links.

            In general, the performance of this method is dependent on the number of remaining pages -- **not** on the number of deleted pages: in the above example, **deleting all pages except** those 20, will need much less time.


    .. method:: copy_page(pno, to=-1)

        PDF only: Copy a page reference within the document.

        :arg int pno: the page to be copied. Must be in range `0 <= pno < page_count`.

        :arg int to: the page number in front of which to copy. The default inserts **after** the last page.

        .. note:: Only a new **reference** to the page object will be created -- not a new page object, all copied pages will have identical attribute values, including the :attr:`Page.xref`. This implies that any changes to one of these copies will appear on all of them.

    .. method:: fullcopy_page(pno, to=-1)

        * New in v1.14.17

        PDF only: Make a full copy (duplicate) of a page.

        :arg int pno: the page to be duplicated. Must be in range `0 <= pno < page_count`.

        :arg int to: the page number in front of which to copy. The default inserts **after** the last page.

        .. note::

            * In contrast to :meth:`copy_page`, this method creates a new page object (with a new :data:`xref`), which can be changed independently from the original.

            * Any Popup and "IRT" ("in response to") annotations are **not copied** to avoid potentially incorrect situations.

    .. method:: move_page(pno, to=-1)

        PDF only: Move (copy and then delete original) a page within the document.

        :arg int pno: the page to be moved. Must be in range `0 <= pno < page_count`.

        :arg int to: the page number in front of which to insert the moved page. The default moves **after** the last page.


    .. method:: need_appearances(value=None)

        * New in v1.17.4

        PDF only: Get or set the */NeedAppearances* property of Form PDFs. Quote: *"(Optional) A flag specifying whether to construct appearance streams and appearance dictionaries for all widget annotations in the document ... Default value: false."* This may help controlling the behavior of some readers / viewers.

        :arg bool value: set the property to this value. If omitted or `None`, inquire the current value.

        :rtype: bool
        :returns:
            * None: not a Form PDF, or property not defined.
            * True / False: the value of the property (either just set or existing for inquiries). Has no effect if no Form PDF.



    .. method:: get_sigflags()

        PDF only: Return whether the document contains signature fields. This is an optional PDF property: if not present (return value -1), no conclusions can be drawn -- the PDF creator may just not have bothered using it.

        :rtype: int
        :returns:
            * -1: not a Form PDF / no signature fields recorded / no *SigFlags* found.
            * 1: at least one signature field exists.
            * 3:  contains signatures that may be invalidated if the file is saved (written) in a way that alters its previous contents, as opposed to an incremental update.

    .. index::
        pair: filename; Document.embfile_add
        pair: ufilename; Document.embfile_add
        pair: desc; Document.embfile_add

    .. method:: embfile_add(name, buffer_, filename=None, ufilename=None, desc=None)

        * Changed in v1.14.16: The sequence of positional parameters "name" and "buffer" has been changed to comply with the call pattern of other functions.

        PDF only: Embed a new file. All string parameters except the name may be unicode (in previous versions, only ASCII worked correctly). File contents will be compressed (where beneficial).

        :arg str name: entry identifier, **must not already exist**.
        :arg bytes,bytearray,BytesIO buffer_: file contents.

        *(Changed in v1.14.13)* *io.BytesIO* is now also supported.

        :arg str filename: optional filename. Documentation only, will be set to *name* if `None`.
        :arg str ufilename: optional unicode filename. Documentation only, will be set to *filename* if `None`.
        :arg str desc: optional description. Documentation only, will be set to *name* if `None`.

        :rtype: int
        :returns: *(Changed in v1.18.13)* The method now returns the :data:`xref` of the inserted file. In addition, the file object now will be automatically given the PDF keys `/CreationDate` and `/ModDate` based on the current date-time.


    .. method:: embfile_count()

        * Changed in v1.14.16: This is now a method. In previous versions, this was a property.

        PDF only: Return the number of embedded files.

    .. method:: embfile_get(item)

        PDF only: Retrieve the content of embedded file by its entry number or name. If the document is not a PDF, or entry cannot be found, an exception is raised.

        :arg int,str item: index or name of entry. An integer must be in `range(embfile_count())`.

        :rtype: bytes

    .. method:: embfile_del(item)

        * Changed in v1.14.16: Items can now be deleted by index, too.

        PDF only: Remove an entry from `/EmbeddedFiles`. As always, physical deletion of the embedded file content (and file space regain) will occur only when the document is saved to a new file with a suitable garbage option.

        :arg int/str item: index or name of entry.

        .. warning:: When specifying an entry name, this function will only **delete the first item** with that name. Be aware that PDFs not created with PyMuPDF may contain duplicate names. So you may want to take appropriate precautions.

    .. method:: embfile_info(item)

        * Changed in v1.18.13

        PDF only: Retrieve information of an embedded file given by its number or by its name.

        :arg int/str item: index or name of entry. An integer must be in `range(embfile_count())`.

        :rtype: dict
        :returns: a dictionary with the following keys:

            * ``name`` -- (*str*) name under which this entry is stored
            * ``filename`` -- (*str*) filename
            * ``ufilename`` -- (*unicode*) filename
            * ``description`` -- (*str*) description
            * ``size`` -- (*int*) original file size
            * ``length`` -- (*int*) compressed file length
            * ``creationDate`` -- (*str*) date-time of item creation in PDF format
            * ``modDate`` -- (*str*) date-time of last change in PDF format
            * ``collection`` -- (*int*) :data:`xref` of the associated PDF portfolio item if any, else zero.
            * ``checksum`` -- (*str*) a hashcode of the stored file content as a hexadecimal string. Should be MD5 according to PDF specifications, but be prepared to see other hashing algorithms.

    .. method:: embfile_names()

        PDF only: Return a list of embedded file names. The sequence of the names equals the physical sequence in the document.

        :rtype: list

    .. index::
        pair: filename; Document.embfile_upd
        pair: ufilename; Document.embfile_upd
        pair: desc; Document.embfile_upd

    .. method:: embfile_upd(item, buffer_=None, filename=None, ufilename=None, desc=None)

        PDF only: Change an embedded file given its entry number or name. All parameters are optional. Letting them default leads to a no-operation.

        :arg int/str item: index or name of entry. An integer must be in `range(embfile_count())`.
        :arg bytes,bytearray,BytesIO buffer_: the new file content.

        *(Changed in v1.14.13)* *io.BytesIO* is now also supported.

        :arg str filename: the new filename.
        :arg str ufilename: the new unicode filename.
        :arg str desc: the new description.

        *(Changed in v1.18.13)*  The method now returns the :data:`xref` of the file object.

        :rtype: int
        :returns: xref of the file object. Automatically, its `/ModDate` PDF key will be updated with the current date-time.


    .. method:: close()

        Release objects and space allocations associated with the document. If created from a file, also closes *filename* (releasing control to the OS). Explicitly closing a document is equivalent to deleting it, `del doc`, or assigning it to something else like `doc = None`.

    .. method:: xref_object(xref, compressed=False, ascii=False)

        * New in v1.16.8
        * Changed in v1.18.10

        PDF only: Return the definition source of a PDF object.

        :arg int xref: the object's :data:`xref`. *Changed in v1.18.10:* A value of `-1` returns the PDF trailer source.
        :arg bool compressed: whether to generate a compact output with no line breaks or spaces.
        :arg bool ascii: whether to ASCII-encode binary data.

        :rtype: str
        :returns: The object definition source.

    .. method:: pdf_catalog()

        * New in v1.16.8

        PDF only: Return the :data:`xref` number of the PDF catalog (or root) object. Use that number with :meth:`Document.xref_object` to see its source.


    .. method:: pdf_trailer(compressed=False, ascii=False)

        * New in v1.16.8

        PDF only: Return the trailer source of the PDF,  which is usually located at the PDF file's end. This is :meth:`Document.xref_object` with an :data:`xref` argument of -1.

        :arg bool compressed: whether to generate a compact output with no line breaks or spaces.
        :arg bool ascii: whether to ASCII-encode binary data.

        :rtype: str


    .. method:: xref_stream(xref)

        * New in v1.16.8

        PDF only: Return the **decompressed** contents of the :data:`xref` stream object.

        :arg int xref: :data:`xref` number.

        :rtype: bytes
        :returns: the (decompressed) stream of the object, or `None` if the object is not a :data:`stream`.

    .. method:: xref_stream_raw(xref)

        * New in v1.16.8

        PDF only: Return the **unmodified** (esp. **not decompressed**) contents of the :data:`xref` stream object. Otherwise equal to :meth:`Document.xref_stream`.

        :rtype: bytes
        :returns: the (original, unmodified) stream of the object, or `None` if the object is not a :data:`stream`.

    .. method:: update_object(xref, text, page=None)

        * New in v1.16.8

        PDF only: Replace object definition of :data:`xref` with the provided string. The xref may also be new, in which case this instruction completes the object definition. If a page object is also given, its links and annotations will be reloaded afterwards.

        :arg int xref: :data:`xref` number.

        :arg str text: a string containing a valid PDF object definition.

        :arg page: a page object. If provided, indicates, that annotations of this page should be refreshed (reloaded) to reflect changes incurred with links and / or annotations.
        :type page: :ref:`Page`

        :returns: `None`. An exception is raised if not successful.


    .. method:: update_stream(xref, stream, new=True, compress=True)

        * New in v.1.16.8
        * Changed in v1.19.2: added parameter "compress"
        * Changed in v1.19.6: deprecated parameter "new". Now confirms that the object is a PDF dictionary object.

        Replace the stream of an object identified by :data:`xref`, which must be a PDF dictionary. If the object is no :data:`stream`, it will be turned into one. The function automatically performs a compress operation ("deflate") where beneficial.

        :arg int xref: :data:`xref` number.

        :arg bytes|bytearray|BytesIO stream: the new content of the stream.

        *(Changed in v1.14.13:)* *io.BytesIO* objects are now also supported.

        :arg bool new: *deprecated* and ignored. Will be removed some time after v1.20.0.
        :arg bool compress: whether to compress the inserted stream. If `True` (default), the stream will be inserted using `/FlateDecode` compression (if beneficial), otherwise the stream will inserted as is.

        :raises ValueError: if :data:`xref` does not represent a PDF :data:`dict`. An empty dictionary ``<<>>`` is accepted. So if you just created the xref and want to give it a stream, first execute `doc.update_object(xref, "<<>>")`, and then insert the stream data with this method.

        The method is primarily (but not exclusively) intended to manipulate streams containing PDF operator syntax (see pp. 643 of the :ref:`AdobeManual`) as it is the case for e.g. page content streams.

        If you update a contents stream, consider using save parameter *clean=True* to ensure consistency between PDF operator source and the object structure.

        Example: Let us assume that you no longer want a certain image appear on a page. This can be achieved by deleting the respective reference in its contents source(s) -- and indeed: the image will be gone after reloading the page. But the page's :data:`resources` object would still show the image as being referenced by the page. This save option will clean up any such mismatches.


    .. method:: Document.xref_copy(source, target, *, keep=None)

        * New in v1.19.5

        PDF Only: Make ``target`` xref an exact copy of ``source``. If ``source`` is a :data:`stream`, then this data is also copied.

        :arg int source: the source :data:`xref`. It must be an existing **dictionary** object.
        :arg int target: the target xref. Must be an existing **dictionary** object. If the xref has just been created, make sure to initialize it as a PDF dictionary with the minimum specification ``<<>>``.
        :arg list keep: an optional list of top-level keys in ``target``, that should not be removed in preparation of the copy process.

        .. note::

            * This method has much in common with Python's *dict* method `copy()`.
            * Both xref numbers must represent existing dictionaries.
            * Before data is copied from *source*, all *target* dictionary keys are deleted. You can specify exceptions from this in the ``keep`` list. If *source* however has a same-named key, its value will still replace the target.
            * If ``source`` is a :data:`stream` object, then these data will also be copied over, and ``target`` will be converted to a stream object.
            * A typical use case is to replace or remove an existing image without using redaction annotations. Example scripts can be seen `in this PyMuPDF Utilities example <https://github.com/pymupdf/PyMuPDF-Utilities/tree/master/examples/replace-image>`_.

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

        * Changed in v1.19.4: return a dictionary if `named == True`.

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


    .. method:: xref_xml_metadata()

        * New in v1.16.8

        PDF only: Return the :data:`xref` of the document's XML metadata.


    .. method:: has_links()

    .. method:: has_annots()

        * New in v1.18.7

        PDF only: Check whether there are links, resp. annotations anywhere in the document.

        :returns: ``True`` / ``False``. As opposed to fields, which are also stored in a central place of a PDF document, the existence of links / annotations can only be detected by parsing each page. These methods are tuned to do this efficiently and will immediately return, if the answer is ``True`` for a page. For PDFs with many thousand pages however, an answer may take some time [#f6]_ if no link, resp. no annotation is found.


    .. method:: subset_fonts(verbose=False, fallback=False)

        PDF only: Investigate eligible fonts for their use by text in the document. If a font is supported and a size reduction is possible, that font is replaced by a version with a subset of its characters.

        Use this method immediately before saving the document.

        :arg bool verbose: write various progress information to sysout. This currently only has an effect if `fallback` is `True`.
        :arg bool fallback: if `True` use the deprecated algorithm that makes use of package `fontTools <https://pypi.org/project/fonttools/>`_ (which hence must be installed). If using the recommended value `False` (default), MuPDF's native function is used -- which is **very much faster** and can subset a broader range of font types. Package fontTools is not required then.

        The greatest benefit can be achieved when creating new PDFs using large fonts like is typical for Asian scripts. When using the :ref:`Story` class or method :meth:`Page.insert_htmlbox`, multiple fonts may automatically be included -- without the programmer becoming aware of it.

        In all these cases, the set of actually used unicodes mostly is very small compared to the number of glyphs available in the used fonts. Using this method can easily reduce the embedded font binaries by two orders of magnitude -- from several megabytes down to a low two-digit kilobyte amount.

        Creating font subsets leaves behind a large number of large, now unused PDF objects ("ghosts"). Therefore, make sure to compress and garbage-collect when saving the file. We recommend to use :meth:`Document.ez_save`.

        |history_begin|

        * New in v1.18.7
        * Changed in v1.18.9
        * Changed in v1.24.2 use native function of MuPDF.

        |history_end|


    .. method:: journal_enable()

        * New in v1.19.0

        PDF only: Enable journalling. Use this before you start logging operations.

    .. method:: journal_start_op(name=None)

        * New in v1.19.0

        PDF only: Start journalling an *"operation"* identified by a string "name". Updates will fail for a journal-enabled PDF, if no operation has been started.

        :arg str name: the name of the operation. If omitted (`None`) or empty, an unnamed ("implicit") operation is started.


    .. method:: journal_stop_op()

        * New in v1.19.0

        PDF only: Stop the current operation. The updates between start and stop of an operation belong to the same unit of work and will be undone / redone together.


    .. method:: journal_position()

        * New in v1.19.0

        PDF only: Return the numbers of the current operation and the total operation count.

        :returns: a tuple `(step, steps)` containing the current operation number and the total number of operations in the journal. If **step** is 0, we are at the top of the journal. If **step** equals **steps**, we are at the bottom. Updating the PDF with anything other than undo or redo will automatically remove all journal entries after the current one and the new update will become the new last entry in the journal. The updates corresponding to the removed journal entries will be permanently lost.


    .. method:: journal_op_name(step)

        * New in v1.19.0

        PDF only: Return the name of operation number *step.*


    .. method:: journal_can_do()

        * New in v1.19.0

        PDF only: Show whether forward ("redo") and / or backward ("undo") executions are possible from the current journal position.

        :returns: a dictionary `{"undo": bool, "redo": bool}`. The respective method is available if its value is `True`.


    .. method:: journal_undo()

        * New in v1.19.0

        PDF only: Revert (undo) the current step in the journal. This moves towards the journal's top.


    .. method:: journal_redo()

        * New in v1.19.0

        PDF only: Re-apply (redo) the current step in the journal. This moves towards the journal's bottom.


    .. method:: journal_save(filename)

        * New in v1.19.0

        PDF only: Save the journal to a file.

        :arg str,fp filename: either a filename as string or a file object opened as "wb" (or an `io.BytesIO()` object).


    .. method:: journal_load(filename)

        * New in v1.19.0

        PDF only: Load journal from a file. Enables journalling for the document. If journalling is already enabled, an exception is raised.

        :arg str,fp filename: the filename (str) of the journal or a file object opened as "rb" (or an `io.BytesIO()` object).


    .. method:: save_snapshot(filename)

        * New in v1.19.0

        PDF only: Saves a "snapshot" of the document. This is a PDF document with a special, incremental-save format compatible with journalling -- therefore no save options are available. Saving a snapshot is not possible for new documents.

        :arg str,Path,fp filename: the file to write the snapshot to: a file path string, a `pathlib.Path` or a file object (its `name` is used). Must not be the document's own file name.

        This is a normal PDF document with no usage restrictions whatsoever. If it is not being changed in any way, it can be used together with its journal to undo / redo operations or continue updating.


    .. method:: apply_css(css, append=True)

        * New in v1.28.0

        Apply CSS styles to the document. This is a global operation, which means that the styles will be applied to all pages and all elements of the document. The CSS syntax is the same as for HTML documents, but only a subset of CSS properties is supported.

        :arg str css: a string containing the CSS styles to be applied.
        :arg bool append: whether to append the new styles to existing ones (if any) or to replace them.

        .. note:: This method is primarily intended for use with :ref:`Markdown documents <Markdown_to_PDF>`.




    .. attribute:: outline

    Contains the first :ref:`Outline` entry of the document (or `None`). Can be used as a starting point to walk through all outline items. Accessing this property for encrypted, not authenticated documents will raise an *AttributeError*.

    :type: :ref:`Outline`

    .. attribute:: is_closed

    ``False`` if document is still open. If closed, most other attributes and methods will have been deleted / disabled. In addition, :ref:`Page` objects referring to this document (i.e. created with :meth:`Document.load_page`) and their dependent objects will no longer be usable. For reference purposes, :attr:`Document.name` still exists and will contain the filename of the original document (if applicable).

    :type: bool

    .. attribute:: is_dirty

    ``True`` if this is a PDF document and contains unsaved changes, else ``False``.

    :type: bool

    .. attribute:: is_pdf

    ``True`` if this is a PDF document, else ``False``.

    :type: bool

    .. attribute:: is_form_pdf

    ``False`` if this is not a PDF or has no form fields, otherwise the number of root form fields (fields with no ancestors).

    *(Changed in v1.16.4)* Returns the total number of (root) form fields.

    :type: bool,int

    .. attribute:: is_reflowable

    ``True`` if document has a variable page layout (like e-books, HTML or Markdown). In this case you can set the desired page dimensions during document creation (open) or via method :meth:`layout`.

    :type: bool

    .. attribute:: is_repaired

    * New in v1.18.2

    ``True`` if PDF has been repaired during open (because of major structure issues). Always ``False`` for non-PDF documents. If true, more details have been stored in `TOOLS.mupdf_warnings()`, and :meth:`Document.can_save_incrementally` will return ``False``.

    :type: bool

    .. attribute:: is_fast_webaccess

    * New in v1.22.2

    ``True`` if PDF is in linearized format. ``False`` for non-PDF documents.

    :type: bool

    .. attribute:: markinfo

    * New in v1.22.2

    A dictionary indicating the `/MarkInfo` value. If not specified, the empty dictionary is returned. If not a PDF, `None` is returned.

    :type: dict

    .. attribute:: pagemode

    * New in v1.22.2

    A string containing the `/PageMode` value. If not specified, the default "UseNone" is returned. If not a PDF, `None` is returned.

    :type: str

    .. attribute:: pagelayout

    * New in v1.22.2

    A string containing the `/PageLayout` value. If not specified, the default "SinglePage" is returned. If not a PDF, `None` is returned.

    :type: str

    .. attribute:: version_count

    * New in v1.22.2

    An integer counting the number of versions present in the document. Zero if not a PDF, otherwise the number of incremental saves plus one.

    :type: int

    .. attribute:: needs_pass

    Indicates whether the document is password-protected against access. This indicator remains unchanged -- **even after the document has been authenticated**. Precludes incremental saves if true.

    :type: bool

    .. attribute:: is_encrypted

    This indicator initially equals :attr:`Document.needs_pass`. After successful authentication, it is set to ``False`` to reflect the situation.

    :type: bool

    .. attribute:: permissions

    Contains the permissions to access the document after authenticating with the user password.
    This is an integer containing bool values in respective bit positions.

    For example, if *doc.permissions & pymupdf.PDF_PERM_MODIFY > 0*,
    you may change the document.

    :type: int

    Also see:

    * `Document.authenticate()`
    * `PermissionCodes`

    |history_begin|

    * Changed in v1.16.0: This is now an integer comprised of bit indicators. Was a dictionary previously.
    
    |history_end|

    .. attribute:: metadata

    Contains the document's meta data as a Python dictionary or `None` (if *is_encrypted=True* and *needPass=True*). Keys are *format*, *encryption*, *title*, *author*, *subject*, *keywords*, *creator*, *producer*, *creationDate*, *modDate*, *trapped*. All item values are strings or `None`.

    Except *format* and *encryption*, for PDF documents, the key names correspond in an obvious way to the PDF keys */Creator*, */Producer*, */CreationDate*, */ModDate*, */Title*, */Author*, */Subject*, */Trapped* and */Keywords* respectively.

    - *format* contains the document format (e.g. 'PDF-1.6', 'XPS', 'EPUB').

    - *encryption* either contains `None` (no encryption), or a string naming an encryption method (e.g. *'Standard V4 R4 128-bit RC4'*). Note that an encryption method may be specified **even if** *needs_pass=False*. In such cases not all permissions will probably have been granted. Check :attr:`Document.permissions` for details.

    - If the date fields contain valid data (which need not be the case at all!), they are strings in the PDF-specific timestamp format "D:<TS><TZ>", where

        - <TS> is the 12 character ISO timestamp *YYYYMMDDhhmmss* (*YYYY* - year, *MM* - month, *DD* - day, *hh* - hour, *mm* - minute, *ss* - second), and

        - <TZ> is a time zone value (time interval relative to GMT) containing a sign ('+' or '-'), the hour (*hh*), and the minute (*'mm'*, note the apostrophes!).

    - A Paraguayan value might hence look like *D:20150415131602-04'00'*, which corresponds to the timestamp April 15, 2015, at 1:16:02 pm local time Asuncion.

    :type: dict

    .. Attribute:: name

    Contains the *filename* or *filetype* value with which *Document* was created.

    :type: str

    .. Attribute:: page_count

    Contains the number of pages of the document. May return 0 for documents with no pages. Function `len(doc)` will also deliver this result.

    :type: int

    .. Attribute:: chapter_count

    * New in v1.17.0

    Contains the number of chapters in the document. Always at least 1. Relevant only for document types with chapter support (EPUB currently). Other documents will return 1.

    :type: int

    .. Attribute:: last_location

    * New in v1.17.0

    Contains (chapter, pno) of the document's last page. Relevant only for document types with chapter support (EPUB currently). Other documents will return `(0, page_count - 1)` and `(0, -1)` if it has no pages.

    :type: int

    .. Attribute:: FormFonts

    A list of form field font names defined in the */AcroForm* object. `None` if not a PDF.

    :type: list

.. NOTE:: For methods that change the structure of a PDF (:meth:`insert_pdf`, :meth:`select`, :meth:`copy_page`, :meth:`delete_page` and others), be aware that objects or properties in your program may have been invalidated or orphaned. Examples are :ref:`Page` objects and their children (links, annotations, widgets), variables holding old page counts, tables of content and the like. Remember to keep such variables up to date or delete orphaned objects. Also refer to :ref:`ReferenialIntegrity`.

:meth:`set_metadata` Example
-------------------------------
Clear metadata information. If you do this out of privacy / data protection concerns, make sure you save the document as a new file with *garbage > 0*. Only then the old */Info* object will also be physically removed from the file. In this case, you may also want to clear any XML metadata inserted by several PDF editors:

>>> import pymupdf
>>> doc=pymupdf.open("pymupdf.pdf")
>>> doc.metadata             # look at what we currently have
{'producer': 'rst2pdf, reportlab', 'format': 'PDF 1.4', 'encryption': None, 'author':
'Jorj X. McKie', 'modDate': "D:20160611145816-04'00'", 'keywords': 'PDF, XPS, EPUB, CBZ',
'title': 'The PyMuPDF Documentation', 'creationDate': "D:20160611145816-04'00'",
'creator': 'sphinx', 'subject': 'PyMuPDF 1.9.1'}
>>> doc.set_metadata({})      # clear all fields
>>> doc.metadata             # look again to show what happened
{'producer': 'none', 'format': 'PDF 1.4', 'encryption': None, 'author': 'none',
'modDate': 'none', 'keywords': 'none', 'title': 'none', 'creationDate': 'none',
'creator': 'none', 'subject': 'none'}
>>> doc.del_xml_metadata()    # clear any XML metadata
>>> doc.save("anonymous.pdf", garbage = 4)       # save anonymized doc

:meth:`set_toc` Demonstration
----------------------------------
This shows how to modify or add a table of contents. Also have a look at `import.py <https://github.com/pymupdf/PyMuPDF-Utilities/blob/master/examples/import-toc/import.py>`_ and `export.py <https://github.com/pymupdf/PyMuPDF-Utilities/tree/master/examples/export-toc/export.py>`_ in the examples directory.

>>> import pymupdf
>>> doc = pymupdf.open("test.pdf")
>>> toc = doc.get_toc()
>>> for t in toc: print(t)                           # show what we have
[1, 'The PyMuPDF Documentation', 1]
[2, 'Introduction', 1]
[3, 'Note on the Name fitz', 1]
[3, 'License', 1]
>>> toc[1][1] += " modified by set_toc"               # modify something
>>> doc.set_toc(toc)                                  # replace outline tree
3                                                    # number of bookmarks inserted
>>> for t in doc.get_toc(): print(t)                  # demonstrate it worked
[1, 'The PyMuPDF Documentation', 1]
[2, 'Introduction modified by set_toc', 1]            # <<< this has changed
[3, 'Note on the Name fitz', 1]
[3, 'License', 1]

:meth:`insert_pdf` Examples
----------------------------
**(1) Concatenate two documents including their TOCs:**

>>> doc1 = pymupdf.open("file1.pdf")          # must be a PDF
>>> doc2 = pymupdf.open("file2.pdf")          # must be a PDF
>>> pages1 = len(doc1)                     # save doc1's page count
>>> toc1 = doc1.get_toc(False)     # save TOC 1
>>> toc2 = doc2.get_toc(False)     # save TOC 2
>>> doc1.insert_pdf(doc2)                   # doc2 at end of doc1
>>> for t in toc2:                         # increase toc2 page numbers
        t[2] += pages1                     # by old len(doc1)
>>> doc1.set_toc(toc1 + toc2)               # now result has total TOC

Obviously, similar ways can be found in more general situations. Just make sure that hierarchy levels in a row do not increase by more than one. Inserting dummy bookmarks before and after *toc2* segments would heal such cases. A ready-to-use GUI (wxPython) solution can be found in script `join.py <https://github.com/pymupdf/PyMuPDF-Utilities/blob/master/examples/join-documents/join.py>`_ of the examples directory.

**(2) More examples:**

>>> # insert 5 pages of doc2, where its page 21 becomes page 15 in doc1
>>> doc1.insert_pdf(doc2, from_page=21, to_page=25, start_at=15)

>>> # same example, but pages are rotated and copied in reverse order
>>> doc1.insert_pdf(doc2, from_page=25, to_page=21, start_at=15, rotate=90)

>>> # put copied pages in front of doc1
>>> doc1.insert_pdf(doc2, from_page=21, to_page=25, start_at=0)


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


Other Examples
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

**Rotate all pages of a PDF:**

>>> for page in doc: page.set_rotation(90)

.. rubric:: Footnotes

.. [#f1] Content streams describe what (e.g. text or images) appears where and how on a page. PDF uses a specialized mini language similar to PostScript to do this (pp. 643 in :ref:`AdobeManual`), which gets interpreted when a page is loaded.

.. [#f2] However, you **can** use :meth:`Document.get_toc` and :meth:`Page.get_links` (which are available for all document types) and copy this information over to the output PDF. See demo `convert.py <https://github.com/pymupdf/PyMuPDF-Utilities/blob/master/examples/convert-document/convert.py>`_.

.. [#f3] For applicable (EPUB) document types, loading a page via its absolute number may result in layouting a large part of the document, before the page can be accessed. To avoid this performance impact, prefer chapter-based access. Use convenience methods and attributes :meth:`Document.next_location`, :meth:`Document.prev_location` and :attr:`Document.last_location` for maintaining a high level of coding efficiency.

.. [#f4] These parameters cause separate handling of stream categories: use it together with `expand` to restrict decompression to streams other than images / fontfiles.

.. [#f5] Examples for "Form XObjects" are created by :meth:`Page.show_pdf_page`.

.. [#f6] For a ``False`` the **complete document** must be scanned. Both methods **do not load pages,** but only scan object definitions. This makes them at least 10 times faster than application-level loops (where total response time roughly equals the time for loading all pages). For the :ref:`AdobeManual` (756 pages) and the Pandas documentation (over 3070 pages) -- both have no annotations -- the method needs about 11 ms for the answer ``False``. So response times will probably become significant only well beyond this order of magnitude.

.. [#f7] This only works under certain conditions. For example, if there is normal text covered by some image on top of it, then this is undetectable and the respective text is **not** removed. Similar is true for white text on white background, and so on.

.. include:: ../footer.rst
