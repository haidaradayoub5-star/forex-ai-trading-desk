
import requests
import pandas as pd

BASE_URL = "https://biquote.io/api"

PAIRS = {
    "EUR/USD": "EURUSD",
    "GBP/USD": "GBPUSD",
    "XAU/USD": "XAUUSD"
}

INTERVALS = ["1m", "5m", "15m", "1h", "4h"]


def get_candles(symbol, interval):

    response = requests.get(
        f"{BASE_URL}/{symbol}/ohlc",
        params={
            "interval": interval,
            "limit": 200
        },
        timeout=20
    )

    response.raise_for_status()

    bars = response.json().get("bars", [])

    if not bars:
        raise ValueError("No candle data")

    df = pd.DataFrame(bars)

    required = [
        "openTime", "open", "high",
        "low", "close", "isOpen"
    ]

    for col in required:
        if col not in df.columns:
            raise ValueError(f"Missing field: {col}")

    for col in ["open", "high", "low", "close"]:
        df[col] = pd.to_numeric(
            df[col], errors="coerce"
        )

    df["openTime"] = pd.to_datetime(
        df["openTime"],
        utc=True,
        errors="coerce"
    )

    df = df[
        df["isOpen"].astype(str).str.lower().isin(
            ["false", "0"]
        )
    ].copy()

    df = df.dropna(subset=required[:-1])

    df = df.sort_values("openTime")

    df = df.drop_duplicates(
        subset=["openTime"],
        keep="last"
    )

    return df.reset_index(drop=True)


def calculate_indicators(df):

    close = df["close"]

    df["EMA20"] = close.ewm(
        span=20,
        adjust=False
    ).mean()

    df["EMA50"] = close.ewm(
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

    df["RSI"] = 100 - (100 / (1 + rs))

    df.loc[
        (avg_loss == 0) & (avg_gain > 0),
        "RSI"
    ] = 100

    df.loc[
        (avg_loss == 0) & (avg_gain == 0),
        "RSI"
    ] = 50

    return df


def test_strategy(name, symbol, interval):

    try:

        df = get_candles(symbol, interval)

        if len(df) < 60:
            print(name, interval, "INSUFFICIENT DATA")
            return

        df = calculate_indicators(df)

        wins = 0
        losses = 0
        neutral = 0
        buy_count = 0
        sell_count = 0

        # Signal uses a completed candle.
        # Outcome uses the following candle only.

        for i in range(50, len(df) - 1):

            fast = df["EMA20"].iloc[i]
            slow = df["EMA50"].iloc[i]
            rsi = df["RSI"].iloc[i]

            if pd.isna(rsi):
                continue

            signal = "WAIT"

            if fast > slow and 50 < rsi < 70:
                signal = "BUY"

            elif fast < slow and 30 < rsi < 50:
                signal = "SELL"

            if signal == "WAIT":
                continue

            next_open = df["open"].iloc[i + 1]
            next_close = df["close"].iloc[i + 1]

            if next_open <= 0:
                continue

            if signal == "BUY":
                buy_count += 1

                if next_close > next_open:
                    wins += 1
                elif next_close < next_open:
                    losses += 1
                else:
                    neutral += 1

            elif signal == "SELL":
                sell_count += 1

                if next_close < next_open:
                    wins += 1
                elif next_close > next_open:
                    losses += 1
                else:
                    neutral += 1

        evaluated = wins + losses

        if evaluated == 0:
            accuracy = 0
        else:
            accuracy = wins / evaluated * 100

        print("\n------------------------")
        print("PAIR:", name)
        print("TIMEFRAME:", interval)
        print("BUY SIGNALS:", buy_count)
        print("SELL SIGNALS:", sell_count)
        print("WINS:", wins)
        print("LOSSES:", losses)
        print("NEUTRAL:", neutral)
        print("EVALUATED:", evaluated)
        print("WIN RATE:", round(accuracy, 2), "%")
        print("------------------------")

    except Exception as error:
        print(name, interval, "ERROR:", error)


def main():

    print("FOREX AI SIGNAL ACCURACY TEST")
    print("DATA SOURCE: BIQUOTE")
    print("TEST: NEXT CANDLE DIRECTION")

    for name, symbol in PAIRS.items():

        for interval in INTERVALS:

            test_strategy(name, symbol, interval)


if __name__ == "__main__":
    main()
