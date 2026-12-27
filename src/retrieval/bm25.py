import re
from collections import Counter
from math import log1p

from pymorphy3 import MorphAnalyzer
from qdrant_client.models import SparseVector


TOKEN = re.compile(r"[^\W_]+(?:-[^\W_]+)*")


class BM25:
    """One vocabulary and one set of term statistics per indexed corpus."""

    def __init__(self, documents: list[str]) -> None:
        self.morph = MorphAnalyzer()
        self.documents = [Counter(self.tokens(text)) for text in documents]

        frequencies: Counter[str] = Counter()
        for terms in self.documents:
            frequencies.update(terms.keys())

        size = len(documents)
        self.vocabulary = {term: i for i, term in enumerate(frequencies)}
        self.idf = {
            term: log1p((size - df + 0.5) / (df + 0.5))
            for term, df in frequencies.items()
        }
        total = sum(terms.total() for terms in self.documents)
        self.average_length = total / size if total else 1.0

    def normalize(self, token: str) -> str:
        if re.fullmatch("[а-яё]+", token):
            return self.morph.parse(token)[0].normal_form
        return token

    def tokens(self, text: str) -> list[str]:
        return [self.normalize(token) for token in TOKEN.findall(text.casefold())]

    def encode_document(self, index: int) -> SparseVector:
        terms = self.documents[index]
        k1 = 1.5
        b = 0.75
        penalty = k1 * (1 - b + b * terms.total() / self.average_length)

        return SparseVector(
            indices=[self.vocabulary[term] for term in terms],
            values=[
                tf * (k1 + 1) / (tf + penalty)
                for tf in terms.values()
            ]
        )

    def encode_query(self, query: str) -> SparseVector:
        terms = sorted(set(self.tokens(query)).intersection(self.vocabulary))
        return SparseVector(
            indices=[self.vocabulary[term] for term in terms],
            values=[self.idf[term] for term in terms]
        )
