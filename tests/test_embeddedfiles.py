"""
Tests for PDF EmbeddedFiles functions.
"""
import io

import pymupdf
import pytest


def test_embedded1():
    doc = pymupdf.open()
    buffer = b"123456678790qwexcvnmhofbnmfsdg4589754uiofjkb-"
    doc.embfile_add(
        "file1",
        buffer,
        filename="testfile.txt",
        ufilename="testfile-u.txt",
        desc="Description of some sort",
    )
    assert doc.embfile_count() == 1
    assert doc.embfile_names() == ["file1"]
    assert doc.embfile_info(0)["name"] == "file1"
    doc.embfile_upd(0, filename="new-filename.txt")
    assert doc.embfile_info(0)["filename"] == "new-filename.txt"
    assert doc.embfile_get(0) == buffer
    doc.embfile_del(0)
    assert doc.embfile_count() == 0

def test_4050():
    with pymupdf.open() as document:
        document.embfile_add('test', b'foobar', desc='some text')
        d = document.embfile_info('test')
        print(f'{d=}')
        # Date is non-trivial to test for.
        del d['creationDate']
        del d['modDate']
        assert d == {
                'name': 'test',
                'collection': 0,
                'filename': 'test',
                'ufilename': 'test',
                'description': 'some text',
                'size': 6,
                'length': 6,
                }


@pytest.mark.parametrize(
        'content',
        (b'new content', bytearray(b'new content'), io.BytesIO(b'new content'), b''),
        ids=('bytes', 'bytearray', 'BytesIO', 'empty'),
        )
def test_5398(content):
    expected = content.getvalue() if isinstance(content, io.BytesIO) else bytes(content)
    with pymupdf.open() as document:
        document.new_page()
        document.embfile_add('test', b'old', filename='test.txt', desc='some text')
        document.embfile_upd('test', content)
        data = document.tobytes()
    with pymupdf.open(stream=data) as document:
        assert document.embfile_get('test') == expected
        info = document.embfile_info('test')
        assert info['size'] == len(expected)
        assert info['filename'] == 'test.txt'
        assert info['description'] == 'some text'


def test_5398_bad_type():
    with pymupdf.open() as document:
        document.embfile_add('test', b'old')
        with pytest.raises(TypeError):
            document.embfile_upd('test', 'new content')
        assert document.embfile_get('test') == b'old'
