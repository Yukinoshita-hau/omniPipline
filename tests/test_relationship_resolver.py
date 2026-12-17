import pytest
from src.document import (
    Document,
    DocumentElement,
    DocumentMetadata,
)
from src.bounding_box import BoundingBox
from src.element_type import ElementType
from src.relationship_resolver import RelationshipResolver


def make_element(
    element_type: ElementType,
    element_id: str,
    bbox: BoundingBox | None,
    page: int = 1,
    parent_id: str | None = None,
) -> DocumentElement:

    return DocumentElement(
        element_type=element_type,
        content=element_id,
        id=element_id,
        page=page,
        bbox=bbox,
        parent_id=parent_id,
    )


def make_document(
    elements: list[DocumentElement]
) -> Document:

    return Document(
        metadata=DocumentMetadata(
            filename="test.pdf",
            format="pdf",
            page_count=2,
        ),
        elements=elements,
    )


def test_two_columns_relationships():

    heading_a = make_element(
        ElementType.HEADING,
        "heading-a",
        BoundingBox(0.1, 0.2, 0.45, 0.25),
    )

    heading_b = make_element(
        ElementType.HEADING,
        "heading-b",
        BoundingBox(0.55, 0.2, 0.9, 0.25),
    )

    table_a = make_element(
        ElementType.TABLE,
        "table-a",
        BoundingBox(0.1, 0.28, 0.45, 0.6),
    )

    table_b = make_element(
        ElementType.TABLE,
        "table-b",
        BoundingBox(0.55, 0.28, 0.9, 0.6),
    )

    document = make_document([
        heading_a,
        heading_b,
        table_a,
        table_b,
    ])

    resolver = RelationshipResolver()
    resolver.resolve(document)

    assert table_a.parent_id == heading_a.id
    assert table_b.parent_id == heading_b.id


def test_one_heading_multiple_tables():

    heading = make_element(
        ElementType.HEADING,
        "heading",
        BoundingBox(0.1, 0.1, 0.9, 0.15),
    )

    table_a = make_element(
        ElementType.TABLE,
        "table-a",
        BoundingBox(0.1, 0.2, 0.45, 0.4),
    )

    table_b = make_element(
        ElementType.TABLE,
        "table-b",
        BoundingBox(0.55, 0.2, 0.9, 0.4),
    )

    document = make_document([
        heading,
        table_a,
        table_b,
    ])

    RelationshipResolver().resolve(document)

    assert table_a.parent_id == heading.id
    assert table_b.parent_id == heading.id


def test_heading_below_table():

    heading = make_element(
        ElementType.HEADING,
        "heading",
        BoundingBox(0.1, 0.5, 0.9, 0.55),
    )

    table = make_element(
        ElementType.TABLE,
        "table",
        BoundingBox(0.1, 0.2, 0.9, 0.4),
    )

    document = make_document([heading, table])

    RelationshipResolver().resolve(document)

    assert table.parent_id is None


def test_heading_on_another_page():

    heading = make_element(
        ElementType.HEADING,
        "heading",
        BoundingBox(0.1, 0.2, 0.9, 0.25),
        page=2,
    )

    table = make_element(
        ElementType.TABLE,
        "table",
        BoundingBox(0.1, 0.28, 0.9, 0.6),
        page=1,
    )

    document = make_document([heading, table])

    RelationshipResolver().resolve(document)

    assert table.parent_id is None


def test_heading_too_far_from_table():

    heading = make_element(
        ElementType.HEADING,
        "heading",
        BoundingBox(0.1, 0.05, 0.9, 0.1),
    )

    table = make_element(
        ElementType.TABLE,
        "table",
        BoundingBox(0.1, 0.5, 0.9, 0.7),
    )

    document = make_document([heading, table])

    RelationshipResolver().resolve(document)

    assert table.parent_id is None


def test_missing_bounding_box():

    heading = make_element(
        ElementType.HEADING,
        "heading",
        None,
    )

    table = make_element(
        ElementType.TABLE,
        "table",
        None,
    )

    document = make_document([heading, table])

    RelationshipResolver().resolve(document)

    assert table.parent_id is None


def test_no_headings():

    table = make_element(
        ElementType.TABLE,
        "table",
        BoundingBox(0.1, 0.2, 0.9, 0.6),
    )

    document = make_document([table])

    RelationshipResolver().resolve(document)

    assert table.parent_id is None


def test_ambiguous_candidates():

    heading_a = make_element(
        ElementType.HEADING,
        "heading-a",
        BoundingBox(0.1, 0.2, 0.9, 0.25),
    )

    heading_b = make_element(
        ElementType.HEADING,
        "heading-b",
        BoundingBox(0.1, 0.2, 0.9, 0.25),
    )

    table = make_element(
        ElementType.TABLE,
        "table",
        BoundingBox(0.1, 0.28, 0.9, 0.6),
    )

    document = make_document([
        heading_a,
        heading_b,
        table,
    ])

    RelationshipResolver().resolve(document)

    assert table.parent_id is None


def test_clear_old_parent():

    table = make_element(
        ElementType.TABLE,
        "table",
        BoundingBox(0.1, 0.2, 0.9, 0.6),
        parent_id="old-heading",
    )

    document = make_document([table])

    RelationshipResolver().resolve(document)

    assert table.parent_id is None


def test_score_decreases_with_distance():
    resolver = RelationshipResolver()

    near_heading = make_element(
        ElementType.HEADING,
        "near",
        BoundingBox(0.1, 0.30, 0.9, 0.35),
    )

    far_heading = make_element(
        ElementType.HEADING,
        "far",
        BoundingBox(0.1, 0.20, 0.9, 0.30),
    )

    table = make_element(
        ElementType.TABLE,
        "table",
        BoundingBox(0.1, 0.4, 0.9, 0.7),
    )

    near_score = resolver.calculate_score(
        near_heading, table
    )

    far_score = resolver.calculate_score(
        far_heading, table
    )

    assert near_score > far_score

    assert near_score == pytest.approx(0.9)
    assert far_score == pytest.approx(0.8)


def test_score_increases_with_overlap():
    resolver = RelationshipResolver()

    full_heading = make_element(
        ElementType.HEADING,
        "full",
        BoundingBox(0.25, 0.2, 0.75, 0.25),
    )

    partial_heading = make_element(
        ElementType.HEADING,
        "partial",
        BoundingBox(0.5, 0.2, 1.0, 0.25),
    )

    table = make_element(
        ElementType.TABLE,
        "table",
        BoundingBox(0.25, 0.3, 0.75, 0.6),
    )

    full_score = resolver.calculate_score(
        full_heading, table
    )

    partial_score = resolver.calculate_score(
        partial_heading, table
    )

    assert full_score > partial_score

    assert full_score == pytest.approx(0.9)
    assert partial_score == pytest.approx(0.55)


def test_score_increases_with_overlap():
    resolver = RelationshipResolver()

    full_heading = make_element(
        ElementType.HEADING,
        "full",
        BoundingBox(0.25, 0.2, 0.75, 0.25),
    )

    partial_heading = make_element(
        ElementType.HEADING,
        "partial",
        BoundingBox(0.5, 0.2, 1.0, 0.25),
    )

    table = make_element(
        ElementType.TABLE,
        "table",
        BoundingBox(0.25, 0.3, 0.75, 0.6),
    )

    full_score = resolver.calculate_score(
        full_heading, table
    )

    partial_score = resolver.calculate_score(
        partial_heading, table
    )

    assert full_score > partial_score

    assert full_score == pytest.approx(0.9)
    assert partial_score == pytest.approx(0.55)


@pytest.mark.parametrize(
    "heading_bottom, table_top, expected",
    [
        (0.1, 0.249, True),
        (0.1, 0.250, True),
        (0.1, 0.251, False),
        (0.25, 0.4, True),
    ],
)
def test_vertical_distance_boundary(
    heading_bottom,
    table_top,
    expected,
):
    resolver = RelationshipResolver()

    heading = make_element(
        ElementType.HEADING,
        "heading",
        BoundingBox(
            0.1, 0.05, 0.9, heading_bottom
        ),
    )

    table = make_element(
        ElementType.TABLE,
        "table",
        BoundingBox(
            0.1, table_top, 0.9, 0.8
        ),
    )

    candidates = resolver.find_candidates(
        table, [heading, table]
    )

    assert (heading in candidates) == expected


@pytest.mark.parametrize(
    "score, expected",
    [
        (0.549, False),
        (0.550, True),
        (0.551, True),
    ],
)
def test_minimum_score_boundary(
    monkeypatch,
    score,
    expected,
):
    resolver = RelationshipResolver()

    heading = make_element(
        ElementType.HEADING,
        "heading",
        BoundingBox(0.1, 0.1, 0.9, 0.15),
    )

    table = make_element(
        ElementType.TABLE,
        "table",
        BoundingBox(0.1, 0.2, 0.9, 0.6),
    )

    monkeypatch.setattr(
        resolver,
        "calculate_score",
        lambda heading, element: score,
    )

    parent = resolver.resolve_parent(
        table, [heading, table]
    )

    assert (parent is heading) == expected


@pytest.mark.parametrize(
    "other_bottom, expected",
    [
        (0.36, None),
        (0.30, "best"),
    ],
)
def test_candidate_score_margin(
    other_bottom,
    expected,
):
    resolver = RelationshipResolver()

    best = make_element(
        ElementType.HEADING,
        "best",
        BoundingBox(0.1, 0.2, 0.9, 0.38),
    )

    other = make_element(
        ElementType.HEADING,
        "other",
        BoundingBox(
            0.1, 0.2, 0.9, other_bottom
        ),
    )

    table = make_element(
        ElementType.TABLE,
        "table",
        BoundingBox(0.1, 0.4, 0.9, 0.7),
    )

    parent = resolver.resolve_parent(
        table, [other, best, table]
    )

    result = parent.id if parent else None

    assert result == expected


def test_reject_low_score_candidate():
    resolver = RelationshipResolver()

    heading = make_element(
        ElementType.HEADING,
        "heading",
        BoundingBox(0.0, 0.05, 0.5, 0.125),
    )

    table = make_element(
        ElementType.TABLE,
        "table",
        BoundingBox(0.25, 0.25, 0.75, 0.6),
    )

    elements = [heading, table]

    candidates = resolver.find_candidates(
        table, elements
    )

    assert heading in candidates

    score = resolver.calculate_score(
        heading, table
    )

    assert score == pytest.approx(0.4)

    assert resolver.resolve_parent(
        table, elements
    ) is None
