from abc import ABC, abstractmethod


class Algorithm(ABC):
    """Абстрактний клас для алгоритмів пошуку найкоротших шляхів."""

    @abstractmethod
    def execute(self, matrix: list[list[float]]) -> tuple[list[list[float]], list[list[int | None]]]:
        """
        Виконує алгоритм пошуку найкоротших шляхів.

        Аргументи:
            matrix: матриця суміжності (ваг) графу.

        Повертає кортеж:
            dist:      матриця найкоротших відстаней.
            next_node: матриця наступних вузлів для відновлення шляху.
                       next_node[i][j] = наступний вузол на найкоротшому шляху від i до j.
                       None — якщо шляху не існує.
        """
        pass

    @staticmethod
    def reconstruct_path(next_node: list[list[int | None]], start: int, end: int) -> list[int]:
        """
        Відновлює найкоротший шлях від start до end
        за допомогою матриці next_node.

        Повертає список вузлів шляху [start, ..., end].
        Повертає порожній список, якщо шляху не існує.
        """
        if next_node[start][end] is None:
            return []

        path = [start]
        current = start
        while current != end:
            current = next_node[current][end]
            if current is None:
                return []
            path.append(current)
        return path
