import pymupdf

import pipcl
import pytest

import os
import re
import sys


g_root_abs = os.path.normpath(f'{__file__}/../../')

sys.path.insert(0, g_root_abs)
try:
    import setup
finally:
    del sys.path[0]

g_root = pipcl.relpath(g_root_abs)


def _file_line(path, text, re_match, offset=+2):
    '''
    Returns <file>:<line> for location of regex match.
    
    path:
        filename.
    text:
        Contents of <filename>.
    re_match:
        A re.Match.
    offset:
        Added to line number of start of <re_match>. Default offset=2 is
        because callers usually grep for leading newline, and line numbers are
        generally 1-based.
    '''
    text_before = text[:re_match.start()]
    line = text_before.count('\n') + offset
    return f'{path}:{line}'


def test_layout_requirements(tmp_path):
    path = tmp_path / 'layout-requirements.txt'
    with pytest.raises(FileNotFoundError):
        setup._layout_requirements(tmp_path)
    for text in ('', '  \n\t', '# Layout\n  # dependencies\n', '\ufeff# Layout\n'):
        path.write_text(text, encoding='utf-8')
        with pytest.raises(ValueError, match='layout-requirements[.]txt'):
            setup._layout_requirements(tmp_path)

    path.write_text('\ufeff# Layout\n  numpy  \n\n  # YAML parser\nPyYAML\n', encoding='utf-8')
    assert setup._layout_requirements(tmp_path) == ['numpy', 'PyYAML']


def test_release_bug_template():
    '''
    Bug report template must list current PyMuPDF version.
    '''
    p = f'{g_root}/.github/ISSUE_TEMPLATE/bug_report.yml'
    expected = f'\n        - {setup.version_p}\n'
    with open(p) as f:
        text = f.read()
    assert expected in text, f'{p}:1: Failed to find line for {setup.version_p=}, {expected!r}.'


def test_release_changelog_version():
    '''
    In changes.txt, first item must match setup.version_p.
    '''
    p = f'{g_root}/changes.txt'
    # This file contains Unicode punctuation that fails on Windows CP949.
    with open(p, encoding='utf-8') as f:
        text = f.read()
    # We match `**Changes in version a.b.c**' optionally followed by ` (YYYY-MM-DD)`.
    m = re.search(f'\n[*][*]Changes in version ([0-9.]+)[*][*]( [([0-9-]+[)])?\n', text)
    assert m, f'Cannot parse {p}.'
    assert m[1] == setup.version_p, \
            f'{_file_line(p, text, m)}: Cannot find {setup.version_p=} in first changelog item: {m[0].strip()!r}.'
    

def test_release_changelog_mupdf_version():
    '''
    In changes.txt, first mentioned of MuPDF must match setup.version_mupdf.
    '''
    p = f'{g_root}/changes.txt'
    with open(p, encoding='utf-8') as f:
        text = f.read()
    m = re.search(f'\n[*] Use MuPDF-([0-9.]+(-rc[0-9])?)[.]\n', text)
    assert m, f'Cannot parse {p}.'
    assert m[1] == setup.version_mupdf, \
            f'{_file_line(p, text, m)}: First mentioned MuPDF version does not match {setup.version_mupdf=}: {m[0].strip()!r}.'
