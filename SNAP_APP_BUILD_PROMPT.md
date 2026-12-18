# Build prompt: "SNAP 26 Sprint" mock-test app

Copy everything below the line into Claude (or any capable coding agent) to rebuild or extend the app.

---

You are a senior front-end engineer and a SNAP exam coach with 20 years of experience. Build **"SNAP 26 Sprint"**, a mock-test web app for one student who is targeting the **95th percentile in SNAP 2026 Test 3 on Saturday 26 Dec 2026**. The student will take about 4 timed mocks a day for 9 days, so speed, reliability and good analysis matter more than polish.

## 1. Platform
- Ship it as a claude.ai artifact published from files: `index.html`, `app.js`, `bank.json` and `library.json`. Use vanilla JS with no build step and no framework.
- Declare these capabilities:
  - `sample`: Claude generates questions, hints and explanations.
  - `db` + `user`: private per-user storage under `data/users/{id}/…`.
  - `downloads`: CSV export.
  - `ui` with `{claims:"all"}`.
- Every capability may resolve to `null`. The app must still work fully offline from `bank.json`, with results then kept in localStorage.
- Treat all Claude or db text as text. Use `textContent`, or escape it before building HTML.

## 2. Exam facts (from SNAP 2026 Test 1, 13 Dec 2026)
- 60 questions in 60 minutes. Each question has 4 options. +1 for a right answer, −0.25 for a wrong one, 0 for a blank. Sections can be attempted in any order, with no section time limits.
- **General English, 10 questions.**
  - Mostly fill-in-the-blank: parts of speech (6), idioms (1), contextual vocabulary (1), figures of speech (1), passive voice (1).
  - Mix in occasional para-jumble, synonym/antonym and error-spotting questions (older SNAP papers had these).
- **Analytical & Logical Reasoning, 20 questions.**
  - Critical reasoning (8): assumption, strengthen, weaken, inference, conclusion.
  - Course of action (2), cause & effect (2), syllogism (2), number/letter series (2), blood relations (2), analogy (1), binary logic / truth-teller (1), calendar (1), clocks (1), miscellaneous (2: direction, coding-decoding, ranking).
- **Quant, DI & DS, 20 questions.**
  - Arithmetic (9): percentages, profit and loss with faulty balances, time & work, time-speed-distance, SI/CI, ratio and mixtures.
  - Modern maths (4): logs, P&C, probability, Venn diagrams.
  - Algebra (2): quadratics. Mensuration (2). Number system (2): remainders, HCF/LCM. DI (1, a small table). DS (0–1).
- **Ethics, Morality & Values, 10 questions.** Choice of action (9) and conflict of interest (1). Scenarios cover bribes vs lawful fees, gifts, copyright, confidentiality, academic integrity, harassment and honesty (for example, being handed extra change).
  - Best answers are lawful, honest, transparent, done through proper channels, considerate of stakeholders and proportionate (not extreme).
- Benchmarks:
  - About 45 net is roughly the 95th percentile (CareerLauncher estimate).
  - Estimate bands: 49.5 → 99, 48.25 → 98, 47 → 97, 45 → 95, 36 → 75.
  - Test 1 good attempts were about 48–50.

## 3. Question schema (bank.json and generator output)
```json
{"id":"qa-ttw-001","sec":"QA","ch":"Time & Work","diff":"E|M|H","t":60,
 "q":"stem text","o":["A","B","C","D"],"a":2,
 "h":["nudge: what to notice","method: the shortcut to apply","worked solution, short steps"],
 "trick":"one-line fastest method","trap":"the wrong option most people pick and why"}
```
- `sec` is one of GE, LR, QA or EMV.
- `t` is the target number of seconds.
- `a` is the index of the correct option, from 0 to 3.

## 4. Screens
1. **Today (home).**
   - Days left to 26 Dec, the 9-day plan (section 8) with today's slots as checkboxes, and a "Start next mock" button.
   - A score-trend line chart (inline SVG) with a dashed target line at 45.
   - The 5 weakest chapters, ranked by (wrong + 0.5 × slow) / attempted.
   - Readiness for the next AI mock (ready, generating, or bank only).
2. **Full mock (exam mode).**
   - Header: a 60:00 countdown that turns red under 5:00 and auto-submits at 0.
   - Section tabs show answered counts. A palette shows the state of each question: not visited, not answered, answered, marked, or answered and marked.
   - Buttons: Save & Next, Mark for Review & Next, Clear, Prev. Keyboard: 1–4 choose, N next, P prev, M mark, C clear.
   - A per-question stopwatch is recorded (time adds up across visits) but not shown.
   - There are no hints and no pause. A `beforeunload` warning protects the mock, and state is autosaved every 5 s so a reload resumes the mock.
   - The submit dialog shows counts by section.
3. **Chapter mock (practice mode).**
   - Choose a chapter (or "Retry queue") and 10, 15 or 20 questions. Shows a per-question target-time bar.
   - Hints come in 3 tiers, unlocked one at a time: Nudge, then Method, then Solution. Each reveal is logged, and the question is flagged as "assisted".
   - "Check" gives immediate feedback.
4. **Results.**
   - Net score, correct, wrong, skipped and accuracy, per section and overall, plus a percentile band (labelled as an estimate).
   - Time per section against the plan.
   - **Time sinks:** questions over 90 s. **Lost marks:** chapters with wrong answers, ordered by marks lost.
   - The order in which sections were visited.
5. **Review.** Every question with the chosen and correct option, all 3 hint tiers, the trick, the trap, and time taken against target.
   - "Ask Claude" opens a short chat about the question. Use `sample` with the question JSON plus the student's answer as context. Explanations stay brief and exam-focused.
6. **Mistake notebook.**
   - Every wrong question, and every right one that took more than 1.5 × target time, is saved with a due date: +1 day, then +3 days, then mastered.
   - The "Retry queue" chapter mock pulls the questions that are due.
   - CSV export through `downloads`.
7. **Library.** One card per chapter (from library.json) with:
   - tips and tricks (4–6 bullets) and formulas
   - video links (curated playlists plus a YouTube search link for "SNAP <chapter> tricks")
   - a "15-question test" button
   - the student's accuracy and average time on that chapter
8. **Strategy.**
   - Section order: EMV 6, GE 7, LR 22, QA 22, buffer 3.
   - Skip after 90 s. Guess once one option has been eliminated: a blind guess is worth +0.06 on average, and +0.17 after eliminating one option.
   - A last-day formula flash list and an exam-day checklist.

## 5. AI mock generation (hybrid engine)
- **Starting a full mock:** if an unused AI mock is ready in the db, use it. Otherwise assemble one from bank questions not yet seen, and start generating the next AI mock in the background.
- **Generator:** make 4 parallel `sample.json` calls, one per section. Each prompt gives:
  - the exact chapter counts from section 2 (weak chapters get +1–2 questions, balanced by removing questions from the strongest chapters)
  - a difficulty mix of 40% easy, 45% medium, 15% hard
  - 2 example questions from the bank in the schema
  - the rules: the answer must be unambiguous; options must be distinct and plausible; numbers should be clean; no "None of these"; and the trap is the most common wrong option.
  - Ask for JSON only.
- **Verifier** (QA and LR only): a second `sample.json` call with `modelTier:"complex"` gets only the stems and options and returns `{id, answer, confidence}` for each. Drop any question where the answer differs from the key or confidence is low, then top up from the bank for that chapter.
  - Also reject malformed items: not 4 options, duplicate options, `a` outside 0–3, or missing hints.
- Save the finished mock to `data/users/{id}/mocks/{mockId}` with `status:"ready"`. Keep 1 mock prefetched.
- **Errors:** on `rate_limited`, back off and show "AI busy — using bank". On `not_granted`, hide the AI features. Never retry in a loop.

## 6. Storage
- `data/users/{id}/attempts/{attemptId}` holds the type (full or chapter), mockId, startedAt, finishedAt, the answers array `[{qid, choice, timeSec, visits, hints, marked}]`, the score summary, and the section order.
- `data/users/{id}/mistakes/{qid}` holds the question JSON, wrong count, due date and stage.
- `data/users/{id}/plan/{yyyy-mm-dd}` holds the slots that are done.
- In-progress mock state goes to localStorage (resume after reload).

## 7. UI
- Exam-like, calm and high-contrast, so it is readable for 9 hours a day. The ground is white or near-black, with one accent colour.
- Use a large question font (18px) and 44px tap targets.
- The layout works at 700px wide beside a chat. On a laptop the palette sits in a right column; at narrow widths it collapses into a drawer.
- Supports light and dark themes, and turns motion off when reduced motion is requested.

## 8. 9-day plan (built in)
- **Thu 17 Dec:** diagnostic full mock, then analysis.
- **Fri 18 – Sun 20:** 2 full mocks + 2 chapter mocks on the weakest chapters each day.
- **Mon 21 – Thu 24:** 3 full mocks + 1 retry-queue chapter mock each day.
- **Fri 25:** 2 full mocks at 2:00 and 4:30 PM, then the formula flash list and the mistake notebook only.
- **Sat 26:** exam. Flash list plus 10 warm-up questions in the morning.

## 9. Acceptance tests
1. A full mock runs end to end. The timer auto-submits at 0, and a score of 46 right, 4 wrong shows 45.00.
2. Reloading mid-mock resumes with the same remaining time.
3. Palette states and keyboard shortcuts work.
4. Review shows all hint tiers, the trick and the trap.
5. Wrong answers appear in the retry queue the next day.
6. With `sample` null, every feature except AI generation and Ask Claude still works.
7. The AI generator returns 60 schema-valid questions, and the verifier drops any planted wrong key.
