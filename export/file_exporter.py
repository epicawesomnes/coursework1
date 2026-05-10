from tabulate import tabulate


class FileExporter:
    """Клас для експорту результатів у файл."""

    @staticmethod
    def export_to_markdown(matrix: list[list[str]], filename: str = "table.md"):
        """
        Експортує матрицю у файл у форматі Markdown-таблиці.

        Аргументи:
            matrix:   двовимірний список рядкових значень.
            filename: ім'я файлу для збереження.
        """
        n = len(matrix)
        headers = [str(x) for x in range(n)]

        table_md = tabulate(matrix, headers, tablefmt="github", showindex="always")

        with open(filename, "w", encoding="utf-8") as f:
            f.write(table_md)
