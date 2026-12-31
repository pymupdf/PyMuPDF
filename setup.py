#! /usr/bin/env python3

'''
Overview:

    Build script for PyMuPDF, supporting PEP-517 and simple command-line usage.

    We hard-code the URL of the MuPDF .tar.gz file that we require. This
    generally points to a particular source release on mupdf.com.

    Default behaviour:

        Building an sdist:
            As of 2024-002-28 we no longer download the MuPDF .tar.gz file and
            embed it within the sdist. Instead it will be downloaded at build
            time.

        Building PyMuPDF:
            We first download the hard-coded mupdf .tar.gz file.

            Then we extract and build MuPDF locally, before building PyMuPDF
            itself. So PyMuPDF will always be built with the exact MuPDF
            release that we require.


Environmental variables:

    If building with system MuPDF (PYMUPDF_SETUP_MUPDF_BUILD is empty string):
    
        CFLAGS
        CXXFLAGS
        LDFLAGS
            Added to c, c++, and link commands.
        
        PYMUPDF_INCLUDES
            Colon-separated extra include paths.
        
        PYMUPDF_MUPDF_LIB
            Directory containing MuPDF libraries, (libmupdf.so,
            libmupdfcpp.so).
    
    PIPCL_SHOW_ENV
        If '0', we do not show environment variables on startup.
    
    PYMUPDF_SETUP_DEVENV
        Location of devenv.com on Windows. If unset we search for it - see
        wdev.py. if that fails we use just 'devenv.com'.

    PYMUPDF_SETUP_DUMMY
        If 1, we build dummy sdist and wheel with no files.
    
    PYMUPDF_SETUP_LIBCLANG
        For internal testing.
        
    PYMUPDF_SETUP_MUPDF_BUILD
        If unset or '-', use internal hard-coded default MuPDF location.
        Otherwise overrides location of MuPDF when building PyMuPDF:
            Empty string:
                Build PyMuPDF with the system MuPDF.
            A string starting with 'git:':
                We use `git` commands to clone/update a local MuPDF checkout.
                Should match `git:[--branch <branch>][--tag <tag>][<remote>]`.
                If <remote> is omitted we use a default.
                For example:
                    PYMUPDF_SETUP_MUPDF_BUILD="git:--branch master"
                Passed as <text> arg to pipcl.git_get().
            Otherwise:
                Location of mupdf directory.
    
    PYMUPDF_SETUP_MUPDF_BSYMBOLIC
        If '0' we do not link libmupdf.so with -Bsymbolic.
    
    PYMUPDF_SETUP_MUPDF_TESSERACT
        If '0' we build MuPDF without Tesseract.
    
    PYMUPDF_SETUP_MUPDF_BUILD_TYPE
        Controls build type of mupdf/pymupdf extensions. Supported values are:
            debug
            debugo (debug build with optimisations)
            memento
            release (default)
    
    PYMUPDF_SETUP_MUPDF_BUILD_TYPE2
        Controls build type of MuPDF only, overriding
        PYMUPDF_SETUP_MUPDF_BUILD_TYPE.
        
        Supported values are:
            debug
            debugo (debug build with optimisations)
            memento
            release (default)
    
    PYMUPDF_SETUP_FAKE_NOGIL
        If '1' we (incorrectly) claim we are thread-safe.

    PYMUPDF_SETUP_MUPDF_CLEAN
        Unix only. If '1', we do a clean MuPDF build.

    PYMUPDF_SETUP_MUPDF_REFCHECK_IF
        Should be preprocessor statement to enable MuPDF reference count
        checking.
        
        As of 2024-09-27, MuPDF default is `#ifndef NDEBUG`.

    PYMUPDF_SETUP_MUPDF_TRACE_IF
        Should be preprocessor statement to enable MuPDF runtime diagnostics in
        response to environment variables such as MUPDF_trace.
        
        As of 2024-09-27, MuPDF default is `#ifndef NDEBUG`.

    PYMUPDF_SETUP_MUPDF_THIRD
        If '0' and we are building on Linux with the system MuPDF
        (i.e. PYMUPDF_SETUP_MUPDF_BUILD=''), then don't link with
        `-lmupdf-third`.
    
    PYMUPDF_SETUP_MUPDF_VS_UPGRADE
        If '1' we run mupdf `scripts/mupdfwrap.py` with `--vs-upgrade 1` to
        help Windows builds work with Visual Studio versions newer than 2019.
        
        If undefined and we are running on windows-arm, we also specify
        `--vs-upgrade 1`, because otherwise the mupdf build fails.

    PYMUPDF_SETUP_MUPDF_TGZ
        If set, overrides location of MuPDF .tar.gz file:
            Empty string:
                Do not download MuPDF .tar.gz file. Sdist's will not contain
                MuPDF.

            A string containing '://':
                The URL from which to download the MuPDF .tar.gz file. Leaf
                must match mupdf-*.tar.gz.

            Otherwise:
                The path of local mupdf git checkout. We put all files in this
                checkout known to git into a local tar archive.

    PYMUPDF_SETUP_MUPDF_OVERWRITE_CONFIG
        If '0' we do not overwrite MuPDF's include/mupdf/fitz/config.h with
        PyMuPDF's own configuration file, before building MuPDF.
    
    PYMUPDF_SETUP_MUPDF_REBUILD
        If 0 we do not (re)build mupdf.
    
    PYMUPDF_SETUP_PATH_4LLM
        Location of pymupdf4llm checkout; if set, we embed 4llm code into the
        generated wheel.

        Also see `General information about PYMUPDF_SETUP_PATH_4LLM and
        PYMUPDF_SETUP_PATH_LAYOUT` below.
    
    PYMUPDF_SETUP_PATH_LAYOUT
        Location of pymupdf_layout checkout. If set, we embed layout code into
        the generated wheel and require MuInfer and MuOCR at runtime.

        Also see `General information about PYMUPDF_SETUP_PATH_4LLM and
        PYMUPDF_SETUP_PATH_LAYOUT` below.
    
    PYMUPDF_SETUP_PY_LIMITED_API
        If not '0', we build for current Python's stable ABI.

        However if PYMUPDF_SETUP_THREAD_SAFE=1 the default is to not build for
        the stable ABI because, as of 2026-12-22 Python does not support it
        with free threads.
    
    PYMUPDF_SETUP_REQUIRE_LAYOUT_4LLM
        If '0', we do not depend on the empty pymupdf_layout and pymupdf4llm
        packages used to support upgrades from 1.x.
        Use this only for standalone installations in clean environments.
    
    PYMUPDF_SETUP_THREAD_SAFE
        Experimental. If '1':
        * We require that we are being built with free-thread Python.
        * We build thread-safe MuPDF.
        * We do not call mupdf.reinit_singlethreaded() on startup,
          so each pymupdf thread will have its own fz_context.
        * By default we do not build for the limited api,
          because it is not supported by free threading python.
        * As of 2026-12-15, we don't attempt to make pymupdf code thread-safe.

    PYMUPDF_SETUP_URL_WHEEL
        If set, we use an existing wheel instead of building a new wheel.
        
        If starts with `http://` or `https://`:
            If ends with '/', we append our wheel name and download. Otherwise
            we download directly.
        
        If starts with `file://`:
            If ends with '/' we look for a matching wheel name, `using
            pipcl.wheel_name_match()` to cope with differing platform tags,
            for example our `manylinux2014_x86_64` will match with an existing
            wheel with `manylinux2014_x86_64.manylinux_2_17_x86_64`.
        
        Any other prefix is an error.

    PYMUPDF_SETUP_SWIG
        If set, we use this instead of `swig`.
    
    PYMUPDF_SETUP_SWIG_PIP
        If set, we use this when requesting swig from build frontend.
        For example:
            PYMUPDF_SETUP_SWIG_PIP=swig         # build with latest swig on pypi.org.
            PYMUPDF_SETUP_SWIG_PIP=swig==4.4.0  # build with swig-4.4.0.
    
    WDEV_VS_YEAR
        If set, we use as Visual Studio year, for example '2019' or '2022'.

    WDEV_VS_GRADE
        If set, we use as Visual Studio grade, for example 'Community' or
        'Professional' or 'Enterprise'.

General information about PYMUPDF_SETUP_PATH_4LLM and PYMUPDF_SETUP_PATH_LAYOUT

    Supported combinations:

        PYMUPDF_SETUP_PATH_4LLM unset
        PYMUPDF_SETUP_PATH_LAYOUT unset
            We build package pymupdf-lite, which contains only the core pymupdf
            code.

        PYMUPDF_SETUP_PATH_4LLM set
        PYMUPDF_SETUP_PATH_LAYOUT unset
            We build package pymupdf-mid, which contains pymupdf code and 4llm
            code.
            
            This is experimental and will currently fail various tests.

        PYMUPDF_SETUP_PATH_4LLM unset
        PYMUPDF_SETUP_PATH_LAYOUT set
            Unsupported.

        PYMUPDF_SETUP_PATH_4LLM set
        PYMUPDF_SETUP_PATH_LAYOUT set
            We build package pymupdf, which contains pymupdf code, 4llm code
            and layout code.
'''

import glob
import io
import os
import textwrap
import time
import platform
import re
import shlex
import shutil
import stat
import subprocess
import sys
import sysconfig
import tarfile
import traceback
import urllib.request
import zipfile

import pipcl


log = pipcl.log0

run = pipcl.run

log(f'### Starting.')
pipcl.show_system()

g_root = os.path.abspath( f'{__file__}/..')

PYMUPDF_SETUP_PY_LIMITED_API = os.environ.get('PYMUPDF_SETUP_PY_LIMITED_API')
assert PYMUPDF_SETUP_PY_LIMITED_API in (None, '', '0', '1'), \
        f'Should be "", "0", "1" or undefined: {PYMUPDF_SETUP_PY_LIMITED_API=}.'

PYMUPDF_SETUP_URL_WHEEL =  os.environ.get('PYMUPDF_SETUP_URL_WHEEL')
log(f'{PYMUPDF_SETUP_URL_WHEEL=}')

PYMUPDF_SETUP_DUMMY = os.environ.get('PYMUPDF_SETUP_DUMMY')
log(f'{PYMUPDF_SETUP_DUMMY=}')

PYMUPDF_SETUP_SWIG = os.environ.get('PYMUPDF_SETUP_SWIG')
PYMUPDF_SETUP_FAKE_NOGIL = os.environ.get('PYMUPDF_SETUP_FAKE_NOGIL')
PYMUPDF_SETUP_THREAD_SAFE = os.environ.get('PYMUPDF_SETUP_THREAD_SAFE')

PYMUPDF_SETUP_MUPDF_VS_UPGRADE = os.environ.get('PYMUPDF_SETUP_MUPDF_VS_UPGRADE')

PYMUPDF_SETUP_PATH_LAYOUT = os.environ.get('PYMUPDF_SETUP_PATH_LAYOUT')
PYMUPDF_SETUP_PATH_4LLM = os.environ.get('PYMUPDF_SETUP_PATH_4LLM')

PYMUPDF_SETUP_REQUIRE_LAYOUT_4LLM = os.environ.get('PYMUPDF_SETUP_REQUIRE_LAYOUT_4LLM')
Py_GIL_DISABLED = sysconfig.get_config_var('Py_GIL_DISABLED')

if PYMUPDF_SETUP_THREAD_SAFE == '1':
    assert Py_GIL_DISABLED == 1, (
            f'{PYMUPDF_SETUP_THREAD_SAFE=} requires free-threading python, but {Py_GIL_DISABLED=}.'
            )

if PYMUPDF_SETUP_PY_LIMITED_API is None:
    if Py_GIL_DISABLED:
        # 2026-12-15: Python has no support for limited api and free threads.
        # See PEP 803 and PEP 809
        g_py_limited_api = False
    else:
        assert PYMUPDF_SETUP_THREAD_SAFE != '1'
        g_py_limited_api = True
else:
    assert PYMUPDF_SETUP_PY_LIMITED_API in ('0', '1'), f'{PYMUPDF_SETUP_PY_LIMITED_API=}'
    g_py_limited_api = (PYMUPDF_SETUP_PY_LIMITED_API == '1')


# PyMuPDF version.
version_p = '2.4'

version_mupdf = '1.28.7'

g_requires_dist = list()
g_extras = []


def _layout_requirements(layout):
    path = os.path.join(layout, 'layout-requirements.txt')
    with open(path, encoding='utf-8-sig') as f:
        lines = (line.strip() for line in f)
        requirements = [line for line in lines if line and not line.startswith('#')]
    if not requirements:
        raise ValueError(f'No dependencies listed in {path}')
    return requirements


if PYMUPDF_SETUP_PATH_LAYOUT:
    g_requires_dist.extend(_layout_requirements(PYMUPDF_SETUP_PATH_LAYOUT))
    # The full wheel uses one copy of the CPU library and the OCR packs.
    g_requires_dist += ['muinfer==0.1.0', 'muocr==0.3.3']

    if PYMUPDF_SETUP_REQUIRE_LAYOUT_4LLM != '0':
        g_requires_dist += [
                f'pymupdf_layout=={version_p}',
                ]

if PYMUPDF_SETUP_PATH_4LLM:
    # Only the standalone 4LLM page classifier loads ONNX Runtime.
    g_extras.append('ort')
    g_requires_dist += [
            'onnxruntime; extra == "ort"',
            'psutil',
            'tabulate',
            ]
    if PYMUPDF_SETUP_REQUIRE_LAYOUT_4LLM != '0':
        g_requires_dist += [
                f'pymupdf4llm=={version_p}',
                ]

if PYMUPDF_SETUP_PATH_LAYOUT and PYMUPDF_SETUP_PATH_4LLM:
    g_package_name = 'pymupdf'
elif PYMUPDF_SETUP_PATH_4LLM:
    g_package_name = 'pymupdf-mid'
elif PYMUPDF_SETUP_PATH_LAYOUT:
    assert 0, f'Use of PYMUPDF_SETUP_PATH_LAYOUT without PYMUPDF_SETUP_PATH_4LLM is not supported.'
else:
    g_package_name = 'pymupdf-lite'


def _vs_upgrade():
    '''
    Returns true if we should upgrade mupdf's Visual Studio build files before
    build.
    '''
    if PYMUPDF_SETUP_MUPDF_VS_UPGRADE == '1':
        return True
    if (PYMUPDF_SETUP_MUPDF_VS_UPGRADE is None
            and platform.system() == 'Windows'
            and platform.machine() == 'ARM64'
            ):
        # Windows-arm builds require vs upgrade.
        return True
    return False

def mupdf_win32_infix():
    '''
    Returns subdirectory in mupdf:platform/ that contains windows
    libraries. Usually 'win32', but if we have told mupdf to upgrade the VS
    project files it will be 'win32-vs-upgrade'.
    '''
    if _vs_upgrade():
        return 'win32-vs-upgrade'
    else:
        return 'win32'


def tar_check(path, mode='r:gz', prefix=None, remove=False):
    '''
    Checks items in tar file have same <top-directory>, or <prefix> if not None.

    We fail if items in tar file have different top-level directory names.

    path:
        The tar file.
    mode:
        As tarfile.open().
    prefix:
        If not None, we fail if tar file's <top-directory> is not <prefix>.
    
    Returns the directory name (which will be <prefix> if not None).
    '''
    with tarfile.open( path, mode) as t:
        items = t.getnames()
        assert items
        item = items[0]
        assert not item.startswith('./') and not item.startswith('../')
        s = item.find('/')
        if s == -1:
            prefix_actual = item + '/'
        else:
            prefix_actual = item[:s+1]
        if prefix:
            assert prefix == prefix_actual, f'{path=} {prefix=} {prefix_actual=}'
        for item in items[1:]:
            assert item.startswith( prefix_actual), f'prefix_actual={prefix_actual!r} != item={item!r}'
    return prefix_actual


def tar_extract(path, mode='r:gz', prefix=None, exists='raise'):
    '''
    Extracts tar file into single local directory.
    
    We fail if items in tar file have different <top-directory>.

    path:
        The tar file.
    mode:
        As tarfile.open().
    prefix:
        If not None, we fail if tar file's <top-directory> is not <prefix>.
    exists:
        What to do if <top-directory> already exists:
            'raise': raise exception.
            'remove': remove existing file/directory before extracting.
            'return': return without extracting.
    
    Returns the directory name (which will be <prefix> if not None, with '/'
    appended if not already present).
    '''
    prefix_actual = tar_check( path, mode, prefix)
    if os.path.exists( prefix_actual):
        if exists == 'raise':
            raise Exception( f'Path already exists: {prefix_actual!r}')
        elif exists == 'remove':
            remove( prefix_actual)
        elif exists == 'return':
            log( f'Not extracting {path} because already exists: {prefix_actual}')
            return prefix_actual
        else:
            assert 0, f'Unrecognised exists={exists!r}'
    assert not os.path.exists( prefix_actual), f'Path already exists: {prefix_actual}'
    log( f'Extracting {path}')
    with tarfile.open( path, mode) as t:
        t.extractall()
    return prefix_actual


mupdf_tgz = os.path.abspath( f'{__file__}/../mupdf.tgz')

def get_mupdf_internal(out, location=None, local_tgz=None):
    '''
    Gets MuPDF as either a .tgz or a local directory.
    
    Args:
        out:
            Either 'dir' (we return name of local directory containing mupdf) or 'tgz' (we return
            name of local .tgz file containing mupdf).
        location:
            First, if None we set to hard-coded default URL or git location.
            If starts with 'git:', should be remote git location.
            Otherwise if containing '://' should be URL for .tgz.
            Otherwise should path of local mupdf checkout.
        local_tgz:
            If not None, must be local .tgz file.
    Returns:
        (path, location):
            `path` is absolute path of local directory or .tgz containing
            MuPDF, or None if we are to use system MuPDF.

            `location_out` is `location` if not None, else the hard-coded
            default location.
                
    '''
    log(f'get_mupdf_internal(): {out=} {location=}')
    assert out in ('dir', 'tgz')
    if location is None:
        location = f'https://mupdf.com/downloads/archive/mupdf-{version_mupdf}-source.tar.gz'
        #location = 'git:--branch master https://github.com/ArtifexSoftware/mupdf.git'
    
    if location == '':
        # Use system mupdf.
        return None, location
    
    local_dir = None
    if local_tgz:
        assert os.path.isfile(local_tgz)
    elif location.startswith( 'git:'):
        local_dir = 'mupdf-git'
        pipcl.git_get(local_dir, text=location, remote='https://github.com/ArtifexSoftware/mupdf.git')
        
        # Show sha of checkout.
        run(
                f'cd {local_dir} && git show --pretty=oneline|head -n 1',
                check = False,
                prefix = 'mupdf git id: ',
                )
    elif '://' in location:
        # Download .tgz.
        local_tgz = os.path.basename( location)
        suffix = '.tar.gz'
        assert location.endswith(suffix), f'Unrecognised suffix in remote URL {location=}.'
        name = local_tgz[:-len(suffix)]
        log( f'Download {location=} {local_tgz=} {name=}')
        if os.path.exists(local_tgz):
            try:
                tar_check(local_tgz, 'r:gz', prefix=f'{name}/')
            except Exception as e:
                log(f'Not using existing file {local_tgz} because invalid tar data: {e}')
                pipcl.fs_remove( local_tgz)
        if os.path.exists(local_tgz):
            log(f'Not downloading from {location} because already present: {local_tgz!r}')
        else:
            log(f'Downloading from {location=} to {local_tgz=}.')
            urllib.request.urlretrieve( location, local_tgz + '-')
            os.rename(local_tgz + '-', local_tgz)
            assert os.path.exists( local_tgz)
            tar_check( local_tgz, 'r:gz', prefix=f'{name}/')
    else:
        assert os.path.isdir(location), f'Local MuPDF does not exist: {location=}'
        local_dir = location
    
    assert bool(local_dir) != bool(local_tgz)
    if out == 'dir':
        if not local_dir:
            assert local_tgz
            local_dir = tar_extract( local_tgz, exists='return')
        return os.path.abspath( local_dir), location
    elif out == 'tgz':
        if not local_tgz:
            # Create .tgz containing git files in `local_dir`.
            assert local_dir
            if local_dir.endswith( '/'):
                local_dir = local_dir[:-1]
            top = os.path.basename(local_dir)
            local_tgz = f'{local_dir}.tgz'
            log( f'Creating .tgz from git files. {top=} {local_dir=} {local_tgz=}')
            pipcl.fs_remove( local_tgz)
            with tarfile.open( local_tgz, 'w:gz') as f:
                for name in pipcl.git_items( local_dir, submodules=True):
                    path = os.path.join( local_dir, name)
                    if os.path.isfile( path):
                        path2 = f'{top}/{name}'
                        log(f'Adding {path=} {path2=}.')
                        f.add( path, path2, recursive=False)
        return os.path.abspath( local_tgz), location
    else:
        assert 0, f'Unrecognised {out=}'
            
        

def get_mupdf_tgz():
    '''
    Creates .tgz file called containing MuPDF source, for inclusion in an
    sdist.
    
    What we do depends on environmental variable PYMUPDF_SETUP_MUPDF_TGZ; see
    docs at start of this file for details.

    Returns name of top-level directory within the .tgz file.
    '''
    name, location = get_mupdf_internal( 'tgz', os.environ.get('PYMUPDF_SETUP_MUPDF_TGZ'))
    return name, location


def get_mupdf(path=None, sha=None):
    '''
    Downloads and/or extracts mupdf and returns (path, location) where `path`
    is the local mupdf directory and `location` is where it came from.

    Exact behaviour depends on environmental variable
    PYMUPDF_SETUP_MUPDF_BUILD; see docs at start of this file for details.
    '''
    m = os.environ.get('PYMUPDF_SETUP_MUPDF_BUILD')
    if m == '-':
        # This allows easy specification in Github actions.
        m = None
    if m is None and os.path.isfile(mupdf_tgz):
        # This makes us use tgz inside sdist.
        log(f'Using local tgz: {mupdf_tgz=}')
        return get_mupdf_internal('dir', local_tgz=mupdf_tgz)
    return get_mupdf_internal('dir', m)


def msys2():
    return platform.system().startswith('MSYS_NT-')

if os.environ.get('PYODIDE') == '1':
    if os.environ.get('OS') != 'pyodide':
        log('PYODIDE=1, setting OS=pyodide.')
        os.environ['OS'] = 'pyodide'

def pyodide():
    return os.environ.get('OS') == 'pyodide'


def build():
    '''
    pipcl.py `build_fn()` callback.
    '''
    #pipcl.show_sysconfig()
    build_type = os.environ.get( 'PYMUPDF_SETUP_MUPDF_BUILD_TYPE', 'release')
    assert build_type in ('debug', 'debugo', 'memento', 'release'), \
            f'Unrecognised build_type={build_type!r}'
    
    build_type_mupdf = os.environ.get( 'PYMUPDF_SETUP_MUPDF_BUILD_TYPE2', build_type)
    assert build_type_mupdf in ('debug', 'debugo', 'memento', 'release'), \
            f'Unrecognised build_type={build_type_mupdf!r}'
    
    version_p_tuple = pipcl.version_to_tuple(version_p)

    if 1:
        # Download MuPDF.
        #
        mupdf_local, mupdf_location = get_mupdf()
        pipcl.log(f'get_mupdf() => {mupdf_local=} {mupdf_location=}')
        if mupdf_local:
            mupdf_version_tuple = get_mupdf_version(mupdf_local)
        # else we cannot determine version this way and do not use it

        overwrite_config = os.environ.get('PYMUPDF_SETUP_MUPDF_OVERWRITE_CONFIG', '1') == '1'

        PYMUPDF_SETUP_MUPDF_REFCHECK_IF = os.environ.get('PYMUPDF_SETUP_MUPDF_REFCHECK_IF')
        PYMUPDF_SETUP_MUPDF_TRACE_IF = os.environ.get('PYMUPDF_SETUP_MUPDF_TRACE_IF')

        # Build MuPDF shared libraries.
        #
        if pipcl.windows():
            mupdf_build_dir = build_mupdf_windows(
                    mupdf_local,
                    build_type_mupdf,
                    overwrite_config,
                    g_py_limited_api,
                    PYMUPDF_SETUP_MUPDF_REFCHECK_IF,
                    PYMUPDF_SETUP_MUPDF_TRACE_IF,
                    PYMUPDF_SETUP_FAKE_NOGIL,
                    PYMUPDF_SETUP_THREAD_SAFE,
                    )
        else:
            mupdf_build_dir = build_mupdf_unix(
                    mupdf_local,
                    build_type_mupdf,
                    overwrite_config,
                    g_py_limited_api,
                    PYMUPDF_SETUP_MUPDF_REFCHECK_IF,
                    PYMUPDF_SETUP_MUPDF_TRACE_IF,
                    PYMUPDF_SETUP_SWIG,
                    PYMUPDF_SETUP_FAKE_NOGIL,
                    PYMUPDF_SETUP_THREAD_SAFE,
                    )
        log( f'build(): mupdf_build_dir={mupdf_build_dir!r}')
        if mupdf_local:
            mupdf_include = [f'{mupdf_local}/include', f'{mupdf_local}/platform/c++/include']
        else:
            mupdf_include = list()
        if mupdf_build_dir:
            mupdf_lib = mupdf_build_dir
        else:
            mupdf_lib = None
    
    elif g_include_pymupdf or g_include_layout:
        import pymupdf.mupdf_info
        mupdf_include, mupdf_lib = pymupdf.mupdf_info.devel()
    
    # Get flags etc to use with pipcl.build_extension().
    (compiler_extra, linker_extra, includes, defines, optimise, debug, libpaths, libs, libraries) \
        = _extension_flags(
                mupdf_local,
                mupdf_include,
                mupdf_lib,
                build_type,
                )
    log(f'_build_extension(): {g_py_limited_api=} {defines=}')
    compile_extra_cpp = ''
    if pipcl.darwin():
        # Avoids `error: cannot pass object of non-POD type
        # 'std::nullptr_t' through variadic function; call will abort at
        # runtime` when compiling `mupdf::pdf_dict_getl(..., nullptr)`.
        compile_extra_cpp += ' -Wno-non-pod-varargs'
        # Avoid errors caused by mupdf's C++ bindings' exception classes
        # not having `nothrow` to match the base exception class.
        compile_extra_cpp += ' -std=gnu++14'
    
    if 1:
        # Build `extra` module.
        #
        log('Building PyMuPDF `extra` module.')
        path_so_leaf = pipcl.build_extension(
                name = 'extra',
                path_i = f'{g_root}/src/extra.i',
                outdir = f'{g_root}/src/build',
                includes = includes,
                defines = defines,
                libpaths = libpaths,
                libs = libs,
                compiler_extra = compiler_extra,
                linker_extra = linker_extra,
                optimise = optimise,
                debug = debug,
                prerequisites_swig = None,
                prerequisites_compile = includes,
                prerequisites_link = libraries,
                py_limited_api = g_py_limited_api,
                swig = PYMUPDF_SETUP_SWIG,
                nogil = (PYMUPDF_SETUP_FAKE_NOGIL=='1' or PYMUPDF_SETUP_THREAD_SAFE=='1'),
                compiler_extra_cpp = compile_extra_cpp,
                )
    
    # Generate list of (from, to) items to return to pipcl.
    ret = list()    
    
    to_dir = 'pymupdf/'
    to_dir_d = f'{to_dir}/mupdf-devel'
    
    if 1:
        # Add implementation files.
        ret.append( (f'{g_root}/src/__init__.py', to_dir) )
        ret.append( (f'{g_root}/src/__main__.py', to_dir) )
        ret.append( (f'{g_root}/src/pymupdf.py', to_dir) )
        ret.append( (f'{g_root}/src/table.py', to_dir) )
        ret.append( (f'{g_root}/src/_textsearch.py', to_dir) )
        ret.append( (f'{g_root}/src/_table_refine.py', to_dir) )
        ret.append( (f'{g_root}/src/_table_data.py', to_dir) )
        ret.append( (f'{g_root}/src/_table_spans.py', to_dir) )
        ret.append( (f'{g_root}/src/_table_union.py', to_dir) )
        ret.append( (f'{g_root}/src/_table_headers.py', to_dir) )
        ret.append( (f'{g_root}/src/utils.py', to_dir) )
        ret.append( (f'{g_root}/src/_wxcolors.py', to_dir) )
        ret.append( (f'{g_root}/src/_apply_pages.py', to_dir) )
        ret.append( (f'{g_root}/src/show_features.py', to_dir) )
        ret.append( (f'{g_root}/src/unified_field_model.py', to_dir) )
        ret.append( (f'{g_root}/src/build/extra.py', to_dir) )
        ret.append( (b'', f'{to_dir}/py.typed') )
        ret.append( (f'{g_root}/src/build/{path_so_leaf}', to_dir) )

        # Add support for `fitz` backwards compatibility.
        ret.append( (f'{g_root}/src/fitz___init__.py', 'fitz/__init__.py') )
        ret.append( (f'{g_root}/src/fitz_table.py', 'fitz/table.py') )
        ret.append( (f'{g_root}/src/fitz_utils.py', 'fitz/utils.py') )

    if mupdf_build_dir:
        # Add MuPDF Python API.
        
        ret.append( (f'{mupdf_build_dir}/mupdf.py', to_dir) )

        # Add MuPDF shared libraries.
        if pipcl.windows():
            wp = pipcl.wdev.WindowsPython()
            ret.append( (f'{mupdf_build_dir}/_mupdf.pyd', to_dir) )
            ret.append( (f'{mupdf_build_dir}/mupdfcpp{wp.cpu.windows_suffix}.dll', to_dir) )

            # Add Windows .lib files.
            mupdf_build_dir2 = _windows_lib_directory(mupdf_local, build_type)
            ret.append( (f'{mupdf_build_dir2}/mupdfcpp{wp.cpu.windows_suffix}.lib', f'{to_dir_d}/lib/') )
            # MuPDF-1.25+ language bindings build also builds libmuthreads.
            ret.append( (f'{mupdf_build_dir2}/libmuthreads.lib', f'{to_dir_d}/lib/') )
        elif pipcl.darwin():
            ret.append( (f'{mupdf_build_dir}/_mupdf.so', to_dir) )
            ret.append( (f'{mupdf_build_dir}/libmupdfcpp.so', to_dir) )
            ret.append( (f'{mupdf_build_dir}/libmupdf.dylib', to_dir) )
            ret.append( (f'{mupdf_build_dir}/libmupdf-threads.a', f'{to_dir_d}/lib/') )
        elif pyodide():
            ret.append( (f'{mupdf_build_dir}/_mupdf.so', to_dir) )
            ret.append( (f'{mupdf_build_dir}/libmupdfcpp.so', to_dir) )
            ret.append( (f'{mupdf_build_dir}/libmupdf.so', to_dir) )
        else:
            ret.append( (f'{mupdf_build_dir}/_mupdf.so', to_dir) )
            ret.append( (pipcl.get_soname(f'{mupdf_build_dir}/libmupdfcpp.so'), to_dir) )
            ret.append( (pipcl.get_soname(f'{mupdf_build_dir}/libmupdf.so'), to_dir) )
            ret.append( (f'{mupdf_build_dir}/libmupdf-threads.a', f'{to_dir_d}/lib/') )

        # Add MuPDF C and C++ headers to `mupdf-devel/`. Would prefer to use
        # pipcl.git_items() but hard-coded mupdf tree is not a git
        # checkout.
        #
        for root in (
                f'{mupdf_local}/include',
                f'{mupdf_local}/platform/c++/include',
                ):
            for dirpath, dirnames, filenames in os.walk(root):
                for filename in filenames:
                    if not filename.endswith('.h'):
                        continue
                    header_abs = os.path.join(dirpath, filename)
                    assert header_abs.startswith(root)
                    header_rel = header_abs[len(root)+1:]
                    ret.append( (f'{header_abs}', f'{to_dir_d}/include/{header_rel}') )
        
        # Add mupdf_devel.py with _mupdf_devel() fn.
        mupdf_version_tuple = get_mupdf_version(mupdf_local)
        mupdf_version_tuple_text = (str(i) for i in mupdf_version_tuple)
        mupdf_version = '.'.join(mupdf_version_tuple_text)
        
        code = textwrap.dedent(f"""
                import os
                import platform
                import re
                
                def log(text):
                    print(text, flush=1)
                
                mupdf_version = {mupdf_version!r}
                mupdf_version_tuple = {mupdf_version_tuple!r}
                
                def devel(make_links=True):
                    '''
                    Allows PyMuPDF installation to be used to compile and link programmes that
                    use the MuPDF C/C++ API.

                    Args:
                        make_links:
                            If true, then on non-windows we also create softlinks to any shared
                            libraries that are supplied with a version suffix; this allows them
                            to be used in a link command.

                            For example we create links such as:

                            site-packages/pymupdf/
                                libmupdf.so -> libmupdf.so.26.7
                                libmupdfcpp.so -> libmupdfcpp.so.26.7

                    Returns: (mupdf_include, mupdf_lib).
                        mupdf_include:
                            Path of MuPDF include directory within PyMuPDF install.
                        mupdf_lib
                            Path of MuPDF library directory within PyMuPDF install.
                    '''
                    import platform

                    log(f'{{mupdf_version=}}')

                    p = os.path.normpath(f'{{__file__}}/..')

                    mupdf_include = f'{{p}}/mupdf-devel/include'

                    if platform.system() == 'Windows':
                        # Separate .lib files are used at build time.
                        mupdf_lib = f'{{p}}/mupdf-devel/lib'
                    else:
                        # .so files are used for both buildtime and runtime linking.
                        mupdf_lib = p
                    log(f'Within installed PyMuPDF:')
                    log(f'    {{mupdf_include=}}')
                    log(f'    {{mupdf_lib=}}')

                    assert os.path.isdir(mupdf_include), f'Not a directory: {{mupdf_include=}}.'
                    assert os.path.isdir(mupdf_lib), f'Not a directory: {{mupdf_lib=}}.'

                    if platform.system() != 'Windows' and make_links:
                        # Make symbolic links within the installed pymupdf module so
                        # that ld can find libmupdf.so etc. This is a bit of a hack, but
                        # necessary because wheels cannot contain symbolic links.
                        #
                        # For example we create `libmupdf.so -> libmupdf.so.24.8`.
                        #
                        # We are careful to only create symlinks for the expected MuPDF
                        # version, in case old .so files from a previous install are still
                        # in place.
                        #
                        log(f'Creating symlinks in {{mupdf_lib=}} for MuPDF-{{mupdf_version}} .so files.')
                        regex_suffix = mupdf_version.split('.')[1:3]
                        regex_suffix = '[.]'.join(regex_suffix)
                        mupdf_lib_regex = f'^(lib[^.]+[.]so)[.]{{regex_suffix}}$'
                        log(f'{{mupdf_lib_regex=}}.')
                        for leaf in os.listdir(mupdf_lib):
                            m = re.match(mupdf_lib_regex, leaf)
                            if m:
                                pfrom = f'{{mupdf_lib}}/{{m.group(1)}}'
                                # os.path.exists() can return false if softlink exists
                                # but points to non-existent file, so we also use
                                # `os.path.islink()`.
                                if os.path.islink(pfrom) or os.path.exists(pfrom):
                                    log(f'Removing existing link {{pfrom=}}.')
                                    os.remove(pfrom)
                                log(f'Creating symlink: {{pfrom}} -> {{leaf}}')
                                os.symlink(leaf, pfrom)

                    return mupdf_include, mupdf_lib
                """)
        ret.append( (code.encode(), 'pymupdf/mupdf_info.py') )
    
    else:
        mupdf_location = ''
        
    if 1:
        # Add a .py file containing build-time information - location of MuPDF,
        # pymupdf git info, swig version etc.
        #
        swig = PYMUPDF_SETUP_SWIG or 'swig'
        swig_version_text = run(f'{swig} -version', capture=1)
        m = re.search('\nSWIG Version ([^\n]+)', swig_version_text)
        log(f'{swig_version_text=}')
        assert m, f'Unrecognised {swig_version_text=}'
        swig_version = m.group(1)
        def int_or_0(text):
            try:
                return int(text)
            except Exception:
                return 0
        
        swig_version_tuple = tuple(int_or_0(i) for i in swig_version.split('.'))
    
        log(f'{swig_version=}')
        text = ''
        text += pipcl.git_info_py(g_root, check=0, prefix = 'pymupdf_git_')
        if os.path.isdir(mupdf_location) and not any(
                os.path.exists(os.path.join(mupdf_location, name)) for name in ('.git', '.gitinfo')):
            # An extracted source archive can be inside a different checkout.
            # Never embed its parent's revision, diff or local filesystem path.
            text += 'mupdf_git_branch = mupdf_git_comment = mupdf_git_diff = None\n'
            text += 'mupdf_git_diff_n = mupdf_git_sha = None\n'
            mupdf_location = os.path.basename(os.path.normpath(mupdf_location))
        else:
            text += pipcl.git_info_py(mupdf_location, check=0, prefix = 'mupdf_git_')
        text += f'mupdf_location = {mupdf_location!r}\n'
        text += f'pymupdf_version = {version_p!r}\n'
        text += f'pymupdf_version_tuple = {version_p_tuple!r}\n'
        text += f'swig_version = {swig_version!r}\n'
        text += f'swig_version_tuple = {swig_version_tuple!r}\n'
        text += f'fake_no_gil = {PYMUPDF_SETUP_FAKE_NOGIL=="1"!r}\n'
        text += f'thread_safe = {PYMUPDF_SETUP_THREAD_SAFE=="1"!r}\n'
        log(f'_build.py is:\n{textwrap.indent(text, "    ")}')
        ret.append( (text.encode(), f'{to_dir}/_build.py') )
    
    # Allow Git to inspect these checkouts in containers with different
    # ownership. Limit safe.directory to this build and its subprocesses.
    for checkout in (PYMUPDF_SETUP_PATH_LAYOUT, PYMUPDF_SETUP_PATH_4LLM):
        if checkout:
            index = int(os.environ.get('GIT_CONFIG_COUNT', 0))
            os.environ[f'GIT_CONFIG_KEY_{index}'] = 'safe.directory'
            os.environ[f'GIT_CONFIG_VALUE_{index}'] = os.path.realpath(checkout).replace(os.sep, '/')
            os.environ['GIT_CONFIG_COUNT'] = str(index + 1)

    if PYMUPDF_SETUP_PATH_LAYOUT:
        # Build tgif module.
        sharedlibrary_leaf_tgif = pipcl.build_extension(
                name = 'tgif',
                path_i = f'{PYMUPDF_SETUP_PATH_LAYOUT}/source/tgif/tgif.i',
                source_extra=[
                        f'{PYMUPDF_SETUP_PATH_LAYOUT}/source/tgif/tgif_grid.c',
                        f'{PYMUPDF_SETUP_PATH_LAYOUT}/source/tgif/tgif_image.c',
                        f'{PYMUPDF_SETUP_PATH_LAYOUT}/source/tgif/tgif_model.c',
                        f'{PYMUPDF_SETUP_PATH_LAYOUT}/source/tgif/tgif_postprocess.c',
                        f'{PYMUPDF_SETUP_PATH_LAYOUT}/source/tgif/tgif_runtime.c',
                        f'{PYMUPDF_SETUP_PATH_LAYOUT}/source/tgif/visual-table2.c',
                        f'{PYMUPDF_SETUP_PATH_LAYOUT}/source/tgif/visual-table.c',
                        ],
                outdir = f'{g_root}/src/build',
                includes = includes + [f'{PYMUPDF_SETUP_PATH_LAYOUT}/source/tgif'],
                defines = defines,
                libpaths = libpaths,
                libs = libs,
                compiler_extra = compiler_extra,
                linker_extra = linker_extra,
                optimise = optimise,
                debug = debug,
                prerequisites_swig = None,
                prerequisites_compile = f'{mupdf_local}/include',
                prerequisites_link = libraries,
                py_limited_api = g_py_limited_api,
                swig = PYMUPDF_SETUP_SWIG,
                nogil = (PYMUPDF_SETUP_FAKE_NOGIL=='1' or PYMUPDF_SETUP_THREAD_SAFE=='1'),
                compiler_extra_cpp = compile_extra_cpp,
                )

        # Build features module.
        sharedlibrary_leaf_features = pipcl.build_extension(
                'features',
                f'{PYMUPDF_SETUP_PATH_LAYOUT}/source/features.i',
                source_extra=f'{PYMUPDF_SETUP_PATH_LAYOUT}/source/features.c',
                outdir = f'{g_root}/src/build',
                includes= includes + [f'{PYMUPDF_SETUP_PATH_LAYOUT}/source'],
                defines=defines,
                libpaths=libpaths,
                libs=libs,
                linker_extra=linker_extra,
                py_limited_api=g_py_limited_api,
                debug = debug,
                optimise = optimise,
                swig = PYMUPDF_SETUP_SWIG,
                nogil = (PYMUPDF_SETUP_FAKE_NOGIL=='1' or PYMUPDF_SETUP_THREAD_SAFE=='1'),
                )
    
        ret.append( (f'{g_root}/src/build/features.py', to_dir) )
        ret.append( (f'{g_root}/src/build/tgif.py', to_dir) )
        ret.append( (f'{g_root}/src/build/{sharedlibrary_leaf_tgif}', to_dir) )
        ret.append( (f'{g_root}/src/build/{sharedlibrary_leaf_features}', to_dir) )

        # Use the checked-out Layout build helper even if a different
        # pymupdf.layout or muinfer is installed in the build environment.
        import runpy
        helper = os.path.join(PYMUPDF_SETUP_PATH_LAYOUT, 'wheel_tools', 'bundle.py')
        files = runpy.run_path(helper)['distribution_files']
        ret.extend(files(PYMUPDF_SETUP_PATH_LAYOUT))

        build_py = ''
        sha, comment, diff, branch = pipcl.git_info(PYMUPDF_SETUP_PATH_LAYOUT)
        build_py += 'mupack_only = True\n'
        build_py += f'version = {version_p!r}\n'
        build_py += f'version_tuple = {version_p_tuple!r}\n'
        build_py += f'git_sha = {sha!r}\n'
        build_py += f'platform_python_implementation = {platform.python_implementation()!r}\n'
        ret.append( (build_py.encode(), f'{to_dir}layout/_build.py') )
    
    if PYMUPDF_SETUP_PATH_4LLM:
        # 4llm
        for p in pipcl.git_items(f'{PYMUPDF_SETUP_PATH_4LLM}/src'):
            ret.append((f'{PYMUPDF_SETUP_PATH_4LLM}/src/{p}', f'pymupdf4llm/{p}'))
        ret.append((
                textwrap.dedent(f'''
                    # Generated file - do not edit.
                    VERSION = {version_p!r}
                    VERSION_TUPLE = {version_p_tuple!r}
                    ''').encode(),
                'pymupdf4llm/versions_file.py',
                ))
        _build_py = pipcl.git_info_py(PYMUPDF_SETUP_PATH_4LLM, check=0, prefix='pymupdf4llm_git_')
        ret.append((_build_py.encode(), 'pymupdf4llm/_build.py'))

    # Add single README file.
    ret.append( (f'{g_root}/README.md', '$dist-info/README.md') )
    
    ret.append( (f'{g_root}/COPYING', '$dist-info/licenses/GNU_AFFERO_GPL_3.0.txt') )
    
    return ret


def env_add(env, name, value, sep=' ', prepend=False, verbose=False):
    '''
    Appends/prepends `<value>` to `env[name]`.
    
    If `name` is not in `env`, we use os.environ[name] if it exists.
    '''
    v = env.get(name)
    if verbose:
        log(f'Initally: {name}={v!r}')
    if v is None:
        v = os.environ.get(name)
    if v is None:
        env[ name] = value
    else:
        if prepend:
            env[ name] =  f'{value}{sep}{v}'
        else:
            env[ name] =  f'{v}{sep}{value}'
    if verbose:
        log(f'Returning with {name}={env[name]!r}')


def build_mupdf_windows(
        mupdf_local,
        build_type,
        overwrite_config,
        g_py_limited_api,
        PYMUPDF_SETUP_MUPDF_REFCHECK_IF,
        PYMUPDF_SETUP_MUPDF_TRACE_IF,
        PYMUPDF_SETUP_FAKE_NOGIL,
        PYMUPDF_SETUP_THREAD_SAFE,
        ):
    
    assert mupdf_local
    mupdf_version_tuple = get_mupdf_version(mupdf_local)
    log(f'{overwrite_config=}')
    log(f'{mupdf_version_tuple=}')
    wp = pipcl.wdev.WindowsPython()
    tesseract = '' if os.environ.get('PYMUPDF_SETUP_MUPDF_TESSERACT') == '0' else 'tesseract-'
    windows_build_tail = f'build\\shared-{tesseract}{build_type}'
    
    if overwrite_config:
        if mupdf_version_tuple >= (1, 28):
            # Tell mupdf build to use, for example, `/Build "ReleaseTofuCjkExt|x64"`.
            # This avoids the need for us to modify mupdf's config.h.
            windows_build_tail += '-TOFU_CJK_EXT'
            log(f'Appending, {windows_build_tail=}')
        else:
            log(f'modifying mupdf:include/mupdf/fitz/config.h')
            mupdf_config_h = f'{mupdf_local}/include/mupdf/fitz/config.h'
            prefix = '#define TOFU_CJK_EXT 1 /* PyMuPDF override. */\n'
            with open(mupdf_config_h) as f:
                text = f.read()
            if text.startswith(prefix):
                log(f'Not modifying {mupdf_config_h} because already has prefix {prefix!r}.')
            else:
                log(f'Prefixing {mupdf_config_h} with {prefix!r}.')
                text = prefix + text
                st = os.stat(mupdf_config_h)
                with open(mupdf_config_h, 'w') as f:
                    f.write(text)
                os.utime(mupdf_config_h, (st.st_atime, st.st_mtime))
    
    if PYMUPDF_SETUP_THREAD_SAFE == '1':
        windows_build_tail += 'locking-'
    if g_py_limited_api:
        windows_build_tail += f'-Py_LIMITED_API_{pipcl.current_py_limited_api()}'
    if PYMUPDF_SETUP_FAKE_NOGIL == '1' or PYMUPDF_SETUP_THREAD_SAFE=='1':
        windows_build_tail += '-nogil'
    windows_build_tail += f'-{wp.cpu.name}-py{wp.version}'
    pipcl.log(f'{sysconfig.get_config_var("Py_GIL_DISABLED")=}')
    if sysconfig.get_config_var('Py_GIL_DISABLED')==1:
        # We are building with free-threading python.
        windows_build_tail += '-t'
    windows_build_dir = f'{mupdf_local}\\{windows_build_tail}'
    #log( f'Building mupdf.')
    devenv = os.environ.get('PYMUPDF_SETUP_DEVENV')
    if not devenv:
        try:
            # Prefer VS-2022 as that is what Github provide in windows-2022.
            log(f'Looking for Visual Studio 2022.')
            vs = pipcl.wdev.WindowsVS(year=2022)
        except Exception as e:
            log(f'Failed to find VS-2022:\n'
                    f'{textwrap.indent(traceback.format_exc(), "    ")}'
                    )
            log(f'Looking for any Visual Studio.')
            vs = pipcl.wdev.WindowsVS()
        log(f'vs:\n{vs.description_ml("    ")}')
        devenv = vs.devenv
    if not devenv:
        devenv = 'devenv.com'
        log( f'Cannot find devenv.com in default locations, using: {devenv!r}')
    command = f'cd "{mupdf_local}" && "{sys.executable}" ./scripts/mupdfwrap.py'
    if _vs_upgrade():
        command += ' --vs-upgrade 1'
        
    # Would like to simply do f'... --devenv {shutil.quote(devenv)}', but
    # it looks like if `devenv` has spaces then `shutil.quote()` puts it
    # inside single quotes, which then appear to be ignored when run by
    # subprocess.run().
    #
    # So instead we strip any enclosing quotes and the enclose with
    # double-quotes.
    #
    if len(devenv) >= 2:
        for q in '"', "'":
            if devenv.startswith( q) and devenv.endswith( q):
                devenv = devenv[1:-1]
    command += f' -d {windows_build_tail}'
    command += f' -b'
    if PYMUPDF_SETUP_MUPDF_REFCHECK_IF:
        command += f' --refcheck-if "{PYMUPDF_SETUP_MUPDF_REFCHECK_IF}"'
    if PYMUPDF_SETUP_MUPDF_TRACE_IF:
        command += f' --trace-if "{PYMUPDF_SETUP_MUPDF_TRACE_IF}"'
    command += f' --devenv "{devenv}"'
    command += f' all'
    if os.environ.get( 'PYMUPDF_SETUP_MUPDF_REBUILD') == '0':
        log( f'PYMUPDF_SETUP_MUPDF_REBUILD is "0" so not building MuPDF; would have run: {command}')
    else:
        log( f'Building MuPDF by running: {command}')
        subprocess.run( command, shell=True, check=True)
        log( f'Finished building mupdf.')
    
    return windows_build_dir


def _windows_lib_directory(mupdf_local, build_type):
    wc = pipcl.wdev.WindowsCpu()
    ret = f'{mupdf_local}/platform/{mupdf_win32_infix()}/{wc.windows_subdir}'
    if build_type == 'release':
        ret += 'Release/'
    elif build_type == 'debug':
        ret += 'Debug/'
    else:
        assert 0, f'Unrecognised {build_type=}.'
    return ret


def build_mupdf_unix(
        mupdf_local,
        build_type,
        overwrite_config,
        g_py_limited_api,
        PYMUPDF_SETUP_MUPDF_REFCHECK_IF,
        PYMUPDF_SETUP_MUPDF_TRACE_IF,
        PYMUPDF_SETUP_SWIG,
        PYMUPDF_SETUP_FAKE_NOGIL,
        PYMUPDF_SETUP_THREAD_SAFE,
        ):
    '''
    Builds MuPDF.

    Args:
        mupdf_local:
            Path of MuPDF directory or None if we are using system MuPDF.
    
    Returns the absolute path of build directory within MuPDF, e.g.
    `.../mupdf/build/pymupdf-shared-release`, or `None` if we are using the
    system MuPDF.
    '''    
    if not mupdf_local:
        log( f'Using system mupdf.')
        return None

    env = dict()
    if overwrite_config:
        # By predefining TOFU_CJK_EXT here, we don't need to modify
        # MuPDF's include/mupdf/fitz/config.h.
        log( f'Setting XCFLAGS and XCXXFLAGS to predefine TOFU_CJK_EXT.')
        env_add(env, 'XCFLAGS', '-DTOFU_CJK_EXT')
        env_add(env, 'XCXXFLAGS', '-DTOFU_CJK_EXT')

    if pipcl.openbsd() or platform.system() == 'FreeBSD':
        env_add(env, 'CXX', 'c++', ' ')
    
    if pipcl.darwin() and os.environ.get('GITHUB_ACTIONS') == 'true':
        if os.environ.get('ImageOS') == 'macos13':
            # On Github macos13 we need to use Clang/LLVM (Homebrew) 15.0.7,
            # otherwise mupdf:thirdparty/tesseract/src/api/baseapi.cpp fails to
            # compile with:
            #
            #   thirdparty/tesseract/src/api/baseapi.cpp:150:25: error: 'recursive_directory_iterator' is unavailable: introduced in macOS 10.15
            #
            # See:
            #   https://github.com/actions/runner-images/blob/main/images/macos/macos-13-Readme.md
            #
            log(f'Using llvm@15 clang and clang++')
            cl15 = pipcl.run(f'brew --prefix llvm@15', capture=1)
            log(f'{cl15=}')
            cl15 = cl15.strip()
            pipcl.run(f'ls -lL {cl15}')
            pipcl.run(f'ls -lL {cl15}/bin')
            cc = f'{cl15}/bin/clang'
            cxx = f'{cl15}/bin/clang++'
            env['CC'] = cc
            env['CXX'] = cxx
    
    # Show compiler versions.
    cc = env.get('CC', 'cc')
    cxx = env.get('CXX', 'c++')
    pipcl.run(f'{cc} --version')
    pipcl.run(f'{cxx} --version')

    # Add extra flags for MacOS cross-compilation, where ARCHFLAGS can be
    # '-arch arm64'.
    #
    archflags = os.environ.get( 'ARCHFLAGS')
    if archflags:
        env_add(env, 'XCFLAGS', archflags)
        env_add(env, 'XLIBS', archflags)

    mupdf_version_tuple = get_mupdf_version(mupdf_local)
    
    # We specify a build directory path containing 'pymupdf' so that we
    # coexist with non-PyMuPDF builds (because PyMuPDF builds have a
    # different config.h).
    #
    # We also append further text to try to allow different builds to
    # work if they reuse the mupdf directory.
    #
    # Using platform.machine() (e.g. 'amd64') ensures that different
    # builds of mupdf on a shared filesystem can coexist. Using
    # $_PYTHON_HOST_PLATFORM allows cross-compiled cibuildwheel builds
    # to coexist, e.g. on github.
    #
    # Have experimented with looking at getconf_ARG_MAX to decide whether to
    # omit `PyMuPDF-` from the build directory, to avoid command-too-long
    # errors with mupdf-1.26. But it seems that `getconf ARG_MAX` returns
    # a system limit, not the actual limit of the current shell, and there
    # doesn't seem to be a way to find the current shell's limit.
    #
    # Avoid link command length problems seen on musllinux.
    build_prefix = ''
    if pyodide():
        build_prefix += 'pyodide-'
    else:
        build_prefix += f'{platform.machine()}-'
    build_prefix_extra = os.environ.get( '_PYTHON_HOST_PLATFORM')
    if build_prefix_extra:
        build_prefix += f'{build_prefix_extra}-'
    build_prefix += 'shared-'
    if PYMUPDF_SETUP_THREAD_SAFE == '1':
        build_prefix += 'locking-'
    if msys2():
        # Error in mupdf/scripts/tesseract/endianness.h:
        # #error "I don't know what architecture this is!"
        log(f'msys2: building MuPDF without tesseract.')
    elif os.environ.get('PYMUPDF_SETUP_MUPDF_TESSERACT') == '0':
        log(f'PYMUPDF_SETUP_MUPDF_TESSERACT=0 so building mupdf without tesseract.')
    else:
        build_prefix += 'tesseract-'
    if (
            pipcl.linux()
            and os.environ.get('PYMUPDF_SETUP_MUPDF_BSYMBOLIC', '1') == '1'
            ):
        log(f'Appending `bsymbolic-` to MuPDF build path.')
        build_prefix += 'bsymbolic-'
    log(f'{g_py_limited_api=}')
    if g_py_limited_api:
        build_prefix += f'Py_LIMITED_API_{pipcl.current_py_limited_api()}-'
    if PYMUPDF_SETUP_FAKE_NOGIL == '1' or PYMUPDF_SETUP_THREAD_SAFE=='1':
        build_prefix += 'nogil-'
    unix_build_dir = f'{mupdf_local}/build/{build_prefix}{build_type}'
    PYMUPDF_SETUP_MUPDF_CLEAN = os.environ.get('PYMUPDF_SETUP_MUPDF_CLEAN')
    if PYMUPDF_SETUP_MUPDF_CLEAN == '1':
        log(f'{PYMUPDF_SETUP_MUPDF_CLEAN=}, deleting {unix_build_dir=}.')
        shutil.rmtree(unix_build_dir, ignore_errors=1)
    # We need MuPDF's Python bindings, so we build MuPDF with
    # `mupdf/scripts/mupdfwrap.py` instead of running `make`.
    #
    command = f'cd {mupdf_local} &&'
    for n, v in env.items():
        command += f' {n}={shlex.quote(v)}'
    command += f' {sys.executable} ./scripts/mupdfwrap.py'
    if PYMUPDF_SETUP_SWIG:
        command += f' --swig {shlex.quote(PYMUPDF_SETUP_SWIG)}'
    command += f' -d build/{build_prefix}{build_type} -b'
    if sys.implementation.name == 'graalpy':
        # Force rerun of swig.
        pipcl.run(f'ls -l {mupdf_local}/platform/python/')
        for p in glob.glob(f'{mupdf_local}/platform/python/mupdfcpp*.i.cpp'):
            pipcl.log(f'Graal, deleting: {p!r}')
            pipcl.fs_remove(p)
    if PYMUPDF_SETUP_MUPDF_REFCHECK_IF:
        command += f' --refcheck-if "{PYMUPDF_SETUP_MUPDF_REFCHECK_IF}"'
    if PYMUPDF_SETUP_MUPDF_TRACE_IF:
        command += f' --trace-if "{PYMUPDF_SETUP_MUPDF_TRACE_IF}"'
    command += ' all'
    command += f' && echo {unix_build_dir}:'
    command += f' && ls -l {unix_build_dir}'

    if os.environ.get( 'PYMUPDF_SETUP_MUPDF_REBUILD') == '0':
        log( f'PYMUPDF_SETUP_MUPDF_REBUILD is "0" so not building MuPDF; would have run: {command}')
    else:
        log( f'Building MuPDF by running: {command}')
        subprocess.run( command, shell=True, check=True)
        log( f'Finished building mupdf.')
    
    return unix_build_dir


def get_mupdf_version(mupdf_dir):
    if not mupdf_dir:
        return None, None, None
    path = f'{mupdf_dir}/include/mupdf/fitz/version.h'
    with open(path) as f:
        text = f.read()
    v0 = re.search('#define FZ_VERSION_MAJOR ([0-9]+)', text)
    v1 = re.search('#define FZ_VERSION_MINOR ([0-9]+)', text)
    v2 = re.search('#define FZ_VERSION_PATCH ([0-9]+)', text)
    assert v0 and v1 and v2, f'Cannot find MuPDF version numbers in {path=}.'
    v0 = int(v0.group(1))
    v1 = int(v1.group(1))
    v2 = int(v2.group(1))
    return v0, v1, v2


def _extension_flags(
        mupdf_local,
        #mupdf_build_dir,
        mupdf_include,
        mupdf_lib,
        build_type,
        ):
    '''
    Returns various flags to pass to pipcl.build_extension().
    '''
    compiler_extra = ''
    linker_extra = ''
    if build_type == 'memento':
        compiler_extra += ' -DMEMENTO'
    optimise = build_type in ('release', 'debugo')
    debug = build_type in ('debug', 'debugo', 'memento')
    r_extra = ''
    defines = list()
    if pipcl.windows():
        defines.append('FZ_DLL_CLIENT')
        wp = pipcl.wdev.WindowsPython()
        build_type_infix = 'Debug' if debug else 'Release'
        if mupdf_local:
            libpaths = (
                    f'{mupdf_local}\\platform\\{mupdf_win32_infix()}\\{wp.cpu.windows_subdir}{build_type_infix}',
                    f'{mupdf_local}\\platform\\{mupdf_win32_infix()}\\{wp.cpu.windows_subdir}{build_type_infix}Tesseract',
                    )
        else:
            libpaths = None
        #libpaths = [os.path.abspath(mupdf_lib)]
        libs = f'mupdfcpp{wp.cpu.windows_suffix}.lib'
        if mupdf_local:
            libraries = f'{mupdf_local}\\platform\\{mupdf_win32_infix()}\\{wp.cpu.windows_subdir}{build_type_infix}\\{libs}'
        else:
            libraries = None
        compiler_extra = ''
        if sysconfig.get_config_var('Py_GIL_DISABLED')==1:
            # Required to link with python3.14t etc.
            compiler_extra += ' /D Py_GIL_DISABLED'
    else:
        libs = ['mupdf', 'mupdfcpp']
        compiler_extra += (
                ' -Wall'
                ' -Wno-deprecated-declarations'
                ' -Wno-unused-const-variable'
                )
        if pipcl.openbsd():
            compiler_extra += ' -Wno-deprecated-declarations'
        if mupdf_lib:
            libpaths = (mupdf_lib,)
            libraries = libpaths
        else:
            # Use system MuPDF.
            libpaths = os.environ.get('PYMUPDF_MUPDF_LIB')
            if libpaths:
                libpaths = libpaths.split(':')
            libraries = None
    
    if mupdf_include:
        includes = mupdf_include
    else:
        # Use system MuPDF.
        includes = list()
        pi = os.environ.get('PYMUPDF_INCLUDES')
        if pi:
            includes += pi.split(':')
        pmi = os.environ.get('PYMUPDF_MUPDF_INCLUDE')
        if pmi:
            includes.append(pmi)
        ldflags = os.environ.get('LDFLAGS')
        if ldflags:
            linker_extra += f' {ldflags}'
        cflags = os.environ.get('CFLAGS')
        pipcl.log(f'{cflags=}')
        if cflags:
            compiler_extra += f' {cflags}'
        cxxflags = os.environ.get('CXXFLAGS')
        pipcl.log(f'{cxxflags=}')
        if cxxflags:
            compiler_extra += f' {cxxflags}'

    pipcl.log(f'Returning:')
    pipcl.log(f'{compiler_extra=}')
    pipcl.log(f'{linker_extra=}')
    pipcl.log(f'{includes=}')
    pipcl.log(f'{defines=}')
    pipcl.log(f'{optimise=}')
    pipcl.log(f'{debug=}')
    pipcl.log(f'{libpaths=}')
    pipcl.log(f'{libs=}')
    pipcl.log(f'{libraries=}')
    return compiler_extra, linker_extra, includes, defines, optimise, debug, libpaths, libs, libraries, 


def clean(all_):
    pipcl.log(f'{all_=}')
    ret = list()
    ret.append(f'{g_root}/src/build')
    
    path_mupdf, _ = get_mupdf()
    
    # We remove mupdf directories directly with shutil.rmtree() instead of
    # returning them to pipcl, because pipcl will deliberately fail if asked to
    # remove things that are outside our checkout.
    shutil.rmtree(f'{path_mupdf}/platform/c++', ignore_errors=True)
    shutil.rmtree(f'{path_mupdf}/platform/python', ignore_errors=True)
    
    if all_:
        # Clean mupdf C library.
        shutil.rmtree(f'{path_mupdf}/build', ignore_errors=True)
        shutil.rmtree(f'{path_mupdf}/platform/win32', ignore_errors=True)
        shutil.rmtree(f'{path_mupdf}/platform/win32/Release', ignore_errors=True)
        shutil.rmtree(f'{path_mupdf}/platform/win32/x64', ignore_errors=True)
        shutil.rmtree(f'{path_mupdf}/platform/win32/arm64', ignore_errors=True)
    
    pipcl.log(f'Returning: {ret=}')
    return ret


def sdist():
    ret = list()
    if PYMUPDF_SETUP_DUMMY == '1':
        return ret
    
    for p in pipcl.git_items( g_root):
        #pipcl.log(f'{p=}')
        if p.startswith(
                (
                    'docs/',
                    'signatures/',
                    '.',
                )
                ):
            pass
            #pipcl.log(f'Omiting {p=}')
        else:
            ret.append(p)
    if 0:
        tgz, mupdf_location = get_mupdf_tgz()
        if tgz:
            ret.append((tgz, mupdf_tgz))
    else:
        log(f'Not including MuPDF .tgz in sdist.')
    return ret


# A normal PyMuPDF package.

def get_requires_for_build_wheel(config_settings=None):
    '''
    Adds to pyproject.toml:[build-system]:requires, allowing programmatic
    control over what packages we require.
    '''
    def platform_release_tuple():
        r = platform.release()
        r = r.split('.')
        r = tuple(int(i) for i in r)
        log(f'platform_release_tuple() returning {r=}.')
        return r

    ret = list()
    libclang = os.environ.get('PYMUPDF_SETUP_LIBCLANG')
    if libclang:
        print(f'Overriding to use {libclang=}.')
        ret.append(libclang)
    elif pipcl.openbsd():
        print(f'OpenBSD: libclang not available via pip; assuming `pkg_add py3-llvm`.')
    elif pipcl.darwin() and platform_release_tuple() < (18,):
        # There are still of problems when building on old macos.
        ret.append('libclang==14.0.6')
    else:
        ret.append('libclang')
    if msys2():
        print(f'msys2: pip install of swig does not build; assuming `pacman -S swig`.')
    elif pipcl.openbsd():
        print(f'OpenBSD: pip install of swig does not build; assuming `pkg_add swig`.')
    elif PYMUPDF_SETUP_SWIG:
        pass
    elif PYMUPDF_SETUP_SWIG_PIP := os.environ.get('PYMUPDF_SETUP_SWIG_PIP'):
        ret.append(PYMUPDF_SETUP_SWIG_PIP)
    elif pipcl.darwin() and pipcl.python_version_tuple() < (3, 13):
        # Latest swig-4.4.1 gives director errors on macos with python<3.13.
        # https://github.com/swig/swig/issues/3279
        #   swig-4.4.0 with PyMuPDF/MuPDF gives Director errors on MacOS only.
        ret.append('swig==4.3.1')
    else:
        ret.append('swig')
    return ret


requires_dist = list()
if os.environ.get('PYODIDE_ROOT'):
    # We can't pip install pytest on pyodide, so specify it here.
    g_requires_dist.append('pytest')
    g_requires_dist.append('pipcl')

g_entry_points = textwrap.dedent('''
        [console_scripts]
        pymupdf = pymupdf.__main__:main
        pymupdf-config = pymupdf.show_features:config
        ''')


p = pipcl.Package(
        g_package_name,
        version_p,
        summary = 'A high performance Python library for data extraction, analysis, conversion & manipulation of PDF (and other) documents.',
        description = 'README.md',
        description_content_type = 'text/markdown',
        classifier = [
            'Development Status :: 5 - Production/Stable',
            'Intended Audience :: Developers',
            'Intended Audience :: Information Technology',
            'Operating System :: MacOS',
            'Operating System :: Microsoft :: Windows',
            'Operating System :: POSIX :: Linux',
            'Programming Language :: C',
            'Programming Language :: C++',
            'Programming Language :: Python :: 3 :: Only',
            'Programming Language :: Python :: Implementation :: CPython',
            'Topic :: Utilities',
            'Topic :: Multimedia :: Graphics',
            'Topic :: Software Development :: Libraries',
            ],

        author = 'Artifex',
        author_email = 'support@artifex.com',
        requires_dist = g_requires_dist,
        provides_extra = g_extras,
        requires_python = '>=3.11',
        license = 'Dual Licensed - GNU AFFERO GPL 3.0 or Artifex Commercial License',
        #license_expression = 'AGPL-3.0-only OR LicenseRef-Artifex-Commercial-License',
        project_url = [
            ('Documentation, https://pymupdf.readthedocs.io/'),
            ('Source, https://github.com/pymupdf/pymupdf'),
            ('Tracker, https://github.com/pymupdf/PyMuPDF/issues'),
            ('Changelog, https://pymupdf.readthedocs.io/en/latest/changes.html'),
            ],

        # We create a `pymupdf` command.
        entry_points = g_entry_points,

        fn_build=build,
        fn_clean=clean,
        fn_sdist=sdist,

        py_limited_api=g_py_limited_api,

        # 30MB: 9 ZIP_DEFLATED
        # 28MB: 9 ZIP_BZIP2
        # 23MB: 9 ZIP_LZMA
        #wheel_compression = zipfile.ZIP_DEFLATED if (darwin or pyodide) else zipfile.ZIP_LZMA,
        wheel_compresslevel = 9,
        )

# Patch up macos platform tag - we require at least 10.15 because otherwise
# std::filesystem appears to be not available.
if pipcl.darwin():
    pt = p.tag_platform()
    #pipcl.log(f'{pt=}')
    m = re.match('^(macosx_)(([0-9]+)_([0-9]+))(.*)', pt)
    #pipcl.log(f'{m=}')
    if m:
        v = int(m.group(3)), int(m.group(4))
        #pipcl.log(f'{v=}')
        if v < (10, 15):
            pt2 = f'{m.group(1)}10_15{m.group(5)}'
            pipcl.log(f'Changing tag_platform from {pt!r} to {pt2!r}')
            p.tag_platform_ = pt2


if PYMUPDF_SETUP_URL_WHEEL:
    def build_wheel(
            wheel_directory,
            config_settings=None,
            metadata_directory=None,
            p=p,
            ):
        '''
        Instead of building wheel, we look for and copy a wheel from location
        specified by PYMUPDF_SETUP_URL_WHEEL.
        '''
        log(f'{PYMUPDF_SETUP_URL_WHEEL=}')
        log(f'{p.wheel_name()=}')
        url = PYMUPDF_SETUP_URL_WHEEL
        if url.startswith(('http://', 'https://')):
            leaf = p.wheel_name()
            out_path = f'{wheel_directory}{leaf}'
            out_path_temp = out_path + '-'
            if url.endswith('/'):
                url += leaf
            log(f'Downloading from {url=} to {out_path_temp=}.')
            urllib.request.urlretrieve(url, out_path_temp)
        elif url.startswith(f'file://'):
            in_path = url[len('file://'):]
            log(f'{in_path=}')
            if in_path.endswith('/'):
                # Look for matching wheel within this directory.
                wheels = glob.glob(f'{in_path}*.whl')
                log(f'{len(wheels)=}')
                for in_path in wheels:
                    log(f'{in_path=}')
                    leaf = os.path.basename(in_path)
                    if p.wheel_name_match(leaf):
                        log(f'Match: {in_path=}')
                        break
                else:
                    message = f'Cannot find matching for {p.wheel_name()=} in ({len(wheels)=}):\n'
                    wheels_text = ''
                    for wheel in wheels:
                        wheels_text += f'    {wheel}\n'
                    assert 0, f'Cannot find matching for {p.wheel_name()=} in:\n{wheels_text}'
            else:
                leaf = os.path.basename(in_path)
            out_path = os.path.join(wheel_directory, leaf)
            out_path_temp = out_path + '-'
            log(f'Copying from {in_path=} to {out_path_temp=}.')
            shutil.copy2(in_path, out_path_temp)
        else:
            assert 0, f'Unrecognised prefix in {PYMUPDF_SETUP_URL_WHEEL=}.'
        
        log(f'Renaming from:\n    {out_path_temp}\nto:\n    {out_path}.')
        os.rename(out_path_temp, out_path)
        return os.path.basename(out_path)
else:
    build_wheel = p.build_wheel

build_sdist = p.build_sdist


if __name__ == '__main__':
    p.handle_argv(sys.argv)
