import requests
import pandas as pd


class TokenLoader:

    def __init__(self):

        # Angel One instrument master URL
        self.url = "https://margincalculator.angelbroking.com/OpenAPI_File/files/OpenAPIScripMaster.json"

        self.df = None

    def load(self):

        print("Downloading instrument master...")

        data = requests.get(self.url).json()

        self.df = pd.DataFrame(data)

        self.df["symbol"] = self.df["symbol"].str.upper()

        print("Instrument master loaded:", len(self.df))

        return self.df

    def get_token(self, symbol):

        symbol = symbol.upper()

        df = self.df

    # try multiple possible formats
        possible_matches = df[
            (df["symbol"].str.upper().str.contains(symbol)) &
            (df["exch_seg"] == "NSE")
            ]

        if possible_matches.empty:
            return None

        row = possible_matches.iloc[0]

        return {
        "symbol": symbol,
        "token": str(row["token"]),
        "exchange": "NSE"
    }

    def build_token_map(self, watchlist):

        token_list = []

        for sym in watchlist:

            t = self.get_token(sym)

            if t:
                token_list.append(t)

            else:
                print(f"Token not found: {sym}")

        return token_list