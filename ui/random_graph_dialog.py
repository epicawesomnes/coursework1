import random

from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QSpinBox,
    QCheckBox, QPushButton, QGroupBox, QMessageBox,
)

from algorithms import FloydWarshall


class RandomGraphDialog(QDialog):
    """Діалог для генерації випадкового графа."""

    def __init__(self, parent=None, initial_size=5):
        super().__init__(parent)
        self.setWindowTitle("Генерація випадкового графа")
        self.setMinimumWidth(380)

        self._matrix: list[list[float]] | None = None
        self._init_ui(initial_size)

    def _init_ui(self, initial_size: int):
        layout = QVBoxLayout(self)

        # --- Кількість вершин ---
        size_layout = QHBoxLayout()
        size_layout.addWidget(QLabel("Кількість вершин:"))
        self._spin_vertices = QSpinBox()
        self._spin_vertices.setRange(2, 20)
        self._spin_vertices.setValue(initial_size)
        size_layout.addWidget(self._spin_vertices)
        size_layout.addStretch()
        layout.addLayout(size_layout)

        # --- Щільність ребер ---
        density_layout = QHBoxLayout()
        density_layout.addWidget(QLabel("Щільність ребер (%):"))
        self._spin_density = QSpinBox()
        self._spin_density.setRange(10, 100)
        self._spin_density.setValue(50)
        self._spin_density.setSuffix(" %")
        density_layout.addWidget(self._spin_density)
        density_layout.addStretch()
        layout.addLayout(density_layout)

        # --- Діапазон ваг ---
        weight_group = QGroupBox("Діапазон ваг")
        weight_layout = QHBoxLayout()

        weight_layout.addWidget(QLabel("Мін:"))
        self._spin_min_weight = QSpinBox()
        self._spin_min_weight.setRange(1, 1000)
        self._spin_min_weight.setValue(1)
        weight_layout.addWidget(self._spin_min_weight)

        weight_layout.addWidget(QLabel("Макс:"))
        self._spin_max_weight = QSpinBox()
        self._spin_max_weight.setRange(1, 1000)
        self._spin_max_weight.setValue(20)
        weight_layout.addWidget(self._spin_max_weight)

        weight_group.setLayout(weight_layout)
        layout.addWidget(weight_group)

        # --- Від'ємні ваги ---
        self._chk_negative = QCheckBox("Дозволити від'ємні ваги")
        self._chk_negative.toggled.connect(self._on_negative_toggled)
        layout.addWidget(self._chk_negative)

        # --- Кнопки ---
        btn_layout = QHBoxLayout()

        btn_generate = QPushButton("Згенерувати")
        btn_generate.clicked.connect(self._generate)
        btn_generate.setDefault(True)

        btn_cancel = QPushButton("Скасувати")
        btn_cancel.clicked.connect(self.reject)

        btn_layout.addStretch()
        btn_layout.addWidget(btn_generate)
        btn_layout.addWidget(btn_cancel)
        layout.addLayout(btn_layout)

    # ------------------------------------------------------------------
    def _on_negative_toggled(self, checked: bool):
        """Оновити діапазон мінімальної ваги при зміні прапорця."""
        if checked:
            self._spin_min_weight.setRange(-1000, -1)
            self._spin_min_weight.setValue(-10)
        else:
            self._spin_min_weight.setRange(1, 1000)
            self._spin_min_weight.setValue(1)

    # ------------------------------------------------------------------
    def _generate(self):
        n = self._spin_vertices.value()
        density = self._spin_density.value() / 100.0
        min_w = self._spin_min_weight.value()
        max_w = self._spin_max_weight.value()

        if min_w > max_w:
            QMessageBox.warning(
                self, "Помилка",
                "Мінімальна вага не може бути більшою за максимальну.",
            )
            return

        max_attempts = 100
        has_negative = min_w < 0
        fw = FloydWarshall() if has_negative else None

        for _ in range(max_attempts):
            matrix = self._create_random_matrix(n, density, min_w, max_w)

            # Перевірка на від'ємні цикли (тільки коли є від'ємні ваги)
            if has_negative:
                result = fw.execute(matrix)
                if any(result.dist[i][i] < 0 for i in range(n)):
                    continue

            self._matrix = matrix
            self.accept()
            return

        QMessageBox.warning(
            self, "Помилка",
            "Не вдалося згенерувати граф без від'ємних циклів "
            f"за {max_attempts} спроб.\n"
            "Спробуйте змінити параметри:\n"
            "  • зменшити абсолютне значення від'ємних ваг\n"
            "  • збільшити максимальну вагу\n"
            "  • зменшити щільність ребер",
        )

    # ------------------------------------------------------------------
    @staticmethod
    def _create_random_matrix(
        n: int, density: float, min_w: int, max_w: int,
    ) -> list[list[float]]:
        """Створити випадкову матрицю суміжності."""
        matrix = [[float('inf')] * n for _ in range(n)]
        for i in range(n):
            matrix[i][i] = 0.0

        for i in range(n):
            for j in range(n):
                if i != j and random.random() < density:
                    matrix[i][j] = float(random.randint(min_w, max_w))

        return matrix

    # ------------------------------------------------------------------
    def get_matrix(self) -> list[list[float]] | None:
        return self._matrix
