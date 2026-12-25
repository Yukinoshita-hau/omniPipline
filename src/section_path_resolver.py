from document import Document, DocumentElement
from element_type import ElementType


class SectionPathResolver:

    def resolve(self, document: Document) -> Document:
        elements_by_id = {
            element.id: element
            for element in document.elements
        }

        for element in document.elements:
            element.section_path = self.get_section_path(
                element,
                elements_by_id
            )

        return document

    def get_section_path(
        self,
        element: DocumentElement,
        elements_by_id: dict[str, DocumentElement]
    ) -> list[str]:

        visited: set[str] = {element.id}

        path: list[str] = []

        parent_id = element.parent_id

        while parent_id is not None:

            if parent_id in visited:
                break

            visited.add(parent_id)

            parent = elements_by_id.get(parent_id)

            if parent is None:
                break

            if (
                parent.element_type in (
                    ElementType.HEADING,
                    ElementType.TITLE
                )
                and isinstance(parent.content, str)
                and parent.content.strip()
            ):
                path.append(parent.content.strip())

            parent_id = parent.parent_id

        path.reverse()
        return path
