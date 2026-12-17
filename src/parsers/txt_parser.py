import re

from document import Document, DocumentElement, DocumentMetadata
from element_type import ElementType
from models import DocumentProfile
from parsers.base import BaseParser
from parsers.exceptions import DocumentParsingError


class TxtParser(BaseParser):

    def decode(
        self,
        data: bytes,
        encoding: str | None
    ) -> str:

        if encoding is None:
            raise DocumentParsingError("Unknown text encoding")

        try:
            return data.decode(encoding)

        except (UnicodeDecodeError, LookupError) as e:
            raise DocumentParsingError(
                f"Cannot decode text using {encoding}"
            ) from e

    def split_blocks(
        self,
        text: str
    ) -> list[str]:

        text = text.replace("\r\n", "\n")
        text = text.replace("\r", "\n")

        blocks = re.split(
            r"\n[ \t]*\n+",
            text
        )

        return [
            block.strip()
            for block in blocks
            if block.strip()
        ]

    def parse(
        self,
        data: bytes,
        profile: DocumentProfile
    ) -> Document:

        text = self.decode(data, profile.encoding)

        blocks = self.split_blocks(text)

        metadata = DocumentMetadata(
            filename=profile.filename,
            format=profile.detected_format,
            page_count=None
        )

        elements = [
            DocumentElement(
                element_type=ElementType.PARAGRAPH,
                content=block,
                reading_order=i
            )
            for i, block in enumerate(blocks)
        ]

        return Document(
            metadata=metadata,
            elements=elements
        )
