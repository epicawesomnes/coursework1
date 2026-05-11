from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTabWidget, QGroupBox, QMessageBox,
)

from algorithms import FloydWarshall, Dantzig
from modes import GraphicalMode, MatrixMode
from export import FileExporter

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

        buttons_layout.addWidget(btn_floyd)
        buttons_layout.addWidget(btn_dantzig)
        buttons_layout.addStretch()
        buttons_layout.addWidget(self._btn_transfer)
        buttons_layout.addStretch()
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

        dist, next_node = algorithm.execute(matrix)
        mode.display_result(dist, next_node, algorithm)
        QMessageBox.information(self, "Успіх", f"Розрахунок методом {name} завершено.")

    def _run_floyd_warshall(self):
        self._run_algorithm(self._floyd, "Флойда-Воршелла")

    def _run_dantzig(self):
        self._run_algorithm(self._dantzig, "Данцига")

    def _export_results(self):
        
        mode = self._get_active_mode()

        if isinstance(mode, MatrixMode):
            table = mode.get_output_table()
            n = table.rowCount()
            if n == 0:
                QMessageBox.warning(self, "Помилка",
                                    "Немає результатів для експорту. Спочатку виконайте алгоритм.")
                return

            first_item = table.item(0, 0)
            if first_item is None or first_item.text().strip() == "":
                QMessageBox.warning(self, "Помилка",
                                    "Немає результатів для експорту. Спочатку виконайте алгоритм.")
                return

            matrix_to_export = []
            for i in range(n):
                row = []
                for j in range(n):
                    item = table.item(i, j)
                    row.append(item.text().strip() if item else "")
                matrix_to_export.append(row)

            try:
                FileExporter.export_to_markdown(matrix_to_export)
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
