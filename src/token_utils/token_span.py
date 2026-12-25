from dataclasses import dataclass


@dataclass(frozen=True)
class TokenSpan:
    start: int
    end: int

    def __post_init__(self) -> None:
        if self.start < 0 or self.start >= self.end:
            raise ValueError("invalid borders")

    @property
    def length(self) -> int:
        return self.end - self.start

    def intersects(self, other: "TokenSpan") -> bool:
        return self.start < other.end and other.start < self.end
