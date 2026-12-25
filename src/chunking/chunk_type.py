from enum import StrEnum


class ChunkType(StrEnum):
    TEXT = "text"
    TABLE = "table"
    LIST = "list"
    MIXED = "mixed"
