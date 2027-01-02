# 100 Days Challenge: Agentic AI, DSA, System Design

A day-by-day study plan. Each day tells you what to learn, build, solve and prove.
Tick the "must do" tasks and the next day opens. 100 study days and 20 practice days make 120 steps. Progress is saved in a database.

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

- There is one path of 120 steps: five study days, then one practice day, 20 times. A study day has tasks from all three
  tracks on one page.
- The next step opens when all "must do" tasks of this step are ticked. The practice day lists everything that is still open.
- You can read any day. You can tick only the current step and the steps before it.
- Practice days also hold the revision: the week before, and the week about a month ago.
- Every day is planned to fit in 6 hours. The "must do" tasks alone take about 3 h 35 min on average.
- Before day 1 you need basic Python: functions, loops, lists, dictionaries and classes.
- Un-ticking a "must do" task reopens that day.
- The Agentic AI track needs an API key from one LLM provider. Set a low spending limit.

## Where things are

| Path | Purpose |
|---|---|
| `docs/PLAN.md` | What we are working on, how we do it, and the progress |
| `docs/DECISIONS.md` | What we decided, and why |
| `docs/ROADMAP.md` | The topics of all three tracks with diagrams. Written by `backend/tools/make_roadmap.py` |
| `docs/images/` | The same diagrams as PNG and SVG pictures |
| `backend/challenge_content/` | The curriculum, as Markdown you can edit |
| `backend/challenge_content/WRITING_GUIDE.md` | How to write a day |
| `backend/ai_mentor_os.db` | Your progress. **Copy this file to back it up** |
| `backend/app/services/challenge_content.py` | Reads and checks the curriculum |
| `backend/challenge_content/professor.md` | The professor's notes, the "must do" marks and the 20 practice days |
| `backend/app/services/challenge_plan.py` | Builds the path of 120 steps and checks it |
| `backend/app/services/challenge_progress.py` | Rules for going on, streak and progress |
| `backend/app/services/own_topics.py` | Your own topics and extra days |
| `backend/app/api/challenge.py`, `own.py` | API |
| `backend/app/core/errors.py` | Turns every error into a clear sentence |
| `frontend/src/app/` | Pages: Today, study day, practice day, extra days, roadmap, track |
| `_legacy/` | The curriculum from before the workload was reduced, for reference |

## Edit the curriculum

The version from before the workload was reduced is in `_legacy/challenge_content_2026-12-27/`.

Change a file in `backend/challenge_content/`, check it, then restart the backend:

```powershell
cd backend; venv\Scripts\python tools\check_content.py
```

Follow `backend/challenge_content/WRITING_GUIDE.md`. Day 1 of each track is the model.

Changing an item's description keeps its tick. Changing its **title** makes it a new item.
A day you already finished stays finished. If you remove the last open item of a day, that day
is finished the next time the backend starts.

## Tests

```powershell
cd backend; venv\Scripts\python -m unittest discover tests
```

## Put it online

Supabase holds the data and Vercel runs the backend and the website. Follow `deploy.md`.
