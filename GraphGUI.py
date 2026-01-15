from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QGroupBox,
    QCheckBox,
    QRadioButton,
    QSpinBox,
    QLabel,
    QTableWidget,
    QDialog,
    QHeaderView,
    QFileDialog,
    QTableWidgetItem,
    QMessageBox,
)
from PySide6.QtCore import Qt, QTimer
import os
import sys
import GraphModule
import datetime
from GraphTools import (
    load_edges_from_file,
    convert_schedule_for_display,
    visualize_graph,
    save_schedule_to_csv,
)


class ScheduleTableDialog(QDialog):
    def __init__(self, schedule_raw, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Таблиця упорядкування")
        self.setMinimumSize(600, 400)

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Упорядкування по процесорах і часах:"))

        schedule_data = convert_schedule_for_display(schedule_raw)
        proc_count = len(schedule_data)
        time_slots = len(schedule_data[0]) if proc_count > 0 else 0

        table = QTableWidget(proc_count, time_slots)
        table.setHorizontalHeaderLabels([str(t + 1) for t in range(time_slots)])
        table.setVerticalHeaderLabels([f"P{p + 1}" for p in range(proc_count)])

        for proc in range(proc_count):
            for t in range(time_slots):
                op = schedule_data[proc][t]
                if op:
                    item = QTableWidgetItem(op)
                    item.setTextAlignment(Qt.AlignCenter)
                    table.setItem(proc, t, item)

        layout.addWidget(table)


class ManualInputDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Ручне введення графа")
        self.setMinimumSize(400, 300)

        layout = QVBoxLayout(self)

        self.table = QTableWidget(0, 2)
        self.table.setHorizontalHeaderLabels(["Вершина A", "Вершина B"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.table)

        btn_layout = QHBoxLayout()

        add_row_btn = QPushButton("Додати зв'язок")
        add_row_btn.clicked.connect(self.add_row)
        btn_layout.addWidget(add_row_btn)

        clear_btn = QPushButton("Очистити")
        clear_btn.clicked.connect(self.clear_table)
        btn_layout.addWidget(clear_btn)

        confirm_btn = QPushButton("Підтвердити")
        confirm_btn.clicked.connect(self.accept)
        btn_layout.addWidget(confirm_btn)

        layout.addLayout(btn_layout)

    def add_row(self):
        row = self.table.rowCount()
        self.table.insertRow(row)

    def clear_table(self):
        self.table.setRowCount(0)

    def get_edges(self):
        edges = []
        for row in range(self.table.rowCount()):
            source_item = self.table.item(row, 0)
            target_item = self.table.item(row, 1)
            if source_item and target_item:
                a = source_item.text().strip()
                b = target_item.text().strip()
                if a and b:
                    edges.append((a, b))
        return edges


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Меню програми")
        self.setGeometry(100, 100, 600, 400)

        layout = QVBoxLayout()

        top_buttons_layout = QHBoxLayout()

        self.load_file_btn = QPushButton("Завантажити граф з файлу")
        self.load_file_btn.clicked.connect(self.load_graph_from_file)
        top_buttons_layout.addWidget(self.load_file_btn)

        self.manual_input_btn = QPushButton("Ручне введення графа")
        self.manual_input_btn.clicked.connect(self.open_manual_input)
        top_buttons_layout.addWidget(self.manual_input_btn)

        layout.addLayout(top_buttons_layout)

        self.graph_block_checkbox = QCheckBox("Побудувати паралельну форму")
        layout.addWidget(self.graph_block_checkbox)

        self.graph_block = QGroupBox("Налаштування побудови графа")
        self.graph_block.setEnabled(False)
        graph_layout = QVBoxLayout()

        self.minimize_length_radio = QRadioButton("Мінімізувати довжину графа")
        self.fixed_width_radio = QRadioButton("Встановити фіксовану ширину ярусу")
        self.max_width_spinbox = QSpinBox()
        self.max_width_spinbox.setMinimum(1)
        self.max_width_spinbox.setMaximum(GraphModule.DEAFULT_WIDTH)
        self.max_width_spinbox.setValue(5)
        self.max_width_spinbox.setEnabled(False)

        graph_layout.addWidget(self.minimize_length_radio)
        graph_layout.addWidget(self.fixed_width_radio)
        graph_layout.addWidget(QLabel("Максимальна кількість вершин на ярусі:"))
        graph_layout.addWidget(self.max_width_spinbox)
        self.graph_block.setLayout(graph_layout)
        layout.addWidget(self.graph_block)

        self.minimize_length_radio.toggled.connect(self.update_graph_mode)
        self.fixed_width_radio.toggled.connect(self.update_graph_mode)

        self.schedule_block_checkbox = QCheckBox("Побудувати упорядкування")
        layout.addWidget(self.schedule_block_checkbox)

        self.schedule_block = QGroupBox("Налаштування упорядкування")
        self.schedule_block.setEnabled(False)
        schedule_layout = QVBoxLayout()

        self.no_limit_radio = QRadioButton("Без обмежень по процесорам")
        self.limited_proc_radio = QRadioButton("З обмеженням по процесорам")

        self.proc_count_spinbox = QSpinBox()
        self.proc_count_spinbox.setMinimum(1)
        self.proc_count_spinbox.setMaximum(GraphModule.DEAFULT_WIDTH)
        self.proc_count_spinbox.setValue(2)
        self.proc_count_spinbox.setEnabled(False)

        self.delay_checkbox = QCheckBox("Враховувати затримку передачі між процесорами")

        schedule_layout.addWidget(self.no_limit_radio)
        schedule_layout.addWidget(self.limited_proc_radio)
        schedule_layout.addWidget(QLabel("Кількість процесорів:"))
        schedule_layout.addWidget(self.proc_count_spinbox)
        schedule_layout.addWidget(self.delay_checkbox)
        self.schedule_block.setLayout(schedule_layout)
        layout.addWidget(self.schedule_block)

        self.no_limit_radio.toggled.connect(self.update_schedule_mode)
        self.limited_proc_radio.toggled.connect(self.update_schedule_mode)

        botom_buttons_layout = QHBoxLayout()

        self.save_button = QPushButton("Зберегти результат")
        self.save_button.clicked.connect(self.save)
        botom_buttons_layout.addWidget(self.save_button)

        self.continue_button = QPushButton("Показати результат")
        self.continue_button.clicked.connect(self.processing)
        botom_buttons_layout.addWidget(self.continue_button)

        layout.addLayout(botom_buttons_layout)

        self.graph_block_checkbox.stateChanged.connect(
            lambda state: self.graph_block.setEnabled(state == 2)
        )
        self.schedule_block_checkbox.stateChanged.connect(
            lambda state: self.schedule_block.setEnabled(state == 2)
        )

        self.setLayout(layout)

        self.minimize_length_radio.setChecked(True)
        self.no_limit_radio.setChecked(True)

    def update_graph_mode(self):
        self.max_width_spinbox.setEnabled(self.fixed_width_radio.isChecked())

    def update_schedule_mode(self):
        is_limited = self.limited_proc_radio.isChecked()
        self.proc_count_spinbox.setEnabled(is_limited)

    def load_graph_from_file(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Оберіть файл графа",
            os.getcwd(),
            "Text files (*.txt);;All files (*)",
        )
        if file_path:
            self.selected_file = file_path
            filename = os.path.basename(file_path)
            self.edges = load_edges_from_file(self.selected_file)
            if not (
                not hasattr(self, "edges") or (self.edges == []) or (self.edges is None)
            ):
                self.load_file_btn.setText(f"Файл: {filename}")
                self.manual_input_btn.setText("Змінити граф")

    def open_manual_input(self):
        if not hasattr(self, "edges") or (self.edges == []) or (self.edges is None):
            dialog = ManualInputDialog(self)
            if dialog.exec():
                self.edges = dialog.get_edges()
                self.manual_input_btn.setText("Змінити граф")
        else:
            dialog = ManualInputDialog(self)
            for a, b in self.edges:
                dialog.add_row()
                row = dialog.table.rowCount() - 1
                dialog.table.setItem(row, 0, QTableWidgetItem(a))
                dialog.table.setItem(row, 1, QTableWidgetItem(b))
            if dialog.exec():
                self.edges = dialog.get_edges()
            if (self.edges == []) or (self.edges is None):
                self.manual_input_btn.setText("Ручне введення графа")

    def processing(self):
        if not hasattr(self, "edges") or not self.edges:
            QMessageBox.warning(self, "Помилка", "Граф не задано!")
            return

        if not (
            self.schedule_block_checkbox.isChecked()
            or self.graph_block_checkbox.isChecked()
        ):
            QMessageBox.warning(self, "Помилка", "Оберіть хоча б один варіант!")
            return

        graph = GraphModule.OperationGraph(self.edges)

        if self.graph_block_checkbox.isChecked():
            if self.fixed_width_radio.isChecked():
                max_per_level = self.max_width_spinbox.value()
            else:
                max_per_level = GraphModule.DEAFULT_WIDTH

            QTimer.singleShot(
                0, lambda: visualize_graph(graph, max_per_level=max_per_level)
            )

        if self.schedule_block_checkbox.isChecked():
            delay = 2 if self.delay_checkbox.isChecked() else 1
            if self.limited_proc_radio.isChecked():
                proc_count = self.proc_count_spinbox.value()
                schedule_graph = GraphModule.schedule(
                    graph, num_processors=proc_count, delay_diff=delay
                )
            else:
                schedule_graph = GraphModule.schedule(graph, delay_diff=delay)

            self.schedule_dialog = ScheduleTableDialog(schedule_graph)
            self.schedule_dialog.setWindowFlag(Qt.Window)
            self.schedule_dialog.show()

    def save(self):
        if not hasattr(self, "edges") or not self.edges:
            QMessageBox.warning(self, "Помилка", "Граф не задано!")
            return

        if not (
            self.schedule_block_checkbox.isChecked()
            or self.graph_block_checkbox.isChecked()
        ):
            QMessageBox.warning(self, "Помилка", "Оберіть хоча б один варіант!")
            return

        dir_path = QFileDialog.getExistingDirectory(
            self, "Виберіть директорію для збереження"
        )

        if not dir_path:
            return

        timestamp = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        result_dir = os.path.join(dir_path, f"results_{timestamp}")
        os.makedirs(result_dir, exist_ok=True)

        graph = GraphModule.OperationGraph(self.edges)

        if self.graph_block_checkbox.isChecked():
            if self.fixed_width_radio.isChecked():
                max_per_level = self.max_width_spinbox.value()
            else:
                max_per_level = GraphModule.DEAFULT_WIDTH

            graph_path = os.path.join(result_dir, "graph.png")
            visualize_graph(graph, filename=graph_path, max_per_level=max_per_level)

        if self.schedule_block_checkbox.isChecked():
            delay = 2 if self.delay_checkbox.isChecked() else 1
            if self.limited_proc_radio.isChecked():
                proc_count = self.proc_count_spinbox.value()
                schedule_graph = GraphModule.schedule(
                    graph, num_processors=proc_count, delay_diff=delay
                )
            else:
                schedule_graph = GraphModule.schedule(graph, delay_diff=delay)

            schedule_path = os.path.join(result_dir, "schedule.csv")
            save_schedule_to_csv(schedule_graph, schedule_path)

        QMessageBox.information(self, "Готово", "Результат успішно збережено!")


def run_gui():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
