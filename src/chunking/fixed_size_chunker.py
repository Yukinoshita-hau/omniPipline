from chunking.chunking_config import ChunkingConfig
from token_utils.token_counter import TokenCounter
from token_utils.token_span import TokenSpan


class FixedSizeChunker:

    def __init__(
        self,
        config: ChunkingConfig,
        token_counter: TokenCounter
    ) -> None:
        self.config = config
        self.token_counter = token_counter

    def split_spans(
        self,
        token_count: int
    ) -> list[TokenSpan]:
        if token_count < 0:
            raise ValueError("token_count cannot be less than zero")

        if token_count == 0:
            return []

        result: list[TokenSpan] = []

        step = self.config.max_tokens - self.config.overlap_tokens

        for start in range(0, token_count, step):
            end = min(start + self.config.max_tokens, token_count)

            result.append(TokenSpan(start, end))

            if end >= token_count:
                break

        return result

    def split_tokens(
        self,
        tokens: list[int]
    ) -> list[list[int]]:
        spans = self.split_spans(len(tokens))

        result: list[list[int]] = []

        for span in spans:
            result.append(tokens[span.start:span.end])

        return result

    def split_text(
        self,
        text: str
    ) -> list[str]:
        tokens = self.token_counter.encode(text)

        chunks = self.split_tokens(tokens)

        return [self.token_counter.decode(chunk) for chunk in chunks]
