
import requests
import pandas as pd
from datetime import datetime, timezone

BASE_URL = "https://biquote.io/api"

PAIRS = {
    "EUR/USD": "EURUSD",
    "GBP/USD": "GBPUSD",
    "XAU/USD": "XAUUSD"
}

INTERVAL = "1m"


def get_live_price(symbol):
    url = f"{BASE_URL}/{symbol}"

    response = requests.get(
        url,
        params={"allowStale": "false"},
        timeout=15
    )

    response.raise_for_status()
    return response.json()


def get_candles(symbol):
    url = f"{BASE_URL}/{symbol}/ohlc"

    response = requests.get(
        url,
        params={
            "interval": INTERVAL,
            "limit": 200
        },
        timeout=20
    )

    response.raise_for_status()

    result = response.json()
    bars = result.get("bars", [])

    if not bars:
        raise ValueError("No candle data received")

    data = pd.DataFrame(bars)

    if "isOpen" in data.columns:
        data = data[data["isOpen"] == False].copy()
    else:
        raise ValueError("Missing isOpen field")

    required = ["openTime", "open", "high", "low", "close"]

    for col in ["open", "high", "low", "close"]:
        data[col] = pd.to_numeric(
            data[col], errors="coerce"
        )

    data["openTime"] = pd.to_datetime(
        data["openTime"],
        utc=True,
        errors="coerce"
    )

    data = data.dropna(subset=required)

    data = data.sort_values(
        "openTime",
        ascending=True
    )

    data = data.drop_duplicates(
        subset=["openTime"],
        keep="last"
    )

    return data.reset_index(drop=True)


def analyze(name, symbol):

    try:
        quote = get_live_price(symbol)
        data = get_candles(symbol)

        if len(data) < 60:
            print(name, "INSUFFICIENT DATA")
            return

        close = data["close"]

        ema20 = close.ewm(
            span=20,
            adjust=False
        ).mean()

        ema50 = close.ewm(
            span=50,
            adjust=False
        ).mean()

        delta = close.diff()

        gain = delta.clip(lower=0)
        loss = -delta.clip(upper=0)

        avg_gain = gain.ewm(
            alpha=1/14,
            adjust=False
        ).mean()

        avg_loss = loss.ewm(
            alpha=1/14,
            adjust=False
        ).mean()

        rs = avg_gain / avg_loss.replace(
            0, float("nan")
        )

        rsi = 100 - (100 / (1 + rs))

        price = float(quote["mid"])
        bid = float(quote["bid"])
        ask = float(quote["ask"])

        fast = float(ema20.iloc[-1])
        slow = float(ema50.iloc[-1])
        current_rsi = float(rsi.iloc[-1])

        if pd.isna(current_rsi):
            if avg_loss.iloc[-1] == 0 and avg_gain.iloc[-1] > 0:
                current_rsi = 100.0
            else:
                print(name, "RSI unavailable")
                return

        signal = "WAIT"

        if fast > slow and 50 < current_rsi < 70:
            signal = "BUY"

        elif fast < slow and 30 < current_rsi < 50:
            signal = "SELL"

        print("\n==========================")
        print("FOREX AI TRADING DESK")
        print("PAIR:", name)
        print("PRICE:", round(price, 5))
        print("BID:", bid)
        print("ASK:", ask)
        print("SPREAD:", round(ask - bid, 5))
        print("EMA 20:", round(fast, 5))
        print("EMA 50:", round(slow, 5))
        print("RSI 14:", round(current_rsi, 2))
        print("TIMEFRAME:", INTERVAL)
        print("SOURCE:", quote.get("source", "Unknown"))
        print("SIGNAL:", signal)
        print("QUOTE TIME:", quote.get("timestamp"))
        print("==========================")

    except Exception as error:
        print(name, "ERROR:", error)


def main():

    print("FOREX AI TRADING DESK")
    print("DATA SOURCE: BIQUOTE")
    print("TIME:", datetime.now(timezone.utc))

    for name, symbol in PAIRS.items():
        analyze(name, symbol)


if __name__ == "__main__":
    main()
