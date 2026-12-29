.. include:: header.rst



Installation
=============

Requirements
---------------------------------------------------------

All the examples below assume that you are running inside a Python virtual
environment. See: https://docs.python.org/3/library/venv.html for details.
We also assume that `pip` is up to date.

For example:

* Windows::

    py -m venv pymupdf-venv
    .\pymupdf-venv\Scripts\activate
    python -m pip install --upgrade pip

* Linux, MacOS::

    python -m venv pymupdf-venv
    . pymupdf-venv/bin/activate
    python -m pip install --upgrade pip


Installation
---------------------------------------------------------

|PyMuPDF| should be installed using pip with:

.. code-block:: bash
    
    pip install --upgrade pymupdf

This will install from a Python wheel if one is available for your platform.

If you have a broken installation due to upgrading |PyMuPDF| from earlier versions, 
or from running separate installation commands for `pymupdf-layout` or
`pymupdf4llm`, then please use:

.. code-block:: bash
    
    pip install --force-reinstall --no-cache-dir pymupdf


This will ensure a clean installation of PyMuPDF.

.. note::

    The full installation includes :ref:`Layout <pymupdf_layout_and_onnx_runtime>`.
    Running ``pip install pymupdf`` automatically installs MuRuntime
    (``muruntime``) and MuOCR (``muocr``). Lite omits both packages.
    Run ``python -m pip install "pymupdf[ort]"`` only if you call
    the original PyMuPDF4LLM page classifier. The default Layout and MuOCR
    pipeline does not use ONNX Runtime or OpenCV.
    Use a fresh environment to check the new dependency set. An upgrade
    can leave packages installed by an older version in the environment.
 

PyMuPDF Config
~~~~~~~~~~~~~~~~~

After installation, run the `pymupdf-config` command.
This will review what is installed and show information about what other packages
(Python and otherwise) may be available for your system and could improve accuracy and speed.

.. note::

    If not using a virtual environment,Windows users need to make sure that their Python's `Scripts` directory is included in the `PATH` environment variable, because the executable `pymupdf-config.exe` will be located there.

    If it is not already included, either add the `Scripts` directory to the system's (or user's) `PATH` environment variable using the Windows GUI, or execute the following little Python script that will do this for you.

    This is a once-only operation: you do not need to run it ever again.

    .. code-block:: python

        import os, sys, subprocess

        scripts = os.path.join(os.path.dirname(sys.executable), "Scripts")

        # Check whether Scripts folder is already on PATH
        paths = os.environ["PATH"].lower().split(";")
        if scripts.lower() not in paths:
            cmd = f"[Environment]::SetEnvironmentVariable('Path', $env:Path + ';{scripts}', 'User')"
            subprocess.run(["powershell", "-Command", cmd], check=True)
            print("Added to PATH:", scripts)
        else:
            print("Python Scripts folder already in PATH")


.. _problems-after-installation:

Problems after installation
---------------------------------------------------------

* On Windows, Python error::

      ImportError: DLL load failed while importing _extra

  This has been occasionally seen if `MSVCP140.dll` is missing, and appears
  to be caused by a bug in some versions (2015-2017) of `Microsoft Visual C++
  Redistributables`.

  It is recommended to search for `MSVCP140.dll` in https://msdn.com
  to find instructions for how to reinstall it. For example
  https://learn.microsoft.com/cpp/windows/latest-supported-vc-redist has
  permalinks to the latest supported versions.

  See https://github.com/pymupdf/PyMuPDF/issues/2678 for more details.

*
  Python error::

      ModuleNotFoundError: No module named 'frontend'

  This can happen if PyMuPDF's legacy name `fitz` is used (for example `import
  fitz` instead of `import pymupdf`), and an unrelated Python package called
  `fitz` (https://pypi.org/project/fitz/) is installed.

  The fitz package appears to be no longer maintained (the latest release is
  from 2017), but unfortunately it does not seem possible to remove it from
  pypi.org. It does not even work on its own, as well as breaking the use of
  PyMuPDF's legacy name.

  There are a few ways to avoid this problem:

  *
    Use `import pymupdf` instead of `import fitz`, and update one's code to
    match.

  * Or uninstall the `fitz` package and reinstall PyMuPDF::

        pip uninstall fitz
        pip install --force-reinstall pymupdf

  * Or use `import pymupdf as fitz`. However this has not been well tested.

* With Jupyter labs on Apple Silicon (arm64), Python error::

      ImportError: /opt/conda/lib/python3.11/site-packages/pymupdf/libmupdf.so.24.4: undefined symbol: fz_pclm_write_options_usage

  This appears to be a problem in Jupyter labs; see:
  https://github.com/pymupdf/PyMuPDF/issues/3643#issuecomment-2210588778.

* On Windows, Python error::

    ImportError: dynamic module does not define module export function (PyInit__extra)

  This was reported 2025-03-26 in https://github.com/pymupdf/PyMuPDF/issues/4405.

  The fix appears to be to install the latest `VC_redist.x64.exe`.


*
  Deprecation warnings on MacOS if warnings are enabled.
  
  For example::
  
      > python -W all -c 'import pymupdf'
      <frozen importlib._bootstrap>:549: DeprecationWarning: builtin type SwigPyPacked has no __module__ attribute
      <frozen importlib._bootstrap>:549: DeprecationWarning: builtin type SwigPyObject has no __module__ attribute
      <frozen importlib._bootstrap>:549: DeprecationWarning: builtin type SwigPyPacked has no __module__ attribute
      <frozen importlib._bootstrap>:549: DeprecationWarning: builtin type SwigPyObject has no __module__ attribute
      <frozen importlib._bootstrap>:549: DeprecationWarning: builtin type swigvarlink has no __module__ attribute
      <sys>:0: DeprecationWarning: builtin type swigvarlink has no __module__ attribute

  This occurs because we use an older swig (version 4.3.1) when building for macos,
  because of https://github.com/swig/swig/issues/3279.
  
  The issue with swig generating deprecation warnings was fixed in swig-4.4.0
  (see https://github.com/swig/swig/issues/2881).


Notes
---------------------------------------------------------

*
  Wheels are available for the following platforms:

   * Windows 32-bit Intel.
   * Windows 64-bit Intel.
   * Linux 64-bit Intel.
   * Linux 64-bit ARM.
   * MacOS 64-bit Intel.
   * MacOS 64-bit ARM.

  Details:

  * We release a single wheel for each of the above platforms.

  *
    Each wheel uses the Python Stable ABI of the current oldest supported
    Python version (currently 3.11), and so works with all later Python
    versions, including new Python releases.

  *
    Wheels are tested on all Python versions currently marked as "Supported"
    on https://devguide.python.org/versions/, currently |python_versions|.

*
  Wheels are not available for Python installed with `Chocolatey
  <https://chocolatey.org/>`_ on Windows. Instead install Python
  using the Windows installer from the python.org website, see:
  http://www.python.org/downloads

*
  Wheels are not available for Linux-aarch64 with `Musl libc
  <https://musl.libc.org/>`_ (For example `Alpine Linux
  <https://alpinelinux.org/>`_ on aarch64), and building from source is known
  to fail.

* ``pip`` installs the required Python packages automatically. Some optional
  features need additional components.

  * `Pillow <https://pypi.org/project/Pillow/>`_ is required for :meth:`Pixmap.pil_save` and :meth:`Pixmap.pil_tobytes`.
  * `fontTools <https://pypi.org/project/fonttools/>`_ is required for :meth:`Document.subset_fonts`.
  * `pymupdf-fonts <https://pypi.org/project/pymupdf-fonts/>`_ is a collection of nice fonts to be used for text output methods.
  *
    :meth:`Page.get_textpage_ocr` and :meth:`Pixmap.pdfocr_tobytes` use
    Tesseract language data (``tessdata``). See :ref:`installation_ocr`
    for setup instructions. The default MuOCR reader works without these files.

  .. note:: You can install these additional components at any time -- before or after installing PyMuPDF. PyMuPDF will detect their presence during import or when the respective functions are being used.


Build and install from a local PyMuPDF source tree
---------------------------------------------------------

Initial setup
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
* Install C/C++ development tools as described above.
* Enter a Python venv and update pip, as described above.

* Get a PyMuPDF source tree:

  * Clone the PyMuPDF git repository::

        git clone https://github.com/pymupdf/PyMuPDF.git

  *
    Or download and extract a `.zip` or `.tar.gz` source release from
    https://github.com/pymupdf/PyMuPDF/releases.


pymupdf vs pymupdf-lite
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
The default is to build/install pymupdf-lite. To build/install pymupdf instead:

* Set PYMUPDF_SETUP_PATH_LAYOUT to the absolute path of a local checkout of pymupdf-layout.
* Set PYMUPDF_SETUP_PATH_4LLM to the absolute path of a local checkout of pymupdf4llm.
* For a full installation, make the matching ``muruntime`` and ``muocr``
  wheels available to pip through your package index or ``--find-links``.
  You can build the PyMuPDF wheel without checking out either dependency
  or installing a Rust toolchain.

* For example::

    git clone https://github.com/ArtifexSoftware/pymupdf_layout.git
    git clone https://github.com/pymupdf/pymupdf4llm.git
    export PYMUPDF_SETUP_PATH_LAYOUT=`pwd`/pymupdf_layout
    export PYMUPDF_SETUP_PATH_4LLM=`pwd`/pymupdf4llm
  

Build/install commands
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

To install::

    pip install ./PyMuPDF

To build a wheel::

    pip wheel ./PyMuPDF

**Note that one needs to specify `./PyMuPDF` not `PyMuPDF` - the latter will download/install pre-built wheels from pypi.org.**


Variations
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Using a specific MuPDF.

* By default the build will automatically download a specific hard-coded MuPDF source release,
  and build it into pymupdf/pymupdf-lite.

* To instead use a local MuPDF checkout,
  set PYMUPDF_SETUP_MUPDF_BUILD to the absolute path of the MuPDF checkout.


Building for a non-default Python version.

* By default the build will be for `pip`'s Python version.
* To build for a specific Python version, use `python<version> -m pip`.
* For example on Windows::
  
      py -3.14 -m pip install ./PyMuPDF
  
  Or::
  
      py -3.12-32 -m pip install ./PyMuPDF


Running tests
---------------------------------------------------------

Having a PyMuPDF tree available allows one to run PyMuPDF's `pytest` test
suite::

  pip install pytest fontTools
  pytest PyMuPDF/tests



Notes about using a non-default MuPDF
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

Using a non-default build of MuPDF by setting environmental variable
`PYMUPDF_SETUP_MUPDF_BUILD` can cause various things to go wrong and so is
not generally supported:

* If MuPDF's major version number differs from what PyMuPDF uses by default,
  PyMuPDF can fail to build, because MuPDF's API can change between major
  versions.

* Runtime behaviour of PyMuPDF can change because MuPDF's runtime behaviour
  changes between different minor releases. This can also break some PyMuPDF
  tests.

* If MuPDF was built with its default config instead of PyMuPDF's customised
  config (for example if MuPDF is a system install), it is possible that
  `tests/test_textbox.py:test_textbox3()` will fail. One can skip this
  particular test by adding `-k 'not test_textbox3'` to the `pytest`
  command line.


Official PyMuPDF Linux wheels may not install on older Linux systems
--------------------------------------------------------------------

Releases of PyMuPDF are incompatible with older Linux systems.

For example as of 2025-09-03, `pip install pymupdf` does not work on some AWS
Lambda systems - see https://github.com/pymupdf/PyMuPDF/discussions/4631.

This is because official PyMuPDF Linux wheels are built with a version of
glibc determined by the current Python manylinux environment. These wheels are
incompatible with Linux systems that have an older glibc.

The official Python manylinux environment is updated periodically to use newer
glibc versions, so new releases of PyMuPDF become increasingly incompatible
with older Linux systems.

There is nothing that can be done about this, other than updating older Linux
systems, or building PyMuPDF locally from source.

For more details, please see: `Python Packaging Authority <https://www.pypa.io>`_.


Packaging
---------

See :doc:`packaging`.


Using with Pyodide
------------------

See :doc:`pyodide`.


.. _installation_ocr:

Enabling Integrated OCR Support
---------------------------------------------------------

.. tip::

   Full PyMuPDF 2.4 uses MuOCR by default for Layout conversions.
   Install an external engine only for a plugin that requires it.
   The separate :meth:`Page.get_textpage_ocr` API still uses Tesseract.
   The Lite package omits Layout, MuRuntime and MuOCR.

RapidOCR
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

See the instructions on the `RapidOCR GitHub repository <https://github.com/RapidAI/RapidOCR>`_.


Tesseract
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

PyMuPDF already contains the Tesseract engine to support OCR functions. All it is missing is the `Language Support Data <https://github.com/tesseract-ocr/tessdata>`_ that will be taken from the system installation of Tesseract.

If not specified explicitly, PyMuPDF will attempt to find the installed
Tesseract's `tessdata`, but this should probably not be relied upon.


Otherwise PyMuPDF requires that Tesseract's language support folder is
specified explicitly either in PyMuPDF OCR functions' `tessdata` arguments or
`os.environ["TESSDATA_PREFIX"]`.

So for a working OCR functionality, make sure to complete this checklist:

1. Locate Tesseract's language support folder. Typically you will find it here:

   * Windows: `C:/Program Files/Tesseract-OCR/tessdata`
   * Unix systems: `/usr/share/tesseract-ocr/4.00/tessdata`

2. Specify the language support folder when calling PyMuPDF OCR functions:

   * Set the `tessdata` argument.
   * Or set `os.environ["TESSDATA_PREFIX"]` from within Python.
   * Or set environment variable `TESSDATA_PREFIX` before running Python, for example:

     * Windows: `setx TESSDATA_PREFIX "C:/Program Files/Tesseract-OCR/tessdata"`
     * Unix systems: `declare -x TESSDATA_PREFIX=/usr/share/tesseract-ocr/4.00/tessdata`


.. note::

    English language support is included by default in Tesseract installation.

    :ref:`Tesseract Language Packs <tesseract-language-packs>` for other languages must be installed separately, and the `tessdata` folder must be specified to PyMuPDF as described above, for OCR to work with those languages.


.. note::

  Find out more on the `official documentation for installing Tesseract website <https://tesseract-ocr.github.io/tessdoc/Installation.html>`_.

.. include:: footer.rst
