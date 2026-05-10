import math

from PyQt5.QtCore import QPointF
from PyQt5.QtWidgets import QGraphicsScene, QInputDialog

from .node import Node
from .edge import Edge


class GraphScene(QGraphicsScene):
    """Сцена для інтерактивного редагування графу."""

    MAX_NODES = 20  # Максимальна кількість вузлів (відповідає макс. розміру матриці)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.mode = "Move"
        self.nodes: list[Node] = []
        self.edges: list[Edge] = []
        self.node_counter = 1
        self.temp_node_for_edge: Node | None = None

    # ---- Обробка подій миші ----

    def mousePressEvent(self, event):
        if self.mode == "AddNode":
            if len(self.nodes) >= self.MAX_NODES:
                from PyQt5.QtWidgets import QMessageBox
                QMessageBox.warning(
                    None, "Обмеження",
                    f"Максимальна кількість вузлів: {self.MAX_NODES}.",
                )
            else:
                node = Node(self.node_counter)
                node.setPos(event.scenePos())
                self.addItem(node)
                self.nodes.append(node)
                self.node_counter += 1

        elif self.mode in ("AddEdge", "AddEdgeUndirected"):
            item = self.itemAt(event.scenePos(), self.views()[0].transform())
            if isinstance(item, Node):
                if self.temp_node_for_edge is None:
                    self.temp_node_for_edge = item
                else:
                    if item != self.temp_node_for_edge:
                        weight, ok = QInputDialog.getInt(
                            None, "Вага ребра", "Введіть вагу:", 1, 0, 1000
                        )
                        if ok:
                            directed = (self.mode == "AddEdge")
                            edge = Edge(self.temp_node_for_edge, item, weight, directed=directed)
                            self.addItem(edge)
                            self.edges.append(edge)

                            # Для неорієнтованого ребра — додаємо зворотне
                            if not directed:
                                reverse_edge = Edge(item, self.temp_node_for_edge, weight, directed=False)
                                self.addItem(reverse_edge)
                                self.edges.append(reverse_edge)

                    self.temp_node_for_edge = None
            else:
                self.temp_node_for_edge = None

        super().mousePressEvent(event)

    # ---- Побудова матриці суміжності ----

    def get_adjacency_matrix(self) -> list[list[float]] | None:
        """Побудувати матрицю суміжності з поточного графу на сцені."""
        n = len(self.nodes)
        if n == 0:
            return None

        node_indices = {node: i for i, node in enumerate(self.nodes)}

        matrix = [[float('inf')] * n for _ in range(n)]
        for i in range(n):
            matrix[i][i] = 0.0

        for edge in self.edges:
            src_idx = node_indices[edge.source]
            dest_idx = node_indices[edge.dest]
            matrix[src_idx][dest_idx] = float(edge.weight)

        return matrix

    # ---- Підсвітка шляху ----

    def highlight_path(self, path: list[int]):
        """
        Підсвічує ребра на заданому шляху червоним кольором.
        Скидає попередню підсвітку.

        Аргументи:
            path: список ID вузлів шляху, наприклад [0, 2, 4].
        """
        # Скидаємо підсвітку
        for edge in self.edges:
            edge.set_highlighted(False)

        # Підсвічуємо ребра, що належать шляху
        for k in range(len(path) - 1):
            src_id, dst_id = path[k], path[k + 1]
            for edge in self.edges:
                if edge.source.node_id == src_id and edge.dest.node_id == dst_id:
                    edge.set_highlighted(True)

    def clear_highlight(self):
        """Скидає підсвітку всіх ребер."""
        for edge in self.edges:
            edge.set_highlighted(False)

    # ---- Побудова графу з матриці ----

    def build_from_matrix(self, matrix: list[list[float]]):
        """
        Будує граф з матриці суміжності.
        Вузли розташовуються по колу для наочності.

        Аргументи:
            matrix: матриця суміжності N×N (inf = немає ребра, 0 на діагоналі).
        """
        self.clear_graph()

        n = len(matrix)
        if n == 0:
            return

        # Розташовуємо вузли по колу
        center_x, center_y = 400, 400
        radius = 150 + n * 20  # Більше вузлів — більше коло

        for i in range(n):
            angle = 2 * math.pi * i / n - math.pi / 2  # Починаємо зверху
            x = center_x + radius * math.cos(angle)
            y = center_y + radius * math.sin(angle)

            node = Node(self.node_counter)
            node.setPos(QPointF(x, y))
            self.addItem(node)
            self.nodes.append(node)
            self.node_counter += 1

        # Створюємо ребра
        for i in range(n):
            for j in range(n):
                if i != j and not math.isinf(matrix[i][j]):
                    weight = matrix[i][j]
                    w_int = int(weight) if weight == int(weight) else weight
                    edge = Edge(self.nodes[i], self.nodes[j], w_int)
                    self.addItem(edge)
                    self.edges.append(edge)

    # ---- Очищення графу ----

    def clear_graph(self):
        """Очистити граф повністю."""
        self.clear()
        self.nodes = []
        self.edges = []
        self.node_counter = 1
        self.temp_node_for_edge = None
