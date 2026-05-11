from tabulate import tabulate

class FileExporter:
    
    @staticmethod
    def export_to_markdown(matrix: list[list[str]], filename: str = "table.md"):
        
        n = len(matrix)
        headers = [str(x) for x in range(n)]

        table_md = tabulate(matrix, headers, tablefmt="github", showindex="always")

        with open(filename, "w", encoding="utf-8") as f:
            f.write(table_md)
