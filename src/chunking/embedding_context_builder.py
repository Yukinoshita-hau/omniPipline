

from chunking.chunking_config import ChunkingConfig


class EmbeddingContextBuilder:

    def __init__(
        self,
        config: ChunkingConfig
    ) -> None:
        self.config = config

    def build_prefix(
        self,
        section_path: list[str]
    ) -> str:
        if not self.config.include_section_path:
            return ""

        sections = [section.strip() for section in
                    section_path[-self.config.max_section_depth:] if section.strip()]

        return " / ".join(sections)

    def build(
        self,
        text: str,
        section_path: list[str]
    ) -> str:
        prefix = self.build_prefix(section_path)

        if prefix:
            return prefix + " " + text
        else:
            return text
