import math

from PyQt5.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLabel, QSpinBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox,
    QGroupBox,
)
from PyQt5.QtCore import Qt

from .base_mode import BaseMode
from algorithms.base import Algorithm

class MatrixMode(BaseMode):
    
    def __init__(self, parent=None):
        super().__init__(parent)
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
                        if val < 0:
                            QMessageBox.warning(
                                self, "Помилка",
                                f"Від'ємна вага в комірці ({i + 1}, {j + 1}).\n"
                                "Від'ємні ваги не допускаються.",
                            )
                            return None
                        if val > 1000:
                            QMessageBox.warning(
                                self, "Помилка",
                                f"Занадто велика вага в комірці ({i + 1}, {j + 1}).\n"
                                "Максимальне значення: 1000.",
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

    def display_result(
        self,
        dist: list[list[float]],
        next_node: list[list[int | None]],
        algorithm: Algorithm,
    ):
        size = len(dist)

        self._table_output.setRowCount(size)
        self._table_output.setColumnCount(size)
        self._table_output.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self._table_output.verticalHeader().setSectionResizeMode(QHeaderView.Stretch)

        labels = [str(i + 1) for i in range(size)]
        self._table_output.setHorizontalHeaderLabels(labels)
        self._table_output.setVerticalHeaderLabels(labels)

        for i in range(size):
            for j in range(size):
                val = dist[i][j]
                if math.isinf(val):
                    text = "∞"
                else:
                    text = str(int(val)) if val == int(val) else str(val)
                self._table_output.setItem(i, j, QTableWidgetItem(text))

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
