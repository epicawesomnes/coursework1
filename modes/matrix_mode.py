import math

from PyQt5.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QSpinBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox,
    QGroupBox,
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

from .base_mode import BaseMode
from algorithms.base import Algorithm, AlgorithmResult


class MatrixMode(BaseMode):

    def __init__(self, parent=None):
        super().__init__(parent)
        self._last_result: AlgorithmResult | None = None
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)

        control_layout = QHBoxLayout()

        self._lbl_size = QLabel("Кількість вершин (V):")
        self._spin_size = QSpinBox()
        self._spin_size.setRange(2, 20)
        self._spin_size.setValue(4)
        self._spin_size.valueChanged.connect(self._update_table_size)

        control_layout.addWidget(self._lbl_size)
        control_layout.addWidget(self._spin_size)
        control_layout.addStretch()

        layout.addLayout(control_layout)

        input_group = QGroupBox("Вхідна матриця (залиште порожнім для ∞)")
        input_layout = QVBoxLayout()
        self._table_input = QTableWidget()
        input_layout.addWidget(self._table_input)
        input_group.setLayout(input_layout)
        layout.addWidget(input_group, stretch=1)

        # --- Панель статистики (прихована до виконання алгоритму) ---
        self._stats_group = QGroupBox("Статистика виконання")
        stats_layout = QVBoxLayout()

        self._lbl_algo_name = QLabel()
        self._lbl_complexity = QLabel()
        self._lbl_exec_time = QLabel()
        self._lbl_iterations = QLabel()
        self._lbl_updates = QLabel()

        for lbl in (
            self._lbl_algo_name, self._lbl_complexity,
            self._lbl_exec_time, self._lbl_iterations, self._lbl_updates,
        ):
            lbl.setFont(QFont("Segoe UI", 10))
            stats_layout.addWidget(lbl)

        self._stats_group.setLayout(stats_layout)
        self._stats_group.setVisible(False)
        layout.addWidget(self._stats_group)

        # --- Результуюча матриця найкоротших шляхів ---
        output_group = QGroupBox("Результат (Матриця найкоротших шляхів)")
        output_layout = QVBoxLayout()
        self._table_output = QTableWidget()
        self._table_output.setEditTriggers(QTableWidget.NoEditTriggers)
        output_layout.addWidget(self._table_output)
        output_group.setLayout(output_layout)
        layout.addWidget(output_group, stretch=1)

        self._update_table_size()

    def _update_table_size(self):

        size = self._spin_size.value()

        for table in [self._table_input, self._table_output]:
            table.setRowCount(size)
            table.setColumnCount(size)
            table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
            table.verticalHeader().setSectionResizeMode(QHeaderView.Stretch)

            labels = [str(i + 1) for i in range(size)]
            table.setHorizontalHeaderLabels(labels)
            table.setVerticalHeaderLabels(labels)

        for i in range(size):
            for j in range(size):
                if i == j:
                    item = QTableWidgetItem("0")
                    item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                    item.setBackground(Qt.lightGray)
                    self._table_input.setItem(i, j, item)
                else:
                    if self._table_input.item(i, j) is None:
                        self._table_input.setItem(i, j, QTableWidgetItem(""))

                if self._table_output.item(i, j) is None:
                    self._table_output.setItem(i, j, QTableWidgetItem(""))

    def get_input_matrix(self) -> list[list[float]] | None:
        size = self._spin_size.value()
        matrix = []

        for i in range(size):
            row = []
            for j in range(size):
                if i == j:
                    row.append(0.0)
                    continue

                item = self._table_input.item(i, j)
                val_str = item.text().strip() if item else ""

                if not val_str:
                    row.append(float('inf'))
                else:
                    try:
                        val = float(val_str)
                        if abs(val) > 1000:
                            QMessageBox.warning(
                                self, "Помилка",
                                f"Занадто велика вага в комірці ({i + 1}, {j + 1}).\n"
                                "Допустимий діапазон: від -1000 до 1000.",
                            )
                            return None
                        row.append(val)
                    except ValueError:
                        QMessageBox.warning(
                            self, "Помилка",
                            f"Некоректне значення в комірці ({i + 1}, {j + 1})",
                        )
                        return None
            matrix.append(row)
        return matrix

    @staticmethod
    def _format_cell(val: float) -> str:
        """Форматувати значення комірки матриці."""
        if math.isinf(val):
            return "∞"
        return str(int(val)) if val == int(val) else str(val)

    def _fill_table(
        self, table: QTableWidget, matrix: list[list[float]],
    ):
        """Заповнити QTableWidget значеннями матриці."""
        size = len(matrix)
        table.setRowCount(size)
        table.setColumnCount(size)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.verticalHeader().setSectionResizeMode(QHeaderView.Stretch)

        labels = [str(i + 1) for i in range(size)]
        table.setHorizontalHeaderLabels(labels)
        table.setVerticalHeaderLabels(labels)

        for i in range(size):
            for j in range(size):
                text = self._format_cell(matrix[i][j])
                table.setItem(i, j, QTableWidgetItem(text))

    @staticmethod
    def _format_time(seconds: float) -> str:
        """Форматувати час виконання у зручний вигляд."""
        if seconds < 0.001:
            return f"{seconds * 1_000_000:.1f} мкс"
        if seconds < 1.0:
            return f"{seconds * 1_000:.2f} мс"
        return f"{seconds:.4f} с"

    def display_result(self, result: AlgorithmResult):
        self._last_result = result

        # --- Статистика ---
        self._lbl_algo_name.setText(
            f"Алгоритм: Метод {result.algorithm_name}"
        )
        self._lbl_complexity.setText(
            f"Часова складність: {result.time_complexity}"
        )
        self._lbl_exec_time.setText(
            f"Час виконання: {self._format_time(result.execution_time_sec)}"
        )
        self._lbl_iterations.setText(
            f"Кількість ітерацій: {result.iterations:,}".replace(",", " ")
        )
        self._lbl_updates.setText(
            f"Кількість оновлень найкоротшого шляху: {result.updates:,}".replace(",", " ")
        )
        self._stats_group.setVisible(True)

        # --- Результуюча матриця ---
        self._fill_table(self._table_output, result.dist)

    def get_last_result(self) -> AlgorithmResult | None:
        """Повернути останній результат виконання алгоритму."""
        return self._last_result

    def get_output_table(self) -> QTableWidget:
        return self._table_output

    def load_matrix(self, matrix: list[list[float]]):

        n = len(matrix)
        self._spin_size.setValue(n)
        self._update_table_size()

        for i in range(n):
            for j in range(n):
                if i == j:
                    item = QTableWidgetItem("0")
                    item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                    item.setBackground(Qt.lightGray)
                elif math.isinf(matrix[i][j]):
                    item = QTableWidgetItem("")
                else:
                    val = matrix[i][j]
                    text = str(int(val)) if val == int(val) else str(val)
                    item = QTableWidgetItem(text)
                self._table_input.setItem(i, j, item)
