
.. include:: ../header.rst

.. raw:: html

    <script>
        document.getElementById("headerSearchWidget").action = '../search.html';
    </script>

.. _ocr-index:

OCR
===

.. meta::
   :description: How automatic OCR works in PyMuPDF, when to force it, and how to swap in a different OCR engine.

Overview
-------- 

|PyMuPDF| includes built-in OCR support for scanned documents and image-based PDFs. By default, OCR runs **automatically** when needed — you don't have to opt in. For more control, you can force OCR on specific pages, disable it entirely, or swap in a different OCR engine using the adaptor interface.

Full PyMuPDF 2.4 selects MuOCR for Layout conversions by default. A caller-supplied ``ocr_function`` takes precedence.


.. _ocr-engine-comparison:

OCR Engine Comparison
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

The following historical comparison covers two external engines on the `ExtractBench <https://www.extractbench.ai/>` corpus of 370 documents. It contains no MuOCR measurements.


.. list-table::
   :header-rows: 1
   :widths: 50 50

   
   * - PyMuPDF + Tesseract
     - PyMuPDF + RapidOCR
   * - 78.31%
     - **85.20%**


These scores refer only to the external plugins tested.

.. tip::

   For optional plugins see :ref:`OCR installation <installation_ocr>`.
 
----

Hybrid OCR strategy
------------------------------------

Layout considers the native text and page content before running OCR. A mixed page may need recognition even when part of its text is usable. The built-in reader uses a fixed dictionary. For language-specific recognition, supply a plugin that supports ``ocr_language``.




Auto-OCR Behaviour
------------------

The parser checks for missing or damaged text. A page containing an image does not automatically require recognition.

.. code-block:: python

   import pymupdf

   # Layout selects pages for OCR automatically.
   doc = pymupdf.open("scanned-document.pdf")
   md_text = doc.to_markdown()

The resulting Markdown is seamless — pages extracted via OCR and pages extracted natively are combined into a single output with no distinction between them.

----

How OCR is Triggered
--------------------

With the default Layout settings, PyMuPDF4LLM checks for damaged text
and existing OCR layers. ViGraph can also flag text in images or vector
graphics, even on a page that already contains readable text. An image
alone does not trigger OCR. MuOCR reads the selected pages.

.. note::

   The built-in reader is available with the full installation. It does not
   require OpenCV, ONNX Runtime, Tesseract or RapidOCR. External plugins
   may still depend on those packages.

----

Forcing OCR
-----------

For scans that automatic selection misses, choose an OCR mode explicitly.
``FORCE_KEEP_OLD`` preserves existing OCR text. To replace it, use
``FORCE_DROP_OLD``. Restrict the conversion to specific pages with ``pages``.

.. code-block:: python

   import pymupdf
   from pymupdf4llm.ocr import OCRMode

   with pymupdf.open("document.pdf") as doc:
       md_text = doc.to_markdown(
           pages=[2, 3, 4], use_ocr=OCRMode.FORCE_KEEP_OLD
       )

The deprecated ``force_ocr=True`` option maps to ``OCRMode.FORCE_KEEP_OLD``.
Forcing OCR can increase processing time and reduce output quality.

----

Disabling OCR
-------------

To prevent OCR from running at all — even on pages with no selectable text — set ``use_ocr=False``:

.. code-block:: python

   doc = pymupdf.open("document.pdf")
   md_text = doc.to_markdown(use_ocr=False)

Pages with no selectable text will return empty strings in this mode. This is useful when you know your documents are always text-based, or when you want to handle OCR yourself in a downstream step.

----

OCR Adaptors
------------

To override MuOCR for a conversion, pass an OCR function using the examples below.

Optional Adaptors
~~~~~~~~~~~~~~~~~~


.. _rapid_ocr:

RapidOCR
^^^^^^^^

Install the external RapidOCR plugin and its dependencies before selecting ``rapidocr_api.exec_ocr``.

**Example**

.. code-block:: python

   import pymupdf
   from pymupdf4llm.ocr import rapidocr_api

   doc = pymupdf.open("document.pdf")
   md = doc.to_markdown(
       ocr_function=rapidocr_api.exec_ocr
   )

Passing this callback overrides MuOCR for that conversion.

RapidOCR & Tesseract Side-by-Side
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Use ``rapidtess_api.exec_ocr`` to detect text with RapidOCR and recognize it with Tesseract. This plugin requires both RapidOCR and Tesseract language data.

**Example**

.. code-block:: python

   import pymupdf
   from pymupdf4llm.ocr import rapidtess_api

   doc = pymupdf.open("document.pdf")
   md = doc.to_markdown(
       ocr_function=rapidtess_api.exec_ocr
   )

.. list-table::
   :header-rows: 1
   :widths: 35 25 40

   * - Adaptor
     - Engines
     - Notes
   * - ``rapidocr_api.exec_ocr``
     - RapidOCR or RapidOCR-ONNXRuntime
     - Requires RapidOCR and ONNX Runtime
   * - ``rapidtess_api.exec_ocr``
     - RapidOCR & Tesseract
     - Better accuracy for bounding box detection and text recognition


.. _ocr_custom_adaptor:

Writing a Custom Adaptor
~~~~~~~~~~~~~~~~~~~~~~~~

An OCR adaptor can be defined by passing your own Python ``ocr_function`` method which follows a protocol as follows:

.. code-block:: python

   def exec_ocr(page, dpi=300, pixmap=None, language="eng", keep_ocr_text=False):
       """
       Custom OCR function to use in place of MuOCR.

       Parameters:
       - page: The PyMuPDF page object being processed.
       - dpi: The resolution at which to render the page for OCR.
       - pixmap: An optional pre-rendered pixmap of the page, if available.
       - language: The language to be used for OCR.
       - keep_ocr_text: Whether to keep text from a previous OCR of the page.

       If a Pixmap is provided, the DPI parameter is ignored. Otherwise, an RGB
       Pixmap is created from the page at the specified DPI.
       """

       # Your custom OCR logic here.
       # The method should render the OCR'ed text onto the page
       # so that PyMuPDF can extract it as usual.

       ...

.. tip::

   Custom adaptors receive a page or image object and must render what they "see" onto the source document.
   PyMuPDF handles interpretation — your adaptor needs to handle the text recognition & rendering step.

----

.. _ocr_language_support:

OCR Language Support
--------------------

MuOCR uses a fixed dictionary. Setting ``ocr_language`` alone leaves the
reader and its dictionary unchanged. PyMuPDF4LLM passes the value to an
explicit OCR callback as ``language``.

For example, install the English and German Tesseract language data,
then select the Tesseract adaptor and combine the language codes with ``+``.

.. code-block:: python

   import pymupdf
   from pymupdf4llm.ocr import tesseract_api

   with pymupdf.open("multilingual.pdf") as doc:
       md_text = doc.to_markdown(
           ocr_function=tesseract_api.exec_ocr, ocr_language="eng+deu"
       )

Tesseract language packs must be installed separately on your system. For example, on Ubuntu:

.. code-block:: bash

   sudo apt install tesseract-ocr-deu tesseract-ocr-fra

See the page on :ref:`installing Tesseract language packs <tesseract-language-packs>` for further details.

When RapidOCR is used for text recognition (adaptor ``rapidocr_api``), no language packs are needed. The same language codes then select a RapidOCR recognition model for the following scripts:

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - Script
     - Language codes
   * - Korean
     - ``kor``
   * - Greek
     - ``ell``
   * - Cyrillic
     - ``rus``, ``ukr``, ``bel``, ``bul``, ``srp``, ``mkd``

.. code-block:: python

   doc = pymupdf.open("korean-scan.pdf")
   md_text = doc.to_markdown(ocr_language="kor")

.. note::

   RapidOCR uses one recognition model per page. If several codes are specified, the first one from the table selects the model — for example Korean for ``"eng+kor"``. RapidOCR downloads the model when it is first used. All other codes, including the default ``"eng"``, use RapidOCR's default model.

----


How to OCR an Image 
--------------------
The following image and page APIs use Tesseract and require its language data.
For automatic OCR during Layout conversions, use MuOCR as described above.

To create a searchable PDF from an image, first convert it to a :ref:`Pixmap`. The Pixmap can then be saved to a 1-page PDF. This page will look like the original image with the same width and height. It will contain a layer of text as recognized by Tesseract.

The PDF can be generated via one of the methods :meth:`Pixmap.pdfocr_save` or :meth:`Pixmap.pdfocr_tobytes`, as a file on disk or as a PDF in memory.

The text can be extracted and searched with the usual text extraction and search methods (:meth:`Page.get_text`, :meth:`Page.search_for`, etc.). Please also note the following important facts and prerequisites:

* When converting the image to a Pixmap, please confirm that the color space is RGB and alpha is `False` (no transparency). Convert the original Pixmap if necessary.
* All text is written as "hidden" with Tesseract's own `GlyphLessFont`, a mono-spaced font with metrics comparable to Courier.
* All text has the properties regular and black (i.e. no bold, no italic, no information about the original fonts).
* Tesseract does not recognize vector graphics (i.e. no drawings / line-art).

This approach is also recommended to OCR a complete scanned PDF:

* Render each page to a :ref:`Pixmap` with desired resolution
* Append the resulting 1-page PDF to the output PDF

How to OCR a Document Page
----------------------------
Use :meth:`Page.get_textpage_ocr` with Tesseract language data to recognize a complete page or only the image areas on it.

Because optical character recognition is about one thousand times slower than standard text extraction, we make sure to do OCR only once per page and store the result in a :ref:`TextPage`. Using this TextPage for all subsequent extractions and text searches will then happen with |PyMuPDF|'s usual top speed.

To OCR a document page, follow this approach:

1. Determine whether OCR is needed / beneficial at all. A number of criteria can be used for this decision, like:

  * page is completely covered by an image
  * no text exists on the page
  * thousands of small vector graphics (indicating *simulated* text)

2. OCR the page and store result in a :ref:`TextPage` object using an instruction like `tp = page.get_textpage_ocr(...)`.

3. Refer to the produced :ref:`TextPage` in all subsequent text extractions and searches via the `textpage=tp` parameter.

----

Performance Tips
----------------

To reduce the time spent on OCR, consider the following options.

- **Process only the pages you need** using the ``pages`` parameter to avoid running OCR on the entire document.
- **Cache results** — write the output to disk after the first run so you don't re-process the same file.
- **Keep automatic OCR enabled** to let Layout skip pages that already have usable text.
- **Resize images before passing to OCR** — very high DPI scans can slow Tesseract down without improving accuracy.

----

.. include:: ../footer.rst