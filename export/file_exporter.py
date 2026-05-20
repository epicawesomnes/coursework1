import math

from tabulate import tabulate

from algorithms.base import AlgorithmResult


class FileExporter:

    @staticmethod
    def _format_cell(val: float) -> str:
        """Форматувати значення комірки матриці."""
        if math.isinf(val):
            return "∞"
        return str(int(val)) if val == int(val) else str(val)

    @staticmethod
    def _format_time(seconds: float) -> str:
        """Форматувати час виконання."""
        if seconds < 0.001:
            return f"{seconds * 1_000_000:.1f} мкс"
        if seconds < 1.0:
            return f"{seconds * 1_000:.2f} мс"
        return f"{seconds:.4f} с"

    @staticmethod
    def _matrix_to_md(matrix: list[list[float]]) -> str:
        """Перетворити матрицю у Markdown-таблицю."""
        n = len(matrix)
        headers = [str(i + 1) for i in range(n)]
        rows = []
        for i in range(n):
            row = [FileExporter._format_cell(matrix[i][j]) for j in range(n)]
            rows.append(row)
        return tabulate(rows, headers, tablefmt="github", showindex=[str(i + 1) for i in range(n)])

    @classmethod
    def export_full_result(
        cls, result: AlgorithmResult, filename: str = "table.md",
    ):
        """Експортувати повний результат з усією статистикою у .md файл."""
        lines: list[str] = []

        lines.append("# Результат роботи алгоритму\n")

        # --- Статистика ---
        lines.append("## Статистика виконання\n")
        lines.append(f"| Параметр | Значення |")
        lines.append(f"|---|---|")
        lines.append(f"| Алгоритм | Метод {result.algorithm_name} |")
        lines.append(f"| Часова складність | {result.time_complexity} |")
        lines.append(f"| Час виконання | {cls._format_time(result.execution_time_sec)} |")
        iters_str = f"{result.iterations:,}".replace(",", " ")
        lines.append(f"| Кількість ітерацій | {iters_str} |")
        updates_str = f"{result.updates:,}".replace(",", " ")
        lines.append(f"| Кількість оновлень найкоротшого шляху | {updates_str} |")
        lines.append("")

        # --- Початкова матриця ваг ---
        lines.append("## Початкова матриця ваг\n")
        lines.append(cls._matrix_to_md(result.input_matrix))
        lines.append("")

        # --- Результуюча матриця ---
        lines.append("## Матриця найкоротших шляхів\n")
        lines.append(cls._matrix_to_md(result.dist))
        lines.append("")

        with open(filename, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

    @staticmethod
    def export_to_markdown(matrix: list[list[str]], filename: str = "table.md"):
        """Зворотна сумісність: експорт лише матриці (без статистики)."""
        n = len(matrix)
        headers = [str(x) for x in range(n)]

        table_md = tabulate(matrix, headers, tablefmt="github", showindex="always")

        with open(filename, "w", encoding="utf-8") as f:
            f.write(table_md)
