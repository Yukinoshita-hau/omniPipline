from dataclasses import dataclass, field
from uuid import uuid4

from bounding_box import BoundingBox
from element_type import ElementType
from table_cell import TableData


@dataclass
class DocumentMetadata:
    filename: str
    format: str
    page_count: int | None


@dataclass
class DocumentElement:
    element_type: ElementType

    content: str | TableData

    id: str = field(default_factory=lambda: str(uuid4()))

    page: int | None = None
    reading_order: int = 0

    bbox: BoundingBox | None = None

    parent_id: str | None = None
    section_path: list[str] = field(default_factory=list)

    metadata: dict = field(default_factory=dict)


@dataclass
class Document:
    metadata: DocumentMetadata
    elements: list[DocumentElement]

    id: str = field(default_factory=lambda: str(uuid4()))
