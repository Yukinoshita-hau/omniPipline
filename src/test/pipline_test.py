from pathlib import Path
from typing import Counter
from docling.document_converter import DocumentConverter

from chunking.chunking_config import ChunkingConfig
from chunking.element_chunker import ElementChunker
from chunking.embedding_context_builder import EmbeddingContextBuilder
from hierarchy_resolver import HierarchyResolver
from inspector import inspect_document
from adapters.docling_adapter import DoclingAdapter
from section_path_resolver import SectionPathResolver
from token_utils.token_counter import TokenCounter
from statistics import mean, median


path = Path(
    "../data/Сводная_ведомость_4ПМ1_9_22_Махачкала_2.xlsx"
)

data = path.read_bytes()

profile = inspect_document(path, data)

converter = DocumentConverter()
result = converter.convert(path)

adapter = DoclingAdapter()
resolver = SectionPathResolver()

document = adapter.adapt(profile, result)

MODEL_NAME = "Qwen/Qwen3-Embedding-0.6B"

config = ChunkingConfig()

token_counter = TokenCounter(MODEL_NAME)

context_builder = EmbeddingContextBuilder(config)

chunker = ElementChunker(
    token_counter=token_counter,
    context_builder=context_builder
)


hierarchy_res = HierarchyResolver()

document = hierarchy_res.resolve(document)

document = resolver.resolve(document)

chunks = chunker.chunk(document)
print(document.metadata)
print("Elements:", len(document.elements))

for chunk in chunks[:30]:
    print("=" * 70)
    print("ID:", chunk.id)
    print("Type:", chunk.chunk_type)
    print("Element IDs:", chunk.element_ids)
    print("Section path:", chunk.section_path)
    print("Pages:", chunk.pages)
    print("Tokens:", chunk.token_count)

    print("Embedding text:")
    print(context_builder.build(
        chunk.text,
        chunk.section_path
    )[:500])


token_counts = [
    chunk.token_count for chunk in chunks
]

print("=" * 70)
print("Elements:", len(document.elements))
print("Chunks:", len(chunks))

if token_counts:
    print("Min tokens:", min(token_counts))
    print("Max tokens:", max(token_counts))
    print("Mean tokens:", round(mean(token_counts), 2))
    print("Median tokens:", median(token_counts))
    print("Total tokens:", sum(token_counts))

print("Chunk types:", Counter(
    chunk.chunk_type.value for chunk in chunks
))

print("Without section path:", sum(
    not chunk.section_path for chunk in chunks
))

print("Under 10 tokens:", sum(
    chunk.token_count < 10 for chunk in chunks
))

print("Over 2000 tokens:", sum(
    chunk.token_count > 2000 for chunk in chunks
))
