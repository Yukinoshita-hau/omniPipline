

from document import Document, DocumentElement
from element_type import ElementType


class HierarchyResolver:

    def is_heading(
        self,
        element: DocumentElement
    ) -> bool:
        return (element.element_type == ElementType.TITLE
                or element.element_type == ElementType.HEADING)

    def get_heading_level(
        self,
        element: DocumentElement
    ) -> int:
        if element.element_type == ElementType.TITLE:
            return 1

        if element.element_type == ElementType.HEADING:
            level = element.metadata.get("heading_level")

            if type(level) is int and level > 0:
                return level

            return 1

        return 0

    def resolve(
        self,
        document: Document
    ) -> Document:

        stack: list[DocumentElement] = []

        elements = sorted(
            document.elements,
            key=lambda element: element.reading_order
        )

        for element in elements:
            is_heading = self.is_heading(element)

            if is_heading:
                level = self.get_heading_level(element)

                while stack and self.get_heading_level(stack[-1]) >= level:
                    stack.pop()

            if element.parent_id is None and stack:
                element.parent_id = stack[-1].id

            if is_heading:
                stack.append(element)

        return document
