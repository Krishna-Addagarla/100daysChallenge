# Decisions

What we decided, and why. The newest is first. When a decision changes, add a new entry and keep the old one.

## 2 January 2027: Discord's colours on a plain page

- **Decision:** the site uses Discord's brand colours on white (light) and on Discord's dark greys (dark). This replaces the
  colour rule in the entry "livelier colours" below. The rules about errors there stay.
- **Why:** the learner saw two louder designs first, dark blue and then plum with coral, and rejected both: too ordinary, then
  too much. Large coloured areas compete with the to-do list.
- **Colour rule:** colour is used in small places only. Blurple `#5865F2` is the site and its main button. Yellow `#FEE75C` is
  "now", and "must do" in a paler form. Green is "done". Red is a problem. Each track has a colour for its name, links and
  ticks: blurple, green and pink. Own topics have no colour of their own.
- **Changed from the brand:** Discord's green, pink and red are too pale for text on white, so text uses darker forms of them.
  All text has a contrast of at least 4.5 to 1, in light and in dark.
- **Where:** all colours are at the top of `frontend/src/app/globals.css`. Discord's name and logo are not used.

## 2 January 2027: own topics and extra days

- **Decision:** the learner can add own topics to any study day or practice day, and can add extra days with own topics.
  They are ticked like the rest, count for the streak, and the practice day lists the ones that are still open.
- **They never block the path.** The 120 steps stay the same for everyone. An own topic is never a "must do", and it can be
  ticked on a day that is not open yet. Otherwise one wish for later could lock the next day.
- **The 6 hours still count.** The time of own topics is added to the day. Over 6 hours the page says so, and a topic can be
  moved to another day or to an extra day.
- **Rejected:** writing own topics into the lesson files. Those are the same for everyone, and ticks depend on them.
  Also rejected: extra days inside the 120 steps, because every later step number and date would move.
- **Tested on PostgreSQL 16:** all 24 portal tests, the stress test, and an upgrade from commit `190e2ef`. Accounts and ticks
  are kept, and the new tables are made and closed to Supabase's public web API. Notes of the old version are not carried
  over, because they belonged to one track and now belong to a day. They stay in the table `challenge_days`.
- **Where:** tables `own_topics` and `extra_days`, `backend/app/api/own.py`, page `/extra`.

## 2 January 2027: livelier colours, and no dead ends

- **Problem:** everything was the same pale grey-green, so nothing showed what matters. On a phone the menu was cut off.
  A wrong address showed "unable to parse string as an integer", and a missing page was a black screen without a way back.
- **Colour rule:** every colour has one meaning. Indigo is the site itself. Yellow is "now" and "must do". Green is "done".
  Blue, emerald and magenta are the three tracks. Text has a contrast of at least 4.5 to 1, in light and in dark.
- **Errors:** every error is a sentence that says what to do, with a button that helps. A failed request never loses a tick or
  a note without saying so.
- **Found by a stress test of the server:** three ways to cause a server error (broken Unicode, a zero character in a
  password, the same sign-up twice at one moment). All three now have a clear answer, and tests.

## 2 January 2027: outdated video courses replaced

- **Decision:** four of the nine courses on the Roadmap page were replaced, and every course now shows the year it was made.
  This changes the list in the entry below.

| Track | Out | In | Why |
|---|---|---|---|
| Agentic AI | Berkeley, autumn 2025 | Carnegie Mellon 11-768, autumn 2026 | A year is long in this field. The new course has lectures on context, skills, memory, coding agents and monitoring |
| DSA | freeCodeCamp, 2021 | freeCodeCamp with Visualizations, November 2026 | Newer, shorter (2.4 instead of 12.5 hours) and made for beginners |
| System Design | Gaurav Sen, mostly 2018 to 2020 | freeCodeCamp System Design Course, April 2026 | The same basics, and newer |
| System Design | Systems Design 2.0, 2023 | freeCodeCamp System Design for AI Agents, August 2026 | AI system design is now asked in interviews for AI engineers |

- **Kept:** Stanford (September to December 2026) and Krish Naik (May 2026; the course code uses `create_agent` and middleware,
  the current way in LangChain).
- **Kept although older:** NeetCode Blind 75 (2020 to 2021), MIT 6.006 (2020) and Hello Interview (2023 to 2025). Algorithms do
  not age, and guides from 2026 still name these problems and designs. Newer videos we found were shorter, less known or in Hindi.
- **What we give up:** the nine courses no longer explain replication, transactions and partitioning in depth. The daily
  lessons of System Design days 15 to 60 have their own sources for that.
- **Rule from now on:** look at the AI courses again once a year, because that field moves fastest.
- **How we checked:** dates from YouTube, freeCodeCamp's articles and the course site cmu-agents.com. Nobody watched the
  courses in full.

## 2 January 2027: three full video courses per track on the roadmap

- **Decision:** the Roadmap page shows three YouTube courses for each track, in the order start, practise, go deeper. They are
  in `backend/challenge_content/videos.json`. The same list is in [ROADMAP.md](ROADMAP.md).
- **They are extra.** They are not in the daily plan and not in the 6 hours, because the to-do list already names one source
  for each topic. Each course says for which days it helps.
- **How we chose:** the spoken language is English, the official channel published it, it is a complete course and not single
  clips, and it fits the days of this plan. Title, channel, length and number of videos were read on YouTube on
  2 January 2027. Nobody watched them in full.

| Track | Start | Practise | Go deeper |
|---|---|---|---|
| Agentic AI | Stanford CME295, autumn 2026 | Krish Naik, LangChain to evals (May 2026) | Berkeley Agentic AI, autumn 2025 |
| DSA | freeCodeCamp, DSA in Python | NeetCode, Blind 75 | MIT 6.006 |
| System Design | Gaurav Sen | Hello Interview, full designs | Jordan has no life, Systems Design 2.0 |

- **Left out:** CampusX "Agentic AI using LangGraph" (28 videos, 24 hours, very popular, but in Hindi), Andrej Karpathy (days 1
  to 5 already use those videos), Martin Kleppmann (the same topics as Systems Design 2.0, but without the interview view),
  Abdul Bari (no Python), and a playlist that looks like a copy of a paid course.

## 2 January 2027: one path, one page per day

- **Decision:** the three tracks no longer have their own day counters. There is one path of 120 steps, and the Today page
  shows the current one. The next step opens when its "must do" tasks are ticked.
- **Why:** a beginner needs one clear answer to "what do I do now?". Waiting for every task would block people on a
  busy day, and no rule at all would let the gaps grow.
- **Revision moved to the practice days,** one and five weeks back. Dates such as "7 days later" piled up as overdue work.
- **Price:** the minutes per task are estimates by kind and difficulty, not measured times. A task that names its own time, such as "35 minutes", shows that time.

## 2 January 2027: the login button

- It works only when the page is ready. Before, an early click made the browser send the form itself, which reloaded the
  page and put the password into the address bar.
- It now looks like a main button, shows "Logging in...", gives up after 30 seconds without an answer, and always shows
  the message for a wrong password.

## 2 January 2027: roadmaps as pictures

- `backend/tools/make_roadmap.py` also saves each roadmap as SVG and PNG in `docs/images/`. The pictures come from the
  same file as the diagrams in the portal, so they can't disagree.

## 2 January 2027: a roadmap with diagrams

**Decision:** each track has a diagram with its topics, and arrows that show what builds on what. The portal and
[ROADMAP.md](ROADMAP.md) both draw it from `backend/challenge_content/roadmap.json`.
**Why:** a list of 100 days does not show how the topics belong together.
**Compared with:** pictures cannot be clicked, show no progress and go out of date. A diagram library is one more package
to load on every phone.
**Safety:** a test checks that every day is in the diagram exactly once.

## 2 January 2027: 120 days, with 20 practice days

**Decision:** one practice day after every 5 study days. The 100 study days keep their numbers.
**Why:** the old plan had no time to catch up after a missed day, the first system design mock came on day 34, and
behavioural stories came only in the last 10 days.
**Compared with:** staying at 100 days keeps these problems. Spreading the same lessons over 120 days makes each day
lighter, but still leaves no time to catch up or to practise, and every "see day 13" in the lessons would be wrong.

## 2 January 2027: a daily to-do list, explanations closed

**Decision:** the day page becomes one to-do list for all three tracks. Explanations stay closed under "Help".
**Why:** the portal should guide the reader through the day, not teach. The study-guide days showed about 4,200 words
a day on three pages, and only about 870 of them were the to-do list.
**Kept:** the explanations that are already written. Days that are not written yet get the short form.

## 31 December 2026: a study guide, not a textbook

**Decision:** the portal says what to cover and links to a page that teaches it.
**Why:** the first version was too short for a beginner. A second version with full lessons was tried on Day 1
and would have needed about 390,000 words, while good free pages already teach these topics.
**Details:** [PLAN.md](PLAN.md)

## 30 December 2026: one Vercel project

**Decision:** the website and the backend run as one Vercel project on one address, set up in `vercel.json`.
**Why:** one address and three settings instead of two addresses and five settings.
**Risk:** it uses Vercel Services, which is in beta. Two separate projects still work as a fallback.

## 29 December 2026: Supabase for the live database

**Decision:** SQLite on your own computer, Supabase (PostgreSQL) on the live site.
**Why:** Vercel does not keep local files, so the live site needs a database elsewhere.
**Safety:** the backend closes its tables to Supabase's public web API, and it refuses to start on the live
site with the placeholder secret key.

## 29 December 2026: a setting decides who can sign up

**Decision:** `ALLOWED_EMAILS` holds a list of emails, or `*` for everyone.
**Why:** the site has a public address, and it does not verify emails.

## 27 December 2026: at most 6 hours a day

**Decision:** one day of all three tracks, with revision, fits in 6 hours. The checks enforce it.
**Why:** 61 of the 100 days were longer than that.
**Cost:** 35 fewer DSA problems and smaller projects.

## 27 December 2026: revise after 7 days, then 30 days later (replaced on 2 January 2027 by the practice days)

**Decision:** a finished day comes back twice.
**Why:** more rounds did not fit in 6 hours a day.

## 27 December 2026: three tracks that move separately

**Decision:** each track has its own day count. The next day unlocks when every item is ticked.
**Why:** being slow in one track should not block the other two.
