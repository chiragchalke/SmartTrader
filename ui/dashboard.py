from PyQt6.QtWidgets import (
    QMainWindow,
    QTableWidget,
    QTableWidgetItem,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QFrame
)

from PyQt6.QtGui import QColor
from PyQt6.QtCore import Qt, QTimer


class Dashboard(QMainWindow):

    def __init__(self):

        super().__init__()

        self.setWindowTitle("Smart Trader Pro Terminal")

        self.showMaximized()

        # -----------------------
        # MAIN CONTAINER
        # -----------------------
        self.container = QWidget()

        self.setCentralWidget(self.container)

        self.layout = QVBoxLayout()

        self.container.setLayout(self.layout)

        # -----------------------
        # TOP SUMMARY PANEL
        # -----------------------
        self.summary_panel = self.create_summary_panel()

        self.layout.addWidget(self.summary_panel)

        # -----------------------
        # TABLE
        # -----------------------
        self.table = QTableWidget()

        self.table.setColumnCount(8)

        self.table.setHorizontalHeaderLabels([
            "Symbol",
            "LTP",
            "VWAP",
            "EMA9",
            "EMA20",
            "Signal",
            "Volume",
            "Status"
        ])

        self.layout.addWidget(self.table)

        # -----------------------
        # DATA STORAGE
        # -----------------------
        self.stock_data = {}

        # -----------------------
        # REFRESH TIMER
        # -----------------------
        self.timer = QTimer()

        self.timer.timeout.connect(self.refresh_ui)

        self.timer.start(2000)

    # ======================================================
    # SUMMARY PANEL
    # ======================================================
    def create_summary_panel(self):

        frame = QFrame()

        layout = QHBoxLayout()

        frame.setLayout(layout)

        self.gainers_label = QLabel("Top Gainers: -")

        self.losers_label = QLabel("Top Losers: -")

        self.breadth_label = QLabel("ADV: 0 | DEC: 0")

        for lbl in [
            self.gainers_label,
            self.losers_label,
            self.breadth_label
        ]:

            lbl.setStyleSheet(
                "font-size:14px; font-weight:bold;"
            )

            layout.addWidget(lbl)

        return frame

    # ======================================================
    # UPDATE FROM WS
    # ======================================================
    def update_tick(self, symbol, ltp, volume, indicators=None):

        if symbol not in self.stock_data:

            self.stock_data[symbol] = {}

        self.stock_data[symbol]["ltp"] = ltp

        self.stock_data[symbol]["volume"] = volume

        if indicators:

            self.stock_data[symbol].update(indicators)

    # ======================================================
    # UI REFRESH
    # ======================================================
    def refresh_ui(self):

        self.table.setRowCount(len(self.stock_data))

        gainers = []
        losers = []

        adv = 0
        dec = 0

        for row, (symbol, data) in enumerate(self.stock_data.items()):

            ltp = data.get("ltp", 0)

            ema9 = data.get("ema9", 0)

            ema20 = data.get("ema20", 0)

            vwap = data.get("vwap", 0)

            volume = data.get("volume", 0)

            signal = data.get("signal", "HOLD")

            # -------------------
            # ADV / DEC
            # -------------------
            if signal == "BUY":
                adv += 1
                gainers.append(symbol)
            elif signal == "SELL":
                dec += 1
                losers.append(symbol)

            # -------------------
            # FILL TABLE
            # -------------------
            values = [
                symbol,
                str(round(ltp, 2)),
                str(round(vwap, 2)),
                str(round(ema9, 2)),
                str(round(ema20, 2)),
                signal,
                str(volume),
                "ACTIVE"
            ]

            for col, val in enumerate(values):

                item = QTableWidgetItem(val)

                # COLOR LOGIC
                if signal == "BUY":
                    item.setForeground(QColor("green"))

                elif signal == "SELL":
                    item.setForeground(QColor("red"))

                self.table.setItem(row, col, item)

        # -----------------------
        # UPDATE SUMMARY PANEL
        # -----------------------
        self.gainers_label.setText(
            f"Top Gainers: {', '.join(gainers[:5])}"
        )

        self.losers_label.setText(
            f"Top Losers: {', '.join(losers[:5])}"
        )

        self.breadth_label.setText(
            f"ADV: {adv} | DEC: {dec}"
        )