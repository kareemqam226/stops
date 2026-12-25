"""B7 numbers: the stop a signal needs against the stop the risk unit pays for."""
import json
import statistics
from datetime import datetime, time
from zoneinfo import ZoneInfo

import stops

NY = ZoneInfo("America/New_York")
RTH_OPEN, RTH_CLOSE = time(9, 30), time(16, 0)


def in_rth(ts):
    dt = datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(NY)
    return dt.weekday() < 5 and RTH_OPEN <= dt.time() < RTH_CLOSE


def session_atrs(bars, period=14):
    sessions = {}
    for b in bars:
        if not in_rth(b["ts"]):
            continue
        day = datetime.fromisoformat(b["ts"].replace("Z", "+00:00")).astimezone(NY).date()
        sessions.setdefault(day, []).append(b)
    out = []
    for day, day_bars in sessions.items():
        value = stops.atr(day_bars, period)
        if value is not None:
            out.append(value)
    return out


def main():
    result = {"risk_unit": stops.RISK_UNIT, "instruments": {}}
    for label, path, keys in (
        ("NQ", "data/nq_5m.csv", ("NQ", "MNQ")),
        ("MGC", "data/mgc_5m.csv", ("GC", "MGC")),
    ):
        bars = stops.load_bars(path)
        atrs = session_atrs(bars)
        median_atr = statistics.median(atrs)
        entry = {
            "source": path,
            "sessions": len(atrs),
            "atr5_median_points": round(median_atr, 2),
            "atr5_p10_points": round(sorted(atrs)[int(0.10 * len(atrs))], 2),
            "atr5_p90_points": round(sorted(atrs)[int(0.90 * len(atrs))], 2),
            "contracts": {},
        }
        for key in keys:
            entry["contracts"][key] = stops.table(stops.CONTRACTS[key], median_atr)
        result["instruments"][label] = entry

    with open("results.json", "w", encoding="utf-8") as fh:
        json.dump(result, fh, indent=2)

    for label, e in result["instruments"].items():
        print(f"{label}: {e['sessions']} sessions, 5-minute ATR median "
              f"{e['atr5_median_points']} pt (p10 {e['atr5_p10_points']}, p90 {e['atr5_p90_points']})")
        for key, rows in e["contracts"].items():
            print(f"  {key}")
            print("    mult  stop pt  ticks  risk/contract  contracts at 250")
            for r in rows:
                print(f"    {r['multiple']:<5}{r['stop_points']:>8}{r['stop_ticks']:>7}"
                      f"{r['risk_per_contract']:>15}{r['contracts_at_risk_unit']:>18}")
        print()


if __name__ == "__main__":
    main()
