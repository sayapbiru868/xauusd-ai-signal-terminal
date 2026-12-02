import os
import json
import urllib.parse
import urllib.request

def analyse():
    key = os.getenv("TWELVE_DATA_API_KEY")
    if not key:
        return {"signal": "WAIT", "reason": "API key missing"}

    params = urllib.parse.urlencode({
        "symbol": "XAU/USD",
        "interval": "1min",
        "outputsize": 100,
        "apikey": key
    })

    url = "https://api.twelvedata.com/time_series?" + params

    try:
        with urllib.request.urlopen(url, timeout=20) as r:
            data = json.loads(r.read())

        if "values" not in data:
            return {"signal": "WAIT", "reason": str(data)}

        candles = list(reversed(data["values"]))
        closes = [float(c["close"]) for c in candles]
        highs = [float(c["high"]) for c in candles]
        lows = [float(c["low"]) for c in candles]

        gains = []
        losses = []
        for i in range(1, len(closes)):
            change = closes[i] - closes[i-1]
            gains.append(max(change, 0))
            losses.append(max(-change, 0))

        avg_gain = sum(gains[-14:]) / 14
        avg_loss = sum(losses[-14:]) / 14
        rsi = 100 if avg_loss == 0 else 100 - (100 / (1 + avg_gain / avg_loss))

        highest = max(highs[-5:])
        lowest = min(lows[-5:])
        stoch = 50 if highest == lowest else 100 * (closes[-1] - lowest) / (highest - lowest)

        signal = "WAIT"
        if rsi > 52 and stoch > 60 and closes[-1] > closes[-2]:
            signal = "BUY"
        elif rsi < 48 and stoch < 40 and closes[-1] < closes[-2]:
            signal = "SELL"

        return {
            "signal": signal,
            "price": closes[-1],
            "rsi": round(rsi, 2),
            "stochastic": round(stoch, 2),
            "candles": len(candles),
            "status": "LIVE"
        }

    except Exception as e:
        return {"signal": "WAIT", "reason": str(e)}
