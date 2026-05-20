import time

from .base import Algorithm, AlgorithmResult


class Dantzig(Algorithm):

    name = "Данцига"
    time_complexity = "O(V³)"

    def execute(self, matrix: list[list[float]]) -> AlgorithmResult:
        V = len(matrix)

        # Зберігаємо копію вхідної матриці
        input_copy = [row[:] for row in matrix]

        dist = [[float('inf')] * V for _ in range(V)]
        dist[0][0] = 0.0

        next_node: list[list[int | None]] = [[None] * V for _ in range(V)]

        iterations = 0
        updates = 0

        start_time = time.perf_counter()

        for k in range(1, V):
            for i in range(k):
                # --- Шлях до нової вершини k ---
                min_to_k = matrix[i][k]
                best_next_to_k = k if matrix[i][k] != float('inf') else None

                for j in range(k):
                    iterations += 1
                    candidate = dist[i][j] + matrix[j][k]
                    if candidate < min_to_k:
                        min_to_k = candidate
                        best_next_to_k = next_node[i][j] if next_node[i][j] is not None else j
                        updates += 1

                dist[i][k] = min_to_k
                next_node[i][k] = best_next_to_k

                # --- Шлях від нової вершини k ---
                min_from_k = matrix[k][i]
                best_next_from_k = i if matrix[k][i] != float('inf') else None

                for j in range(k):
                    iterations += 1
                    candidate = matrix[k][j] + dist[j][i]
                    if candidate < min_from_k:
                        min_from_k = candidate
                        best_next_from_k = j
                        updates += 1

                dist[k][i] = min_from_k
                next_node[k][i] = best_next_from_k

            dist[k][k] = 0.0

            # --- Оновлення існуючих шляхів через k ---
            for i in range(k):
                for j in range(k):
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
