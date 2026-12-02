import os
import json
import urllib.parse
import urllib.request
from smc_engine import detect_structure

KEY = os.getenv("TWELVE_DATA_API_KEY")

def get_candles(interval):
    params = urllib.parse.urlencode({
        "symbol": "XAU/USD",
        "interval": interval,
        "outputsize": 100,
        "apikey": KEY
    })
    url = "https://api.twelvedata.com/time_series?" + params

    with urllib.request.urlopen(url, timeout=20) as r:
        data = json.loads(r.read())

    if "values" not in data:
        raise Exception(str(data))

    return list(reversed(data["values"]))

def ema(values, period):
    result = values[0]
    alpha = 2 / (period + 1)
    for value in values[1:]:
        result = value * alpha + result * (1 - alpha)
    return result

def get_trend(candles):
    close = [float(c["close"]) for c in candles]
    e20 = ema(close, 20)
    e50 = ema(close, 50)

    if e20 > e50:
        trend = "BULLISH"
    elif e20 < e50:
        trend = "BEARISH"
    else:
        trend = "SIDEWAYS"

    return trend, e20, e50, close

def analyse():
    if not KEY:
        return {"signal": "WAIT", "reason": "API key missing"}

    try:
        m1 = get_candles("1min")
        m5 = get_candles("5min")
        m15 = get_candles("15min")
        structure = detect_structure(m1)

        if min(len(m1), len(m5), len(m15)) < 60:
            return {"signal": "WAIT", "reason": "Candle tidak mencukupi"}

        trend1, e20_1, e50_1, c1 = get_trend(m1)
        trend5, e20_5, e50_5, c5 = get_trend(m5)
        trend15, e20_15, e50_15, c15 = get_trend(m15)

        changes = [c1[i] - c1[i-1] for i in range(1, len(c1))]
        gains = [max(x, 0) for x in changes]
        losses = [max(-x, 0) for x in changes]

        avg_gain = sum(gains[:14]) / 14
        avg_loss = sum(losses[:14]) / 14

        for i in range(14, len(gains)):
            avg_gain = (avg_gain * 13 + gains[i]) / 14
            avg_loss = (avg_loss * 13 + losses[i]) / 14

        rsi = 100 if avg_loss == 0 else 100 - 100 / (1 + avg_gain / avg_loss)

        highs = [float(c["high"]) for c in m1]
        lows = [float(c["low"]) for c in m1]

        raw_k = []
        for i in range(4, len(c1)):
            hh = max(highs[i-4:i+1])
            ll = min(lows[i-4:i+1])
            raw_k.append(50 if hh == ll else 100 * (c1[i] - ll) / (hh - ll))

        slow_k = [sum(raw_k[i-2:i+1])/3 for i in range(2, len(raw_k))]
        slow_d = [sum(slow_k[i-2:i+1])/3 for i in range(2, len(slow_k))]

        k, d = slow_k[-1], slow_d[-1]
        pk, pd = slow_k[-2], slow_d[-2]

        signal = "WAIT"
        reason = "Timeframe belum sehaluan atau trigger belum muncul"

        if trend15 == "BULLISH" and trend5 == "BULLISH":
            if c1[-1] > e20_1 and rsi > 52 and pk <= pd and k > d and k < 80:
                signal = "BUY"
                reason = "M15 dan M5 bullish, trigger M1 disahkan"

        elif trend15 == "BEARISH" and trend5 == "BEARISH":
            if c1[-1] < e20_1 and rsi < 48 and pk >= pd and k < d and k > 20:
                signal = "SELL"
                reason = "M15 dan M5 bearish, trigger M1 disahkan"


        entry = None
        stop_loss = None
        take_profit = None
        risk_reward = "1:3"

        if signal in ("BUY", "SELL"):
            zone = structure.get("entry_zone") or {}
            price = c1[-1]

            if not zone or structure.get("trend_structure") != signal:
                signal = "WAIT"
                reason = "Struktur belum mengesahkan entry"
            else:
                lower = min(zone["lower"], zone["upper"])
                upper = max(zone["lower"], zone["upper"])

                if not lower <= price <= upper:
                    signal = "WAIT"
                    reason = "Harga belum memasuki zon Fibonacci"
                else:
                    entry = price

                    if signal == "BUY":
                        stop_loss = structure["swing_low"]
                        risk = entry - stop_loss
                        take_profit = entry + (risk * 3)
                    else:
                        stop_loss = structure["swing_high"]
                        risk = stop_loss - entry
                        take_profit = entry - (risk * 3)

                    if risk <= 0:
                        signal = "WAIT"
                        reason = "Struktur SL tidak sah"
                        entry = stop_loss = take_profit = None

        if entry is not None:
            entry = round(entry, 2)
            stop_loss = round(stop_loss, 2)
            take_profit = round(take_profit, 2)

        return {
            "symbol": "XAUUSD.vx",
            "signal": signal,
            "reason": reason,
            "price": c1[-1],
            "entry": entry,
            "stop_loss": stop_loss,
            "take_profit": take_profit,
            "risk_reward": risk_reward,
            "trend_m15": trend15,
            "trend_h1": trend_h1,
            "trend_h4": trend_h4,
            "trend_d1": trend_d1,
            "trend_m5": trend5,
            "trend_m1": trend1,
            "rsi_m1": round(rsi, 2),
            "stochastic_k": round(k, 2),
            "stochastic_d": round(d, 2),
            "ema20_m1": round(e20_1, 2),
            "ema50_m1": round(e50_1, 2),
            "bos": structure["bos"],
            "trend_structure": structure.get("trend_structure"),
            "fibonacci": structure.get("fibonacci"),
            "entry_zone": structure.get("entry_zone"),
            "choch": structure["choch"],
            "swing_high": structure["swing_high"],
            "swing_low": structure["swing_low"],
            "status": "LIVE"
        }

    except Exception as e:
        return {"signal": "WAIT", "reason": str(e)}
