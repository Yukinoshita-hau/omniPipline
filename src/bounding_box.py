from __future__ import annotations
from dataclasses import dataclass


@dataclass
class BoundingBox:
    x0: float
    y0: float
    x1: float
    y1: float

    def __post_init__(self) -> None:
        if not (
            0 <= self.x0 < self.x1 <= 1
            and 0 <= self.y0 < self.y1 <= 1
        ):
            raise ValueError("Invalid bounding box coordinates")

    @property
    def width(self) -> float:
        return self.x1 - self.x0

    @property
    def height(self) -> float:
        return self.y1 - self.y0

    @property
    def area(self) -> float:
        return self.width * self.height

    def intersects(self, other: BoundingBox) -> bool:
        return (self.x0 < other.x1 and other.x0 < self.x1
                and self.y0 < other.y1 and other.y0 < self.y1)

    def horizontal_overlap(self, other: BoundingBox) -> float:
        return max(0.0,
                   min(self.x1, other.x1) - max(self.x0, other.x0))

    def vertical_distance(self, other: BoundingBox) -> float:
        return max(0.0,
                   other.y0 - self.y1,
                   self.y0 - other.y1)

    def horizontal_overlap_ratio(
        self,
        other: BoundingBox
    ) -> float:
        min_width = min(self.width, other.width)

        if min_width <= 0:
            return 0.0

        return self.horizontal_overlap(other) / min_width
