from argparse import ArgumentParser
from pathlib import Path
from time import perf_counter

from qdrant_client import QdrantClient, models

from chunking.chunk import Chunk
from chunking.chunking_config import ChunkingConfig
from chunking.embedding_context_builder import EmbeddingContextBuilder
from retrieval.search import HybridSearch

from docling.document_converter import DocumentConverter

from adapters.docling_adapter import DoclingAdapter
from chunking.element_chunker import ElementChunker
from hierarchy_resolver import HierarchyResolver
from inspector import inspect_document
from section_path_resolver import SectionPathResolver
from token_utils.token_counter import TokenCounter


MODELS = {
    "qwen": "Qwen/Qwen3-Embedding-0.6B",
    "e5": "intfloat/multilingual-e5-small"
}


def load_chunks(
    paths: list[Path],
    model_name: str,
    builder: EmbeddingContextBuilder
) -> tuple[list[Chunk], dict[str, str]]:

    converter = DocumentConverter()
    chunker = ElementChunker(TokenCounter(model_name), builder)
    chunks: list[Chunk] = []
    sources: dict[str, str] = {}

    for path in paths:
        profile = inspect_document(path, path.read_bytes())
        document = DoclingAdapter().adapt(profile, converter.convert(path))
        document = HierarchyResolver().resolve(document)
        document = SectionPathResolver().resolve(document)

        sources[document.id] = path.name
        parts = chunker.chunk(document)
        print(f"{path.name} — {len(parts)} чанков")
        chunks.extend(parts)

    return chunks, sources


def run_cli(search: HybridSearch, mode: str) -> None:
    while True:
        try:
            query = input("\nЗапрос (exit для выхода) > ").strip()
        except EOFError:
            return

        if query == "exit":
            return
        if not query:
            continue

        start = perf_counter()
        results: list[tuple[models.ScoredPoint, float | None]]
        if mode == "rerank":
            results = list(search.rerank_search(query))
        else:
            results = [(hit, None) for hit in search.search(query, mode=mode)]

        elapsed = perf_counter() - start
        for hit, score in results:
            payload = hit.payload or {}
            print(f"\n{payload['source']} | {hit.id} | {hit.score:.4f}")
            if score is not None:
                print(f"Rerank {score:.4f}")
            print(" / ".join(payload["section_path"]), payload["pages"])
            print(payload["text"])

        print(f"Найдено {len(results)} за {elapsed:.3f} с")


def main() -> None:
    parser = ArgumentParser()
    parser.add_argument("paths", type=Path, nargs="+")
    parser.add_argument("--model", choices=MODELS, default="qwen")
    parser.add_argument("--mode", choices=["dense", "bm25", "hybrid", "rerank"],
                        default="hybrid")
    parser.add_argument(
        "--url", help="Qdrant URL, по умолчанию индекс в памяти")
    parser.add_argument("--device", default="cpu")
    args = parser.parse_args()

    from sentence_transformers import CrossEncoder, SentenceTransformer

    name = MODELS[args.model]
    builder = EmbeddingContextBuilder(ChunkingConfig())
    chunks, sources = load_chunks(args.paths, name, builder)
    if not chunks:
        parser.error("В документах нет подходящих параграфов или таблиц")

    model = SentenceTransformer(name, device=args.device)
    limit = model.max_seq_length
    if limit:
        oversized = sum(
            len(model.tokenizer("passage: " + builder.build(c.text, c.section_path),
                                truncation=False)["input_ids"]) > limit
            if args.model == "e5" else c.token_count > limit
            for c in chunks
        )
        if oversized:
            print(f"Внимание! Dense обрежет {
                  oversized} чанков до {limit} токенов.")

    reranker = None
    if args.mode == "rerank":
        print("Реранкер учитывает до 512 токенов на пару запроса и чанка.")
        reranker = CrossEncoder(
            "BAAI/bge-reranker-v2-m3", device=args.device, max_length=512
        )

    client = (
        QdrantClient(url=args.url, trust_env=False)
        if args.url else QdrantClient(":memory:")
    )
    search = HybridSearch(client, model, builder,
                          reranker, e5=args.model == "e5")
    try:
        search.index_documents(chunks, sources)
        run_cli(search, args.mode)
    finally:
        search.close()
        client.close()


if __name__ == "__main__":
    main()
