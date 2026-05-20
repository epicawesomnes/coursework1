import math

from PyQt5.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QComboBox, QGraphicsView, QGroupBox, QMessageBox,
)
from PyQt5.QtGui import QFont

from .base_mode import BaseMode
from algorithms.base import Algorithm, AlgorithmResult
from graph.graph_scene import GraphScene


class GraphicalMode(BaseMode):

    def __init__(self, parent=None):
        super().__init__(parent)

        self._dist: list[list[float]] | None = None
        self._next_node: list[list[int | None]] | None = None
        self._algorithm: Algorithm | None = None

        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)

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

        self.scene = GraphScene(self)
        self.scene.setSceneRect(0, 0, 2000, 2000)

        self._view = QGraphicsView(self.scene)
        self._view.setViewportUpdateMode(QGraphicsView.FullViewportUpdate)
        layout.addWidget(self._view, stretch=3)

        # --- Панель статистики ---
        self._stats_group = QGroupBox("Статистика виконання")
        stats_layout = QHBoxLayout()

        self._lbl_algo_name = QLabel()
        self._lbl_complexity = QLabel()
        self._lbl_exec_time = QLabel()
        self._lbl_iterations = QLabel()
        self._lbl_updates = QLabel()

        for lbl in (
            self._lbl_algo_name, self._lbl_complexity,
            self._lbl_exec_time, self._lbl_iterations, self._lbl_updates,
        ):
            lbl.setFont(QFont("Segoe UI", 9))
            stats_layout.addWidget(lbl)

        self._stats_group.setLayout(stats_layout)
        self._stats_group.setVisible(False)
        layout.addWidget(self._stats_group)

        # --- Перегляд шляху ---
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
        self._path_group.setVisible(False)
        self._stats_group.setVisible(False)
        self._dist = None
        self._next_node = None
        self._algorithm = None

    def get_input_matrix(self) -> list[list[float]] | None:
        matrix = self.scene.get_adjacency_matrix()
        if matrix is None:
            QMessageBox.warning(self, "Помилка", "Граф порожній! Додайте вузли та ребра.")
            return None
        return matrix

    @staticmethod
    def _format_time(seconds: float) -> str:
        """Форматувати час виконання."""
        if seconds < 0.001:
            return f"{seconds * 1_000_000:.1f} мкс"
        if seconds < 1.0:
            return f"{seconds * 1_000:.2f} мс"
        return f"{seconds:.4f} с"

    def display_result(self, result: AlgorithmResult):
        self._dist = result.dist
        self._next_node = result.next_node
        self._algorithm = type('_Alg', (), {
            'reconstruct_path': staticmethod(Algorithm.reconstruct_path),
        })()

        # --- Статистика ---
        self._lbl_algo_name.setText(f"Алгоритм: Метод {result.algorithm_name}")
        self._lbl_complexity.setText(f"Складність: {result.time_complexity}")
        self._lbl_exec_time.setText(
            f"Час: {self._format_time(result.execution_time_sec)}"
        )
        self._lbl_iterations.setText(
            f"Ітерацій: {result.iterations:,}".replace(",", " ")
        )
        self._lbl_updates.setText(
            f"Оновлень: {result.updates:,}".replace(",", " ")
        )
        self._stats_group.setVisible(True)

        # --- Комбобокси шляху ---
        n = len(result.dist)
        self._combo_from.blockSignals(True)
        self._combo_to.blockSignals(True)

        self._combo_from.clear()
        self._combo_to.clear()
        for i in range(n):
            self._combo_from.addItem(str(i + 1))
            self._combo_to.addItem(str(i + 1))

        if n >= 2:
            self._combo_to.setCurrentIndex(1)

        self._combo_from.blockSignals(False)
        self._combo_to.blockSignals(False)

        self._path_group.setVisible(True)
        self._on_path_selection_changed()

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
            self._lbl_path_info.setText(f"Шляху від {from_idx + 1} до {to_idx + 1} не існує")
        else:
            self.scene.highlight_path(path)
            path_str = " → ".join(str(v + 1) for v in path)
            dist_str = str(int(distance)) if distance == int(distance) else str(distance)
            self._lbl_path_info.setText(f"Шлях: {path_str}  |  Довжина: {dist_str}")
