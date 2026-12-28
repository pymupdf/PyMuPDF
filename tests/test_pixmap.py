"""
Pixmap tests
* make pixmap of a page and assert bbox size
* make pixmap from a PDF xref and compare with extracted image
* pixmap from file and from binary image and compare
"""

import pymupdf
import gentle_compare

import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import pytest
import textwrap
import time
import util


scriptdir = os.path.abspath(os.path.dirname(__file__))
epub = os.path.join(scriptdir, "resources", "Bezier.epub")
pdf = os.path.join(scriptdir, "resources", "001003ED.pdf")
imgfile = os.path.join(scriptdir, "resources", "nur-ruhig.jpg")


def test_pagepixmap():
    # pixmap from an EPUB page
    doc = pymupdf.open(epub)
    page = doc[0]
    pix = page.get_pixmap()
    assert pix.irect == page.rect.irect
    pix = page.get_pixmap(alpha=True)
    assert pix.alpha
    assert pix.n == pix.colorspace.n + pix.alpha


def test_pdfpixmap():
    # pixmap from xref in a PDF
    doc = pymupdf.open(pdf)
    # take first image item of first page
    img = doc.get_page_images(0)[0]
    # make pixmap of it
    pix = pymupdf.Pixmap(doc, img[0])
    # assert pixmap properties
    assert pix.width == img[2]
    assert pix.height == img[3]
    # extract image and compare metadata
    extractimg = doc.extract_image(img[0])
    assert extractimg["width"] == pix.width
    assert extractimg["height"] == pix.height


def test_filepixmap():
    # pixmaps from file and from stream
    # should lead to same result
    pix1 = pymupdf.Pixmap(imgfile)
    stream = open(imgfile, "rb").read()
    pix2 = pymupdf.Pixmap(stream)
    assert repr(pix1) == repr(pix2)
    assert pix1.digest == pix2.digest


def test_pilsave():
    # pixmaps from file then save to pillow image
    # make pixmap from this and confirm equality
    try:
        pix1 = pymupdf.Pixmap(imgfile)
        stream = pix1.pil_tobytes("JPEG")
        pix2 = pymupdf.Pixmap(stream)
        assert repr(pix1) == repr(pix2)
    except ModuleNotFoundError:
        assert platform.system() in ('Windows', 'Emscripten') and sys.maxsize == 2**31 - 1


def test_save(tmpdir):
    # pixmaps from file then save to image
    # make pixmap from this and confirm equality
    pix1 = pymupdf.Pixmap(imgfile)
    outfile = os.path.join(tmpdir, "foo.png")
    pix1.save(outfile, output="png")
    # read it back
    pix2 = pymupdf.Pixmap(outfile)
    assert repr(pix1) == repr(pix2)


def test_setalpha():
    # pixmap from JPEG file, then add an alpha channel
    # with 30% transparency
    pix1 = pymupdf.Pixmap(imgfile)
    opa = int(255 * 0.3)  # corresponding to 30% transparency
    alphas = [opa] * (pix1.width * pix1.height)
    alphas = bytearray(alphas)
    pix2 = pymupdf.Pixmap(pix1, 1)  # add alpha channel
    pix2.set_alpha(alphas)  # make image 30% transparent
    samples = pix2.samples  # copy of samples
    # confirm correct the alpha bytes
    t = bytearray([samples[i] for i in range(3, len(samples), 4)])
    assert t == alphas

def test_color_count():
    '''
    This is known to fail if MuPDF is built without PyMuPDF's custom config.h,
    e.g. in Linux system installs.
    '''
    if os.environ.get('PYMUPDF_SYSINSTALL_ROOT'):
        print(f'test_color_count(): doing nothing in sysinstall.')
        return
    pm = pymupdf.Pixmap(imgfile)
    assert pm.color_count() == 40624

def test_memoryview():
    pm = pymupdf.Pixmap(imgfile)
    samples = pm.samples_mv
    assert isinstance( samples, memoryview)
    print( f'samples={samples} samples.itemsize={samples.itemsize} samples.nbytes={samples.nbytes} samples.ndim={samples.ndim} samples.shape={samples.shape} samples.strides={samples.strides}')
    assert samples.itemsize == 1
    assert samples.nbytes == 659817
    assert samples.ndim == 1
    assert samples.shape == (659817,)
    assert samples.strides == (1,)
    
    color = pm.pixel( 100, 100)
    print( f'color={color}')
    assert color == (83, 66, 40)

def test_samples_ptr():
    pm = pymupdf.Pixmap(imgfile)
    samples = pm.samples_ptr
    print( f'samples={samples}')
    assert isinstance( samples, int)

def test_2369():

    width, height = 13, 37
    image = pymupdf.Pixmap(pymupdf.csGRAY, width, height, b"\x00" * (width * height), False)

    with pymupdf.Document(stream=image.tobytes(output="pam"), filetype="pam") as doc:
        test_pdf_bytes = doc.convert_to_pdf()
    
    with pymupdf.Document(stream=test_pdf_bytes) as doc:
        page = doc[0]
        img_xref = page.get_images()[0][0]
        img = doc.extract_image(img_xref)
        img_bytes = img["image"]
        pymupdf.Pixmap(img_bytes)

def test_page_idx_int():
    doc = pymupdf.open(pdf)
    with pytest.raises(AssertionError):
        doc["0"]
    assert doc[0]
    assert doc[(0,0)]

def test_fz_write_pixmap_as_jpeg():
    width, height = 13, 37
    image = pymupdf.Pixmap(pymupdf.csGRAY, width, height, b"\x00" * (width * height), False)

    with pymupdf.Document(stream=image.tobytes(output="jpeg"), filetype="jpeg") as doc:
        test_pdf_bytes = doc.convert_to_pdf()

def test_3020():
    pm = pymupdf.Pixmap(imgfile)
    pm2 = pymupdf.Pixmap(pm, 20, 30, None)
    pm3 = pymupdf.Pixmap(pymupdf.csGRAY, pm)
    pm4 = pymupdf.Pixmap(pm, pm3)

def test_3050():
    if os.environ.get('PYMUPDF_SYSINSTALL_ROOT'):
        # This is known to fail if MuPDF is built without it's default
        # third-party libraries, e.g. in Linux system installs.
        print(f'test_3050(): doing nothing because known to fail if MuPDF is built without it\'s default third-party libraries, e.g. in Linux system installs.')
        return
    path = os.path.normpath(f'{__file__}/../../tests/resources/001003ED.pdf')
    with pymupdf.open(path) as pdf_file:
        page_no = 0
        page = pdf_file[page_no]
        zoom_x = 4.0
        zoom_y = 4.0
        matrix = pymupdf.Matrix(zoom_x, zoom_y)
        pix = page.get_pixmap(matrix=matrix)
        path_out = os.path.normpath(f'{__file__}/../../tests/test_3050_out.png')
        pix.save(path_out)
        print(f'{pix.width=} {pix.height=}')
        def product(x, y):
            for yy in y:
                for xx in x:
                    yield (xx, yy)
        n = 0
        # We use a small subset of the image because non-optimised build gets
        # very slow.
        for pos in product(range(100), range(100)):
            if sum(pix.pixel(pos[0], pos[1])) >= 600:
                n += 1
                pix.set_pixel(pos[0], pos[1], (255, 255, 255))
        path_out2 = os.path.normpath(f'{__file__}/../../tests/test_3050_out2.png')
        pix.save(path_out2)
        path_expected = os.path.normpath(f'{__file__}/../../tests/resources/test_3050_expected.png')
        rms = gentle_compare.pixmaps_rms(path_expected, path_out2)
        print(f'{rms=}')
        assert rms == 0
        wt = pymupdf.TOOLS.mupdf_warnings()
        assert wt == 'PDF stream Length incorrect'

def test_3058():
    doc = pymupdf.Document(os.path.abspath(f'{__file__}/../../tests/resources/test_3058.pdf'))
    images = doc[0].get_images(full=True)
    pix = pymupdf.Pixmap(doc, 17)
    
    # First bug was that `pix.colorspace` was DeviceRGB.
    assert str(pix.colorspace) == 'Colorspace(CS_CMYK) - DeviceCMYK'
    
    pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
    assert str(pix.colorspace) == 'Colorspace(CS_RGB) - DeviceRGB'
    
    # Second bug was that the image was converted to RGB via greyscale proofing
    # color space, so image contained only shades of grey. This compressed
    # easily to a .png file, so we crudely check the bug is fixed by looking at
    # size of .png file.
    path = os.path.abspath(f'{__file__}/../../tests/test_3058_out.png')
    pix.save(path)
    s = os.path.getsize(path)
    assert 1800000 < s < 2600000, f'Unexpected size of {path}: {s}'

def test_3072():
    path = os.path.abspath(f'{__file__}/../../tests/resources/test_3072.pdf')
    out = os.path.abspath(f'{__file__}/../../tests')
    
    doc = pymupdf.open(path)
    page_48 = doc[0]
    bbox = [147, 300, 447, 699]
    rect = pymupdf.Rect(*bbox)
    zoom = pymupdf.Matrix(3, 3)
    pix = page_48.get_pixmap(clip=rect, matrix=zoom)
    image_save_path = f'{out}/1.jpg'
    pix.save(image_save_path, jpg_quality=95)
    
    doc = pymupdf.open(path)
    page_49 = doc[1]
    bbox = [147, 543, 447, 768]
    rect = pymupdf.Rect(*bbox)
    zoom = pymupdf.Matrix(3, 3)
    pix = page_49.get_pixmap(clip=rect, matrix=zoom)
    image_save_path = f'{out}/2.jpg'
    pix.save(image_save_path, jpg_quality=95)
    wt = pymupdf.TOOLS.mupdf_warnings()
    assert wt == (
            "syntax error: cannot find ExtGState resource 'BlendMode0'\n"
            "encountered syntax errors; page may not be correct\n"
            "syntax error: cannot find ExtGState resource 'BlendMode0'\n"
            "encountered syntax errors; page may not be correct"
            )

def test_3134():
    doc = pymupdf.Document()
    page = doc.new_page()
    page.get_pixmap(clip=pymupdf.Rect(0, 0, 100, 100)).save("test_3134_rect.jpg")
    page.get_pixmap(clip=pymupdf.IRect(0, 0, 100, 100)).save("test_3134_irect.jpg")
    stat_rect = os.stat('test_3134_rect.jpg')
    stat_irect = os.stat('test_3134_irect.jpg')
    print(f' {stat_rect=}')
    print(f'{stat_irect=}')
    assert stat_rect.st_size == stat_irect.st_size
    
def test_3177():
    path = os.path.abspath(f'{__file__}/../../tests/resources/img-transparent.png')
    pixmap = pymupdf.Pixmap(path)
    pixmap2 = pymupdf.Pixmap(None, pixmap)


def test_3493():
    '''
    If python3-gi is installed, we check fix for #3493, where importing gi
    would load an older version of libjpeg than is used in MuPDF, and break
    MuPDF.
    
    This test is excluded by default in sysinstall tests, because running
    commands in a new venv does not seem to pick up pymupdf as expected.
    '''
    if os.environ.get('PYMUPDF_SYSINSTALL_ROOT'):
        print(f'test_3493(): doing nothing in sysinstall.')
        return
    if platform.system() != 'Linux':
        print(f'Not running because not Linux: {platform.system()=}')
        return
    
    import subprocess
    
    root = os.path.abspath(f'{__file__}/../..')
    
    venv = f'{root}/tests/resources/test_3493_venv'
    shutil.rmtree(venv, ignore_errors=1)
    
    in_path = f'{root}/tests/resources/test_3493.epub'
    
    def run(command, check=1, stdout=None):
        print(f'Running with {check=}: {command}')
        return subprocess.run(command, shell=1, check=check, stdout=stdout, text=1)
    
    def run_code(code, code_path, *, check=True, venv=None, venv_args='', pythonpath=None, stdout=None):
        code = textwrap.dedent(code)
        with open(code_path, 'w') as f:
            f.write(code)
        prefix = f'PYTHONPATH={pythonpath} ' if pythonpath else ''
        if venv:
            # Have seen this fail on Github in a curious way:
            #
            #   Running: /tmp/tmp.fBeKNLJQKk/venv/bin/python -m venv --system-site-packages /project/tests/resources/test_3493_venv
            #   Error: [Errno 2] No such file or directory: '/project/tests/resources/test_3493_venv/bin/python'
            #
            r = run(f'{sys.executable} -m venv {venv_args} {venv}', check=check)
            if r.returncode:
                return r
            r = run(f'. {venv}/bin/activate && {prefix}python {code_path}', check=check, stdout=stdout)
        else:
            r = run(f'{prefix}{sys.executable} {code_path}', check=check, stdout=stdout)
        return r
    
    # Find location of system install of `gi`.
    r = run_code(
            '''
            from gi.repository import GdkPixbuf
            import gi
            print(gi.__file__)
            '''
            ,
            f'{root}/tests/resources/test_3493_gi.py',
            check=0,
            venv=venv,
            venv_args='--system-site-packages',
            stdout=subprocess.PIPE,
            )
    if r.returncode:
        print(f'test_3493(): Not running test because --system-site-packages venv cannot import gi.')
        return
    gi = r.stdout.strip()
    gi_pythonpath = os.path.abspath(f'{gi}/../..')
    
    def do(gi):
        # Run code that will import gi and pymupdf in different orders, and
        # return contents of generated .png file as a bytes.
        out = f'{root}/tests/resources/test_3493_{gi}.png'
        run_code(
                f'''
                if {gi}==0:
                    import pymupdf
                elif {gi}==1:
                    from gi.repository import GdkPixbuf
                    import pymupdf
                elif {gi}==2:
                    import pymupdf
                    from gi.repository import GdkPixbuf
                else:
                    assert 0
                document = pymupdf.Document('{in_path}')
                page = document[0]
                print(f'{gi=}: saving to: {out}')
                page.get_pixmap().save('{out}')
                '''
                ,
                os.path.abspath(f'{root}/tests/resources/test_3493_{gi}.py'),
                pythonpath=gi_pythonpath,
                )
        with open(out, 'rb') as f:
            return f.read()
    
    out0 = do(0)
    out1 = do(1)
    out2 = do(2)
    print(f'{len(out0)=} {len(out1)=} {len(out2)=}.')
    assert out1 == out0
    assert out2 == out0


def test_3848():
    if util.skip_slow_tests('test_3848'):
        return
    if os.environ.get('PYMUPDF_RUNNING_ON_VALGRIND') == '1':
        # Takes 40m on Github.
        print(f'test_3848(): not running on valgrind because very slow.', flush=1)
        return
    if platform.python_implementation() == 'GraalVM':
        print(f'test_3848(): Not running because slow on GraalVM.')
        return
    path = os.path.normpath(f'{__file__}/../../tests/resources/test_3848.pdf')
    with pymupdf.open(path) as document:
        for i in range(len(document)):
            page = document.load_page(i)
            print(f'{page=}.')
            for annot in page.get_drawings():
                if page.get_textbox(annot['rect']):
                    rect = annot['rect']
                    pixmap = page.get_pixmap(clip=rect)
                    color_bytes = pixmap.color_topusage()


def test_3994():
    path = os.path.normpath(f'{__file__}/../../tests/resources/test_3994.pdf')
    with pymupdf.open(path) as document:
        page = document[0]
        txt_blocks = [blk for blk in page.get_text('dict')['blocks'] if blk['type']==0]
        for blk in txt_blocks:
            pix = page.get_pixmap(clip=pymupdf.Rect([int(v) for v in blk['bbox']]), colorspace=pymupdf.csRGB, alpha=False)
            percent, color = pix.color_topusage()
        wt = pymupdf.TOOLS.mupdf_warnings()
        assert wt == 'premature end of data in flate filter\n... repeated 2 times...'


def test_3448():
    path = os.path.normpath(f'{__file__}/../../tests/resources/test_3448.pdf')
    with pymupdf.open(path) as document:
        page = document[0]
        pixmap = page.get_pixmap(alpha=False, dpi=150)
        path_out = f'{path}.png'
        pixmap.save(path_out)
        print(f'Have written to: {path_out}')
    path_expected = os.path.normpath(f'{__file__}/../../tests/resources/test_3448.pdf-expected.png')
    pixmap_expected = pymupdf.Pixmap(path_expected)
    rms = gentle_compare.pixmaps_rms(pixmap, pixmap_expected)
    diff = gentle_compare.pixmaps_diff(pixmap_expected, pixmap)
    path_diff = os.path.normpath(f'{__file__}/../../tests/test_3448-diff.png')
    diff.save(path_diff)
    print(f'{rms=}')
    assert rms == 0


def test_3854():
    path = os.path.normpath(f'{__file__}/../../tests/resources/test_3854.pdf')
    with pymupdf.open(path) as document:
        page = document[0]
        pixmap = page.get_pixmap()
    pixmap.save(os.path.normpath(f'{__file__}/../../tests/test_3854_out.png'))
    
    # 2024-11-29: this is the incorrect expected output.
    path_expected_png = os.path.normpath(f'{__file__}/../../tests/resources/test_3854_expected.png')
    pixmap_expected = pymupdf.Pixmap(path_expected_png)
    pixmap_diff = gentle_compare.pixmaps_diff(pixmap_expected, pixmap)
    path_diff = os.path.normpath(f'{__file__}/../../tests/resources/test_3854_diff.png')
    pixmap_diff.save(path_diff)
    rms = gentle_compare.pixmaps_rms(pixmap, pixmap_expected)
    print(f'{rms=}.')
    if os.environ.get('PYMUPDF_SYSINSTALL_ROOT'):
        # MuPDF using external third-party libs gives slightly different
        # behaviour.
        assert rms < 2
    else:
        assert rms == 0


def test_4155():
    path = os.path.normpath(f'{__file__}/../../tests/resources/test_3854.pdf')
    with pymupdf.open(path) as document:
        page = document[0]
        pixmap = page.get_pixmap()
        mv = pixmap.samples_mv
        mvb1 = mv.tobytes()
    del page
    del pixmap
    try:
        mvb2 = mv.tobytes()
    except ValueError as e:
        print(f'Received exception: {e}')
        assert 'operation forbidden on released memoryview object' in str(e)
    else:
        assert 0, f'Did not receive expected exception when using defunct memoryview.'


def test_4336():
    if 0:
        # Compare with last classic release.
        import pickle
        path_out = os.path.normpath(f'{__file__}/../../tests/resources/test_4336_cc')
        code = textwrap.dedent(f'''
                import fitz
                import os
                import time
                import pickle
                
                path = os.path.normpath(f'{__file__}/../../tests/resources/nur-ruhig.jpg')
                pixmap = fitz.Pixmap(path)
                t = time.time()
                for i in range(10):
                    cc = pixmap.color_count()
                t = time.time() - t
                print(f'test_4336(): {{t=}}')
                with open({path_out!r}, 'wb') as f:
                    pickle.dump(cc, f)
                ''')
        path_code = os.path.normpath(f'{__file__}/../../tests/resources/test_4336.py')
        with open(path_code, 'w') as f:
            f.write(code)
        venv = os.path.normpath(f'{__file__}/../../tests/resources/test_4336_venv')
        command = f'{sys.executable} -m venv {venv}'
        command += f' && . {venv}/bin/activate'
        command += f' && pip install --force-reinstall pymupdf==1.23.8'
        command += f' && python {path_code}'
        print(f'Running: {command}', flush=1)
        subprocess.run(command, shell=1, check=1)
        with open(path_out, 'rb') as f:
            cc_old = pickle.load(f)
    else:
        cc_old = None
    path = os.path.normpath(f'{__file__}/../../tests/resources/nur-ruhig.jpg')
    pixmap = pymupdf.Pixmap(path)
    t = time.time()
    for i in range(10):
        cc = pixmap.color_count()
    t = time.time() - t
    print(f'test_4336(): {t=}')
    
    if cc_old:
        assert cc == cc_old


def test_4435():
    # This is slow, e.g. 224s.
    if util.skip_slow_tests('test_4435'):
        return
    print(f'{pymupdf.version=}')
    path = os.path.normpath(f'{__file__}/../../tests/resources/test_4435.pdf')
    with pymupdf.open(path) as document:
        page = document[2]
        print(f'Calling page.get_pixmap().', flush=1)
        if (
                pymupdf.mupdf_version_tuple >= (1, 27)
                and (
                    os.environ.get('PYODIDE_ROOT')
                    or (platform.system() == 'Windows' and sys.maxsize.bit_length()+1 == 32)
                    )
                ):
            # 2025-11-07: Expect alloc failure.
            try:
                pixmap = page.get_pixmap(alpha=False, dpi=120)
            except Exception as e:
                print(f'Received exception: {type(e)=}: {e}')
                assert isinstance(e, pymupdf.mupdf.FzErrorSystem), f'Unrecognised {type(e)=}'
                m = re.match('code=2: malloc [(][0-9]+ bytes[)] failed', str(e))
                assert m, f'Unrecognised exception text: {e}'
                return
            else:
                # Hopefully this means that mupdf has been fixed.
                assert 0, 'Expected alloc failure on pyodide'
        else:
            pixmap = page.get_pixmap(alpha=False, dpi=120)
        print(f'Called page.get_pixmap().', flush=1)
    if pymupdf.mupdf_version_tuple < (1, 27):
        assert pymupdf.TOOLS.mupdf_warnings() == 'bogus font ascent/descent values (0 / 0)\n... repeated 9 times...'
    elif pymupdf.mupdf_version_tuple >= (1, 28, 0):
        wt_expected = ('limit error: Overly large image\ncannot render glyph\n' * 42).rstrip()
        assert pymupdf.TOOLS.mupdf_warnings() == wt_expected


def test_4423():
    path = os.path.normpath(f'{__file__}/../../tests/resources/test_4423.pdf')
    with pymupdf.open(path) as document:
        path2 = f'{path}.pdf'
        ee = None
        try:
            document.save(
                    path2, 
                    garbage=4,
                    expand=1,
                    deflate=True,
                    pretty=True,
                    no_new_id=True,
                    )
        except Exception as e:
            print(f'Exception: {e}')
            ee = e
        
        assert not ee, f'Received unexpected exception: {e}'
        wt = pymupdf.TOOLS.mupdf_warnings()
        if pymupdf.mupdf_version_tuple >= (1, 28, 0):
            assert wt == ''
        else:
            assert wt == 'format error: cannot find object in xref (56 0 R)\nformat error: cannot find object in xref (68 0 R)'


def test_4445():
    if os.environ.get('PYODIDE_ROOT'):
        print('test_4445(): not running on Pyodide - cannot run child processes.')
        return
    print()
    # Test case is large so we download it instead of having it in PyMuPDF
    # git. We put it in `cache/` directory do it is not removed by `git clean`
    # (unless `-d` is specified).
    import util
    path = util.download(
            'https://github.com/user-attachments/files/19738242/ss.pdf',
            'test_4445.pdf',
            size=2671185,
            )
    with pymupdf.open(path) as document:
        page = document[0]
        pixmap = page.get_pixmap()
        print(f'{pixmap.width=}')
        print(f'{pixmap.height=}')
        assert (pixmap.width, pixmap.height) == (792, 612)
        if 0:
            path_pixmap = f'{path}.png'
            pixmap.save(path_pixmap)
            print(f'Have created {path_pixmap=}')
    wt = pymupdf.TOOLS.mupdf_warnings()
    print(f'{wt=}')
    assert wt == 'broken xref subsection, proceeding anyway.\nTrailer Size is off-by-one. Ignoring.'


def test_3806():
    print()
    print(f'{pymupdf.mupdf_version=}')
    path = os.path.normpath(f'{__file__}/../../tests/resources/test_3806.pdf')
    path_png_expected = os.path.normpath(f'{__file__}/../../tests/resources/test_3806-expected.png')
    path_png = os.path.normpath(f'{__file__}/../../tests/test_3806.png')
    
    with pymupdf.open(path) as document:
        pixmap = document[0].get_pixmap()
        pixmap.save(path_png)
        rms = gentle_compare.pixmaps_rms(path_png_expected, pixmap)
        print(f'{rms=}')
        assert rms < 0.1


def test_4388():
    print()
    path_BOZ1 = os.path.normpath(f'{__file__}/../../tests/resources/test_4388_BOZ1.pdf')
    path_BUL1 = os.path.normpath(f'{__file__}/../../tests/resources/test_4388_BUL1.pdf')
    path_correct = os.path.normpath(f'{__file__}/../../tests/resources/test_4388_BUL1.pdf.correct.png')
    path_test = os.path.normpath(f'{__file__}/../../tests/resources/test_4388_BUL1.pdf.test.png')
    
    with pymupdf.open(path_BUL1) as bul:
        pixmap_correct = bul.load_page(0).get_pixmap()
        pixmap_correct.save(path_correct)
    
    pymupdf.TOOLS.store_shrink(100)
    
    with pymupdf.open(path_BOZ1) as boz:
        boz.load_page(0).get_pixmap()

    with pymupdf.open(path_BUL1) as bul:
        pixmap_test = bul.load_page(0).get_pixmap()
        pixmap_test.save(path_test)

    rms = gentle_compare.pixmaps_rms(pixmap_correct, pixmap_test)
    print(f'{rms=}')
    assert rms == 0


def test_4699():
    path = os.path.normpath(f'{__file__}/../../tests/resources/test_4699.pdf')
    path_png_expected = os.path.normpath(f'{__file__}/../../tests/resources/test_4699.png')
    path_png_actual = os.path.normpath(f'{__file__}/../../tests/test_4699.png')
    with pymupdf.open(path) as document:
        page = document[0]
        pixmap = page.get_pixmap()
        pixmap.save(path_png_actual)
    print(f'Have saved to {path_png_actual=}.')
    rms = gentle_compare.pixmaps_rms(path_png_expected, pixmap)
    print(f'test_4699(): {rms=}')
    assert rms == 0


def test_5001():
    '''
    #5001 is fixed with mupdf>=1.28.
    '''
    if os.environ.get('PYMUPDF_SYSINSTALL_ROOT'):
        print(f'test_5001(): doing nothing in sysinstall.')
        return
    path = os.path.normpath(f'{__file__}/../../tests/resources/test_5001.pdf')
    path_expected = os.path.normpath(f'{__file__}/../../tests/resources/test_5001_expected.png')
    path_out = os.path.normpath(f'{__file__}/../../tests/test_5001_out.png')
    with pymupdf.open(path) as document:
        page = document[0]
        zoom = 0.3
        pixmap = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom))
    pixmap.save(path_out)
    rms = gentle_compare.pixmaps_rms(path_expected, pixmap)
    print()
    print(f'test_5001(): {rms=}')
    if pymupdf.mupdf_version_tuple >= (1, 28):
        assert rms == 0
    else:
        assert rms != 0
        wt = pymupdf.TOOLS.mupdf_warnings()
        assert wt


def test_5001b():
    if platform.system() == 'Windows' and int.bit_length(sys.maxsize+1) == 32:
        # module `PIL` not available - see
        # conftest.py:install_required_packages for details.
        return
    if os.environ.get('PYODIDE_ROOT'):
        print('test_2791(): not running on Pyodide - No module named \'PIL\'.')
        return
    from PIL import ImageCms  # only to fabricate an ICC profile

    icc = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
    bitmap = b"\xff" * 8          # 8x8 @ 1bpc, every bit 1 -> palette index 1 = FFFFFF (white)
    rgb = b"\x00\x80\xff" * 4     # 2x2 companion image using the colorspace directly
    draw = b"q 10 0 0 10 0 0 cm /Im1 Do Q q 80 0 0 30 10 10 cm /Im0 Do Q"
    objs = {
        1: ("<< /Type /Catalog /Pages 2 0 R >>", None),
        2: ("<< /Type /Pages /Kids [3 0 R] /Count 1 >>", None),
        3: ("<< /Type /Page /Parent 2 0 R /MediaBox [0 0 100 50] "
            "/Resources << /XObject << /Im0 5 0 R /Im1 8 0 R >> >> /Contents 4 0 R >>", None),
        4: (f"<< /Length {len(draw)} >>", draw),
        5: ("<< /Type /XObject /Subtype /Image /Width 8 /Height 8 /BitsPerComponent 1 "
            f"/ColorSpace [/Indexed 6 0 R 1 <000000FFFFFF>] /Length {len(bitmap)} >>", bitmap),
        6: ("[/ICCBased 7 0 R]", None),
        7: (f"<< /N 3 /Length {len(icc)} >>", icc),
        8: ("<< /Type /XObject /Subtype /Image /Width 2 /Height 2 /BitsPerComponent 8 "
            f"/ColorSpace 6 0 R /Length {len(rgb)} >>", rgb),
    }
    out, offsets = bytearray(b"%PDF-1.4\n"), {}
    for num in sorted(objs):
        head, data = objs[num]
        offsets[num] = len(out)
        out += f"{num} 0 obj\n{head}\n".encode()
        if data is not None:
            out += b"stream\n" + data + b"\nendstream\n"
        out += b"endobj\n"
    xref_pos = len(out)
    out += f"xref\n0 {len(objs)+1}\n0000000000 65535 f \n".encode()
    for num in sorted(objs):
        out += f"{offsets[num]:010d} 00000 n \n".encode()
    out += f"trailer\n<< /Size {len(objs)+1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF".encode()

    with pymupdf.open(stream=bytes(out), filetype="pdf") as doc:
        pix = doc[0].get_pixmap(dpi=150)
        p = pix.pixel(int(50 * 150 / 72), int(25 * 150 / 72))
        print("center of the indexed image:", p)
        path_out = os.path.normpath(f'{__file__}/../../tests/test_5001b_out.png')
        pix.save(path_out)
        if pymupdf.mupdf_version_tuple >= (1, 28):
            assert p == (255, 255, 255)
        else:
            wt = pymupdf.TOOLS.mupdf_warnings()
            assert wt
        # With pymupdf-1.27.2.3 we get incorrect (0, 0, 0).
        # With current pymupdf and mupdf-master (as of 2026-06-15) we get
        # correct (255, 255, 255).


def test_natural():
    if pymupdf.mupdf_version_tuple < (1, 28):
        print('test_natural(): Not running because segv fixed on mupdf master (1.28).')
        return
    path = os.path.normpath(f'{__file__}/../../tests/resources/test_natural.pdf')
    with pymupdf.open(path) as document:
        page = document[0]
        ctm = pymupdf.mupdf.fz_make_matrix(200 / 72, 0, 0, 200 / 72, 0, 0)
        rect = pymupdf.mupdf.ll_fz_make_rect(*page.rect)
        RGB = pymupdf.mupdf.fz_device_rgb()
        GRAY = pymupdf.mupdf.fz_device_gray()
        # displaylist = page.get_displaylist()
        # print(f"{displaylist=}, {rect=}, {ctm=}, {GRAY=}")
        # pm = mupdf.fz_new_pixmap_from_display_list_culling_text2(
        pm = pymupdf.mupdf.fz_new_pixmap_from_page_culling_text2(
            page,
            ctm,
            RGB,
            0,
            [rect],
        )
        pix=pymupdf.Pixmap(pm)
        print(f"{pix=}")    


def text_pixmap_transpositions():
    """Test that flip_rotate() is consistent with repeated applications."""
    path = os.path.normpath(f'{__file__}/../../tests/resources/test_natural.pdf')
    doc=pymupdf.open(path)
    pix = doc[0].get_pixmap()
    samples0 = pix.samples
    modes = {
        pymupdf.Pixmap.ROTATE_90: 3,
        pymupdf.Pixmap.ROTATE_180: 1,
        pymupdf.Pixmap.ROTATE_270: 3,
        pymupdf.Pixmap.FLIP_LEFT_RIGHT: 1,
        pymupdf.Pixmap.FLIP_TOP_BOTTOM: 1,
    }
    for mode, repeat in modes.items():
        new = pix.flip_rotate(mode)
        for _ in range(repeat):
            new = new.flip_rotate(mode)
        assert new.samples == samples0, "Failed for mode %s" % mode


def test_5082():
    if os.environ.get('PYODIDE_ROOT'):
        print('test_5082(): not running on Pyodide - `requests` module not available.')
        return
    print()
    path = util.download(
            'https://www.city.toyota.aichi.jp/_res/projects/default_project/_page_/001/057/466/01.pdf',
            'test_5082.pdf',
            headers={'user-agent': 'pymupdf-test'}, # Avoids html 403 failure.
            )
    print(f'test_5082(): {pymupdf.mupdf_version=}.')
    print(f'test_5082(): calling page.get_pixmap() in child process.')
    timeout = False
    try:
        cp = subprocess.run(
                [
                    sys.executable,
                    '-c',
                    f'import pymupdf; document=pymupdf.open({path!r}); page = document[0]; page.get_pixmap()',
                    ],
                check=1,
                timeout=10,
                )
    except subprocess.TimeoutExpired:
        timeout = True
    print(f'test_5082(): {timeout=}')
    if pymupdf.mupdf_version_tuple < (1, 28, 5):
        assert timeout, f'Expected timeout from {pymupdf.mupdf_version=}.'
    else:
        assert not timeout, f'Unexpected timeout from {pymupdf.mupdf_version=}.'


def test_5125():
    if os.environ.get('PYODIDE_ROOT'):
        print('test_5125(): not running on Pyodide - cannot run child processes.')
        return
        
    path = os.path.normpath(f'{__file__}/../../tests/resources/test_5125.pdf')
    e = None
    command = f'{sys.executable} -c "import pymupdf; pymupdf.open({path!r})[0].get_pixmap(dpi=200)"'
    print()
    print(f'Running: {command}', flush=1)
    try:
        cp = subprocess.run(command, shell=1, timeout=30)
    except subprocess.TimeoutExpired as ee:
        e = ee
    print(f'{e=}', flush=1)
    if pymupdf.mupdf_version_tuple >= (1, 28, 5):
        assert not e
    else:
        assert e
    

def test_5361():
    print()
    src = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 2480, 3508), False)
    pixmap = pymupdf.Pixmap(src, 1240, 1754, None)
    print(f'test_5361(): {pixmap.this.m_internal.storable.refs=}')
    if pymupdf.mupdf_version_tuple >= (1, 29):
        assert pixmap.this.m_internal.storable.refs == 1
    else:
        # Expect incorrect refcount.
        assert pixmap.this.m_internal.storable.refs == 2
