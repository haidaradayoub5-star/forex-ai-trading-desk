
import requests
import pandas as pd

BASE = "https://biquote.io/api"

PAIRS = ["EURUSD", "GBPUSD", "XAUUSD"]
INTERVALS = ["1m", "5m", "15m", "1h", "4h"]

for symbol in PAIRS:
    for interval in INTERVALS:
        print("\n========================")
        print(symbol, interval)

        try:
            response = requests.get(
                f"{BASE}/{symbol}/ohlc",
                params={"interval": interval, "limit": 200},
                timeout=20
            )
            response.raise_for_status()

            bars = response.json().get("bars", [])

            df = pd.DataFrame(bars)

            if df.empty:
                print("FAIL: NO DATA")
                continue

            for col in ["open", "high", "low", "close"]:
                df[col] = pd.to_numeric(
                    df[col], errors="coerce"
                )

            df["openTime"] = pd.to_datetime(
                df["openTime"], utc=True, errors="coerce"
            )

            total = len(df)

            df = df.dropna(
                subset=[
                    "openTime", "open",
                    "high", "low", "close"
                ]
            )

            closed = df[df["isOpen"] == False].copy()

            duplicates = closed["openTime"].duplicated().sum()

            valid_ohlc = (
                (closed["high"] >= closed["low"]) &
                (closed["high"] >= closed["open"]) &
                (closed["high"] >= closed["close"]) &
                (closed["low"] <= closed["open"]) &
                (closed["low"] <= closed["close"])
            )

            closed = closed.sort_values("openTime")

            ordered = closed["openTime"].is_monotonic_increasing

            print("TOTAL:", total)
            print("CLOSED:", len(closed))
            print("OPEN:", total - len(closed))
            print("DUPLICATES:", duplicates)
            print("OHLC VALID:", valid_ohlc.all())
            print("TIME ORDER:", ordered)

            passed = (
                len(closed) >= 60
                and duplicates == 0
                and valid_ohlc.all()
                and ordered
            )

            print("RESULT:", "PASS" if passed else "FAIL")

        except Exception as error:
            print("ERROR:", error)
