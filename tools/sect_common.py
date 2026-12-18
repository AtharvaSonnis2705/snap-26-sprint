"""Shared helpers for the sectional-mock generators.
Each generator returns an item dict with the CORRECT option first in o (or keep=<index> for fixed formats).
Level d: 0 = real SNAP, 1 = upper SNAP, 2 = SNAP's toughest."""
from fractions import Fraction as F

class Skip(Exception):
    """Raised by a generator when the random numbers it drew don't make a clean question; the builder redraws."""

def num_s(x, dp=2):
    """Format a number: integers plainly (with Indian-style grouping avoided), else up to dp decimals."""
    x = F(x)
    if x.denominator == 1:
        return f"{x.numerator}"
    v = float(x)
    s = f"{v:.{dp}f}".rstrip("0").rstrip(".")
    return s

def frac_s(x):
    x = F(x)
    return f"{x.numerator}" if x.denominator == 1 else f"{x.numerator}/{x.denominator}"

def pct_s(x, dp=2):
    return num_s(x, dp) + "%"

def rs(x):
    x = F(x)
    if x.denominator != 1:
        return "₹" + num_s(x)
    n = x.numerator
    return "₹" + f"{n:,}"

def opts(correct, wrongs, fmt, extra=None):
    """Build [correct, w1, w2, w3] as formatted strings, all distinct. extra: fallback candidate values."""
    c = fmt(correct)
    out = [c]
    for w in list(wrongs) + list(extra or []):
        try:
            s = fmt(w)
        except (ZeroDivisionError, ValueError, OverflowError):
            continue
        if s not in out:
            out.append(s)
        if len(out) == 4:
            return out
    # last resort: nearby values (integers stay integers)
    if F(correct).denominator == 1:
        k = 1
        while len(out) < 4:
            for cand in (F(correct) + k, F(correct) - k):
                try: sv = fmt(cand)
                except Exception: continue
                if sv not in out and len(out) < 4: out.append(sv)
            k += 1
        return out
    k = 1
    while len(out) < 4:
        for cand in (F(correct) * (1 + F(k, 10)), F(correct) * (1 - F(k, 10)), F(correct) + k, F(correct) - k):
            s = fmt(cand)
            if s not in out and len(out) < 4:
                out.append(s)
        k += 1
    return out

def item(ch, d, t, q, o, h, trick, trap, keep=None):
    assert len(o) == 4 and len(set(o)) == 4, (ch, q, o)
    assert len(h) == 3
    return dict(ch=ch, diff="M" if d == 0 else "H", t=t, q=q, o=o, h=h, trick=trick, trap=trap, keep=keep)

def nice(x):
    """Terminating decimals as decimals, otherwise a mixed fraction like 4 2/7."""
    x = F(x)
    den = x.denominator
    while den % 2 == 0: den //= 2
    while den % 5 == 0: den //= 5
    if den == 1: return num_s(x, 4)
    w, rem = divmod(x.numerator, x.denominator)
    return (f"{w} " if w else "") + f"{rem}/{x.denominator}"

def unit(x, one, many):
    return f"{nice(x)} {one if F(x) == 1 else many}"
