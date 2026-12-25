

from chunking.element_span import ElementSpan
from token_utils.token_span import TokenSpan


class ElementSpanResolver:

    def resolve(
        self,
        chunk_span: TokenSpan,
        element_spans: list[ElementSpan]
    ) -> list[ElementSpan]:
        return [
            element_span
            for element_span in element_spans
            if chunk_span.intersects(element_span.span)
        ]

    def resolve_many(
        self,
        chunk_spans: list[TokenSpan],
        element_spans: list[ElementSpan]
    ) -> list[list[ElementSpan]]:

        result: list[list[ElementSpan]] = []

        left = 0
        right = 0

        for chunk_span in chunk_spans:

            while (
                left < len(element_spans)
                and element_spans[left].span.end <= chunk_span.start
            ):
                left += 1

            if right < left:
                right = left

            while (
                right < len(element_spans)
                and element_spans[right].span.start < chunk_span.end
            ):
                right += 1

            result.append(element_spans[left:right])

        return result
