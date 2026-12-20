from pathlib import Path

from docling.document_converter import DocumentConverter
from docling_core.types.doc import TableItem


path = Path("../data/resume.pdf")

converter = DocumentConverter()

result = converter.convert(path)

document = result.document

for item, level in document.iterate_items():

    if not isinstance(item, TableItem):
        continue

    print("\nTABLE")
    print("Level:", level)

    data = item.data

    print("Rows:", data.num_rows)
    print("Columns:", data.num_cols)
    print("Cells:", len(data.table_cells))

    for cell in data.table_cells[:10]:
        print("\nCELL")
        print(cell.model_dump())
