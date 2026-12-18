# SNAP 26 Sprint

A mock-test app for the SNAP 2026 MBA entrance exam (60 questions, 60 minutes, +1 / −0.25), built to reach the 95th percentile in a 9-day sprint. It runs as a claude.ai artifact; outside claude.ai it still works and saves progress in the browser.

## What it does

- **Full mocks** with a SNAP-style exam screen: 60:00 countdown that auto-submits, section tabs, question palette, mark for review, keyboard shortcuts (1–4, N, P, M, C).
- **Daily difficulty ladder:** each day's full mocks climb Medium → Hard → Harder → Hardest. A starter bank of 120 hand-checked questions covers the first mocks; later mocks are written by Claude and double-checked by a second, blind Claude solve (only inside claude.ai).
- **Quant & LR sectionals:** 15 Quant + 15 LR fixed papers, 20 questions in 22 minutes each. Papers 1–5 are real SNAP level, 6–10 upper SNAP, 11–15 SNAP's toughest. Every computed answer is checked by script.
- **Chapter tests** in practice mode with 3-step hints (nudge, method, solution), plus tips, formulas and video links for every chapter.
- **Results and review:** net score, per-section time, time sinks, marks lost by chapter, and for each question the solution, fastest trick and trap.
- **Mistake notebook** with spaced retries (next day, then 3 days later), exportable as CSV.
- **Two people, separate progress:** each person has their own profile; a shared scoreboard shows only names and net scores, with head-to-head results on identical papers.

## Files

| Path | What it is |
|---|---|
| `app/index.html` | Page shell and styles |
| `app/app.js` | The whole app (exam engine, views, storage, AI generation) |
| `app/bank.json` | Starter bank: 120 questions with hints, tricks and traps |
| `app/library.json` | Chapter tips, formulas and video links |
| `app/sectionals.json` | The 30 Quant & LR sectional papers (600 questions) |
| `tools/` | Python scripts that generate and check the question files |
| `harness.html` | Local test page that fakes the claude.ai runtime (storage, user, AI) |
| `SNAP_APP_BUILD_PROMPT.md` | The original build specification |

## Run it locally

```bash
python3 -m http.server 8731
```

Then open `http://localhost:8731/harness.html` (fake claude.ai runtime) or `http://localhost:8731/app/` (plain browser, progress saved in localStorage). The harness takes URL parameters: `?u=<user id>` picks a fake account, `w=0` makes it view-only, `ai=0` turns off the fake AI.

## Rebuild the questions

```bash
cd tools
python3 build_bank.py ../app/bank.json
python3 build_library.py ../app/library.json
python3 build_sectionals.py ../app/sectionals.json
```

`build_sectionals.py` is deterministic (seeded), recomputes every Quant answer with exact fractions, checks syllogisms by enumerating all Venn models, rejects duplicate questions, balances answer positions across A–D, and fails if any paper is not exactly 20 valid questions.

## On claude.ai

The app uses the artifact runtime's `db`, `user`, `sample` and `downloads` capabilities when present. Private data lives under `data/users/<uid>/…`; the shared mock pool and scoreboard live under `pool/`, `poolq/` and `board/`.
