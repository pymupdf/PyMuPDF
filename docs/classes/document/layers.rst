.. include:: ../../header.rst

.. raw:: html

    <script>
        document.getElementById("headerSearchWidget").action = '../../search.html';
    </script>


.. _Document_Layers:

===================================
Document: optional content (layers)
===================================

.. highlight:: python

Methods of :ref:`Document` for PDF optional content: optional content groups (OCGs), optional content membership dictionaries (OCMDs) and layer configurations. For a practical guide, see :doc:`../../recipes-optional-content`.

For the other :ref:`Document` methods and attributes, see :doc:`index`.


Optional content groups and OCMDs
---------------------------------

Create optional content and attach it to images, form XObjects and other objects.

.. class:: Document
    :no-index:

    .. method:: add_ocg(name, config=-1, on=True, intent="View", usage="Artwork")

        * New in v1.18.3

        Add an optional content group. An OCG is the most important unit of information to determine object visibility. For a PDF, in order to be regarded as having optional content, at least one OCG must exist.

        :arg str name: arbitrary name. Will show up in supporting PDF viewers.
        :arg int config: layer configuration number. Default -1 is the standard configuration.
        :arg bool on: standard visibility status for objects pointing to this OCG.
        :arg str,list intent: a string or list of strings declaring the visibility intents. There are two PDF standard values to choose from: "View" and "Design". Default is "View". Correct **spelling is important**.
        :arg str usage: another influencer for OCG visibility. This will become part of the OCG's `/Usage` key. There are two PDF standard values to choose from: "Artwork" and "Technical". Default is "Artwork". Please only change when required.

        :returns: :data:`xref` of the created OCG. Use as entry for `oc` parameter in supporting objects.

        .. note:: Multiple OCGs with identical parameters may be created. This will not cause problems. Garbage option 3 of :meth:`Document.save` will get rid of any duplicates.


    .. method:: get_ocgs()

        * New in v1.18.3

        Details of all optional content groups. This is a dictionary of dictionaries like this (key is the OCG's :data:`xref`):

        >>> pprint(doc.get_ocgs())
        {13: {'on': True,
                'intent': ['View', 'Design'],
                'name': 'Circle',
                'usage': 'Artwork'},
        14: {'on': True,
                'intent': ['View', 'Design'],
                'name': 'Square',
                'usage': 'Artwork'},
        15: {'on': False, 'intent': ['View'], 'name': 'Square', 'usage': 'Artwork'}}
        >>>


    .. method:: set_ocmd(xref=0, ocgs=None, policy="AnyOn", ve=None)

        * New in v1.18.4

        Create or update an :data:`OCMD`, **Optional Content Membership Dictionary.**

        :arg int xref: :data:`xref` of the OCMD to be updated, or 0 for a new OCMD.
        :arg list ocgs: a sequence of :data:`xref` numbers of existing :data:`OCG` PDF objects.
        :arg str policy: one of "AnyOn" (default), "AnyOff", "AllOn", "AllOff" (mixed or lower case).
        :arg list ve: a "visibility expression". This is a list of arbitrarily nested other lists -- see explanation below. Use as an alternative to the combination *ocgs* / *policy* if you need to formulate more complex conditions.
        :rtype: int
        :returns: :data:`xref` of the OCMD. Use as `oc=xref` parameter in supporting objects, and respectively in :meth:`Document.set_oc` or :meth:`Annot.set_oc`.

        .. note::

            Like an OCG, an OCMD has a visibility state ON or OFF, and it can be used like an OCG. In contrast to an OCG, the OCMD state is determined by evaluating the state of one or more OCGs via special forms of **boolean expressions.** If the expression evaluates to true, the OCMD state is ON and OFF for false.

            There are two ways to formulate OCMD visibility:

            1. Use the combination of *ocgs* and *policy*: The *policy* value is interpreted as follows:

               - AnyOn -- (default) true if at least one OCG is ON.
               - AnyOff -- true if at least one OCG is OFF.
               - AllOn -- true if all OCGs are ON.
               - AllOff -- true if all OCGs are OFF.

               Suppose you want two PDF objects be displayed exactly one at a time (if one is ON, then the other one must be OFF):

               Solution: use an **OCG** for object 1 and an **OCMD** for object 2. Create the OCMD via `set_ocmd(ocgs=[xref], policy="AllOff")`, with the :data:`xref` of the OCG.

            2. Use the **visibility expression** *ve*: This is a list of two or more items. The **first item** is a logical keyword: one of the strings **"and"**, **"or"**, or **"not"**. The **second** and all subsequent items must either be an integer or another list. An integer must be the :data:`xref` number of an OCG. A list must again have at least two items starting with one of the boolean keywords. This syntax is a bit awkward, but quite powerful:

               - Each list must start with a logical keyword.
               - If the keyword is a **"not"**, then the list must have exactly two items. If it is **"and"** or **"or"**, any number of other items may follow.
               - Items following the logical keyword may be either integers or again a list. An *integer* must be the xref of an OCG. A *list* must conform to the previous rules.

               **Examples:**

               - `set_ocmd(ve=["or", 4, ["not", 5], ["and", 6, 7]])`. This delivers ON if the following is true: **"4 is ON, or 5 is OFF, or 6 and 7 are both ON"**.
               - `set_ocmd(ve=["not", xref])`. This has the same effect as the OCMD example created under 1.

               For more details and examples see page 224 of :ref:`AdobeManual`. Also do have a look at example scripts `here <https://github.com/pymupdf/PyMuPDF-Utilities/tree/master/optional-content>`_.

               Visibility expressions, `/VE`, are part of PDF specification version 1.6. So not all PDF viewers / readers may already support this feature and hence will react in some standard way for those cases.


    .. method:: get_ocmd(xref)

        * New in v1.18.4

        Retrieve the definition of an :data:`OCMD`.

        :arg int xref: the :data:`xref` of the OCMD.
        :rtype: dict
        :returns: a dictionary with the keys :data:`xref`, *ocgs*, *policy* and *ve*.


    .. method:: get_oc(xref)

        * New in v1.18.4

        Return the cross reference number of an :data:`OCG` or :data:`OCMD` attached to an image or form xobject.

        :arg int xref: the :data:`xref` of an image or form xobject. Valid such cross reference numbers are returned by :meth:`Document.get_page_images`, resp. :meth:`Document.get_page_xobjects`. For invalid numbers, an exception is raised.
        :rtype: int
        :returns: the cross reference number of an optional contents object or zero if there is none.


    .. method:: set_oc(xref, oc)

        * New in v1.18.4

        If :data:`xref` represents an image or form xobject, set or remove the cross reference number *oc* of an optional contents object.

        :arg int xref: the :data:`xref` of an image or form xobject [#f5]_. Valid such cross reference numbers are returned by :meth:`Document.get_page_images`, resp. :meth:`Document.get_page_xobjects`. For invalid numbers, an exception is raised.
        :arg int oc: the :data:`xref` number of an :data:`OCG` / :data:`OCMD`. If not zero, an invalid reference raises an exception. If zero, any OC reference is removed.


Layer configurations
--------------------

Manage the alternative visibility configurations of a PDF and their user interface settings.

.. class:: Document
    :no-index:

    .. method:: get_layers()

        * New in v1.18.3

        Show optional layer configurations. There always is a standard one, which is not included in the response.

        >>> for item in doc.get_layers(): print(item)
        {'number': 0, 'name': 'my-config', 'creator': ''}
        >>> # use 'number' as config identifier in add_ocg


    .. method:: add_layer(name, creator=None, on=None)

        * New in v1.18.3

        Add an optional content configuration. Layers serve as a collection of ON / OFF states for optional content groups and allow fast visibility switches between different views on the same document.

        :arg str name: arbitrary name.
        :arg str creator: (optional) creating software.
        :arg sequ on: a sequence of OCG :data:`xref` numbers which should be set to ON when this layer gets activated. All OCGs not listed here will be set to OFF.


    .. method:: switch_layer(config, as_default=False)

        * New in v1.18.3

        Switch to a document view as defined by the optional layer's configuration number. This is temporary, except if established as default.

        :arg int config: config number (the ``"number"`` value of an item) as returned by :meth:`Document.get_layers`.
        :arg bool as_default: make this the default configuration.

        Activates the ON / OFF states of OCGs as defined in the identified layer. If ``as_default=True``, then additionally all layers, including the standard one, are merged and the result is written back to the standard layer, and **all optional layers are deleted**.


    .. method:: get_layer(config=-1)

        * New in v1.18.3

        List of optional content groups by status in the specified configuration. This is a dictionary with lists of cross reference numbers for OCGs that occur in the arrays `/ON`, `/OFF` or in some radio button group (`/RBGroups`).

        :arg int config: the configuration layer (default is the standard config layer).

        >>> pprint(doc.get_layer())
        {'off': [8, 9, 10], 'on': [5, 6, 7], 'rbgroups': [[7, 10]]}
        >>>


    .. method:: set_layer(config, *, on=None, off=None, basestate=None, rbgroups=None, locked=None)

        * New in v1.18.3

        * Changed in v1.22.5: Support list of *locked* OCGs.

        Mass status changes of optional content groups. **Permanently** sets the status of OCGs.

        :arg int config: desired configuration layer, choose -1 for the default one.
        :arg list on: list of :data:`xref` of OCGs to set ON. Replaces previous values. An empty list will cause no OCG being set to ON anymore. Should be specified if `basestate="ON"` is used.
        :arg list off: list of :data:`xref` of OCGs to set OFF. Replaces previous values. An empty list will cause no OCG being set to OFF anymore. Should be specified if `basestate="OFF"` is used.
        :arg str basestate: state of OCGs that are not mentioned in *on* or *off*. Possible values are "ON", "OFF" or "Unchanged". Upper / lower case possible.
        :arg list rbgroups: a list of lists. Replaces previous values. Each sublist should contain two or more OCG xrefs. OCGs in the same sublist are handled like buttons in a radio button group: setting one to ON automatically sets all other group members to OFF.
        :arg list locked: a list of OCG xref number that cannot be changed by the user interface.

        Values `None` will not change the corresponding PDF array.

        >>> doc.set_layer(-1, basestate="OFF")  # only changes the base state
        >>> pprint(doc.get_layer())
        {'basestate': 'OFF', 'off': [8, 9, 10], 'on': [5, 6, 7], 'rbgroups': [[7, 10]]}


    .. method:: layer_ui_configs()

        * New in v1.18.3

        Show the visibility status of optional content that is modifiable by the user interface of supporting PDF viewers.

            * Only reports items contained in the currently selected layer configuration.

            * The meaning of the dictionary keys is as follows:

                - *depth:* item's nesting level in the `/Order` array
                - *locked:* true if cannot be changed via user interfaces
                - *number:* running sequence number
                - *on:* item state
                - *text:* text string or name field of the originating OCG
                - *type:* one of "label" (set by a text string), "checkbox" (set by a single OCG) or "radiobox" (set by a set of connected OCGs)


    .. method:: set_layer_ui_config(number, action=0)

        * New in v1.18.3

        Modify OC visibility status of content groups. This is analog to what supporting PDF viewers would offer.

        Please note that visibility is **not** a property stored with the OCG. It is not even information necessarily present in the PDF document at all. Instead, the current visibility is **temporarily** set using the user interface of some supporting PDF consumer software. The same type of functionality is offered by this method.

        To make **permanent** changes, use :meth:`Document.set_layer`.

        :arg int,str number: either the sequence number of the item in list :meth:`Document.layer_ui_configs` or the "text" of one of these items.
        :arg int action: `PDF_OC_ON` = set on (default), `PDF_OC_TOGGLE` = toggle on/off, `PDF_OC_OFF` = set off.


.. rubric:: Footnotes

.. [#f5] Examples for "Form XObjects" are created by :meth:`Page.show_pdf_page`.

.. include:: ../../footer.rst
