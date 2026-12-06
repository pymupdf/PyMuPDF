import os
import io
from pprint import pprint
import textwrap
import pickle
import platform
import sys
from concurrent.futures import ThreadPoolExecutor

import pymupdf
import pytest

import util


def _str_tables(tables):
    '''
    Returns a readable string description of tables that is also valid python
    that can be pasted directly into this python file for use as expected
    results.
    '''
    ret = ''
    ret += '    [\n'
    for i, t in enumerate(tables):
        ret += f'        [\n'
        for tt in t:
            ret += '            ['
            for ttt in tt:
                if not isinstance(ttt, str) or ttt.isascii():
                    ret += f'{ttt!r}'
                else:
                    ret += f'{ttt.encode()!r}.decode()'
                ret += ', '
            ret += '],\n'
        ret += f'        ],\n'
    ret += f'    ]\n'
    return ret


def _show_tables(tables):
    print(_str_tables(tables))


def _check_tables(tables_expected, tables):
    '''
    Asserts that tables_expected == tables.

    If not, we use _show_tables() to display tables_expected and tables so
    one can examine where they differ, and also paste the representation of
    <tables> into a test if the difference is ok.
    '''
    if tables == tables_expected:
        return
    print(f'Table different from expected.')
    print(f'Expected:')
    _show_tables(tables_expected)
    print(f'Actual:')
    _show_tables(tables)
    assert tables == tables_expected


def _table_cells_match(tables_expected, tables, epsilon=0.2):
    '''
    Returns true if cell coordinate values in <tables_expected> and <tables>
    are within <epsilon> of each other.
    '''
    if len(tables_expected) != len(tables):
        return False
    for table_expected, table in zip(tables_expected, tables):
        if len(table_expected) != len(table):
            return False
        for cell_expected, cell in zip(table_expected, table):
            for coor_expected, coor in zip(cell_expected, cell):
                if abs(coor_expected-coor) >= epsilon:
                    return False
    return True


def _check_table_cells_match(tables_expected, tables, epsilon=0.2):
    '''
    Asserts that cell values in <tables_expected> and <tables> are within
    <epsilon>.

    If not, we use _show_tables() (which works fine for cell values) to display
    the cell values so one can examine where they differ, and also paste the
    representation of <tables> into a test if the difference is ok.
    '''
    if _table_cells_match(tables_expected, tables, epsilon):
        return
    print(f'Table cells differ too much.')
    print(f'Expected:')
    _show_tables(tables_expected)
    print(f'Actual:')
    _show_tables(tables)
    assert 0


scriptdir = os.path.abspath(os.path.dirname(__file__))
filename = os.path.normpath(f'{__file__}/../../tests/resources/chinese-tables.pdf')
pickle_file = os.path.normpath(f'{__file__}/../../tests/resources/chinese-tables.pickle')


def test_table1():
    if util._use_layout():
        with pymupdf.open(filename) as document:
            page = document[0]
            tables = page.find_tables()
            expected = [
                        [
                            [b'\xe5\xb9\xb4\xe4\xbb\xbd'.decode(), b'\xe4\xb8\xbb\xe4\xbd\x93\xe4\xbf\xa1\xe7\x94\xa8\n\xe8\xaf\x84\xe7\xba\xa7'.decode(), b'\xe6\xb6\xb5\xe4\xb9\x89'.decode(), b'\xe8\xaf\x84\xe7\xba\xa7\xe6\x9c\xba\xe6\x9e\x84'.decode(), b'\xe8\xaf\x84\xe7\xba\xa7\xe5\xb1\x95\xe6\x9c\x9b'.decode(), ],
                            ['2023', 'AA+', b'\xe5\x81\xbf\xe8\xbf\x98\xe5\x80\xba\xe5\x8a\xa1\xe7\x9a\x84\xe8\x83\xbd\xe5\x8a\x9b\xe5\xbe\x88\xe5\xbc\xba\xef\xbc\x8c\xe5\x8f\x97\xe4\xb8\x8d\xe5\x88\xa9\xe7\xbb\x8f\xe6\xb5\x8e\n\xe7\x8e\xaf\xe5\xa2\x83\xe7\x9a\x84\xe5\xbd\xb1\xe5\x93\x8d\xe4\xb8\x8d\xe5\xa4\xa7\xef\xbc\x8c\xe8\xbf\x9d\xe7\xba\xa6\xe9\xa3\x8e\xe9\x99\xa9\xe5\xbe\x88\xe4\xbd\x8e'.decode(), b'\xe4\xb8\xad\xe8\xaf\x9a\xe4\xbf\xa1\xe5\x9b\xbd\xe9\x99\x85\xe4\xbf\xa1\n\xe7\x94\xa8\xe8\xaf\x84\xe7\xba\xa7\xe6\x9c\x89\xe9\x99\x90\xe8\xb4\xa3\n\xe4\xbb\xbb\xe5\x85\xac\xe5\x8f\xb8\xe3\x80\x81\xe8\x81\x94\xe5\x90\x88\xe8\xb5\x84\n\xe4\xbf\xa1\xe8\xaf\x84\xe4\xbc\xb0\xe6\x9c\x89\xe9\x99\x90\xe5\x85\xac\n\xe5\x8f\xb8'.decode(), b'\xe7\xa8\xb3\xe5\xae\x9a'.decode(), ],
                            ['2022', 'AA+', b'\xe5\x81\xbf\xe8\xbf\x98\xe5\x80\xba\xe5\x8a\xa1\xe7\x9a\x84\xe8\x83\xbd\xe5\x8a\x9b\xe5\xbe\x88\xe5\xbc\xba\xef\xbc\x8c\xe5\x8f\x97\xe4\xb8\x8d\xe5\x88\xa9\xe7\xbb\x8f\xe6\xb5\x8e\n\xe7\x8e\xaf\xe5\xa2\x83\xe7\x9a\x84\xe5\xbd\xb1\xe5\x93\x8d\xe4\xb8\x8d\xe5\xa4\xa7\xef\xbc\x8c\xe8\xbf\x9d\xe7\xba\xa6\xe9\xa3\x8e\xe9\x99\xa9\xe5\xbe\x88\xe4\xbd\x8e'.decode(), b'\xe4\xb8\xad\xe8\xaf\x9a\xe4\xbf\xa1\xe5\x9b\xbd\xe9\x99\x85\xe4\xbf\xa1\n\xe7\x94\xa8\xe8\xaf\x84\xe7\xba\xa7\xe6\x9c\x89\xe9\x99\x90\xe8\xb4\xa3\n\xe4\xbb\xbb\xe5\x85\xac\xe5\x8f\xb8\xe3\x80\x81\xe8\x81\x94\xe5\x90\x88\xe8\xb5\x84\n\xe4\xbf\xa1\xe8\xaf\x84\xe4\xbc\xb0\xe6\x9c\x89\xe9\x99\x90\xe5\x85\xac\n\xe5\x8f\xb8'.decode(), b'\xe7\xa8\xb3\xe5\xae\x9a'.decode(), ],
                            ['2021', 'AA+', b'\xe5\x81\xbf\xe8\xbf\x98\xe5\x80\xba\xe5\x8a\xa1\xe7\x9a\x84\xe8\x83\xbd\xe5\x8a\x9b\xe5\xbe\x88\xe5\xbc\xba\xef\xbc\x8c\xe5\x8f\x97\xe4\xb8\x8d\xe5\x88\xa9\xe7\xbb\x8f\xe6\xb5\x8e\n\xe7\x8e\xaf\xe5\xa2\x83\xe7\x9a\x84\xe5\xbd\xb1\xe5\x93\x8d\xe4\xb8\x8d\xe5\xa4\xa7\xef\xbc\x8c\xe8\xbf\x9d\xe7\xba\xa6\xe9\xa3\x8e\xe9\x99\xa9\xe5\xbe\x88\xe4\xbd\x8e'.decode(), b'\xe8\x81\x94\xe5\x90\x88\xe8\xb5\x84\xe4\xbf\xa1\xe8\xaf\x84\xe4\xbc\xb0\n\xe6\x9c\x89\xe9\x99\x90\xe5\x85\xac\xe5\x8f\xb8'.decode(), b'\xe7\xa8\xb3\xe5\xae\x9a'.decode(), ],
                            ['2020', 'AA+', b'\xe5\x81\xbf\xe8\xbf\x98\xe5\x80\xba\xe5\x8a\xa1\xe7\x9a\x84\xe8\x83\xbd\xe5\x8a\x9b\xe5\xbe\x88\xe5\xbc\xba\xef\xbc\x8c\xe5\x8f\x97\xe4\xb8\x8d\xe5\x88\xa9\xe7\xbb\x8f\xe6\xb5\x8e\n\xe7\x8e\xaf\xe5\xa2\x83\xe7\x9a\x84\xe5\xbd\xb1\xe5\x93\x8d\xe4\xb8\x8d\xe5\xa4\xa7\xef\xbc\x8c\xe8\xbf\x9d\xe7\xba\xa6\xe9\xa3\x8e\xe9\x99\xa9\xe5\xbe\x88\xe4\xbd\x8e'.decode(), b'\xe8\x81\x94\xe5\x90\x88\xe8\xb5\x84\xe4\xbf\xa1\xe8\xaf\x84\xe4\xbc\xb0\n\xe6\x9c\x89\xe9\x99\x90\xe5\x85\xac\xe5\x8f\xb8'.decode(), b'\xe7\xa8\xb3\xe5\xae\x9a'.decode(), ],
                        ],
                        [
                            [b'\xe5\xba\x8f\xe5\x8f\xb7'.decode(), b'\xe9\x87\x91\xe8\x9e\x8d\xe6\x9c\xba\xe6\x9e\x84\xe5\x90\x8d\xe7\xa7\xb0'.decode(), b'\xe6\x8e\x88\xe4\xbf\xa1\xe6\x80\xbb\xe9\xa2\x9d'.decode(), b'\xe5\xb7\xb2\xe4\xbd\xbf\xe7\x94\xa8\xe6\x83\x85\xe5\x86\xb5'.decode(), b'\xe5\x89\xa9\xe4\xbd\x99\xe9\xa2\x9d\xe5\xba\xa6'.decode(), ],
                            ['1', b'\xe5\xb7\xa5\xe5\x95\x86\xe9\x93\xb6\xe8\xa1\x8c'.decode(), '330,435.30', '234,850.00', '95,585.30', ],
                            ['2', b'\xe5\xbe\xbd\xe5\x95\x86\xe9\x93\xb6\xe8\xa1\x8c\xe5\x8d\x97\xe4\xba\xac\xe4\xb8\xad\xe5\xb1\xb1\xe5\x8c\x97\xe8\xb7\xaf\xe6\x94\xaf\xe8\xa1\x8c'.decode(), '330,435.30', '256,735.30', '73,700.00', ],
                            ['3', b'\xe5\x85\xb4\xe4\xb8\x9a\xe9\x93\xb6\xe8\xa1\x8c\xe7\x9b\x90\xe5\x9f\x8e\xe5\x88\x86\xe8\xa1\x8c'.decode(), '302,600.00', '110,600.00', '192,000.00', ],
                            ['4', b'\xe6\xb0\x91\xe7\x94\x9f\xe9\x93\xb6\xe8\xa1\x8c\xe7\x9b\x90\xe5\x9f\x8e\xe5\x88\x86\xe8\xa1\x8c'.decode(), '262,000.00', '88,500.00', '173,500.00', ],
                            ['5', b'\xe4\xb8\xad\xe4\xbf\xa1\xe9\x93\xb6\xe8\xa1\x8c\xe7\x9b\x90\xe5\x9f\x8e\xe5\x88\x86\xe8\xa1\x8c'.decode(), '205,088.00', '205,088.00', '0.00', ],
                            ['6', b'\xe5\x8d\x97\xe4\xba\xac\xe9\x93\xb6\xe8\xa1\x8c\xe7\x9b\x90\xe5\x9f\x8e\xe5\x88\x86\xe8\xa1\x8c'.decode(), '175,170.00', '175,170.00', '0.00', ],
                            ['7', b'\xe6\x9d\xad\xe5\xb7\x9e\xe9\x93\xb6\xe8\xa1\x8c'.decode(), '109,000.00', '32,690.00', '76,310.00', ],
                            ['8', b'\xe6\xb1\x9f\xe8\x8b\x8f\xe9\x93\xb6\xe8\xa1\x8c'.decode(), '218,597.00', '218,597.00', '0.00', ],
                            ['9', b'\xe6\xb8\xa4\xe6\xb5\xb7\xe9\x93\xb6\xe8\xa1\x8c'.decode(), '98,000.00', '0.00', '98,000.00', ],
                            ['10', b'\xe6\x81\x92\xe4\xb8\xb0\xe9\x93\xb6\xe8\xa1\x8c\xe5\x8d\x97\xe4\xba\xac\xe6\xb1\x9f\xe5\x8c\x97\xe6\x94\xaf\xe8\xa1\x8c'.decode(), '93,900.00', '43,500.00', '50,400.00', ],
                            ['11', b'\xe4\xb8\x8a\xe6\xb5\xb7\xe9\x93\xb6\xe8\xa1\x8c\xe7\x9b\x90\xe5\x9f\x8e\xe5\x88\x86\xe8\xa1\x8c'.decode(), '46,265.00', '46,265.00', '0.00', ],
                        ],
                    ]
            _check_tables(expected, [table.extract() for table in tables])
            # Compare cell coordinates.
            cells = [table.cells for table in tables]
            print(f'cells are:')
            _show_tables(cells)
            cells_expected = [
                        [
                            [89.76499938964844, 172.41000366210938, 147.75, 201.11000061035156, ],
                            [89.76499938964844, 201.11000061035156, 147.75, 269.9599914550781, ],
                            [89.76499938964844, 269.9599914550781, 147.75, 338.80999755859375, ],
                            [89.76499938964844, 338.80999755859375, 147.75, 366.760009765625, ],
                            [89.76499938964844, 366.760009765625, 147.75, 395.47999572753906, ],
                            [147.75, 172.41000366210938, 204.5, 201.11000061035156, ],
                            [147.75, 201.11000061035156, 204.5, 269.9599914550781, ],
                            [147.75, 269.9599914550781, 204.5, 338.80999755859375, ],
                            [147.75, 338.80999755859375, 204.5, 366.760009765625, ],
                            [147.75, 366.760009765625, 204.5, 395.47999572753906, ],
                            [204.5, 172.41000366210938, 374.20001220703125, 201.11000061035156, ],
                            [204.5, 201.11000061035156, 374.20001220703125, 269.9599914550781, ],
                            [204.5, 269.9599914550781, 374.20001220703125, 338.80999755859375, ],
                            [204.5, 338.80999755859375, 374.20001220703125, 366.760009765625, ],
                            [204.5, 366.760009765625, 374.20001220703125, 395.47999572753906, ],
                            [374.20001220703125, 172.41000366210938, 448.2250061035156, 201.11000061035156, ],
                            [374.20001220703125, 201.11000061035156, 448.2250061035156, 269.9599914550781, ],
                            [374.20001220703125, 269.9599914550781, 448.2250061035156, 338.80999755859375, ],
                            [374.20001220703125, 338.80999755859375, 448.2250061035156, 366.760009765625, ],
                            [374.20001220703125, 366.760009765625, 448.2250061035156, 395.47999572753906, ],
                            [448.2250061035156, 172.41000366210938, 505.510009765625, 201.11000061035156, ],
                            [448.2250061035156, 201.11000061035156, 505.510009765625, 269.9599914550781, ],
                            [448.2250061035156, 269.9599914550781, 505.510009765625, 338.80999755859375, ],
                            [448.2250061035156, 338.80999755859375, 505.510009765625, 366.760009765625, ],
                            [448.2250061035156, 366.760009765625, 505.510009765625, 395.47999572753906, ],
                        ],
                        [
                            [89.76499938964844, 556.760009765625, 113.25, 573.7899780273438, ],
                            [89.76499938964844, 573.7899780273438, 113.25, 590.0399780273438, ],
                            [89.76499938964844, 590.0399780273438, 113.25, 606.2899780273438, ],
                            [89.76499938964844, 606.2899780273438, 113.25, 622.5399780273438, ],
                            [89.76499938964844, 622.5399780273438, 113.25, 638.7899780273438, ],
                            [89.76499938964844, 638.7899780273438, 113.25, 655.0399780273438, ],
                            [89.76499938964844, 655.0399780273438, 113.25, 671.2899780273438, ],
                            [89.76499938964844, 671.2899780273438, 113.25, 687.5399780273438, ],
                            [89.76499938964844, 687.5399780273438, 113.25, 703.7899780273438, ],
                            [89.76499938964844, 703.7899780273438, 113.25, 720.0399780273438, ],
                            [89.76499938964844, 720.0399780273438, 113.25, 736.2899780273438, ],
                            [89.76499938964844, 736.2899780273438, 113.25, 753.2799987792969, ],
                            [113.25, 556.760009765625, 325.1499938964844, 573.7899780273438, ],
                            [113.25, 573.7899780273438, 325.1499938964844, 590.0399780273438, ],
                            [113.25, 590.0399780273438, 325.1499938964844, 606.2899780273438, ],
                            [113.25, 606.2899780273438, 325.1499938964844, 622.5399780273438, ],
                            [113.25, 622.5399780273438, 325.1499938964844, 638.7899780273438, ],
                            [113.25, 638.7899780273438, 325.1499938964844, 655.0399780273438, ],
                            [113.25, 655.0399780273438, 325.1499938964844, 671.2899780273438, ],
                            [113.25, 671.2899780273438, 325.1499938964844, 687.5399780273438, ],
                            [113.25, 687.5399780273438, 325.1499938964844, 703.7899780273438, ],
                            [113.25, 703.7899780273438, 325.1499938964844, 720.0399780273438, ],
                            [113.25, 720.0399780273438, 325.1499938964844, 736.2899780273438, ],
                            [113.25, 736.2899780273438, 325.1499938964844, 753.2799987792969, ],
                            [325.1499938964844, 556.760009765625, 383.1000061035156, 573.7899780273438, ],
                            [325.1499938964844, 573.7899780273438, 383.1000061035156, 590.0399780273438, ],
                            [325.1499938964844, 590.0399780273438, 383.1000061035156, 606.2899780273438, ],
                            [325.1499938964844, 606.2899780273438, 383.1000061035156, 622.5399780273438, ],
                            [325.1499938964844, 622.5399780273438, 383.1000061035156, 638.7899780273438, ],
                            [325.1499938964844, 638.7899780273438, 383.1000061035156, 655.0399780273438, ],
                            [325.1499938964844, 655.0399780273438, 383.1000061035156, 671.2899780273438, ],
                            [325.1499938964844, 671.2899780273438, 383.1000061035156, 687.5399780273438, ],
                            [325.1499938964844, 687.5399780273438, 383.1000061035156, 703.7899780273438, ],
                            [325.1499938964844, 703.7899780273438, 383.1000061035156, 720.0399780273438, ],
                            [325.1499938964844, 720.0399780273438, 383.1000061035156, 736.2899780273438, ],
                            [325.1499938964844, 736.2899780273438, 383.1000061035156, 753.2799987792969, ],
                            [383.1000061035156, 556.760009765625, 448.2250061035156, 573.7899780273438, ],
                            [383.1000061035156, 573.7899780273438, 448.2250061035156, 590.0399780273438, ],
                            [383.1000061035156, 590.0399780273438, 448.2250061035156, 606.2899780273438, ],
                            [383.1000061035156, 606.2899780273438, 448.2250061035156, 622.5399780273438, ],
                            [383.1000061035156, 622.5399780273438, 448.2250061035156, 638.7899780273438, ],
                            [383.1000061035156, 638.7899780273438, 448.2250061035156, 655.0399780273438, ],
                            [383.1000061035156, 655.0399780273438, 448.2250061035156, 671.2899780273438, ],
                            [383.1000061035156, 671.2899780273438, 448.2250061035156, 687.5399780273438, ],
                            [383.1000061035156, 687.5399780273438, 448.2250061035156, 703.7899780273438, ],
                            [383.1000061035156, 703.7899780273438, 448.2250061035156, 720.0399780273438, ],
                            [383.1000061035156, 720.0399780273438, 448.2250061035156, 736.2899780273438, ],
                            [383.1000061035156, 736.2899780273438, 448.2250061035156, 753.2799987792969, ],
                            [448.2250061035156, 556.760009765625, 505.510009765625, 573.7899780273438, ],
                            [448.2250061035156, 573.7899780273438, 505.510009765625, 590.0399780273438, ],
                            [448.2250061035156, 590.0399780273438, 505.510009765625, 606.2899780273438, ],
                            [448.2250061035156, 606.2899780273438, 505.510009765625, 622.5399780273438, ],
                            [448.2250061035156, 622.5399780273438, 505.510009765625, 638.7899780273438, ],
                            [448.2250061035156, 638.7899780273438, 505.510009765625, 655.0399780273438, ],
                            [448.2250061035156, 655.0399780273438, 505.510009765625, 671.2899780273438, ],
                            [448.2250061035156, 671.2899780273438, 505.510009765625, 687.5399780273438, ],
                            [448.2250061035156, 687.5399780273438, 505.510009765625, 703.7899780273438, ],
                            [448.2250061035156, 703.7899780273438, 505.510009765625, 720.0399780273438, ],
                            [448.2250061035156, 720.0399780273438, 505.510009765625, 736.2899780273438, ],
                            [448.2250061035156, 736.2899780273438, 505.510009765625, 753.2799987792969, ],
                        ],
                    ]
            _check_table_cells_match(cells_expected, cells)
    else:
        """Compare pickled tables with those of the current run."""
        pickle_in = open(pickle_file, "rb")
        doc = pymupdf.open(filename)
        page = doc[0]
        tabs = page.find_tables()
        cells = tabs[0].cells + tabs[1].cells  # all table cell tuples on page
        extracts = [tabs[0].extract(), tabs[1].extract()]  # all table cell content
        old_data = pickle.load(pickle_in)  # previously saved data

        # Compare cell contents
        assert old_data["extracts"] == extracts  # same cell contents

        # Compare cell coordinates.
        # Cell rectangles may get somewhat larger due to more cautious border
        # computations, but any differences must be small.
        old_cells = old_data["cells"][0] + old_data["cells"][1]
        assert len(cells) == len(old_cells)
        for i in range(len(cells)):
            c1 = pymupdf.Rect(cells[i])  # new cell coordinates
            c0 = pymupdf.Rect(old_cells[i])  # old cell coordinates
            assert c0 in c1  # always: old contained in new
            assert abs(c1 - c0) < 0.2  # difference must be small


def test_table2():
    """Confirm header properties."""
    doc = pymupdf.open(filename)
    page = doc[0]
    # both tables contain their header data
    if util._use_layout():
        tables = page.find_tables()
        tables2 = [table.extract() for table in tables]
        expected =     [
                    [
                        [b'\xe5\xb9\xb4\xe4\xbb\xbd'.decode(), b'\xe4\xb8\xbb\xe4\xbd\x93\xe4\xbf\xa1\xe7\x94\xa8\n\xe8\xaf\x84\xe7\xba\xa7'.decode(), b'\xe6\xb6\xb5\xe4\xb9\x89'.decode(), b'\xe8\xaf\x84\xe7\xba\xa7\xe6\x9c\xba\xe6\x9e\x84'.decode(), b'\xe8\xaf\x84\xe7\xba\xa7\xe5\xb1\x95\xe6\x9c\x9b'.decode(), ],
                        ['2023', 'AA+', b'\xe5\x81\xbf\xe8\xbf\x98\xe5\x80\xba\xe5\x8a\xa1\xe7\x9a\x84\xe8\x83\xbd\xe5\x8a\x9b\xe5\xbe\x88\xe5\xbc\xba\xef\xbc\x8c\xe5\x8f\x97\xe4\xb8\x8d\xe5\x88\xa9\xe7\xbb\x8f\xe6\xb5\x8e\n\xe7\x8e\xaf\xe5\xa2\x83\xe7\x9a\x84\xe5\xbd\xb1\xe5\x93\x8d\xe4\xb8\x8d\xe5\xa4\xa7\xef\xbc\x8c\xe8\xbf\x9d\xe7\xba\xa6\xe9\xa3\x8e\xe9\x99\xa9\xe5\xbe\x88\xe4\xbd\x8e'.decode(), b'\xe4\xb8\xad\xe8\xaf\x9a\xe4\xbf\xa1\xe5\x9b\xbd\xe9\x99\x85\xe4\xbf\xa1\n\xe7\x94\xa8\xe8\xaf\x84\xe7\xba\xa7\xe6\x9c\x89\xe9\x99\x90\xe8\xb4\xa3\n\xe4\xbb\xbb\xe5\x85\xac\xe5\x8f\xb8\xe3\x80\x81\xe8\x81\x94\xe5\x90\x88\xe8\xb5\x84\n\xe4\xbf\xa1\xe8\xaf\x84\xe4\xbc\xb0\xe6\x9c\x89\xe9\x99\x90\xe5\x85\xac\n\xe5\x8f\xb8'.decode(), b'\xe7\xa8\xb3\xe5\xae\x9a'.decode(), ],
                        ['2022', 'AA+', b'\xe5\x81\xbf\xe8\xbf\x98\xe5\x80\xba\xe5\x8a\xa1\xe7\x9a\x84\xe8\x83\xbd\xe5\x8a\x9b\xe5\xbe\x88\xe5\xbc\xba\xef\xbc\x8c\xe5\x8f\x97\xe4\xb8\x8d\xe5\x88\xa9\xe7\xbb\x8f\xe6\xb5\x8e\n\xe7\x8e\xaf\xe5\xa2\x83\xe7\x9a\x84\xe5\xbd\xb1\xe5\x93\x8d\xe4\xb8\x8d\xe5\xa4\xa7\xef\xbc\x8c\xe8\xbf\x9d\xe7\xba\xa6\xe9\xa3\x8e\xe9\x99\xa9\xe5\xbe\x88\xe4\xbd\x8e'.decode(), b'\xe4\xb8\xad\xe8\xaf\x9a\xe4\xbf\xa1\xe5\x9b\xbd\xe9\x99\x85\xe4\xbf\xa1\n\xe7\x94\xa8\xe8\xaf\x84\xe7\xba\xa7\xe6\x9c\x89\xe9\x99\x90\xe8\xb4\xa3\n\xe4\xbb\xbb\xe5\x85\xac\xe5\x8f\xb8\xe3\x80\x81\xe8\x81\x94\xe5\x90\x88\xe8\xb5\x84\n\xe4\xbf\xa1\xe8\xaf\x84\xe4\xbc\xb0\xe6\x9c\x89\xe9\x99\x90\xe5\x85\xac\n\xe5\x8f\xb8'.decode(), b'\xe7\xa8\xb3\xe5\xae\x9a'.decode(), ],
                        ['2021', 'AA+', b'\xe5\x81\xbf\xe8\xbf\x98\xe5\x80\xba\xe5\x8a\xa1\xe7\x9a\x84\xe8\x83\xbd\xe5\x8a\x9b\xe5\xbe\x88\xe5\xbc\xba\xef\xbc\x8c\xe5\x8f\x97\xe4\xb8\x8d\xe5\x88\xa9\xe7\xbb\x8f\xe6\xb5\x8e\n\xe7\x8e\xaf\xe5\xa2\x83\xe7\x9a\x84\xe5\xbd\xb1\xe5\x93\x8d\xe4\xb8\x8d\xe5\xa4\xa7\xef\xbc\x8c\xe8\xbf\x9d\xe7\xba\xa6\xe9\xa3\x8e\xe9\x99\xa9\xe5\xbe\x88\xe4\xbd\x8e'.decode(), b'\xe8\x81\x94\xe5\x90\x88\xe8\xb5\x84\xe4\xbf\xa1\xe8\xaf\x84\xe4\xbc\xb0\n\xe6\x9c\x89\xe9\x99\x90\xe5\x85\xac\xe5\x8f\xb8'.decode(), b'\xe7\xa8\xb3\xe5\xae\x9a'.decode(), ],
                        ['2020', 'AA+', b'\xe5\x81\xbf\xe8\xbf\x98\xe5\x80\xba\xe5\x8a\xa1\xe7\x9a\x84\xe8\x83\xbd\xe5\x8a\x9b\xe5\xbe\x88\xe5\xbc\xba\xef\xbc\x8c\xe5\x8f\x97\xe4\xb8\x8d\xe5\x88\xa9\xe7\xbb\x8f\xe6\xb5\x8e\n\xe7\x8e\xaf\xe5\xa2\x83\xe7\x9a\x84\xe5\xbd\xb1\xe5\x93\x8d\xe4\xb8\x8d\xe5\xa4\xa7\xef\xbc\x8c\xe8\xbf\x9d\xe7\xba\xa6\xe9\xa3\x8e\xe9\x99\xa9\xe5\xbe\x88\xe4\xbd\x8e'.decode(), b'\xe8\x81\x94\xe5\x90\x88\xe8\xb5\x84\xe4\xbf\xa1\xe8\xaf\x84\xe4\xbc\xb0\n\xe6\x9c\x89\xe9\x99\x90\xe5\x85\xac\xe5\x8f\xb8'.decode(), b'\xe7\xa8\xb3\xe5\xae\x9a'.decode(), ],
                    ],
                    [
                        [b'\xe5\xba\x8f\xe5\x8f\xb7'.decode(), b'\xe9\x87\x91\xe8\x9e\x8d\xe6\x9c\xba\xe6\x9e\x84\xe5\x90\x8d\xe7\xa7\xb0'.decode(), b'\xe6\x8e\x88\xe4\xbf\xa1\xe6\x80\xbb\xe9\xa2\x9d'.decode(), b'\xe5\xb7\xb2\xe4\xbd\xbf\xe7\x94\xa8\xe6\x83\x85\xe5\x86\xb5'.decode(), b'\xe5\x89\xa9\xe4\xbd\x99\xe9\xa2\x9d\xe5\xba\xa6'.decode(), ],
                        ['1', b'\xe5\xb7\xa5\xe5\x95\x86\xe9\x93\xb6\xe8\xa1\x8c'.decode(), '330,435.30', '234,850.00', '95,585.30', ],
                        ['2', b'\xe5\xbe\xbd\xe5\x95\x86\xe9\x93\xb6\xe8\xa1\x8c\xe5\x8d\x97\xe4\xba\xac\xe4\xb8\xad\xe5\xb1\xb1\xe5\x8c\x97\xe8\xb7\xaf\xe6\x94\xaf\xe8\xa1\x8c'.decode(), '330,435.30', '256,735.30', '73,700.00', ],
                        ['3', b'\xe5\x85\xb4\xe4\xb8\x9a\xe9\x93\xb6\xe8\xa1\x8c\xe7\x9b\x90\xe5\x9f\x8e\xe5\x88\x86\xe8\xa1\x8c'.decode(), '302,600.00', '110,600.00', '192,000.00', ],
                        ['4', b'\xe6\xb0\x91\xe7\x94\x9f\xe9\x93\xb6\xe8\xa1\x8c\xe7\x9b\x90\xe5\x9f\x8e\xe5\x88\x86\xe8\xa1\x8c'.decode(), '262,000.00', '88,500.00', '173,500.00', ],
                        ['5', b'\xe4\xb8\xad\xe4\xbf\xa1\xe9\x93\xb6\xe8\xa1\x8c\xe7\x9b\x90\xe5\x9f\x8e\xe5\x88\x86\xe8\xa1\x8c'.decode(), '205,088.00', '205,088.00', '0.00', ],
                        ['6', b'\xe5\x8d\x97\xe4\xba\xac\xe9\x93\xb6\xe8\xa1\x8c\xe7\x9b\x90\xe5\x9f\x8e\xe5\x88\x86\xe8\xa1\x8c'.decode(), '175,170.00', '175,170.00', '0.00', ],
                        ['7', b'\xe6\x9d\xad\xe5\xb7\x9e\xe9\x93\xb6\xe8\xa1\x8c'.decode(), '109,000.00', '32,690.00', '76,310.00', ],
                        ['8', b'\xe6\xb1\x9f\xe8\x8b\x8f\xe9\x93\xb6\xe8\xa1\x8c'.decode(), '218,597.00', '218,597.00', '0.00', ],
                        ['9', b'\xe6\xb8\xa4\xe6\xb5\xb7\xe9\x93\xb6\xe8\xa1\x8c'.decode(), '98,000.00', '0.00', '98,000.00', ],
                        ['10', b'\xe6\x81\x92\xe4\xb8\xb0\xe9\x93\xb6\xe8\xa1\x8c\xe5\x8d\x97\xe4\xba\xac\xe6\xb1\x9f\xe5\x8c\x97\xe6\x94\xaf\xe8\xa1\x8c'.decode(), '93,900.00', '43,500.00', '50,400.00', ],
                        ['11', b'\xe4\xb8\x8a\xe6\xb5\xb7\xe9\x93\xb6\xe8\xa1\x8c\xe7\x9b\x90\xe5\x9f\x8e\xe5\x88\x86\xe8\xa1\x8c'.decode(), '46,265.00', '46,265.00', '0.00', ],
                    ],
                ]
        _check_tables(expected, tables2)
    else:
        tab1, tab2 = page.find_tables().tables
        assert tab1.header.external == False
        assert tab1.header.cells == tab1.rows[0].cells
        assert tab2.header.external == False
        assert tab2.header.cells == tab2.rows[0].cells


def test_2812():
    """Ensure table detection and extraction independent from page rotation.

    Make 4 pages with rotations 0, 90, 180 and 270 degrees respectively.
    Each page shows the same 8x5 table.
    We will check that each table is detected and delivers the same content.
    """
    doc = pymupdf.open()
    # Page 0: rotation 0
    page = doc.new_page(width=842, height=595)
    rect = page.rect + (72, 72, -72, -72)
    cols = 5
    rows = 8
    # define the cells, draw the grid and insert unique text in each cell.
    cells = pymupdf.make_table(rect, rows=rows, cols=cols)
    for i in range(rows):
        for j in range(cols):
            page.draw_rect(cells[i][j])
    for i in range(rows):
        for j in range(cols):
            page.insert_textbox(
                cells[i][j],
                f"cell[{i}][{j}]",
                align=pymupdf.TEXT_ALIGN_CENTER,
            )
    page.clean_contents()

    # Page 1: rotation 90 degrees
    page = doc.new_page()
    rect = page.rect + (72, 72, -72, -72)
    cols = 8
    rows = 5
    cells = pymupdf.make_table(rect, rows=rows, cols=cols)
    for i in range(rows):
        for j in range(cols):
            page.draw_rect(cells[i][j])
    for i in range(rows):
        for j in range(cols):
            page.insert_textbox(
                cells[i][j],
                f"cell[{j}][{rows-i-1}]",
                rotate=90,
                align=pymupdf.TEXT_ALIGN_CENTER,
            )
    page.set_rotation(90)
    page.clean_contents()

    # Page 2: rotation 180 degrees
    page = doc.new_page(width=842, height=595)
    rect = page.rect + (72, 72, -72, -72)
    cols = 5
    rows = 8
    cells = pymupdf.make_table(rect, rows=rows, cols=cols)
    for i in range(rows):
        for j in range(cols):
            page.draw_rect(cells[i][j])
    for i in range(rows):
        for j in range(cols):
            page.insert_textbox(
                cells[i][j],
                f"cell[{rows-i-1}][{cols-j-1}]",
                rotate=180,
                align=pymupdf.TEXT_ALIGN_CENTER,
            )
    page.set_rotation(180)
    page.clean_contents()

    # Page 3: rotation 270 degrees
    page = doc.new_page()
    rect = page.rect + (72, 72, -72, -72)
    cols = 8
    rows = 5
    cells = pymupdf.make_table(rect, rows=rows, cols=cols)
    for i in range(rows):
        for j in range(cols):
            page.draw_rect(cells[i][j])
    for i in range(rows):
        for j in range(cols):
            page.insert_textbox(
                cells[i][j],
                f"cell[{cols-j-1}][{i}]",
                rotate=270,
                align=pymupdf.TEXT_ALIGN_CENTER,
            )
    page.set_rotation(270)
    page.clean_contents()

    pdfdata = doc.tobytes()
    # doc.ez_save("test-2812.pdf")
    doc.close()

    # -------------------------------------------------------------------------
    # Test PDF prepared. Extract table on each page and
    # ensure identical extracted table data.
    # -------------------------------------------------------------------------
    doc = pymupdf.open("pdf", pdfdata)
    extracts = []
    for page in doc:
        tabs = page.find_tables()
        assert len(tabs.tables) == 1
        tab = tabs[0]
        fp = io.StringIO()
        pprint(tab.extract(), stream=fp)
        extracts.append(fp.getvalue())
        fp = None
        assert tab.row_count == 8
        assert tab.col_count == 5
    e0 = extracts[0]
    for e in extracts[1:]:
        assert e == e0


def test_2979():
    """This tests fix #2979 and #3001.

    2979: identical cell count for each row
    3001: no change of global glyph heights
    """
    filename = os.path.join(scriptdir, "resources", "test_2979.pdf")
    doc = pymupdf.open(filename)
    page = doc[0]
    tab = page.find_tables()[0]  # extract the table
    lengths = set()  # stores all row cell counts
    for e in tab.extract():
        lengths.add(len(e))  # store number of cells for row

    # test 2979
    assert len(lengths) == 1

    # test 3001
    assert (
        pymupdf.TOOLS.set_small_glyph_heights() is False
    ), f"{pymupdf.TOOLS.set_small_glyph_heights()=}"

    wt = pymupdf.TOOLS.mupdf_warnings()
    if pymupdf.mupdf_version_tuple >= (1, 28, 0):
        assert ( wt == '' )
    else:
        assert (
            wt
            == "bogus font ascent/descent values (3117 / -2463)\n... repeated 2 times..."
        )


def test_3062():
    """Tests the fix for #3062.
    After table extraction, a rotated page should behave and look
    like as before."""
    if platform.python_implementation() == 'GraalVM':
        print(f'test_3062(): Not running because slow on GraalVM.')
        return
    
    filename = os.path.join(scriptdir, "resources", "test_3062.pdf")
    doc = pymupdf.open(filename)
    page = doc[0]
    tab0 = page.find_tables()[0]
    cells0 = tab0.cells

    page = None
    page = doc[0]
    tab1 = page.find_tables()[0]
    cells1 = tab1.cells
    assert cells1 == cells0


def test_strict_lines():
    """Confirm that ignoring borderless rectangles improves table detection."""
    filename = os.path.join(scriptdir, "resources", "strict-yes-no.pdf")
    doc = pymupdf.open(filename)
    page = doc[0]

    tab1 = page.find_tables()[0]
    tab2 = page.find_tables(strategy="lines_strict")[0]
    assert tab2.row_count < tab1.row_count
    assert tab2.col_count < tab1.col_count


def test_strict_lines_accepts_thin_rects_batched_in_large_fill_path():
    """Line-like rect items survive a large fill-only path's bbox filter."""
    doc = pymupdf.open()
    page = doc.new_page(width=240, height=180)
    shape = page.new_shape()
    x_values = (40, 120, 200)
    y_values = (30, 90, 150)
    for x in x_values:
        shape.draw_rect(pymupdf.Rect(x - 0.4, y_values[0], x + 0.4, y_values[-1]))
    for y in y_values:
        shape.draw_rect(pymupdf.Rect(x_values[0], y - 0.4, x_values[-1], y + 0.4))
    shape.finish(color=None, fill=(0, 0, 0))
    shape.commit()
    for row in range(2):
        for col in range(2):
            page.insert_text(
                (x_values[col] + 10, y_values[row] + 25),
                f"r{row}c{col}",
            )

    paths = page.get_drawings()
    assert len(paths) == 1
    assert paths[0]["type"] == "f"
    assert paths[0]["rect"].width > 3 and paths[0]["rect"].height > 3

    tables = page.find_tables(strategy="lines_strict", use_layout=False).tables
    assert len(tables) == 1
    assert tables[0].row_count == 2
    assert tables[0].col_count == 2
    doc.close()


def test_strict_lines_ignores_a_dot_screen_batched_in_a_large_fill_path():
    """Short thin rects in a large fill path are a dot screen, not grid rules.

    This page batches 196 rects of 1.1 x 0.9 pt into one fill path: a dotted
    shading, not a grid. Each is thin enough to look like a simulated line, and a
    few hundred of them at one y snap and join into a single long edge, which
    turns an empty region into a table. Only rects long enough to be a rule are
    kept (see _is_batched_rule).
    """
    filename = os.path.join(scriptdir, "resources", "test_3594.pdf")
    doc = pymupdf.open(filename)
    page = doc[14]
    try:
        paths = [
            p
            for p in page.get_drawings()
            if p["type"] == "f" and p["rect"].width > 3 and p["rect"].height > 3
        ]
        assert any(len(p["items"]) > 100 for p in paths)
        assert page.find_tables(strategy="lines_strict", use_layout=False).tables == []
    finally:
        doc.close()


def test_get_table_drawings_is_shared_only_inside_one_call():
    """The drawings cache lives for one find_tables() call; copies stay isolated."""
    from pymupdf.table import _get_table_drawings

    doc = pymupdf.open()
    page = doc.new_page(width=200, height=200)
    page.draw_rect(pymupdf.Rect(20, 20, 120, 60))
    try:
        # Without the cache every consumer extracts afresh, exactly as before.
        assert _get_table_drawings(page) is not _get_table_drawings(page)

        page._table_drawings_cache = []  # what find_tables() installs
        first = _get_table_drawings(page)
        assert first is _get_table_drawings(page)
        assert first == page.get_drawings()
        rect = pymupdf.Rect(first[0]["rect"])
        item_count = len(first[0]["items"])

        native = _get_table_drawings(page, native=True)
        assert native is not first
        native[0]["rect"] |= pymupdf.Point(180, 180)
        native[0]["items"].append(("l", pymupdf.Point(0, 0), pymupdf.Point(1, 1)))
        # The edge builder's in-place edits must not reach the other consumers.
        cached = _get_table_drawings(page)
        assert pymupdf.Rect(cached[0]["rect"]) == rect
        assert len(cached[0]["items"]) == item_count
        assert pymupdf.Rect(native[0]["rect"]) != rect  # the copy really changed

        del page._table_drawings_cache
        page.find_tables(use_layout=False)  # must not leave the cache behind
        assert not hasattr(page, "_table_drawings_cache")
    finally:
        doc.close()


def test_table_header_is_computed_on_first_access():
    """Table.header is lazy but keeps its value, so to_markdown still works."""
    doc = pymupdf.open(filename)
    page = doc[0]
    try:
        # The second table: nothing above it can be taken for an external
        # header, so its header is its top row with or without layout.
        tab = page.find_tables().tables[1]
        assert tab._header is pymupdf.table._NO_HEADER_YET
        header = tab.header
        assert header is tab.header  # computed once
        assert header.external is False
        assert header.names == tab.extract()[0]
        assert tab.to_markdown().startswith("|")
        tab.header = None  # assignable, as before
        assert tab.header is None
    finally:
        doc.close()


@pytest.mark.parametrize("top", [120, 420])
@pytest.mark.parametrize(
    "bold_header, text_above, mirrored_bold, external",
    [
        (True, True, False, False),
        (False, True, True, True),
        (False, True, False, True),
        (True, False, False, False),
    ],
)
def test_table_header_bold_uses_page_coordinates(
    top, bold_header, text_above, mirrored_bold, external
):
    """Header boldness must use the same top-down coordinates as row bounds."""
    with pymupdf.open() as doc:
        page = doc.new_page(width=600, height=800)
        for y in (top, top + 30, top + 60):
            page.draw_line((50, y), (350, y))
        for x in (50, 200, 350):
            page.draw_line((x, top), (x, top + 60))
        if text_above:
            page.insert_text((60, top - 6), "Above A", fontsize=12)
            page.insert_text((210, top - 6), "Above B", fontsize=12)
        font = "hebo" if bold_header else "helv"
        page.insert_text((60, top + 20), "Header A", fontsize=12, fontname=font)
        page.insert_text((210, top + 20), "Header B", fontsize=12, fontname=font)
        page.insert_text((60, top + 50), "value A", fontsize=12)
        page.insert_text((210, top + 50), "value B", fontsize=12)
        if mirrored_bold:
            # This text is outside the table, but its bottom-up y bounds
            # fall inside the top-down bounds of the first table row.
            page.insert_text(
                (60, 800 - top - 5), "Unrelated bold", fontsize=12, fontname="hebo"
            )
        finder = page.find_tables(use_layout=False)
        assert len(finder.tables) == 1
        table = finder.tables[0]
        assert table.bbox == (50, top, 350, top + 60)
        assert table.cells == [
            (50, top, 200, top + 30),
            (50, top + 30, 200, top + 60),
            (200, top, 350, top + 30),
            (200, top + 30, 350, top + 60),
        ]
        assert table.extract() == [["Header A", "Header B"], ["value A", "value B"]]
        assert table.header.external is external
        expected_names = ["Above A", "Above B"] if external else ["Header A", "Header B"]
        assert table.header.names == expected_names


def test_add_lines():
    """Test new parameter add_lines for table recognition."""
    if platform.python_implementation() == 'GraalVM':
        print(f'test_add_lines(): Not running because breaks later tests on GraalVM.')
        return
    
    filename = os.path.normpath(f'{__file__}/../../tests/resources/small-table.pdf')
    doc = pymupdf.open(filename)
    page = doc[0]
    
    tabs1 = page.find_tables()
    
    more_lines = [
        ((238.9949951171875, 200.0), (238.9949951171875, 300.0)),
        ((334.5559997558594, 200.0), (334.5559997558594, 300.0)),
        ((433.1809997558594, 200.0), (433.1809997558594, 300.0)),
    ]

    # these 3 additional vertical lines should additional 3 columns
    tab2 = page.find_tables(add_lines=more_lines)[0]
    
    if util._use_layout():
        expected = [
                    [
                        [b'Boiling Points \xc2\xb0C'.decode(), 'min', 'max', 'avg'],
                        ['Noble gases', '-269', '-62', '-170.5'],
                        ['Nonmetals', '-253', '4827', '414.1'],
                        ['Metalloids', '335', '3900', '741.5'],
                        ['Metals', '357', '>5000', '2755.9'],
                    ],
                ]
        _check_tables(expected, [table.extract() for table in tabs1])
        assert tab2.col_count == 4
        assert tab2.row_count == 5
        
    else:
        assert tabs1.tables == []
        assert tab2.col_count == 4
        assert tab2.row_count == 5


def _make_find_tables_state_doc():
    doc = pymupdf.open()
    page = doc.new_page(width=360, height=220)
    rect = pymupdf.Rect(40, 40, 320, 180)
    cells = pymupdf.make_table(rect, rows=3, cols=3)
    for row_index, row in enumerate(cells):
        for col_index, cell in enumerate(row):
            page.draw_rect(cell)
            page.insert_textbox(
                cell,
                f"r{row_index}c{col_index}",
                align=pymupdf.TEXT_ALIGN_CENTER,
            )
    return doc.tobytes()


def _find_tables_use_layout_false_signature(pdf_bytes):
    doc = pymupdf.open("pdf", pdf_bytes)
    try:
        table = doc[0].find_tables(strategy="lines_strict", use_layout=False)[0]
        return table.row_count, table.col_count, table.extract()
    finally:
        doc.close()


def test_find_tables_use_layout_false_does_not_call_get_layout():
    """use_layout=False must keep find_tables on the pure line-based path."""
    pdf_bytes = _make_find_tables_state_doc()
    doc = pymupdf.open("pdf", pdf_bytes)
    page = doc[0]
    page_cls = type(page)
    original_get_layout = page_cls.get_layout

    def fail_get_layout(self, *args, **kwargs):
        raise AssertionError("get_layout() should not be called")

    page_cls.get_layout = fail_get_layout
    try:
        table = page.find_tables(strategy="lines_strict", use_layout=False)[0]
        assert table.row_count == 3
        assert table.col_count == 3
        assert table.extract()[1][1] == "r1c1"
    finally:
        page_cls.get_layout = original_get_layout
        doc.close()


def test_find_tables_state_is_call_local_for_threads():
    """Concurrent find_tables calls must not mix text/vector extraction state."""
    if platform.python_implementation() == "GraalVM":
        print("test_find_tables_state_is_call_local_for_threads(): not running because slow on GraalVM.")
        return
    if os.environ.get('PYODIDE_ROOT'):
        print('test_find_tables_state_is_call_local_for_threads(): not running on Pyodide - threads unsupported.')
        return

    pdf_bytes = _make_find_tables_state_doc()
    expected = _find_tables_use_layout_false_signature(pdf_bytes)

    # find_tables() saves and restores the process-global TOOLS flags (small
    # glyph heights, quad corrections) around each call; concurrent calls can
    # race that save/restore and leave a flag set. Snapshot the flags here and
    # restore them explicitly so the suite's global-state checks stay clean.
    small_before = bool(pymupdf.TOOLS.set_small_glyph_heights())
    quad_before = bool(pymupdf.TOOLS.unset_quad_corrections())
    try:
        with ThreadPoolExecutor(max_workers=8) as executor:
            results = list(
                executor.map(
                    lambda _: _find_tables_use_layout_false_signature(pdf_bytes),
                    range(32),
                )
            )
    finally:
        pymupdf.TOOLS.set_small_glyph_heights(small_before)
        pymupdf.TOOLS.unset_quad_corrections(quad_before)

    assert results == [expected] * 32


def test_3148():
    """Ensure correct extraction text of rotated text."""
    doc = pymupdf.open()
    page = doc.new_page()
    rect = pymupdf.Rect(100, 100, 300, 300)
    text = (
        "rotation 0 degrees",
        "rotation 90 degrees",
        "rotation 180 degrees",
        "rotation 270 degrees",
    )
    degrees = (0, 90, 180, 270)
    delta = (2, 2, -2, -2)
    cells = pymupdf.make_table(rect, cols=3, rows=4)
    for i in range(3):
        for j in range(4):
            page.draw_rect(cells[j][i])
            k = (i + j) % 4
            page.insert_textbox(cells[j][i] + delta, text[k], rotate=degrees[k])
    #doc.save(os.path.normpath(f'{__file__}/../../tests/test_3148.pdf'))
    tabs = page.find_tables()
    if util._use_layout() and util._use_4llm():
        assert len(tabs.tables) == 0
    else:
        tab = tabs[0]
        for extract in tab.extract():
            for item in extract:
                item = item.replace("\n", " ")
                assert item in text


def test_3179():
    """Test correct separation of multiple tables on page."""
    filename = os.path.join(scriptdir, "resources", "test_3179.pdf")
    doc = pymupdf.open(filename)
    page = doc[0]
    tabs = page.find_tables()
    assert len(tabs.tables) == 3


def test_battery_file():
    """Tests correctly ignoring non-table suspects.

    Earlier versions erroneously tried to identify table headers
    where there existed no table at all.
    """
    filename = os.path.join(scriptdir, "resources", "battery-file-22.pdf")
    doc = pymupdf.open(filename)
    page = doc[0]
    tabs = page.find_tables()
    assert len(tabs.tables) == 0


def test_markdown():
    """Confirm correct markdown output."""
    filename = os.path.join(scriptdir, "resources", "strict-yes-no.pdf")
    doc = pymupdf.open(filename)
    page = doc[0]
    tab = page.find_tables(strategy="lines_strict")[0]
    md_expected = (
        "|Header1|Header2|Header3|\n"
        "|---|---|---|\n"
        "|Col11<br>Col12|Col21<br>Col22|Col31<br>Col32<br>Col33|\n"
        "|Col13|Col23|Col34<br>Col35|\n"
        "|Col14|Col24|Col36|\n"
        "|Col15|Col25<br>Col26||\n\n"
    )


    md = tab.to_markdown()
    assert md == md_expected, f'Incorrect md:\n{textwrap.indent(md, "    ")}'


def test_paths_param():
    """Confirm acceptance of supplied vector graphics list."""
    filename = os.path.normpath(f'{__file__}/../../tests/resources/strict-yes-no.pdf')
    doc = pymupdf.open(filename)
    page = doc[0]
    tabs = page.find_tables(paths=[])  # will cause all tables are missed
    if util._use_layout():
        # Looks like layout does not behave like non-layout here.
        expected = [
                    [
                        ['Header1', '', 'Header2', None, 'Header3'],
                        ['Col11', '', 'Col21', None, 'Col31'],
                        ['Col12', '', 'Col22', None, 'Col32'],
                        ['', '', '', '', 'Col33'],
                        ['Col13', '', 'Col23', None, 'Col34'],
                        ['', '', '', '', 'Col35'],
                        ['Col14', '', 'Col24', None, 'Col36'],
                        ['Col15', '', 'Col25', None, ''],
                        ['', '', 'Col26', None, ''],
                    ],
                ]
        _check_tables(expected, [table.extract() for table in tabs])
    else:
        assert tabs.tables == []


def test_boxes_param():
    """Confirm acceptance of supplied boxes list."""
    filename = os.path.join(scriptdir, "resources", "small-table.pdf")
    doc = pymupdf.open(filename)
    page = doc[0]
    paths = page.get_drawings()
    box0 = page.cluster_drawings(drawings=paths)[0]
    boxes = [box0]
    words = page.get_text("words")
    x_vals = [w[0] - 5 for w in words if w[4] in ("min", "max", "avg")]
    for x in x_vals:
        r = +box0
        r.x1 = x
        boxes.append(r)

    y_vals = sorted(set([round(w[3]) for w in words]))
    for y in y_vals[:-1]:  # skip last one to avoid empty row
        r = +box0
        r.y1 = y
        boxes.append(r)

    tabs = page.find_tables(paths=[], add_boxes=boxes)
    if util._use_layout():
        expected = [
                    [
                        [b'Boiling Points \xc2\xb0C'.decode(), 'min', 'max', 'avg'],
                        ['Noble gases', '-269', '-62', '-170.5'],
                        ['Nonmetals', '-253', '4827', '414.1'],
                        ['Metalloids', '335', '3900', '741.5'],
                        ['Metals', '357', '>5000', '2755.9'],
                    ],
                ]
        _check_tables(expected, [tabs.tables[0].extract()])
    else:
        tab = tabs.tables[0]
        assert tab.extract() == [
            ["Boiling Points °C", "min", "max", "avg"],
            ["Noble gases", "-269", "-62", "-170.5"],
            ["Nonmetals", "-253", "4827", "414.1"],
            ["Metalloids", "335", "3900", "741.5"],
            ["Metals", "357", ">5000", "2755.9"],
        ]


def test_dotted_grid():
    """Confirm dotted lines are detected as gridlines."""
    filename = os.path.join(scriptdir, "resources", "dotted-gridlines.pdf")
    doc = pymupdf.open(filename)
    page = doc[0]
    tabs = page.find_tables()
    if util._use_layout():
        expected = [
                    [
                        ['REGIONE', "PROVINCIA/\nCITTA'\nMETROPOLITANA", 'COMUNE', 'NUMERO\nCOMUNI', 'COMUNI\nCAPOLUOGO\n(CAP)', 'COMUNI\nSUPERIORI\n15.000\nabitanti\n(SUP)', 'COMUNI\nPARI O\nINFERIORI\n15.000\nabitanti\n(INF)', 'COMUNI AL\nRINNOVO PER\nMOTIVI DIVERSI\nDA SCADENZA\nNATURALE (*)', 'COMUNI\nSCIOLTI AL\nRINNOVO PER\nSCADENZA\nNATURALE (#)', 'POPOLAZIONE\nal 31/12/2021\nD.P.R. 20/01/2023', 'SEZIONI\nRilevazione al\n31/12/2023', 'ELETTORI\nRilevazione al\n31/12/2023'],
                        ['', '', 'CORVARA', '1', '', '', 'INF', '', '', '206', '1', '510'],
                        ['', '', 'FARINDOLA', '1', '', '', 'INF', '', '', '1.357', '2', '1.578'],
                        ['', '', 'LETTOMANOPPELLO', '1', '', '', 'INF', '', '', '2.713', '3', '2.710'],
                        ['', '', 'MONTEBELLO DI BERTONA', '1', '', '', 'INF', '', '', '883', '2', '1.139'],
                        ['', '', 'MONTESILVANO', '1', '', 'SUP', '', '', '', '53.402', '52', '44.600'],
                        ['', '', 'MOSCUFO', '1', '', '', 'INF', '', '', '3.092', '3', '2.851'],
                        ['', '', 'ROSCIANO', '1', '', '', 'INF', '', '', '4.038', '6', '3.697'],
                        ['', '', 'SALLE', '1', '', '', 'INF', '', '', '270', '1', '698'],
                        ['', '', 'VICOLI', '1', '', '', 'INF', '', '', '381', '1', '495'],
                        ['', 'Totale', '', '17', '1', '2', '15', '0', '0', '209.303', '267', '185.620'],
                        ['', '', '', '', '', '', '', '', '', '', '', ''],
                        ['', 'TERAMO', '', '', '', '', '', '', '', '', '', ''],
                        ['', '', 'ANCARANO', '1', '', '', 'INF', '', '', '1.811', '2', '1.620'],
                        ['', '', 'ARSITA', '1', '', '', 'INF', '', '', '756', '1', '874'],
                        ['', '', 'ATRI', '1', '', '', 'INF', '*', '', '10.064', '14', '9.986'],
                        ['', '', 'CAMPLI', '1', '', '', 'INF', '', '', '6.630', '11', '6.568'],
                        ['', '', 'CANZANO', '1', '', '', 'INF', '', '', '1.794', '3', '1.653'],
                        ['', '', 'CASTIGLIONE MESSER RAIMONDO', '1', '', '', 'INF', '', '', '2.052', '4', '1.917'],
                        ['', '', 'CELLINO ATTANASIO', '1', '', '', 'INF', '', '', '2.274', '3', '2.531'],
                        ['', '', 'CERMIGNANO', '1', '', '', 'INF', '', '', '1.459', '3', '1.839'],
                        ['', '', 'COLLEDARA', '1', '', '', 'INF', '', '', '2.097', '4', '2.281'],
                        ['', '', 'CORROPOLI', '1', '', '', 'INF', '', '', '5.108', '5', '4.467'],
                        ['', '', 'FANO ADRIANO', '1', '', '', 'INF', '', '', '257', '2', '277'],
                        ['', '', 'GIULIANOVA', '1', '', 'SUP', '', '', '', '23.442', '23', '21.806'],
                        ['', '', 'MONTEFINO', '1', '', '', 'INF', '', '', '967', '2', '915'],
                        ['', '', "MORRO D'ORO", '1', '', '', 'INF', '', '', '3.560', '3', '3.232'],
                        ['', '', "MOSCIANO SANT'ANGELO", '1', '', '', 'INF', '', '', '9.088', '9', '8.365'],
                        ['', '', "PENNA SANT'ANDREA", '1', '', '', 'INF', '', '', '1.635', '2', '1.778'],
                        ['', '', 'PINETO', '1', '', '', 'INF', '', '#', '14.538', '11', '13.363'],
                        ['', '', 'ROCCA SANTA MARIA', '1', '', '', 'INF', '', '', '477', '1', '537'],
                        ['', '', "SANT'EGIDIO ALLA VIBRATA", '1', '', '', 'INF', '', '', '9.804', '7', '8.244'],
                        ['', '', "SANT'OMERO", '1', '', '', 'INF', '', '', '5.112', '7', '4.767'],
                        ['', '', 'TORANO NUOVO', '1', '', '', 'INF', '', '', '1.490', '2', '1.280'],
                        ['', '', 'TORRICELLA SICURA', '1', '', '', 'INF', '', '', '2.460', '4', '2.658'],
                        ['', '', 'TOSSICIA', '1', '', '', 'INF', '', '#', '1.258', '3', '1.388'],
                        ['', 'Totale', '', '23', '0', '1', '22', '1', '2', '108.133', '126', '102.346'],
                        ['', '', '', '', '', '', '', '', '', '', '', ''],
                        ['BRUZZO', '', '', '98', '1', '3', '95', '2', '2', '424.264', '537', '405.785'],
                    ],
                ]
        _check_tables(expected, [table.extract() for table in tabs])
    else:
        assert len(tabs.tables) == 3  # must be 3 tables
        t0, t1, t2 = tabs  # extract them
        # check that they have expected dimensions
        assert t0.row_count, t0.col_count == (11, 12)
        assert t1.row_count, t1.col_count == (25, 11)
        assert t2.row_count, t2.col_count == (1, 10)


def test_4017():
    path = os.path.normpath(f"{__file__}/../../tests/resources/test_4017.pdf")
    with pymupdf.open(path) as document:
        page = document[0]

        tables = page.find_tables(add_lines=None)
        print(f"{len(tables.tables)=}.")
        tables_text = list()
        print(f'    [')
        for i, table in enumerate(tables):
            #print(f"## {i=}.")
            t = table.extract()
            print(f'        [')
            for tt in t:
                print(f"            {tt},")
            print(f'        ],')
        print(f'    ]')
        
        tables2 = [table.extract() for table in tables]

        # 2024-11-29: expect current incorrect output for last two tables.

        if util._use_layout():
        
            tables2_expected = [
                        [
                            ['Class A/B Overcollateralization', '131.44%', '>=', '122.60%', '', 'PASS', ],
                            [None, None, None, None, None, 'PASS', ],
                            ['Class D Overcollateralization', '112.24%', '>=', '106.40%', '', 'PASS', ],
                            [None, None, None, None, None, 'PASS', ],
                            ['Event of Default', '156.08%', '>=', '102.50%', '', 'PASS', ],
                            [None, None, None, None, None, 'PASS', ],
                            ['Class A/B Interest Coverage', 'N/A', '>=', '120.00%', '', 'N/A', ],
                            [None, None, None, None, None, 'N/A', ],
                            ['Class D Interest Coverage', 'N/A', '>=', '105.00%', '', 'N/A', ],
                        ],
                        [
                            ["Moody's Maximum Rating Factor Test", '2,577', '<=', '3,250', '', 'PASS', '2,581', ],
                            [None, None, None, None, None, 'PASS', None, ],
                            ['Minimum Floating Spread', '3.5006%', '>=', '2.0000%', '', 'PASS', '3.4871%', ],
                            [None, None, None, None, None, 'PASS', None, ],
                            ['Minimum Weighted Average S&P Recovery\nRate Test', '40.50%', '>=', '40.00%', '', 'PASS', '40.40%', ],
                            [None, None, None, None, None, 'PASS', None, ],
                            ['Weighted Average Life', '4.83', '<=', '9.00', '', 'PASS', '4.92', ],
                        ],
                        [
                            ['Issuer', 'OCP CLO 2024-32, LTD.', '', '', 'Count', '', '', 'Current', ],
                            ['Co-Issuer', 'OCP CLO 2024-32 LLC', 'Delayed Draw Loan', '', '1', '', '', '65,000.00', ],
                            ['Collateral Trustee', 'Citibank N.A.', 'Revolving Loan', '', '0', '', '', '0.00', ],
                            ['Collateral Manager', 'Onex Credit Partners, LLC', 'Term Loan', '', '293', '', '', '374,868,985.42', ],
                            ['Rating Agencies\nCollateral Administrator', 'S&P\nSiepe LLC', 'Miscellaneous Information', None, None, None, None, '', ],
                            ['Relationship Manager', 'Sabrina Schmidt', 'Aggregate Principal Balance', None, '', '', '', '386,033,985.42', ],
                            ['', 'sschmidt@siepe.com', 'Principal Cash', '', '', '', '', '12,815,941.62', ],
                            ['', '281-870-4754', 'PFAI', '', '', '', '', '727,576.24', ],
                            ['Closing Date', '04/23/2024', 'Totals', '', '', '', '', '399,577,503.28', ],
                            ['First Payment Date', '10/23/2024', '', '', '', '', '', '', ],
                            ['Reinvestment Period\nEffective Date', '04/23/2024 - 04/23/2029\n04/25/2024', 'Account Balances', None, '', '', '', '', ],
                            ['Next Payment Date\nPrior Payment Date', '10/23/2024\n-', 'Principal Cash\nInterest Cash', '', '', '', '', '12,815,941.62\n13,000,090.90', ],
                            ['Collection Period', '04/23/2024 - 10/08/2024', '', '', '', '', '', '', ],
                        ],
                        [
                            ['Notes', 'Original Balance', 'Current Balance', 'Spread', 'Coupon', 'Interest', ],
                            ['Class A-1 Notes', '256,000,000', '256,000,000', '1.52000%', '6.82458%', '8,881,053.44', ],
                            ['Class A-2 Notes', '16,000,000', '16,000,000', '1.72000%', '7.02458%', '571,332.51', ],
                            ['Class B-1 Notes', '24,000,000', '24,000,000', '2.00000%', '7.30458%', '891,158.76', ],
                            ['Class B-2 Notes', '8,000,000', '8,000,000', '5.84100%', '5.84100%', '233,640.00', ],
                            ['Class C Notes', '24,000,000', '24,000,000', '2.50000%', '7.80458%', '952,158.76', ],
                            ['Class D-1 Notes', '24,000,000', '24,000,000', '3.75000%', '9.05458%', '1,104,658.76', ],
                            ['Class D-2 Notes', '4,000,000', '4,000,000', '9.05000%', '9.05000%', '181,000.00', ],
                            ['Class E Notes', '12,000,000', '12,000,000', '6.76000%', '12.06458%', '735,939.38', ],
                            ['', '368,000,000.00', '368,000,000.00', '', '', '13,550,941.61', ],
                        ],
                    ]
            
            _check_tables(tables2_expected, tables2)
        
        else:
            expected_a = [
                ["Class A/B Overcollateralization", "131.44%", ">=", "122.60%", "", "PASS"],
                [None, None, None, None, None, "PASS"],
                ["Class D Overcollateralization", "112.24%", ">=", "106.40%", "", "PASS"],
                [None, None, None, None, None, "PASS"],
                ["Event of Default", "156.08%", ">=", "102.50%", "", "PASS"],
                [None, None, None, None, None, "PASS"],
                ["Class A/B Interest Coverage", "N/A", ">=", "120.00%", "", "N/A"],
                [None, None, None, None, None, "N/A"],
                ["Class D Interest Coverage", "N/A", ">=", "105.00%", "", "N/A"],
            ]
            assert tables[-2].extract() == expected_a

            expected_b = [
                [
                    "Moody's Maximum Rating Factor Test",
                    "2,577",
                    "<=",
                    "3,250",
                    "",
                    "PASS",
                    "2,581",
                ],
                [None, None, None, None, None, "PASS", None],
                [
                    "Minimum Floating Spread",
                    "3.5006%",
                    ">=",
                    "2.0000%",
                    "",
                    "PASS",
                    "3.4871%",
                ],
                [None, None, None, None, None, "PASS", None],
                [
                    "Minimum Weighted Average S&P Recovery\nRate Test",
                    "40.50%",
                    ">=",
                    "40.00%",
                    "",
                    "PASS",
                    "40.40%",
                ],
                [None, None, None, None, None, "PASS", None],
                ["Weighted Average Life", "4.83", "<=", "9.00", "", "PASS", "4.92"],
            ]
            assert tables[-1].extract() == expected_b


def test_md_styles():
    """Test output of table with MD-styled cells."""
    filename = os.path.normpath(f'{__file__}/../../tests/resources/test-styled-table.pdf')
    doc = pymupdf.open(filename)
    page = doc[0]
    tabs = page.find_tables()[0]
    if util._use_layout():
        text = textwrap.dedent('''
                |Column 1|Column 2|Column 3|
                |---|---|---|
                |Zelle (0,0)|**Bold (0,1)**|Zelle (0,2)|
                |~~Strikeout (1,0), Zeile 1~~<br>~~Hier kommt Zeile 2.~~|Zelle (1,1)|~~Strikeout (1,2)~~|
                |**`Bold-monospaced`**<br>**`(2,0)`**|_Italic (2,1)_|**_Bold-italic_**<br>**_(2,2)_**|
                |Zelle (3,0)|~~**Bold-strikeout**~~<br>~~**(3,1)**~~|Zelle (3,2)|
                
                ''').lstrip()
    else:
        text = """|Column 1|Column 2|Column 3|\n|---|---|---|\n|Zelle (0,0)|**Bold (0,1)**|Zelle (0,2)|\n|~~Strikeout (1,0), Zeile 1~~<br>~~Hier kommt Zeile 2.~~|Zelle (1,1)|~~Strikeout (1,2)~~|\n|**`Bold-monospaced`**<br>**`(2,0)`**|_Italic (2,1)_|**_Bold-italic_**<br>**_(2,2)_**|\n|Zelle (3,0)|~~**Bold-strikeout**~~<br>~~**(3,1)**~~|Zelle (3,2)|\n\n"""
    print(f'text:\n{text!r}')
    print(f'tabs.to_markdown():\n{tabs.to_markdown()!r}')
    assert tabs.to_markdown() == text


def _make_marker_table_doc(marker):
    """Build a 1-page doc with a small drawn table whose cells embed `marker`."""
    doc = pymupdf.open()
    page = doc.new_page(width=360, height=220)
    rect = pymupdf.Rect(40, 40, 320, 180)
    cells = pymupdf.make_table(rect, rows=2, cols=2)
    for row_index, row in enumerate(cells):
        for col_index, cell in enumerate(row):
            page.draw_rect(cell)
            page.insert_textbox(
                cell,
                f"{marker}-{row_index}{col_index}",
                align=pymupdf.TEXT_ALIGN_CENTER,
            )
    page.clean_contents()
    doc.save(os.path.normpath(f'{__file__}/../../tests/test_tables_marker_table_doc{marker}.pdf'))
    return doc


def test_table_extract_stable_after_second_find_tables():
    """Regression test for the stale-CHARS bug.

    find_tables() snapshots table._chars right after each call so that an
    already-returned Table's extract() cannot silently pick up a later,
    unrelated find_tables() call's live (ContextVar-backed) CHARS content.
    """
    doc1 = _make_marker_table_doc("PAGE1")
    doc2 = _make_marker_table_doc("PAGE2")
    e = None
    try:
        table1 = doc1[0].find_tables(strategy="lines_strict")[0]
        first = table1.extract()

        # An unrelated find_tables() call on a different page/doc resets and
        # repopulates the shared CHARS state used during text extraction.
        doc2[0].find_tables(strategy="lines_strict")

        assert table1.extract() == first
        flat_text = " ".join(cell for row in first for cell in row if cell)
        assert "PAGE1" in flat_text  # guard against both-empty passes
        assert "PAGE2" not in flat_text
    except Exception as ee:
        e = ee
    finally:
        doc1.close()
        doc2.close()
    if util._use_layout():
        assert e
    else:
        assert not e


def test_find_tables_use_layout_true_without_layout_is_line_based():
    """use_layout=True (the default) must gracefully degrade to the pure
    line-based detection path when the optional layout wheel/model is not
    available: get_layout() becomes a no-op, page.layout_information stays
    None, and results must match use_layout=False exactly."""
    pdf_bytes = _make_find_tables_state_doc()
    doc = pymupdf.open("pdf", pdf_bytes)
    page = doc[0]
    original_get_layout_fn = pymupdf._get_layout
    pymupdf._get_layout = None  # simulate: pymupdf.layout wheel not installed
    try:
        tables_true = page.find_tables(strategy="lines_strict", use_layout=True)
        assert page.layout_information is None

        tables_false = page.find_tables(strategy="lines_strict", use_layout=False)

        assert len(tables_true.tables) == 1
        assert [t.extract() for t in tables_true] == [
            t.extract() for t in tables_false
        ]
        table = tables_true[0]
        assert table.row_count == 3
        assert table.col_count == 3
        assert table.extract()[1][1] == "r1c1"
    finally:
        pymupdf._get_layout = original_get_layout_fn
        doc.close()


def _make_overmerged_page():
    """A page whose line grid detects one tall body row that actually holds
    three record lines -- an under-segmented (over-merged) grid the refinement
    is meant to repair. Needs no layout, so it exercises the standalone benefit.
    """
    doc = pymupdf.open()
    page = doc.new_page(width=400, height=300)
    # 2-column grid: header row 100-120, a single tall body row 120-200.
    for y in (100, 120, 200):
        page.draw_line((100, y), (300, y))
    for x in (100, 200, 300):
        page.draw_line((x, 100), (x, 200))
    page.insert_text((130, 114), "A")
    page.insert_text((230, 114), "B")
    # Three record lines crammed into the one body row.
    for i, y in enumerate((140, 160, 180), start=1):
        page.insert_text((130, y), str(i))
        page.insert_text((230, y), str(i * 10))
    return doc, page


def test_refine_grid_splits_overmerged_body():
    """refine_grid() splits an over-merged body row into one row per record.

    *** PyMuPDF extension (opt-in grid refinement). ***
    """
    doc, page = _make_overmerged_page()
    try:
        grid = [
            [[100, 100, 200, 120], [200, 100, 300, 120]],  # header row
            [[100, 120, 200, 200], [200, 120, 300, 200]],  # one over-merged body row
        ]
        refined = pymupdf.table.refine_grid(page, grid, header_row_count=1)
        # header kept, body row split into the three record rows
        assert len(grid) == 2  # input untouched
        assert len(refined) == 4
        assert refined[0] == grid[0]  # header preserved verbatim
        assert all(len(r) == 2 for r in refined)
    finally:
        doc.close()


def test_find_tables_refine_splits_rows_default_unchanged():
    """find_tables(refine=True) repairs the over-merged grid; the default result
    is unchanged -- refinement is strictly opt-in.

    *** PyMuPDF extension. ***
    """
    doc, page = _make_overmerged_page()
    try:
        default = page.find_tables(use_layout=False)
        refined = page.find_tables(use_layout=False, refine=True)
        assert len(default.tables) == 1
        assert len(refined.tables) == 1

        # Default detects the merged 2-row grid (unchanged behaviour).
        assert default.tables[0].row_count == 2
        assert default.tables[0].col_count == 2

        # refine=True splits the body into three record rows.
        t = refined.tables[0]
        assert t.row_count == 4
        assert t.col_count == 2
        assert t.extract() == [
            ["A", "B"],
            ["1", "10"],
            ["2", "20"],
            ["3", "30"],
        ]
    finally:
        doc.close()


def test_refine_repeated_leading_header_cuts_exact_signature():
    """A leading header row that recurs verbatim splits stacked tables."""
    rows = [
        ["First table", "", ""],
        ["Effective Date", "BI", "PD"],
        ["2024-01-01", "1", "2"],
        ["2024-02-01", "3", "4"],
        ["2024-03-01", "5", "6"],
        ["Second table", "", ""],
        [" effective   date ", "bi", "PD"],
        ["2023-01-01", "7", "8"],
        ["2023-02-01", "9", "10"],
        ["2023-03-01", "11", "12"],
    ]
    cuts = pymupdf.table._refine_repeated_leading_header_cuts
    assert cuts(rows, 2) == (6,)
    # The header finder is conservative: a title row above the header can leave it
    # reporting one header row, and the signature is still a leading row.
    assert cuts(rows, 1) == (6,)
    assert cuts(rows, 0) == (6,)
    # A two-column stack splits too: the rule reads the grid's own width.
    assert cuts([row[:2] for row in rows], 2) == (6,)


def test_refine_repeated_leading_header_cuts_rejects_body_and_short_segments():
    """Repeated body data and adjacent duplicate headers leave the table intact."""
    repeated_body = [
        ["Report", "", ""],
        ["Name", "Value", "Note"],
        ["a", "1", "x"],
        ["same", "record", "value"],
        ["b", "2", "y"],
        ["c", "3", "z"],
        ["d", "4", "w"],
        ["same", "record", "value"],
        ["e", "5", "q"],
        ["f", "6", "r"],
    ]
    adjacent_duplicate = [
        ["Name", "Value", "Note"],
        ["a", "1", "x"],
        ["b", "2", "y"],
        ["c", "3", "z"],
        ["Name", "Value", "Note"],
        ["Name", "Value", "Note"],
        ["d", "4", "w"],
        ["e", "5", "q"],
    ]
    # A two-row header, as on IRS form 940-B: the narrow sub-header under the
    # eight-column header recurs inside the one table.
    spanning_subheader = [
        ["State", "Reporting No.", "Payroll", "Rate period", "Rate", "Paid", "Due", "Total"],
        ["From-", "To-"],
        ["", "", "", "", "", "", "", ""],
        ["State agency"],
        ["Fax", "Mail to", "Other"],
        ["State", "Rate", "Taxable", "Rate", "Paid", "Due", "Total"],
        ["From-", "To-"],
        ["", "", "", "", "", "", "", ""],
    ]
    cuts = pymupdf.table._refine_repeated_leading_header_cuts
    # The repeated row is body data: it is not a leading row.
    assert cuts(repeated_body, 2) == ()
    # Two spanning cells do not carry an eight-column header's structure.
    assert cuts(spanning_subheader, 1) == ()
    # A repeated all-numeric leading row is data too.
    assert cuts([["1", "2"], ["a", "b"], ["1", "2"], ["c", "d"]], 1) == ()
    # Two header rows in a row are one header, not a cut.
    assert cuts(adjacent_duplicate, 1) == ()
    # A trailing repeat with no record under it is not a segment.
    assert cuts([["H", "H2"], ["a", "b"], ["H", "H2"]], 1) == ()


def test_find_tables_refine_splits_a_repeated_leading_header():
    """Two tables printed under one another are one grid; refine=True splits it.

    Nothing about a repeated header is union-specific, so the split applies
    whenever refine=True. The default path still reports the single grid.

    *** PyMuPDF extension. ***
    """
    # No "-" or "." in the cells: with quad corrections off (pymupdf4llm sets
    # this globally) such small glyphs are extracted as a line of their own.
    texts = [
        ["Date", "BI", "PD"],
        ["2024/01", "1", "2"],
        ["2024/02", "3", "4"],
        ["Date", "BI", "PD"],
        ["2023/01", "7", "8"],
        ["2023/02", "9", "10"],
    ]
    doc = pymupdf.open()
    page = doc.new_page(width=400, height=400)
    x_values = (60, 160, 230, 300)
    y0, row_height = 60, 22
    for row in range(len(texts) + 1):
        y = y0 + row * row_height
        page.draw_line((x_values[0], y), (x_values[-1], y))
    for x in x_values:
        page.draw_line((x, y0), (x, y0 + len(texts) * row_height))
    for row, values in enumerate(texts):
        for column, value in enumerate(values):
            page.insert_text(
                (x_values[column] + 4, y0 + row * row_height + 15), value
            )
    try:
        default = page.find_tables(use_layout=False).tables
        assert len(default) == 1
        assert default[0].row_count == 6

        refined = page.find_tables(use_layout=False, refine=True).tables
        assert len(refined) == 2, [t.extract() for t in refined]
        assert [t.extract() for t in refined] == [texts[:3], texts[3:]]
        # Each segment reports its own region, not the parent's.
        assert refined[0].bbox[3] <= refined[1].bbox[1] + 1
    finally:
        doc.close()


def _make_merged_header_page():
    """A page whose line grid detects a header cell that spans both body columns.

    The middle vertical divider is drawn only in the body (below the header
    separator), so the top row is one wide cell over two columns while each body
    row has two cells -- a merged header cell find_tables detects on its own.
    Needs no layout, so it exercises the standalone benefit.
    """
    doc = pymupdf.open()
    page = doc.new_page(width=400, height=300)
    for y in (100, 120, 140, 160):
        page.draw_line((100, y), (300, y))
    page.draw_line((100, 100), (100, 160))  # left border
    page.draw_line((300, 100), (300, 160))  # right border
    page.draw_line((200, 120), (200, 160))  # middle divider: body only
    page.insert_text((150, 114), "Merged Header")
    page.insert_text((120, 134), "a")
    page.insert_text((220, 134), "b")
    page.insert_text((120, 154), "c")
    page.insert_text((220, 154), "d")
    return doc, page


def test_resolve_spans_merged_header():
    """resolve_spans() surfaces a merged header cell as a colspan-2 SpanCell.

    *** PyMuPDF extension (opt-in span resolution). ***
    """
    doc, page = _make_merged_header_page()
    try:
        grid = [
            [[100, 100, 300, 120]],  # header spanning both columns
            [[100, 120, 200, 140], [200, 120, 300, 140]],
            [[100, 140, 200, 160], [200, 140, 300, 160]],
        ]
        placements = pymupdf.table.resolve_spans(page, grid)
        assert len(placements) == 3
        # header is one placement spanning both columns
        assert len(placements[0]) == 1
        head = placements[0][0]
        assert (head.colspan, head.rowspan) == (2, 1)
        assert head.bbox == (100.0, 100.0, 300.0, 120.0)
        assert "Merged Header" in head.text
        # resolve_spans leaves the HTML tag at its default; tagging td/th is the
        # caller's job (find_tables(refine=True) / the engine model builder).
        assert head.tag == "td"
        # body cells stay 1x1
        assert [(c.colspan, c.rowspan) for c in placements[1]] == [(1, 1), (1, 1)]
        assert [c.text for c in placements[2]] == ["c", "d"]
    finally:
        doc.close()


def test_find_tables_refine_exposes_placements_default_none():
    """find_tables(refine=True) attaches Table.placements with the colspan/rowspan
    structure; the default result exposes no placements and is otherwise unchanged.

    *** PyMuPDF extension. ***
    """
    doc, page = _make_merged_header_page()
    try:
        default = page.find_tables(use_layout=False)
        refined = page.find_tables(use_layout=False, refine=True)
        assert len(default.tables) == 1
        assert len(refined.tables) == 1

        # Default detects the merged-header grid but resolves no spans.
        dt = default.tables[0]
        assert (dt.row_count, dt.col_count) == (3, 2)
        assert dt.placements is None

        # refine=True exposes the header cell's colspan via .placements.
        t = refined.tables[0]
        assert t.placements is not None
        assert t.placements[0][0].colspan == 2
        assert t.placements[0][0].rowspan == 1
        assert [c.colspan for c in t.placements[1]] == [1, 1]
        # placements are tagged: the top header row is th, body rows are td.
        assert t.placements[0][0].tag == "th"
        assert [c.tag for c in t.placements[1]] == ["td", "td"]
        assert [c.tag for c in t.placements[2]] == ["td", "td"]
    finally:
        doc.close()


def test_find_tables_refine_to_html_merged_header():
    """find_tables(refine=True) + Table.to_html() serialize a merged header as a
    <th colspan=2>, with body rows as <td>.

    *** PyMuPDF extension (opt-in header tagging + HTML serialization). ***
    """
    doc, page = _make_merged_header_page()
    try:
        t = page.find_tables(use_layout=False, refine=True).tables[0]
        html = t.to_html()
        assert html == (
            "<table>"
            '<tr><th colspan="2">Merged Header</th></tr>'
            "<tr><td>a</td><td>b</td></tr>"
            "<tr><td>c</td><td>d</td></tr>"
            "</table>"
        )
    finally:
        doc.close()


def test_find_tables_refine_header_meta():
    """find_tables(refine=True) exposes the header meta (header_rows/section_rows)
    on the Table; the default path leaves the conservative defaults.

    *** PyMuPDF extension. ***
    """
    doc, page = _make_merged_header_page()
    try:
        default = page.find_tables(use_layout=False).tables[0]
        assert (default.header_rows, default.section_rows) == (0, ())

        t = page.find_tables(use_layout=False, refine=True).tables[0]
        assert isinstance(t.header_rows, int) and t.header_rows == 1
        assert isinstance(t.section_rows, tuple) and t.section_rows == ()
    finally:
        doc.close()


def test_table_to_html_fallback_flat():
    """Table.to_html() on a default (non-refined) table returns a well-formed,
    td-only flat <table> built from extract() -- no placements needed.

    *** PyMuPDF extension. ***
    """
    doc, page = _make_merged_header_page()
    try:
        t = page.find_tables(use_layout=False).tables[0]
        assert t.placements is None
        html = t.to_html()
        assert html.startswith("<table>") and html.endswith("</table>")
        assert "<th" not in html  # flat fallback is td-only
        assert html.count("<tr>") == t.row_count
        # every cell is a plain <td>; the merged header text lands in one cell
        assert "<td>Merged Header</td>" in html
        assert "<td>a</td>" in html and "<td>d</td>" in html
    finally:
        doc.close()


def test_render_table_html_section_row_collapse():
    """The core serializer collapses a section-label row (a lone centered label)
    to a single <th colspan=N>, and honours per-cell td/th tags + colspan.

    *** PyMuPDF extension (HTML serialization). ***
    """
    from pymupdf._table_headers import render_table_html
    from pymupdf.table import SpanCell

    def cell(text, colspan=1, rowspan=1, tag="td"):
        return SpanCell(bbox=None, text=text, colspan=colspan, rowspan=rowspan, tag=tag)

    rows = [
        [cell("Group", colspan=3, tag="th")],
        [cell(""), cell("Section", tag="th"), cell("")],  # centered section label
        [cell("x"), cell("1"), cell("2")],
    ]
    html = render_table_html(rows, section_header_rows=(1,))
    assert html == (
        "<table>"
        '<tr><th colspan="3">Group</th></tr>'
        '<tr><th colspan="3">Section</th></tr>'
        "<tr><td>x</td><td>1</td><td>2</td></tr>"
        "</table>"
    )
    # escaping (& < >) and <br/> line joins, quotes left literal
    assert render_table_html([[cell('a & b < c > "d"\nsecond')]]) == (
        '<table><tr><td>a &amp; b &lt; c &gt; "d"<br/>second</td></tr></table>'
    )


def _span_grid(rows):
    """A placement grid from rows of cell text or ``(text, colspan, rowspan)``."""
    from pymupdf.table import SpanCell

    return [
        [SpanCell(None, *((cell, 1, 1) if isinstance(cell, str) else cell)) for cell in row]
        for row in rows
    ]


def test_find_tables_refine_tags_leaf_labels_under_a_spanning_header():
    """The row naming the columns of a header cell that spans some of them joins
    the header: find_tables(refine=True) tags it th. The default result is
    unchanged.

    *** PyMuPDF extension (opt-in header rules). ***
    """
    from pymupdf._table_headers import extend_header_leaf_labels

    texts = [
        ["Product", "Availability", None],
        ["", "Online", "In store"],
        ["Laptop", "Yes", "No"],
        ["Phone", "No", "Yes"],
        ["Tablet", "Yes", "Yes"],
    ]
    doc = pymupdf.open()
    page = doc.new_page(width=400, height=300)
    x_values = (60, 160, 240, 320)
    y0, row_height = 60, 20
    y1 = y0 + len(texts) * row_height
    for row in range(len(texts) + 1):
        y = y0 + row * row_height
        page.draw_line((x_values[0], y), (x_values[-1], y))
    for x in (60, 160, 320):
        page.draw_line((x, y0), (x, y1))
    page.draw_line((240, y0 + row_height), (240, y1))  # no divider in the header row
    for row, values in enumerate(texts):
        for column, value in enumerate(values):
            if value:
                page.insert_text((x_values[column] + 4, y0 + row * row_height + 14), value)
    try:
        default = page.find_tables(use_layout=False).tables[0]
        assert (default.placements, default.header_rows) == (None, 0)
        assert default.extract() == texts

        t = page.find_tables(use_layout=False, refine=True).tables[0]
        assert t.header_rows == 2
        assert t.to_html() == (
            "<table>"
            '<tr><th>Product</th><th colspan="2">Availability</th></tr>'
            "<tr><th></th><th>Online</th><th>In store</th></tr>"
            "<tr><td>Laptop</td><td>Yes</td><td>No</td></tr>"
            "<tr><td>Phone</td><td>No</td><td>Yes</td></tr>"
            "<tr><td>Tablet</td><td>Yes</td><td>Yes</td></tr>"
            "</table>"
        )
    finally:
        doc.close()

    # A stub label spanning both header rows; an already named span is left alone.
    grid = _span_grid([
        [("Product", 1, 2), ("Units sold", 2, 1)],
        ["Online", "In store"],
        ["Laptop", "120", "45"],
        ["Phone", "300", "80"],
    ])
    assert extend_header_leaf_labels(grid, 1) == 2
    assert extend_header_leaf_labels(grid, 2) == 2


def test_header_leaf_labels_keep_a_numeric_body_row():
    """A record under a spanning header cell stays in the body: its blank/number/
    text shape repeats in the next row, or it puts a number under a column that
    already has a label.

    *** PyMuPDF extension (opt-in header rules). ***
    """
    from pymupdf._table_headers import extend_header_leaf_labels

    repeated_shape = _span_grid([
        ["Region", ("Revenue", 2, 1)],
        ["East", "10", "12"],
        ["West", "11", "13"],
    ])
    assert extend_header_leaf_labels(repeated_shape, 1) == 1
    number_under_label = _span_grid([
        ["Year", ("Sales", 2, 1)],
        ["2023", "North", "South"],
        ["2024", "10", "12"],
    ])
    assert extend_header_leaf_labels(number_under_label, 1) == 1


def test_header_leaf_labels_need_a_spanning_header_cell():
    """Without a header cell spanning more than one column but not all of them,
    the header is left alone even when the next row reads like labels.

    *** PyMuPDF extension (opt-in header rules). ***
    """
    from pymupdf._table_headers import extend_header_leaf_labels

    single_cells = _span_grid([
        ["Product", "Online", "In store"],
        ["", "units", "units"],
        ["Laptop", "120", "45"],
    ])
    assert extend_header_leaf_labels(single_cells, 1) == 1
    # A cell spanning every column is a title, not a group of columns.
    full_width_title = _span_grid([
        [("Units sold", 3, 1)],
        ["Product", "Online", "In store"],
        ["Laptop", "120", "45"],
    ])
    assert extend_header_leaf_labels(full_width_title, 1) == 1


def test_header_leaf_labels_never_take_the_last_row():
    """A header never takes the whole table: the single record row under a
    spanning header cell stays in the body.

    *** PyMuPDF extension (opt-in header rules). ***
    """
    from pymupdf._table_headers import extend_header_leaf_labels

    single_record = _span_grid([
        ["Product", ("Units sold", 2, 1)],
        ["Laptop", "120", "45"],
    ])
    assert extend_header_leaf_labels(single_record, 1) == 1


def _make_bordered_table(page, x0, y0, texts):
    """Draw a bordered 2x2 table (cells 100 wide, 20 tall) at (x0, y0), with the
    2x2 ``texts`` grid inserted into its cells; returns nothing (mutates page)."""
    x1, x2 = x0 + 100, x0 + 200
    y1, y2 = y0 + 20, y0 + 40
    for y in (y0, y1, y2):
        page.draw_line((x0, y), (x2, y))
    for x in (x0, x1, x2):
        page.draw_line((x, y0), (x, y2))
    for r, ry in enumerate((y0, y1)):
        for c, cx in enumerate((x0, x1)):
            page.insert_text((cx + 5, ry + 14), texts[r][c])


def test_find_tables_union_fuses_layout_grid_with_line_candidate():
    """find_tables(union=True) fuses the layout analyzer's GNN table grids with
    the line-based finder's candidates: a layout table with no matching line
    candidate is kept from its GNN grid, and a disjoint line-detected table is
    appended -- layout order first, then appended candidates.

    *** PyMuPDF extension (opt-in layout/candidate union). ***
    """
    import types

    doc = pymupdf.open()
    page = doc.new_page(width=500, height=500)
    # Table B: a real bordered 2x2 table the line finder detects (disjoint from A).
    _make_bordered_table(page, 80, 300, [["b00", "b01"], ["b10", "b11"]])
    try:
        # Table A: only a layout (GNN) grid, no drawn lines. Inject the raw layout
        # form union reads (return_raw=True shape): a "table" group whose
        # table_grid carries interior h_lines/v_lines offsets.
        grid_pred = types.SimpleNamespace(h_lines=[20.0], v_lines=[100.0])
        page.layout_information = [
            {
                "class_name": "table",
                "group_bbox": [80.0, 80.0, 280.0, 120.0],
                "table_grid": grid_pred,
            }
        ]
        tf = page.find_tables(use_layout=True, union=True)
        tables = tf.tables
        assert len(tables) == 2

        # A first (layout order): a 2x2 grid built from group_bbox + interior lines.
        a = tables[0]
        assert (a.row_count, a.col_count) == (2, 2)
        assert tuple(a.bbox) == (80.0, 80.0, 280.0, 120.0)
        a_cells = [[cell for cell in row.cells] for row in a.rows]
        assert a_cells[0][0] == (80.0, 80.0, 180.0, 100.0)
        assert a_cells[1][1] == (180.0, 100.0, 280.0, 120.0)

        # B appended after the layout table: the line-detected grid, extractable.
        b = tables[1]
        assert (b.row_count, b.col_count) == (2, 2)
        assert b.extract()[0][0] == "b00"
    finally:
        doc.close()


def test_find_tables_union_no_layout_degrades_to_line_candidates():
    """union=True degrades to the pure line-based candidates when the layout
    analyzer is unavailable: get_layout() is a no-op, layout_information stays
    None, there are no primary grids, so every line-detected table is appended --
    matching the plain line-based find_tables result.

    *** PyMuPDF extension. ***
    """
    doc = pymupdf.open()
    page = doc.new_page(width=400, height=400)
    _make_bordered_table(page, 80, 80, [["a", "b"], ["c", "d"]])
    original_get_layout_fn = pymupdf._get_layout
    pymupdf._get_layout = None  # simulate: pymupdf.layout wheel not installed
    try:
        union = page.find_tables(use_layout=True, union=True)
        assert page.layout_information is None

        line = page.find_tables(strategy="lines_strict", use_layout=False)
        assert len(union.tables) == 1
        # Same table as the pure line-based path, just routed through the union.
        assert [t.extract() for t in union.tables] == [t.extract() for t in line.tables]
        t = union.tables[0]
        assert (t.row_count, t.col_count) == (2, 2)
        assert t.extract()[0][0] == "a"
    finally:
        pymupdf._get_layout = original_get_layout_fn
        doc.close()


def _make_bordered_grid(page, bbox, texts):
    """Draw a uniformly divided grid with the same shape as ``texts``."""
    x0, y0, x1, y1 = bbox
    row_count = len(texts)
    col_count = len(texts[0])
    row_height = (y1 - y0) / row_count
    col_width = (x1 - x0) / col_count
    for row in range(row_count + 1):
        y = y0 + row * row_height
        page.draw_line((x0, y), (x1, y))
    for column in range(col_count + 1):
        x = x0 + column * col_width
        page.draw_line((x, y0), (x, y1))
    for row, values in enumerate(texts):
        for column, value in enumerate(values):
            if value:
                page.insert_text(
                    (
                        x0 + column * col_width + 5,
                        y0 + row * row_height + min(14, row_height - 3),
                    ),
                    value,
                )


def test_find_tables_union_forwards_virtual_lines_to_candidates():
    """Virtual raster-style rules reach the nested line finder in union mode."""
    doc = pymupdf.open()
    page = doc.new_page(width=400, height=400)
    for row, y in enumerate((100, 140)):
        for col, x in enumerate((80, 180)):
            page.insert_text((x + 8, y + 24), f"r{row}c{col}")
    page.layout_information = []
    lines = [
        ((80, y), (280, y)) for y in (100, 140, 180)
    ] + [
        ((x, 100), (x, 180)) for x in (80, 180, 280)
    ]
    try:
        tables = page.find_tables(
            use_layout=True,
            union=True,
            add_lines=lines,
        ).tables
        assert len(tables) == 1
        assert (tables[0].row_count, tables[0].col_count) == (2, 2)
        assert tables[0].extract()[1][1] == "r1c1"
    finally:
        doc.close()


def test_find_tables_union_rejects_multiline_single_row_panel():
    """A one-row partition around a whole picture is not emitted as a table."""
    doc = pymupdf.open()
    page = doc.new_page(width=500, height=500)
    _make_bordered_grid(
        page,
        (80, 80, 380, 240),
        [["left\naxis\nlabels", "right\naxis\nlabels"]],
    )
    page.layout_information = [
        {"class_name": "picture", "group_bbox": [80.0, 80.0, 380.0, 240.0]},
    ]
    try:
        assert page.find_tables(use_layout=True, union=True).tables == []
    finally:
        doc.close()


def test_find_tables_union_inside_picture_needs_table_shaped_text():
    """Inside a picture region a grid is admitted only on table-shaped text.

    The Layout model called the region a picture, so a line grid found almost
    entirely inside one is as likely to be a chart's rules as a table. A chart
    labels its two axes, so its text sits in exactly one row and one column;
    a table -- even a sparse matrix of scattered marks -- has a header row and a
    label column that are each at least half full. Outside a picture nothing
    changes.
    """
    picture = [{"class_name": "picture", "group_bbox": [120.0, 80.0, 440.0, 360.0]}]
    # Chart shape: only the first row and the first column carry text.
    axes = [
        ["", "x0", "x1", "x2"],
        ["y0", "", "", ""],
        ["y1", "", "", ""],
        ["y2", "", "", ""],
    ]
    dense = [["a0", "b0", "c0"], ["a1", "b1", "c1"]]
    # Sparse matrix: header row, label column and a few scattered marks.
    matrix = [
        ["use", "z1", "z2", "z3", "z4", "z5"],
        ["r1", "P", "P", "", "", ""],
        ["r2", "P", "P", "", "", ""],
        ["r3", "", "", "", "", ""],
        ["r4", "", "", "", "", ""],
        ["r5", "", "", "", "", ""],
    ]

    def find(texts, bbox, layout):
        doc = pymupdf.open()
        page = doc.new_page(width=500, height=500)
        _make_bordered_grid(page, bbox, texts)
        page.layout_information = list(layout)
        try:
            return page.find_tables(use_layout=True, union=True).tables
        finally:
            doc.close()

    assert find(axes, (160, 160, 400, 300), picture) == []
    assert len(find(axes, (160, 160, 400, 300), [])) == 1  # only the picture gates it

    tables = find(dense, (160, 180, 380, 240), picture)
    assert len(tables) == 1
    assert (tables[0].row_count, tables[0].col_count) == (2, 3)
    assert tables[0].extract()[1][2] == "c1"

    tables = find(matrix, (140, 140, 420, 320), picture)
    assert len(tables) == 1
    assert (tables[0].row_count, tables[0].col_count) == (6, 6)
    assert tables[0].extract()[1][1] == "P"


def test_find_tables_union_keeps_a_table_holding_a_picture_in_one_cell():
    """A table larger than the picture contains it and keeps the ordinary rule."""
    doc = pymupdf.open()
    page = doc.new_page(width=500, height=500)
    # A 200x200 grid whose upper-left cell is the picture; the right column has text.
    page.draw_rect((100, 100, 300, 300))
    page.draw_line((100, 200), (300, 200))
    page.draw_line((200, 100), (200, 300))
    page.insert_text((210, 130), "right top")
    page.insert_text((210, 230), "right bottom")
    page.insert_text((110, 230), "left bottom")
    page.layout_information = [
        {"class_name": "picture", "group_bbox": [100.0, 100.0, 200.0, 200.0]},
    ]
    try:
        tables = page.find_tables(use_layout=True, union=True).tables
        assert len(tables) == 1
        assert (tables[0].row_count, tables[0].col_count) == (2, 2)
        assert tables[0].extract()[0][1] == "right top"
    finally:
        doc.close()


def test_find_tables_union_keeps_one_coherent_table_group_without_content_support():
    """One Layout table group is retained; ownership is not a rejection gate."""
    import types

    doc = pymupdf.open()
    page = doc.new_page(width=500, height=500)
    _make_bordered_grid(
        page,
        (80, 80, 380, 240),
        [["left\naxis\nlabels", "right\naxis\nlabels"]],
    )
    page.layout_information = [
        {
            "class_name": "table",
            "group_bbox": [80.0, 80.0, 380.0, 240.0],
            "table_grid": types.SimpleNamespace(
                h_lines=[50.0, 100.0],
                v_lines=[150.0],
            ),
        }
    ]
    try:
        tables = page.find_tables(use_layout=True, union=True).tables
        assert len(tables) == 1
        assert (tables[0].row_count, tables[0].col_count) == (1, 2)
    finally:
        doc.close()


def test_5175():
    """lines_strict: an opaque fill+stroke rectangle whose stroke has the same
    color as its fill draws no visible line and must not add a phantom row."""

    def make_page(doc, color):
        page = doc.new_page(width=600, height=350)
        xs, ys = [50, 200, 300, 400, 500], [50, 100, 150, 200]
        for x in xs:
            page.draw_line((x, ys[0]), (x, ys[-1]), color=(0, 0, 0), width=0.5)
        for y in ys:
            page.draw_line((xs[0], y), (xs[-1], y), color=(0, 0, 0), width=0.5)
        for row in range(3):
            for col in range(4):
                page.insert_text(
                    (xs[col] + 10, ys[row] + 25), f"{row+1}:{col+1}", fontsize=10
                )
        page.draw_rect((301, 185, 313, 198), color=color, fill=(1, 1, 1), width=1)
        return page

    doc = pymupdf.open()
    # same-colored (invisible) border: ignored like a fill-only rectangle
    page = make_page(doc, (1, 1, 1))
    tables = page.find_tables(strategy="lines_strict", use_layout=False).tables
    assert len(tables) == 1
    assert (tables[0].row_count, tables[0].col_count) == (3, 4)

    # contrasting (visible) border: still contributes lines
    page = make_page(doc, (0, 0, 0))
    tables = page.find_tables(strategy="lines_strict", use_layout=False).tables
    assert len(tables) == 1
    assert tables[0].row_count == 4
    doc.close()


def test_5241():
    """Ensure that 'to_pandas()' leaves column headers untouched."""
    if platform.system() == 'Windows' and sys.maxsize.bit_length()+1 == 32:
        print(f'test_5241(): not running on win-x32 because pandas not available.')
        return
    if os.environ.get('PYODIDE_ROOT'):
        print('test_5241(): not running on Pyodide - pandas not available.')
        return
    doc = pymupdf.open()
    page = doc.new_page()
    page.draw_rect([50, 50, 200, 100])
    page.draw_line([50, 75], [200, 75])
    page.draw_line([125, 50], [125, 100])
    page.insert_text([60, 65], "Total")
    page.insert_text([135, 65], "Total")
    page.insert_text([60, 90], "10")
    page.insert_text([135, 90], "20")

    tabs = page.find_tables()
    tab = tabs[0]
    names_before = list(tab.header.names)
    tab.to_pandas()
    names_after = list(tab.header.names)
    assert names_before == names_after, "Column headers changed by to_pandas()"



def test_5198():
    doc = pymupdf.open()
    page = doc.new_page(width=595, height=842)
    x0, y0, x1, y1, xm, ym = 72, 72, 472, 152, 272, 112
    for a, b in [((x0, y0), (x1, y0)), ((x0, ym), (x1, ym)), ((x0, y1), (x1, y1)),
                 ((x0, y0), (x0, y1)), ((xm, y0), (xm, y1)), ((x1, y0), (x1, y1))]:
        page.draw_line(a, b)
    for text, point in [("P for interaction", (80, 100)), ("Cooking fuel type", (280, 100)),
                         ("0.74", (80, 140)), ("12.5 mg", (280, 140))]:
        page.insert_text(point, text, fontsize=11)

    print()
    items = [t.extract() for t in page.find_tables().tables]
    print(f'{items=}')
    
    items2 = [w[4] for w in page.get_text("words")]
    print(f'{items2=}')
    if util._use_layout():
        assert items == [[['P for interaction', '', 'Cooking fuel type'], ['0.74', '', '12.5 mg']]]
        assert items2 == ['P', 'for', 'interaction', 'Cooking', 'fuel', 'type', '0.74', '12.5', 'mg']
    else:
        assert items == [[['P for interaction', 'Cooking fuel type'], ['0.74', '12.5 mg']]]
        assert items2 == ['P', 'for', 'interaction', 'Cooking', 'fuel', 'type', '0.74', '12.5', 'mg']


def _make_5311_pdf(rotate):
    """Issue #5311 page: a footer form draws two 6pt text lines, each on an
    opaque white background strip (fill only, no stroke), on a /Rotate page."""
    text = "Lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod"
    form_stream = (
        "q 1 1 1 rg 0 7.5 304.122 6 re f* Q\n"
        f"BT /F0 6 Tf 0 0 0 rg 1 0 0 1 0 8.742 Tm ({text}) Tj ET\n"
        "q 1 1 1 rg 0 0 313.464 6 re f* Q\n"
        f"BT /F0 6 Tf 0 0 0 rg 1 0 0 1 0 1.242 Tm ({text}) Tj ET\n"
    )
    doc = pymupdf.open()
    page = doc.new_page(width=595.3, height=841.9)
    desc = doc.get_new_xref()
    doc.update_object(
        desc,
        "<</Type/FontDescriptor/FontName/Helvetica-Oblique/Flags 32"
        "/FontBBox[-170 -225 1116 931]/ItalicAngle -12/Ascent 718"
        "/Descent -207/CapHeight 718/StemV 88>>",
    )
    font = doc.get_new_xref()
    doc.update_object(
        font,
        "<</Type/Font/Subtype/Type1/BaseFont/Helvetica-Oblique"
        f"/Encoding/WinAnsiEncoding/FontDescriptor {desc} 0 R>>",
    )
    form = doc.get_new_xref()
    doc.update_object(
        form,
        "<</Type/XObject/Subtype/Form/BBox[0 0 595.3 841.9]"
        f"/Resources<</Font<</F0 {font} 0 R>>>>>>",
    )
    doc.update_stream(form, form_stream.encode())
    res = doc.get_new_xref()
    doc.update_object(res, f"<</XObject<</Fm4 {form} 0 R>>>>")
    doc.xref_set_key(page.xref, "Resources", f"{res} 0 R")
    content = doc.get_new_xref()
    doc.update_object(content, "<<>>")
    doc.update_stream(content, b"q 0 1 -1 0 579.4 370 cm /Fm4 Do Q")
    doc.xref_set_key(page.xref, "Contents", f"{content} 0 R")
    page.set_rotation(rotate)
    return doc.tobytes()


def test_5311():
    """White background strips behind text are invisible: no phantom table."""
    for rotate in (0, 90):
        doc = pymupdf.open("pdf", _make_5311_pdf(rotate))
        tables = doc[0].find_tables(use_layout=False).tables
        assert tables == [], f"rotate={rotate}: {[t.bbox for t in tables]}"
        doc.close()


def test_5311_white_fills_on_a_visible_backdrop():
    """A white fill is only ignored if nothing else touches it.

    White cells (1pt apart) or white rules drawn over a dark vector fill, a
    wide dark stroke or a dark image still form the table: the backdrop makes
    their edges visible, also on a rotated page and when the caller passes only
    the white paths. The same white cells on the bare white page draw nothing."""
    area = pymupdf.Rect(100, 200, 460, 380)
    dark = (0.15, 0.2, 0.45)
    w, h = area.width / 3, area.height / 3

    def make_page(doc, backdrop, rules=False, rotate=0):
        page = doc.new_page(width=595, height=842)
        if backdrop == "vector":
            page.draw_rect(area, color=None, fill=dark)
        elif backdrop == "stroke":  # get_drawings() rect has no stroke width
            # centerline on the left table border, so it adds no column
            page.draw_line(area.tl, area.bl, color=dark, width=2 * area.width)
        elif backdrop == "image":
            pix = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 36, 18), False)
            pix.set_rect(pix.irect, tuple(int(v * 255) for v in dark))
            page.insert_image(area, pixmap=pix, keep_proportion=False)
        if rules:
            for k in range(4):
                y, x = area.y0 + k * h, area.x0 + k * w
                page.draw_rect((area.x0, y - 0.5, area.x1, y + 0.5), color=None, fill=(1, 1, 1))
                page.draw_rect((x - 0.5, area.y0, x + 0.5, area.y1), color=None, fill=(1, 1, 1))
        for row in range(3):
            for col in range(3):
                x0, y0 = area.x0 + col * w, area.y0 + row * h
                if not rules:
                    page.draw_rect((x0 + 1, y0 + 1, x0 + w - 1, y0 + h - 1), color=None, fill=(1, 1, 1))
                page.insert_text((x0 + 8, y0 + 25), f"r{row}c{col}", fontsize=11, color=(0.5, 0.5, 0.5))
        page.set_rotation(rotate)
        return page

    def shapes(tables):
        return [(t.row_count, t.col_count) for t in tables]

    doc = pymupdf.open()
    for backdrop in ("vector", "stroke", "image"):
        page = make_page(doc, backdrop)
        assert shapes(page.find_tables(use_layout=False)) == [(3, 3)], backdrop
        page = make_page(doc, backdrop, rules=True)
        tables = page.find_tables(strategy="lines_strict", use_layout=False)
        assert shapes(tables) == [(3, 3)], backdrop
    page = make_page(doc, "image", rotate=90)
    assert shapes(page.find_tables(use_layout=False)) == [(3, 3)]
    page = make_page(doc, "vector", rules=True)
    whites = [p for p in page.get_drawings() if p["fill"] == (1, 1, 1)]
    tables = page.find_tables(strategy="lines_strict", use_layout=False, paths=whites)
    assert shapes(tables) == [(3, 3)]
    assert make_page(doc, None).find_tables(use_layout=False).tables == []
    doc.close()
