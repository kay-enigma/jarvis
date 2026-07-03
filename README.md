<p align="center">
  <img src="docs/banner.svg" alt="JARVIS — pit wall // rods withdrawn" width="100%">
</p>

<p align="center">
  <img alt="Python 3.10+" src="https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-backend-009688?logo=fastapi&logoColor=white">
  <img alt="Pydantic v2" src="https://img.shields.io/badge/pydantic-v2-E92063?logo=pydantic&logoColor=white">
  <img alt="Tests" src="https://img.shields.io/badge/tests-74%20passing-36d399">
  <img alt="Frontend" src="https://img.shields.io/badge/frontend-zero%20build%20step-ffb000">
  <img alt="State" src="https://img.shields.io/badge/state-local%20JSON%2C%20yours-8a98a8">
</p>

<p align="center"><b>A personal operations dashboard you open every morning.</b><br>
Body · training · money · goals · self-study — one cockpit, styled like an F1 pit wall.</p>

---

Nine tabs over a Python/FastAPI backend that owns and persists its own state.
The pit-wall / reactor aesthetic and the "control rods withdrawn" metaphor are
deliberate: it's a reactor you run at full power — and the app's job is to
show you, every morning, whether you actually are.

![Home — greeting, proactive flags, streaks, setup score, weekly race report, KPIs](docs/screenshots/home.png)

Everything above is computed, not typed: the flags, the ETA to your weight
target, the PR callouts, the setup score, and the weekly race report all
derive from data you log in under a minute a day.

## Quick start

```
pip install -e ".[dev]"
jarvis serve                 # dashboard at http://127.0.0.1:8000
```

or just double-click **`start-jarvis.command`** (macOS) — it boots the server
and opens your browser. First run seeds editable demo data; every number in
the screenshots below is that demo data.

---

## The cockpit, tab by tab

### Home — the morning read

A fresh, time-aware greeting every load (re-rollable), **proactive flags**
(dose due today, PR just set, weight stalling, degging creeping up), streak
chips, a 0–100 **setup score** for how yesterday matched your ideal-day
recipe, a **weekly Race Report** debrief, and KPI cards that deep-link into
their tabs. A **morning check-in** modal fires on the first open of each day
— weight, protein, training, energy, sleep, deep-work hours, degging hours,
today's focus — and feeds everything else.

### Money — live net worth, in CAD

Enter cash, debt, and stock holdings (ticker + quantity). Jarvis prices them
**live** (Yahoo quotes + FX), converts to CAD, and computes net worth and
**gain vs net deposits**. One click snapshots it into a logged history with a
forecast toward your target.

![Money — live-priced holdings, gain vs deposits, net worth history and forecast](docs/screenshots/money.png)

### Workouts — import, don't type

Log in **Strong or Hevy** like you already do, export the CSV, drop it in —
the format is auto-detected and re-imports only add new sessions. Jarvis
derives session tonnage over time, **estimated-1RM strength curves** for your
pinned lifts (🏆 badge when a recent set is an all-time PR), and weekly
frequency.

![Workouts — training load, pinned lifts, e1RM strength curves with PR badges](docs/screenshots/workouts.png)

### Garage — study yourself like a race car

The self-study layer. Daily inputs (sleep, training volume, protein) are
correlated against outputs (deep-work, degging, energy) — **which lever moves
which output** (Pearson r), plus a **peak-day profile**: what your best days
have in common, i.e. the repeatable setup. Unlocks after ~6 days of
check-ins.

![Garage — setup score, levers → laps correlations, peak-day profile](docs/screenshots/garage.png)

### Health & Gym — the trend, not the noise

Logged weight & body-fat history with a **forecast layer**: least-squares
trend projection with a ~95% band, **ETA-to-target** ("~25 days to 155 lb"),
weekly trend rate, and MAD-based **anomaly flags** so a carb/water spike
doesn't read as a stall.

![Health — weight and body-fat trends with forecast, ETA and anomaly detection](docs/screenshots/health.png)

### No Control Rods — the plan on one board

A four-section goal board: three **pin boards** (Destinations · Annual
Recalibration · This Quarter) and one live **checklist** (Current
Enhancements — tick boxes, with a click sound). Drag cards between sections;
tag each with the engine it feeds (floor / skill / venture / personal). The
home TO-DO mirrors the checklist.

![No Control Rods — four-column goal board with drag-and-drop and engine tags](docs/screenshots/rods.png)

### Peptides — protocols with a computed schedule

A fixed six-compound catalogue (one card each); anything off-list is rejected
loudly. Per protocol: dose, start date, "every N days", and length (blank =
ongoing). Next dose, is-it-today, doses done/total and % through are computed
server-side — today's doses light up on Home.

![Peptides — protocol cards with computed schedules](docs/screenshots/peptides.png)

### Terminal — edit anything in one line

A command console over the same API: `cash 2000`, `hold add TSLA 6.2156`,
`networth`, `weight 164`, `target weight 160`, `goal add current ship it`.
`help` lists everything; ↑/↓ walk history.

![Terminal — command console](docs/screenshots/terminal.png)

### Claude — reserved

Placeholder for the assistant layer, wired to the same state. Further
instructions pending.

---

## Architecture

```
jarvis/
  schema.py        Pydantic models — the contract for the whole state document
  store.py         JSON store: load → seed-on-first-run; atomic, re-validated writes
  seed.py          first-run demo data — replace with your own in-app
  peptides.py      schedule maths (derived, never stored — can't drift)
  forecast.py      time-series: linear trend, ETA-to-target, MAD anomaly flags
  workouts.py      Strong/Hevy CSV import + tonnage / e1RM strength analytics
  study.py         self-study: input↔output correlations + peak-day profile
  prices.py        live quotes + FX (Yahoo), cached
  portfolio.py     holdings → net worth in CAD, gain vs deposits
  streaks.py       habit streaks + weekly adherence
  flags.py         proactive pit-wall callouts for Home
  report.py        the weekly Race Report debrief
  checkin.py       daily check-in questions
  greetings.py     the greeting pool + picker
  dashboard.py     pure functions → the home KPI bundle (trend logic lives here)
  api/app.py       FastAPI: read endpoints + validated, persisted mutations
  frontend/        index.html + static/{styles.css, app.js}  (no build step)
  cli.py           jarvis serve | where | reset
```

Design decisions worth knowing:

- **The app owns its state.** A single JSON document is the source of truth
  (the data is small and document-shaped — nested goals, peptides, logged
  readings — so a database would be theatre). Every write goes
  `load → mutate → re-validate → atomic save`, so a bad edit raises *before*
  it can touch the file, and a crash mid-write can't corrupt it.
- **Logic in Python, JS as a thin renderer.** Peptide schedules, trend
  direction, correlations, and KPI assembly are computed and tested
  server-side; the frontend mostly draws. Charts are hand-rolled SVG — no
  CDN, works offline.
- **Closed vocabularies fail loudly.** The peptide catalogue and the engine
  set are enums; a typo is a clean `400` with the valid options, not a silent
  broken card.
- **Mutations return the whole new state**, so the UI re-renders from one
  authoritative response and never drifts.

Your live data lives in `data/jarvis_state.json` (git-ignored; seeded on
first run). `jarvis where` prints the path; `jarvis reset` re-seeds it.
Point it elsewhere with the `JARVIS_DATA` env var.

---

## Tests

```
pytest -q          # 74 passing: 52 Jarvis (schema, scheduling, forecasting,
                   # Hevy/Strong parsing, e1RM, correlations, portfolio,
                   # check-in, dashboard, store round-trip, full API surface)
                   # + 22 control_rods
```

What they actually pin down: a weekly dose landing exactly on "today", a
finite protocol reporting 100% and finished, direction-aware trend colour,
least-squares slope recovery and ETA-to-target, a robust anomaly detector
isolating a single spike, Hevy sessions grouped with warmups excluded from
tonnage, e1RM edge cases, correlation strength + peak-day separation, the
store re-validating a bad mutation, and every mutation endpoint round-tripping
through the real app.

---

## Origin: the control rods pipeline

`control_rods/` is the original deliverable — a read-only three-layer planner
that pulls from a Google Sheet (or local CSV / JSON snapshot) behind a clean
`PlanSource` seam, validates with Pydantic, and serves a pit-wall dashboard.
It still runs (`control-rods serve`) and still tells the "I can architect a
data pipeline, not just script" story. Jarvis is what it becomes when the
Sheet moves *into* the app and the plan becomes one tab of a daily cockpit.

---

<p align="center"><sub>All screenshots show generated demo data, not a real person's numbers.</sub></p>
