from abc import ABC, abstractmethod

class Algorithm(ABC):
    
    @abstractmethod
    def execute(self, matrix: list[list[float]]) -> tuple[list[list[float]], list[list[int | None]]]:
        
        pass

    @staticmethod
    def reconstruct_path(next_node: list[list[int | None]], start: int, end: int) -> list[int]:
        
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
