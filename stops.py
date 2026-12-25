"""How far a stop needs to be, against how far the risk unit allows (B7).

Two numbers decide a trade before the entry does: the distance a stop needs so
it is not inside the noise, and the distance the risk unit can pay for. This
computes both from the same 5-minute bars and shows where they disagree.
"""
from __future__ import annotations

import csv
import statistics
from dataclasses import dataclass

RISK_UNIT = 250.0
COMMISSION_PER_SIDE = 1.25
SLIPPAGE_TICKS_PER_SIDE = 1


@dataclass(frozen=True)
class Contract:
    symbol: str
    dollars_per_point: float
    tick_size: float

    @property
    def dollars_per_tick(self) -> float:
        return self.dollars_per_point * self.tick_size


CONTRACTS = {
    "NQ": Contract("NQ", 20.0, 0.25),
    "MNQ": Contract("MNQ", 2.0, 0.25),
    "GC": Contract("GC", 100.0, 0.1),
    "MGC": Contract("MGC", 10.0, 0.1),
}


def load_bars(path: str) -> list[dict]:
    rows = []
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            rows.append({"ts": r["ts"], "open": float(r["open"]), "high": float(r["high"]),
                         "low": float(r["low"]), "close": float(r["close"])})
    rows.sort(key=lambda r: r["ts"])
    return rows


def true_ranges(bars: list[dict]) -> list[float]:
    out = []
    for prev, cur in zip(bars, bars[1:]):
        out.append(max(cur["high"] - cur["low"],
                       abs(cur["high"] - prev["close"]),
                       abs(cur["low"] - prev["close"])))
    return out


def atr(bars: list[dict], period: int = 14):
    """Mean true range over the last `period` bars."""
    trs = true_ranges(bars)
    if len(trs) < period:
        return None
    return statistics.fmean(trs[-period:])


def stop_distance(atr_value: float, multiple: float) -> float:
    return atr_value * multiple


def round_trip_cost(contract: Contract) -> float:
    return 2 * COMMISSION_PER_SIDE + 2 * SLIPPAGE_TICKS_PER_SIDE * contract.dollars_per_tick


def risk_for_stop(contract: Contract, stop_points: float, contracts: int = 1) -> float:
    return stop_points * contract.dollars_per_point * contracts + round_trip_cost(contract) * contracts


def contracts_allowed(contract: Contract, stop_points: float, risk: float = RISK_UNIT) -> int:
    n = 0
    while risk_for_stop(contract, stop_points, n + 1) <= risk:
        n += 1
        if n > 10000:
            break
    return n


def table(contract: Contract, atr_value: float, multiples=(1.0, 1.5, 2.0, 3.0)) -> list[dict]:
    rows = []
    for m in multiples:
        points = stop_distance(atr_value, m)
        rows.append({
            "multiple": m,
            "stop_points": round(points, 2),
            "stop_ticks": int(points / contract.tick_size),
            "risk_per_contract": round(risk_for_stop(contract, points), 2),
            "contracts_at_risk_unit": contracts_allowed(contract, points),
        })
    return rows
