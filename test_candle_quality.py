
import requests
from datetime import datetime, timezone

BASE = "https://biquote.io/api"

for symbol in ["EURUSD", "GBPUSD", "XAUUSD"]:
    for interval in ["1m", "5m", "15m", "1h", "4h"]:
        print("\n", symbol, interval)

        try:
            r = requests.get(
                f"{BASE}/{symbol}/ohlc",
                params={"interval": interval, "limit": 100},
                timeout=20
            )
            r.raise_for_status()

            bars = r.json().get("bars", [])

            if not bars:
                print("NO DATA")
                continue

            print("FIELDS:", list(bars[0].keys()))
            print("FIRST:", bars[0])
            print("LAST:", bars[-1])

            print("CANDLES:", len(bars))
            print("CHECK TIME:", datetime.now(timezone.utc))

        except Exception as e:
            print("ERROR:", e)
