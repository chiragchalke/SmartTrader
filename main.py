import sys
import time

from PyQt6.QtWidgets import QApplication

from modules.smartapi_client import SmartAPIClient
from modules.token_loader import TokenLoader
from modules.candle_builder import CandleBuilder
from modules.indicators import IndicatorEngine
from modules.websocket_handler import WebSocketHandler
from ui.dashboard import Dashboard


# ======================================================
# MAIN APPLICATION
# ======================================================
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
class TradingApp:

    def __init__(self):

        # ----------------------------
        # INIT UI
        # ----------------------------
        self.app = QApplication(sys.argv)

        self.dashboard = Dashboard()

        # ----------------------------
        # LOGIN
        # ----------------------------
        print("Logging into SmartAPI...")

        self.client = SmartAPIClient().login()

        self.api = self.client.get_client()

        self.feed_token = self.client.feed_token

        self.auth_token = self.client.auth_token

        # ----------------------------
        # LOAD TOKENS
        # ----------------------------
        self.token_loader = TokenLoader()

        self.token_loader.load()

        self.watchlist = [
            "RELIANCE",
            "TCS",
            "INFY",
            "HDFCBANK",
            "ICICIBANK",
            "SBIN",
            "LT"
        ]

        self.token_map = self.token_loader.build_token_map(
            self.watchlist
        )

        # ----------------------------
        # ENGINE COMPONENTS
        # ----------------------------
        self.candle_builder = CandleBuilder()

        self.indicator_engine = IndicatorEngine()

        # ----------------------------
        # START WEBSOCKET
        # ----------------------------
        self.ws = WebSocketHandler(
            api_key=self.client.api_key,
            client_code=self.client.client_code,
            feed_token=self.feed_token,
            auth_token=self.auth_token,
            token_map=self.token_map,
            candle_builder=self.candle_builder,
            on_tick_callback=self.on_tick
        )

        self.ws.connect()

        # ----------------------------
        # START LOOP
        # ----------------------------
        self.dashboard.show()

        sys.exit(self.app.exec())

    # ======================================================
    # ON TICK EVENT
    # ======================================================
    def on_tick(self, symbol, ltp, volume):

        # Get candles
        df = self.candle_builder.get_dataframe(symbol)

        if df is None or len(df) < 20:
            return

        # Calculate indicators
        result = self.indicator_engine.calculate(df)

        if not result:
            return

        # Push to dashboard
        self.dashboard.update_tick(
            symbol=symbol,
            ltp=ltp,
            volume=volume,
            indicators=result
        )
        

# ======================================================
# RUN APP
# ======================================================

if __name__ == "__main__":

    TradingApp()