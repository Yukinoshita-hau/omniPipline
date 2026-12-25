from transformers import AutoTokenizer


class TokenCounter:

    def __init__(self, model_name: str) -> None:
        self.model_name = model_name
        # self.model = SentenceTransformer(
        #   self.model_name
        # )
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)

    def count(
        self,
        text: str,
        add_special_tokens: bool = False
    ) -> int:

        if add_special_tokens:
            token_ids = self.tokenizer.encode(text, add_special_tokens=True)

            return len(token_ids)

        else:
            tokens = self.tokenizer.tokenize(text)
            return len(tokens)

    def fits(
        self,
        text: str,
        max_tokens: int
    ) -> bool:
        return self.count(text, True) <= max_tokens

    def encode(self, text: str) -> list[int]:
        return self.tokenizer.encode(
            text,
            add_special_tokens=False,
            truncation=False
        )

    def decode(self, tokens: list[int]) -> str:
        return self.tokenizer.decode(
            tokens,
            skip_special_tokens=True
        )
