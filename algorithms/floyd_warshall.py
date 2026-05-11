from .base import Algorithm

class FloydWarshall(Algorithm):
    
    def execute(self, matrix: list[list[float]]) -> tuple[list[list[float]], list[list[int | None]]]:
        V = len(matrix)

        dist = [row[:] for row in matrix]

        next_node: list[list[int | None]] = [[None] * V for _ in range(V)]
        for i in range(V):
            for j in range(V):
                if i != j and dist[i][j] != float('inf'):
                    next_node[i][j] = j

        for k in range(V):
            for i in range(V):
                for j in range(V):
                    if dist[i][k] + dist[k][j] < dist[i][j]:
                        dist[i][j] = dist[i][k] + dist[k][j]
                        next_node[i][j] = next_node[i][k]

        return dist, next_node
