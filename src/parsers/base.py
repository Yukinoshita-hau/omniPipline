from abc import ABC, abstractmethod

from document import Document
from models import DocumentProfile


class BaseParser(ABC):

    @abstractmethod
    def parse(
        self,
        data: bytes,
        profiles: DocumentProfile
    ) -> Document:
        pass
