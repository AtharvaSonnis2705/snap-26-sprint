"""Quant / DI generators for the sectional mocks. Every answer is computed with exact fractions;
where a second, independent method exists (enumeration, simulation, brute force) it is asserted too."""
import itertools, math
from fractions import Fraction as F
from sect_common import Skip, num_s, frac_s, pct_s, rs, opts, item, nice, unit

def change_s(v):
    v = F(v)
    if v == 0: return "No change"
    return f"{num_s(abs(v))}% {'increase' if v > 0 else 'decrease'}"

# ------------------------------------------------------------------ Percentages
def pct_successive(r, d):
    if d == 0:
        a, b = r.choice([10, 20, 25, 30, 40]), r.choice([10, 15, 20, 25])
        ch = [a, -b]
        txt = f"The price of an article is first increased by {a}% and then decreased by {b}%. What is the net change in its price?"
    else:
        a, b, c = r.choice([10, 20, 25, 30]), r.choice([10, 20, 25]), r.choice([10, 20, 40, 50])
        ch = [a, -b, c] if d == 1 else [-a, b, -c]
        word = lambda x: f"{'increased' if x > 0 else 'decreased'} by {abs(x)}%"
        txt = f"A company's revenue is {word(ch[0])} in Year 1, {word(ch[1])} in Year 2 and {word(ch[2])} in Year 3. What is the net change over the three years?"
    f = F(1)
    for x in ch: f *= 1 + F(x, 100)
    net = (f - 1) * 100
    # second method: successive formula a+b+ab/100 applied pairwise
    acc = F(0)
    for x in ch: acc = acc + x + acc * x / 100
    assert acc == net
    o = opts(net, [sum(ch), -net, net + 1 if sum(ch) != net + 1 else net - 2], change_s)
    return item("Percentages", d, 50 + 15 * d, txt, o,
        ["Percentage changes multiply; they don't add.", "Multiply the factors: " + " × ".join(num_s(1 + F(x, 100)) for x in ch) + ".",
         f"Product = {num_s(f, 4)}, so the net change is {change_s(net)}."],
        "Successive change: a + b + ab/100, applied step by step.", f"{change_s(sum(ch))}: just adding the percentages.")

def pct_expenditure(r, d):
    x = r.choice([20, 25, 30, 40, 50, 60])
    if d == 0:
        red = F(x, 100 + x) * 100
        txt = f"The price of sugar rises by {x}%. By what percent must a family reduce its consumption so that its expenditure on sugar does not change?"
        o = opts(red, [x, F(x, 100 - x) * 100, F(x, 2)], pct_s)
        return item("Percentages", d, 45, txt, o,
            ["Expenditure = price × consumption stays fixed.", "New consumption = 1/(1 + x/100) of the old.",
             f"Reduction = {x}/(100+{x}) = {pct_s(red)}."], "x% rise → cut by x/(100+x).", f"{x}%: assuming the cut equals the rise.")
    y = r.choice([5, 10, 15]) if d == 1 else r.choice([-10, -5, 8, 12])
    if y == x: raise Skip
    new_c = F(100 + y, 100 + x)
    chg = (new_c - 1) * 100
    txt = (f"The price of petrol rises by {x}%. A car owner is willing to let his monthly petrol expense " +
           (f"rise by only {y}%" if y > 0 else f"fall by {-y}%") + ". By what percent must he change his consumption?")
    o = opts(chg, [y - x, -chg, (F(100 + y, 100 - x) - 1) * 100], change_s)
    return item("Percentages", d, 60 + 10 * d, txt, o,
        ["Expense = price × consumption.", f"New consumption factor = (1 {'+' if y > 0 else '−'} {abs(y)}/100) / (1 + {x}/100).",
         f"= {num_s(100 + y)}/{100 + x} = {num_s(new_c, 4)} → {change_s(chg)}."],
        "Consumption factor = expense factor ÷ price factor.", f"{change_s(y - x)}: subtracting the percentages.")

def pct_election(r, d):
    while True:
        T = r.choice(range(20000, 200001, 1000))
        nv = r.choice([10, 15, 20, 25]); inv = r.choice([5, 10, 20]); w = r.choice([52, 55, 56, 58, 60, 62, 65])
        valid = F(T) * (100 - nv) / 100 * (100 - inv) / 100
        M = valid * (2 * w - 100) / 100
        if valid.denominator == 1 and M.denominator == 1: break
    txt = (f"In an election between two candidates, {nv}% of the voters on the list did not vote and {inv}% of the votes cast were invalid. "
           f"The winner got {w}% of the valid votes and won by {int(M):,} votes. How many voters were on the list?")
    wrong = [M * 100 / (2 * w - 100), F(T) * 100 / (100 - nv), M * 100 / (2 * w - 100) * 100 / (100 - inv)]
    o = opts(T, wrong, lambda v: f"{int(round(v)):,}")
    return item("Percentages", d, 75 + 10 * d, txt, o,
        ["Work backwards from the margin: it is a percentage of the VALID votes only.",
         f"Margin = ({w} − {100 - w})% of valid = {2 * w - 100}% of valid → valid = {int(valid):,}.",
         f"Votes cast = valid ÷ {num_s(F(100 - inv, 100))}; list = cast ÷ {num_s(F(100 - nv, 100))} = {T:,}."],
        "Margin% = winner% − loser% of valid votes; then undo each % step.", "Stopping at the valid votes or the votes cast.")

# ------------------------------------------------------------------ Profit & loss (faulty balance)
def pl_faulty(r, d):
    g = r.choice([800, 850, 875, 900, 920, 950, 960])
    if d == 0:
        gain = (F(1000, g) - 1) * 100
        txt = f"A shopkeeper claims to sell his goods at cost price, but uses a weight of {g} g in place of 1 kg. What is his gain percent?"
        o = opts(gain, [F(1000 - g, 10), F(1000 - g, 1000 + g) * 100, gain + 1], pct_s)
        return item("Profit & Loss (Faulty Balance)", d, 45, txt, o,
            ["He gives less but charges for 1 kg.", "Gain% = error / (true weight given) × 100.", f"{1000 - g}/{g} × 100 = {pct_s(gain)}."],
            "Faulty weight: error ÷ weight actually given.", f"{pct_s(F(1000 - g, 10))}: dividing by 1000 instead of {g}.")
    if d == 1:
        p = r.choice([5, 10, 15, 20]); s = 1
        f = F(100 + s * p, 100) * F(1000, g)
        gain = (f - 1) * 100
        txt = (f"A trader sells his goods at {p}% {'above' if s > 0 else 'below'} cost price, but uses a {g} g weight for 1 kg. "
               f"What is his overall profit percent?")
        o = opts(gain, [s * p + (F(1000, g) - 1) * 100, s * p + F(1000 - g, 10), (F(100 + s * p, 100) * F(1000 + (1000 - g), 1000) - 1) * 100], pct_s)
        return item("Profit & Loss (Faulty Balance)", d, 70, txt, o,
            ["Two effects: the price and the weight. They multiply.", f"SP/CP factor = {num_s(F(100 + s * p, 100))} × 1000/{g}.",
             f"= {num_s(f, 4)} → profit {pct_s(gain)}."], "Multiply the factors; never add the percentages.", "Adding the two percentages.")
    b, s_ = r.choice([10, 20, 25]), r.choice([10, 20, 25])
    f = F(100 + b, 100 - s_)
    gain = (f - 1) * 100
    txt = (f"A dishonest dealer takes {b}% more than the indicated weight while buying and gives {s_}% less than the indicated weight while selling. "
           f"He buys and sells at the same price per kg. Find his profit percent.")
    o = opts(gain, [b + s_, (F(100 + b, 100) * F(100 + s_, 100) - 1) * 100, (F(100, 100 - s_) - 1) * 100 + b], pct_s)
    return item("Profit & Loss (Faulty Balance)", d, 80, txt, o,
        ["Track the goods for one 'kg' of money.", f"He receives {100 + b} g per 100 g paid for, and gives {100 - s_} g per 100 g charged.",
         f"Factor = {100 + b}/{100 - s_} = {num_s(f, 4)} → {pct_s(gain)}."], "Profit factor = (100 + buy cheat)/(100 − sell cheat).", f"{b + s_}%: adding the two cheats.")

def pl_markup(r, d):
    if d == 0:
        m, s = r.choice([20, 25, 30, 40, 50]), r.choice([10, 15, 20, 25])
        f = F(100 + m, 100) * F(100 - s, 100)
        res = (f - 1) * 100
        txt = f"A shopkeeper marks his goods {m}% above cost price and allows a discount of {s}%. What is his profit or loss percent?"
        o = opts(res, [m - s, -res if res else 5, m - s - F(m * s, 100) + 1], change_s)
        o = [x.replace("increase", "profit").replace("decrease", "loss").replace("No change", "No profit, no loss") for x in o]
        return item("Profit & Loss (Faulty Balance)", d, 45, txt, o,
            ["Take cost price = 100.", f"Marked price = {100 + m}; after {s}% discount the selling price = {num_s(F(100 + m) * (100 - s) / 100)}.",
             f"Against a cost price of 100 → {change_s(res).replace('increase', 'profit').replace('decrease', 'loss')}."], "m − s − ms/100.", f"{m - s}%: subtracting directly.")
    p, s = r.choice([8, 10, 12, 15, 20]), r.choice([10, 12, 20, 25])
    if d == 2:
        s2 = r.choice([5, 10])
        disc = F(100 - s, 100) * F(100 - s2, 100)
        dtxt = f"two successive discounts of {s}% and {s2}%"
    else:
        disc = F(100 - s, 100); dtxt = f"a discount of {s}%"
    m = (F(100 + p, 100) / disc - 1) * 100
    if m.denominator not in (1, 2, 3, 4, 5, 8, 10, 20, 25, 40, 50, 100, 200, 9, 18, 27, 81, 36, 6, 12):  # keep it clean-ish
        pass
    txt = f"After {dtxt} on the marked price, a trader still makes a profit of {p}%. By what percent above cost price was the article marked?"
    o = opts(m, [p + s + (s2 if d == 2 else 0), m + 2, (F(100 + p, 100) * (2 - disc) - 1) * 100], pct_s)
    return item("Profit & Loss (Faulty Balance)", d, 70, txt, o,
        ["Let the cost price be 100.", f"SP = {100 + p}, and SP = MP × {num_s(disc, 4)}.", f"MP = {100 + p}/{num_s(disc, 4)} = {num_s(100 + m)} → marked up {pct_s(m)}."],
        "MP/CP = (1 + profit) ÷ (discount factor).", f"{p + s}%: adding profit and discount.")

def pl_same_sp(r, d):
    if d == 0:
        x = r.choice([10, 12, 15, 20, 25])
        loss = F(x * x, 100)
        sp = r.choice([1200, 2400, 4800, 6000, 9600])
        txt = f"Two phones are sold for {rs(sp)} each. One is sold at a {x}% profit and the other at a {x}% loss. What is the overall result?"
        o = opts(-loss, [0, loss, -F(x, 2)], lambda v: "No profit, no loss" if v == 0 else f"{num_s(abs(v))}% {'loss' if v < 0 else 'profit'}")
        return item("Profit & Loss (Faulty Balance)", d, 40, txt, o,
            ["Equal selling prices, equal % profit and loss: there is always a loss.", "Loss% = x²/100.", f"{x}²/100 = {num_s(loss)}% loss."],
            "Same SP, ±x% → loss of x²/100 %.", "No profit, no loss: the % cancel only when the COST prices are equal.")
    a, b = r.choice([20, 25, 50]), r.choice([10, 20, 25])
    S = 6000 * (100 + a) * (100 - b) // math.gcd((100 + a) * (100 - b), 6000)
    S = r.choice([2, 3]) * S
    cp1, cp2 = F(S * 100, 100 + a), F(S * 100, 100 - b)
    if cp1.denominator != 1 or cp2.denominator != 1: raise Skip
    res = (F(2 * S) / (cp1 + cp2) - 1) * 100
    lab = lambda v: "No profit, no loss" if v == 0 else f"{num_s(abs(v))}% {'loss' if v < 0 else 'profit'}"
    txt = f"Two machines are sold for {rs(S)} each, one at a {a}% profit and the other at a {b}% loss. Find the overall profit or loss percent."
    o = opts(res, [F(a - b, 2), F(a - b), -res], lab)
    return item("Profit & Loss (Faulty Balance)", d, 75, txt, o,
        ["The percentages are on different cost prices, so don't average them.", f"CP₁ = {rs(cp1)}, CP₂ = {rs(cp2)}.",
         f"Total CP = {rs(cp1 + cp2)} vs total SP = {rs(2 * S)} → {lab(res)}."], "Find each cost price, then compare totals.", f"{lab(F(a - b, 2))}: averaging the percentages.")

# ------------------------------------------------------------------ Time & work
def tw_pairs(r, d):
    if d == 0:
        while True:
            a, b = r.sample([6, 8, 9, 10, 12, 15, 18, 20, 24, 30, 36], 2)
            t = F(a * b, a + b)
            if t.denominator in (1, 2, 4, 5): break
        txt = f"A can complete a piece of work in {a} days and B in {b} days. If they work together, in how many days will they complete it?"
        o = opts(t, [F(a + b, 2), a + b, abs(a - b)], lambda v: unit(v, "day", "days"))
        return item("Time & Work", d, 45, txt, o, ["Add the one-day rates.", f"Rates 1/{a} + 1/{b}.", f"ab/(a+b) = {a * b}/{a + b} = {num_s(t)} days."],
            "Together = ab/(a+b).", "Averaging the two times.")
    if d == 1:
        while True:
            A, B, C = r.sample(range(2, 9), 3); W = r.choice([60, 120, 72, 48])
            ab, bc, ca = F(W, A + B), F(W, B + C), F(W, C + A)
            if all(x.denominator == 1 for x in (ab, bc, ca)): break
        want = r.choice(["all", "A"])
        ans = F(W, A + B + C) if want == "all" else F(W, A)
        txt = (f"A and B together can do a job in {ab} days, B and C in {bc} days, and C and A in {ca} days. " +
               ("How long will A, B and C take working together?" if want == "all" else "How long will A take working alone?"))
        wrong = [F(W, 2 * (A + B + C)) if want == "all" else F(W, A + B + C), F(ab + bc + ca, 3), F(W, B)]
        o = opts(ans, wrong, lambda v: unit(v, "day", "days"))
        return item("Time & Work", d, 75, txt, o,
            ["Adding the three pair rates counts everyone twice.", f"Take the work as {W} units: pair rates are {A + B}, {B + C}, {C + A} units/day.",
             f"A+B+C = {A + B + C} units/day" + (f" → {num_s(ans)} days." if want == "all" else f"; A = {A + B + C} − {B + C} = {A} → {num_s(ans)} days.")],
            "LCM as total work; halve the sum of pair rates.", "Forgetting to halve the sum of the pair rates.")
    while True:
        a, b = r.sample([10, 12, 15, 18, 20, 24, 30, 36, 40], 2); k = r.choice([3, 4, 5, 6])
        W = a * b // math.gcd(a, b); ra, rb = W // a, W // b
        left = W - k * (ra + rb)
        if left <= 0: continue
        t = k + F(left, rb)
        if t.denominator in (1, 2, 3, 4): break
    txt = f"A can do a work in {a} days and B in {b} days. They start together, but A leaves after {k} days. In how many days in total is the work completed?"
    o = opts(t, [F(left, rb), k + F(left, ra), t + 1], lambda v: unit(v, "day", "days"))
    return item("Time & Work", d, 80, txt, o,
        [f"Take the work as LCM({a}, {b}) = {W} units.", f"A does {ra}/day, B does {rb}/day; in {k} days together they finish {k * (ra + rb)}.",
         f"B does the remaining {left} units in {nice(F(left, rb))} days → total {nice(t)} days."], "Units method: LCM as total work.",
        "Giving only B's extra days, not the total.")

def tw_pipes(r, d):
    while True:
        a, b = r.sample([6, 8, 10, 12, 15, 20], 2); c = r.choice([12, 15, 20, 24, 30, 40, 60])
        if c in (a, b): continue
        W = math.lcm(a, b, c); net = W // a + W // b - W // c
        if net <= 0: continue
        t = F(W, net)
        if t.denominator in (1, 2, 4, 5): break
    if d == 0:
        txt = f"Pipes A and B fill a tank in {a} and {b} hours. Pipe C empties the full tank in {c} hours. If all three are opened together, how long will the empty tank take to fill?"
        o = opts(t, [F(W, W // a + W // b + W // c), F(a * b, a + b), t + 2], lambda v: unit(v, "hour", "hours"))
        return item("Time & Work", d, 55, txt, o, ["The emptying pipe's rate is subtracted.", f"Tank = {W} units: rates +{W // a}, +{W // b}, −{W // c}.",
            f"Net {net} units/hour → {num_s(t)} hours."], "LCM units; outlet rate negative.", "Adding the outlet's rate.")
    # outlet opened after k hours
    k = r.choice([1, 2, 3])
    fill = k * (W // a + W // b)
    if fill >= W: raise Skip
    t2 = k + F(W - fill, net)
    txt = f"Pipes A and B can fill a tank in {a} and {b} hours. Both are opened, and after {k} hour{'s' if k > 1 else ''} an outlet that can empty the full tank in {c} hours is also opened. When will the tank be full (from the start)?"
    o = opts(t2, [F(W - fill, net), t, k + F(W, net)], lambda v: unit(v, "hour", "hours"))
    return item("Time & Work", d, 80, txt, o, [f"Tank = {W} units; inlets give {W // a + W // b} units/hour.", f"In {k} h: {fill} units. Then net {net} units/hour.",
        f"Remaining {W - fill} ÷ {net} = {nice(F(W - fill, net))} h → total {nice(t2)} hours."], "Split the time into phases.", "Forgetting the first phase.")

def tw_efficiency(r, d):
    k = F(r.choice([2, 3, F(3, 2), F(5, 2)])); T = r.choice([6, 8, 10, 12, 15, 18])
    tA = T * (k + 1) / k; tB = T * (k + 1)
    if tA.denominator != 1: raise Skip
    who = "A" if d == 0 else "B"
    ans = tA if who == "A" else tB
    txt = f"A is {num_s(k)} times as efficient as B. Together they finish a job in {T} days. In how many days can {who} alone finish it?"
    o = opts(ans, [T * k, tB if who == "A" else tA, T * (k + 1) / 2], lambda v: unit(v, "day", "days"))
    wages = ""
    return item("Time & Work", d, 50 + 10 * d, txt, o, ["Efficiency ratio = work-per-day ratio.", f"A : B = {num_s(k)} : 1, so in {T} days the work = {T} × {num_s(k + 1)} units (B = 1 unit/day).",
        f"{who} alone: {num_s(T * (k + 1))} ÷ {num_s(k if who == 'A' else 1)} = {num_s(ans)} days."], "Work = (sum of efficiencies) × time.", "Multiplying the time by the ratio.")

# ------------------------------------------------------------------ Time, speed & distance
def tsd_trains(r, d):
    L1, L2 = r.choice([120, 150, 180, 200, 240, 270]), r.choice([100, 130, 150, 160, 210, 300])
    v1, v2 = r.choice([36, 45, 54, 72, 90]), r.choice([18, 27, 36, 54])
    if v1 == v2: raise Skip
    same = d >= 1
    rel = (v1 - v2 if same else v1 + v2) * F(5, 18)
    t = F(L1 + L2) / rel
    if t.denominator not in (1, 2, 4, 5): raise Skip
    if d == 2:
        txt = (f"A train {L1} m long running at {v1} km/h overtakes another train running at {v2} km/h in the same direction "
               f"and passes it completely in {num_s(t)} seconds. What is the length of the second train?")
        o = opts(L2, [t * (v1 + v2) * F(5, 18) - L1, t * rel, L2 + 30], lambda v: num_s(v) + " m")
        return item("Time, Speed & Distance", d, 80, txt, o, ["Same direction → subtract the speeds.", f"Relative speed = {v1 - v2} km/h = {num_s(rel)} m/s.",
            f"Total length = {num_s(rel)} × {num_s(t)} = {L1 + L2} m → second train = {L2} m."], "Crossing distance = sum of lengths.", "Adding the speeds.")
    txt = (f"Two trains of lengths {L1} m and {L2} m run at {v1} km/h and {v2} km/h in " + ("the same direction" if same else "opposite directions") +
           ". How long do they take to cross each other completely?")
    wrong = [F(L1 + L2) / ((v1 + v2 if same else v1 - v2) * F(5, 18)), F(L1 + L2) / (v1 + v2 if not same else v1 - v2), F(L1) / rel]
    o = opts(t, wrong, lambda v: num_s(v) + " s")
    return item("Time, Speed & Distance", d, 55 + 10 * d, txt, o, [("Same" if same else "Opposite") + " direction → " + ("subtract" if same else "add") + " the speeds.",
        f"Relative speed = {v1 - v2 if same else v1 + v2} km/h = {num_s(rel)} m/s; distance = {L1 + L2} m.", f"{L1 + L2} ÷ {num_s(rel)} = {num_s(t)} s."],
        "km/h × 5/18 = m/s.", "Using the wrong relative speed or one train's length.")

def tsd_boats(r, d):
    while True:
        b, s = r.choice(range(8, 25)), r.choice(range(1, 7))
        D = r.choice([24, 30, 36, 42, 48, 60, 72, 84, 90])
        t1, t2 = F(D, b + s), F(D, b - s)
        if t1.denominator in (1, 2, 4) and t2.denominator in (1, 2, 4) and b > s: break
    if d == 0:
        txt = f"A boat goes {D} km downstream in {unit(t1, 'hour', 'hours')} and returns upstream in {unit(t2, 'hour', 'hours')}. Find the speed of the stream."
        o = opts(s, [b, F(b + s, 2), s + 1], lambda v: num_s(v) + " km/h")
        return item("Time, Speed & Distance", d, 55, txt, o, ["Find the downstream and upstream speeds first.", f"Down = {b + s}, up = {b - s} km/h.",
            f"Stream = (down − up)/2 = {s} km/h."], "Boat = (D+U)/2, stream = (D−U)/2.", "Giving the boat's speed.")
    T = t1 + t2
    txt = (f"A boat's speed in still water is {b} km/h and the stream flows at {s} km/h. The boat goes {D} km downstream and comes back. "
           + ("What is the total time taken?" if d == 1 else "What is its average speed for the round trip?"))
    if d == 1:
        o = opts(T, [F(2 * D, b), F(2 * D, b + s), T + 1], lambda v: unit(v, "hour", "hours"))
        return item("Time, Speed & Distance", d, 60, txt, o, ["Speed differs each way.", f"Down {b + s} km/h, up {b - s} km/h.",
            f"{D}/{b + s} + {D}/{b - s} = {num_s(t1)} + {num_s(t2)} = {num_s(T)} hours."], "Time = D/(b+s) + D/(b−s).", "Ignoring the stream (2D/b).")
    avg = F(2 * D) / T
    o = opts(avg, [b, F(b + s + b - s, 2) + 1, avg - 1], lambda v: num_s(v) + " km/h")
    return item("Time, Speed & Distance", d, 70, txt, o, ["Equal distances → harmonic mean of the two speeds.", f"Down {b + s}, up {b - s}.",
        f"2×{b + s}×{b - s}/{2 * b} = {num_s(avg)} km/h."], "Round-trip average = (b² − s²)/b.", f"{b} km/h: assuming the stream cancels out.")

def tsd_late_early(r, d):
    while True:
        v1, v2 = r.sample([3, 4, 5, 6, 8, 10, 12, 15, 20, 30, 40, 50, 60], 2)
        if v1 >= v2: v1, v2 = v2, v1
        x, y = r.choice([5, 6, 10, 12, 15, 20]), r.choice([4, 5, 6, 10, 15])
        D = F(v1 * v2, v2 - v1) * F(x + y, 60)
        if D.denominator == 1 and D < 400: break
    txt = (f"If a man travels at {v1} km/h he reaches his office {x} minutes late; at {v2} km/h he reaches {y} minutes early. "
           f"What is the distance to his office?")
    o = opts(D, [F(v1 * v2, v2 - v1) * F(abs(x - y), 60), F(v1 * v2, v2 - v1), F(v1 + v2, 2) * F(x + y, 60)], lambda v: num_s(v) + " km")
    T_ok = D / v1 - F(x, 60)
    assert D / v2 + F(y, 60) == T_ok
    return item("Time, Speed & Distance", d, 65 + 5 * d, txt, o, ["The time difference between the two speeds is late + early.",
        f"D/{v1} − D/{v2} = {x + y} min = {nice(F(x + y, 60))} h.", f"D = {v1}×{v2}/({v2}−{v1}) × {nice(F(x + y, 60))} = {num_s(D)} km."],
        "D = (v₁v₂/(v₂−v₁)) × total time gap.", "Using the difference of the minutes instead of the sum.")

def tsd_avg(r, d):
    if d == 0:
        a, b = r.sample([30, 40, 45, 60, 72, 90], 2)
        avg = F(2 * a * b, a + b)
        txt = f"A car goes from P to Q at {a} km/h and returns at {b} km/h. What is its average speed for the whole trip?"
        o = opts(avg, [F(a + b, 2), avg + 2, avg - 3], lambda v: num_s(v) + " km/h")
        return item("Time, Speed & Distance", d, 40, txt, o, ["Equal distances → not the simple average.", "Average = 2ab/(a+b).", f"= {num_s(avg)} km/h."],
            "Equal distance: harmonic mean.", "Simple average.")
    a, b, c = r.sample([20, 30, 40, 60, 80, 120], 3)
    avg = F(3) / (F(1, a) + F(1, b) + F(1, c))
    txt = f"A cyclist covers three equal stretches of a route at {a}, {b} and {c} km/h. What is his average speed?"
    o = opts(avg, [F(a + b + c, 3), avg + 3, F(2 * a * c, a + c)], lambda v: num_s(v) + " km/h")
    return item("Time, Speed & Distance", d, 60, txt, o, ["Equal distances again: average the TIMES, not the speeds.",
        f"Take each stretch = LCM({a},{b},{c}) km.", f"3 ÷ (1/{a} + 1/{b} + 1/{c}) = {num_s(avg)} km/h."], "Harmonic mean of n speeds = n/Σ(1/v).", "Arithmetic mean.")

# ------------------------------------------------------------------ SI / CI
def ci_diff(r, d):
    rr = r.choice([4, 5, 8, 10, 12, 15, 20])
    if d < 2:
        P = r.choice([5000, 8000, 10000, 12000, 15000, 20000, 25000])
        D = F(P * rr * rr, 10000)
        if D.denominator != 1: raise Skip
        txt = f"The difference between compound interest and simple interest on a sum for 2 years at {rr}% per annum is {rs(D)}. Find the sum."
        o = opts(P, [D * 100 / rr, P * 2, P + P // 4], rs)
        return item("Simple & Compound Interest", d, 50, txt, o, ["Use the 2-year difference formula.", "CI − SI (2 yrs) = P(r/100)².",
            f"P = {D} ÷ {num_s(F(rr * rr, 10000), 4)} = {rs(P)}."], "D₂ = Pr²/10⁴.", "Using r/100 instead of (r/100)².")
    P = r.choice([8000, 10000, 20000, 25000, 40000])
    D3 = F(P * rr * rr * (300 + rr), 10 ** 6)
    if D3.denominator != 1: raise Skip
    txt = f"Find the difference between the compound interest and simple interest on {rs(P)} for 3 years at {rr}% per annum (compounded annually)."
    SI = F(P * rr * 3, 100); CI = P * (F(100 + rr, 100) ** 3 - 1)
    assert CI - SI == D3
    o = opts(D3, [F(P * rr * rr, 10000), 3 * F(P * rr * rr, 10000), D3 + 100], rs)
    return item("Simple & Compound Interest", d, 75, txt, o, ["There is a 3-year formula too.", "D₃ = P(r/100)²(3 + r/100).",
        f"CI = {rs(CI)}, SI = {rs(SI)} → difference {rs(D3)}."], "D₃ = Pr²(300+r)/10⁶.", "Using the 2-year formula.")

def ci_growth(r, d):
    if d == 0:
        n = r.choice([3, 4, 5, 6, 8]); k = r.choice([2, 3])
        txt = f"A sum of money doubles itself in {n} years at compound interest. In how many years will it become {2 ** k} times itself?"
        o = opts(n * k, [n * 2 ** (k - 1), n * 2 ** k, n * (k + 1)], lambda v: f"{num_s(v)} years")
        return item("Simple & Compound Interest", d, 40, txt, o, ["Under CI the multiplier compounds.", f"Every {n} years the amount doubles.",
            f"{2 ** k} = 2^{k} → {k} doublings = {n * k} years."], "2ⁿ times in n × doubling time.", "Treating it like simple interest.")
    P = r.choice([10000, 16000, 20000, 40000, 80000]); rr = r.choice([10, 20, 5]) if d == 1 else r.choice([10, 20])
    A = P * F(100 + F(rr, 2), 100) ** 2 * (1 if d == 1 else F(100 + F(rr, 2), 100) ** 2)
    yrs = 1 if d == 1 else 2
    if A.denominator != 1: raise Skip
    CI = A - P
    txt = f"Find the compound interest on {rs(P)} for {yrs} year{'s' if yrs > 1 else ''} at {rr}% per annum, compounded half-yearly."
    o = opts(CI, [F(P * rr * yrs, 100), P * (F(100 + rr, 100) ** yrs - 1), CI + 50], rs)
    return item("Simple & Compound Interest", d, 65, txt, o, ["Half-yearly: halve the rate, double the periods.", f"{num_s(F(rr, 2))}% per half-year for {2 * yrs} periods.",
        f"A = {rs(P)} × {num_s(F(100 + F(rr, 2), 100))}^{2 * yrs} = {rs(A)} → CI = {rs(CI)}."], "Half-yearly: (1 + r/200)^(2n).", "Compounding annually.")

# ------------------------------------------------------------------ Ratio & mixtures
def mix_alligation(r, d):
    while True:
        a, b = sorted(r.sample([20, 24, 30, 32, 36, 40, 45, 50, 60, 64, 72, 80], 2))
        m = r.choice(range(a + 1, b))
        x, y = F(b - m), F(m - a)
        g = math.gcd(b - m, m - a)
        if g and (b - m) // g <= 9 and (m - a) // g <= 9: break
    if d == 0:
        txt = f"In what ratio must rice at {rs(a)}/kg be mixed with rice at {rs(b)}/kg so that the mixture costs {rs(m)}/kg?"
        R = lambda p, q: f"{p // math.gcd(p, q)} : {q // math.gcd(p, q)}"
        o = [R(b - m, m - a), R(m - a, b - m), R(a, b), R(b - m + 1, m - a)]
        if len(set(o)) < 4: raise Skip
        return item("Ratio & Mixtures", d, 45, txt, o, ["Use alligation.", f"Cheaper : dearer = (dearer − mean) : (mean − cheaper).",
            f"({b}−{m}) : ({m}−{a}) = {o[0]}."], "Alligation cross.", "Reversing the ratio.")
    # replacement
    V = r.choice([40, 50, 60, 80, 100]); x = r.choice([4, 5, 8, 10, 20]); k = 2 if d == 1 else 3
    if x >= V: raise Skip
    left = V * F(V - x, V) ** k
    txt = (f"A vessel holds {V} litres of milk. {x} litres are taken out and replaced with water; this is done {k} times in all. "
           f"How much milk is left?")
    o = opts(left, [V - k * x, V * F(V - x, V), V - x * k + F(x * x, V)], lambda v: num_s(v, 2) + " litres")
    sim = F(V)
    for _ in range(k): sim = sim - sim * F(x, V)
    assert sim == left
    return item("Ratio & Mixtures", d, 65 + 5 * d, txt, o, ["Each step removes the same FRACTION of the milk.", f"Fraction kept each time = {V - x}/{V}.",
        f"Milk = {V} × ({V - x}/{V})^{k} = {num_s(left, 2)} litres."], "Final = initial × (1 − x/V)ⁿ.", f"{V - k * x} litres: subtracting {x} litres each time.")

def ratio_income(r, d):
    while True:
        a, b = r.sample(range(2, 9), 2); c, e = r.sample(range(2, 9), 2)
        S = r.choice([1000, 2000, 2500, 3000, 4000, 5000])
        den = a * e - b * c
        if den == 0: continue
        k = F(S * (e - c), den)
        if math.gcd(a, b) == 1 and math.gcd(c, e) == 1 and k.denominator == 1 and k > 0 and a * k >= 2 * S and b * k >= 2 * S and (a * k - S) * e == (b * k - S) * c: break
    txt = f"The incomes of A and B are in the ratio {a} : {b} and their expenditures are in the ratio {c} : {e}. If each saves {rs(S)}, what is A's income?"
    o = opts(a * k, [b * k, a * k + S, (a * k - S)], rs)
    return item("Ratio & Mixtures", d, 70, txt, o, ["Incomes = {a}x, {b}x; savings equal → expenditures {a}x − S, {b}x − S.".format(a=a, b=b),
        f"({a}x − {S}) : ({b}x − {S}) = {c} : {e}.", f"x = {num_s(k)} → A's income = {rs(a * k)}."], "Set up one equation in x from the expenditure ratio.", "Giving B's income.")

# ------------------------------------------------------------------ Quadratics
def quad_roots(r, d):
    while True:
        p, q_ = r.sample([-6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6, 7], 2)
        if p + q_ != 0: break
    S, P = p + q_, p * q_
    eq = f"x² {'−' if S > 0 else '+'} {abs(S)}x {'+' if P > 0 else '−'} {abs(P)} = 0".replace(" 1x", " x")
    kind = r.choice(["sq", "inv", "cube"] if d else ["sq", "inv"])
    if kind == "sq": val, expr, w = S * S - 2 * P, "α² + β²", [S * S + 2 * P, S * S, S * S - P]
    elif kind == "inv": val, expr, w = F(S, P), "1/α + 1/β", [F(P, S), -F(S, P), F(S * S, P)]
    else: val, expr, w = S ** 3 - 3 * P * S, "α³ + β³", [S ** 3 - 3 * P, S ** 3 + 3 * P * S, S ** 3]
    assert val == {"sq": p * p + q_ * q_, "inv": F(1, p) + F(1, q_), "cube": p ** 3 + q_ ** 3}[kind]
    txt = f"If α and β are the roots of {eq}, find {expr}."
    o = opts(val, w, frac_s)
    return item("Quadratic Equations", d, 45 + 10 * d, txt, o, ["Don't solve for the roots; use sum and product.", f"α + β = {S}, αβ = {P}.",
        {"sq": "(α+β)² − 2αβ", "inv": "(α+β)/αβ", "cube": "(α+β)³ − 3αβ(α+β)"}[kind] + f" = {frac_s(val)}."], "Express in terms of α+β and αβ.", "Sign slip in the identity.")

def quad_k(r, d):
    if d == 0:
        m = r.choice([2, 3, 4, 5, 6]); n = r.choice([1, 2, 3, 4, 5])
        # roots differ by n with sum 2m+n
        a1, a2 = m + n, m
        S, k = a1 + a2, a1 * a2
        txt = f"The roots of x² − {S}x + k = 0 differ by {n}. Find k."
        o = opts(k, [k + n, S * n, k - 2], num_s)
        return item("Quadratic Equations", d, 50, txt, o, ["You know the sum and the difference of the roots.", f"Sum = {S}, difference = {n} → roots {a1} and {a2}.",
            f"k = product = {k}."], "(α−β)² = (α+β)² − 4αβ.", "Guessing a product that doesn't match the sum.")
    if d == 1:
        m = r.choice([2, 3, 4]); a = r.choice([1, 2, 3]); b_ = r.choice([-6, -3, 3, 6, 9])
        # one root is m times the other: m b^2 = (m+1)^2 a c ; choose c
        c = F(m * b_ * b_, (m + 1) ** 2 * a)
        if c.denominator != 1: raise Skip
        txt = f"One root of {a if a > 1 else ''}x² {'+' if b_ > 0 else '−'} {abs(b_)}x + c = 0 is {m} times the other. Find c."
        o = opts(c, [F(b_ * b_, 4 * a), F(m * b_ * b_, (m * m) * a), c + 1], frac_s)
        root = F(-b_, (m + 1) * a)
        assert a * root * root + b_ * root + c == 0 and a * (m * root) ** 2 + b_ * m * root + c == 0
        return item("Quadratic Equations", d, 70, txt, o, ["Let the roots be t and " + str(m) + "t.", f"Sum: {m + 1}t = {frac_s(F(-b_, a))}; product: {m}t² = c/{a}.",
            f"t = {frac_s(root)} → c = {frac_s(c)}."], "Condition: m b² = (m+1)² a c.", "Using the equal-roots condition b² = 4ac.")
    v = r.choice([40, 45, 50, 60]); dv = r.choice([5, 10, 15]); dt = r.choice([1, F(1, 2)])
    D = F(v * (v + dv), dv) * dt
    if D.denominator != 1 or D > 900: raise Skip
    txt = (f"A car would take {num_s(dt)} hour{'s' if dt > 1 else ''} less to cover {num_s(D)} km if its speed were {dv} km/h more. What is its usual speed?")
    o = opts(v, [v + dv, v - dv, F(D, dt) / 10], lambda x: num_s(x) + " km/h")
    assert D / v - D / (v + dv) == dt
    return item("Quadratic Equations", d, 90, txt, o, ["Set up time difference = " + num_s(dt) + " h.", f"{num_s(D)}/x − {num_s(D)}/(x+{dv}) = {num_s(dt)}.",
        f"→ x² + {dv}x − {num_s(D * dv / dt)} = 0 → x = {v} km/h. (Plug options in to save time.)"], "Back-solve from the options.", "Giving the faster speed.")

# ------------------------------------------------------------------ Mensuration
def mens_solids(r, d):
    if d == 0:
        R = r.choice([3, 6, 9, 12]); rr = r.choice([1, 2, 3]); h = r.choice([4, 6, 8, 12])
        if R % rr: raise Skip
        n = F(4 * R ** 3, 3 * rr * rr * h) * 3  # cones: (1/3) pi r^2 h
        n = F(F(4, 3) * R ** 3, F(1, 3) * rr * rr * h)
        if n.denominator != 1 or n < 6: raise Skip
        txt = f"A solid metal sphere of radius {R} cm is melted and recast into cones of radius {rr} cm and height {h} cm. How many cones are made?"
        o = opts(n, [3 * n, 2 * n, n + 3 if n % 3 else n // 3], num_s)
        return item("Mensuration", d, 55, txt, o, ["Volume is conserved; π cancels.", f"Sphere: (4/3)π×{R}³; cone: (1/3)π×{rr}²×{h}.",
            f"Number = 4×{R}³ ÷ ({rr}²×{h}) = {num_s(n)}."], "Ratio of volumes; cancel π and the 1/3.", "Forgetting the 1/3 in the cone formula.")
    a, b = r.choice([10, 20, 25, 50]), r.choice([10, 20, 25])
    if d == 1:
        f = F(100 + a, 100) ** 2 * F(100 - b, 100)
        txt = f"The radius of a cylinder is increased by {a}% and its height is decreased by {b}%. What is the percentage change in its volume?"
        o = opts((f - 1) * 100, [2 * a - b, (F(100 + a, 100) * F(100 - b, 100) - 1) * 100, (f - 1) * 100 + 5], change_s)
        return item("Mensuration", d, 60, txt, o, ["Volume ∝ r²h.", f"Factor = {num_s(F(100 + a, 100))}² × {num_s(F(100 - b, 100))}.",
            f"= {num_s(f, 4)} → {change_s((f - 1) * 100)}."], "Square the radius factor.", "Not squaring the radius factor.")
    L, B, w = r.choice([40, 50, 60, 80]), r.choice([20, 25, 30, 40]), r.choice([2, 3, 4, 5])
    path = (L + 2 * w) * (B + 2 * w) - L * B
    cost = r.choice([20, 25, 40, 50])
    txt = f"A rectangular lawn {L} m × {B} m has a path {w} m wide all around it on the outside. Find the cost of paving the path at {rs(cost)} per m²."
    o = opts(path * cost, [((L + w) * (B + w) - L * B) * cost, (2 * w * (L + B)) * cost, ((L + 2 * w) * (B + 2 * w)) * cost], rs)
    assert path == 2 * w * (L + B) + 4 * w * w
    return item("Mensuration", d, 70, txt, o, ["Outer rectangle minus the lawn.", f"Outer = {L + 2 * w} × {B + 2 * w}.",
        f"Path = {(L + 2 * w) * (B + 2 * w)} − {L * B} = {path} m² → {rs(path * cost)}."], "Path area = 2w(L+B) + 4w².", "Missing the four corner squares.")

def mens_triangle(r, d):
    trip = r.choice([(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (6, 8, 10), (9, 12, 15), (20, 21, 29)])
    k = r.choice([1, 2]) if trip[2] < 20 else 1
    a, b, c = [k * x for x in trip]
    area = F(a * b, 2); s = F(a + b + c, 2); inr = area / s; circ = F(c, 2)
    if d == 0:
        txt = f"Find the area of a triangle with sides {a} cm, {b} cm and {c} cm."
        o = opts(area, [a * b, area + a, F(a * c, 2)], lambda v: num_s(v) + " cm²")
        return item("Mensuration", d, 45, txt, o, ["Check for a Pythagorean triple before using Heron.", f"{a}² + {b}² = {c}²: it is right-angled.",
            f"Area = ½ × {a} × {b} = {num_s(area)} cm²."], "Spot the triple.", "Forgetting the ½.")
    want = "in" if d == 1 else "both"
    if want == "in":
        txt = f"Find the radius of the circle inscribed in a triangle with sides {a}, {b} and {c} cm."
        o = opts(inr, [circ, F(a + b - c, 1), inr + 1], lambda v: num_s(v) + " cm")
        return item("Mensuration", d, 60, txt, o, ["r = Area / semi-perimeter.", f"Right triangle: area = {num_s(area)}, s = {num_s(s)}.",
            f"r = {num_s(inr)} cm. (Right triangle shortcut: r = (a+b−c)/2.)"], "r = Δ/s; for right triangles (a+b−c)/2.", "Giving the circumradius c/2.")
    txt = f"For a triangle with sides {a}, {b} and {c} cm, what is the ratio of its circumradius to its inradius?"
    g = F(circ / inr)
    o = opts(g, [1 / g, g + 1, F(c, a)], lambda v: f"{v.numerator} : {v.denominator}")
    return item("Mensuration", d, 75, txt, o, ["It's right-angled: R = hypotenuse/2.", f"R = {num_s(circ)}, r = Area/s = {num_s(inr)}.",
        f"R : r = {g.numerator} : {g.denominator}."], "Right triangle: R = c/2, r = (a+b−c)/2.", "Inverting the ratio.")

# ------------------------------------------------------------------ Number system
def ns_remainder(r, d):
    if d == 0:
        a, m = r.choice([(2, 5), (3, 7), (2, 7), (3, 5), (7, 10), (4, 9), (5, 6)]); n = r.choice(range(25, 120))
        ans = pow(a, n, m)
        cyc = next(k for k in range(1, m + 1) if pow(a, k, m) == 1)
        txt = f"What is the remainder when {a}^{n} is divided by {m}?"
        o = opts(ans, [(ans + 1) % m, (ans + 2) % m, (ans + m - 1) % m], num_s)
        return item("Number System", d, 50, txt, o, [f"Powers of {a} mod {m} repeat.", f"Cycle length {cyc}: " + ", ".join(str(pow(a, k, m)) for k in range(1, cyc + 1)) + ".",
            f"{n} mod {cyc} = {n % cyc or cyc} → remainder {ans}."], "Find the cycle of remainders.", "Mis-counting the position in the cycle.")
    if d == 1:
        a, b, c_ = r.choice([(4, 6, 9), (5, 6, 8), (6, 8, 12), (9, 12, 15), (10, 12, 15), (12, 15, 20)]); rem = r.choice([1, 2, 3, 4])
        if rem >= a: raise Skip
        L = math.lcm(a, b, c_)
        k = next(k for k in range(1, 100) if (L * k + rem) % 7 == 0)
        ans = L * k + rem
        txt = f"Find the least number which leaves remainder {rem} when divided by {a}, {b} or {c_}, but is exactly divisible by 7."
        assert all(ans % x == rem for x in (a, b, c_)) and ans % 7 == 0
        assert all(not (all(n % x == rem for x in (a, b, c_)) and n % 7 == 0) for n in range(1, ans))
        o = opts(ans, [L + rem, ans + L, L * 7 + rem if L * 7 + rem != ans else ans + 2 * L], num_s)
        return item("Number System", d, 80, txt, o, ["The number is LCM × k + remainder.", f"LCM({a},{b},{c_}) = {L}; try {L}k + {rem}.",
            f"k = {k} gives {ans}, the first one divisible by 7."], "LCM·k + r, then test divisibility.", f"{L + rem}: not checking divisibility by 7.")
    n = r.choice([60, 72, 84, 90, 96, 120, 144, 180, 240, 360])
    divs = [x for x in range(1, n + 1) if n % x == 0]
    kind = r.choice(["count", "odd", "zeros"])
    if kind == "zeros":
        N = r.choice([100, 125, 150, 200, 250, 300, 500])
        z = sum(N // 5 ** k for k in range(1, 5))
        txt = f"How many zeros are there at the end of {N}! (the product 1 × 2 × … × {N})?"
        o = opts(z, [N // 5, N // 10, z + 1], num_s)
        return item("Number System", d, 45, txt, o, ["Count the factors of 5.", f"⌊{N}/5⌋ + ⌊{N}/25⌋ + ⌊{N}/125⌋ …", f"= {z}."], "Σ⌊N/5ᵏ⌋.", "Counting only multiples of 5 once.")
    if kind == "count":
        ans = len(divs); txt = f"How many positive divisors does {n} have?"
        o = opts(ans, [ans - 2, ans + 2, ans // 2], num_s)
    else:
        ans = sum(1 for x in divs if x % 2); txt = f"How many odd divisors does {n} have?"
        o = opts(ans, [len(divs), ans + 1, len(divs) - ans], num_s)
    f = {}; m = n; p = 2
    while m > 1:
        while m % p == 0: f[p] = f.get(p, 0) + 1; m //= p
        p += 1
    fs = " × ".join(f"{p}^{e}" for p, e in f.items())
    return item("Number System", d, 50, txt, o, ["Factorise into primes.", f"{n} = {fs}.",
        ("Divisors = product of (exponent + 1)" if kind == "count" else "Ignore the power of 2; multiply (exponent+1) of odd primes") + f" = {ans}."],
        "(a+1)(b+1)(c+1).", "Listing divisors by hand and missing some.")

def ns_unit(r, d):
    a, b = r.choice([2, 3, 7, 8, 13, 17, 27]), r.choice([4, 9, 12, 14, 19])
    m, n = r.choice(range(30, 200)), r.choice(range(30, 200))
    ans = (pow(a, m, 10) * pow(b, n, 10)) % 10 if d else pow(a, m, 10)
    txt = (f"What is the unit digit of {a}^{m} × {b}^{n}?" if d else f"What is the unit digit of {a}^{m}?")
    o = opts(ans, [(ans + 2) % 10, (ans + 4) % 10, (ans + 6) % 10], num_s)
    return item("Number System", d, 40 + 10 * d, txt, o, ["Only the unit digits matter, and they cycle with period 4 (or less).",
        f"{a % 10}^{m}: position {m % 4 or 4} in the cycle → {pow(a, m, 10)}." + (f" {b % 10}^{n}: → {pow(b, n, 10)}." if d else ""),
        f"Unit digit = {ans}."], "Cyclicity of 4: use the exponent mod 4.", "Using the exponent mod 10.")

# ------------------------------------------------------------------ Logarithms
def logs(r, d):
    if d == 0:
        b1, e1 = r.choice([(2, 5), (2, 6), (3, 4), (3, 3), (5, 3), (4, 3)])
        b2, e2 = r.choice([(2, 3), (5, 2), (10, 3), (6, 2)])
        b3, e3 = r.choice([(9, F(1, 2)), (8, F(1, 3)), (16, F(1, 4)), (27, F(1, 3))])
        val = e1 + e2 - e3
        txt = f"Find log{sub(b1)}({b1 ** e1}) + log{sub(b2)}({b2 ** e2}) − log{sub(b3)}({int(round(b3 ** float(e3)))})."
        o = opts(val, [e1 + e2 + e3, e1 + e2, e1 + e2 - 2 * e3], num_s)
        return item("Logarithms", d, 40, txt, o, ["Write each number as a power of its base.", f"= {e1} + {e2} − {frac_s(e3)}.", f"= {num_s(val)}."],
            "log_b(bⁿ) = n.", "Adding the last term.")
    if d == 1:
        n = r.choice([20, 25, 30, 40, 50, 60, 100]); base = r.choice([2, 3])
        lg = {2: F(3010, 10000), 3: F(4771, 10000)}[base]
        digits = math.floor(n * lg) + 1
        assert digits == len(str(base ** n))
        txt = f"Given log 2 = 0.3010 and log 3 = 0.4771, how many digits does {base}^{n} have?"
        o = opts(digits, [digits - 1, digits + 1, digits + 2], num_s)
        return item("Logarithms", d, 50, txt, o, ["Digits = ⌊log N⌋ + 1.", f"log {base}^{n} = {n} × {num_s(lg, 4)} = {num_s(n * lg, 4)}.", f"⌊{num_s(n * lg, 4)}⌋ + 1 = {digits}."],
            "Number of digits = ⌊n log a⌋ + 1.", "Forgetting the +1.")
    k = r.choice([2, 3, 4, 5, 6]); x = k + r.choice([1, 2, 3, 4, 6])
    val = x * (x - k); base = r.choice([2, 3, 6, 10])
    # log_b x + log_b (x - k) = log_b val
    txt = f"Solve: log{sub(base)}(x) + log{sub(base)}(x − {k}) = log{sub(base)}({val})."
    other = -(x - k)  # the extraneous root of x^2 - kx - val = 0 is x = -(x-k)?
    roots = [rt for rt in range(-100, 101) if rt * rt - k * rt - val == 0]
    assert x in roots and len(roots) == 2
    bad = [rt for rt in roots if rt != x][0]
    o = opts(x, [bad, x - k, k + val // x + 1], lambda v: "x = " + str(v))
    o[1] = f"x = {x} or x = {bad}" if f"x = {x} or x = {bad}" not in o else o[1]
    return item("Logarithms", d, 70, txt, o, ["Combine: log a + log b = log ab.", f"x(x − {k}) = {val} → x² − {k}x − {val} = 0 → x = {x} or {bad}.",
        f"Logs need positive arguments, so reject {bad}: x = {x}."], "Combine, solve, then reject roots that make an argument ≤ 0.", f"Keeping x = {bad}.")

def sub(n):
    return "".join("₀₁₂₃₄₅₆₇₈₉"[int(c)] for c in str(n))

# ------------------------------------------------------------------ P&C
def perm_comb(r, d):
    if d == 0:
        w = r.choice(["LETTER", "BANANA", "COFFEE", "SUCCESS", "BALLOON", "PEPPER", "APPLE", "ADDRESS", "KITTEN", "SETTLE", "TOFFEE", "CHEESE", "LITTLE", "MAMMAL", "PARALLEL", "ATTEMPT"])
        brute = len(set(itertools.permutations(w)))
        cnt = math.factorial(len(w))
        for c in set(w): cnt //= math.factorial(w.count(c))
        assert cnt == brute
        txt = f"In how many different ways can the letters of the word {w} be arranged?"
        o = opts(cnt, [math.factorial(len(w)), cnt * 2, cnt // 2], num_s)
        return item("Permutation & Combination", d, 45, txt, o, ["Look for repeated letters.", "Divide n! by the factorial of each repeat count.", f"= {cnt}."],
            "n!/(p!q!…)", "Dividing by only one repeat.")
    if d == 1:
        w = r.choice(["SNAPTEST", "MOBILE", "PRAISE", "DECIMAL", "FORMULA", "ORANGE", "GARDEN", "MANAGER", "OPERATE", "DAUGHTER", "VACATION", "CORPORATE"[:8], "TRIANGLE", "LEADING"])
        vow = [c for c in w if c in "AEIOU"]; con = [c for c in w if c not in "AEIOU"]
        blocks = len(con) + 1
        def arr(letters):
            v = math.factorial(len(letters))
            for c in set(letters): v //= math.factorial(letters.count(c))
            return v
        cnt = arr(con + ["#"]) * arr(vow)
        brute = sum(1 for p in set(itertools.permutations(w)) if (lambda s: s.find("".join(c for c in s if c in "AEIOU")) >= 0 and all(ch in "AEIOU" for ch in s[min(i for i, ch in enumerate(s) if ch in "AEIOU"):max(i for i, ch in enumerate(s) if ch in "AEIOU") + 1]))("".join(p)))
        assert cnt == brute, (w, cnt, brute)
        txt = f"In how many ways can the letters of {w} be arranged so that all the vowels come together?"
        o = opts(cnt, [arr(list(w)), arr(con + ["#"]), cnt * 2], num_s)
        return item("Permutation & Combination", d, 70, txt, o, ["Glue the vowels into one block.", f"{len(con)} consonants + 1 block = {blocks} units; vowels {''.join(vow)} arrange inside.",
            f"{arr(con + ['#'])} × {arr(vow)} = {cnt}."], "Block method: (units)! × (inside)!", "Forgetting to arrange the vowels inside the block.")
    m, w_, k = r.choice([5, 6, 7, 8]), r.choice([3, 4, 5, 6]), r.choice([3, 4, 5])
    kind = r.choice(["atleast", "exactly", "include", "atmost"])
    people = ["M"] * m + ["W"] * w_
    combs = list(itertools.combinations(range(m + w_), k))
    if kind == "atleast":
        ans = math.comb(m + w_, k) - math.comb(m, k); cond = "at least one woman must be included"
        brute = sum(1 for c in combs if any(people[i] == "W" for i in c))
        wrong = [math.comb(m + w_, k), w_ * math.comb(m + w_ - 1, k - 1), math.comb(m + w_, k) - math.comb(w_, k)]
        sol = f"Total C({m + w_},{k}) = {math.comb(m + w_, k)} minus all-men C({m},{k}) = {math.comb(m, k)} → {ans}."
    elif kind == "exactly":
        j2 = r.choice([1, 2]); ans = math.comb(w_, j2) * math.comb(m, k - j2); cond = f"exactly {j2} wom{'a' if j2 == 1 else 'e'}n must be included"
        brute = sum(1 for c in combs if sum(people[i] == "W" for i in c) == j2)
        wrong = [math.comb(w_, j2) + math.comb(m, k - j2), math.comb(m + w_, k), math.comb(w_, j2) * math.comb(m + w_ - j2, k - j2)]
        sol = f"C({w_},{j2}) × C({m},{k - j2}) = {math.comb(w_, j2)} × {math.comb(m, k - j2)} = {ans}."
    elif kind == "include":
        ans = math.comb(m + w_ - 2, k - 1); cond = "one particular man must be included and one particular woman must be left out"
        brute = sum(1 for c in combs if 0 in c and m not in c)
        wrong = [math.comb(m + w_ - 1, k - 1), math.comb(m + w_ - 2, k), math.comb(m + w_, k - 1)]
        sol = f"Fix the man and drop the woman: choose the remaining {k - 1} from {m + w_ - 2} → C({m + w_ - 2},{k - 1}) = {ans}."
    else:
        ans = math.comb(m, k) + w_ * math.comb(m, k - 1); cond = "at most one woman can be included"
        brute = sum(1 for c in combs if sum(people[i] == "W" for i in c) <= 1)
        wrong = [math.comb(m, k), w_ * math.comb(m, k - 1), math.comb(m + w_, k) - math.comb(m, k)]
        sol = f"No woman C({m},{k}) = {math.comb(m, k)} + one woman {w_}×C({m},{k - 1}) = {w_ * math.comb(m, k - 1)} → {ans}."
    assert ans == brute
    txt = f"A committee of {k} is to be formed from {m} men and {w_} women. In how many ways can this be done if {cond}?"
    o = opts(ans, wrong, num_s)
    return item("Permutation & Combination", d, 70, txt, o, ["Split into cases or use the complement.", "'At least' → total − none; 'exactly' → choose each group separately; a fixed person uses up one place.", sol],
        "Cases by group; complement for 'at least'.", "Fixing one person and then choosing freely (counts some committees twice).")

# ------------------------------------------------------------------ Probability
def prob(r, d):
    if d == 0:
        kind = r.choice(["sum", "doublet_or"])
        if kind == "sum":
            s = r.choice([5, 6, 8, 9, 10])
            fav = sum(1 for a in range(1, 7) for b in range(1, 7) if a + b == s)
            txt = f"Two fair dice are thrown. What is the probability that the sum is {s}?"
        else:
            s = r.choice([4, 6, 8, 10])
            fav = sum(1 for a in range(1, 7) for b in range(1, 7) if a == b or a + b == s)
            txt = f"Two fair dice are thrown. What is the probability of getting a doublet or a sum of {s}?"
        p = F(fav, 36)
        o = opts(p, [F(fav + 1, 36), F(fav, 6 * 7), F(fav - 1, 36)], frac_s)
        return item("Probability", d, 45, txt, o, ["36 equally likely ordered outcomes.", "List the favourable ordered pairs (watch the overlap).", f"{fav}/36 = {frac_s(p)}."],
            "Count ordered pairs.", "Counting (a,b) and (b,a) once.")
    R_, B_ = r.choice([3, 4, 5, 6]), r.choice([2, 3, 4, 5]); G_ = r.choice([0, 2, 3]) if d == 2 else 0
    balls = ["R"] * R_ + ["B"] * B_ + ["G"] * G_
    k = 2 if d == 1 else 3
    combs = list(itertools.combinations(range(len(balls)), k))
    if d == 1:
        fav = sum(1 for c in combs if len({balls[i] for i in c}) == 1)
        q = "both balls are of the same colour"
    else:
        fav = sum(1 for c in combs if any(balls[i] == "R" for i in c))
        q = "at least one is red"
    p = F(fav, len(combs))
    desc = f"{R_} red and {B_} blue" + (f" and {G_} green" if G_ else "") + " balls"
    txt = f"A bag has {desc}. {'Two' if k == 2 else 'Three'} balls are drawn at random. What is the probability that {q}?"
    o = opts(p, [1 - p, F(fav, len(balls) ** k), p / 2 if p / 2 != 1 - p else p * F(3, 4)], frac_s)
    sol = (f"Same colour = C({R_},2) + C({B_},2) out of C({len(balls)},2) = {fav}/{len(combs)} = {frac_s(p)}." if d == 1 else
           f"1 − P(no red) = 1 − C({len(balls) - R_},3)/C({len(balls)},3) = {frac_s(p)}.")
    return item("Probability", d, 60 + 10 * d, txt, o, ["Count unordered selections with combinations.", "For 'at least one', use 1 − P(none)." if d == 2 else "Add the all-red and all-blue cases.", sol],
        "nCr counting; complement for 'at least'.", "Giving the complement.")

# ------------------------------------------------------------------ Venn
def venn(r, d):
    if d == 0:
        N = r.choice([100, 120, 150, 200]); a, b, both = r.choice(range(40, 90)), r.choice(range(30, 80)), r.choice(range(10, 30))
        neither = N - (a + b - both)
        if neither < 0: raise Skip
        txt = f"In a class of {N} students, {a} like tea, {b} like coffee and {both} like both. How many like neither?"
        o = opts(neither, [N - a - b if N - a - b >= 0 else neither + both, neither + both, a + b - both], num_s)
        return item("Venn Diagrams", d, 40, txt, o, ["Union = A + B − both.", f"Union = {a} + {b} − {both} = {a + b - both}.", f"Neither = {N} − {a + b - both} = {neither}."],
            "n(A∪B) = n(A)+n(B)−n(A∩B).", "Not subtracting 'both'.")
    while True:
        reg = {k: r.randint(3, 25) for k in ["a", "b", "c", "ab", "bc", "ca", "abc"]}
        none = r.randint(0, 15)
        A = reg["a"] + reg["ab"] + reg["ca"] + reg["abc"]; B = reg["b"] + reg["ab"] + reg["bc"] + reg["abc"]; C = reg["c"] + reg["bc"] + reg["ca"] + reg["abc"]
        AB, BC, CA = reg["ab"] + reg["abc"], reg["bc"] + reg["abc"], reg["ca"] + reg["abc"]
        N = sum(reg.values()) + none
        break
    want = r.choice(["only1", "exactly2"])
    ans = reg["a"] + reg["b"] + reg["c"] if want == "only1" else reg["ab"] + reg["bc"] + reg["ca"]
    txt = (f"In a survey of {N} people, {A} read paper X, {B} read Y and {C} read Z; {AB} read X and Y, {BC} read Y and Z, {CA} read Z and X, "
           f"and {reg['abc']} read all three. How many read " + ("exactly one paper?" if want == "only1" else "exactly two papers?"))
    o = opts(ans, [AB + BC + CA if want == "exactly2" else A + B + C - AB - BC - CA, ans + reg["abc"], N - none - ans], num_s)
    return item("Venn Diagrams", d, 85, txt, o, ["Fill the Venn from the centre outwards.", f"Only two: XY {reg['ab']}, YZ {reg['bc']}, ZX {reg['ca']} (subtract the {reg['abc']} in all three).",
        f"Only one: X {reg['a']}, Y {reg['b']}, Z {reg['c']}. Answer = {ans}."], "Start with 'all three', then pairs, then singles.", "Not subtracting the triple overlap from the pair figures.")

# ------------------------------------------------------------------ DI
def di_table(r, d):
    yrs = [2021, 2022, 2023, 2024, 2025]
    A = [r.choice(range(120, 400, 4))]
    for _ in range(4): A.append(max(60, A[-1] + r.choice(range(-40, 90, 4))))
    B = [r.choice(range(100, 360, 4))]
    for _ in range(4): B.append(max(60, B[-1] + r.choice(range(-30, 80, 4))))
    tbl = "; ".join(f"{y}: A {a}, B {b}" for y, a, b in zip(yrs, A, B))
    if d == 0:
        g = [(F(A[i] - A[i - 1], A[i - 1]), yrs[i]) for i in range(1, 5)]
        best = max(g)
        if sum(1 for x in g if x[0] == best[0]) > 1: raise Skip
        absb = max(range(1, 5), key=lambda i: A[i] - A[i - 1])
        txt = f"Sales (in units) of products A and B — {tbl}. In which year did sales of A grow by the highest percentage over the previous year?"
        others = [str(y) for (_, y) in sorted(g, reverse=True)[1:]]
        o = [str(best[1])] + others
        return item("Data Interpretation", d, 75, txt, o, ["Percentage growth = increase ÷ previous year.", "Compare increase/base ratios, not raw increases.",
            f"Highest: {best[1]} at {pct_s(best[0] * 100)}."], "Look at the fraction increase/base.", f"{yrs[absb]}: the biggest absolute rise.")
    if d == 1:
        tot = [a + b for a, b in zip(A, B)]
        avg = F(sum(B), 5)
        ratio = F(sum(A), sum(B))
        txt = f"Sales (in units) of products A and B — {tbl}. What is the ratio of total sales of A to total sales of B over the five years?"
        o = opts(ratio, [1 / ratio, F(A[-1], B[-1]), F(A[0], B[0])], lambda v: f"{v.numerator} : {v.denominator}")
        return item("Data Interpretation", d, 80, txt, o, ["Add each column first.", f"ΣA = {sum(A)}, ΣB = {sum(B)}.", f"Ratio = {ratio.numerator} : {ratio.denominator}."],
            "Sum then simplify.", "Using a single year's ratio.")
    share = [F(a, a + b) for a, b in zip(A, B)]
    best = max(range(5), key=lambda i: share[i])
    if sorted(share)[-1] == sorted(share)[-2]: raise Skip
    txt = f"Sales (in units) of products A and B — {tbl}. In which year was A's share of the combined sales the highest?"
    o = [str(yrs[best])] + [str(yrs[i]) for i in sorted(range(5), key=lambda i: -share[i]) if i != best][:3]
    big = max(range(5), key=lambda i: A[i])
    return item("Data Interpretation", d, 90, txt, o, ["Share = A/(A+B); equivalently compare A/B.", "Compute A/B for each year (higher A/B ⇒ higher share).",
        f"Highest in {yrs[best]}: {pct_s(share[best] * 100)}."], "Compare A/B instead of A/(A+B).", f"{yrs[big]}: highest A sales but not highest share." if big != best else "Comparing absolute sales.")

QA_GENS = {
    "Percentages": [pct_successive, pct_expenditure, pct_election],
    "Profit & Loss (Faulty Balance)": [pl_faulty, pl_markup, pl_same_sp],
    "Time & Work": [tw_pairs, tw_pipes, tw_efficiency],
    "Time, Speed & Distance": [tsd_trains, tsd_boats, tsd_late_early, tsd_avg],
    "Simple & Compound Interest": [ci_diff, ci_growth],
    "Ratio & Mixtures": [mix_alligation, ratio_income],
    "Quadratic Equations": [quad_roots, quad_k],
    "Mensuration": [mens_solids, mens_triangle],
    "Number System": [ns_remainder, ns_unit],
    "Logarithms": [logs],
    "Permutation & Combination": [perm_comb],
    "Probability": [prob],
    "Venn Diagrams": [venn],
    "Data Interpretation": [di_table],
}
