.. include:: ../../header.rst

.. raw:: html

    <script>
        document.getElementById("headerSearchWidget").action = '../../search.html';
    </script>

.. _Document_Saving:

================================
Document: saving and optimizing
================================

.. highlight:: python

Methods of :ref:`Document` for writing a document to a file or to memory, reducing its size, and removing or flattening content before you save it. Most of them are PDF only. Non-PDF documents are saved as PDF.

For the other :ref:`Document` methods and attributes, see :doc:`index`. For a practical guide to file size, see :ref:`Compressing Files <CompressingFiles>`.


Saving
------

Write the document to a file, to a file object or to ``bytes``.

.. class:: Document
    :no-index:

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

        :arg int permissions: *(new in v1.16.0)* Set the desired permission levels. See :ref:`PermissionCodes` for possible values. Default is granting all.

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


    .. method:: can_save_incrementally()

        * New in v1.16.0

        Check whether the document can be saved incrementally. Use it to choose the right option without encountering exceptions.


Reducing file size
------------------

Shrink a PDF before saving it. Afterwards, save with garbage collection and compression, for example with :meth:`Document.ez_save`.

.. class:: Document
    :no-index:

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


Cleaning, flattening and repairing
----------------------------------

Remove sensitive data, make annotations and form fields a permanent part of the page, or repair a damaged PDF.

.. class:: Document
    :no-index:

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


    .. method:: bake(*, annots=True, widgets=True)

        * New in v1.24.2

        PDF only: Convert annotations and / or widgets to become permanent parts of the pages. The PDF **will be changed** by this method. If `widgets` is `True`, the document will also no longer be a "Form PDF".

        All pages will look the same, but will no longer have annotations, respectively fields. The visible parts will be converted to standard text, vector graphics or images as required.

        The method may thus be a viable **alternative for PDF-to-PDF conversions** using :meth:`Document.convert_to_pdf`.

        Please consider that annotations are complex objects and may consist of more data "underneath" their visual appearance. Examples are "Text" and "FileAttachment" annotations. When "baking in" annotations / widgets with this method, all this underlying information (attached files, comments, associated PopUp annotations, etc.) will be lost and be removed on next garbage collection.

        Use this feature for instance for :meth:`Page.show_pdf_page` (which supports neither annotations nor widgets) when the source pages should look exactly the same in the target.


        :arg bool annots: convert annotations.
        :arg bool widgets: convert fields / widgets. After execution, the document will no longer be a "Form PDF".


    .. method:: repair()

        Repair document.

        * Slow for large documents.
        * Does nothing on non-PDF documents.
        * New in v1.27.1


.. rubric:: Footnotes

.. [#f1] Content streams describe what (e.g. text or images) appears where and how on a page. PDF uses a specialized mini language similar to PostScript to do this (pp. 643 in :ref:`AdobeManual`), which gets interpreted when a page is loaded.

.. [#f4] These parameters cause separate handling of stream categories: use it together with `expand` to restrict decompression to streams other than images / fontfiles.

.. [#f7] This only works under certain conditions. For example, if there is normal text covered by some image on top of it, then this is undetectable and the respective text is **not** removed. Similar is true for white text on white background, and so on.

.. include:: ../../footer.rst
