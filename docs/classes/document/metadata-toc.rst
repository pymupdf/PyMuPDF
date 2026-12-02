.. include:: ../../header.rst

.. raw:: html

    <script>
        document.getElementById("headerSearchWidget").action = '../../search.html';
    </script>


.. _Document_Metadata:

=========================================================
Document: metadata, table of contents and viewer settings
=========================================================

.. highlight:: python

Methods and attributes of :ref:`Document` for reading and changing the document metadata, the XML metadata, the table of contents (outline / bookmarks), named destinations, and how a PDF viewer should open the document.

For the other :ref:`Document` methods and attributes, see :doc:`index`.


Metadata
--------

Standard and XML metadata.

.. class:: Document
    :no-index:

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


    .. method:: xref_xml_metadata()

        * New in v1.16.8

        PDF only: Return the :data:`xref` of the document's XML metadata.


Table of contents
-----------------

Read and change the outline (bookmarks).

.. class:: Document
    :no-index:

    .. attribute:: outline

    Contains the first :ref:`Outline` entry of the document (or `None`). Can be used as a starting point to walk through all outline items. Accessing this property for encrypted, not authenticated documents will raise an *AttributeError*.

    :type: :ref:`Outline`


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


    .. method:: del_toc_item(idx)

        * New in v1.17.7
        * Changed in v1.18.14: no longer remove the item's text, but show it grayed-out.

        PDF only: Remove this TOC item. This is a high-speed method, which **disables** the respective item, but leaves the overall TOC structure intact. Physically, the item still exists in the TOC tree, but is shown grayed-out and will no longer point to any destination.

        This also implies that you can reassign the item to a new destination using :meth:`Document.set_toc_item`, when required.

        :arg int idx: the index of the item in list :meth:`Document.get_toc`.


    .. method:: get_outline_xrefs()

        PDF only: Return the :data:`xref` numbers of all outline (TOC) items. This is mainly used for internal purposes.

        :rtype: list
        :returns: a list of :data:`xref` numbers, in the same sequence as the items of :meth:`Document.get_toc`. So the :data:`xref` of the TOC item with index ``idx`` is ``doc.get_outline_xrefs()[idx]``. Empty if not a PDF or if there is no outline.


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


Viewer settings
---------------

Control how a PDF viewer initially displays the document.

.. class:: Document
    :no-index:

    .. attribute:: pagelayout

    * New in v1.22.2

    A string containing the `/PageLayout` value. If not specified, the default "SinglePage" is returned. If not a PDF, `None` is returned.

    :type: str


    .. method:: set_pagelayout(pagelayout)

        * New in v1.22.2

        PDF only: Set the `/PageLayout`.

        :arg str pagelayout: one of the strings "SinglePage", "OneColumn", "TwoColumnLeft", "TwoColumnRight", "TwoPageLeft", "TwoPageRight". Lower case is supported.


    .. attribute:: pagemode

    * New in v1.22.2

    A string containing the `/PageMode` value. If not specified, the default "UseNone" is returned. If not a PDF, `None` is returned.

    :type: str


    .. method:: set_pagemode(pagemode)

        * New in v1.22.2

        PDF only: Set the `/PageMode`.

        :arg str pagemode: one of the strings "UseNone", "UseOutlines", "UseThumbs", "FullScreen", "UseOC", "UseAttachments". Lower case is supported.


    .. attribute:: markinfo

    * New in v1.22.2

    A dictionary indicating the `/MarkInfo` value. If not specified, the empty dictionary is returned. If not a PDF, `None` is returned.

    :type: dict


    .. method:: set_markinfo(markinfo)

        * New in v1.22.2

        PDF only: Set the `/MarkInfo` values.

        :arg dict markinfo: a dictionary like this one: `{"Marked": False, "UserProperties": False, "Suspects": False}`. This dictionary contains information about the usage of Tagged PDF conventions. For details please see the `PDF specifications <https://opensource.adobe.com/dc-acrobat-sdk-docs/standards/pdfstandards/pdf/PDF32000_2008.pdf>`_.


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


.. include:: ../../footer.rst
