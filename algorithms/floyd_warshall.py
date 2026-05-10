from .base import Algorithm


class FloydWarshall(Algorithm):
    """Алгоритм Флойда-Воршелла для пошуку найкоротших шляхів між усіма парами вершин."""

    def execute(self, matrix: list[list[float]]) -> tuple[list[list[float]], list[list[int | None]]]:
        V = len(matrix)

        # Копія матриці для результатів
        dist = [row[:] for row in matrix]

        # Ініціалізація матриці next_node
        next_node: list[list[int | None]] = [[None] * V for _ in range(V)]
        for i in range(V):
            for j in range(V):
                if i != j and dist[i][j] != float('inf'):
                    next_node[i][j] = j

        # Класичний алгоритм Флойда-Воршелла (3 цикли)
        for k in range(V):
            for i in range(V):
                for j in range(V):
                    if dist[i][k] + dist[k][j] < dist[i][j]:
                        dist[i][j] = dist[i][k] + dist[k][j]
                        next_node[i][j] = next_node[i][k]

        return dist, next_node
