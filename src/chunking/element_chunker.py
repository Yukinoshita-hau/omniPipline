from chunking.chunk import Chunk
from chunking.chunk_type import ChunkType
from chunking.chunking_config import ChunkingConfig
from chunking.embedding_context_builder import EmbeddingContextBuilder
from chunking.fixed_size_chunker import FixedSizeChunker
from chunking.table_rows import table_rows
from table_cell import TableData
from token_utils.token_counter import TokenCounter


from document import Document, DocumentElement
from element_type import ElementType


class ElementChunker:

    def __init__(
        self,
        #       config: ChunkingConfig,
        token_counter: TokenCounter,
        context_builder: EmbeddingContextBuilder,
        #       fixed_size_chunker: FixedSizeChunker
    ) -> None:
        #       self.config = config
        self.token_counter = token_counter
        self.context_builder = context_builder
#        self.fixed_size_chunker = fixed_size_chunker

    def should_index(
        self,
        element: DocumentElement
    ) -> bool:
        if element.element_type == ElementType.TABLE:
            return isinstance(element.content, TableData) and any(
                (cell.text or "").strip() for cell in element.content.cells
            )

        return (element.element_type == ElementType.PARAGRAPH
                and isinstance(element.content, str)
                and element.content.strip() != "")

    def chunk_element(
        self,
        document_id: str,
        element: DocumentElement
    ) -> list[Chunk]:
        if not self.should_index(element):
            return []

        if isinstance(element.content, TableData):
            text = "\n".join(
                row for _, row in table_rows(element.content)
            )
            chunk_type = ChunkType.TABLE
        else:
            text = element.content
            chunk_type = ChunkType.TEXT

        embedding_text = self.context_builder.build(
            text,
            element.section_path
        )

        token_count = self.token_counter.count(
            embedding_text,
            add_special_tokens=True
        )

        # if token_count > self.config.max_tokens:
        #    raise NotImplementedError(
        #        "Chunking for oversized elements is not implemented yet"
        #    )

        return [
            Chunk(
                document_id=document_id,
                text=text,
                chunk_type=chunk_type,
                element_ids=[element.id],
                section_path=list(element.section_path),
                pages=[element.page] if element.page is not None else [],
                token_count=token_count,
                metadata={
                    "parent_id": element.parent_id,
                    "reading_order": element.reading_order,
                    "element_type": element.element_type.value,
                    "chunk_index": 0,
                    "chunk_count": 1
                }
            )
        ]

    def chunk(
        self,
        document: Document
    ) -> list[Chunk]:
        chunks: list[Chunk] = []

        elements = sorted(
            document.elements,
            key=lambda element: element.reading_order
        )

        table_ids = {
            element.id
            for element in elements
            if element.element_type == ElementType.TABLE
            and self.should_index(element)
        }

        for element in elements:
            if (
                element.parent_id in table_ids
                and element.element_type == ElementType.PARAGRAPH
            ):
                continue

            chunks.extend(
                self.chunk_element(document.id, element)
            )

        return chunks
