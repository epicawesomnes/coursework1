import math

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTabWidget, QGroupBox, QMessageBox, QFileDialog,
)

from algorithms import FloydWarshall, Dantzig
from modes import GraphicalMode, MatrixMode
from export import FileExporter
from ui.random_graph_dialog import RandomGraphDialog

class MainWindow(QMainWindow):
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Пошук найкоротших шляхів — Флойд-Воршелл та Данциг")
        self.setGeometry(100, 100, 1200, 700)

        self._floyd = FloydWarshall()
        self._dantzig = Dantzig()

        self._init_ui()

    def _init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        self._tabs = QTabWidget()

        self._graphical_mode = GraphicalMode()
        self._tabs.addTab(self._graphical_mode, "Графічний режим")

        self._matrix_mode = MatrixMode()
        self._tabs.addTab(self._matrix_mode, "Матричний режим")

        main_layout.addWidget(self._tabs, stretch=3)

        buttons_group = QGroupBox("Дії")
        buttons_layout = QHBoxLayout()

        btn_floyd = QPushButton("Метод Флойда-Воршелла")
        btn_floyd.clicked.connect(self._run_floyd_warshall)

        btn_dantzig = QPushButton("Метод Данцига")
        btn_dantzig.clicked.connect(self._run_dantzig)

        self._btn_transfer = QPushButton("Перенести у матрицю →")
        self._btn_transfer.clicked.connect(self._transfer_between_modes)

        btn_export = QPushButton("Експортувати результат у файл")
        btn_export.clicked.connect(self._export_results)

        btn_import = QPushButton("Імпорт матриці з .md")
        btn_import.clicked.connect(self._import_matrix_from_md)

        btn_random = QPushButton("Випадковий граф")
        btn_random.clicked.connect(self._generate_random_graph)

        buttons_layout.addWidget(btn_floyd)
        buttons_layout.addWidget(btn_dantzig)
        buttons_layout.addStretch()
        buttons_layout.addWidget(self._btn_transfer)
        buttons_layout.addStretch()
        buttons_layout.addWidget(btn_random)
        buttons_layout.addWidget(btn_import)
        buttons_layout.addWidget(btn_export)
        buttons_group.setLayout(buttons_layout)
        main_layout.addWidget(buttons_group)

        self._tabs.currentChanged.connect(self._update_transfer_button_text)
        self._update_transfer_button_text()

    def _get_active_mode(self):
        
        return self._tabs.currentWidget()

    def _run_algorithm(self, algorithm, name: str):

        mode = self._get_active_mode()
        matrix = mode.get_input_matrix()
        if matrix is None:
            return

        result = algorithm.execute(matrix)

        # Перевірка на від'ємний цикл
        for i in range(len(result.dist)):
            if result.dist[i][i] < 0:
                QMessageBox.warning(
                    self, "Помилка",
                    "Знайдено від'ємний цикл у графі.\n"
                    "Найкоротші шляхи не можуть бути визначені.",
                )
                return

        mode.display_result(result)
        QMessageBox.information(self, "Успіх", f"Розрахунок методом {name} завершено.")

    def _run_floyd_warshall(self):
        self._run_algorithm(self._floyd, "Флойда-Воршелла")

    def _run_dantzig(self):
        self._run_algorithm(self._dantzig, "Данцига")

    def _export_results(self):

        mode = self._get_active_mode()

        if isinstance(mode, MatrixMode):
            result = mode.get_last_result()
            if result is None:
                QMessageBox.warning(self, "Помилка",
                                    "Немає результатів для експорту. Спочатку виконайте алгоритм.")
                return

            try:
                FileExporter.export_full_result(result)
                QMessageBox.information(self, "Успіх",
                                        "Результат успішно виведено до файлу 'table.md'.")
            except Exception as e:
                QMessageBox.critical(self, "Помилка", f"Не вдалося зберегти файл:\n{e}")

        elif isinstance(mode, GraphicalMode):
            QMessageBox.information(self, "Інформація",
                                    "У графічному режимі результат відображається візуально на графі.\n"
                                    "Для експорту у файл перейдіть у матричний режим.")

    def _update_transfer_button_text(self):
        
        mode = self._get_active_mode()
        if isinstance(mode, GraphicalMode):
            self._btn_transfer.setText("Перенести у матрицю →")
        else:
            self._btn_transfer.setText("← Перенести у граф")

    def _transfer_between_modes(self):
        
        mode = self._get_active_mode()

        if isinstance(mode, GraphicalMode):
                                                                                  
            matrix = mode.scene.get_adjacency_matrix()
            if matrix is None:
                QMessageBox.warning(self, "Помилка",
                                    "Граф порожній! Додайте вузли та ребра.")
                return

            self._matrix_mode.load_matrix(matrix)
            self._tabs.setCurrentWidget(self._matrix_mode)
            n = len(matrix)
            QMessageBox.information(self, "Успіх",
                                    f"Граф перенесено у матрицю ({n}×{n}).")

        elif isinstance(mode, MatrixMode):
                                                                              
            matrix = mode.get_input_matrix()
            if matrix is None:
                return

            self._graphical_mode.scene.build_from_matrix(matrix)
            self._graphical_mode._clear_graph_state()
            self._tabs.setCurrentWidget(self._graphical_mode)
            n = len(matrix)
            QMessageBox.information(self, "Успіх",
                                    f"Матрицю перенесено у граф ({n} вершин).")

    def _generate_random_graph(self):
        """Генерація випадкового графа через діалог."""
        mode = self._get_active_mode()

        # Визначити початкову кількість вершин з активного режиму
        if isinstance(mode, MatrixMode):
            initial_size = mode._spin_size.value()
        elif isinstance(mode, GraphicalMode):
            initial_size = len(mode.scene.nodes) if mode.scene.nodes else 5
        else:
            initial_size = 5

        dialog = RandomGraphDialog(self, initial_size=initial_size)
        if dialog.exec_() != RandomGraphDialog.Accepted:
            return

        matrix = dialog.get_matrix()
        if matrix is None:
            return

        n = len(matrix)

        if isinstance(mode, MatrixMode):
            mode.load_matrix(matrix)
        elif isinstance(mode, GraphicalMode):
            mode.scene.build_from_matrix(matrix)
            mode._clear_graph_state()

        QMessageBox.information(
            self, "Успіх",
            f"Згенеровано випадковий граф із {n} вершинами.",
        )

    def _import_matrix_from_md(self):
        """Імпорт початкової матриці ваг з .md файлу.

        Формат файлу:
          - перший рядок: розмірність матриці (ціле число, 2..20)
          - наступні N рядків: елементи рядка матриці, розділені пробілами
            (порожнє або 'inf' → ∞, числа 0..1000)
        """
        path, _ = QFileDialog.getOpenFileName(
            self, "Імпорт матриці з файлу", "",
            "Markdown файли (*.md);;Усі файли (*)",
        )
        if not path:
            return

        try:
            with open(path, "r", encoding="utf-8") as f:
                lines = [line.strip() for line in f.readlines()]
        except Exception as e:
            QMessageBox.critical(self, "Помилка", f"Не вдалося прочитати файл:\n{e}")
            return

        # --- Видалити порожні рядки ---
        lines = [l for l in lines if l]

        if not lines:
            QMessageBox.warning(self, "Помилка", "Файл порожній.")
            return

        # --- Розмірність ---
        try:
            n = int(lines[0])
        except ValueError:
            QMessageBox.warning(
                self, "Помилка",
                f"Перший рядок файлу має містити розмірність матриці (ціле число).\n"
                f"Отримано: '{lines[0]}'",
            )
            return

        if n < 2 or n > 20:
            QMessageBox.warning(
                self, "Помилка",
                f"Розмірність матриці має бути від 2 до 20.\nОтримано: {n}",
            )
            return

        # --- Перевірка кількості рядків ---
        data_lines = lines[1:]
        if len(data_lines) != n:
            QMessageBox.warning(
                self, "Помилка",
                f"Очікується {n} рядків матриці, але знайдено {len(data_lines)}.\n"
                f"Перевірте формат файлу.",
            )
            return

        # --- Парсинг матриці ---
        matrix: list[list[float]] = []
        for idx, line in enumerate(data_lines):
            tokens = line.split()
            if len(tokens) != n:
                QMessageBox.warning(
                    self, "Помилка",
                    f"Рядок {idx + 1} матриці містить {len(tokens)} елементів, "
                    f"а очікується {n}.\nРядок: '{line}'",
                )
                return

            row: list[float] = []
            for col_idx, token in enumerate(tokens):
                if token.lower() in ("inf", "∞"):
                    row.append(math.inf)
                    continue
                try:
                    val = float(token)
                except ValueError:
                    QMessageBox.warning(
                        self, "Помилка",
                        f"Некоректне значення '{token}' у комірці "
                        f"({idx + 1}, {col_idx + 1}).\n"
                        f"Допустимі: числа, 'inf' або '∞'.",
                    )
                    return

                if not math.isinf(val) and abs(val) > 1000:
                    QMessageBox.warning(
                        self, "Помилка",
                        f"Занадто велика вага ({val}) у комірці ({idx + 1}, {col_idx + 1}).\n"
                        f"Допустимий діапазон: від -1000 до 1000.",
                    )
                    return

                row.append(val)
            matrix.append(row)

        # --- Перевірка діагоналі ---
        for i in range(n):
            if matrix[i][i] != 0:
                QMessageBox.warning(
                    self, "Помилка",
                    f"Діагональний елемент ({i + 1}, {i + 1}) має бути 0, "
                    f"але отримано {matrix[i][i]}.",
                )
                return

        # --- Завантаження у матричний режим ---
        self._matrix_mode.load_matrix(matrix)
        self._tabs.setCurrentWidget(self._matrix_mode)
        QMessageBox.information(
            self, "Успіх",
            f"Матрицю {n}×{n} успішно імпортовано з файлу.",
        )
