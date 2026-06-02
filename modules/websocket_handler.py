import json
import threading
import time

from SmartApi.smartWebSocketV2 import SmartWebSocketV2


class WebSocketHandler:

    def __init__(
        self,
        api_key,
        client_code,
        feed_token,
        auth_token,
        token_map,
        candle_builder,
        on_tick_callback=None
    ):

        self.api_key = api_key
        self.client_code = client_code
        self.feed_token = feed_token
        self.auth_token = auth_token

        self.token_map = token_map
        self.candle_builder = candle_builder

        self.on_tick_callback = on_tick_callback

        self.sws = None

        self.running = False

    # ----------------------------
    # CONNECT
    # ----------------------------
    def connect(self):

        self.sws = SmartWebSocketV2(
            self.auth_token,
            self.api_key,
            self.client_code,
            self.feed_token
        )

        self.sws.on_open = self.on_open
        self.sws.on_data = self.on_data
        self.sws.on_error = self.on_error
        self.sws.on_close = self.on_close

        self.running = True

        thread = threading.Thread(
            target=self.sws.connect,
            daemon=True
        )

        thread.start()

    # ----------------------------
    # SUBSCRIBE
    # ----------------------------
    def on_open(self, ws):

        print("WebSocket Connected")

        tokens = [t["token"] for t in self.token_map]

        # NSE Equity exchangeType = 1
        token_list = [{
            "exchangeType": 1,
            "tokens": tokens
        }]

        self.sws.subscribe(
            correlation_id="trading_dashboard",
            mode=1,  # LTP mode
            token_list=token_list
        )

    # ----------------------------
    # RECEIVE DATA
    # ----------------------------
    def on_data(self, ws, message):

        try:
            data = message

            if "last_traded_price" not in data:
                return

            token = str(data["token"])
            ltp = float(data["last_traded_price"]) / 100
            volume = float(data.get("volume_trade_for_the_day", 0))

            symbol = self._get_symbol(token)

            if not symbol:
                return

            # Update candle builder
            self.candle_builder.update_tick(
                symbol=symbol,
                ltp=ltp,
                volume=volume
            )

            # callback to UI
            if self.on_tick_callback:

                self.on_tick_callback(
                    symbol,
                    ltp,
                    volume
                )

        except Exception as e:
            print("WebSocket error:", e)

    # ----------------------------
    # TOKEN → SYMBOL MAP
    # ----------------------------
    def _get_symbol(self, token):

        for item in self.token_map:

            if str(item["token"]) == str(token):
                return item["symbol"]

        return None

    # ----------------------------
    # ERROR HANDLING
    # ----------------------------
    def on_error(self, ws, error):

        print("WebSocket Error:", error)

    # ----------------------------
    # RECONNECT
    # ----------------------------
    def on_close(self, ws):

        print("WebSocket Closed")

        if self.running:

            print("Reconnecting in 5 seconds...")

            time.sleep(5)

            self.connect()