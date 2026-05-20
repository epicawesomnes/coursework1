import time

from .base import Algorithm, AlgorithmResult


class FloydWarshall(Algorithm):

    name = "Флойда-Воршелла"
    time_complexity = "O(V³)"

    def execute(self, matrix: list[list[float]]) -> AlgorithmResult:
        V = len(matrix)

        # Зберігаємо копію вхідної матриці
        input_copy = [row[:] for row in matrix]

        dist = [row[:] for row in matrix]

        next_node: list[list[int | None]] = [[None] * V for _ in range(V)]
        for i in range(V):
            for j in range(V):
                if i != j and dist[i][j] != float('inf'):
                    next_node[i][j] = j

        iterations = 0
        updates = 0

        start_time = time.perf_counter()

        for k in range(V):
            for i in range(V):
                for j in range(V):
                    iterations += 1
                    if dist[i][k] + dist[k][j] < dist[i][j]:
                        dist[i][j] = dist[i][k] + dist[k][j]
                        next_node[i][j] = next_node[i][k]
                        updates += 1

        elapsed = time.perf_counter() - start_time

        return AlgorithmResult(
            dist=dist,
            next_node=next_node,
            input_matrix=input_copy,
            algorithm_name=self.name,
            time_complexity=self.time_complexity,
            execution_time_sec=elapsed,
            iterations=iterations,
            updates=updates,
        )
