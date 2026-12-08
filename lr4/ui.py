import sys
import os
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QTextEdit, QLineEdit, QDoubleSpinBox,
    QTabWidget, QMessageBox, QSpinBox
)
from PyQt6.QtCore import QThread, pyqtSignal

import logic


# отдельный поток для выполнения сравнения производительности
class BenchmarkWorker(QThread):
    # сигналы для передачи результата или сообщения об ошибке
    success = pyqtSignal(dict)
    failed = pyqtSignal(str)

    def __init__(self, limit, step, workers=None):
        super().__init__()

        # сохранение параметров вычислений
        self.limit = limit
        self.step = step
        self.workers = workers

    def run(self):
        # выполнение вычислений в отдельном потоке
        try:
            result = logic.compare(self.limit, self.step, self.workers)

            # передача результата в главное окно
            self.success.emit(result)
        except Exception as e:
            # передача сообщения об ошибке
            self.failed.emit(str(e))


# главное окно приложения
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        # настройка заголовка и размеров окна
        self.setWindowTitle("Лабораторная работа №4 — Генераторы")
        self.resize(800, 600)

        # Создаем основной контейнер
        central_widget = QWidget()
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Верхняя панель с кнопкой выхода
        header_layout = QHBoxLayout()
        header_layout.addStretch()  # Растягиваем пространство слева

        # Простая кнопка выхода с буквой X
        exit_btn = QPushButton("X")
        exit_btn.setFixedSize(30, 30)
        exit_btn.setFont(exit_btn.font())  # Используем стандартный шрифт
        # Делаем текст жирным для читаемости
        font = exit_btn.font()
        font.setBold(True)
        exit_btn.setFont(font)

        exit_btn.clicked.connect(self.close)
        exit_btn.setToolTip("Закрыть приложение")

        header_layout.addWidget(exit_btn)

        main_layout.addLayout(header_layout)

        # создание центрального виджета с вкладками
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)

        self.setCentralWidget(central_widget)

        # создание вкладок приложения
        self._create_linear_tab()
        self._create_triangles_tab()
        self._create_unique_tab()
        self._create_performance_tab()
        self._create_help_tab()  # Новая вкладка справки

        # ссылка на текущий рабочий поток
        self.worker = None

    def _create_linear_tab(self):
        # создание вкладки линейной функции
        widget = QWidget()
        layout = QVBoxLayout()

        # описание функции и параметров генерации
        info = QLabel(
            "f(x) = 0.5x - 2\n"
            "Диапазон: [0; 100], шаг: 0.01\n"
            "Выводятся первые 50 значений"
        )
        layout.addWidget(info)

        # поле ввода верхней границы диапазона
        limit_layout = QHBoxLayout()
        limit_layout.addWidget(QLabel("Верхняя граница:"))

        self.limit_spin = QDoubleSpinBox()
        self.limit_spin.setRange(0.01, 10000.0)
        self.limit_spin.setValue(100.0)
        self.limit_spin.setSingleStep(1.0)

        limit_layout.addWidget(self.limit_spin)
        layout.addLayout(limit_layout)

        # кнопка отображения первых 50 значений
        btn = QPushButton("Показать первые 50 значений")
        btn.clicked.connect(self._run_linear)
        layout.addWidget(btn)

        # поле вывода результатов
        self.linear_output = QTextEdit()
        self.linear_output.setReadOnly(True)
        layout.addWidget(self.linear_output)

        # добавление интерфейса на вкладку
        widget.setLayout(layout)
        self.tabs.addTab(widget, "Линейная функция")

    def _run_linear(self):
        # получение значений линейной функции из генератора
        try:
            limit = self.limit_spin.value()
            gen = logic.linear_generator(limit)
            values = []

            # получение первых 50 значений генератора
            for i, val in enumerate(gen):
                if i >= 50:
                    break

                values.append(f"x = {i * logic.STEP:.4f}  ->  f(x) = {val:.4f}")

            # вывод результатов
            self.linear_output.setText("\n".join(values))
        except Exception as e:
            self.linear_output.setText(f"Ошибка: {e}")

    def _create_triangles_tab(self):
        # создание вкладки проверки троек чисел
        widget = QWidget()
        layout = QVBoxLayout()

        # описание диапазона и условий проверки
        info = QLabel(
            "Перебор троек (a, b, c) из диапазона [2; 20].\n"
            "Проверка: могут ли быть сторонами треугольника.\n"
            "Выводятся первые 20 троек."
        )
        layout.addWidget(info)

        # кнопка отображения первых 20 троек
        btn = QPushButton("Показать первые 20 троек")
        btn.clicked.connect(self._run_triangles)
        layout.addWidget(btn)

        # поле вывода результатов проверки
        self.triangles_output = QTextEdit()
        self.triangles_output.setReadOnly(True)
        layout.addWidget(self.triangles_output)

        # добавление интерфейса на вкладку
        widget.setLayout(layout)
        self.tabs.addTab(widget, "Треугольники")

    def _run_triangles(self):
        # получение троек чисел и результатов их проверки
        try:
            gen = logic.triangle_generator(2, 20)
            lines = []

            # получение первых 20 троек
            for i, (a, b, c, ok) in enumerate(gen):
                if i >= 20:
                    break

                lines.append(f"{a} {b} {c} -> {ok}")

            # вывод результатов проверки
            self.triangles_output.setText("\n".join(lines))
        except Exception as e:
            self.triangles_output.setText(f"Ошибка: {e}")

    def _create_unique_tab(self):
        # создание вкладки поиска наибольших уникальных чисел
        widget = QWidget()
        layout = QVBoxLayout()

        # инструкция по вводу последовательности
        info = QLabel("Введите целые числа через пробел:")
        layout.addWidget(info)

        # поле ввода последовательности чисел
        self.unique_input = QLineEdit()
        self.unique_input.setPlaceholderText("Например: 5 1 9 3 9 7 1 8 10")
        layout.addWidget(self.unique_input)

        # кнопка поиска четырех наибольших уникальных чисел
        btn = QPushButton("Найти 4 наибольших уникальных")
        btn.clicked.connect(self._run_unique)
        layout.addWidget(btn)

        # поле вывода результата
        self.unique_output = QTextEdit()
        self.unique_output.setReadOnly(True)
        layout.addWidget(self.unique_output)

        # добавление интерфейса на вкладку
        widget.setLayout(layout)
        self.tabs.addTab(widget, "Наибольшие уникальные")

    def _run_unique(self):
        # обработка введенной последовательности чисел
        try:
            text = self.unique_input.text()
            result = logic.top4_unique(text)

            # вывод найденных чисел через пробел
            self.unique_output.setText(" ".join(str(x) for x in result))

        except logic.NotEnoughUniqueValues as e:
            # обработка недостаточного количества уникальных чисел
            self.unique_output.setText(f"Ошибка: {e}")
        except Exception as e:
            # обработка остальных ошибок
            self.unique_output.setText(f"Ошибка: {e}")

    def _create_performance_tab(self):
        # создание вкладки сравнения производительности
        widget = QWidget()
        layout = QVBoxLayout()

        # описание сравниваемых версий генератора
        info = QLabel(
            "Сравнение последовательной и параллельной версии генератора."
        )
        layout.addWidget(info)

        # поле ввода верхней границы диапазона
        limit_layout = QHBoxLayout()
        limit_layout.addWidget(QLabel("Верхняя граница диапазона:"))

        self.perf_limit = QLineEdit()
        self.perf_limit.setPlaceholderText("Введите число (например: 1000)")
        self.perf_limit.setText("100")

        limit_layout.addWidget(self.perf_limit)
        layout.addLayout(limit_layout)

        # поле выбора количества процессов
        workers_layout = QHBoxLayout()
        workers_layout.addWidget(QLabel("Количество процессов:"))

        self.perf_workers = QSpinBox()
        self.perf_workers.setRange(1, 16)
        self.perf_workers.setValue(4)

        workers_layout.addWidget(self.perf_workers)
        layout.addLayout(workers_layout)

        # кнопка запуска сравнения производительности
        self.perf_btn = QPushButton("Сравнить производительность")
        self.perf_btn.clicked.connect(self._run_performance)
        layout.addWidget(self.perf_btn)

        # поле вывода результатов сравнения
        self.perf_output = QTextEdit()
        self.perf_output.setReadOnly(True)
        layout.addWidget(self.perf_output)

        # добавление интерфейса на вкладку
        widget.setLayout(layout)
        self.tabs.addTab(widget, "Производительность")

    def _run_performance(self):
        # проверка корректности введенной верхней границы
        try:
            limit = float(self.perf_limit.text())
        except ValueError:
            self.perf_output.setText("Ошибка: Введите корректное число")
            return

        # проверка положительности верхней границы
        if limit <= 0:
            self.perf_output.setText("Ошибка: Верхняя граница должна быть > 0")
            return

        # получение выбранного количества процессов
        workers = self.perf_workers.value()

        # блокировка кнопки на время вычислений
        self.perf_btn.setEnabled(False)
        self.perf_output.setText("Выполняются вычисления... Пожалуйста, подождите.")

        # создание рабочего потока с заданными параметрами
        self.worker = BenchmarkWorker(
            limit=limit,
            step=logic.STEP,
            workers=workers
        )

        # подключение сигналов завершения и ошибки
        self.worker.success.connect(self._on_perf_done)
        self.worker.failed.connect(self._on_perf_error)

        # запуск рабочего потока
        self.worker.start()

    def _on_perf_done(self, result):
        # разблокировка кнопки после завершения вычислений
        self.perf_btn.setEnabled(True)

        # формирование строки с результатами сравнения
        text = (
            f"Последовательная версия: {result['sequential_time']:.4f} сек\n"
            f"Параллельная версия:    {result['parallel_time']:.4f} сек\n"
            f"Ускорение:              {result['speedup']:.2f}x\n"
            f"Количество значений:    {result['seq_count']}"
        )

        # вывод результатов
        self.perf_output.setText(text)

    def _on_perf_error(self, error):
        # разблокировка кнопки после возникновения ошибки
        self.perf_btn.setEnabled(True)

        # вывод сообщения об ошибке
        self.perf_output.setText(f"Ошибка: {error}")

    def _create_help_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()

        help_text_edit = QTextEdit()
        help_text_edit.setReadOnly(True)

        # Пытаемся загрузить README.md из текущей директории
        readme_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "README.md")

        content = ""
        if os.path.exists(readme_path):
            try:
                with open(readme_path, 'r', encoding='utf-8') as f:
                    content = f.read()
            except Exception:
                content = "Не удалось загрузить README.md"
        else:
            # Запасной вариант, если файла нет
            content = (
                "# Справка по приложению\n\n"
                "## Описание\n"
                "Приложение демонстрирует работу генераторов Python.\n\n"
                "## Вкладки\n"
                "1. **Линейная функция**: Вычисляет f(x) = 0.5x - 2.\n"
                "2. **Треугольники**: Проверяет тройки чисел на неравенство треугольника.\n"
                "3. **Наибольшие уникальные**: Находит 4 максимальных уникальных числа.\n"
                "4. **Производительность**: Сравнивает скорость работы обычного и параллельного генераторов.\n\n"
                "## Как пользоваться\n"
                "- Вводите данные в поля.\n"
                "- Нажимайте кнопки для получения результата.\n"
                "- Для выхода нажмите крестик (X) в правом верхнем углу."
            )

        help_text_edit.setMarkdown(content)
        layout.addWidget(help_text_edit)

        widget.setLayout(layout)
        self.tabs.addTab(widget, "Справка")


def run_ui():
    # создание приложения и главного окна
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()

    # запуск главного цикла обработки событий
    sys.exit(app.exec())