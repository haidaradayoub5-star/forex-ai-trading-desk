import yfinance as yf
import pandas as pd
from datetime import datetime

PAIRS = {
    "EUR/USD": "EURUSD=X",
    "GBP/USD": "GBPUSD=X",
    "XAU/USD": "XAUUSD=X"
}

def analyze(name, symbol):
    try:
        data = yf.download(
            symbol,
            period="5d",
            interval="15m",
            progress=False
        )

        if data.empty or len(data) < 50:
            print(name, "INSUFFICIENT DATA")
            return

        close = data["Close"]

        if isinstance(close, pd.DataFrame):
            close = close.iloc[:, 0]

        ema20 = close.ewm(span=20).mean()
        ema50 = close.ewm(span=50).mean()

        delta = close.diff()
        gain = delta.clip(lower=0)
        loss = -delta.clip(upper=0)

        avg_gain = gain.ewm(
            alpha=1/14, adjust=False
        ).mean()

        avg_loss = loss.ewm(
            alpha=1/14, adjust=False
        ).mean()

        rs = avg_gain / avg_loss.replace(0, float("nan"))
        rsi = 100 - (100 / (1 + rs))

        price = float(close.iloc[-1])
        fast = float(ema20.iloc[-1])
        slow = float(ema50.iloc[-1])
        current_rsi = float(rsi.iloc[-1])

        signal = "WAIT"

        if fast > slow and 50 < current_rsi < 70:
            signal = "BUY"

        elif fast < slow and 30 < current_rsi < 50:
            signal = "SELL"

        print("\n----------------------")
        print("PAIR:", name)
        print("PRICE:", round(price, 5))
        print("EMA 20:", round(fast, 5))
        print("EMA 50:", round(slow, 5))
        print("RSI 14:", round(current_rsi, 2))
        print("SIGNAL:", signal)
        print("----------------------")

    except Exception as error:
        print(name, "ERROR:", error)


def main():
    print("FOREX AI TRADING DESK")
    print("Time:", datetime.utcnow())

    for name, symbol in PAIRS.items():
        analyze(name, symbol)


if __name__ == "__main__":
    main()