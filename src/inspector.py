from io import BytesIO
from pathlib import Path
from unicodedata import category
from zipfile import BadZipFile, ZipFile

from models import DocumentProfile
from parsers.router import ParserRouter
from parsers.txt_parser import TxtParser


def is_text(data: bytes, encoding: str) -> bool:

    try:
        text = data.decode(encoding)

    except UnicodeDecodeError:
        return False

    for char in text:
        if category(char) == "Cc":
            if char not in "\n\r\t":
                return False

    return True


def it_is_docx_or_xlsx(data: bytes) -> str | None:
    try:
        with ZipFile(BytesIO(data)) as archive:
            names = archive.namelist()

            if "word/document.xml" in names:
                return "docx"

            elif "xl/workbook.xml" in names:
                return "xlsx"
    except BadZipFile:
        return None

    return None


def detect_format(data: bytes) -> str:

    docx_or_xlsx = it_is_docx_or_xlsx(data)

    if docx_or_xlsx is not None:
        return docx_or_xlsx

    signatures = {
        b"\x89PNG\r\n\x1a\n": "png",
        b"\xff\xd8\xff": "jpeg",
        b"GIF87a": "gif",
        b"GIF89a": "gif",
        b"%PDF-": "pdf",
        b"PK\x03\x04": "zip",
    }

    for signature, format_name in signatures.items():
        if data.startswith(signature):
            return format_name
            break

    return "unknown"


def get_signature(data: bytes) -> str:
    return data[:16].hex(" ")


def detect_encoding(data: bytes) -> str | None:
    BOMS = [
        (b"\x00\x00\xfe\xff", "utf-32"),
        (b"\xff\xfe\x00\x00", "utf-32"),
        (b"\xef\xbb\xbf",     "utf-8-sig"),
        (b"\xfe\xff",         "utf-16"),
        (b"\xff\xfe",         "utf-16"),
    ]

    for bom, encoding in BOMS:
        if data.startswith(bom):
            try:
                data.decode(encoding)
                return encoding

            except UnicodeDecodeError as e:
                print(f"Нe удалось декодировать как {encoding}: {e}")
                return None

    for encoding in ("utf-8", "cp1251"):
        try:
            data.decode(encoding)
            return encoding

        except UnicodeDecodeError:
            continue

    return None


def inspect_document(
    path: Path,
    data: bytes
) -> DocumentProfile:

    extension = path.suffix.lstrip(".").lower()
    detected_format = detect_format(data)

    encoding = None

    if detected_format == "unknown" and extension == "txt":
        detected_encoding = detect_encoding(data)

        if (
            detected_encoding is not None
            and is_text(data, detected_encoding)
        ):
            detected_format = "txt"
            encoding = detected_encoding

    document = DocumentProfile(
        filename=path.name,
        extension=path.suffix.lstrip("."),
        detected_format=detected_format,
        size_bytes=len(data),
        encoding=encoding,
        signature=get_signature(data)
    )

    return document


path = Path(
    "../data/manga_bot_brand_faq_policies_catalog.txt"
)

data = path.read_bytes()

profile = inspect_document(path, data)

router = ParserRouter()
router.register("txt", TxtParser())

document = router.parse(data, profile)

print(document.metadata)
print("Elements:", len(document.elements))

for element in document.elements[:10]:
    print(
        element.reading_order,
        element.element_type,
        element.content
    )
