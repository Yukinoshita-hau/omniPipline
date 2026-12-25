from dataclasses import dataclass, field
from uuid import uuid4

from chunking.chunk_type import ChunkType


@dataclass
class Chunk:
    document_id: str

    text: str
    chunk_type: ChunkType

    id: str = field(default_factory=lambda: str(uuid4()))

    element_ids: list[str] = field(default_factory=list)
    section_path: list[str] = field(default_factory=list)
    pages: list[int] = field(default_factory=list)

    token_count: int = 0
    metadata: dict[str, object] = field(default_factory=dict)
