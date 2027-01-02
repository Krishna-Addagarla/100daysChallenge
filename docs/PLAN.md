# Plan: a 120-day to-do list for three tracks

Started on 31 December 2026, changed on 2 January 2027. Why we chose this is in [DECISIONS.md](DECISIONS.md).
The topics and their order are in [ROADMAP.md](ROADMAP.md), with a diagram for each track.
The same diagrams are saved as pictures in [images/](images/).

## Goal

In 120 days, a beginner learns enough Agentic AI, DSA and System Design to pass interviews at companies
such as Google and Netflix. The reader meets every topic for the first time.

## What the portal is

A day-by-day to-do list, led by a good professor. It says what to do today, in which order, where to learn it, and
when it is done. The linked pages do the teaching. The reader ticks each task and always knows what comes next.

## The 120 days

| | Number | What you do | Time |
|---|---|---|---|
| Study days | 100 | All three tracks, as on the roadmap | about 5 h 20 min on average, at most 5 h 40 min; the "must do" tasks about 3 h 35 min |
| Practice days | 20, one after every 5 study days | See below | 3 h 45 min to 5 h 5 min |

Study days keep their numbers from 1 to 100, so "see day 13" stays true everywhere. Practice days are called Practice 1
to Practice 20.

**A practice day has five tasks:**
1. Finish what is still open from the last five days.
2. Revise two older weeks from memory. Their questions are on the page, with closed answers.
3. Do one mock interview aloud. DSA, system design and agents take turns.
4. Write or retell one true story from your own work, for the behavioural round.
5. Do the checkpoint of the week. It says when to go on, and what to repeat if it did not work.

## What one day looks like

One page with one list for all three tracks. Each line has:
- **an action:** watch, read, solve, build or answer aloud
- **one link,** and the part of it to use
- **the minutes**
- **"Done when":** something the reader can test
- **a "must do" mark** on the few tasks that matter most, for days with little time

Explanations, new words, points to cover, hints and answers stay closed under "Help". The days that are already written
keep their text there. About 870 words a day are visible, instead of about 4,200.

**The professor's voice:** a note of two or three sentences for every day and every week. It names the aim, what matters
most and what may be skipped. It is honest and calm, and it never promises a job.

## How the daily page works

- **One path of 120 steps:** day 1 to 5, practice 1, day 6 to 10, practice 2, and so on. The Today page always shows the
  current step. There is one page for every step: `/day/13` and `/practice/2`.
- **Going on:** the next step opens when all "must do" tasks of this step are ticked. Everything else can wait for the
  practice day, which lists it again. Later steps can be read, but not ticked.
- **The Prove questions of a track are one task:** "Answer 3 questions aloud". It is always a "must do", because recalling
  an answer helps memory more than reading it again.
- **Revision has no dates any more.** Practice day 7, for example, revises week 6 and week 2: about one week and five weeks
  after the lessons. Nothing can pile up as overdue.
- **Minutes per task** are estimates. The planned time of a track on a day is divided by the kind of task and, for
  LeetCode, by its difficulty.
- **Saved in the database:** only the ticks and the notes. Everything else is worked out from them.
- **Professor's notes, "must do" marks and practice days** are in `backend/challenge_content/professor.md`.

## Order of the work

| Step | What | Status |
|---|---|---|
| 1 | Roadmap with a diagram for each track, in the portal and in ROADMAP.md | **Done** on 2 January 2027 |
| 2 | One page per day with one to-do list for all three tracks | **Done** on 2 January 2027 |
| 3 | The 20 practice days, and revision moved to them | **Done** on 2 January 2027 |
| 4 | Professor's notes, minutes per task and "must do" marks | **Done** on 2 January 2027 |
| 5 | The remaining 170 days, in the short form from the start | **Done** on 2 January 2027 |
| 6 | Check every link, day, time limit and page | **Done** on 2 January 2027, for all 100 days and 20 practice days |
| 7 | Three full YouTube courses per track on the Roadmap page, from `videos.json`, with a test | **Done** on 2 January 2027 |
| 8 | Own topics on any day, and own extra days | **Done** on 2 January 2027 |
| 9 | Crash free: no server error, no dead end, no raw error text | **Done** on 2 January 2027 |
| 10 | Easier to use, and Discord's colours in light and dark | **Done** on 2 January 2027 |
| 11 | Test the new tables on PostgreSQL 16, with an upgrade from the version on GitHub | **Done** on 2 January 2027 |

## What was wrong

- The old topics were notes of 35 to 50 words for someone who already knows the subject.
- They used terms such as `2^n` and "amortised" without explaining them. Only about 3% had an example.
- Links belonged to the whole day, so the reader had to search for where to learn each topic.

## What every topic has

The to-do list shows the link and "done when". The rest is under "Help".

1. What it is, in one to three plain sentences
2. New words, each explained in one line
3. Two to five exact points to cover
4. One link that teaches it, and which part to read or watch
5. "You're done when": something the reader can test

Every LeetCode problem says in plain words what it asks. Every exercise has numbered steps. Every DSA
pattern follows the code on a small example. The full rules are in
[WRITING_GUIDE.md](../backend/challenge_content/WRITING_GUIDE.md).

## How we do it

1. **Set the standard.** Write Day 1 of each track by hand and agree on it.
2. **Try it on a small part.** Write the first section of each track (days 1 to 12 or 14).
3. **Review.** Read those days as a beginner. Fix the standard first if something is unclear.
4. **Write the rest,** section by section, to the same standard.
5. **Check everything,** then put it on GitHub.

New days are written in `drafts/`. A section replaces the old one only when it has passed the
checks and been reviewed, so the portal always works.

## Pause and resume

The work can stop at any moment. Each finished day is saved as its own file in `drafts/`, so stopping loses at
most the day that is being written. The portal keeps working, because drafts are not part of it.

**To pause,** tell Claude: "pause". Claude then:
1. Stops the helpers, so they use no more tokens.
2. Copies every finished day to `drafts/new/` and checks it.
3. Updates the progress table below.

**To resume,** tell Claude: "resume the lesson plan in docs/PLAN.md". This also works in a new session. Claude then:
1. Runs `backend\venv\Scripts\python drafts\check_draft.py` to see which days are missing.
2. Gives only the missing days to helpers, with `drafts/HELPER_BRIEF.md`.
3. Reviews each finished section: reads every day, checks the links and section names with
   `drafts\check_links.py`, and runs the exercises that promise a result.
4. Puts the section into the portal with `--apply`, then restarts the backend.

`drafts/` is only on this computer, not on GitHub. Do not delete it until every section is in the portal.

**Resumed on 1 January 2027.** At most three helpers work at the same time, with five or six days each. Small batches
make the next pause cheap. Finished days that are not in the portal yet are in `drafts/new/`; the table below says
which of them are reviewed.

**Order from here:** the plan is finished. Saving to GitHub and going live wait for the user. Nothing runs at the moment. The LangGraph packages
(approved on 2 January 2027) are in a temporary folder outside the project, only to test the code of days 29-48.

**State on 2 January 2027:** all eleven steps are finished. All 300 lessons and the 20 practice days are in the portal.
No lesson is being written or waits for review. Nothing of this is on GitHub yet.
The final check uses `drafts/check_live.py 1-30` for the links. Found in days 1-30: one dead link (DSA day 9), and two
"unseen" problems of System Design day 99 that practice days 4 and 13 already use. Both are corrected.
In days 31-60: three dead links to algs4.cs.princeton.edu (DSA 39, 46, 59), replaced. The whole site has a wrong certificate.
In days 61-80: the last Princeton link (DSA 63), replaced. Three practice designs repeated a task of a lesson, so they have a new
task now: practice 5 (saving links), practice 17 (electric scooters), System Design day 99 number 2 (lending e-books).
In days 81-100: no dead link. Four pages had moved, so the lessons of Agentic AI 83, 89, 91 and System Design 83 have the new
address. Most lessons were not read again in full, and no video was watched.
False alarms of the link check: hello-algo.com (429),
norvig.com (403), uber.com (406), excalidraw.com, metacareers.com (400), atoz.amazon, and pages with an animation. They open in a browser.

## What must not change

- Titles, Prove questions and LeetCode numbers, because ticks are saved under them
- The order of the items and the planned minutes of each day
- The limit of 6 hours a day for all three tracks together, revision included
- The roadmap matches the lessons: a test fails if a day is missing in a diagram or ROADMAP.md is out of date

## Checks before a section is accepted

- It has every part listed above, and all the old items are still there.
- Code runs, and the numbers in the examples were calculated.
- Every link was opened, and it covers the points it is used for.
- No word is used before it is explained.
- All tests pass, and the pages look right on a computer and on a phone.

## Progress

"Written" means the text exists and passed the automatic checks. "In the portal" means it was also
reviewed and has replaced the old notes.

| Track | Section | Days | Status |
|---|---|---|---|
| Agentic AI | LLM Engineering From the Inside | 1-12 | **In the portal** |
| Agentic AI | Retrieval and Production RAG | 13-28 | **In the portal** |
| Agentic AI | LangGraph in Depth | 29-48 | **In the portal** |
| Agentic AI | Agent Architecture, Protocols and Multi-Agent | 49-62 | **In the portal** |
| Agentic AI | Evaluation, Safety and Reliability | 63-76 | **In the portal** |
| Agentic AI | Production Platform, Open Models and Fine-Tuning | 77-90 | **In the portal** |
| Agentic AI | Interview Conversion | 91-100 | **In the portal** |
| DSA | Arrays, Hashing and Prefix Tricks | 1-12 | **In the portal** |
| DSA | Windows, Stacks, Binary Search and Linked Lists | 13-30 | **In the portal** |
| DSA | Recursion, Trees, Heaps and Tries | 31-48 | **In the portal** |
| DSA | Backtracking and Graphs | 49-66 | **In the portal** |
| DSA | Dynamic Programming and Greedy | 67-86 | **In the portal** |
| DSA | Advanced Tools and Interview Conversion | 87-100 | **In the portal** |
| System Design | Foundations | 1-14 | **In the portal** |
| System Design | Data at Scale | 15-34 | **In the portal** |
| System Design | Distributed Systems | 35-50 | **In the portal** |
| System Design | Operating Real Systems | 51-58 | **In the portal** |
| System Design | Case Studies | 59-86 | **In the portal** |
| System Design | ML and AI System Design | 87-92 | **In the portal** |
| System Design | Interview Conversion | 93-100 | **In the portal** |

To count the days that are in the portal in the new style:

```powershell
cd backend; venv\Scripts\python tools\check_content.py
```

## After the lessons

1. Put the finished lessons on GitHub.
2. Deploy to Supabase and Vercel by following [deploy.md](../deploy.md). Not done yet.
