import math
from pathlib import Path
from docling_core.types.doc import BoundingBox as DoclingBoundingBox
from docling.datamodel.document import ConversionResult
from docling_core.types.doc.base import CoordOrigin

from bounding_box import BoundingBox
from document import Document, DocumentElement, DocumentMetadata
from element_type import ElementType
from inspector import detect_encoding, detect_format, is_text
from models import DocumentProfile


class DoclingAdapter:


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

        mapping = {
            "title": ElementType.TITLE,
            "section_header": ElementType.HEADING,
            "text": ElementType.PARAGRAPH,
            "paragraph": ElementType.PARAGRAPH,
            "list": ElementType.LIST,
            "list_item": ElementType.LIST,
            "table": ElementType.TABLE,
            "picture": ElementType.IMAGE
        }

        return mapping.get(label)

    def adapt(
        self,
        profile: DocumentProfile,
        result: ConversionResult
    ) -> Document:

        document_metadata = self.adapt_metadata(result, profile)

        elements: list[DocumentElement] = []

        for item, level in result.document.iterate_items(
            with_groups=False,
            traverse_pictures=False
        ):

            label = getattr(item, "label", None)
            label = getattr(label, "value", label)

            element_type = self.map_element_type(str(label))

            if element_type is None:
                continue

            content = getattr(item, "text", "")

            provenance = getattr(item, "prov", None)

            page = None
            bbox = None

            if provenance:
                prov = provenance[0]

                page = prov.page_no
                bbox = prov.bbox

                page_data = result.document.pages.get(page)

                if page_data is not None:
                    normalize_bbox = self.adapt_bbox(
                        bbox=bbox,
                        page_width=page_data.size.width,
                        page_height=page_data.size.height
                    )

            reading_order = len(elements)

            element_metadata = {
                "source_type": type(item).__name__,
                "source_label": label,
                "level": level
            }

            elements.append(
                DocumentElement(
                    element_type=element_type,
                    content=content,
                    page=page,
                    reading_order=reading_order,
                    bbox=normalize_bbox,
                    metadata=element_metadata
                )
            )

        return Document(
            metadata=document_metadata,
            elements=elements
        )
