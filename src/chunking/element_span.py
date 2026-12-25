from dataclasses import dataclass

from document import DocumentElement
from token_utils.token_span import TokenSpan


@dataclass(frozen=True)
class ElementSpan:
    element: DocumentElement
    span: TokenSpan
