
import requests
from datetime import datetime, timezone

BASE_URL = "https://biquote.io/api"

PAIRS = ["EURUSD", "GBPUSD", "XAUUSD"]

INTERVALS = ["1m", "5m", "15m", "1h", "4h"]

print("FOREX AI - MULTI TIMEFRAME TEST")
print("TIME:", datetime.now(timezone.utc))

for symbol in PAIRS:
    print("\nPAIR:", symbol)

    for interval in INTERVALS:
        try:
            url = f"{BASE_URL}/{symbol}/ohlc"

            response = requests.get(
                url,
                params={
                    "interval": interval,
                    "limit": 100
                },
                timeout=20
            )

            response.raise_for_status()
            result = response.json()
            bars = result.get("bars", [])

            print(
                interval,
                "OK" if bars else "NO DATA",
                "CANDLES:", len(bars)
            )

        except Exception as error:
            print(interval, "ERROR:", error)
