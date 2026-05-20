from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class AlgorithmResult:
    """Результат виконання алгоритму з усіма метриками."""

    dist: list[list[float]]
    next_node: list[list[int | None]]
    input_matrix: list[list[float]]
    algorithm_name: str
    time_complexity: str
    execution_time_sec: float
    iterations: int
    updates: int


class Algorithm(ABC):

    # Ім'я та складність — визначаються у підкласах
    name: str = ""
    time_complexity: str = ""

    @abstractmethod
    def execute(
        self, matrix: list[list[float]],
    ) -> AlgorithmResult:
        """Виконати алгоритм і повернути результат із метриками."""
        pass

    @staticmethod
    def reconstruct_path(
        next_node: list[list[int | None]], start: int, end: int,
    ) -> list[int]:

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
