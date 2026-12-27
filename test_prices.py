
import requests
from datetime import datetime, timezone

symbols = ["EURUSD", "GBPUSD", "XAUUSD"]

url = "https://biquote.io/api/latest"

params = [("symbols", s) for s in symbols]

try:
    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()
    quotes = response.json()

    print("PRICE ACCURACY TEST")
    print("CHECK TIME:", datetime.now(timezone.utc))

    for symbol in symbols:
        q = quotes.get(symbol)

        if not q:
            print(symbol, "NO DATA")
            continue

        print("\n--------------------")
        print("SYMBOL:", symbol)
        print("BID:", q.get("bid"))
        print("ASK:", q.get("ask"))
        print("MID:", q.get("mid"))
        print("SOURCE:", q.get("source"))
        print("QUOTE TIME:", q.get("timestamp"))
        print("QUOTE AGE:", q.get("quoteAgeSeconds"))
        print("STALE:", q.get("stale"))
        print("MARKET:", q.get("marketState"))

except Exception as e:
    print("ERROR:", e)
