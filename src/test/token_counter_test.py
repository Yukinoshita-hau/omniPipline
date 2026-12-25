from token_utils.token_counter import TokenCounter

counter = TokenCounter(
    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
)

assert counter.count("Привет") == 2
assert counter.count("Привет", True) == 4

assert counter.count("") == 0

assert counter.fits("Привет", 4)
assert not counter.fits("Привет", 3)

assert counter.encode("Привет") == [1813, 18454]

assert counter.decode([1813, 18454]) == "Привет"

assert not counter.fits("Привет " * 500, 128)
