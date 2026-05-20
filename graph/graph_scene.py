import math

from PyQt5.QtCore import QPointF
from PyQt5.QtWidgets import QGraphicsScene, QInputDialog

from .node import Node
from .edge import Edge

class GraphScene(QGraphicsScene):
    
    MAX_NODES = 20                                                                   

    def __init__(self, parent=None):
        super().__init__(parent)
        self.mode = "Move"
        self.nodes: list[Node] = []
        self.edges: list[Edge] = []
        self.node_counter = 1
        self.temp_node_for_edge: Node | None = None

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
                        weight, ok = QInputDialog.getDouble(
                            None, "Вага ребра", "Введіть вагу:", 1.0, -1000.0, 1000.0, 2
                        )
                        if ok:
                            directed = (self.mode == "AddEdge")

                            def update_or_create_edge(src, dst, w, d):
                                for e in self.edges:
                                    if e.source == src and e.dest == dst:
                                        e.weight = w
                                        e.directed = d
                                        e.update()
                                        return
                                new_e = Edge(src, dst, w, directed=d)
                                self.addItem(new_e)
                                self.edges.append(new_e)

                            update_or_create_edge(self.temp_node_for_edge, item, weight, directed)

                            if not directed:
                                update_or_create_edge(item, self.temp_node_for_edge, weight, False)

                    self.temp_node_for_edge = None
            else:
                self.temp_node_for_edge = None

        super().mousePressEvent(event)

    def get_adjacency_matrix(self) -> list[list[float]] | None:
        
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

    def highlight_path(self, path: list[int]):
        
        for edge in self.edges:
            edge.set_highlighted(False)

        for k in range(len(path) - 1):
            src_idx, dst_idx = path[k], path[k + 1]
            src_node = self.nodes[src_idx]
            dst_node = self.nodes[dst_idx]
            for edge in self.edges:
                if edge.source == src_node and edge.dest == dst_node:
                    edge.set_highlighted(True)

    def clear_highlight(self):
        
        for edge in self.edges:
            edge.set_highlighted(False)

    def build_from_matrix(self, matrix: list[list[float]]):
        
        self.clear_graph()

        n = len(matrix)
        if n == 0:
            return

        center_x, center_y = 400, 400
        radius = 150 + n * 20                               

        for i in range(n):
            angle = 2 * math.pi * i / n - math.pi / 2                    
            x = center_x + radius * math.cos(angle)
            y = center_y + radius * math.sin(angle)

            node = Node(self.node_counter)
            node.setPos(QPointF(x, y))
            self.addItem(node)
            self.nodes.append(node)
            self.node_counter += 1

        for i in range(n):
            for j in range(n):
                if i != j and not math.isinf(matrix[i][j]):
                    weight = matrix[i][j]
                    w_int = int(weight) if weight == int(weight) else weight
                    edge = Edge(self.nodes[i], self.nodes[j], w_int)
                    self.addItem(edge)
                    self.edges.append(edge)

    def clear_graph(self):
        
        self.clear()
        self.nodes = []
        self.edges = []
        self.node_counter = 1
        self.temp_node_for_edge = None
