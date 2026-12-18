"""Builds app/sectionals.json: 15 Quant and 15 LR sectional mocks (20 questions, 22 minutes each).
Mocks 1-5 sit at real SNAP level, 6-10 at upper SNAP level and 11-15 at SNAP's toughest; about a quarter of the questions
in each mock come from the next level up. Usage: python3 build_sectionals.py ../app/sectionals.json"""
import json, random, sys
from collections import Counter
from sect_common import Skip
from sect_qa import QA_GENS
import sect_lr as LR
import sect_lr_text as T

N = 15
QA_SPEC = [("Percentages", 1), ("Profit & Loss (Faulty Balance)", 2), ("Time & Work", 2), ("Time, Speed & Distance", 2), ("Simple & Compound Interest", 1),
           ("Ratio & Mixtures", 1), ("Quadratic Equations", 2), ("Mensuration", 2), ("Number System", 2), ("Logarithms", 1),
           ("Permutation & Combination", 1), ("Probability", 1), ("Venn Diagrams", 1), ("Data Interpretation", 1)]
TIER_NAME = ["Real SNAP level", "Upper SNAP level", "SNAP's toughest level"]
seen_q = set()

def lvl_for(r, tier):
    return min(2, tier + (1 if r.random() < 0.25 else 0))

def draw(gen, seed, lvl, *args):
    for k in range(200):
        r = random.Random(f"{seed}/{k}")
        try:
            it = gen(r, lvl, *args)
        except Skip:
            continue
        key = it["q"]
        if key in seen_q: continue
        seen_q.add(key)
        return it
    raise RuntimeError(f"could not draw {gen.__name__} at {seed}")

def finish(it, qid, sec, pos):
    o = it["o"][:]
    if it["keep"] is None:
        correct, wrong = o[0], o[1:]
        random.Random(qid).shuffle(wrong)
        a = pos
        o = wrong[:a] + [correct] + wrong[a:]
    else:
        a = it["keep"]
    return {"id": qid, "sec": sec, "ch": it["ch"], "diff": it["diff"], "t": int(it["t"]), "q": it["q"], "o": o, "a": a, "h": it["h"], "trick": it["trick"], "trap": it["trap"]}

def qa_mock(m):
    tier = (m - 1) // 5; r = random.Random(f"QA{m}"); out = []
    for ch, cnt in QA_SPEC:
        gens = QA_GENS[ch]
        for j in range(cnt):
            g = gens[(m + j) % len(gens)]
            out.append(draw(g, f"QA{m}-{ch}-{j}", lvl_for(r, tier)))
    return out

CR_S = sorted(T.CR, key=lambda x: x[0]); COA_S = sorted(T.COA, key=lambda x: x[0]); CAE_S = sorted(T.CAE, key=lambda x: x[0]); BR_S = sorted(T.BR, key=lambda x: x[0])
assert len(CR_S) >= 6 * N and len(COA_S) >= 2 * N and len(CAE_S) >= 2 * N and len(BR_S) >= N, (len(CR_S), len(COA_S), len(CAE_S), len(BR_S))

def lr_mock(m):
    tier = (m - 1) // 5; r = random.Random(f"LR{m}"); i = m - 1; out = []
    out += [T.build_cr(x) for x in CR_S[6 * i:6 * i + 6]]
    out += [T.build_coa(x) for x in COA_S[2 * i:2 * i + 2]]
    out += [T.build_cae(x) for x in CAE_S[2 * i:2 * i + 2]]
    wants = r.sample(range(4), 2)
    out += [draw(LR.syllogism, f"LR{m}-syl-{k}", lvl_for(r, tier), wants[k]) for k in range(2)]
    out.append(draw(LR.series, f"LR{m}-ser", lvl_for(r, tier)))
    out.append(draw(LR.letter_series if m % 2 else LR.series, f"LR{m}-ser2", lvl_for(r, tier)))
    out.append(T.build_br(BR_S[i]))
    for g in (LR.analogy, LR.binary, LR.calendar, LR.clocks, LR.direction):
        out.append(draw(g, f"LR{m}-{g.__name__}", lvl_for(r, tier)))
    return out

mocks, errors = [], []
for sec, fn, label in (("QA", qa_mock, "Quant"), ("LR", lr_mock, "LR")):
    for m in range(1, N + 1):
        raw = fn(m)
        mid = f"{sec}-{m:02d}"
        slots = [0, 1, 2, 3] * 5; random.Random("pos" + mid).shuffle(slots)
        qs = [finish(it, f"S-{mid}-{k + 1:02d}", sec, slots[k]) for k, it in enumerate(raw)]
        if len(qs) != 20: errors.append(f"{mid}: {len(qs)} questions")
        for q in qs:
            if len(set(q["o"])) != 4: errors.append(f"{q['id']}: options not distinct {q['o']}")
            if not 0 <= q["a"] < 4: errors.append(f"{q['id']}: bad answer index")
            if len(q["h"]) != 3: errors.append(f"{q['id']}: hints")
        mocks.append({"id": mid, "sec": sec, "n": m, "tier": (m - 1) // 5, "level": TIER_NAME[(m - 1) // 5], "title": f"{label} sectional {m}", "mins": 22, "qs": qs})

allq = [q for mk in mocks for q in mk["qs"]]
ids = [q["id"] for q in allq]
assert len(ids) == len(set(ids)), "duplicate ids"
print("mocks:", len(mocks), "questions:", len(allq), "unique texts:", len({q["q"] for q in allq}))
for sec in ("QA", "LR"):
    qs = [q for q in allq if q["sec"] == sec]
    print(sec, "answer positions:", dict(sorted(Counter(q["a"] for q in qs).items())), "| hard share by tier:",
          [round(sum(q["diff"] == "H" for mk in mocks if mk["sec"] == sec and mk["tier"] == t for q in mk["qs"]) / 100, 2) for t in range(3)],
          "| avg target time per mock (min):", round(sum(q["t"] for q in qs) / N / 60, 1))
if errors:
    print("ERRORS:\n" + "\n".join(errors)); sys.exit(1)
json.dump(mocks, open(sys.argv[1], "w"), ensure_ascii=False, separators=(",", ":"))
print("OK written", sys.argv[1])
