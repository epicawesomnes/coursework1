import math

from PyQt5.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QComboBox, QGraphicsView, QGroupBox, QMessageBox,
)

from .base_mode import BaseMode
from algorithms.base import Algorithm
from graph.graph_scene import GraphScene


class GraphicalMode(BaseMode):
    """
    Графічний режим: користувач малює граф, виконує алгоритм,
    потім обирає пару вузлів — між ними відображається найкоротший шлях
    червоним кольором.
    """

    def __init__(self, parent=None):
        super().__init__(parent)

        self._dist: list[list[float]] | None = None
        self._next_node: list[list[int | None]] | None = None
        self._algorithm: Algorithm | None = None

        self._init_ui()

    # ---- Побудова інтерфейсу ----

    def _init_ui(self):
        layout = QVBoxLayout(self)

        # Тулбар
        toolbar_layout = QHBoxLayout()

        btn_move = QPushButton("Перемістити")
        btn_move.clicked.connect(lambda: self._set_mode("Move"))

        btn_add_node = QPushButton("Додати вузол")
        btn_add_node.clicked.connect(lambda: self._set_mode("AddNode"))

        btn_add_edge = QPushButton("Орієнтоване ребро")
        btn_add_edge.clicked.connect(lambda: self._set_mode("AddEdge"))

        btn_add_edge_undir = QPushButton("Неорієнтоване ребро")
        btn_add_edge_undir.clicked.connect(lambda: self._set_mode("AddEdgeUndirected"))

        btn_clear = QPushButton("Очистити граф")
        btn_clear.clicked.connect(self._clear_graph)

        self._lbl_mode = QLabel("Режим: Переміщення")

        toolbar_layout.addWidget(btn_move)
        toolbar_layout.addWidget(btn_add_node)
        toolbar_layout.addWidget(btn_add_edge)
        toolbar_layout.addWidget(btn_add_edge_undir)
        toolbar_layout.addWidget(btn_clear)
        toolbar_layout.addStretch()
        toolbar_layout.addWidget(self._lbl_mode)

        layout.addLayout(toolbar_layout)

        # Сцена та вигляд
        self.scene = GraphScene(self)
        self.scene.setSceneRect(0, 0, 2000, 2000)

        self._view = QGraphicsView(self.scene)
        layout.addWidget(self._view, stretch=3)

        # Панель вибору шляху (прихована до виконання алгоритму)
        self._path_group = QGroupBox("Перегляд найкоротшого шляху")
        path_layout = QHBoxLayout()

        path_layout.addWidget(QLabel("Від вершини:"))
        self._combo_from = QComboBox()
        self._combo_from.currentIndexChanged.connect(self._on_path_selection_changed)
        path_layout.addWidget(self._combo_from)

        path_layout.addWidget(QLabel("До вершини:"))
        self._combo_to = QComboBox()
        self._combo_to.currentIndexChanged.connect(self._on_path_selection_changed)
        path_layout.addWidget(self._combo_to)

        path_layout.addStretch()

        self._lbl_path_info = QLabel("")
        path_layout.addWidget(self._lbl_path_info)

        self._path_group.setLayout(path_layout)
        self._path_group.setVisible(False)
        layout.addWidget(self._path_group)

    # ---- Режими графічного редактору ----

    def _set_mode(self, mode: str):
        self.scene.mode = mode
        self.scene.temp_node_for_edge = None
        mode_titles = {
            "Move": "Переміщення",
            "AddNode": "Додавання вузлів",
            "AddEdge": "Додавання орієнтованих ребер (клік на Вузол 1, потім на Вузол 2)",
            "AddEdgeUndirected": "Додавання неорієнтованих ребер (клік на Вузол 1, потім на Вузол 2)",
        }
        self._lbl_mode.setText(f"Режим: {mode_titles[mode]}")

    def _clear_graph(self):
        self.scene.clear_graph()
        self._clear_graph_state()

    def _clear_graph_state(self):
        """Скидає стан алгоритму (без очищення графу)."""
        self._path_group.setVisible(False)
        self._dist = None
        self._next_node = None
        self._algorithm = None

    # ---- Реалізація абстрактних методів BaseMode ----

    def get_input_matrix(self) -> list[list[float]] | None:
        matrix = self.scene.get_adjacency_matrix()
        if matrix is None:
            QMessageBox.warning(self, "Помилка", "Граф порожній! Додайте вузли та ребра.")
            return None
        return matrix

    def display_result(
        self,
        dist: list[list[float]],
        next_node: list[list[int | None]],
        algorithm: Algorithm,
    ):
        self._dist = dist
        self._next_node = next_node
        self._algorithm = algorithm

        # Заповнюємо ComboBox-и номерами вузлів
        n = len(dist)
        self._combo_from.blockSignals(True)
        self._combo_to.blockSignals(True)

        self._combo_from.clear()
        self._combo_to.clear()
        for i in range(n):
            self._combo_from.addItem(str(i))
            self._combo_to.addItem(str(i))

        if n >= 2:
            self._combo_to.setCurrentIndex(1)

        self._combo_from.blockSignals(False)
        self._combo_to.blockSignals(False)

        self._path_group.setVisible(True)
        self._on_path_selection_changed()

    # ---- Вибір пари вузлів для відображення шляху ----

    def _on_path_selection_changed(self):
        if self._dist is None or self._next_node is None or self._algorithm is None:
            return

        from_idx = self._combo_from.currentIndex()
        to_idx = self._combo_to.currentIndex()

        if from_idx < 0 or to_idx < 0:
            return

        if from_idx == to_idx:
            self.scene.clear_highlight()
            self._lbl_path_info.setText("Оберіть різні вершини")
            return

        distance = self._dist[from_idx][to_idx]
        path = self._algorithm.reconstruct_path(self._next_node, from_idx, to_idx)

        if not path or math.isinf(distance):
            self.scene.clear_highlight()
            self._lbl_path_info.setText(f"Шляху від {from_idx} до {to_idx} не існує")
        else:
            self.scene.highlight_path(path)
            path_str = " → ".join(str(v) for v in path)
            dist_str = str(int(distance)) if distance == int(distance) else str(distance)
            self._lbl_path_info.setText(f"Шлях: {path_str}  |  Довжина: {dist_str}")
