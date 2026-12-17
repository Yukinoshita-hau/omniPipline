from pathlib import Path

from docling.document_converter import DocumentConverter


path = Path("../data/Список_тем_(1_курс_1_семестр)_ИАД (2).docx")

converter = DocumentConverter()
result = converter.convert(path)

document = result.document

print(f"Status: {result.status}")
print(f"Pages: {len(document.pages)}")

print("\n========== ELEMENTS ==========\n")

for index, (item, level) in enumerate(
    document.iterate_items(
        with_groups=True,
        traverse_pictures=True
    )
):
    print(item)
    item_type = type(item).__name__

    label = getattr(item, "label", None)
    label = getattr(label, "value", label)

    content = getattr(item, "text", "")

    provenance = getattr(item, "prov", None) or []

    page = None
    bbox = None

    if provenance:
        page = provenance[0].page_no
        bbox = provenance[0].bbox

    print(f"\n[{index}]")
    print(f"Type: {item_type}")
    print(f"Label: {label}")
    print(f"Level: {level}")
    print(f"Page: {page}")
    print(f"BBox: {bbox}")
    print(f"Content: {str(content)[:180]}")

    if hasattr(item, "export_to_dataframe"):
        table = item.export_to_dataframe(doc=document)

        print(f"Table shape: {table.shape}")
        print(table.head(5).to_string(index=False))
