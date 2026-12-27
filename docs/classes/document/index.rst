.. include:: ../../header.rst

.. raw:: html

    <script>
        document.getElementById("headerSearchWidget").action = '../../search.html';
    </script>


.. _Document:

================
Document
================

Introduction
------------

.. highlight:: python

This class represents a document. It can be constructed from a file or from memory.

There is an alias :meth:`open` for this class, i.e. `pymupdf.Document(...)` and `pymupdf.open(...)` do exactly the same thing.


The :ref:`Document` API is split across these pages:

.. toctree::
   :maxdepth: 1

   conversion
   pages
   merging
   saving
   metadata-toc
   forms
   layers
   embedded-files
   journalling
   low-level
   security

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
:meth:`Document.drop_structure_tree`    PDF only: remove the logical structure tree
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
:attr:`Document.permissions`            permissions to access the document with the user password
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

        :arg str,pathlib.Path filename: A UTF-8 string or ``pathlib.Path`` object containing a file path. The document type is always determined from the file content.  The ``filetype`` parameter is ignored, except when content inspection was unsuccessful. This is regularly the case for plain text types like "txt", "html", "xml" etc. with a wrong or missing file extension.

        :arg bytes,bytearray,BytesIO stream: A memory area containing file data. The document type is always detected from the data content. The ``filetype`` parameter is ignored, except when content inspection was unsuccessful. This is regularly the case for plain text types like "txt", "html", "xml" etc.

        :arg str filetype: A string specifying the type of document. This is only ever needed when file content inspection fails. Text types like "txt", "html", "xml" etc. cannot be disambiguated by their content. When such files are provided in memory or being provided with the wrong file extension, this parameter **must** be used.

        :arg rect_like rect: A rectangle specifying the desired page size. This parameter is only meaningful for documents with a variable page layout ("reflowable" documents), like e-books, MD or HTML, and ignored otherwise. If specified, it must be a non-empty, finite rectangle with top-left coordinates (0, 0). Together with parameter :data:`fontsize`, each page will be accordingly laid out and hence also determine the number of pages.

        :arg float width: May be used together with ``height`` as an alternative to ``rect`` to specify layout information.

        :arg float height: May be used together with ``width`` as an alternative to ``rect`` to specify layout information.

        :arg float fontsize: the default :data:`fontsize` for reflowable document types. This parameter is ignored if none of the parameters ``rect`` or ``width`` and ``height`` are specified. Will be used to calculate the page layout.

        :arg Archive archive: An optional :ref:`Archive` object to use as a source for resources like fonts and images. *(New in v1.28.0)*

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


    .. method:: close()

        Release objects and space allocations associated with the document. If created from a file, also closes *filename* (releasing control to the OS). Explicitly closing a document is equivalent to deleting it, `del doc`, or assigning it to something else like `doc = None`.


    .. attribute:: is_closed

    ``False`` if document is still open. If closed, most other attributes and methods will have been deleted / disabled. In addition, :ref:`Page` objects referring to this document (i.e. created with :meth:`Document.load_page`) and their dependent objects will no longer be usable. For reference purposes, :attr:`Document.name` still exists and will contain the filename of the original document (if applicable).

    :type: bool


    .. attribute:: is_dirty

    ``True`` if this is a PDF document and contains unsaved changes, else ``False``.

    :type: bool


    .. attribute:: is_pdf

    ``True`` if this is a PDF document, else ``False``.

    :type: bool


    .. attribute:: is_reflowable

    ``True`` if document has a variable page layout (like e-books, HTML or Markdown). In this case you can set the desired page dimensions during document creation (open) or via method :meth:`layout`.

    :type: bool


    .. attribute:: is_repaired

    ``True`` if PDF has been repaired during open (because of major structure issues). Always ``False`` for non-PDF documents. If true, more details have been stored in `TOOLS.mupdf_warnings()`, and :meth:`Document.can_save_incrementally` will return ``False``.

    :type: bool


    .. attribute:: is_fast_webaccess

    * New in v1.22.2

    ``True`` if PDF is in linearized format. ``False`` for non-PDF documents.

    :type: bool


    .. attribute:: version_count

    * New in v1.22.2

    An integer counting the number of versions present in the document. Zero if not a PDF, otherwise the number of incremental saves plus one.

    :type: int


    .. Attribute:: name

    Contains the *filename* or *filetype* value with which *Document* was created.

    :type: str


.. include:: ../../footer.rst
