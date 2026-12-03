.. include:: ../../header.rst

.. raw:: html

    <script>
        document.getElementById("headerSearchWidget").action = '../../search.html';
    </script>


.. _Page_Drawings:

=====================
Page: vector graphics
=====================

.. highlight:: python

Methods of :ref:`Page` for extracting vector graphics (lines, curves, rectangles and fills) and for drawing new ones. For drawing several objects in one go, use :meth:`Page.new_shape` and the :ref:`Shape` class.

For the parameters these methods share (color, fill, line width, dashes, opacity and morphing), see :ref:`Shape_Page_CommonParams`. For the other :ref:`Page` methods and attributes, see :doc:`index`.


Extracting vector graphics
--------------------------

.. class:: Page
   :no-index:

   .. method:: get_drawings(extended=False)

      Return the vector graphics of the page. These are instructions which draw lines, rectangles, quadruples or curves, including properties like colors, transparency, line width and dashing, etc. Alternative terms are "line art" and "drawings".

      :returns: a list of dictionaries. Each dictionary item contains one or more single draw commands belonging together: they have the same properties (colors, dashing, etc.). This is called a **"path"** in PDF, so we adopted that name here, but the method **works for all document types**.

      The path dictionary for fill, stroke and fill-stroke paths has been designed to be compatible with class :ref:`Shape`. There are the following keys:

      ============== ============================================================================
      Key            Value
      ============== ============================================================================
      closePath      Same as the parameter in :ref:`Shape`.
      color          Stroke color (see :ref:`Shape`).
      dashes         Dashed line specification (see :ref:`Shape`).
      even_odd       Fill colors of area overlaps -- same as the parameter in :ref:`Shape`.
      fill           Fill color  (see :ref:`Shape`).
      items          List of draw commands: lines, rectangles, quads or curves.
      lineCap        Number 3-tuple, use its max value on output with :ref:`Shape`.
      lineJoin       Same as the parameter in :ref:`Shape`.
      fill_opacity   fill color transparency (see :ref:`Shape`). (New in v1.18.17)
      stroke_opacity stroke color transparency  (see :ref:`Shape`). (New in v1.18.17)
      rect           Page area covered by this path. Information only.
      layer          name of applicable Optional Content Group. (New in v1.22.0)
      level          the hierarchy level if `extended=True`. (New in v1.22.0)
      seqno          command number when building page appearance. (New in v1.19.0)
      type           type of this path. (New in v1.18.17)
      width          Stroke line width. (see :ref:`Shape`).
      ============== ============================================================================

      Key `"opacity"` has been replaced by the new keys `"fill_opacity"` and `"stroke_opacity"`. This is now compatible with the corresponding parameters of :meth:`Shape.finish`. (Changed in v1.18.17)


      For paths other than groups or clips, key `"type"` takes one of the following values:

      * **"f"** -- this is a *fill-only* path. Only key-values relevant for this operation have a meaning, not applicable ones are present with a value of ``None``: `"color"`, `"lineCap"`, `"lineJoin"`, `"width"`, `"closePath"`, `"dashes"` and should be ignored.
      * **"s"** -- this is a *stroke-only* path. Similar to previous, key `"fill"` is present with value ``None``.
      * **"fs"** -- this is a path performing combined *fill* and *stroke* operations.

      Each item in `path["items"]` is one of the following:

      * `("l", p1, p2)` - a line from p1 to p2 (:ref:`Point` objects).
      * `("c", p1, p2, p3, p4)` - cubic Bézier curve **from p1 to p4** (p2 and p3 are the control points). All objects are of type :ref:`Point`.
      * `("re", rect, orientation)` - a :ref:`Rect`. Multiple rectangles within the same path are now detected (changed in v1.18.17). Integer `orientation` is 1 resp. -1 indicating whether the enclosed area is rotated left (1 = anti-clockwise), or resp. right [#f7]_ (changed in v1.19.2).
      * `("qu", quad)` - a :ref:`Quad`. 3 or 4 consecutive lines are detected to actually represent a :ref:`Quad` (changed in v1.19.2:). (New in v1.18.17)

      .. note::, quads and rectangles are more reliably recognized as such. (Starting with v1.19.2)

      Using class :ref:`Shape`, you should be able to recreate the original drawings on a separate (PDF) page with high fidelity under normal, not too sophisticated circumstances. Please see the following comments on restrictions. A coding draft can be found in :ref:`How to Extract Drawings <RecipesDrawingAndGraphics_Extract_Drawings>`.

      Specifying `extended=True` significantly alters the output. Most importantly, new dictionary types are present: "clip" and "group". All paths will now be organized in a hierarchic structure which is encoded by the new integer key "level", the hierarchy level. Each group or clip establishes a new hierarchy, which applies to all subsequent paths having a *larger* level value. (New in v1.22.0)

      Any path with a smaller level value than its predecessor will end the scope of (at least) the preceding hierarchy level. A "clip" path with the same level as the preceding clip will end the scope of that clip. Same is true for groups. This is best explained by an example::

         +------+------+--------+------+--------+
         | line | lvl0 | lvl1   | lvl2 |  lvl3  |
         +------+------+--------+------+--------+
         |  0   | clip |        |      |        |
         |  1   |      | fill   |      |        |
         |  2   |      | group  |      |        |
         |  3   |      |        | clip |        |
         |  4   |      |        |      | stroke |
         |  5   |      |        | fill |        |  ends scope of clip in line 3
         |  6   |      | stroke |      |        |  ends scope of group in line 2
         |  7   |      | clip   |      |        |
         |  8   | fill |        |      |        |  ends scope of line 0
         +------+------+--------+------+--------+

      The clip in line 0 applies to line including line 7. Group in line 2 applies to lines 3 to 5, clip in line 3 only applies to line 4.

      "stroke" in line 4 is under control of "group" in line 2 and "clip" in line 3 (which in turn is a subset of line 0 clip).

      * **"clip"** dictionary. Its values (most importantly "scissor") remain valid / apply as long as following dictionaries have a **larger "level"** value.

        ============== ============================================================================
        Key            Value
        ============== ============================================================================
        closePath      Same as in "stroke" or "fill" dictionaries
        even_odd       Same as in "stroke" or "fill" dictionaries
        items          Same as in "stroke" or "fill" dictionaries
        rect           Same as in "stroke" or "fill" dictionaries
        layer          Same as in "stroke" or "fill" dictionaries
        level          Same as in "stroke" or "fill" dictionaries
        scissor        the clip rectangle
        type           "clip"
        ============== ============================================================================

      * "group" dictionary. Its values remain valid (apply) as long as following dictionaries have a **larger "level"** value. Any dictionary with an equal or lower level end this group.

        ============== ============================================================================
        Key            Value
        ============== ============================================================================
        rect           Same as in "stroke" or "fill" dictionaries
        layer          Same as in "stroke" or "fill" dictionaries
        level          Same as in "stroke" or "fill" dictionaries
        isolated       (bool) Whether this group is isolated
        knockout       (bool) Whether this is a "Knockout Group"
        blendmode      Name of the BlendMode, default is "Normal"
        opacity        Float value in range [0, 1].
        type           "group"
        ============== ============================================================================

      .. note:: The method is based on the output of :meth:`Page.get_cdrawings` -- which is much faster, but requires somewhat more attention processing its output.

      |history_begin|

      * New in v1.18.0
      * Changed in v1.18.17
      * Changed in v1.19.0: add "seqno" key, remove "clippings" key
      * Changed in v1.19.1: "color" / "fill" keys now always are either are RGB tuples or `None`. This resolves issues caused by exotic colorspaces.
      * Changed in v1.19.2: add an indicator for the *"orientation"* of the area covered by an "re" item.
      * Changed in v1.22.0: add new key `"layer"` which contains the name of the Optional Content Group of the path (or `None`).
      * Changed in v1.22.0: add parameter `extended` to also return clipping and group paths.

      |history_end|


   .. method:: get_cdrawings(extended=False, callback=None, method=None)

      Extract the vector graphics on the page. Apart from following technical differences, functionally equivalent to :meth:`Page.get_drawings`, but much faster:

      * Every path type only contains the relevant keys, e.g. a stroke path has no `"fill"` color key. See comment in method :meth:`Page.get_drawings`.
      * Coordinates are given as :data:`point_like`, :data:`rect_like` and :data:`quad_like` **tuples** -- not as :ref:`Point`, :ref:`Rect`, :ref:`Quad` objects.

      If performance is a concern, consider using this method: Compared to versions earlier than 1.18.17, you should see much shorter response times. We have seen pages that required 2 seconds then, now only need 200 ms with this method.

      :arg bool extended: also return clipping and group paths, like :meth:`Page.get_drawings`.
      :arg callback: optional. If a callable is given (and *method* is ``None``), it is called with each path dictionary instead of collecting the paths in a list. If *method* is given, this is the object whose method is called.
      :arg str method: optional name of a method of *callback*. If given, `getattr(callback, method)(path)` is called for each path dictionary.

      :returns: a list of path dictionaries, or ``None`` if *callback* is callable or *method* is given.

      |history_begin|

      * New in v1.18.17
      * Changed in v1.19.0: removed "clippings" key, added "seqno" key.
      * Changed in v1.19.1: always generate RGB color tuples.
      * Changed in v1.22.0: added new key `"layer"` which contains the name of the Optional Content Group of the path (or `None`).
      * Changed in v1.22.0: added parameter `extended` to also return clipping paths.

      |history_end|


   .. method:: cluster_drawings(clip=None, drawings=None, x_tolerance=3, y_tolerance=3, final_filter=True)

      Cluster vector graphics (synonyms are line-art or drawings) based on their geometrical vicinity. The method walks through the output of :meth:`Page.get_drawings` and joins paths whose `path["rect"]` are closer to each other than some tolerance values (given in the arguments). The result is a list of rectangles that each wrap things like tables (with gridlines), pie charts, bar charts, etc.

      :arg rect_like clip: only consider paths inside this area. The default is the full page.

      :arg list drawings: (optional) provide a previously generated output of :meth:`Page.get_drawings`. If `None` the method will execute the method.

      :arg float x_tolerance / y_tolerance: Assume vector graphics to be close enough neighbors for belonging to the same rectangle. Default is 3 points.

      :arg bool final_filter: If `True` (default), the method will to remove rectangles having width or height smaller than the respective tolerance value. If `False` no such filtering is done.

      |history_begin|

      * New in v1.24.2

      |history_end|


Drawing
-------

.. class:: Page
   :no-index:

   .. method:: new_shape()

      PDF only: Create a new :ref:`Shape` object for the page.

      :rtype: :ref:`Shape`
      :returns: a new :ref:`Shape` to use for compound drawings. See description there.


   .. index::
      pair: closePath; draw_line
      pair: color; draw_line
      pair: dashes; draw_line
      pair: fill; draw_line
      pair: lineCap; draw_line
      pair: lineJoin; draw_line
      pair: lineJoin; draw_line
      pair: morph; draw_line
      pair: overlay; draw_line
      pair: width; draw_line
      pair: stroke_opacity; draw_line
      pair: fill_opacity; draw_line
      pair: oc; draw_line

   .. method:: draw_line(p1, p2, color=(0,), dashes=None, width=1, lineCap=0, lineJoin=0, overlay=True, morph=None, stroke_opacity=1, fill_opacity=1, oc=0)

      PDF only: Draw a line from *p1* to *p2* (:data:`point_like` \s). See :meth:`Shape.draw_line`.

      |history_begin|

      * Changed in v1.18.4

      |history_end|


   .. index::
      pair: breadth; draw_zigzag
      pair: closePath; draw_zigzag
      pair: color; draw_zigzag
      pair: dashes; draw_zigzag
      pair: fill; draw_zigzag
      pair: lineCap; draw_zigzag
      pair: lineJoin; draw_zigzag
      pair: morph; draw_zigzag
      pair: overlay; draw_zigzag
      pair: width; draw_zigzag
      pair: stroke_opacity; draw_zigzag
      pair: fill_opacity; draw_zigzag
      pair: oc; draw_zigzag

   .. method:: draw_zigzag(p1, p2, breadth=2, color=(0,), dashes=None, width=1, lineCap=0, lineJoin=0, overlay=True, morph=None, stroke_opacity=1, fill_opacity=1, oc=0)

      PDF only: Draw a zigzag line from *p1* to *p2* (:data:`point_like` \s). See :meth:`Shape.draw_zigzag`.

      |history_begin|

      * Changed in v1.18.4

      |history_end|


   .. index::
      pair: breadth; draw_squiggle
      pair: closePath; draw_squiggle
      pair: color; draw_squiggle
      pair: dashes; draw_squiggle
      pair: fill; draw_squiggle
      pair: lineCap; draw_squiggle
      pair: lineJoin; draw_squiggle
      pair: morph; draw_squiggle
      pair: overlay; draw_squiggle
      pair: width; draw_squiggle
      pair: stroke_opacity; draw_squiggle
      pair: fill_opacity; draw_squiggle
      pair: oc; draw_squiggle

   .. method:: draw_squiggle(p1, p2, breadth=2, color=(0,), dashes=None, width=1, lineCap=0, lineJoin=0, overlay=True, morph=None, stroke_opacity=1, fill_opacity=1, oc=0)

      PDF only: Draw a squiggly (wavy, undulated) line from *p1* to *p2* (:data:`point_like` \s). See :meth:`Shape.draw_squiggle`.

      |history_begin|

      * Changed in v1.18.4

      |history_end|


   .. index::
      pair: closePath; draw_circle
      pair: color; draw_circle
      pair: dashes; draw_circle
      pair: fill; draw_circle
      pair: lineCap; draw_circle
      pair: lineJoin; draw_circle
      pair: morph; draw_circle
      pair: overlay; draw_circle
      pair: width; draw_circle
      pair: stroke_opacity; draw_circle
      pair: fill_opacity; draw_circle
      pair: oc; draw_circle

   .. method:: draw_circle(center, radius, color=(0,), fill=None, morph=None, dashes=None, width=1, lineCap=0, lineJoin=0, overlay=True, stroke_opacity=1, fill_opacity=1, oc=0)

      PDF only: Draw a circle around *center* (:data:`point_like`) with a radius of *radius*. See :meth:`Shape.draw_circle`.

      |history_begin|

      * Changed in v1.18.4

      |history_end|


   .. index::
      pair: closePath; draw_oval
      pair: color; draw_oval
      pair: dashes; draw_oval
      pair: fill; draw_oval
      pair: lineCap; draw_oval
      pair: lineJoin; draw_oval
      pair: morph; draw_oval
      pair: overlay; draw_oval
      pair: width; draw_oval
      pair: stroke_opacity; draw_oval
      pair: fill_opacity; draw_oval
      pair: oc; draw_oval

   .. method:: draw_oval(rect, color=(0,), fill=None, dashes=None, morph=None, width=1, lineCap=0, lineJoin=0, overlay=True, stroke_opacity=1, fill_opacity=1, oc=0)

      PDF only: Draw an oval (ellipse) within the given :data:`rect_like` or :data:`quad_like`. See :meth:`Shape.draw_oval`.

      |history_begin|

      * Changed in v1.18.4

      |history_end|


   .. index::
      pair: closePath; draw_sector
      pair: color; draw_sector
      pair: dashes; draw_sector
      pair: fill; draw_sector
      pair: fullSector; draw_sector
      pair: lineCap; draw_sector
      pair: lineJoin; draw_sector
      pair: morph; draw_sector
      pair: overlay; draw_sector
      pair: width; draw_sector
      pair: stroke_opacity; draw_sector
      pair: fill_opacity; draw_sector
      pair: oc; draw_sector

   .. method:: draw_sector(center, point, beta, color=(0,), fill=None, dashes=None, fullSector=True, morph=None, width=1, closePath=False, lineCap=0, lineJoin=0, overlay=True, stroke_opacity=1, fill_opacity=1, oc=0)

      PDF only: Draw a circular sector, optionally connecting the arc to the circle's center (like a piece of pie). See :meth:`Shape.draw_sector`.

      |history_begin|

      * Changed in v1.18.4

      |history_end|


   .. index::
      pair: closePath; draw_polyline
      pair: color; draw_polyline
      pair: dashes; draw_polyline
      pair: fill; draw_polyline
      pair: lineCap; draw_polyline
      pair: lineJoin; draw_polyline
      pair: morph; draw_polyline
      pair: overlay; draw_polyline
      pair: width; draw_polyline
      pair: stroke_opacity; draw_polyline
      pair: fill_opacity; draw_polyline
      pair: oc; draw_polyline

   .. method:: draw_polyline(points, color=(0,), fill=None, dashes=None, width=1, morph=None, lineCap=0, lineJoin=0, overlay=True, closePath=False, stroke_opacity=1, fill_opacity=1, oc=0)

      PDF only: Draw several connected lines defined by a sequence of :data:`point_like` \s. See :meth:`Shape.draw_polyline`.

      |history_begin|

      * Changed in v1.18.4

      |history_end|


   .. index::
      pair: closePath; draw_bezier
      pair: color; draw_bezier
      pair: dashes; draw_bezier
      pair: fill; draw_bezier
      pair: lineCap; draw_bezier
      pair: lineJoin; draw_bezier
      pair: morph; draw_bezier
      pair: overlay; draw_bezier
      pair: width; draw_bezier
      pair: stroke_opacity; draw_bezier
      pair: fill_opacity; draw_bezier
      pair: oc; draw_bezier

   .. method:: draw_bezier(p1, p2, p3, p4, color=(0,), fill=None, dashes=None, width=1, morph=None, closePath=False, lineCap=0, lineJoin=0, overlay=True, stroke_opacity=1, fill_opacity=1, oc=0)

      PDF only: Draw a cubic Bézier curve from *p1* to *p4* with the control points *p2* and *p3* (all are :data:`point_like` \s). See :meth:`Shape.draw_bezier`.

      |history_begin|

      * Changed in v1.18.4

      |history_end|


   .. index::
      pair: closePath; draw_curve
      pair: color; draw_curve
      pair: dashes; draw_curve
      pair: fill; draw_curve
      pair: lineCap; draw_curve
      pair: lineJoin; draw_curve
      pair: morph; draw_curve
      pair: overlay; draw_curve
      pair: width; draw_curve
      pair: stroke_opacity; draw_curve
      pair: fill_opacity; draw_curve
      pair: oc; draw_curve

   .. method:: draw_curve(p1, p2, p3, color=(0,), fill=None, dashes=None, width=1, morph=None, closePath=False, lineCap=0, lineJoin=0, overlay=True, stroke_opacity=1, fill_opacity=1, oc=0)

      PDF only: This is a special case of *draw_bezier()*. See :meth:`Shape.draw_curve`.

      |history_begin|

      * Changed in v1.18.4

      |history_end|


   .. index::
      pair: closePath; draw_rect
      pair: color; draw_rect
      pair: dashes; draw_rect
      pair: fill; draw_rect
      pair: lineCap; draw_rect
      pair: lineJoin; draw_rect
      pair: morph; draw_rect
      pair: overlay; draw_rect
      pair: width; draw_rect
      pair: stroke_opacity; draw_rect
      pair: fill_opacity; draw_rect
      pair: radius; draw_rect
      pair: oc; draw_rect

   .. method:: draw_rect(rect, color=(0,), fill=None, dashes=None, width=1, lineCap=0, lineJoin=0, morph=None, overlay=True, stroke_opacity=1, fill_opacity=1, oc=0, radius=None)

      PDF only: Draw a rectangle. See :meth:`Shape.draw_rect`.

      |history_begin|

      * Changed in v1.18.4
      * Changed in v1.22.0: Added parameter *radius*.

      |history_end|


   .. index::
      pair: closePath; draw_quad
      pair: color; draw_quad
      pair: dashes; draw_quad
      pair: fill; draw_quad
      pair: lineCap; draw_quad
      pair: lineJoin; draw_quad
      pair: morph; draw_quad
      pair: overlay; draw_quad
      pair: width; draw_quad
      pair: stroke_opacity; draw_quad
      pair: fill_opacity; draw_quad
      pair: oc; draw_quad

   .. method:: draw_quad(quad, color=(0,), fill=None, dashes=None, width=1, lineCap=0, lineJoin=0, morph=None, overlay=True, stroke_opacity=1, fill_opacity=1, oc=0)

      PDF only: Draw a quadrilateral. See :meth:`Shape.draw_quad`.

      |history_begin|

      * Changed in v1.18.4

      |history_end|


.. rubric:: Footnotes

.. [#f7] In PDF, an area enclosed by some lines or curves can have a property called "orientation". This is significant for switching on or off the fill color of that area when there exist multiple area overlaps - see discussion in method :meth:`Shape.finish` using the "non-zero winding number" rule. While orientation of curves, quads, triangles and other shapes enclosed by lines always was detectable, this has been impossible for "re" (rectangle) items in the past. Adding the orientation parameter now delivers the missing information.

.. include:: ../../footer.rst
