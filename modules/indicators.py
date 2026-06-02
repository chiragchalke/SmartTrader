import pandas as pd


class IndicatorEngine:

    @staticmethod
    def calculate(df):

        if len(df) < 20:
            return None

        df["EMA9"] = (
            df["close"]
            .ewm(span=9, adjust=False)
            .mean()
        )

        df["EMA20"] = (
            df["close"]
            .ewm(span=20, adjust=False)
            .mean()
        )

        tp = (
            df["high"]
            + df["low"]
            + df["close"]
        ) / 3

        df["VWAP"] = (
            (tp * df["volume"]).cumsum()
            /
            df["volume"].cumsum()
        )

        last = df.iloc[-1]

        signal = "HOLD"

        if (
            last["EMA9"] > last["EMA20"]
            and
            last["close"] > last["VWAP"]
        ):
            signal = "BUY"

        elif (
            last["EMA9"] < last["EMA20"]
            and
            last["close"] < last["VWAP"]
        ):
            signal = "SELL"

        return {
            "ema9": round(last["EMA9"], 2),
            "ema20": round(last["EMA20"], 2),
            "vwap": round(last["VWAP"], 2),
            "signal": signal
        }