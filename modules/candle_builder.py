# 
# This module converts live WebSocket ticks → proper 5-minute OHLC candles

# Used for:
# EMA9
# EMA20
# VWAP
# BUY/SELL signals
# # #####################



from datetime import datetime, timedelta
import pandas as pd


class CandleBuilder:

    def __init__(self):

        # store candles per symbol
        self.data = {}

    def _get_bucket_time(self, timestamp):

        """
        Convert timestamp → 5-minute bucket
        Example:
        09:02 → 09:00
        09:07 → 09:05
        """

        minute = (timestamp.minute // 5) * 5

        return timestamp.replace(
            minute=minute,
            second=0,
            microsecond=0
        )

    def update_tick(self, symbol, ltp, volume, ts=None):

        if ts is None:
            ts = datetime.now()

        bucket = self._get_bucket_time(ts)

        if symbol not in self.data:
            self.data[symbol] = {}

        if bucket not in self.data[symbol]:

            self.data[symbol][bucket] = {
                "open": ltp,
                "high": ltp,
                "low": ltp,
                "close": ltp,
                "volume": volume
            }

        else:

            candle = self.data[symbol][bucket]

            candle["high"] = max(candle["high"], ltp)
            candle["low"] = min(candle["low"], ltp)
            candle["close"] = ltp
            candle["volume"] += volume
            #incremental_volume = current_volume - previous_volume

    def get_dataframe(self, symbol):

        if symbol not in self.data:
            return None

        candles = []

        for t, c in sorted(self.data[symbol].items()):

            candles.append({
                "time": t,
                "open": c["open"],
                "high": c["high"],
                "low": c["low"],
                "close": c["close"],
                "volume": c["volume"]
            })

        df = pd.DataFrame(candles)

        return df