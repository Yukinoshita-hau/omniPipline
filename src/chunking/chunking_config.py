from dataclasses import dataclass


@dataclass(frozen=True)
class ChunkingConfig:
    max_tokens: int = 384
    overlap_tokens: int = 64
    min_tokens: int = 32

    include_section_path: bool = True

    max_section_depth: int = 3
    max_section_tokens: int = 128

    def __post_init__(self) -> None:
        if self.max_tokens <= 0:
            raise ValueError("max_tokens must be positive")

        if self.min_tokens <= 0:
            raise ValueError("min_tokens must be positive")

        if self.min_tokens > self.max_tokens:
            raise ValueError(
                "min_tokens cannot exceed max_tokens"
            )

        if self.overlap_tokens < 0:
            raise ValueError(
                "overlap_tokens cannot be negative"
            )

        if self.overlap_tokens >= self.max_tokens:
            raise ValueError(
                "overlap_tokens must be less than max_tokens"
            )

        if self.max_section_depth <= 0:
            raise ValueError("max_section_depth must be positive")
