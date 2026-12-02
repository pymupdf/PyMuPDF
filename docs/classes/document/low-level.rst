.. include:: ../../header.rst

.. raw:: html

    <script>
        document.getElementById("headerSearchWidget").action = '../../search.html';
    </script>


.. _Document_LowLevel:

===============================
Document: low-level PDF objects
===============================

.. highlight:: python

Methods of :ref:`Document` for reading and changing PDF objects directly by their :data:`xref` number: object definitions, dictionary keys, streams, the catalog and the trailer. For a practical guide, see :doc:`../../recipes-low-level-interfaces`.

For the other :ref:`Document` methods and attributes, see :doc:`index`.


Objects and keys
----------------

.. class:: Document
    :no-index:

    .. method:: xref_object(xref, compressed=False, ascii=False)

        * New in v1.16.8
        * Changed in v1.18.10

        PDF only: Return the definition source of a PDF object.

        :arg int xref: the object's :data:`xref`. *Changed in v1.18.10:* A value of `-1` returns the PDF trailer source.
        :arg bool compressed: whether to generate a compact output with no line breaks or spaces.
        :arg bool ascii: whether to ASCII-encode binary data.

        :rtype: str
        :returns: The object definition source.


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


    .. method:: update_object(xref, text, page=None)

        * New in v1.16.8

        PDF only: Replace object definition of :data:`xref` with the provided string. The xref may also be new, in which case this instruction completes the object definition. If a page object is also given, its links and annotations will be reloaded afterwards.

        :arg int xref: :data:`xref` number.

        :arg str text: a string containing a valid PDF object definition.

        :arg page: a page object. If provided, indicates, that annotations of this page should be refreshed (reloaded) to reflect changes incurred with links and / or annotations.
        :type page: :ref:`Page`

        :returns: `None`. An exception is raised if not successful.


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


    .. method:: pdf_catalog()

        * New in v1.16.8

        PDF only: Return the :data:`xref` number of the PDF catalog (or root) object. Use that number with :meth:`Document.xref_object` to see its source.


    .. method:: pdf_trailer(compressed=False, ascii=False)

        * New in v1.16.8

        PDF only: Return the trailer source of the PDF,  which is usually located at the PDF file's end. This is :meth:`Document.xref_object` with an :data:`xref` argument of -1.

        :arg bool compressed: whether to generate a compact output with no line breaks or spaces.
        :arg bool ascii: whether to ASCII-encode binary data.

        :rtype: str


Streams
-------

.. class:: Document
    :no-index:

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


.. include:: ../../footer.rst
