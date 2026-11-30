# Starship fleet tracker (working title)

> Every Super Heavy booster and Starship by serial number: where it is, what it has done,
> how we know, and when the next flight will most likely launch.

**Status:** early development. The backend runs; the screens are being rebuilt from the
final (v3) design, for the web first and then Android. Not on Google Play yet.

Launch trackers answer "what launches next?". This one follows the **hardware**: each
vehicle's life from first sighting through cryo tests, static fires and flight to its fate.
Three ideas set it apart:

1. **Every fact has a source.** Each event links to where it came from, down to the second
   in a livestream. No source, no event.
2. **A readiness forecast with a published track record.** Not a placeholder date, but a
   window ("most likely 14 Dec, 6 Dec – 2 Jan"), built from how long past campaigns took
   and from closure and airspace notices, with its measured accuracy shown next to it.
3. **Status is derived, never typed.** The app replays a vehicle's events to work out its
   status, location and history, so the board can't drift from the timeline.

Architecture: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) ·
Data model: [docs/DATA_MODEL.md](docs/DATA_MODEL.md) · Plan: [docs/ROADMAP.md](docs/ROADMAP.md)

## Stack

| Part | Tech |
|---|---|
| API | Python 3.12+, FastAPI, Pydantic 2, SQLAlchemy 2, SQLite |
| Web | React 19, TypeScript, Vite, TanStack Query, React Router, CSS modules |
| Quality | pytest, ruff, `tsc`, GitHub Actions |

## Run it

You need Python 3.12+ and Node 22+. Two terminals.

**Backend** (Windows PowerShell; macOS/Linux in the comments):

```powershell
cd backend
py -3.12 -m venv .venv              # python3 -m venv .venv
.venv\Scripts\Activate.ps1          # source .venv/bin/activate
pip install -r requirements-dev.txt
python -m app.seed                  # creates fleet.db with the development data
uvicorn app.main:app --reload
```

The API runs at http://127.0.0.1:8000, with interactive docs at http://127.0.0.1:8000/docs.
If PowerShell refuses to run `Activate.ps1`, run
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once.

**Web app:**

```powershell
cd web
npm install
npm run dev
```

Open http://localhost:5173. Vite forwards `/api` to the backend. Until the v3 screens are
built, the page is a placeholder.

## Tests

```powershell
cd backend
python -m pytest      # 34 passed, 11 xfailed
ruff check .
ruff format --check .
cd ..\web
npm run build         # typecheck + production build
```

The 11 "xfailed" tests are deliberate: see below.

## What's built, and what's yours

The framework is in place: data model, lifecycle, API, the web app's data layer, tests, CI.
The parts that make the app *this* app are marked `TODO(you)` and come with tests that
describe exactly what they should do:

| Where | What |
|---|---|
| `backend/app/domain/calls/scoring.py` | score a fan's launch-date call |
| `backend/app/domain/forecaster/milestones.py` | turn events into campaign milestones |
| `backend/app/domain/forecaster/baseline.py` | the first forecasting model |
| `backend/app/domain/forecaster/backtest.py` | measure the model honestly |
| `backend/app/ingest/collectors/*.py` | collect closures, airspace and maritime notices, NET dates |
| `backend/app/domain/lifecycle.py` | more data-quality warnings |
| `web/src/` | every screen, built from the v3 design, and the event entry form |

`tests/test_scoring_kata.py` and `tests/test_forecaster_kata.py` are katas: their tests
report `xfail` while the code isn't written. When one reports `XPASS`, delete its `@todo`
marker so it guards your work.

## Layout

```
backend/
  app/
    api/        HTTP routes
    schemas/    API contracts (what goes in and out)
    services/   use cases
    models/     database tables
    domain/     pure logic: lifecycle, serials, forecaster
    ingest/     collectors for outside signals
    seed/       development data (every entry cites a source)
  tests/
web/
  src/          API client and data helpers; the v3 screens go here
docs/           architecture, data model, roadmap, mockups
```

## Data

The development seed is a partial snapshot from late November 2026 with a source on every
event. Check entries against their sources before publishing anything. Link to articles,
streams and photos; never copy them.

Launch data will come from [The Space Devs](https://thespacedevs.com) (Launch Library 2
and the Spaceflight News API) once the collectors are running. Thank you to them.

## How I built this

The first commit is a framework scaffolded with Claude, an AI assistant, from my design
mockups and plan: the data model, API, web app shell, tests and CI. Claude also made the
two clean-up commits right after it: moving the project to the repository root, and
removing the first-draft (v1) screens. Everything after that is my own work: the
forecaster, the collectors, the screens and the Android app. The commit history shows how
it grew.

## Licence

Code: MIT, see [LICENSE](LICENSE). The name, logo, icon and artwork are not covered by
it, see [LICENSE-ASSETS](LICENSE-ASSETS).

Unofficial fan project, not affiliated with or endorsed by SpaceX.
