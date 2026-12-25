from unittest.mock import Mock

from chunking.element_span import ElementSpan
from chunking.element_span_resolver import ElementSpanResolver
from token_utils.token_span import TokenSpan


resolver = ElementSpanResolver()

elements = [
    ElementSpan(Mock(), TokenSpan(0, 10)),
    ElementSpan(Mock(), TokenSpan(10, 20)),
    ElementSpan(Mock(), TokenSpan(20, 30)),
    ElementSpan(Mock(), TokenSpan(30, 40)),
    ElementSpan(Mock(), TokenSpan(40, 50)),
]

chunks = [
    TokenSpan(0, 20),
    TokenSpan(15, 35),
    TokenSpan(30, 50),
    TokenSpan(50, 60),
]

expected = [
    resolver.resolve(chunk, elements)
    for chunk in chunks
]

actual = resolver.resolve_many(chunks, elements)

assert expected == actual

assert len(actual[0]) == 2
assert len(actual[1]) == 3
assert len(actual[2]) == 2
assert len(actual[3]) == 0

assert resolver.resolve_many([], elements) == []

assert resolver.resolve_many(
    chunks, []
) == [[], [], [], []]

print("All tests passed")
