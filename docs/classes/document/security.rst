.. include:: ../../header.rst

.. raw:: html

    <script>
        document.getElementById("headerSearchWidget").action = '../../search.html';
    </script>


.. _Document_Security:

===============================================
Document: passwords, encryption and permissions
===============================================

.. highlight:: python

Methods and attributes of :ref:`Document` for opening password-protected documents and checking their encryption and permissions. To encrypt a PDF when saving it, see :meth:`Document.save`.

For the other :ref:`Document` methods and attributes, see :doc:`index`.


Passwords and permissions
-------------------------

.. class:: Document
    :no-index:

    .. attribute:: needs_pass

    Indicates whether the document is password-protected against access. This indicator remains unchanged -- **even after the document has been authenticated**. Precludes incremental saves if true.

    :type: bool


    .. attribute:: is_encrypted

    This indicator initially equals :attr:`Document.needs_pass`. After successful authentication, it is set to ``False`` to reflect the situation.

    :type: bool


    .. method:: authenticate(password)

        Decrypts the document with the string *password*. If successful, document data can be accessed. For PDF documents, the "owner" and the "user" have different privileges, and hence different passwords may exist for these authorization levels. The method will automatically establish the appropriate (owner or user) access rights for the provided password.

        :arg str password: owner or user password.

        :rtype: int
        :returns: a positive value if successful, zero otherwise (the string does not match either password). If positive, the indicator :attr:`Document.is_encrypted` is set to ``False``. **Positive** return codes carry the following information detail:

        * 1 => authenticated, but the PDF has neither owner nor user passwords.
          `needs_pass` will be `False`, and authentication was not required.
        * 2 => authenticated with the **user** password.
        * 4 => authenticated with the **owner** password.
        * 6 => authenticated and both passwords are equal -- probably a rare situation.

        .. note::

            The document may be protected by an owner, but **not** by a user password.
            
            Detect this situation via `doc.authenticate("") == 2`.
            
            This allows opening and reading the document without authentication, but,
            depending on the :attr:`Document.permissions` value, other actions may be prohibited.
            
            However PyMuPDF (like MuPDF) in this case **ignores those restrictions**.
            
            So, -- in contrast to any PDF viewers -- you can for example extract text and add or modify content, even if the respective permission flags `PDF_PERM_COPY`, `PDF_PERM_MODIFY`, `PDF_PERM_ANNOTATE`, etc. are set off!
            
            It is your responsibility building a legally compliant application where applicable.


    .. attribute:: permissions

    Contains the permissions to access the document. This is an integer containing bool values in respective bit positions. For example, if *doc.permissions & pymupdf.PDF_PERM_MODIFY > 0*, you may change the document. See :ref:`PermissionCodes` for details.

    :type: int


.. include:: ../../footer.rst
