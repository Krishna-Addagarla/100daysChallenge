# 100 Days Challenge: Agentic AI, DSA, System Design

A day-by-day study plan. Each day tells you what to learn, build, solve and prove.
Tick every item and the next day unlocks. Progress is saved in a database.

| Track | What is inside | Average time |
|---|---|---|
| Agentic AI Engineer | LLM internals, RAG, LangGraph, MCP, multi-agent systems, evals, security, production, 6 projects | about 2 h 15 min a day |
| DSA with Python | 256 LeetCode problems in pattern order, a code template for each pattern, 6 mocks | about 1 h 45 min a day |
| System Design | Foundations, databases, distributed systems, about 30 full designs, ML systems, behavioural | about 1 h 20 min a day |

## Start it

Double-click `start.bat`. Keep the two windows it opens running. The portal is at http://localhost:3000.

By hand, in two terminals:

```powershell
cd backend; venv\Scripts\python -m uvicorn app.main:app --port 8000
```

```powershell
cd frontend; npm run dev
```

First time on a new computer (Python 3.11+ and Node 20.9+):

```powershell
cd backend; python -m venv venv; venv\Scripts\pip install -r requirements.txt; copy .env.example .env
```

```powershell
cd frontend; npm install
```

## Rules of the challenge

- Each track has its own day count, so one can be ahead of another.
- You can read any day. You can tick only the current day and the days before it.
- A finished day returns for revision after 7 days, and once more 30 days later.
- Every day is planned to fit in 6 hours, revision included, if you do one day of each track per day.
- Before day 1 you need basic Python: functions, loops, lists, dictionaries and classes.
- Un-ticking an item on a finished day reopens that day, so the portal asks first.
- The Agentic AI track needs an API key from one LLM provider. Set a low spending limit.

## Where things are

| Path | Purpose |
|---|---|
| `backend/challenge_content/` | The curriculum, as Markdown you can edit |
| `backend/ai_mentor_os.db` | Your progress. **Copy this file to back it up** |
| `backend/app/services/challenge_content.py` | Reads and checks the curriculum |
| `backend/app/services/challenge_progress.py` | Unlocking, streak and revision rules |
| `backend/app/api/challenge.py` | API |
| `frontend/src/app/` | Pages: Today, track plan, day |
| `_legacy/` | The curriculum from before the workload was reduced, for reference |

## Edit the curriculum

The version from before the workload was reduced is in `_legacy/challenge_content_2026-12-27/`.

Change a file in `backend/challenge_content/`, check it, then restart the backend:

```powershell
cd backend; venv\Scripts\python tools\check_content.py
```

Changing an item's description keeps its tick. Changing its **title** makes it a new item.
A day you already finished stays finished. If you remove the last open item of a day, that day
is finished the next time the backend starts.

## Tests

```powershell
cd backend; venv\Scripts\python -m unittest discover tests
```

## Put it online

Supabase holds the data and Vercel runs the backend and the website. Follow `deploy.md`.
