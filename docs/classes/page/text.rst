.. include:: ../../header.rst

.. raw:: html

    <script>
        document.getElementById("headerSearchWidget").action = '../../search.html';
    </script>


.. _Page_Text:

===================================
Page: extracting and searching text
===================================

.. highlight:: python

Methods of :ref:`Page` for extracting text in many formats (plain text, words, blocks, dictionaries, HTML, XML), creating a :ref:`TextPage` (optionally with OCR), and searching for text.

For the other :ref:`Page` methods and attributes, see :doc:`index`.


Extracting text
---------------

.. class:: Page
   :no-index:

   .. index::
      pair: blocks; Page.get_text
      pair: dict; Page.get_text
      pair: clip; Page.get_text
      pair: flags; Page.get_text
      pair: html; Page.get_text
      pair: json; Page.get_text
      pair: rawdict; Page.get_text
      pair: text; Page.get_text
      pair: words; Page.get_text
      pair: xhtml; Page.get_text
      pair: xml; Page.get_text
      pair: textpage; Page.get_text
      pair: sort; Page.get_text
      pair: delimiters; Page.get_text

   .. method:: get_text(option="text", *, clip=None, flags=None, textpage=None, sort=False, delimiters=None, tolerance=3)

      Retrieves the content of a page in a variety of formats. Depending on the ``flags`` value, this may include text, images and several other object types. The method is a wrapper for multiple :ref:`TextPage` methods by choosing the output option `option` as follows:

      * "text" -- :meth:`TextPage.extractTEXT`, default. Always includes **text only.**
      * "blocks" -- :meth:`TextPage.extractBLOCKS`. Includes text and **may** include image meta information.
      * "words" -- :meth:`TextPage.extractWORDS`. Always includes **text only.**
      * "html" -- :meth:`TextPage.extractHTML`. May include text and images.
      * "xhtml" -- :meth:`TextPage.extractXHTML`. May include text and images.
      * "xml" -- :meth:`TextPage.extractXML`. Always includes **text only.**
      * "dict" -- :meth:`TextPage.extractDICT`. May include text and images.
      * "json" -- :meth:`TextPage.extractJSON`. May include text and images.
      * "rawdict" -- :meth:`TextPage.extractRAWDICT`. May include text and images.
      * "rawjson" -- :meth:`TextPage.extractRAWJSON`. May include text and images.

      :arg str option: A string indicating the requested format, one of the above. A mixture of upper and lower case is supported.

      :arg rect-like clip: restrict the extraction to this rectangle. If ``None`` (default), the visible part of the page is taken. Any content (text, images) that is **not fully contained** in ``clip`` will be completely omitted. To avoid clipping altogether use ``clip=pymupdf.INFINITE_RECT()``. Only then the extraction will contain all items. This parameter has **no effect** on options "html", "xhtml" and "xml".

      :arg int flags: indicator bits to control whether to include images or how text should be handled with respect to white spaces and :data:`ligatures`. See :ref:`TextPreserve` for available indicators and :ref:`text_extraction_flags` for default settings. (New in v1.16.2)

      :arg textpage: use a previously created :ref:`TextPage`. This reduces execution time **very significantly:** by more than 50% and up to 95%, depending on the extraction option. If specified, the 'flags' and 'clip' arguments are ignored, because they are textpage-only properties. If omitted, a new, temporary textpage will be created.

      :arg bool sort: sort the output by vertical, then horizontal coordinates. In many cases, this should suffice to generate a "natural" reading order. Has no effect on (X)HTML and XML. For options "blocks", "dict", "json", "rawdict", "rawjson", sorting happens by coordinates `(y1, x0)` of the respective block bbox. For options "words" and "text", the text lines are completely re-synthesized to follow the reading sequence and appearance in the document -- which even establishes the original layout to some extent.

      :arg str delimiters: use these characters as *additional* word separators with the "words" output option (ignored otherwise). By default, all white spaces (including non-breaking space `0xA0`) indicate start and end of a word. Now you can specify more characters causing this. For instance, the default will return `"john.doe@outlook.com"` as **one** word. If you specify `delimiters="@."` then the **four** words `"john"`, `"doe"`, `"outlook"`, `"com"` will be returned. Other possible uses include ignoring punctuation characters `delimiters=string.punctuation`. The "word" strings will not contain any delimiting character. (New in v1.23.5)

      :arg float tolerance: only used for option "text" with `sort=True`: words are considered to be on the same line if their top or bottom coordinates differ by no more than this value. Default is 3.

      :rtype: *str, list, dict*
      :returns: The page's content as a string, a list or a dictionary. Refer to the corresponding :ref:`TextPage` method for details.

      .. note::

        1. You can use this method as a **document conversion tool** from :ref:`any supported document type<Supported_File_Types>` to one of TEXT, HTML, XHTML or XML documents.
        2. The inclusion of text via the *clip* parameter is decided on a by-character level: a character becomes part of the output, if its bbox is contained in `clip`. This **deviates** from the algorithm used in redaction annotations: a character will be **removed if its bbox intersects** any redaction annotation.

      |history_begin|

      * Changed in v1.19.0: added `textpage` parameter
      * Changed in v1.19.1: added `sort` parameter
      * Changed in v1.19.6: added new constants for defining default flags per method.
      * Changed in v1.23.5: added `delimiters` parameter
      * Changed in v1.24.11: changed the effect of `sort_True` for "text" and "words" to closely follow natural reading sequence.

      |history_end|


   .. index::
      pair: rect; get_textbox
      pair: textpage; get_textbox

   .. method:: get_textbox(rect, textpage=None)

      Retrieve the text contained in a rectangle.

      :arg rect-like rect: rect-like.
      :arg textpage: a :ref:`TextPage` to use. If omitted, a new, temporary textpage will be created.

      :returns: a string with interspersed linebreaks where necessary. It is based on dedicated code (changed in v1.19.0). A typical use is checking the result of :meth:`Page.search_for`:

        >>> rl = page.search_for("currency:")
        >>> page.get_textbox(rl[0])
        'Currency:'
        >>>

      |history_begin|

      * New in v1.17.7
      * Changed in v1.19.0: add `textpage` parameter

      |history_end|


   .. index::
      pair: flags; get_textpage
      pair: clip; get_textpage

   .. method:: get_textpage(clip=None, flags=0, matrix=None)

      Create a :ref:`TextPage` for the page.

      :arg int flags: indicator bits controlling the content available for subsequent text extractions and searches -- see the parameter of :meth:`Page.get_text`.

      :arg rect-like clip: restrict extracted text to this area. (New in v1.17.7)

      :arg matrix_like matrix: a matrix applied to the page when creating the text page. Default (``None``) is the identity matrix, so coordinates are in page units.

      :returns: :ref:`TextPage`

      |history_begin|

      * New in v1.16.5
      * Changed in v1.17.7: introduced `clip` parameter.

      |history_end|


   .. index::
      pair: flags; get_textpage_ocr
      pair: language; get_textpage_ocr
      pair: dpi; get_textpage_ocr
      pair: full; get_textpage_ocr
      pair: tessdata; get_textpage_ocr

   .. method:: get_textpage_ocr(flags=0, language="eng", dpi=72, full=False, tessdata=None)

      **Optical Character Recognition** (**OCR**) technology can be used to extract text data for pages where text is in raster image or vector graphic format. Use this method to **OCR** a page for subsequent text extraction.

      This method returns a :ref:`TextPage` for the page that includes OCRed text. MuPDF will invoke Tesseract-OCR if this method is used.

      :arg int flags: indicator bits controlling the content available for subsequent test extractions and searches -- see the parameter of :meth:`Page.get_text`.
      :arg str language: the expected language(s). Use "+"-separated values if multiple languages are expected, "eng+spa" for English and Spanish.
      :arg int dpi: the desired resolution in dots per inch. Influences recognition quality (and execution time).
      :arg bool full: whether to OCR the full page, or only page areas that contain no legible text.
      :arg str tessdata: The name of Tesseract's language support folder `tessdata`. If omitted, the name is determined using function :meth:`get_tessdata`.

      .. note:: This method does **not** support a clip parameter -- OCR (full or partial) will always happen for the complete page rectangle.

      :returns:

         a :ref:`TextPage`. Execution may be significantly longer than :meth:`Page.get_textpage`.

      For ``full=True`` OCR, **all text** will have the font "GlyphLessFont" from Tesseract. In case of partial OCR (``full=False``), legible normal text will keep its properties, and only recognized text will have the GlyphLessFont.

      Recognized / OCR text will follow (legible) normal text for partial OCR and will thus not be in reading order. Establishing reading order is -- as always -- your responsibility.

      .. note::

         Text extraction results, including any OCR, are stored in the returned :ref:`TextPage`. To access them, you must use the ``textpage`` parameter in all subsequent text extraction and search methods.

         `This Jupyter notebook <https://github.com/pymupdf/PyMuPDF-Utilities/blob/master/jupyter-notebooks/partial-ocr.ipynb>`_ walks through an example for using OCR textpages.

      |history_begin|

      * New in v.1.19.0
      * Changed in v1.19.1: support full and partial OCRing a page.
      * changed in v1.27.2: For partial OCR, **all** page areas outside legible text are now OCRed, not just those within images. This means that OCR will now also be performed for vector graphics, and for text containing illegible characters.

      |history_end|


Searching text
--------------

.. class:: Page
   :no-index:

   .. index::
      pair: flags; search_for
      pair: quads; search_for
      pair: clip; search_for
      pair: textpage; search_for

   .. method:: search_for(text, *, clip=None, quads=False, flags=TEXT_DEHYPHENATE | TEXT_PRESERVE_WHITESPACE | TEXT_PRESERVE_LIGATURES | TEXT_MEDIABOX_CLIP, textpage=None)

      Search for *text* on a page. Wrapper for :meth:`TextPage.search`.

      :arg str text: Text to search for. May contain spaces. Upper / lower case is ignored, but only works for ASCII characters: For example, "COMPÉTENCES" will not be found if text is "compétences" -- "compÉtences" however will. Similar is true for German umlauts and the like.
      :arg rect_like clip: only search within this area. (New in v1.18.2)
      :arg bool quads: Return object type :ref:`Quad` instead of :ref:`Rect`.
      :arg int flags: Control the data extracted by the underlying :ref:`TextPage`. By default, ligatures and white spaces are kept, and hyphenation [#f8]_ is detected.
      :arg textpage: use a previously created :ref:`TextPage`. This reduces execution time **significantly.** If specified, the 'flags' and 'clip' arguments are ignored. If omitted, a temporary textpage will be created. (New in v1.19.0)

      :rtype: list

      :returns:

        A list of :ref:`Rect` or  :ref:`Quad` objects, each of which  -- **normally!** -- surrounds one occurrence of *text*. **However:** if parts of *text* occur on more than one line, then a separate item is generated for each these parts. So, if `text = "search string"`, two rectangles may be generated.

        |history_begin|

        Changes in v1.18.2:

        * There no longer is a limit on the list length (removal of the `hit_max` parameter).
        * If a word is **hyphenated** at a line break, it will still be found. E.g. the text "method" will be found even if hyphenated as "meth-od" at a line break, and two rectangles will be returned: one surrounding "meth" (without the hyphen) and another one surrounding "od".

        |history_end|

      .. note:: The method supports multi-line text marker annotations: you can use the full returned list as **one single** parameter for creating the annotation.

      .. caution::

         * There is a tricky aspect: the search logic regards **contiguous multiple occurrences** of *text* as one: assuming *text* is "abc", and the page contains "abc" and "abcabc", then only **two** rectangles will be returned, one for "abc", and a second one for "abcabc".
         * You can always use :meth:`Page.get_textbox` to check what text actually is being surrounded by each rectangle.

      .. note:: A feature repeatedly asked for is supporting **regular expressions** when specifying the `"text"` string: **There is no way to do this.** If you need something in that direction, first extract text in the desired format and then subselect the result by matching with some regex pattern. Here is an example for matching words::

         >>> pattern = re.compile(r"...")  # the regex pattern
         >>> words = page.get_text("words")  # extract words on page
         >>> matches = [w for w in words if pattern.search(w[4])]

         The `matches` list will contain the words matching the given pattern. In the same way you can select `span["text"]` from the output of `page.get_text("dict")`.

      |history_begin|

      * Changed in v1.18.2: added `clip` parameter. Remove `hit_max` parameter. Add default "dehyphenate".
      * Changed in v1.19.0: added `textpage` parameter.

      |history_end|


   .. method:: search_for_fuzzy(needle, *, max_edits, clip=None, textpage=None)

      Search for approximate occurrences of *needle*, using Levenshtein edit
      distance. No additional package is required. This is a separate Python
      implementation; :meth:`search_for` remains the faster choice for exact text.

      :arg str needle: Text to search for. Unicode case folding is applied and
         runs of whitespace become one space. Leading and trailing query
         whitespace is ignored. A hyphen followed by a line break between letters
         is removed within a text block. Other punctuation, signs and digits are
         preserved. Empty or whitespace-only queries return an empty list.
      :arg int max_edits: Required maximum number of insertions, deletions and
         substitutions. Must be non-negative and smaller than the normalized
         query length. Transposing adjacent characters costs two edits.
      :arg rect_like clip: Restrict text extraction to this rectangle.
      :arg textpage: Reuse a :ref:`TextPage` belonging to this page. As with
         :meth:`search_for`, *clip* is ignored when this is supplied. Text already
         removed or dehyphenated in this TextPage cannot be restored.
      :rtype: list[dict]
      :returns: One dictionary per selected occurrence, in extraction order:

         * ``text``: the matched original text, retaining case, punctuation and
           extracted line breaks.
         * ``distance``: the edit count after normalization, not a confidence score.
         * ``quads``: a list of :ref:`Quad` objects in unrotated page coordinates,
           one per matched span fragment. Multiple lines stay separate.

      Both exact and approximate occurrences are returned. At each candidate end,
      the earliest start with the lowest distance is retained. Overlaps are then
      resolved by lowest distance, closest length to the normalized query, and
      earliest position. Adjacent occurrences remain separate.
      Matches start and end at original character boundaries, even when case
      folding expands a character (for example, ``ß`` to ``ss``). This is
      substring search; candidates are not expanded to whole words.

      Text follows extraction order, without reconstructing columns or tables.
      OCR is not run automatically, but an existing OCR TextPage can be supplied.
      Exact query pieces first restrict the candidate regions. Searching with a
      positive edit budget still takes O(NM) time in the worst case for N page
      characters and M query characters, plus selection and geometry extraction.
      Reusing a TextPage avoids extraction from the PDF, but character dictionaries
      and the search representation are still constructed for each call.

      Example of falling back to approximate search::

         quads = page.search_for(quote, quads=True)
         if quads:
             page.add_highlight_annot(quads)
         else:
             for match in page.search_for_fuzzy(quote, max_edits=2):
                 print(match["text"], match["distance"])
                 page.add_highlight_annot(match["quads"])

      Approximate matches are candidates for review. An edit can change a number,
      sign or negation; a small distance does not establish equivalent meaning.

      |history_begin|

      * New in v2.2

      |history_end|


.. rubric:: Footnotes

.. [#f8] Hyphenation detection simply means that if the last character of a line is "-", it will be assumed to be a continuation character. That character will not be found by text searching with its default flag setting. Please take note, that a MuPDF *line* may not always be what you expect: words separated by overly large gaps (e.g. caused by text justification) may constitute separate MuPDF lines. If then any of these words ends with a hyphen, it will only be found by text searching if hyphenation is switched off.

.. include:: ../../footer.rst
