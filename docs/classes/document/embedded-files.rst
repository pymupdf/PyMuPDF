.. include:: ../../header.rst

.. raw:: html

    <script>
        document.getElementById("headerSearchWidget").action = '../../search.html';
    </script>


.. _Document_EmbeddedFiles:

========================
Document: embedded files
========================

.. highlight:: python

Methods of :ref:`Document` for PDF embedded files, which are files stored at document level in the PDF. For background, see :ref:`Appendix 3 <Appendix3>`.

For the other :ref:`Document` methods and attributes, see :doc:`index`.


Embedded files
--------------

.. class:: Document
    :no-index:

    .. method:: embfile_count()

        * Changed in v1.14.16: This is now a method. In previous versions, this was a property.

        PDF only: Return the number of embedded files.


    .. method:: embfile_names()

        PDF only: Return a list of embedded file names. The sequence of the names equals the physical sequence in the document.

        :rtype: list


    .. method:: embfile_info(item)

        * Changed in v1.18.13

        PDF only: Retrieve information of an embedded file given by its number or by its name.

        :arg int/str item: index or name of entry. An integer must be in `range(embfile_count())`.

        :rtype: dict
        :returns: a dictionary with the following keys:

            * ``name`` -- (*str*) name under which this entry is stored
            * ``filename`` -- (*str*) filename
            * ``ufilename`` -- (*unicode*) filename
            * ``description`` -- (*str*) description
            * ``size`` -- (*int*) original file size
            * ``length`` -- (*int*) compressed file length
            * ``creationDate`` -- (*str*) date-time of item creation in PDF format
            * ``modDate`` -- (*str*) date-time of last change in PDF format
            * ``collection`` -- (*int*) :data:`xref` of the associated PDF portfolio item if any, else zero.
            * ``checksum`` -- (*str*) a hashcode of the stored file content as a hexadecimal string. Should be MD5 according to PDF specifications, but be prepared to see other hashing algorithms.


    .. method:: embfile_get(item)

        PDF only: Retrieve the content of embedded file by its entry number or name. If the document is not a PDF, or entry cannot be found, an exception is raised.

        :arg int,str item: index or name of entry. An integer must be in `range(embfile_count())`.

        :rtype: bytes


    .. index::
        pair: filename; Document.embfile_add
        pair: ufilename; Document.embfile_add
        pair: desc; Document.embfile_add

    .. method:: embfile_add(name, buffer_, filename=None, ufilename=None, desc=None)

        * Changed in v1.14.16: The sequence of positional parameters "name" and "buffer" has been changed to comply with the call pattern of other functions.

        PDF only: Embed a new file. All string parameters except the name may be unicode (in previous versions, only ASCII worked correctly). File contents will be compressed (where beneficial).

        :arg str name: entry identifier, **must not already exist**.
        :arg bytes,bytearray,BytesIO buffer_: file contents.

        *(Changed in v1.14.13)* *io.BytesIO* is now also supported.

        :arg str filename: optional filename. Documentation only, will be set to *name* if `None`.
        :arg str ufilename: optional unicode filename. Documentation only, will be set to *filename* if `None`.
        :arg str desc: optional description. Documentation only, will be set to *name* if `None`.

        :rtype: int
        :returns: *(Changed in v1.18.13)* The method now returns the :data:`xref` of the inserted file. In addition, the file object now will be automatically given the PDF keys `/CreationDate` and `/ModDate` based on the current date-time.


    .. index::
        pair: filename; Document.embfile_upd
        pair: ufilename; Document.embfile_upd
        pair: desc; Document.embfile_upd

    .. method:: embfile_upd(item, buffer_=None, filename=None, ufilename=None, desc=None)

        PDF only: Change an embedded file given its entry number or name. All parameters are optional. Letting them default leads to a no-operation.

        :arg int/str item: index or name of entry. An integer must be in `range(embfile_count())`.
        :arg bytes,bytearray,BytesIO buffer_: the new file content.

        *(Changed in v1.14.13)* *io.BytesIO* is now also supported.

        :arg str filename: the new filename.
        :arg str ufilename: the new unicode filename.
        :arg str desc: the new description.

        *(Changed in v1.18.13)*  The method now returns the :data:`xref` of the file object.

        :rtype: int
        :returns: xref of the file object. Automatically, its `/ModDate` PDF key will be updated with the current date-time.


    .. method:: embfile_del(item)

        * Changed in v1.14.16: Items can now be deleted by index, too.

        PDF only: Remove an entry from `/EmbeddedFiles`. As always, physical deletion of the embedded file content (and file space regain) will occur only when the document is saved to a new file with a suitable garbage option.

        :arg int/str item: index or name of entry.

        .. warning:: When specifying an entry name, this function will only **delete the first item** with that name. Be aware that PDFs not created with PyMuPDF may contain duplicate names. So you may want to take appropriate precautions.


.. include:: ../../footer.rst
