
from dataclasses import dataclass


@dataclass
class DocumentProfile:
    filename: str
    extension: str
    detected_format: str
    size_bytes: int
    encoding: str | None
    signature: str
