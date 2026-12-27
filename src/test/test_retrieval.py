import unittest
from unittest.mock import Mock

import numpy as np
from qdrant_client import QdrantClient

from chunking.chunking_config import ChunkingConfig
from chunking.element_chunker import ElementChunker
from chunking.embedding_context_builder import EmbeddingContextBuilder
from document import Document, DocumentElement, DocumentMetadata
from element_type import ElementType
from hierarchy_resolver import HierarchyResolver
from retrieval.search import HybridSearch
from section_path_resolver import SectionPathResolver
from table_cell import TableCell, TableData


class RetrievalTest(unittest.TestCase):

    def setUp(self) -> None:
        client = QdrantClient(":memory:")
        self.addCleanup(client.close)
        self.model = Mock()
        self.model.encode.side_effect = [
            np.eye(2), np.array([1.0, 0.0]), np.array([1.0, 0.0])
        ]
        self.reranker = Mock()
        builder = EmbeddingContextBuilder(ChunkingConfig())
        self.search = HybridSearch(client, self.model, builder, self.reranker)
        self.addCleanup(self.search.close)

        table = TableData([TableCell("MB-ABC-42", 0, 0)], 1, 1)
        item = DocumentElement(ElementType.TABLE, table, page=2)
        doc = Document(DocumentMetadata("test.docx", "docx", 2), [
            DocumentElement(ElementType.HEADING, "Магазин"),
            DocumentElement(ElementType.PARAGRAPH, "Цена доставки"),
            item,
            DocumentElement(ElementType.PARAGRAPH,
                            "MB-ABC-42", parent_id=item.id)
        ])
        HierarchyResolver().resolve(doc)
        SectionPathResolver().resolve(doc)
        counter = Mock()
        counter.count.return_value = 5
        self.chunks = ElementChunker(counter, builder).chunk(doc)
        self.assertEqual(len(self.chunks), 2)
        self.search.index_documents(
            self.chunks, {doc.id: doc.metadata.filename})

    def test_table(self) -> None:
        hit, = self.search.search("mb-abc-42", mode="bm25")
        self.assertEqual(hit.id, self.chunks[1].id)
        self.assertEqual(hit.payload["pages"], [2])
        self.assertEqual(hit.payload["section_path"], ["Магазин"])
        self.assertEqual(hit.payload["source"], "test.docx")
        self.assertEqual(hit.payload["text"], self.chunks[1].text)
        self.assertIn("Магазин", hit.payload["search_text"])

    def test_lemma_and_fusion(self) -> None:
        hit, = self.search.search("доставка", mode="bm25")
        self.assertEqual(hit.id, self.chunks[0].id)
        self.assertEqual(self.search.search("доставка")[0].id, hit.id)
        self.assertEqual(
            self.model.encode.call_args.kwargs["prompt_name"], "query")

    def test_fallback(self) -> None:
        self.assertEqual(self.search.search("unknown", mode="bm25"), [])
        self.assertEqual(self.search.search("unknown"),
                         self.search.search("unknown", mode="dense"))
        self.assertEqual(self.search.search(" "), [])

    def test_rerank(self) -> None:
        self.reranker.predict.return_value = [0.1, 0.9]
        hit, = self.search.rerank_search("доставка", limit=1)
        self.assertEqual(hit[0].id, self.chunks[1].id)
        self.assertEqual(hit[1], 0.9)
        pairs = self.reranker.predict.call_args.args[0]
        self.assertEqual(pairs[0][1], "Магазин Цена доставки")
