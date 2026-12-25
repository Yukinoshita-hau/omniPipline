from sentence_transformers import SentenceTransformer

model = SentenceTransformer(
    "Qwen/Qwen3-Embedding-0.6B"
)

documents = [
    "Компьютерная периферия Мышь",
    "Компьютерная периферия. Мышь",
    "Компьютерная периферия -> Мышь",
    "Компьютерная периферия → Мышь",
    "Компьютерная периферия / Мышь",
    "Компьютерная периферия | Мышь",
    "Компьютерная периферия: Мышь",
    "Компьютерная периферия\nМышь",
    "Компьютерная периферия\n\nМышь",
    "[Компьютерная периферия] Мышь",
    "Мышь (Компьютерная периферия)",
    "Мышь. Компьютерная периферия",
]

queries = [
    "Компьютерная мышка",
    "Устройство управления курсором",
    "Маленький грызун",
    "Домашнее животное",
]

doc_vectors = model.encode(
    documents,
    normalize_embeddings=True
)


query_vectors = model.encode(
    queries,
    normalize_embeddings=True
)

scores = query_vectors @ doc_vectors.T

for document in documents:
    tokens = model.tokenizer.tokenize(document)

    print(document)
    print(tokens)
    print(f"Количество токенов: {len(tokens)}\n")

for query, similarities in zip(queries, scores):
    print(f"\nЗапрос: {query}")

    for index in similarities.argsort()[::-1]:
        print(
            f"{similarities[index]:.4f} | "
            f"{documents[index]}"
        )
