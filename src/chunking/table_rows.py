from table_cell import TableData


def column_label(headers: dict[int, list[str]], columns: range) -> str:
    labels: list[str] = []
    for index in columns:
        label = " / ".join(headers.get(index, [])) or f"Столбец {index + 1}"
        if label not in labels:
            labels.append(label)
    return " / ".join(labels)


def table_rows(table: TableData) -> list[tuple[int, str]]:
    headers: dict[int, list[str]] = {}
    rows: dict[int, list[str]] = {}

    cells = sorted(table.cells, key=lambda cell: (
        cell.row_index, cell.column_index))
    for cell in cells:
        value = " ".join((cell.text or "").split())
        if not value:
            continue

        width = cell.column_span or 1
        columns = range(cell.column_index, cell.column_index + width)
        if cell.is_column_header:
            for index in columns:
                headers.setdefault(index, []).append(value)
            continue

        label = column_label(headers, columns)
        height = cell.row_span or 1
        for row in range(cell.row_index, cell.row_index + height):
            rows.setdefault(row, []).append(f"{label}: {value}")

    if not rows:
        for cell in cells:
            if cell.text and cell.text.strip():
                rows.setdefault(cell.row_index, []).append(cell.text.strip())

    return [(index, " | ".join(values)) for index, values in sorted(rows.items())]
