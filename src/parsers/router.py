from document import Document
from models import DocumentProfile
from parsers.base import BaseParser
from parsers.exceptions import UnsupportedFormatError


class ParserRouter:

    def __init__(self) -> None:
        self._parsers: dict[str, BaseParser] = {}

    def register(
        self,
        document_format: str,
        parser: BaseParser
    ) -> None:
        self._parsers[document_format] = parser

    def get_parser(
        self,
        document_format: str
    ) -> BaseParser:
        parser = self._parsers.get(document_format)

        if parser is None:
            raise UnsupportedFormatError(
                f"Unsupported format: {document_format}"
            )

        return parser

    def supports(
        self,
        document_format: str
    ) -> bool:
        return self._parsers.get(document_format) is not None

    def parse(
        self,
        data: bytes,
        profile: DocumentProfile
    ) -> Document | None:
        parser = self.get_parser(profile.detected_format)

        return parser.parse(data, profile)
