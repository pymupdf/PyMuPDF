.. include:: ../../header.rst

.. raw:: html

    <script>
        document.getElementById("headerSearchWidget").action = '../../search.html';
    </script>


.. _Document_Forms:

==============================
Document: forms and signatures
==============================

.. highlight:: python

Methods and attributes of :ref:`Document` that apply to the PDF form (AcroForm) as a whole. For individual fields, see :ref:`Widget` and :ref:`FormFields`.

For the other :ref:`Document` methods and attributes, see :doc:`index`.


Forms
-----

.. class:: Document
    :no-index:

    .. attribute:: is_form_pdf

    ``False`` if this is not a PDF or has no form fields, otherwise the number of root form fields (fields with no ancestors).

    *(Changed in v1.16.4)* Returns the total number of (root) form fields.

    :type: bool,int


    .. Attribute:: FormFonts

    A list of form field font names defined in the */AcroForm* object. `None` if not a PDF.

    :type: list


    .. method:: get_form_fields(repair=False, verbose=False)

        * New in v2.2

        PDF only: Return all form fields and widgets as a :class:`FormFields` object.

        :arg bool repair: attempt to repair any inconsistencies in the form fields. Default is ``False``. If ``True``, field-widgets and flat fields or |RBGs| will be converted to standard parent-child structures. See the footnotes in the :ref:`FormFields` section for explanations.
        :arg bool verbose: print information about recommended or performed repairs. Default is ``False``.
        :rtype: :class:`FormFields`
        :returns: a ``FormFields`` object.


    .. method:: recalculate_form()

        * New in v2.2

        PDF only: Recalculate the form fields of the document. All form fields containing cross-field calculation code (JavaScript) will be updated by executing their scripts.


    .. method:: need_appearances(value=None)

        * New in v1.17.4

        PDF only: Get or set the */NeedAppearances* property of Form PDFs. Quote: *"(Optional) A flag specifying whether to construct appearance streams and appearance dictionaries for all widget annotations in the document ... Default value: false."* This may help controlling the behavior of some readers / viewers.

        :arg bool value: set the property to this value. If omitted or `None`, inquire the current value.

        :rtype: bool
        :returns:
            * None: not a Form PDF, or property not defined.
            * True / False: the value of the property (either just set or existing for inquiries). Has no effect if no Form PDF.


    .. method:: get_sigflags()

        PDF only: Return whether the document contains signature fields. This is an optional PDF property: if not present (return value -1), no conclusions can be drawn -- the PDF creator may just not have bothered using it.

        :rtype: int
        :returns:
            * -1: not a Form PDF / no signature fields recorded / no *SigFlags* found.
            * 1: at least one signature field exists.
            * 3:  contains signatures that may be invalidated if the file is saved (written) in a way that alters its previous contents, as opposed to an incremental update.


.. include:: ../../footer.rst
