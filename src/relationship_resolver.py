
from src.document import Document, DocumentElement
from src.element_type import ElementType
from src.float_utils import greater_than, less_than


class RelationshipResolver:

    MIN_OVERLAP = 0.3
    MAX_VERTICAL_DISTANCE = 0.15
    MIN_SCORE = 0.55
    MIN_SCORE_MARGIN = 0.08

    def find_candidates(
        self,
        element: DocumentElement,
        elements: list[DocumentElement]
    ) -> list[DocumentElement]:

        if element.element_type != ElementType.TABLE:
            return []

        if element.bbox is None or element.page is None:
            return []

        candidates = []

        for candidate in elements:

            if candidate.element_type != ElementType.HEADING:
                continue

            if candidate.bbox is None:
                continue

            if candidate.page != element.page:
                continue

            if candidate.bbox.y1 > element.bbox.y0:
                continue

            distance = candidate.bbox.vertical_distance(
                element.bbox
            )

            if greater_than(distance, self.MAX_VERTICAL_DISTANCE):
                continue

            overlap = candidate.bbox.horizontal_overlap_ratio(
                element.bbox
            )

            if less_than(overlap, self.MIN_OVERLAP):
                continue

            candidates.append(candidate)

        return candidates

    def calculate_score(
        self,
        heading: DocumentElement,
        element: DocumentElement
    ) -> float:

        if heading.bbox is None or element.bbox is None:
            return 0.0

        overlap = heading.bbox.horizontal_overlap_ratio(
            element.bbox
        )

        distance = min(
            1.0,
            heading.bbox.vertical_distance(element.bbox)
            / self.MAX_VERTICAL_DISTANCE
        )

        return 0.7 * overlap + 0.3 * (1 - distance)

    def resolve_parent(
        self,
        element: DocumentElement,
        elements: list[DocumentElement]
    ) -> DocumentElement | None:

        candidates = self.find_candidates(element, elements)

        scored = [
            (self.calculate_score(candidate, element), candidate)
            for candidate in candidates
        ]

        scored.sort(
            key=lambda item: item[0],
            reverse=True
        )

        if not scored:
            return None

        best_score, best_element = scored[0]

        if less_than(best_score, self.MIN_SCORE):
            return None

        if len(scored) > 1:
            second_score = scored[1][0]

            if less_than(
                best_score - second_score,
                self.MIN_SCORE_MARGIN
            ):
                return None

        return best_element

    def resolve(
        self,
        document: Document
    ) -> Document:

        for element in document.elements:

            if element.element_type != ElementType.TABLE:
                continue

            parent = self.resolve_parent(
                element,
                document.elements
            )

            element.parent_id = (
                parent.id if parent else None
            )

        return document
