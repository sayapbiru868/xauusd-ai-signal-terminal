def detect_structure(candles, lookback=50):
    candles = candles[-lookback:]

    highs = [float(c["high"]) for c in candles]
    lows = [float(c["low"]) for c in candles]
    closes = [float(c["close"]) for c in candles]

    swing_highs = []
    swing_lows = []

    for i in range(2, len(candles)-2):
        if highs[i] > max(highs[i-2:i] + highs[i+1:i+3]):
            swing_highs.append((i, highs[i]))

        if lows[i] < min(lows[i-2:i] + lows[i+1:i+3]):
            swing_lows.append((i, lows[i]))

    if not swing_highs or not swing_lows:
        return {"bos":"NONE","choch":"NONE","trend":"UNKNOWN"}

    last_high = swing_highs[-1][1]
    last_low = swing_lows[-1][1]

    previous_high = swing_highs[-2][1] if len(swing_highs)>1 else last_high
    previous_low = swing_lows[-2][1] if len(swing_lows)>1 else last_low

    if last_high > previous_high and last_low > previous_low:
        trend = "BULLISH"
    elif last_high < previous_high and last_low < previous_low:
        trend = "BEARISH"
    else:
        trend = "SIDEWAYS"

    bos = "NONE"
    choch = "NONE"

    if closes[-1] > last_high:
        bos = "BULLISH"
        if trend == "BEARISH":
            choch = "BULLISH"
    elif closes[-1] < last_low:
        bos = "BEARISH"
        if trend == "BULLISH":
            choch = "BEARISH"

    low_price = min(last_low, last_high)
    high_price = max(last_low, last_high)
    distance = high_price - low_price

    if trend == "BULLISH":
        fib = {
            "38.2": round(high_price - distance*0.382, 2),
            "50.0": round(high_price - distance*0.500, 2),
            "61.8": round(high_price - distance*0.618, 2),
            "78.6": round(high_price - distance*0.786, 2)
        }
    elif trend == "BEARISH":
        fib = {
            "38.2": round(low_price + distance*0.382, 2),
            "50.0": round(low_price + distance*0.500, 2),
            "61.8": round(low_price + distance*0.618, 2),
            "78.6": round(low_price + distance*0.786, 2)
        }
    else:
        fib = {
            "38.2": round(low_price + distance*0.382, 2),
            "50.0": round(low_price + distance*0.500, 2),
            "61.8": round(low_price + distance*0.618, 2),
            "78.6": round(low_price + distance*0.786, 2)
        }

    return {
        "trend_structure": trend,
        "bos": bos,
        "choch": choch,
        "swing_high": round(high_price, 2),
        "swing_low": round(low_price, 2),
        "fibonacci": fib,
        "entry_zone": {
            "upper": max(fib["50.0"], fib["61.8"]),
            "lower": min(fib["50.0"], fib["61.8"])
        }
    }
