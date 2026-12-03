.. include:: ../../header.rst

.. raw:: html

    <script>
        document.getElementById("headerSearchWidget").action = '../../search.html';
    </script>


.. _Page_Widgets:

===========================
Page: form fields (widgets)
===========================

.. highlight:: python

Methods of :ref:`Page` for adding, loading, iterating and deleting form fields. Each field is a :ref:`Widget`. For the form as a whole, see :ref:`FormFields` and :doc:`../document/forms`.

For the other :ref:`Page` methods and attributes, see :doc:`index`.


Form fields
-----------

.. class:: Page
   :no-index:

   .. method:: add_widget(widget)

      PDF only: Add a PDF Form field ("widget") to a page. This also **turns the PDF into a Form PDF**. Because of the large amount of different options available for widgets, we have developed a new class :ref:`Widget`, which contains the possible PDF field attributes. It must be used for both, form field creation and updates.

      :arg widget: a :ref:`Widget` object which must have been created upfront.
      :type widget: :ref:`Widget`

      :returns: a widget annotation.


   .. method:: widgets(types=None)

      Return a generator over the page's form fields.

      :arg sequence types: a sequence of integers to down-select to one or more widget types. Default is all form fields. Example: `types=(pymupdf.PDF_WIDGET_TYPE_TEXT,)` will only return 'Text' fields.

      :rtype: generator
      :returns: a :ref:`Widget` for each iteration.

      |history_begin|

      * New in v1.16.4

      |history_end|


   .. attribute:: first_widget

      Contains the first :ref:`Widget` of a page (or ``None``).

      :type: :ref:`Widget`


   .. method:: load_widget(xref)

      PDF only: return the field identified by :data:`xref`.

      :arg int xref: the field's xref.

      :rtype: :ref:`Widget`
      :returns: the field or ``None``.

      .. note:: This is similar to the analogous method :meth:`Page.load_annot` -- except that here only the xref is supported as identifier.

      |history_begin|

      * New in v1.19.6

      |history_end|


   .. method:: delete_widget(widget)

      PDF only: Delete field from the page and return the next one.

      :arg widget: the widget to be deleted.
      :type widget: :ref:`Widget`

      :rtype: :ref:`Widget`
      :returns: the widget following the deleted one. Please remember that physical removal requires saving to a new file with garbage > 0.

      |history_begin|

      (New in v1.18.4)

      |history_end|


   .. method:: repair_flat_rbgs()

      PDF only: Repair *"flat"* radio button groups on the page. When multiple radio button widgets share the same field name, have no ``/Parent`` pointer, and there is no Form Field with a ``/Kids`` array, then these widgets are considered to represent a "flat" Radio Button Group. Although discouraged by the PDF specification, some tools still generate this RBG variant and many PDF viewers support it.

      The method converts all flat RBGs on the page to the standard format without impacting the page's appearance or the behavior of the groups or widgets.

      |history_begin|

      * New in v2.0

      |history_end|


.. include:: ../../footer.rst
