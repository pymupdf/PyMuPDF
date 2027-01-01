.. include:: ../header.rst


OCR Plugins
======================

With Layout enabled, full PyMuPDF 2.4 selects MuOCR automatically.
The bundled reader uses a fixed dictionary. If you need language selection,
pass an explicit ``ocr_function`` that supports it.

The following external plugins are optional.

============== ========================= =================================================================================
Plugin Name    Engines                   Description
============== ========================= =================================================================================
rapidocr_api   RapidOCR                  Uses RapidOCR for both text **detection** and text **recognition**
paddleocr_api  PaddleOCR                 Uses PaddleOCR for both text **detection** and text **recognition**
tesseract_api  Tesseract OCR             Uses Tesseract OCR for both text **detection** and text **recognition**
rapidtess_api  RapidOCR + Tesseract OCR  Uses RapidOCR for text **detection** and Tesseract OCR for text **recognition**
paddletess_api PaddleOCR + Tesseract OCR Uses PaddleOCR for text **detection** and Tesseract OCR for text **recognition**
============== ========================= =================================================================================

An explicit callback takes precedence over the built-in reader.
An external plugin may require extra packages such as OpenCV or ONNX Runtime.
Installing one does not change the default reader when MuOCR is available.

Parameter `ocr_language` is passed on to the plugin. Plugins using Tesseract OCR for text **recognition** pass it on to Tesseract. Plugin `rapidocr_api` uses it to select a RapidOCR recognition model for some languages, see :ref:`OCR Language Support <ocr_language_support>`.

How Hybrid OCR Works
--------------------

The supplied OCR plugins use a hybrid approach.

1. Each page is cleaned from any existing standard text content.
2. The remaining page is rendered as an image and passed to the OCR engine for text detection and recognition.
3. Only the detected text is inserted back into the original page as standard text content.

In this way, all original content (text and other elements) is preserved and only **augmented** with the newly recognized text. This allows for a more accurate and complete text extraction while also preserving the original document structure and formatting as much as possible. It also allows for a more efficient OCR processing since only the non-extractable text is processed by the OCR engine. This can significantly reduce the overall processing time.

It also increases the chances for a successful layout detection, because other original content like vectors remain intact and will not be rendered to pixels.

Selecting an External Plugin
----------------------------

Pass the plugin's ``exec_ocr`` function as ``ocr_function`` to override
MuOCR. Layout still selects the pages that need OCR.

RapidOCR
~~~~~~~~~

If `RapidOCR <https://github.com/RapidAI/RapidOCR?tab=readme-ov-file>`_ and the RapidOCR ONNX Runtime are available, you can use a pre-made callable OCR function for it, which is provided in the ``pymupdf4llm.ocr`` module as ``rapidocr_api.exec_ocr``.

.. code-block:: python

    import pymupdf4llm
    from pymupdf4llm.ocr import rapidocr_api

    my_ocr_function = rapidocr_api.exec_ocr

    # Use my_ocr_function as the OCR function in PyMuPDF4LLM
    md_text = pymupdf4llm.to_markdown("input.pdf", ocr_function=my_ocr_function)


RapidOCR & Tesseract Side-by-Side
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

If you want to use both OCR engines side-by-side, you can do so by implementing a custom OCR function which calls both OCR engines — one for bbox recognition (RapidOCR) and the other for text recognition (Tesseract) — and then combines their results.

This pre-made callable OCR function can be found in the ``pymupdf4llm.ocr`` module as ``rapidtess_api.exec_ocr()``.

**Example**

.. code-block:: python

   import pymupdf4llm
   from pymupdf4llm.ocr import rapidtess_api

   md = pymupdf4llm.to_markdown(
       "input.pdf", ocr_function=rapidtess_api.exec_ocr
   )

.. list-table::
   :header-rows: 1
   :widths: 35 25 40

   * - Adaptor
     - Engines
     - Notes
   * - ``rapidocr_api.exec_ocr``
     - RapidOCR
     - Requires RapidOCR and ONNX Runtime
   * - ``rapidtess_api.exec_ocr``
     - RapidOCR & Tesseract
     - Better accuracy for bounding box detection and text recognition


Providing your Own Plugin
-------------------------

If you want to use your own OCR function, you can do so as follows::

    import pymupdf4llm

    def my_ocr_function(page, pixmap=None, dpi=300, language="eng", keep_ocr_text=False):
        # Your OCR implementation here
        return None

    # Use my_ocr_function as the OCR function in PyMuPDF4LLM
    md_text = pymupdf4llm.to_markdown("input.pdf", ocr_function=my_ocr_function)

Your plugin must accept the ``page`` parameter which is a PyMuPDF Page object, and the keyword parameters ``dpi``, ``language`` and ``keep_ocr_text``. The plugin must create (or extend) the text of the passed-in page object by simply inserting text (using any of PyMuPDF's text insertion methods). No return values expected.

Be prepared to accept ``None`` or a PyMuPDF Pixmap object as the `pixmap` parameter, which is the rendered image of the page if provided. Parameters ``dpi`` and ``language`` are passed through from the respective function parameters.


Selecting Pages for OCR
------------------------

Usually in document processing, the vast majority of pages contain extractable text and do not require OCR. PyMuPDF4LLM contains logic that analyzes the content based on a number of criteria including (but not restricted to) the following:

* Presence of extractable and legible (!) text
* Presence of images that appear to contain text
* Presence of vector graphics that simulate text
* Presence of text generated by previous OCR activities

To inspect a page using the original page-level OCR classifier, call the following helper::

    from pymupdf4llm.helpers.utils import analyze_page

    analysis = analyze_page(page)

The result ``analysis`` is a dictionary with the following keys and values. The area-related float values are computed as fractions of the total covered area.

* "covered": pymupdf.Rect, page area covered by content
* "img_joins": float, fraction of area of the joined images
* "img_area": float, fraction of **sum** of image area sizes
* "txt_joins": float, fraction of area of the joined text spans
* "txt_area": float, fraction of **sum** of text span bbox area sizes
* "vec_joins": float, fraction of area of the joined vector characters
* "vec_area": float, fraction of **sum** of vector character area sizes
* "chars_total": int, count of visible characters
* "chars_bad": int, count of Replacement Unicode characters
* "ocr_spans": int, count: text spans with ignored text (render mode 3)
* "img_var": float, area-weighted image variance
* "img_edges": float, area-weighted image edge energy
* "vec_suspicious": int, minimum number of suspected vector-based glyphs
* "reason": str, reason for the OCR decision, else ``None``
* "needs_ocr": bool, OCR decision (recommendation)

The reason is one of the following values:
* "chars_bad": more than 10% of all characters are illegible (i.e. Replacement Unicode characters)
* "ocr_spans": there exist text spans created from previous OCR executions (render mode 3)
* "vec_text": there exist suspected vector-based glyphs
* "img_text": there exist images which (probably) contain recognizable text

The standalone ``analyze_page(page)`` helper keeps the original ONNX
classifier and its probability output. Install its optional runtime before
using classification::

    python -m pip install "pymupdf[ort]"

For page statistics alone, ``analyze_page(page, classify=False)`` skips the
classifier. Automatic ViGraph conversion uses its own selective OCR path
and can make a different decision on the same page. Neither this conversion
nor built-in MuOCR requires the extra.

To apply the original classifier inside a custom plugin, install the
``ort`` extra and the plugin's dependencies. The example below requests
OCR while keeping existing OCR layers and lets the callback apply an
additional check before invoking RapidOCR.

.. code-block:: python

    import pymupdf4llm
    from pymupdf4llm.ocr import OCRMode, rapidocr_api
    from pymupdf4llm.helpers.utils import analyze_page

    def my_ocr_function(page, pixmap=None, dpi=300, language="eng", keep_ocr_text=False):
        analysis = analyze_page(page)
        if analysis["needs_ocr"] and not analysis["ocr_spans"]:
            rapidocr_api.exec_ocr(page, pixmap=pixmap, dpi=dpi, language=language)

    md_text = pymupdf4llm.to_markdown(
        "input.pdf", use_ocr=OCRMode.FORCE_KEEP_OLD, ocr_function=my_ocr_function
    )

.. include:: ../footer.rst
