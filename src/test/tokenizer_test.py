from sentence_transformers import SentenceTransformer

model = SentenceTransformer(
    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2",
    device="cpu"
)

tokenizer = model.tokenizer

print("Max sequence length:", model.max_seq_length)
print("Embedding dimension:", model.get_sentence_embedding_dimension())
print("Vocabulary size:", tokenizer.vocab_size)

texts = [
    "Привет",

    "Программирование",

    "Привет, как твои дела?",

    "Hello, how are you?",

    "こんにちは、元気ですか？",

    "Стоимость доставки составляет 500 рублей.",

    "PostgreSQL",

    "def calculate_sum(a: int, b: int) -> int: return a + b",

    '{"name": "Manga-Bot", "price": 1499}',

    "A" * 100,

    "1234567890" * 10,
]

for text in texts:
    tokens = tokenizer.tokenize(text)

    token_ids = tokenizer.encode(
        text,
        add_special_tokens=True,
        truncation=False
    )

    vector = model.encode(text)

    print("=" * 70)
    print("Text:", text)
    print("Characters:", len(text))
    print("Tokens:", tokens)
    print("Token count:", len(tokens))
    print("Token IDs:", token_ids)
    print("With special tokens:", len(token_ids))
    print("Vector shape:", vector.shape)
    print("Vector preview:", vector[:5])
