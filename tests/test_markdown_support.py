import collections
import os
import re
import unicodedata
import subprocess
import textwrap

import pymupdf

import util


def test_archive_markdown():
    """Test Archive support."""
    if pymupdf.mupdf_version_tuple < (1, 28, 0):
        print("no testing on MuPDF < 1.28.0")
        return

    path = os.path.abspath(f"{__file__}/../../tests/resources")
    md = b"![](nur-ruhig.jpg)\n\n**A referenced image.**"
    md_doc = pymupdf.open(stream=md, filetype="md", archive=path)
    pdfdata = md_doc.convert_to_pdf()
    doc = pymupdf.open(stream=pdfdata)
    page = doc[0]
    images = page.get_image_info()
    assert len(images) == 1

def test_archive_links():
    """Create an internal and an external link and confirm
    that they are correctly converted to PDF links."""
    if pymupdf.mupdf_version_tuple < (1, 28, 0):
        print("no testing on MuPDF < 1.28.0")
        return

    md = """Some text containing an external [link](http://www.google.com) to Google.
    Now an internal link to a header in this document: [Some Header](#some-header). The header is here:

    <h2 id="some-header">Some Header</h2>

    Some text following the header.
    """
    md_doc = pymupdf.open(stream=md.encode(), filetype="md")
    pdfdata = md_doc.convert_to_pdf()
    doc = pymupdf.open(stream=pdfdata)
    page = doc[0]
    links=page.get_links()
    assert len(links) == 2
    assert links[0]["uri"] == "http://www.google.com"
    assert links[0]["kind"] == pymupdf.LINK_URI
    assert links[1]["kind"] == pymupdf.LINK_GOTO


def test_markdown_style():
    print()
    if pymupdf.mupdf_version_tuple < (1, 28):
        print('test_markdown_style(): not running because mupdf<1.28.')
        return
    
    font = pymupdf.Font("tiro")
    arch = pymupdf.Archive(font.buffer, "tiro")

    css = """@font-face {font-family: sans-serif; src: url(tiro);}"""
    md = "Overriding sans-serif with Times-Roman."
    for use_css in 0, 1:
        md_doc = pymupdf.open(stream=md.encode(), filetype="md", archive=arch)
        if use_css:
            md_doc.apply_css(css)  # apply the CSS to the document

        md_pdf_stream = md_doc.convert_to_pdf()
        with pymupdf.open(stream=md_pdf_stream) as pdf_doc:
            page = pdf_doc[0]
            spans = [
                s for b in page.get_text("dict")["blocks"] for l in b["lines"] for s in l["spans"]
            ]

        assert len(spans) == 1
        print(f'test_markdown_style(): {use_css=} {spans[0]["font"]=}.')
        if use_css:
            assert "Roman" in spans[0]["font"]
        else:
            assert "Roman" not in spans[0]["font"]

def test_markdown_save():
    md = textwrap.dedent('''
            # title
            
            ## section
            
            text
            ''')
    with pymupdf.open(stream=md.encode(), filetype='md') as document_md:
        out_pdf = os.path.normpath(f'{__file__}/../../tests/test_markdown_save.pdf')
        document_md.save(out_pdf)


def test_markdown_bad_unicode():
    path_md = os.path.normpath(f'{__file__}/../../tests/resources/test_markdown_bad_unicode.md')
    path_md_pdf = os.path.normpath(f'{__file__}/../../tests/test_markdown_bad_unicode.md.pdf')
    with pymupdf.open(path_md) as md_doc:
        md_doc.save(path_md_pdf)
    
    # To check that pymupdf has done the right thing, we extract text from our
    # generated pdf and assert that it is as expected.
    with pymupdf.open(path_md_pdf) as document:
        text = document[0].get_text()
    textb = text.encode('utf8')
    print()
    print(textwrap.indent(text, '    '))
    print(f'textb:')
    for line in textb.split(b'\n'):
        print(f'    {line}')
    print(f'{pymupdf.mupdf_version_tuple=}')
    if pymupdf.mupdf_version_tuple > (1, 28, 0):
        textb_expected = (
                b'Title',
                b'A Table',
                b'Boiling Points \xc8\xb9C',
                b'min',
                b'max',
                b'avg',
                b'Noble gases',
                b'-269',
                b'-62',
                b'-170.5',
                b'Nonmetals',
                b'-253',
                b'4827',
                b'414.1',
                b'Metalloids',
                b'335',
                b'3900',
                b'741.5',
                b'Metals',
                b'357',
                b'>5000',
                b'2755.9',
                b'A List',
                b'\xe2\x80\xa2  Comment 1',
                b'\xe2\x80\xa2  Comment 2',
                b'\xe2\x80\xa2  Comment 3 with a link to Find out more',
                b'My TO-DOs',
                b'\xe2\x80\xa2  \xe2\x98\x92 Done!',
                b'\xe2\x80\xa2  \xe2\x98\x92 Also done!',
                b'\xe2\x80\xa2  \xe2\x98\x90 Still open',
                b'',
                )
    else:
        # Table is not recognised because it contains illegal utf8 sequence.
        textb_expected = (
                b'Title',
                b'A Table',
                b'|Boiling Points \xc8\xb9C|min|max|avg| |---|---|---|---| |Noble',
                b'gases|-269|-62|-170.5| |Nonmetals|-253|4827|414.1| |Metalloids|',
                b'335|3900|741.5| |Metals|357|>5000|2755.9|',
                b'A List',
                b'\xe2\x80\xa2  Comment 1',
                b'\xe2\x80\xa2  Comment 2',
                b'\xe2\x80\xa2  Comment 3 with a link to Find out more',
                b'My TO-DOs',
                b'\xe2\x80\xa2  \xe2\x98\x92 Done!',
                b'\xe2\x80\xa2  \xe2\x98\x92 Also done!',
                b'\xe2\x80\xa2  \xe2\x98\x90 Still open',
                b'',
                )
    textb_expected = b'\n'.join(textb_expected)
    if textb != textb_expected:
        print(f'textb_expected:')
        for line in textb_expected.split(b'\n'):
            print(f'    {line}')
    assert textb == textb_expected


def test_5343():
    '''
    Test with pymupdf-1.28.0 with:
        aptest/aptest.py -p pip:==1.28.0 --layout pip:==1.28.0 --4llm pip:==1.28.0 -p PyMuPDF build test -t p --pytest-path tests/test_markdown_support.py::test_5343
    '''
    print()
    print(f'{pymupdf.pymupdf_version=}')
    root = os.path.normpath(f'{__file__}/../../')
    
    # We need to reset quad_corrections and small_glyph_heights, because they
    # are modified by `import pymupdf4llm`.
    quad_corrections0 = pymupdf.TOOLS.unset_quad_corrections()
    small_glyph_heights0 = pymupdf.TOOLS.set_small_glyph_heights()
    
    pymupdf_1_28_2 = pymupdf.pymupdf_version_tuple <= (1, 28, 0)
    
    if pymupdf_1_28_2 or util._use_4llm():
        import pymupdf4llm
    
    num_errors = 0
    
    for (use_layout, invisible_text) in (
            (True, None),
            (True, 'KEEP'),
            (False, None),
            ):
        print(f'### {use_layout=}')
        print(f'### {invisible_text=}')
        if not pymupdf_1_28_2:
            if util._use_layout():
                # pymupdf.
                pymupdf.use_layout(use_layout)
            else:
                # pymupdf-lite.
                if use_layout:
                    continue
        if pymupdf_1_28_2:
            # Correct behaviour.
            expected_markdown_chars = (
                    2844,
                     969,
                    2680,
                    2829,
                    2907,
                     981,
                    )
        else:
            # pymupdf 2.x.
            if util._use_4llm() and util._use_layout():
                # Expect regression.
                if use_layout:
                    if invisible_text == 'KEEP':
                        expected_markdown_chars = (
                                 870,
                                 865,
                                 857,
                                 858,
                                 952,
                                 874,
                                )
                    else:
                        expected_markdown_chars = (
                                 163,
                                 865,
                                2538,
                                 163,
                                1140,
                                 874,
                                )
                else:
                    # pymupdf with disabled layout.
                    expected_markdown_chars = (
                            11,
                            0,
                            11,
                            11,
                            11,
                            (86, 92),
                            )
            else:
                # pymupdf-lite.
                expected_markdown_chars = (
                        0,
                        0,
                        0,
                        0,
                        0,
                        0,
                        )
        print(f'### {expected_markdown_chars=}')
        for i, name in enumerate([
                'tests/resources/test_5343_full.pdf',
                'tests/resources/test_5343_nofooter.pdf',
                'tests/resources/test_5343_nopanels.pdf',
                'tests/resources/test_5343_noshot.pdf',
                'tests/resources/test_5343_notab.pdf',
                'tests/resources/test_5343_visible.pdf',
                ]):
            path = f'{root}/{name}'
            with pymupdf.open(path) as document:
                page = document[0]
                alpha = collections.Counter()
                phrases = []
                for b in page.get_text('dict')['blocks']:
                    for l in b.get('lines', []):
                        for s in l['spans']:
                            alpha[s.get('alpha')] += len(s['text'].strip())
                            phrases.append(s['text'])
                if not pymupdf_1_28_2 and use_layout:
                    page.get_layout(return_raw=True)
                    boxes = [f'{b["class_name"]}' for b in page.layout_information if isinstance(b, dict)]
                else:
                    boxes = list()
                if util._use_4llm():
                    with pymupdf.open(path) as document2:
                        kwargs = dict(write_images=False)
                        kwargs['invisible_text'] = invisible_text
                        if pymupdf_1_28_2 or use_layout:
                            kwargs['use_ocr'] = False
                        print(f'{kwargs=}')
                        md = pymupdf4llm.to_markdown(document2, **kwargs)
                else:
                    md = ''
                path_out = f'{path}.{pymupdf.pymupdf_version}.{use_layout=}.invisible_text={invisible_text}.md'
                with open(path_out, 'w') as f:
                    f.write(md)
                if not os.environ.get('PYODIDE_ROOT'):
                    # Convert .md to .html, ignoring any error.
                    subprocess.run(f'markdown_py -f {path_out}.html {path_out}', shell=1)
                expected_len = expected_markdown_chars[i]
                if (use_layout and util._use_4llm() and not pymupdf_1_28_2
                        and hasattr(pymupdf.layout, "page_table_outputs")
                        and (invisible_text == "KEEP" or len(alpha) == 1)):
                    # Layout models can group the same text into different
                    # Markdown blocks. Check the source content directly.
                    def normalize(text):
                        text = unicodedata.normalize("NFKC", text).casefold()
                        return re.sub("[^a-z0-9]", "", text)

                    source = {normalize(t) for t in phrases if len(normalize(t)) >= 5}
                    body = normalize(md)
                    assert source and not {t for t in source if t not in body}
                    ok = True
                elif isinstance(expected_len, int):
                    ok = (len(md) == expected_len)
                else:
                    mi, ma = expected_len
                    ok = (mi <= len(md) <= ma)
                text = f'pymupdf={pymupdf.pymupdf_version} {use_layout=} {invisible_text=} {os.path.basename(name):<22} {" " if ok else "*"}{len(md)=:<4} {dict(alpha)=} {collections.Counter(boxes)=}'
                for p in ('Planning Key', 'NETCH', 'Lead time scheduling', 'Enter the site', 'Order Planning'):
                    text += f' {p!r}={p in md}'
                print(text)
                if not ok:
                    num_errors += 1
    
    if not pymupdf_1_28_2 and util._use_layout():
        pymupdf.use_layout(True)
    pymupdf.TOOLS.unset_quad_corrections(quad_corrections0)
    pymupdf.TOOLS.set_small_glyph_heights(small_glyph_heights0)
    
    print(f'{num_errors=}')
    assert num_errors == 0
