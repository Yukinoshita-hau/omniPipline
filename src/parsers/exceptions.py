class DocumentProcessingError(Exception):
    pass


class UnsupportedFormatError(DocumentProcessingError):
    pass


class DocumentParsingError(DocumentProcessingError):
    pass
