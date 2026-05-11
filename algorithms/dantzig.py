from .base import Algorithm

class Dantzig(Algorithm):
    
    def execute(self, matrix: list[list[float]]) -> tuple[list[list[float]], list[list[int | None]]]:
        V = len(matrix)

        dist = [[float('inf')] * V for _ in range(V)]
        dist[0][0] = 0.0

        next_node: list[list[int | None]] = [[None] * V for _ in range(V)]

        for k in range(1, V):
                                                                                   
            for i in range(k):
                                                
                min_to_k = matrix[i][k]
                best_next_to_k = k if matrix[i][k] != float('inf') else None

                for j in range(k):
                    candidate = dist[i][j] + matrix[j][k]
                    if candidate < min_to_k:
                        min_to_k = candidate
                        best_next_to_k = next_node[i][j] if next_node[i][j] is not None else j

                dist[i][k] = min_to_k
                next_node[i][k] = best_next_to_k

                min_from_k = matrix[k][i]
                best_next_from_k = i if matrix[k][i] != float('inf') else None

                for j in range(k):
                    candidate = matrix[k][j] + dist[j][i]
                    if candidate < min_from_k:
                        min_from_k = candidate
                        best_next_from_k = j

                dist[k][i] = min_from_k
                next_node[k][i] = best_next_from_k

            dist[k][k] = 0.0

            for i in range(k):
                for j in range(k):
                    if dist[i][k] + dist[k][j] < dist[i][j]:
                        dist[i][j] = dist[i][k] + dist[k][j]
                        next_node[i][j] = next_node[i][k]

        return dist, next_node
