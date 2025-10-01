import sys
import time
import os
import requests
import pyqtgraph as pg
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QMessageBox, QVBoxLayout,
    QLabel, QPushButton, QLineEdit, QWidget, QStatusBar
)
from PyQt5.QtCore import QTimer
from PyQt5 import uic
from typing import Optional


class BitcoinTracker(QMainWindow):
    def __init__(self):
        super().__init__()
        ui_path = os.path.join(os.path.dirname(__file__), 'ui', 'bitcoin_tracker.ui')
        uic.loadUi(ui_path, self)

        # Widgets
        self.priceLabel = self.findChild(QLabel, "priceLabel")
        self.graphWidget = self.findChild(QWidget, "graphWidget")
        self.alertLine = self.findChild(QLineEdit, "alertLine")
        self.setAlertButton = self.findChild(QPushButton, "setAlertButton")

        # Status bar
        self.statusbar = QStatusBar()
        self.setStatusBar(self.statusbar)

        # Theme colors
        self.bg_color = "#242633"
        self.fg_color = "#FFD700"
        self.fg_color2 = "#E6E6E6"
        self.line_color = "#2DA8FF"

        pg.setConfigOption('background', self.bg_color)
        pg.setConfigOption('foreground', self.fg_color2)
        pg.setConfigOptions(antialias=True)

        # Chart
        time_axis = pg.DateAxisItem(orientation='bottom')
        self.graph = pg.PlotWidget(self.graphWidget, axisItems={'bottom': time_axis})
        layout = QVBoxLayout(self.graphWidget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.graph)

        self.graph.setLabel('left', f'<span style="color:{self.fg_color2};">Price (USD)</span>')
        self.graph.setLabel('bottom', f'<span style="color:{self.fg_color2};">Time</span>')
        self.graph.showGrid(x=True, y=True, alpha=0.20)
        self.graph.getPlotItem().getViewBox().setMenuEnabled(False)

        self.x_data = []
        self.y_data = []
        self.curve = self.graph.plot(self.x_data, self.y_data, pen=pg.mkPen(color=self.line_color, width=2))

        self.start_time = time.time()

        # Buttons
        self.setAlertButton.clicked.connect(self.set_alert)

        # Timer
        self.normal_interval_ms = 10_000
        self.backoff_interval_ms = 30_000
        self.consecutive_errors = 0

        self.timer = QTimer()
        self.timer.timeout.connect(self.update_price)
        self.timer.start(self.normal_interval_ms)

        self.last_price: Optional[float] = None
        self.alert_price: Optional[float] = None

        self.update_price()

    def get_btc_price(self) -> float:
        url = "http://127.0.0.1:8000/bitcoin-price"
        r = requests.get(url, timeout=5)
        r.raise_for_status()
        data = r.json()
        return float(data["bitcoin_price_usd"])

    def update_price(self) -> None:
        try:
            price = self.get_btc_price()
            self.update_price_label(price)
            self.update_graph(price)
            self.check_alert(price)

            if self.consecutive_errors > 0:
                self.consecutive_errors = 0
                self.timer.start(self.normal_interval_ms)
            self.statusbar.showMessage("Price updated", 2200)

        except Exception as e:
            self.consecutive_errors += 1
            self.statusbar.showMessage(f"Error fetching price: {str(e)[:90]}", 5000)

            if self.last_price is not None:
                self.priceLabel.setStyleSheet("color: gray; font-size: 20px; font-weight: bold;")
                self.priceLabel.setText(f"BTC Price: ${self.last_price:.2f} (stale)")
            else:
                self.priceLabel.setStyleSheet(f"color: {self.fg_color}; font-size: 20px; font-weight: bold;")
                self.priceLabel.setText("BTC Price: --")

            self.timer.start(self.backoff_interval_ms)

    def update_price_label(self, new_price: float) -> None:
        if self.last_price is not None:
            if new_price > self.last_price:
                css = "color: #30D158;"
            elif new_price < self.last_price:
                css = "color: #FF453A;"
            else:
                css = f"color: {self.fg_color};"
        else:
            css = f"color: {self.fg_color};"
        self.priceLabel.setStyleSheet(css + " font-size: 24px; font-weight: bold;")
        self.priceLabel.setText(f"BTC Price: ${new_price:.2f}")
        self.last_price = new_price

    def update_graph(self, price: float) -> None:
        now_ts = time.time()
        self.x_data.append(now_ts)
        self.y_data.append(price)
        self.curve.setData(self.x_data, self.y_data)
        self.graph.setXRange(self.start_time, now_ts, padding=0)

    def set_alert(self) -> None:
        try:
            self.alert_price = float(self.alertLine.text())
            QMessageBox.information(self, "Alert Set", f"Alert set at ${self.alert_price:.2f}")
        except ValueError:
            QMessageBox.warning(self, "Invalid Input", "Please enter a valid number.")

    def check_alert(self, price: float) -> None:
        if self.alert_price is not None and price >= self.alert_price:
            QMessageBox.information(self, "Price Alert", f"BTC reached ${price:.2f}!")
            self.alert_price = None


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = BitcoinTracker()
    window.show()
    sys.exit(app.exec_())
