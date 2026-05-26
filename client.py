import sys
import requests
from PyQt5.QtWidgets import (
    QApplication,
    QWidget,
    QLabel,
    QLineEdit,
    QComboBox,
    QPushButton,
    QVBoxLayout,
    QHBoxLayout,
    QMessageBox,
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont


class CurrencyConverterApp(QWidget):

    def __init__(self):
        super().__init__()
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Currency Converter")
        self.setFixedSize(400, 300)

        # Список валют для выпадающих списков
        currencies = ["USD", "EUR", "RUB", "GBP", "JPY", "CNY"]

        # Элементы интерфейса
        self.label_title = QLabel("Конвертер Валют", self)
        self.label_title.setFont(QFont("Arial", 16, QFont.Bold))
        self.label_title.setAlignment(Qt.AlignCenter)

        self.label_amount = QLabel("Сумма:", self)
        self.input_amount = QLineEdit(self)
        self.input_amount.setPlaceholderText("Введите сумму...")

        self.label_from = QLabel("Из:", self)
        self.combo_from = QComboBox(self)
        self.combo_from.addItems(currencies)

        self.label_to = QLabel("В:", self)
        self.combo_to = QComboBox(self)
        self.combo_to.addItems(currencies)
        self.combo_to.setCurrentIndex(2)  # По умолчанию выберем RUB

        self.btn_convert = QPushButton("Конвертировать", self)
        self.btn_convert.setStyleSheet(
            "background-color: #4CAF50; color: white; font-weight: bold; padding: 8px;"
        )
        self.btn_convert.clicked.connect(self.perform_conversion)

        self.label_result = QLabel("", self)
        self.label_result.setFont(QFont("Arial", 12, QFont.Bold))
        self.label_result.setAlignment(Qt.AlignCenter)
        self.label_result.setStyleSheet("color: #2E7D32;")

        # Компоновка интерфейса (Layouts)
        layout = QVBoxLayout()
        layout.addWidget(self.label_title)
        layout.addSpacing(15)

        # Строка ввода суммы
        amount_layout = QHBoxLayout()
        amount_layout.addWidget(self.label_amount)
        amount_layout.addWidget(self.input_amount)
        layout.addLayout(amount_layout)

        # Выбор валют
        curr_layout = QHBoxLayout()
        curr_layout.addWidget(self.label_from)
        curr_layout.addWidget(self.combo_from)
        curr_layout.addWidget(self.label_to)
        curr_layout.addWidget(self.combo_to)
        layout.addLayout(curr_layout)

        layout.addSpacing(15)
        layout.addWidget(self.btn_convert)
        layout.addSpacing(15)
        layout.addWidget(self.label_result)
        layout.addStretch()

        self.setLayout(layout)

    def perform_conversion(self):
        amount_str = self.input_amount.text().strip()
        from_curr = self.combo_from.currentText()
        to_curr = self.combo_to.currentText()

        # Базовая валидация на стороне клиента перед отправкой
        if not amount_str:
            QMessageBox.warning(self, "Ошибка ввода", "Пожалуйста, введите сумму.")
            return

        try:
            amount = float(amount_str)
        except ValueError:
            QMessageBox.warning(
                self, "Ошибка ввода", "Сумма должна быть числом (например, 100 или 50.5)."
            )
            return

        # Отправка запроса к API
        url = "http://127.0.0.1:8000/convert"
        params = {"amount": amount, "from": from_curr, "to": to_curr}

        try:
            response = requests.get(url, params=params)

            if response.status_code == 200:
                data = response.json()
                result = data["result"]
                # Вывод понятного результата
                self.label_result.setText(f"{amount} {from_curr} = {result:.2f} {to_curr}")

            elif response.status_code == 400:
                # Чтение валидационной ошибки от FastAPI
                error_detail = response.json().get("detail", "Неизвестная ошибка сервера.")
                QMessageBox.critical(self, "Ошибка валидации (400)", error_detail)

            else:
                QMessageBox.critical(
                    self, "Ошибка сервера", f"Непредвиденный код ответа: {response.status_code}"
                )

        except requests.exceptions.ConnectionError:
            QMessageBox.critical(
                self,
                "Ошибка подключения",
                "Не удалось связаться с сервером FastAPI.\nУбедитесь, что server.py запущен.",
            )


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = CurrencyConverterApp()
    window.show()
    sys.exit(app.exec_())