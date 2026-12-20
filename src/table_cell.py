from dataclasses import dataclass

from src.bounding_box import BoundingBox


@dataclass
class TableCell:
    text: str
    row_index: int
    column_index: int

    row_span: int = 1
    column_span: int = 1

    is_column_header: bool = False
    is_row_header: bool = False
    is_row_section: bool = False

    bbox: BoundingBox | None = None


@dataclass
class TableData:
    cells: list[TableCell]
    row_count: int
    column_count: int
