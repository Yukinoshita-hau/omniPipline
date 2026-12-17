from dataclasses import dataclass

from bounding_box import BoundingBox


@dataclass
class TableCell:
    text: str
    row_index: int
    column_index: int
    is_header: bool = False

    row_span: int = 1
    column_span: int = 1

    bbox: BoundingBox | None = None


@dataclass
class TableData:
    cells: list[TableCell]
    row_count: int
    column_count: int
