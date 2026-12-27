from __future__ import annotations

from dataclasses import asdict
from typing import TYPE_CHECKING
from uuid import uuid4

from qdrant_client import QdrantClient, models

from chunking.chunk import Chunk
from chunking.embedding_context_builder import EmbeddingContextBuilder
from retrieval.bm25 import BM25

if TYPE_CHECKING:
    from sentence_transformers import CrossEncoder, SentenceTransformer


class HybridSearch:

    def __init__(
        self,
        client: QdrantClient,
        model: SentenceTransformer,
        context_builder: EmbeddingContextBuilder,
        reranker: CrossEncoder | None = None,
        *,
        e5: bool = False
    ) -> None:
        self.client = client
        self.model = model
        self.context_builder = context_builder
        self.reranker = reranker
        self.collection = f"omni_test_{uuid4().hex}"
        self.bm25: BM25 | None = None
        self.created = False

    def index_documents(
        self,
        chunks: list[Chunk],
        sources: dict[str, str]
    ) -> None:
        if not chunks:
            raise ValueError("No chunks to index")
        if self.created:
            raise RuntimeError("Index all documents together in one session")

        texts = [
            self.context_builder.build(chunk.text, chunk.section_path)
            for chunk in chunks
        ]
        bm25 = BM25(texts)
        passages = texts
        vectors = self.model.encode(
            passages,
            batch_size=4,
            normalize_embeddings=True,
            show_progress_bar=True
        )

        self.created = self.client.create_collection(
            collection_name=self.collection,
            vectors_config={
                "dense": models.VectorParams(
                    size=len(vectors[0]),
                    distance=models.Distance.COSINE
                )
            },
            sparse_vectors_config={"bm25": models.SparseVectorParams()}
        )
        if not self.created:
            raise RuntimeError("Could not create test collection")

        points: list[models.PointStruct] = []
        for i, chunk in enumerate(chunks):
            payload = asdict(chunk)
            payload["chunk_type"] = chunk.chunk_type.value
            payload["source"] = sources[chunk.document_id]
            payload["search_text"] = texts[i]

            points.append(models.PointStruct(
                id=chunk.id,
                vector={
                    "dense": vectors[i].tolist(),
                    "bm25": bm25.encode_document(i)
                },
                payload=payload
            ))

            if len(points) == 64 or i == len(chunks) - 1:
                self.client.upsert(self.collection, points=points, wait=True)
                points = []

        self.bm25 = bm25

    def search(
        self,
        query: str,
        limit: int = 5,
        candidates: int = 20,
        mode: str = "hybrid"
    ) -> list[models.ScoredPoint]:
        if self.bm25 is None:
            raise RuntimeError("Index documents first")
        if mode not in {"dense", "bm25", "hybrid"} or not 0 < limit <= candidates:
            raise ValueError("Invalid search mode or limits")

        query = " ".join(query.split())
        if not query:
            return []

        requests: list[models.Prefetch] = []
        if mode != "bm25":
            vector = self.model.encode(
                query,
                prompt_name="query",
                normalize_embeddings=True
            )
            requests.append(models.Prefetch(
                query=vector.tolist(), using="dense", limit=candidates
            ))

        if mode != "dense":
            sparse = self.bm25.encode_query(query)
            if sparse.indices:
                requests.append(models.Prefetch(
                    query=sparse, using="bm25", limit=candidates
                ))

        if not requests:
            return []

        if len(requests) == 1:
            return self.client.query_points(
                collection_name=self.collection,
                query=requests[0].query,
                using=requests[0].using,
                limit=limit,
                with_payload=True
            ).points

        return self.client.query_points(
            collection_name=self.collection,
            prefetch=requests,
            query=models.FusionQuery(fusion=models.Fusion.RRF),
            limit=limit,
            with_payload=True
        ).points

    def rerank_search(
        self,
        query: str,
        limit: int = 5,
        candidates: int = 20
    ) -> list[tuple[models.ScoredPoint, float]]:
        if self.reranker is None:
            raise RuntimeError("Reranker is disabled")

        if not 0 < limit <= candidates:
            raise ValueError("Expected 0 < limit <= candidates")

        points = self.search(query, limit=candidates, candidates=candidates)

        if not points:
            return []

        pairs = [(query, (point.payload or {})["search_text"])
                 for point in points]

        scores = self.reranker.predict(
            pairs, batch_size=4, show_progress_bar=True)

        results = [(point, float(score))
                   for point, score in zip(points, scores, strict=True)]

        results.sort(key=lambda result: result[1], reverse=True)

        return results[:limit]

    def close(self) -> None:
        if self.created:
            self.client.delete_collection(self.collection)
            self.created = False
            self.bm25 = None
