.. include:: ../../header.rst

.. raw:: html

    <script>
        document.getElementById("headerSearchWidget").action = '../../search.html';
    </script>


.. _Document_Pages:

===============
Document: pages
===============

.. highlight:: python

Methods and attributes of :ref:`Document` for loading, iterating, adding, deleting, copying, moving and selecting pages, for page labels, for chapter-based page locations (EPUB), and for laying out reflowable documents.

For the other :ref:`Document` methods and attributes, see :doc:`index`.


.. note::

  Starting with v1.17.0, a new page addressing mechanism for **EPUB files only** is supported. This document type is internally organized in chapters such that pages can most efficiently be found by their so-called "location". The location is a tuple *(chapter, pno)* consisting of the chapter number and the page number **in that chapter**. Both numbers are zero-based.

  While it is still possible to locate a page via its (absolute) number, doing so may mean that the complete EPUB document must be laid out before the page can be addressed. This may have a significant performance impact if the document is very large. Using the page's *(chapter, pno)* prevents this from happening.

  To maintain a consistent API, PyMuPDF supports the page *location* syntax for **all file types** -- documents without this feature simply have just one chapter. :meth:`Document.load_page` and the equivalent index access now also support a *location* argument.

  There are a number of methods for converting between page numbers and locations, for determining the chapter count, the page count per chapter, for computing the next and the previous locations, and the last page location of a document.


Loading and iterating pages
---------------------------

Get :ref:`Page` objects and basic page information.

.. class:: Document
    :no-index:

    .. Attribute:: page_count

    Contains the number of pages of the document. May return 0 for documents with no pages. Function `len(doc)` will also deliver this result.

    :type: int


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


    .. method:: reload_page(page)

        * New in v1.16.10

        PDF only: Provide a new copy of a page after finishing and updating all pending changes.

        :arg page: page object.
        :type page: :ref:`Page`

        :rtype: :ref:`Page`

        :returns: a new copy of the same page. All pending updates (e.g. to annotations or widgets) will be finalized and a fresh copy of the page will be loaded.

        .. note:: In a typical use case, a page :ref:`Pixmap` should be taken after annotations / widgets have been added or changed. To force all those changes being reflected in the page structure, this method re-instates a fresh copy while keeping the object hierarchy "document -> page -> annotations/widgets" intact.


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


Adding, deleting and rearranging pages
--------------------------------------

Change the page structure of a PDF.

.. class:: Document
    :no-index:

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


    .. method:: select(pyliste)

        PDF only: Keeps only those pages of the document whose numbers occur in the list. Empty sequences or elements outside `range(doc.page_count)` will cause a *ValueError*. For more details see remarks at the bottom or this chapter.

        :arg sequence pyliste: The sequence (see :ref:`SequenceTypes`) of page numbers (zero-based) to be included. Pages not in the sequence will be deleted (from memory) and become unavailable until the document is reopened. **Page numbers can occur multiple times and in any order:** the resulting document will reflect the sequence exactly as specified.

        .. note::

            * Page numbers in the sequence need not be unique nor be in any particular order. This makes the method a versatile utility to e.g. select only the even or the odd pages or meeting some other criteria and so forth.

            * On a technical level, the method will always create a new :data:`pagetree`.

            * When dealing with only a few pages, methods :meth:`copy_page`, :meth:`move_page`, :meth:`delete_page` are easier to use. In fact, they are also **much faster** -- by at least one order of magnitude when the document has many pages.


Page labels
-----------

Read and set the page labels of a PDF, for example "iv" or "A-12".

.. class:: Document
    :no-index:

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


    .. method:: get_page_numbers(label, only_one=False)

        * New in v 1.18.6

        PDF only: Return a list of page numbers that have the specified label -- note that labels may not be unique in a PDF. This implies a sequential search through **all page numbers** to compare their labels.

        .. note:: Implementation detail -- pages are **not loaded** for this purpose.

        :arg str label: the label to look for, e.g. "vii" (Roman number 7).
        :arg bool only_one: stop after first hit. Useful e.g. if labelling is known to be unique, or there are many pages, etc. The default will check every page number.
        :rtype: list
        :returns: list of page numbers that have this label. Empty if none found, no labels defined, etc.


Chapters and page locations
---------------------------

For document types with chapters (currently EPUB), pages can be addressed by their *(chapter, pno)* location.

.. class:: Document
    :no-index:

    .. Attribute:: chapter_count

    * New in v1.17.0

    Contains the number of chapters in the document. Always at least 1. Relevant only for document types with chapter support (EPUB currently). Other documents will return 1.

    :type: int


    .. Attribute:: last_location

    * New in v1.17.0

    Contains (chapter, pno) of the document's last page. Relevant only for document types with chapter support (EPUB currently). Other documents will return `(0, page_count - 1)` and `(0, -1)` if it has no pages.

    :type: int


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


Reflowable documents
--------------------

Lay out documents that have no fixed page size, such as e-books, HTML and Markdown.

.. class:: Document
    :no-index:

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


    .. method:: apply_css(css, append=True)

        * New in v1.28.0

        Apply CSS styles to the document. This is a global operation, which means that the styles will be applied to all pages and all elements of the document. The CSS syntax is the same as for HTML documents, but only a subset of CSS properties is supported.

        :arg str css: a string containing the CSS styles to be applied.
        :arg bool append: whether to append the new styles to existing ones (if any) or to replace them.

        .. note:: This method is primarily intended for use with :ref:`Markdown documents <Markdown_to_PDF>`.


.. NOTE:: For methods that change the structure of a PDF (:meth:`insert_pdf`, :meth:`select`, :meth:`copy_page`, :meth:`delete_page` and others), be aware that objects or properties in your program may have been invalidated or orphaned. Examples are :ref:`Page` objects and their children (links, annotations, widgets), variables holding old page counts, tables of content and the like. Remember to keep such variables up to date or delete orphaned objects. Also refer to :ref:`ReferenialIntegrity`.


Examples
----------------

**Rotate all pages of a PDF:**

>>> for page in doc: page.set_rotation(90)


.. rubric:: Footnotes

.. [#f3] For applicable (EPUB) document types, loading a page via its absolute number may result in layouting a large part of the document, before the page can be accessed. To avoid this performance impact, prefer chapter-based access. Use convenience methods and attributes :meth:`Document.next_location`, :meth:`Document.prev_location` and :attr:`Document.last_location` for maintaining a high level of coding efficiency.

.. include:: ../../footer.rst
