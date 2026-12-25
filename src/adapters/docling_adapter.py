import math
from docling_core.types.doc import BoundingBox as DoclingBoundingBox
from docling.datamodel.document import ConversionResult
from docling_core.types.doc.base import CoordOrigin
from docling_core.types.doc.items.table.table import TableItem

from bounding_box import BoundingBox
from document import Document, DocumentElement, DocumentMetadata
from element_type import ElementType
from document_profile import DocumentProfile
from table_cell import TableCell, TableData

from docling_core.types.doc.items.table.table_data import TableCell as DoclingTableCell


class DoclingAdapter:

    ELEMENT_MAPPING = {
        "title": ElementType.TITLE,
        "section_header": ElementType.HEADING,
        "text": ElementType.PARAGRAPH,
        "paragraph": ElementType.PARAGRAPH,
        "list": ElementType.LIST,
        "list_item": ElementType.LIST,
        "table": ElementType.TABLE,
        "picture": ElementType.IMAGE,
        "caption": ElementType.CAPTION,
        "code": ElementType.CODE,
        "formula": ElementType.EQUATION,
    }

    def adapt_table_cell(
        self,
        cell: DoclingTableCell,
        page_width: float | None = None,
        page_height: float | None = None
    ) -> TableCell:

        bbox = None

        if (
            cell.bbox is not None
            and page_width is not None
            and page_height is not None
        ):
            bbox = self.adapt_bbox(
                cell.bbox,
                page_width,
                page_height
            )

        return TableCell(
            text=cell.text,
            row_index=cell.start_row_offset_idx,
            column_index=cell.start_col_offset_idx,

            row_span=cell.row_span,
            column_span=cell.col_span,

            is_column_header=cell.column_header,
            is_row_header=cell.row_header,
            is_row_section=cell.row_section,

            bbox=bbox
        )

    def adapt_table(
        self,
        item: TableItem,
        page_width: float | None = None,
        page_height: float | None = None
    ) -> TableData:

        return TableData(
            cells=[self.adapt_table_cell(cell, page_width, page_height)
                   for cell in item.data.table_cells],
            row_count=item.data.num_rows,
            column_count=item.data.num_cols
        )

    def adapt_bbox(
        self,
        bbox: DoclingBoundingBox,
        page_width: float,
        page_height: float
    ) -> BoundingBox | None:

        if not (
            math.isfinite(page_width)
            and math.isfinite(page_height)
            and page_width > 0
            and page_height > 0
        ):
            return None

        x0 = bbox.l / page_width
        x1 = bbox.r / page_width

        if bbox.coord_origin == CoordOrigin.BOTTOMLEFT:
            y0 = (page_height - bbox.t) / page_height
            y1 = (page_height - bbox.b) / page_height

        elif bbox.coord_origin == CoordOrigin.TOPLEFT:
            y0 = bbox.t / page_height
            y1 = bbox.b / page_height

        else:
            return None

        try:
            return BoundingBox(
                x0=x0,
                y0=y0,
                x1=x1,
                y1=y1
            )

        except ValueError:
            return None

    def adapt_metadata(
        self,
        result: ConversionResult,
        profile: DocumentProfile
    ) -> DocumentMetadata:

        return DocumentMetadata(
            filename=profile.filename,
            format=profile.detected_format,
            page_count=len(result.document.pages) or None
        )

    def map_element_type(
        self,
        label: str
    ) -> ElementType | None:

        return self.ELEMENT_MAPPING.get(label)

    def resolve_parent_id(
        self,
        parent_ref: str | None,
        reference_map: dict[str, str],
        source_parents: dict[str, str | None]
    ) -> str | None:
        visited: set[str] = set()

        while parent_ref is not None:

            if parent_ref in visited:
                return None

            if parent_ref in reference_map:
                return reference_map[parent_ref]

            visited.add(parent_ref)

            parent_ref = source_parents.get(parent_ref)

        return None

    def adapt(
        self,
        profile: DocumentProfile,
        result: ConversionResult
    ) -> Document:

        reference_map: dict[str, str] = {}
        source_parents: dict[str, str | None] = {}

        document_metadata = self.adapt_metadata(result, profile)

        elements: list[DocumentElement] = []

        for item, level in result.document.iterate_items(
            with_groups=True,
            traverse_pictures=True
        ):

            source_ref = item.self_ref

            parent_ref = (
                item.parent.cref
                if item.parent is not None
                else None
            )

            source_parents[source_ref] = parent_ref

            page_width = None
            page_height = None

            provenance = getattr(item, "prov", None)

            label = getattr(item, "label", None)
            label = getattr(label, "value", label)

            element_type = self.map_element_type(str(label))

            if element_type is None:
                continue

            page = None
            bbox = None

            if provenance:
                prov = provenance[0]
                page = prov.page_no

                page_data = result.document.pages.get(page)

                if page_data is not None and page_data.size:
                    page_width = page_data.size.width
                    page_height = page_data.size.height

                    bbox = self.adapt_bbox(
                        bbox=prov.bbox,
                        page_width=page_width,
                        page_height=page_height
                    )

            content: str | TableData

            if isinstance(item, TableItem):
                content = self.adapt_table(
                    item,
                    page_width,
                    page_height
                )
            else:
                content = getattr(item, "text", "")

            reading_order = len(elements)

            element_metadata = {
                "source_type": type(item).__name__,
                "source_label": label,
                "tree_level": level,
                "heading_level": getattr(item, "level", None),
                "source_ref": source_ref,
                "source_parent_ref": parent_ref
            }

            element = DocumentElement(
                element_type=element_type,
                content=content,
                page=page,
                reading_order=reading_order,
                bbox=bbox,
                metadata=element_metadata
            )

            reference_map[source_ref] = element.id

            elements.append(element)

        for element in elements:

            parent_ref = element.metadata.get(
                "source_parent_ref"
            )

            element.parent_id = self.resolve_parent_id(
                parent_ref=parent_ref,
                reference_map=reference_map,
                source_parents=source_parents
            )

        return Document(
            metadata=document_metadata,
            elements=elements
        )
