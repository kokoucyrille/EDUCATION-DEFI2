"""Formats français : espaces insécables pour les milliers, virgule décimale, pourcentages."""
from __future__ import annotations
import math

NBSP = "\u00a0"
ND = "n.d."


def _isnan(v) -> bool:
    try:
        return v is None or (isinstance(v, float) and math.isnan(v)) or v != v
    except Exception:
        return False


def fmt_num(v, decimals: int = 0, nd: str = ND) -> str:
    if _isnan(v):
        return nd
    s = f"{float(v):,.{decimals}f}"
    return s.replace(",", "§").replace(".", ",").replace("§", NBSP)


def fmt_pct(v, decimals: int = 1, nd: str = ND) -> str:
    return nd if _isnan(v) else f"{fmt_num(v, decimals)}{NBSP}%"


def fmt_signed(v, decimals: int = 1, unit: str = "", nd: str = ND) -> str:
    if _isnan(v):
        return nd
    sign = "+" if v > 0 else ("−" if v < 0 else "")
    return f"{sign}{fmt_num(abs(v), decimals)}{(NBSP + unit) if unit else ''}"


def fmt_year(v) -> str:
    return ND if _isnan(v) else str(int(v))


def years_compact(years) -> str:
    ys = sorted(int(y) for y in years)
    if not ys:
        return "—"
    out, start, prev = [], ys[0], ys[0]
    for y in ys[1:] + [None]:
        if y is not None and y == prev + 1:
            prev = y
            continue
        out.append(str(start) if start == prev else f"{start}–{prev}")
        if y is not None:
            start = prev = y
    return ", ".join(out)
