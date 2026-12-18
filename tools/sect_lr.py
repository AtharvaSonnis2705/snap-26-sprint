"""Computed LR generators for the sectional mocks. Each answer is found by brute force
(all Venn models, all truth assignments, real calendar dates, vector sums) rather than by a formula alone."""
import itertools, math, datetime
from fractions import Fraction as F
from sect_common import Skip, num_s, nice, opts, item

FIXED_IO = ["Only I follows", "Only II follows", "Both I and II follow", "Neither I nor II follows"]

# ------------------------------------------------------------------ Syllogism (model checking)
NOUNS = [["pens", "books", "bags", "files", "boxes"], ["doctors", "singers", "dancers", "teachers", "writers"],
         ["roses", "flowers", "plants", "trees", "shrubs"], ["cars", "buses", "trucks", "vans", "bikes"],
         ["cups", "plates", "bowls", "spoons", "jars"], ["cats", "dogs", "rats", "cows", "goats"],
         ["chairs", "tables", "desks", "beds", "sofas"], ["rivers", "lakes", "ponds", "seas", "wells"],
         ["laptops", "phones", "tablets", "screens", "cables"], ["apples", "mangoes", "grapes", "melons", "lemons"]]
KINDS = ["all", "some", "no", "somenot"]

def holds(model, k, a, b):
    if k == "all": return all(b in reg for reg in model if a in reg)
    if k == "no": return not any(a in reg and b in reg for reg in model)
    if k == "some": return any(a in reg and b in reg for reg in model)
    return any(a in reg and b not in reg for reg in model)

def models(n):
    regs = [frozenset(i for i in range(n) if m >> i & 1) for m in range(1, 2 ** n)]
    for mask in range(1, 2 ** len(regs)):
        mod = [regs[i] for i in range(len(regs)) if mask >> i & 1]
        if all(any(t in reg for reg in mod) for t in range(n)):  # every term non-empty
            yield mod

_MODELS = {3: list(models(3)), 4: list(models(4))}

def sent(k, a, b, W):
    return {"all": f"All {W[a]} are {W[b]}", "some": f"Some {W[a]} are {W[b]}", "no": f"No {W[a]} is a {W[b][:-1]}" if not W[b].endswith('es') else f"No {W[a][:-1]} is a {W[b][:-1]}",
            "somenot": f"Some {W[a]} are not {W[b]}"}[k]

def stmt(k, a, b, W):
    if k == "no": return f"No {W[a]} are {W[b]}"
    return sent(k, a, b, W)

def follows(premises, concl, n):
    ok = [m for m in _MODELS[n] if all(holds(m, k, a, b) for k, a, b in premises)]
    if not ok: return None
    return all(holds(m, *concl) for m in ok)

COMPL = {("all", "somenot"), ("somenot", "all"), ("some", "no"), ("no", "some")}

def syllogism(r, d, want):
    n = 3 if d == 0 else 4
    W = r.choice(NOUNS)[:]; r.shuffle(W); W = W[:n]
    for _ in range(400):
        kinds = [r.choice(["all", "all", "some", "no"] if d < 2 else ["all", "some", "no", "somenot"]) for _ in range(n - 1)]
        prem = []
        for i, k in enumerate(kinds):
            a, b = (i, i + 1) if r.random() < 0.75 else (i + 1, i)
            prem.append((k, a, b))
        c1 = (r.choice(KINDS), *r.sample(range(n), 2))
        c2 = (r.choice(KINDS), *r.sample(range(n), 2))
        if c1 == c2 or c1 in prem or c2 in prem: continue
        f1, f2 = follows(prem, c1, n), follows(prem, c2, n)
        if f1 is None: continue
        if {c1[1], c1[2]} == {c2[1], c2[2]} and (c1[0], c2[0]) in COMPL and not f1 and not f2: continue  # either-or case: skip
        ans = 2 if f1 and f2 else 0 if f1 else 1 if f2 else 3
        if ans != want: continue
        s_txt = " ".join(f"{stmt(k, a, b, W)}." for k, a, b in prem)
        q = f"Statements: {s_txt}\nConclusions:\nI. {stmt(*c1, W)}.\nII. {stmt(*c2, W)}.\nWhich conclusion(s) follow?"
        NEG = {"all": "somenot", "somenot": "all", "some": "no", "no": "some"}
        def why(f, c):
            if f: return f"{'I' if c is c1 else 'II'} is definite"
            if follows(prem, (NEG[c[0]], c[1], c[2]), n): return f"{'I' if c is c1 else 'II'} is definitely false"
            return f"{'I' if c is c1 else 'II'} is only possible, not certain"
        return item("Syllogism", d, 50 + 15 * d, q, FIXED_IO[:],
            ["Draw the smallest Venn diagram that satisfies every statement.", "A conclusion follows only if it is true in EVERY possible diagram; try to break it.",
             f"{why(f1, c1)}; {why(f2, c2)}. Answer: {FIXED_IO[ans]}."],
            "All+All→All; All+Some→no conclusion; Some+All→Some; All+No→No; Some+No→Some-not.", "Accepting a conclusion that is merely possible.", keep=ans)
    raise Skip

# ------------------------------------------------------------------ Series
def series(r, d):
    kind = r.choice(["mulc", "diff2", "sq"] if d == 0 else ["alt", "sqdiff", "nn1", "mulinc"] if d == 1 else ["inter", "wrong", "mulinc", "fib"])
    if kind == "mulc":
        k, c, a = r.choice([2, 3]), r.choice([-2, -1, 1, 2, 3]), r.choice([2, 3, 4, 5])
        s = [a]
        for _ in range(6): s.append(s[-1] * k + c)
        rule = f"each term × {k} {'+' if c > 0 else '−'} {abs(c)}"
    elif kind == "diff2":
        a, d1, dd = r.choice(range(2, 20)), r.choice(range(2, 8)), r.choice(range(2, 6))
        s = [a]
        for i in range(6): s.append(s[-1] + d1 + i * dd)
        rule = f"differences rise by {dd}: {d1}, {d1 + dd}, {d1 + 2 * dd}, …"
    elif kind == "sq":
        st, c = r.choice(range(2, 7)), r.choice([-1, 1, 2, -2])
        s = [(st + i) ** 2 + c for i in range(7)]
        rule = f"n² {'+' if c > 0 else '−'} {abs(c)} for n = {st}, {st + 1}, …"
    elif kind == "alt":
        a, m, c = r.choice(range(2, 9)), r.choice([2, 3]), r.choice([3, 4, 5, 6])
        s = [a]
        for i in range(6): s.append(s[-1] * m if i % 2 == 0 else s[-1] + c)
        rule = f"alternately × {m} and + {c}"
    elif kind == "sqdiff":
        a, st = r.choice(range(3, 30)), r.choice([1, 2, 3])
        s = [a]
        for i in range(6): s.append(s[-1] + (st + i) ** 2)
        rule = f"differences are squares {st}², {st + 1}², {st + 2}², …"
    elif kind == "nn1":
        st = r.choice(range(2, 7)); c = r.choice([0, 1, -1])
        s = [(st + i) * (st + i + 1) + c for i in range(7)]
        rule = f"n(n+1){'' if c == 0 else (' + 1' if c > 0 else ' − 1')}"
    elif kind == "mulinc":
        a = r.choice([1, 2, 3]); s = [a]
        for i in range(6): s.append(s[-1] * (i + 1) + (i + 1))
        rule = "× 1 + 1, × 2 + 2, × 3 + 3, …"
    elif kind == "fib":
        a, b = r.choice(range(1, 6)), r.choice(range(2, 9)); s = [a, b]
        for _ in range(5): s.append(s[-1] + s[-2])
        rule = "each term = sum of the previous two"
    elif kind in ("inter", "wrong"):
        if kind == "inter":
            a, b, da, mb = r.choice(range(2, 10)), r.choice(range(20, 40)), r.choice([3, 4, 5, 7]), r.choice([-2, -3, -4])
            s = []
            for i in range(4): s += [a + i * da, b + i * mb]
            s = s[:7]
            rule = f"two series interleaved: {a}, {a + da}, … (+{da}) and {b}, {b + mb}, … ({mb})"
        else:
            k, c, a = r.choice([2, 3]), r.choice([1, 2, -1]), r.choice([2, 3, 5])
            s = [a]
            for _ in range(6): s.append(s[-1] * k + c)
            pos = r.choice(range(2, 6)); bad = s[pos] + r.choice([-4, -2, 2, 4, 6])
            shown = s[:pos] + [bad] + s[pos + 1:]
            rule = f"each term × {k} {'+' if c > 0 else '−'} {abs(c)}"
            wrongs = [x for x in shown if x != bad]
            o = [str(bad)] + [str(x) for x in r.sample(wrongs[1:], 3)]
            return item("Series", d, 70, f"Find the wrong term in the series: {', '.join(map(str, shown))}", o,
                ["Find the rule from the first few terms.", f"Rule: {rule}.", f"It should be {s[pos]}, not {bad}."], "Test the rule term by term from the start.", "Picking a term that only looks odd.")
    ans = s[6]; shown = s[:6]
    o = opts(ans, [ans + 2, ans - 2, ans + (s[5] - s[4])], num_s)
    return item("Series", d, 40 + 15 * d, f"What comes next in the series: {', '.join(map(str, shown))}, ?", o,
        ["Look at the differences first, then ratios.", f"Rule: {rule}.", f"Next term = {ans}."], "Differences → ratios → squares/cubes → alternating.", "Continuing the wrong pattern.")

def letter_series(r, d):
    A = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    if d == 0:
        st, g0 = r.choice(range(0, 6)), r.choice([1, 2])
        pos = [st]
        for i in range(5): pos.append(pos[-1] + g0 + i)
        if pos[-1] > 25: raise Skip
        s = [A[p] for p in pos]
        ans = s[-1]; shown = s[:-1]
        alts = [A[min(25, pos[-1] + 1)], A[pos[-1] - 1], A[min(25, pos[-1] + 2)]]
        o = [ans] + [x for x in dict.fromkeys(alts) if x != ans][:3]
        if len(o) < 4: raise Skip
        return item("Series", d, 40, f"What comes next: {', '.join(shown)}, ?", o, ["Convert the letters to positions (A = 1).", f"Gaps: {', '.join(str(pos[i + 1] - pos[i]) for i in range(4))} — rising by 1.",
            f"Next gap {pos[-1] - pos[-2]} → {ans}."], "EJOTY: E5 J10 O15 T20 Y25.", "Using a constant gap.")
    a, z, ga, gz = r.choice(range(0, 4)), 25 - r.choice(range(0, 3)), r.choice([1, 2]), r.choice([1, 2, 3])
    pairs = []
    for i in range(5):
        p, q = a + i * ga + (i * (i - 1) // 2 if d == 2 else 0), z - i * gz
        if not (0 <= p <= 25 and 0 <= q <= 25): raise Skip
        pairs.append(A[p] + A[q])
    ans = pairs[-1]; shown = pairs[:-1]
    o = opts_str(ans, [ans[0] + A[max(0, A.index(ans[1]) - 1)], A[min(25, A.index(ans[0]) + 1)] + ans[1], ans[::-1]])
    return item("Series", d, 50 + 10 * d, f"What comes next: {', '.join(shown)}, ?", o, ["Treat the first and second letters as two separate series.",
        f"First letters: {', '.join(p[0] for p in pairs[:4])}; second letters: {', '.join(p[1] for p in pairs[:4])}.", f"Next pair = {ans}."], "Split into two series; use positions.", "Moving one of the letters by the wrong step.")

def opts_str(c, wrongs):
    o = [c]
    for w in wrongs:
        if w not in o: o.append(w)
    if len(o) < 4: raise Skip
    return o[:4]

# ------------------------------------------------------------------ Analogy
def analogy(r, d):
    fs = [("n² + 1", lambda n: n * n + 1), ("n³ − n", lambda n: n ** 3 - n), ("n(n + 1)", lambda n: n * (n + 1)), ("n² − 1", lambda n: n * n - 1),
          ("2n² + 1", lambda n: 2 * n * n + 1), ("n³ + 1", lambda n: n ** 3 + 1)]
    name, f = r.choice(fs[:4] if d == 0 else fs)
    a, b = r.sample(range(3, 13), 2)
    ans = f(b)
    o = opts(ans, [b * b, ans + b, ans - 1 if ans - 1 != f(b) else ans + 2], num_s)
    if d == 2:
        x, y = r.sample(range(3, 10), 2)
        q = f"Choose the number that relates to {b} in the same way: {a} : {f(a)} :: {x} : {f(x)} :: {b} : ?"
    else:
        q = f"{a} : {f(a)} :: {b} : ?"
    return item("Analogy", d, 35 + 10 * d, q, o, ["Find a rule that turns the first number into the second.", f"Test squares and cubes near {f(a)}: the rule is {name}.",
        f"For {b}: {ans}."], "Check n², n³ with ±1 or ±n first.", "A rule that fits only by coincidence; test it on every pair.")

# ------------------------------------------------------------------ Binary logic (truth-tellers / liars)
def binary(r, d):
    P = ["A", "B", "C"] if d < 2 else ["A", "B", "C", "D"]
    n = len(P)
    def mk(i):
        t = r.choice(["liar", "same", "exactly", "atleast", "diff"])
        j, k = r.sample([x for x in range(n) if x != i], 2) if n > 2 else (None, None)
        if t == "liar": return (f"{P[j]} is a liar.", lambda s, j=j: not s[j])
        if t == "same": return (f"{P[j]} and {P[k]} are of the same type.", lambda s, j=j, k=k: s[j] == s[k])
        if t == "diff": return (f"I and {P[j]} are of different types.", lambda s, i=i, j=j: s[i] != s[j])
        m = r.choice(range(1, n))
        if t == "exactly": return (f"Exactly {m} of us {'is a truth-teller' if m == 1 else 'are truth-tellers'}.", lambda s, m=m: sum(s) == m)
        return (f"At least {m} of us {'is a liar' if m == 1 else 'are liars'}.", lambda s, m=m: n - sum(s) >= m)
    for _ in range(500):
        st = [mk(i) for i in range(n)]
        sols = [s for s in itertools.product([True, False], repeat=n) if all(st[i][1](s) == s[i] for i in range(n))]
        if len(sols) != 1: continue
        sol = sols[0]
        def name(s):
            tt = [P[i] for i in range(n) if s[i]]
            return "None of them" if not tt else "All of them" if len(tt) == n else ("Only " + tt[0] if len(tt) == 1 else " and ".join([", ".join(tt[:-1]), tt[-1]]))
        others = [name(s) for s in itertools.product([True, False], repeat=n) if s != sol]
        r.shuffle(others)
        o = [name(sol)] + others[:3]
        q = (f"On an island every person is either a truth-teller (always tells the truth) or a liar (always lies). " +
             " ".join(f"{P[i]} says: \"{st[i][0]}\"" for i in range(n)) + " Who is/are the truth-teller(s)?")
        return item("Binary Logic", d, 80 + 20 * d, q, o, ["Assume one person is a truth-teller and follow the consequences.",
            "Each statement must be TRUE if its speaker is a truth-teller and FALSE if a liar; reject any assumption that contradicts itself.",
            f"The only consistent case: {name(sol)} {'tell' if sum(sol) != 1 else 'tells'} the truth."], "Test the options instead of building from scratch.", "Stopping after one consistent-looking step without checking every statement.")
    raise Skip

# ------------------------------------------------------------------ Calendar
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
def calendar(r, d):
    if d == 0:
        a = datetime.date(r.choice(range(2015, 2027)), r.choice(range(1, 13)), r.choice(range(1, 29)))
        b = a + datetime.timedelta(days=r.choice(range(60, 400)))
        if b.year > 2030: raise Skip
        ans = DAYS[b.weekday()]
        o = [ans] + [DAYS[(b.weekday() + k) % 7] for k in (1, -1, 2)]
        q = f"If {a.day} {a:%B} {a.year} was a {DAYS[a.weekday()]}, what day of the week was {b.day} {b:%B} {b.year}?"
        return item("Calendar", d, 60, q, o, ["Count the days between the two dates, then take the remainder mod 7.", f"Days from the first date to the second = {(b - a).days}.",
            f"{(b - a).days} mod 7 = {(b - a).days % 7} odd days → {ans}."], "Odd days: 31-day month = 3, 30-day = 2, Feb = 0 or 1.", "Counting the start date itself as a day.")
    if d == 1:
        dt = datetime.date(r.choice(range(1801, 2000)), r.choice(range(1, 13)), r.choice(range(1, 29)))
        ans = DAYS[dt.weekday()]
        o = [ans] + [DAYS[(dt.weekday() + k) % 7] for k in (1, -1, 3)]
        return item("Calendar", d, 75, f"What day of the week was {dt.day} {dt:%B} {dt.year}?", o, ["Use odd days: centuries, then the remaining years, then the months.",
            "1600/2000 → 0 odd days, 1700 → 5, 1800 → 3, 1900 → 1. Each normal year adds 1, each leap year 2.", f"Total odd days mod 7 → {ans} (0 = Sunday, 1 = Monday, …)."],
            "Odd-day method by blocks.", "Forgetting the leap day.")
    y = r.choice(range(2001, 2030))
    def sig(year): return (datetime.date(year, 1, 1).weekday(), year % 4 == 0 and (year % 100 != 0 or year % 400 == 0))
    nxt = next(z for z in range(y + 1, y + 40) if sig(z) == sig(y))
    near = sorted({nxt + 1, nxt - 1, y + 6 if y + 6 != nxt else y + 7, y + 11 if y + 11 != nxt else y + 12, y + 28 if y + 28 != nxt else y + 5} - {nxt})
    o = [str(nxt)] + [str(z) for z in near[:3]]
    return item("Calendar", d, 80, f"Which is the next year after {y} that will have exactly the same calendar as {y}?", o, ["Same calendar = same starting day AND same leap status.",
        "Add odd days year by year (1 for a normal year, 2 for a leap year) until the total is a multiple of 7.", f"First match: {nxt}."],
        "Non-leap years usually repeat after 6 or 11 years; leap years after 28.", "Ignoring the leap-year condition.")

# ------------------------------------------------------------------ Clocks
def clocks(r, d):
    if d == 0:
        h, m = r.choice(range(1, 12)), r.choice(range(5, 60, 5))
        ang = abs(F(30 * h) - F(11, 2) * m); ang = min(ang, 360 - ang)
        # simulate: hour hand moves 0.5°/min, minute 6°/min
        hh = (h % 12) * 30 + F(m, 2); mm = 6 * m; sim = abs(hh - mm); sim = min(sim, 360 - sim)
        assert sim == ang
        o = opts(ang, [abs(30 * h - 6 * m) % 360, ang + 5, 360 - ang if 360 - ang != ang else ang + 10], lambda v: nice(v) + "°")
        return item("Clocks", d, 45, f"What is the angle between the hour and minute hands at {h}:{m:02d}?", o, ["The hour hand also moves: ½° per minute.",
            "θ = |30H − 5.5M|.", f"|{30 * h} − {num_s(F(11, 2) * m)}| = {nice(ang)}°."], "θ = |30H − 11M/2|.", "Ignoring the hour hand's movement.")
    if d == 1:
        h = r.choice(range(1, 12)); kind = r.choice(["together", "opposite", "right"])
        th = {"together": 0, "opposite": 180, "right": 90}[kind]
        cands = sorted(x for x in (F(2, 11) * (30 * h + th), F(2, 11) * (30 * h - th)) if 0 <= x < 60)
        if kind == "together": cands = [F(2, 11) * 30 * h]
        if not cands: raise Skip
        t = cands[0]
        hh = 30 * h + t / 2; mm = 6 * t; diff = (mm - hh) % 360
        assert min(diff, 360 - diff) == th
        word = {"together": "coincide", "opposite": "point in opposite directions", "right": "be at right angles (for the first time)"}[kind]
        fm = lambda v: f"{nice(v)} min past {h}"
        o = opts(t, [F(5 * h * 12, 11) if kind != 'together' else 5 * h, 5 * h + F(th, 6), t + F(5, 11)], fm)
        return item("Clocks", d, 70, f"At what time between {h} and {h + 1} o'clock will the hands of a clock {word}?", o, ["The minute hand gains 5.5° per minute on the hour hand.",
            f"At {h}:00 the gap is {30 * h}°; it must become {th}°.", f"Minutes = (gap change) × 2/11 = {nice(t)} minutes past {h}."], "M = (2/11)(30H ± θ).", "Forgetting that the hour hand moves too.")
    g = r.choice([60, 62, 63, 64, 66, 67])
    true_int = F(720, 11)
    per_day = (true_int - g) / g * 1440
    kind = "gains" if per_day > 0 else "loses"
    o = opts(abs(per_day), [abs(true_int - g) * 24, abs(per_day) / 2, abs(per_day) + 1], lambda v: nice(v) + " min")
    o = [f"{kind.capitalize()} {x}" if i == 0 else (f"{('Loses' if kind == 'gains' else 'Gains')} {o[0]}" if i == 1 else f"{kind.capitalize()} {x}") for i, x in enumerate(o)]
    if len(set(o)) < 4: raise Skip
    return item("Clocks", d, 90, f"The hands of a clock coincide every {g} minutes of true time. How much does the clock gain or lose per day?", o,
        ["In a correct clock the hands coincide every 65 5/11 minutes.", f"Here they coincide every {g} min, so in {g} true minutes the clock runs 65 5/11 minutes.",
         f"Per day: (65 5/11 − {g})/{g} × 1440 = {nice(abs(per_day))} min → it {kind}."], "Correct interval is 720/11 min.", "Getting the direction (gain vs lose) backwards.")

# ------------------------------------------------------------------ Direction sense
DIRS = [(0, 1, "North"), (1, 0, "East"), (0, -1, "South"), (-1, 0, "West")]
def compass(dx, dy):
    if dx == 0 and dy == 0: return "At the start"
    ns = "North" if dy > 0 else "South" if dy < 0 else ""
    ew = "East" if dx > 0 else "West" if dx < 0 else ""
    return ns + ("-" if ns and ew else "") + ew

def direction(r, d):
    names = ["Ravi", "Meera", "Arjun", "Sana", "Kabir", "Isha"]
    who = r.choice(names)
    for _ in range(400):
        dirn = r.choice(range(4)); x = y = 0
        steps = 3 + d
        parts = []
        for i in range(steps):
            L = r.choice([3, 4, 5, 6, 8, 10, 12, 15, 20])
            if i == 0: parts.append(f"walks {L} m {DIRS[dirn][2]}")
            else:
                turn = r.choice(["left", "right"]); dirn = (dirn + (1 if turn == "right" else -1)) % 4
                parts.append(f"turns {turn} and walks {L} m")
            x += DIRS[dirn][0] * L; y += DIRS[dirn][1] * L
        dist2 = x * x + y * y; dist = math.isqrt(dist2)
        if dist * dist == dist2 and dist > 0: break
    else:
        raise Skip
    ans = f"{dist} m, {compass(x, y)}"
    alts = [f"{abs(x) + abs(y)} m, {compass(x, y)}", f"{dist} m, {compass(-x, -y)}", f"{dist} m, {compass(y, x) if compass(y, x) != compass(x, y) else compass(-y, x)}"]
    o = opts_str(ans, alts)
    q = f"{who} starts from home, " + ", ".join(parts) + ". How far and in which direction is " + who + " from home?"
    return item("Direction Sense", d, 55 + 15 * d, q, o, ["Track the facing direction after every turn (right = clockwise).",
        "Add the East–West and North–South movements separately.", f"Net {abs(x)} m {'East' if x >= 0 else 'West'}, {abs(y)} m {'North' if y >= 0 else 'South'} → {ans}."],
        "Net displacement, then Pythagoras.", "Adding all the distances walked.")
