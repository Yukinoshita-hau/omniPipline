import pytest

from src.table_cell import TableCell, TableData
from src.table_validator import TableValidator


@pytest.fixture
def validator():
    return TableValidator()


def make_cell(
    row: int,
    col: int,
    row_span: int = 1,
    col_span: int = 1
) -> TableCell:

    return TableCell(
        text="test",
        row_index=row,
        column_index=col,
        row_span=row_span,
        column_span=col_span
    )


def make_table(
    cells: list[TableCell],
    rows: int = 4,
    cols: int = 4
) -> TableData:

    return TableData(
        cells=cells,
        row_count=rows,
        column_count=cols
    )


@pytest.mark.parametrize(
    "rows, cols, expected",
    [
        (4, 4, True),
        (1, 1, True),
        (0, 4, False),
        (4, 0, False),
        (-1, 4, False),
        (4, -1, False),
        (0, 0, False),
    ]
)
def test_dimensions(validator, rows, cols, expected):
    table = make_table([], rows, cols)

    assert validator.validate_dimensions(table) == expected


@pytest.mark.parametrize(
    "row, col, rs, cs, expected",
    [
        (0, 0, 1, 1, True),
        (3, 3, 1, 1, True),
        (0, 0, 4, 4, True),
        (2, 2, 2, 2, True),

        (-1, 0, 1, 1, False),
        (0, -1, 1, 1, False),

        (4, 0, 1, 1, False),
        (0, 4, 1, 1, False),

        (3, 3, 2, 1, False),
        (3, 3, 1, 2, False),

        (0, 0, 0, 1, False),
        (0, 0, 1, 0, False),
        (0, 0, -1, 1, False),
    ]
)
def test_cell_bounds(
    validator, row, col, rs, cs, expected
):
    table = make_table([])
    cell = make_cell(row, col, rs, cs)

    assert validator.validate_cell_bounds(cell, table) == expected


def test_empty_table(validator):
    table = make_table([])

    assert validator.find_overlaps(table) == []


def test_no_overlaps(validator):
    table = make_table([
        make_cell(0, 0),
        make_cell(0, 1),
        make_cell(1, 0),
        make_cell(1, 1)
    ])

    assert validator.find_overlaps(table) == []


def test_simple_overlap(validator):
    table = make_table([
        make_cell(0, 0),
        make_cell(0, 0)
    ])

    assert validator.find_overlaps(table) == [(0, 0)]


def test_merged_overlap(validator):
    table = make_table([
        make_cell(0, 0, 2, 2),
        make_cell(1, 1, 2, 2)
    ])

    assert validator.find_overlaps(table) == [(1, 1)]


def test_multiple_overlaps(validator):
    table = make_table([
        make_cell(0, 0, 3, 3),
        make_cell(1, 1, 2, 2)
    ])

    assert validator.find_overlaps(table) == [
        (1, 1),
        (1, 2),
        (2, 1),
        (2, 2)
    ]


def test_triple_overlap(validator):
    table = make_table([
        make_cell(0, 0),
        make_cell(0, 0),
        make_cell(0, 0)
    ])

    assert validator.find_overlaps(table) == [(0, 0)]


def test_invalid_cell_ignored(validator):
    table = make_table([
        make_cell(0, 0),
        make_cell(0, 0, 10, 10)
    ])

    assert validator.find_overlaps(table) == []
