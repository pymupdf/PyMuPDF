.. include:: header.rst

.. |not_available| raw:: html

    <span class="unavailable-badge" style="display:inline-block;padding:1px 10px;border:1px solid #ff3b30;border-radius:999px;background:#000;color:#ff3b30;font-size:12px;font-weight:600;line-height:1.7;white-space:nowrap;">not available</span>

.. |no_rendering| raw:: html

    <span class="unavailable-badge" style="display:inline-block;padding:1px 10px;border:1px solid #ff3b30;border-radius:999px;background:#000;color:#ff3b30;font-size:12px;font-weight:600;line-height:1.7;white-space:nowrap;">no rendering</span>

.. _pymupdf_and_pypdf_comparison:

====================================================================
Compare PyMuPDF and pypdf
====================================================================

PyMuPDF and pypdf are the two Python PDF libraries people most often choose between. Feature lists only go so far. 

To compare the libraries, we need to run them on the same PDF and compare the results.

For this comparison this recipe runs both on one PDF, task by task, and shows the actual code and the actual output, including the coordinates each library reports, so you can see the differences for yourself.

The sample PDF is generated first, so we know exactly where everything was placed. That ground truth is the third column in every comparison.

1. Open the file and read page geometry, including a rotated page and a cropped page.
2. Understand the two coordinate systems, and convert between them.
3. Extract plain text.
4. Extract text with positions.
5. Find where images are placed.
6. Read links, annotations and form fields with their rectangles.
7. Look at tasks one library does and the other doesn't, and time text extraction on a longer document.
8. Check that, once converted, both libraries agree on every coordinate.

Tested with PyMuPDF 2.2 and pypdf 7.4.

This recipe is also available as a `Jupyter notebook <https://github.com/pymupdf/cookbook/blob/main/compare-pymupdf-and-pypdf-on-the-same-pdf/notebook.ipynb>`_ in the PyMuPDF cookbook.

Install both libraries:

.. code-block:: bash

    pip install pymupdf "pypdf[image]"

The sample PDF
--------------

The following code makes ``sample.pdf`` with three A4 pages:

- **Page 1:** a heading, a paragraph, a link, an image, a highlight annotation and a text form field, each at a position recorded in ``PLACED``.
- **Page 2:** the same kind of text on a page with ``/Rotate 90``, the way scanned landscape pages often arrive.
- **Page 3:** text on a page whose crop box is smaller than its media box, so the visible area starts 36 points in from the paper edge.

PyMuPDF is used to make the file, but nothing below depends on that: any PDF with these features would do.

.. code-block:: python

    import pymupdf
    import pypdf

    print("PyMuPDF", pymupdf.VersionBind, "| pypdf", pypdf.__version__)

    # Where everything is placed, in PyMuPDF page coordinates (top-left origin, y down)
    PLACED = {
        "heading": pymupdf.Point(72, 100),          # text baseline start
        "paragraph": pymupdf.Point(72, 130),
        "link": pymupdf.Rect(72, 140, 230, 156),
        "image": pymupdf.Rect(300, 200, 400, 250),
        "field": pymupdf.Rect(72, 300, 272, 320),
        "rotated": pymupdf.Point(72, 100),          # on page 2, before rotation
        "cropped": pymupdf.Point(72, 100),          # on page 3, measured from the paper's top-left
    }
    CROP = pymupdf.Rect(36, 36, 500, 700)

    doc = pymupdf.open()
    for _ in range(3):
        doc.new_page()
    p1, p2, p3 = doc[0], doc[1], doc[2]  # fetched after all pages exist
    p1.insert_text(PLACED["heading"], "Quarterly report", fontname="hebo", fontsize=20)
    p1.insert_text(PLACED["paragraph"], "Revenue grew 12% to 4.2 million.", fontname="helv", fontsize=11)
    p1.insert_text((72, 152), "Full results online", fontname="helv", fontsize=11, color=(0, 0, 0.8))
    p1.insert_link({"kind": pymupdf.LINK_URI, "from": PLACED["link"], "uri": "https://example.com/results"})
    pix = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 80, 40), False)
    pix.clear_with(180)
    p1.insert_image(PLACED["image"], pixmap=pix)
    p1.add_highlight_annot(p1.search_for("grew 12%")[0])
    widget = pymupdf.Widget()
    widget.field_type, widget.field_name = pymupdf.PDF_WIDGET_TYPE_TEXT, "customer"
    widget.rect, widget.field_value = PLACED["field"], "Ada Quint"
    p1.add_widget(widget)
    p2.insert_text(PLACED["rotated"], "Rotated page text", fontname="helv", fontsize=14)
    p2.set_rotation(90)
    p3.insert_text(PLACED["cropped"], "Cropped page text", fontname="helv", fontsize=14)
    p3.set_cropbox(CROP)
    doc.set_metadata({"title": "Quarterly report sample", "author": "Cookbook"})
    doc.save("sample.pdf")
    doc.close()
    print("made sample.pdf")

Output:

.. code-block:: text

    PyMuPDF 2.2 | pypdf 7.4.0
    made sample.pdf

Both libraries are opened on the same file, and kept open for the rest of this recipe:

.. code-block:: python

    mu = pymupdf.open("sample.pdf")     # PyMuPDF
    pp = pypdf.PdfReader("sample.pdf")  # pypdf
    print("pages:", mu.page_count, "|", len(pp.pages))
    print("title:", mu.metadata["title"], "|", pp.metadata.title)

Output:

.. code-block:: text

    pages: 3 | 3
    title: Quarterly report sample | Quarterly report sample

1. Page geometry
----------------

.. list-table::
   :header-rows: 1

   * - Task
     - PyMuPDF
     - pypdf
   * - Media box
     - ``page.mediabox``
     - ``page.mediabox``
   * - Crop box
     - ``page.cropbox``
     - ``page.cropbox``
   * - Rotation
     - ``page.rotation``
     - ``page.rotation``
   * - Size as displayed
     - ``page.rect``
     - compute from crop box and rotation

Both read the same boxes from the file. The difference is in what they consider "the page": PyMuPDF's ``page.rect`` is the visible page, after the crop box and rotation are applied, with its origin at the top-left. pypdf gives the boxes as stored, in PDF coordinates.

.. code-block:: python

    def r(rect):
        return "(" + ", ".join(f"{float(v):g}" for v in rect) + ")"

    print(f"{'page':6}{'rotation':10}{'PyMuPDF page.rect':22}{'PyMuPDF cropbox':22}{'pypdf cropbox':22}")
    for i in range(3):
        m, p = mu[i], pp.pages[i]
        print(f"{i + 1:<6}{m.rotation:>3} |{p.rotation:>3}   {r(m.rect):22}{r(m.cropbox):22}{r(p.cropbox):22}")

Output:

.. code-block:: text

    page  rotation  PyMuPDF page.rect     PyMuPDF cropbox       pypdf cropbox         
    1       0 |  0   (0, 0, 595, 842)      (0, 0, 595, 842)      (0, 0, 595, 842)      
    2      90 | 90   (0, 0, 842, 595)      (0, 0, 595, 842)      (0, 0, 595, 842)      
    3       0 |  0   (0, 0, 464, 664)      (36, 36, 500, 700)    (36, 142, 500, 806)   

Page 2 is 842 wide and 595 high in PyMuPDF's ``page.rect``, because it is displayed in landscape. Page 3's ``page.rect`` starts at (0, 0) and is 464 × 664, the size of the crop box.

Page 3's crop box shows the coordinate difference already. pypdf gives it as stored, ``(36, 142, 500, 806)``: left, bottom, right, top, measured up from the bottom-left corner. PyMuPDF's ``page.cropbox`` gives the same box as ``(36, 36, 500, 700)``, measured down from the media box's top-left corner.

2. Two coordinate systems
-------------------------

This is the difference that matters most when you use coordinates:

- **pypdf** reports PDF coordinates, as stored in the file. The origin is the bottom-left corner of the media box, and y goes up.
- **PyMuPDF** reports page coordinates. The origin is the top-left corner of the crop box, and y goes down, like an image or a screen. On a rotated page, text and drawing coordinates are on the unrotated page. ``page.rotation_matrix`` turns them into coordinates on the page as displayed.

PyMuPDF gives the conversion as a matrix: ``page.transformation_matrix`` maps PDF coordinates to PyMuPDF's, and its inverse goes back. The rest of this recipe uses ``pdf_to_mupdf()`` to put pypdf's numbers into PyMuPDF's system, so they can be compared directly.

.. code-block:: python

    def pdf_to_mupdf(page_number, x, y):
        """A point in PDF coordinates (pypdf) as PyMuPDF page coordinates."""
        return pymupdf.Point(x, y) * mu[page_number].transformation_matrix

    for i in range(3):
        print(f"page {i + 1}: transformation_matrix {mu[i].transformation_matrix}, "
              f"rotation_matrix {mu[i].rotation_matrix}")

Output:

.. code-block:: text

    page 1: transformation_matrix Matrix(1.0, 0.0, 0.0, -1.0, 0.0, 842.0), rotation_matrix Matrix(1.0, 0.0, 0.0, 1.0, 0.0, 0.0)
    page 2: transformation_matrix Matrix(1.0, 0.0, 0.0, -1.0, 0.0, 842.0), rotation_matrix Matrix(0.0, 1.0, -1.0, 0.0, 842.0, 0.0)
    page 3: transformation_matrix Matrix(1.0, 0.0, 0.0, -1.0, -36.0, 806.0), rotation_matrix Matrix(1.0, 0.0, 0.0, 1.0, 0.0, 0.0)

3. Plain text
-------------

.. list-table::
   :header-rows: 1

   * - Task
     - PyMuPDF
     - pypdf
   * - Text of a page
     - ``page.get_text()``
     - ``page.extract_text()``
   * - Text sorted into reading order
     - ``page.get_text(sort=True)``
     - the default order
   * - Text spaced out to look like the page
     - not built in; ``"words"`` and ``"blocks"`` give the positions to do it
     - ``page.extract_text(extraction_mode="layout")``

For simple text, both return the same words:

.. code-block:: python

    for i in range(3):
        print(f"--- page {i + 1}")
        print("PyMuPDF:", repr(mu[i].get_text()))
        print("pypdf:  ", repr(pp.pages[i].extract_text()))

Output:

.. code-block:: text

    --- page 1
    PyMuPDF: 'Quarterly report\nRevenue grew 12% to 4.2 million.\nFull results online\nAda Quint\n'
    pypdf:   'Quarterly report\nRevenue grew 12% to 4.2 million.\nFull results online\n'
    --- page 2
    PyMuPDF: 'Rotated page text\n'
    pypdf:   'Rotated page text'
    --- page 3
    PyMuPDF: 'Cropped page text\n'
    pypdf:   'Cropped page text'

One difference: PyMuPDF's text includes "Ada Quint", the value shown in the form field. Its text extraction reads what is drawn on the page, including the appearance of form fields and other annotations. pypdf's ``extract_text()`` reads the page's own content stream, which doesn't contain the field's text. Neither is wrong, but if you need field values, read them from the fields, as in section 6.

4. Text with positions
----------------------

This is where the libraries differ most:

.. list-table::
   :header-rows: 1

   * - Task
     - PyMuPDF
     - pypdf
   * - Words with boxes
     - ``page.get_text("words")``
     - |not_available|
   * - Lines and spans with font, size, origin and box
     - ``page.get_text("dict")``
     - ``extract_text(visitor_text=...)`` gives each text-showing operation, with its matrices and font size

PyMuPDF returns each word with its bounding box, and each span with its font, size and baseline origin. pypdf calls a function for each piece of text the content stream shows, with the current transformation matrix ``cm`` and text matrix ``tm``. The text's origin is the point (0, 0) transformed by ``tm × cm``. pypdf doesn't compute widths or bounding boxes, and a piece can be part of a word or several words, depending on how the PDF was written.

.. code-block:: python

    def mat_mul(a, b):
        """Multiply two PDF matrices [a b c d e f]."""
        return [a[0] * b[0] + a[1] * b[2], a[0] * b[1] + a[1] * b[3],
                a[2] * b[0] + a[3] * b[2], a[2] * b[1] + a[3] * b[3],
                a[4] * b[0] + a[5] * b[2] + b[4], a[4] * b[1] + a[5] * b[3] + b[5]]

    def pypdf_text_origins(page):
        found = []

        def visitor(text, cm, tm, font_dict, font_size):
            if text.strip():
                m = mat_mul(tm, cm)
                found.append({"text": text.strip(), "pdf_origin": (m[4], m[5]), "size": font_size})

        page.extract_text(visitor_text=visitor)
        return found

    def mupdf_spans(page):
        spans = []
        for block in page.get_text("dict")["blocks"]:
            for line in block.get("lines", []):
                for span in line["spans"]:
                    spans.append({"text": span["text"], "origin": pymupdf.Point(span["origin"]),
                                  "bbox": pymupdf.Rect(span["bbox"]), "size": span["size"], "font": span["font"]})
        return spans

    print("PyMuPDF, page.get_text('words') on page 1:")
    for w in mu[0].get_text("words")[:4]:
        print(f"   {w[4]:10} ({w[0]:.2f}, {w[1]:.2f}, {w[2]:.2f}, {w[3]:.2f})")

    print("\nPyMuPDF spans, page 1:")
    for s in mupdf_spans(mu[0]):
        print(f"   {s['text']:34} origin ({s['origin'].x:.2f}, {s['origin'].y:.2f})  {s['font']} {s['size']:g}")

    print("\npypdf visitor_text, page 1 (PDF coordinates):")
    for t in pypdf_text_origins(pp.pages[0]):
        x, y = t["pdf_origin"]
        print(f"   {t['text']:34} origin ({x:.2f}, {y:.2f})  size {t['size']:g}")

Output:

.. code-block:: text

    PyMuPDF, page.get_text('words') on page 1:
       Quarterly  (72.00, 78.60, 160.92, 106.14)
       report     (166.48, 78.60, 224.26, 106.14)
       Revenue    (72.00, 118.18, 116.02, 133.29)
       grew       (119.08, 118.18, 142.92, 133.29)

    PyMuPDF spans, page 1:
       Quarterly report                   origin (72.00, 100.00)  Helvetica-Bold 20
       Revenue grew 12% to 4.2 million.   origin (72.00, 130.00)  Helvetica 11
       Full results online                origin (72.00, 152.00)  Helvetica 11
       Ada Quint                          origin (72.00, 316.00)  Helvetica 20

    pypdf visitor_text, page 1 (PDF coordinates):
       Quarterly report                   origin (72.00, 742.00)  size 20
       Revenue grew 12% to 4.2 million.   origin (72.00, 712.00)  size 11
       Full results online                origin (72.00, 690.00)  size 11

The same text, with each library's origin and the placed position side by side, after converting pypdf's PDF coordinates with ``pdf_to_mupdf()``:

.. code-block:: python

    rows = []
    mspans = mupdf_spans(mu[0])
    for t in pypdf_text_origins(pp.pages[0]):
        span = next(s for s in mspans if s["text"] == t["text"])
        converted = pdf_to_mupdf(0, *t["pdf_origin"])
        placed = {"Quarterly report": PLACED["heading"], "Revenue grew 12% to 4.2 million.": PLACED["paragraph"]}.get(t["text"])
        rows.append((t["text"], placed, span["origin"], converted))

    print(f"{'text':34}{'placed':18}{'PyMuPDF':18}{'pypdf, converted':18}")
    for text, placed, m, p in rows:
        placed_s = f"({placed.x:g}, {placed.y:g})" if placed else "-"
        print(f"{text:34}{placed_s:18}({m.x:.2f}, {m.y:.2f})    ({p.x:.2f}, {p.y:.2f})")

Output:

.. code-block:: text

    text                              placed            PyMuPDF           pypdf, converted  
    Quarterly report                  (72, 100)         (72.00, 100.00)    (72.00, 100.00)
    Revenue grew 12% to 4.2 million.  (72, 130)         (72.00, 130.00)    (72.00, 130.00)
    Full results online               -                 (72.00, 152.00)    (72.00, 152.00)

Once converted, both put the text at the placed baseline. The difference is in what else you get: PyMuPDF gives the box around each word and span, which is what you need to highlight, redact or crop around text. With pypdf, you'd compute widths yourself from the font's width table.

Rotated and cropped pages
~~~~~~~~~~~~~~~~~~~~~~~~~

On page 2, rotated 90°, and page 3, cropped:

.. code-block:: python

    for pno, key in ((1, "rotated"), (2, "cropped")):
        span = mupdf_spans(mu[pno])[0]
        t = pypdf_text_origins(pp.pages[pno])[0]
        converted = pdf_to_mupdf(pno, *t["pdf_origin"])
        shown = span["origin"] * mu[pno].rotation_matrix
        print(f"page {pno + 1} {span['text']!r}:")
        print(f"   pypdf, PDF coordinates:            ({t['pdf_origin'][0]:.2f}, {t['pdf_origin'][1]:.2f})")
        print(f"   pypdf, converted to PyMuPDF:       ({converted.x:.2f}, {converted.y:.2f})")
        print(f"   PyMuPDF origin:                    ({span['origin'].x:.2f}, {span['origin'].y:.2f})")
        print(f"   PyMuPDF origin, as displayed:      ({shown.x:.2f}, {shown.y:.2f})")

Output:

.. code-block:: text

    page 2 'Rotated page text':
       pypdf, PDF coordinates:            (72.00, 742.00)
       pypdf, converted to PyMuPDF:       (72.00, 100.00)
       PyMuPDF origin:                    (72.00, 100.00)
       PyMuPDF origin, as displayed:      (742.00, 72.00)
    page 3 'Cropped page text':
       pypdf, PDF coordinates:            (72.00, 742.00)
       pypdf, converted to PyMuPDF:       (36.00, 64.00)
       PyMuPDF origin:                    (36.00, 64.00)
       PyMuPDF origin, as displayed:      (36.00, 64.00)

On page 2, both libraries report the text where it is on the unrotated page: pypdf at (72, 742) in PDF coordinates, PyMuPDF at (72, 100). On the page as displayed, turned 90° clockwise, the text runs down the right side, at (742, 72); PyMuPDF's ``rotation_matrix`` gives that position.

On page 3, pypdf reports (72, 742) from the media box's corner. PyMuPDF reports (36, 64), because its origin is the crop box's top-left corner, 36 points in from each edge. Both are correct; they're measured from different places.

5. Where images are placed
--------------------------

.. list-table::
   :header-rows: 1

   * - Task
     - PyMuPDF
     - pypdf
   * - List images
     - ``page.get_images()``
     - ``page.images`` (needs Pillow)
   * - Image data
     - ``doc.extract_image(xref)``
     - ``page.images[i].data``
   * - Where an image is drawn
     - ``page.get_image_info()``, or ``page.get_image_rects(xref)``
     - follow ``cm`` and ``Do`` operators with ``visitor_operand_before``

Both list the images and extract their data. Only PyMuPDF reports where each one is drawn. With pypdf, you can find the position by watching the content stream: an image is drawn by the ``Do`` operator into the unit square transformed by the current matrix, which is set by ``cm`` and saved and restored by ``q`` and ``Q``.

.. code-block:: python

    def pypdf_image_rects(page):
        stack, ctm, found = [], [1, 0, 0, 1, 0, 0], []
        xobjects = page["/Resources"].get("/XObject", {})

        def before(op, args, cm, tm):
            nonlocal ctm
            if op == b"q":
                stack.append(ctm)
            elif op == b"Q":
                ctm = stack.pop()
            elif op == b"cm":
                ctm = mat_mul([float(a) for a in args], ctm)
            elif op == b"Do" and xobjects[args[0]].get_object()["/Subtype"] == "/Image":
                corners = [(ctm[4] + ctm[0] * u + ctm[2] * v, ctm[5] + ctm[1] * u + ctm[3] * v)
                           for u, v in ((0, 0), (1, 0), (0, 1), (1, 1))]
                xs, ys = [c[0] for c in corners], [c[1] for c in corners]
                found.append({"name": args[0], "pdf_rect": (min(xs), min(ys), max(xs), max(ys))})

        page.extract_text(visitor_operand_before=before)
        return found

    print("pypdf page.images:", [(im.name, im.image.size) for im in pp.pages[0].images])
    for img in pypdf_image_rects(pp.pages[0]):
        x0, y0, x1, y1 = img["pdf_rect"]
        print(f"pypdf, from the content stream: {img['name']} at PDF ({x0:g}, {y0:g}, {x1:g}, {y1:g})"
              f" -> PyMuPDF {pymupdf.Rect(pdf_to_mupdf(0, x0, y1), pdf_to_mupdf(0, x1, y0))}")
    for info in mu[0].get_image_info(xrefs=True):
        print(f"PyMuPDF get_image_info: xref {info['xref']}, {info['width']} x {info['height']} px, "
              f"bbox {pymupdf.Rect(info['bbox'])}")
    print("placed at:", PLACED["image"])

Output:

.. code-block:: text

    pypdf page.images: [('fzImg0.png', (80, 40))]
    pypdf, from the content stream: /fzImg0 at PDF (300, 592, 400, 642) -> PyMuPDF Rect(300.0, 200.0, 400.0, 250.0)
    PyMuPDF get_image_info: xref 15, 80 x 40 px, bbox Rect(300.0, 200.0, 400.0, 250.0)
    placed at: Rect(300.0, 200.0, 400.0, 250.0)

The content-stream approach works here, but it is the simple case: a real page may draw an image inside a form XObject, which has its own matrix and resources, and that code would need to follow it. ``get_image_info()`` handles that.

6. Links, annotations and form fields
-------------------------------------

.. list-table::
   :header-rows: 1

   * - Task
     - PyMuPDF
     - pypdf
   * - Links
     - ``page.get_links()``
     - ``page["/Annots"]``, entries with ``/Subtype /Link``
   * - Annotations
     - ``page.annots()``
     - ``page["/Annots"]``
   * - Form fields
     - ``page.widgets()``
     - ``reader.get_fields()``, positions from the widget annotations

These all have a ``/Rect`` in the file, so both libraries can give their positions. pypdf returns the stored dictionary, with ``/Rect`` in PDF coordinates. PyMuPDF returns objects, with rectangles in page coordinates.

.. code-block:: python

    def pdf_rect_to_mupdf(page_number, rect):
        x0, y0, x1, y1 = (float(v) for v in rect)
        return pymupdf.Rect(pdf_to_mupdf(page_number, x0, y0), pdf_to_mupdf(page_number, x1, y1)).normalize()

    print(f"{'item':11}{'PyMuPDF':36}{'pypdf /Rect':36}{'pypdf converted'}")
    mu_items = [("link", l["from"]) for l in mu[0].get_links()]
    mu_items += [(a.type[1].lower(), a.rect) for a in mu[0].annots()]
    mu_items += [("widget", w.rect) for w in mu[0].widgets()]
    pp_items = []
    for ref in pp.pages[0]["/Annots"]:
        a = ref.get_object()
        pp_items.append((a["/Subtype"][1:].lower(), a["/Rect"]))
    for kind in ("link", "highlight", "widget"):
        m = next(r for k, r in mu_items if k == kind)
        p = next(r for k, r in pp_items if k == kind)
        print(f"{kind:11}{r([round(v, 2) for v in m]):36}{r([round(float(v), 2) for v in p]):36}"
              f"{r([round(v, 2) for v in pdf_rect_to_mupdf(0, p)])}")

    print("\nform fields:")
    print("   PyMuPDF:", [(w.field_name, w.field_value, w.field_type_string) for w in mu[0].widgets()])
    print("   pypdf:  ", {name: (f.get("/V"), f.get("/FT")) for name, f in pp.get_fields().items()})

Output:

.. code-block:: text

    item       PyMuPDF                             pypdf /Rect                         pypdf converted
    link       (72, 140, 230, 156)                 (72, 686, 230, 702)                 (72, 140, 230, 156)
    highlight  (115.52, 117.23, 171.55, 134.23)    (115.52, 707.77, 171.55, 724.77)    (115.52, 117.23, 171.55, 134.23)
    widget     (72, 300, 272, 320)                 (72, 522, 272, 542)                 (72, 300, 272, 320)

    form fields:
       PyMuPDF: [('customer', 'Ada Quint', 'Text')]
       pypdf:   {'customer': ('Ada Quint', '/Tx')}

Same rectangles, same field value. pypdf gives the raw PDF objects, which is useful when you need an entry that has no convenience property. PyMuPDF wraps them, and can also change and save them, for example with ``widget.field_value = ...`` and ``widget.update()``.

7. Tasks only one library does, and a timing
--------------------------------------------

Some tasks are in one library and not the other. Here is a short, factual list:

.. list-table::
   :header-rows: 1

   * - Task
     - PyMuPDF
     - pypdf
   * - Render a page to an image
     - ``page.get_pixmap()``
     - |no_rendering|
   * - Search text and get its rectangles
     - ``page.search_for("text")``
     - |not_available|
   * - Redact content
     - ``add_redact_annot()`` and ``apply_redactions()``
     - |not_available|
   * - OCR
     - ``page.get_textpage_ocr()``, with Tesseract
     - |not_available|
   * - Install
     - compiled wheels for common platforms
     - pure Python, no compiled parts
   * - License
     - AGPL, or a commercial license from Artifex
     - BSD-3-Clause

Both can merge, split, rotate and encrypt documents, add pages, and read and write metadata and bookmarks.

For example, finding "4.2 million" and its position is one call in PyMuPDF:

.. code-block:: python

    print("PyMuPDF search_for:", [r(rect) for rect in mu[0].search_for("4.2 million")])

Output:

.. code-block:: text

    PyMuPDF search_for: ['(183.276, 118.175, 232.787, 133.289)']

Timing depends on the document and the machine, so take the next result as one example, not a benchmark. It makes a 300-page document with a few paragraphs on each page, and times extracting all the text with each library, taking the best of three runs.

.. code-block:: python

    import time

    big = pymupdf.open()
    text = "The quick brown fox jumps over the lazy dog. " * 6
    for i in range(300):
        page = big.new_page()
        for k in range(8):
            spare = page.insert_textbox(pymupdf.Rect(72, 72 + k * 80, 523, 150 + k * 80), text, fontname="helv", fontsize=10)
            assert spare >= 0, "text didn't fit its box"
    big.save("big.pdf")
    big.close()

    def with_pymupdf():
        with pymupdf.open("big.pdf") as d:
            return "\n".join(page.get_text() for page in d)

    def with_pypdf():
        return "\n".join(page.extract_text() for page in pypdf.PdfReader("big.pdf").pages)

    def best_of(fn, runs=3):
        times = []
        for _ in range(runs):
            start = time.perf_counter()
            result = fn()
            times.append(time.perf_counter() - start)
        return min(times), result

    mu_time, mu_text = best_of(with_pymupdf)
    pp_time, pp_text = best_of(with_pypdf)
    print(f"PyMuPDF: {mu_time:.2f} s, {len(mu_text):,} characters")
    print(f"pypdf:   {pp_time:.2f} s, {len(pp_text):,} characters")
    faster, slower = ("PyMuPDF", "pypdf") if mu_time < pp_time else ("pypdf", "PyMuPDF")
    print(f"{faster} was faster on this file, by a factor of {max(mu_time, pp_time) / min(mu_time, pp_time):.1f}")
    print(f"same words: {mu_text.split() == pp_text.split()}")

Output:

.. code-block:: text

    PyMuPDF: 0.39 s, 648,299 characters
    pypdf:   0.22 s, 647,999 characters
    pypdf was faster on this file, by a factor of 1.7
    same words: True

8. Check that both libraries agree
----------------------------------

Everything compared above, gathered in one check: each position from pypdf, converted with ``pdf_to_mupdf()``, must be within 0.01 points of PyMuPDF's, and both must match where the sample put it. This confirms the conversion, so you can mix the two libraries in one pipeline if you need to, for example reading with one and writing with the other.

.. code-block:: python

    TOL = 0.01
    problems = []

    def close(a, b):
        return all(abs(u - v) <= TOL for u, v in zip(a, b))

    # text baselines
    for pno, text, placed in ((0, "Quarterly report", PLACED["heading"]),
                              (0, "Revenue grew 12% to 4.2 million.", PLACED["paragraph"]),
                              (1, "Rotated page text", PLACED["rotated"]),
                              (2, "Cropped page text", PLACED["cropped"] - CROP.tl)):
        m = next(s["origin"] for s in mupdf_spans(mu[pno]) if s["text"] == text)
        p = pdf_to_mupdf(pno, *next(t["pdf_origin"] for t in pypdf_text_origins(pp.pages[pno]) if t["text"] == text))
        if not (close(m, p) and close(m, placed)):
            problems.append(f"{text}: PyMuPDF {m}, pypdf {p}, placed {placed}")

    # image
    x0, y0, x1, y1 = pypdf_image_rects(pp.pages[0])[0]["pdf_rect"]
    p = pymupdf.Rect(pdf_to_mupdf(0, x0, y1), pdf_to_mupdf(0, x1, y0))
    m = pymupdf.Rect(mu[0].get_image_info()[0]["bbox"])
    if not (close(m, p) and close(m, PLACED["image"])):
        problems.append(f"image: PyMuPDF {m}, pypdf {p}")

    # link and widget
    for kind, placed in (("link", PLACED["link"]), ("widget", PLACED["field"])):
        m = next(r for k, r in mu_items if k == kind)
        p = pdf_rect_to_mupdf(0, next(r for k, r in pp_items if k == kind))
        if not (close(m, p) and close(m, placed)):
            problems.append(f"{kind}: PyMuPDF {m}, pypdf {p}, placed {placed}")

    for p in problems:
        print("-", p)
    assert not problems, "the libraries disagree"
    print("both libraries agree on every position, to within", TOL, "points, and match the placed positions")

Output:

.. code-block:: text

    both libraries agree on every position, to within 0.01 points, and match the placed positions

Summary
-------

- **Both libraries read the same PDF facts.** Boxes, rotation, text, link and annotation rectangles and form values all agree, once coordinates are converted.
- **They use different coordinates.** pypdf reports PDF coordinates: media box origin, y up. PyMuPDF reports page coordinates: crop box origin, y down, on the unrotated page. ``page.transformation_matrix`` converts between them, and ``page.rotation_matrix`` gives positions on the page as displayed.
- **PyMuPDF gives more positional detail out of the box:** word and span boxes, image placement, search hits, and rendering. pypdf gives you the content-stream operations and matrices, from which you can compute positions yourself in simple cases.
- **pypdf is pure Python and BSD-licensed;** PyMuPDF uses compiled MuPDF and is AGPL or commercially licensed. Which matters more depends on your project.

Limits to know
--------------

- **One sample.** This PDF is simple and was written by one tool. Text extraction from complex PDFs, with ligatures, unusual encodings, Type 3 fonts or tagged structure, can differ between the libraries in ways this sample doesn't show. Try both on your own documents.
- **Versions.** Both libraries change quickly. The calls here are for PyMuPDF 2.2 and pypdf 7.4.
- **Timing.** The timing is one synthetic document on one machine. This file uses a built-in font and simple text, and pypdf was faster on it in the run saved here. Part of the reason is likely that PyMuPDF's ``get_text()`` analyzes the layout of every page, grouping characters into words, lines and blocks with their boxes, which is extra work when all you want is plain text. Results on real documents, with embedded fonts, many pages or complex layouts, can differ in either direction. Measure with your own files before deciding on speed.

Next steps
----------

- Run sections 3 and 4 on a PDF from your own work, and compare the text both libraries return.
- If you mix the libraries, keep ``pdf_to_mupdf()`` and its inverse at the boundary, so coordinates are never compared across systems by accident.

.. include:: footer.rst
