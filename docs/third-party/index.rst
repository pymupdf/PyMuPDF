
.. include:: ../header.rst

.. raw:: html

    <script>
        document.getElementById("headerSearchWidget").action = '../search.html';
    </script>

.. _third-party-index:

Third Party Libraries
=====================

This page lists the third party libraries used by each |PyMuPDF| component. In the tables:

- **Required** -- a separate Python package, installed automatically by ``pip``.
- **Optional** -- a separate Python package that you install yourself, only if you need the feature.
- **--** -- not used directly by this component.

.. note::

   ``pip install pymupdf`` includes |PyMuPDF Layout| and |PyMuPDF4LLM|, so it installs the required packages for all three. |PyMuPDF Office| is a separate package which depends on |PyMuPDF|; its column only lists what it adds.


Bundled libraries
-----------------

|PyMuPDF| is built on |MuPDF|, which includes a number of third party libraries. These are compiled into the |PyMuPDF| wheel, so there is nothing to install. For the full list, with versions and licenses, see `MuPDF third party libraries <https://mupdf.readthedocs.io/en/latest/other/third-party.html>`_.


Required Python packages
------------------------

.. list-table::
   :header-rows: 1
   :widths: 18 30 16 9 9

   * - Library
     - Purpose
     - License
     - |PyMuPDF|
     - |PyMuPDF Office|
   * - `fontconfig-py <https://pypi.org/project/fontconfig-py/>`__
     - Locating system fonts (not used on Windows)
     - MIT and FTL
     - --
     - Required
   * - `NetworkX <https://pypi.org/project/networkx/>`__
     - Graph data structures
     - BSD-3-Clause
     - Required
     - --
   * - `NumPy <https://pypi.org/project/numpy/>`__
     - Array processing
     - BSD-3-Clause [#numpy]_
     - Required
     - --
   * - `ONNX Runtime <https://pypi.org/project/onnxruntime/>`__
     - Inference engine for the layout, table and OCR decision models
     - MIT
     - Required
     - --
   * - `psutil <https://pypi.org/project/psutil/>`__
     - Choosing the number of worker processes for batch conversion
     - BSD-3-Clause
     - Required
     - --
   * - `PyYAML <https://pypi.org/project/PyYAML/>`__
     - Reading model configuration
     - MIT
     - Required
     - --
   * - `Requests <https://pypi.org/project/requests/>`__
     - HTTP requests
     - Apache-2.0
     - --
     - Required
   * - `tabulate <https://pypi.org/project/tabulate/>`__
     - Plain text table output
     - MIT
     - Required
     - --


Optional Python packages
------------------------

.. list-table::
   :header-rows: 1
   :widths: 18 30 16 9 9

   * - Library
     - Purpose
     - License
     - |PyMuPDF|
     - |PyMuPDF Office|
   * - `fontTools <https://pypi.org/project/fonttools/>`__
     - :meth:`Document.subset_fonts`
     - MIT
     - Optional
     - --
   * - `LangChain Core <https://pypi.org/project/langchain-core/>`__
     - Exporting chunks as LangChain documents
     - MIT
     - Optional
     - --
   * - `LlamaIndex <https://pypi.org/project/llama-index/>`__
     - LlamaIndex reader, and exporting chunks as LlamaIndex nodes
     - MIT
     - Optional
     - --
   * - `OpenCV <https://pypi.org/project/opencv-python/>`__
     - Image operations for some table and text detection functions
     - Apache-2.0
     - Optional
     - --
   * - `pandas <https://pypi.org/project/pandas/>`__
     - Exporting tables and form fields as a DataFrame
     - BSD-3-Clause
     - Optional
     - --
   * - `Pillow <https://pypi.org/project/pillow/>`__
     - :meth:`Pixmap.pil_save`, :meth:`Pixmap.pil_tobytes` and related methods
     - MIT-CMU
     - Optional
     - --
   * - `RapidOCR <https://pypi.org/project/rapidocr/>`__
     - OCR plugins
     - Apache-2.0
     - Optional
     - --
   * - `SciPy <https://pypi.org/project/scipy/>`__
     - Nearest-neighbor search
     - BSD-3-Clause
     - Optional
     - --
   * - `tiktoken <https://pypi.org/project/tiktoken/>`__
     - Token counting for chunking
     - MIT
     - Optional
     - --
   * - `tqdm <https://pypi.org/project/tqdm/>`__
     - Progress bars (a built-in progress bar is used otherwise)
     - MPL-2.0 and MIT
     - Optional
     - --

Artifex also publishes the optional `pymupdf-fonts <https://pypi.org/project/pymupdf-fonts/>`_ package, a collection of third party fonts licensed under the SIL Open Font License 1.1.

These packages have dependencies of their own, which are not listed here.

.. rubric:: Footnotes

.. [#numpy] NumPy also contains components under the 0BSD, MIT, Zlib and CC0-1.0 licenses.


.. include:: ../footer.rst
