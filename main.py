from datetime import datetime

# Forex AI Trading Desk
# Version 1.0

PAIRS = [
    "EUR/USD",
    "GBP/USD",
    "XAU/USD"
]

def start_system():
    print("=" * 40)
    print("       FOREX AI TRADING DESK")
    print("=" * 40)

    print("System started successfully!")
    print("Strategy: Scalping")
    print("Mode: Analysis Only")
    print("Time:", datetime.now())

    print("\nMonitoring instruments:")

    for pair in PAIRS:
        print("[READY]", pair)

    print("\nWaiting for market data...")
    print("=" * 40)

if __name__ == "__main__":
    start_system()