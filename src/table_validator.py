from src.table_cell import TableCell, TableData


class TableValidator:

    def validate_dimensions(
        self,
        table: TableData
    ) -> bool:
        return table.row_count > 0 and table.column_count > 0

    def validate_cell_bounds(
        self,
        cell: TableCell,
        table: TableData
    ) -> bool:
        return (cell.row_index >= 0
                and cell.column_index >= 0
                and cell.row_span > 0
                and cell.column_span > 0
                and cell.row_index + cell.row_span <= table.row_count
                and cell.column_index + cell.column_span <= table.column_count)

    def find_overlaps(
        self,
        table: TableData
    ) -> list[tuple[int, int]]:

        occupied: set[tuple[int, int]] = set()
        overlaps: set[tuple[int, int]] = set()

        for cell in table.cells:
            if not self.validate_cell_bounds(cell, table):
                continue

            for row in range(
                cell.row_index,
                cell.row_index + cell.row_span
            ):
                for col in range(
                    cell.column_index,
                    cell.column_index + cell.column_span
                ):
                    position = (row, col)

                    if position in occupied:
                        overlaps.add(position)

                    occupied.add(position)

        return sorted(overlaps)
