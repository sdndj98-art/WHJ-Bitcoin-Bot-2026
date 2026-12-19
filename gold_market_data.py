"""Public COMEX gold futures daily OHLC research data from Yahoo Finance chart API.

GC=F is Yahoo's continuous COMEX gold futures reference, not spot COMEX gold or a broker execution feed. It does not
provide executable bid/ask, CFD financing, commissions, or futures-roll data.
"""
import json
import math
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

BASE_URL = "https://query1.finance.yahoo.com/v8/finance/chart/GC%3DF"
USER_AGENT = "WHJ-Multi-Asset-Research/1.0"


def parse_yahoo_chart(payload):
    if not isinstance(payload, dict):
        raise ValueError("Yahoo chart payload must be a mapping")
    chart = payload.get("chart") or {}
    if chart.get("error"):
        raise RuntimeError("Yahoo chart API error: " + str(chart["error"]))
    results = chart.get("result") or []
    if not results:
        raise ValueError("Yahoo returned no GC=F chart result")
    result = results[0]
    timestamps = result.get("timestamp") or []
    indicators = result.get("indicators") or {}
    quote = (indicators.get("quote") or [{}])[0]
    arrays = [quote.get(k) or [] for k in ("open", "high", "low", "close", "volume")]
    if not timestamps or any(len(values) != len(timestamps) for values in arrays):
        raise ValueError("Yahoo GC=F OHLC arrays are missing or misaligned")

    # Yahoo may append the currently forming daily bar. Its OHLC values can
    # legitimately be internally inconsistent while the session is in flight;
    # exclude that final observation before validating closed-bar invariants.
    closed_count = len(timestamps) - 1
    rows, seen = [], set()
    for i in range(closed_count):
        stamp = timestamps[i]
        values = [arrays[j][i] for j in range(4)]
        if any(v is None or isinstance(v, bool) or not isinstance(v, (int, float))
               or not math.isfinite(v) or v <= 0 for v in values):
            continue
        o, h, l, c = map(float, values)
        if h < max(o, l, c) or l > min(o, h, c):
            timestamp_utc = datetime.fromtimestamp(int(stamp), timezone.utc).isoformat()
            raise ValueError(
                "Impossible gold OHLC relationship at index {} timestamp {}: "
                "open={} high={} low={} close={}".format(
                    i, timestamp_utc, o, h, l, c
                )
            )
        timestamp_ms = int(stamp) * 1000
        if timestamp_ms in seen:
            raise ValueError("Duplicate GC=F daily timestamp")
        seen.add(timestamp_ms)
        volume = arrays[4][i]
        rows.append({
            "timestamp": timestamp_ms, "open": o, "high": h, "low": l,
            "close": c, "volume": float(volume) if isinstance(volume, (int, float)) and math.isfinite(volume) else 0.0,
            "imputed": False,
        })
    rows.sort(key=lambda x: x["timestamp"])
    if len(rows) < 999:
        raise ValueError("Fewer than 999 valid closed GC=F daily candles")
    return rows


def load_gold_daily(period="10y", retries=4):
    if period not in ("5y", "10y"):
        raise ValueError("Supported gold daily history periods are 5y or 10y")
    params = urllib.parse.urlencode({"range": period, "interval": "1d", "events": "history"})
    request = urllib.request.Request(
        BASE_URL + "?" + params,
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
    )
    last_error = None
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(request, timeout=40) as response:
                payload = json.loads(response.read().decode("utf-8"))
            return parse_yahoo_chart(payload)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            last_error = exc
            if attempt + 1 < retries:
                time.sleep(min(2 ** attempt, 8))
    raise RuntimeError("Unable to download Yahoo GC=F daily candles: " + str(last_error))
