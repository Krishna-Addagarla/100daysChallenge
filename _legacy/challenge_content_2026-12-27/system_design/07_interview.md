# Phase: Interview Conversion
Outcome: You can perform under time pressure: drive an unseen design, defend trade-offs, tell strong behavioural stories, and know your remaining weak spots.

## Day 93: Trade-Off and Deep-Dive Drills
Goal: Answer any "why did you choose X?" in 60 seconds with a decision, a reason, a cost and a condition that would change your mind.
Time: 80

### Learn
- **The four-part answer** — "I choose X because of requirement R. It costs us C. I would switch to Y if Z." Example: "Cassandra, because we have 200k writes/s by known key; we lose joins and must design tables per query; below 10k writes/s I would keep Postgres." Mistake: listing pros and cons of both and never deciding.
- **Ten pairs to drill** — SQL or NoSQL; push or pull; sync or queue; strong or eventual consistency; cache-aside or write-through; REST or gRPC; WebSocket or SSE; monolith or services; hash or range partitioning; batch or stream. For each, write the deciding question first, such as "do we need range scans?" for hash or range, then the answer.
- **Going three levels deep** — Interviewers push until you stop. Level 1: "we use Kafka". Level 2: "partitioned by user_id for order". Level 3: "one hot user overloads a partition, so we add a suffix for the top accounts and merge downstream". Prepare level 3 for the five components you use most; do not name anything you cannot take to level 2.
- **Failure walk** — Take each arrow in a diagram and ask: what if it is slow, down, duplicated, out of order or full? Give detection, user impact and response. Doing this unasked in the last ten minutes is a strong senior signal. Say honestly when you do not know, then reason from basics; bluffing is the quickest way to lose trust.
### Build
- **Sixty-second drill, recorded** — Record answers to all ten pairs, 60 seconds each, without notes. Score each 0-4: decision made, tied to a requirement, cost named, switching condition given. Redo any below 3. Then take two of your case studies and do a failure walk on every arrow, writing one line per failure.
- **Component cheat sheets** — For Postgres, Redis, Kafka, Cassandra or DynamoDB, and Elasticsearch, fill one page each from memory: how data is stored, how it scales, consistency offered, order-of-magnitude throughput you have measured or read, three failure modes, and when not to use it. Check against the docs and mark what you got wrong.
### Prove
- Q: "Why not just use Postgres for this?" How do you respond?
  A: Take it seriously, since it is often right. Compare load with what one primary plus replicas can do, name the specific limit you would hit (write volume, dataset size, search type), and if none is near, agree and simplify the design.
- Q: The interviewer says your choice is wrong. What now?
  A: Ask what concern they have, restate it, and test it against the requirements. If they are right, change the design and say what it affects. If not, explain calmly with numbers. They are checking how you handle new information, not obedience.
- Q: How do you show depth without being asked?
  A: After the high-level design, name the two riskiest parts and propose going into one: "the hard part is the celebrity write spike; shall I go there?" It shows judgement, uses the time well, and steers towards your strengths.
### Read
- [System Design Primer](https://github.com/donnemartin/system-design-primer) — use its trade-off sections as flash cards
- [Jepsen analyses](https://jepsen.io/analyses) — what databases really guarantee when things break
- [Marc Brooker's blog](https://brooker.co.za/blog/) — short essays on trade-offs by an AWS engineer

## Day 94: Behavioural 1: Your STAR Story Bank
Goal: Build eight true stories that cover almost every behavioural question, each told in two to three minutes.
Time: 90

### Learn
- **STAR with the right weights** — Situation and Task: 20% (context, stakes, what was yours). Action: 60% (your steps and the reasoning, including rejected options). Result: 20% (numbers, then what you learned). Most candidates spend half their time on background. Say "I" for your work and "we" only for the team; interviewers must be able to tell the difference.
- **Eight stories to collect** — Hardest technical problem; a failure that was your fault; disagreement with a teammate or manager; unclear requirements; tight deadline with a trade-off; something improved without being asked; helping or convincing others; learning something quickly. No long career yet? College projects, internships, open source and the projects from this challenge count, if they are real and specific.
- **Numbers without inventing any** — Look for before and after: latency, errors, hours saved, users, tests, money. If you never measured, say so: "I did not measure it, but support messages stopped". Never invent a figure; follow-ups such as "how did you measure that?" expose it at once, and it ends the interview in practice.
- **How it gets scored** — Interviewers write evidence against traits such as ownership, dealing with ambiguity, collaboration and learning, then argue your level. Signals that raise the score: scope, your own decision, a hard trade-off, honest reflection. Signals that lower it: blaming others, no result, vague "we", or a "failure" that is secretly a success.
### Build
- **Write and record eight stories** — For each write five bullets, not a script: context in one line, your responsibility, three actions with reasons, result, lesson. Record each in under three minutes, then listen and score 0-2 on: my role is clear, a real decision, measurable or honest result, true reflection. Rewrite any story below 6 of 8.
- **Story-question grid** — Make a table with your eight stories as rows and 20 common prompts as columns, such as "tell me about a time you missed a deadline". Mark which story fits. Every prompt needs at least one story, and no story should serve more than a third. Fill the gaps with new real examples.
### Prove
- Q: How do you answer when you have no matching experience?
  A: Say so briefly and offer the closest true example, naming the difference: "I have not managed a conflict at work, but on a college team...". Only then add how you would act. A hypothetical alone scores low; an invented story is worse.
- Q: "Tell me about yourself." What belongs in it?
  A: Around 90 seconds: what you do now, one or two pieces of work relevant to this role with outcomes, and why this role next. It is a guide to what you want them to ask about, not a reading of your resume.
- Q: Which failure should you choose?
  A: A real one with consequences where you were responsible, that you noticed or owned quickly, repaired, and changed a habit or process because of, with proof you applied the lesson later. Avoid disguised strengths and failures of basic honesty.
### Read
- [Amazon: How to use the STAR method](https://www.amazon.jobs/content/en/how-we-hire/interviewing-at-amazon) — the company's own preparation advice
- [Tech Interview Handbook: Behavioral interviews](https://www.techinterviewhandbook.org/behavioral-interview/) — free question lists and rubric

## Day 95: Behavioural 2: Amazon Principles, Googleyness, Conflict and Failure
Goal: Map your stories to what each company looks for and survive three layers of follow-up questions.
Time: 85

### Learn
- **Amazon Leadership Principles** — Each interviewer is usually given particular principles and asks for specific past examples. Prepare two stories each for Customer Obsession, Ownership, Dive Deep, Bias for Action, Deliver Results, and Have Backbone; Disagree and Commit. Dive Deep means you know the details: the actual query, the actual number. A "bar raiser" from another team joins to protect the hiring standard.
- **Google, Meta and others** — Google looks for comfort with ambiguity, collaboration, and helping others without credit, often called Googleyness. Meta asks about conflict, moving fast, feedback and growth. Read each company's current careers page first, since wording changes. Tune which part of the story you stress; never change the facts between companies.
- **Conflict stories that work** — Shape: what each side wanted and why it was reasonable, how you sought evidence (a prototype, data, a user), how it was decided, and how the relationship ended. If you lost, show that you committed fully. Avoid the villain story; if the other person sounds foolish, the interviewer doubts you.
- **The follow-up ladder** — Expect: "What exactly did you do?", "Which alternatives did you reject?", "What did your manager think?", "What would you do differently?", "What happened afterwards?". For your four strongest stories write true answers to all five. Failing at the second or third layer is the usual sign of a borrowed or inflated story.
### Build
- **Forty-minute grilling** — Ask a friend or an AI interviewer to pick five prompts: disagreed with your manager; decided with incomplete data; simplified something; received hard feedback; missed a commitment. For each they must ask at least three follow-ups. Score 1-4 on ownership, specific detail, reflection and brevity. Rewrite the weakest two stories and repeat them.
- **Questions to ask them** — Write six you truly care about, two each for an engineer, a manager and a recruiter. Examples: "What was the last incident and what changed afterwards?", "How do you decide what not to build?", "What would make you say after six months that this hire went well?". Avoid questions the careers page answers.
### Prove
- Q: "Tell me about a time you disagreed with your manager." What is being tested?
  A: Whether you raise concerns with evidence and respect, and then commit once a decision is made. Give the stakes, how you raised it privately, the data, the decision, and your behaviour after it, especially if it went against you.
- Q: The interviewer keeps interrupting with questions. Is that bad?
  A: Usually not. They are looking for specific evidence to write down, or saving you time. Answer the question directly in a sentence or two, then ask whether to continue. Do not go back and restart the prepared story.
- Q: How do you answer "What is your biggest weakness?"
  A: Name a real, relevant but not disqualifying one, an example of its cost, what you do about it now, and evidence of progress. "I work too hard" sounds evasive, while naming a core skill of the job without a plan ends the discussion.
### Read
- [Amazon: Leadership Principles](https://www.amazon.jobs/content/en/our-workplace/leadership-principles) — read the exact wording
- [Google Careers: How we hire](https://www.google.com/about/careers/applications/how-we-hire) — official process and expectations
- [Tech Interview Handbook: Behavioral questions](https://www.techinterviewhandbook.org/behavioral-interview-questions/) — prompts by company

## Day 96: Full Mock 5: Design a Hotel Booking Platform
Goal: Deliver a complete unseen design in 45 minutes and score yourself honestly.
Time: 120

### Learn
- **Prompt and timing** — "Design a hotel booking site such as Booking.com: search by city and dates, see prices, book a room." Do not look anything up. Plan: 0-6 requirements and numbers, 6-10 API and data, 10-22 high-level design, 22-40 two deep dives, 40-45 failures and summary. Set a visible timer and move on when each part ends.
- **Rubric out of 20** — Score 0-4 each: requirements (scoped, numbers used later); data and API (keys support the queries); design (every requirement traceable to boxes); depth (two mechanisms taken to level 3); communication (you led, gave trade-offs, checked in). 15 or more is a likely pass; below 12 repeat within a week. Write one quote as evidence for each score.
- **What a strong answer contains** — Read only after the mock. Inventory as `room_type_inventory(hotel_id, room_type_id, date, total, reserved)`, booked by a conditional update across every night in one transaction; a short hold while paying; an idempotency key; search on a separate index allowed to be slightly stale, re-checked at booking; overbooking as a configured percentage; cancellations and refunds by saga.
### Build
- **Run the mock** — Use a friend, a peer-mock site or an AI told: "Act as a senior interviewer, do not help, interrupt twice, push on consistency and on scale." Speak aloud and draw. Record it. Afterwards write the rubric scores, three moments of hesitation, and the single fix that would raise the score most.
- **Redo the weakest ten minutes** — Pick the lowest-scoring section and repeat only that part, aloud, with the recording on. Then compare the two versions. If the weakness was knowledge rather than delivery, note which earlier day covers it and put it on the list for Day 98.
### Prove
- Q: Two users book the last room for overlapping dates. What prevents both succeeding?
  A: One transaction updates every night's row with `reserved = reserved + 1 WHERE reserved < total`, taking rows in date order to avoid deadlock. If any night updates zero rows, roll back. The second user fails cleanly and sees alternatives.
- Q: Search shows a room that is gone when clicked. Acceptable?
  A: Yes, if handled. Search serves many reads from an index updated by events, so it can lag by seconds. The booking step always checks the source of truth. Reduce frustration by re-checking availability on the hotel page, before payment.
- Q: Payment succeeded but your service crashed before confirming. What then?
  A: The booking is still in a "payment pending" state with a stored payment key. A recovery job, or the provider's webhook, asks the provider for the outcome by that key, then confirms or refunds. The hold expires only after that check.
### Read
- [Excalidraw](https://excalidraw.com/) — free whiteboard close to what interviews use
- [Exponent peer mock interviews](https://www.tryexponent.com/practice) — practise with another candidate

## Day 97: Full Mock 6: Design a Collaborative Code Review Tool
Goal: Handle a product-style prompt with unclear scope, and lead the interviewer rather than follow.
Time: 120

### Learn
- **Prompt and timing** — "Design GitHub pull requests: open a change, view diffs, comment on lines, get approvals, merge." The scope is deliberately huge. Within 5 minutes, propose three core features and name what you leave out. Then 5 minutes of numbers and data, 12 of design, 18 of deep dives, 5 of wrap-up. Ask the interviewer to confirm the scope, then lead.
- **Curveballs to include** — Your partner must add two in the middle: "a repository has a 200,000-line diff", "a customer needs everything kept in the EU", "merges must run 40-minute tests first", or "comments must appear live". Respond by naming what changes in the design and what stays. Rebuilding everything, or ignoring the new demand, both lose points.
- **Strong answer checklist** — Read only after the mock. Tables `pull_request`, `revision(pr_id, base_sha, head_sha)`, `comment(pr_id, revision_id, path, line, thread_id)`, `check_run`. Diffs computed once per pair of commits and cached forever, since commits never change; huge diffs paged by file; comment positions remapped when new commits arrive; a merge queue testing combined changes; webhooks through an outbox; live updates by SSE.
### Build
- **Run it with a stranger or strict AI** — Same recording and 20-point rubric as Day 96, plus 4 points for leadership: you proposed the scope, chose the deep dives, watched the time, and absorbed both curveballs. Compare with Day 96 line by line. Write what improved, what did not, and which habit still costs you points.
- **One-page written summary** — In 15 minutes turn the design into a page a colleague could review: problem, numbers, diagram, two decisions with rejected options, risks. Writing exposes gaps that speaking hides, and several companies discuss a document like this in senior rounds.
### Prove
- Q: Why can the diff between two commits be cached forever?
  A: Commits are identified by a hash of their content, so a given pair always gives the same diff. The key is base hash, head hash and diff options. No invalidation is needed, only eviction by size. A new push creates a new key.
- Q: Two approved pull requests each pass tests but break the main branch together. Fix?
  A: Use a merge queue. Each change is tested on top of main plus the changes ahead of it, and lands only if that combination passes. Test several speculatively in parallel for speed; when one fails, remove it and retest those behind.
- Q: How do line comments survive a new commit?
  A: Store the comment against the original revision, path and line plus some surrounding text. For a new revision, use the diff to shift the line number. If the line was changed or deleted, mark the comment outdated but still show it in its original context.
### Read
- [GitHub Docs: Managing a merge queue](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue) — the real feature's behaviour
- [GitHub Engineering: How we built it](https://github.blog/engineering/) — architecture write-ups to compare with

## Day 98: Repair Your Weak Areas
Goal: Turn your mock scores into a targeted repair of the three topics most likely to fail you.
Time: 100

### Learn
- **Find the pattern in your scores** — List all six mock scores by rubric row, plus every Prove question you could not answer. Separate knowledge gaps (you did not know), recall gaps (you knew but froze) and delivery gaps (poor order or time). Each needs a different fix: re-study, repeated recall, or timed speaking. Choose three; attempting ten repairs none.
- **Repair method for a knowledge gap** — Explain the topic aloud for two minutes from memory, note where you stop, re-read only that part of the earlier day and one primary source, then explain it again. Build the smallest demonstration that shows the failure, such as two terminals producing a lost update. Repeat the explanation tonight and tomorrow morning.
- **The usual repeat offenders** — Check these even if you feel fine: isolation levels with a concrete anomaly, why quorum overlap is not the same as linearizable, cache invalidation races, exactly-once claims, hot partitions, Kafka rebalancing, saga compensation failures, and sizing arithmetic. These come up often in deep dives, and half-knowledge is easy to detect.
### Build
- **Three repair cycles of 25 minutes** — For each topic: 5 minutes blank-page recall, 10 minutes focused study, 5 minutes teaching aloud on a recording, 5 minutes answering three hard questions written by an AI or taken from the Prove sections. A topic is repaired only when you can teach it without pausing and give its failure mode and trade-off.
- **Cold redesign** — Select the case study you scored worst or remember least from Days 59-86. Draw it in 25 minutes with no notes, then compare with the checklist for that day. If you remember them all well, design one you never studied instead: Google Maps, live-stream chat, central log search or Gmail. Every missing item becomes one flash card. Review the cards before sleeping and once again before tomorrow's loop.
### Prove
- Q: Does R + W > N guarantee linearizable reads?
  A: No. Overlap means a read contacts some replica with the latest completed write, but concurrent or partly failed writes can make one read see the new value and a later read the old. Sloppy quorums break overlap too. Consensus, or careful read repair before returning, is needed.
- Q: In cache-aside, how can a stale value stay after an update?
  A: Reader misses and loads the old value; writer updates the database and deletes the key; reader then stores the old value. Fix with a short TTL as limit, versioned or compare-and-set writes, or leases that reject a fill issued before the delete.
- Q: Two transactions each check that another doctor is on call, then both go off call. Which anomaly, and the fix?
  A: Write skew: both read overlapping data and write different rows, so snapshot isolation allows it. Use serializable isolation with retries, lock the rows that were read with `SELECT ... FOR UPDATE`, or turn the rule into a constraint on one shared row.
### Read
- [PostgreSQL: Transaction isolation](https://www.postgresql.org/docs/current/transaction-iso.html) — the most frequently half-known topic
- [Martin Kleppmann: Distributed Systems lecture notes](https://www.cl.cam.ac.uk/teaching/2122/ConcDisSys/dist-sys-notes.pdf) — free, precise revision source

## Day 99: Full Loop Simulation
Goal: Complete four interview rounds in one sitting with the energy and focus of the real day.
Time: 240

### Learn
- **The loop plan** — 45 minutes coding (two unseen medium problems), 10 break, 45 minutes system design, 10 break, 30 minutes behavioural (three prompts with follow-ups), 10 break, 30 minutes AI or project deep dive. No phone, no music, camera on. Real loops are often split over days, but tiredness is exactly what this exercise trains.
- **Unseen design prompts** — Draw one at random: a calendar service with invitations and recurring events; a parcel tracking service with 50 courier partners; an online exam platform with 1M simultaneous starts; a coupon and promotions engine; a photo-printing order pipeline. Look at the prompt only when the timer starts.
- **Scoring the way a panel does** — For each round write a decision before any averaging: strong yes, yes, no, strong no, with two pieces of evidence. A panel looks for one clear strength and no serious concern; one very weak round can sink the rest. Your target is no "no" at all, with at least one "strong yes".
- **Recovering from a bad round** — You will probably misjudge how it went, and the next interviewer normally starts fresh. In the break: write one line about it, drink water, stand up, read your opening checklist, stop analysing. In a round where you are stuck, say what you know, state an assumption, and take the simplest version that works.
### Build
- **Run the loop and write the debrief** — Complete all four rounds and record them. Next, without listening back, write your expected scores; then replay about ten minutes of each round and score again. The difference tells you how far to trust your feelings on the real day. Finish with the top three fixes, each with a date.
### Prove
- Q: Your design round reaches 35 minutes and you have not done a deep dive. What do you do?
  A: Say it openly: "I want to use the remaining time on the riskiest part, which is X." Leave the diagram as it is, take one mechanism to depth with its failure mode, and keep two minutes to summarise the gaps you know about.
- Q: Recurring calendar events: store each occurrence or the rule?
  A: Store the rule (an RRULE with time zone) plus an exceptions table for edited or cancelled occurrences, and expand when reading a date range. Materialise only the coming weeks for reminders and free/busy search. Storing all occurrences fails for endless events and "edit all future".
- Q: One million students start an exam at 9:00:00. What do you prepare?
  A: Pre-download encrypted papers in the preceding hour at random times and release a tiny key at nine. Authenticate early, pre-scale, spread client polling, and save answers locally with idempotent background sync, so a brief server failure does not lose work.
### Read
- [Interviewing.io: Senior engineer's guide to system design interviews](https://interviewing.io/guides/system-design-interview) — free, realistic on expectations
- [Tech Interview Handbook: Best practice questions](https://www.techinterviewhandbook.org/best-practice-questions/) — source of unseen coding rounds

## Day 100: Final Checklist and Interview Plan
Goal: Leave with a proven toolkit, an honest readiness score and a plan for the next eight weeks.
Time: 90

### Learn
- **One-page playbook** — Write from memory: opening questions, the time plan, five latency and size numbers, the four-part trade-off answer, the failure walk, and your closing summary. This is what you review 15 minutes before an interview, instead of new material. If it does not fit on a page, you have not yet decided what matters.
- **Honest readiness check** — Ready means: two recent mocks at 15/20 or more with someone other than yourself, any case study drawn in 35 minutes, and five components explained to level 3. If not, plan two more weeks of mocks. No course can guarantee an offer; results also depend on openings, resume screening and chance, so plan for several attempts.
- **Keeping it without burning out** — Memory fades, so do one case study and one mock a week, plus two problems a day until you interview. Apply first to companies you care about slightly less, and use those loops as practice. Schedule the target companies close together so that offers can overlap, and write a debrief within an hour of every interview.
- **After the interviews** — Rejection commonly comes without detail; compare your debrief with the rubric and look for patterns over three loops, not one. When an offer comes, ask for it in writing, understand base, bonus, equity vesting and level, and negotiate politely using real competing offers only. Level often matters more than the first salary number.
### Build
- **Final cold design** — Choose any system you use daily that this track never covered. In 45 minutes design it alone, recorded, and score it with the 20-point rubric. Then play your Day 34 mock or read those notes. Write five sentences on what you can do now that you could not do then.
- **Eight-week calendar** — Put into your calendar: application dates, one mock per week with a named person, weekly review of two case studies, and rest days. Update your resume with the projects from the agent track, each with a measured result and a link. Ask three people for a referral today, with a short specific message.
### Prove
- Q: In two minutes, how do you open any system design interview?
  A: Restate the problem, propose two or three core features and what is out of scope, ask who uses it and at what scale, state the qualities that matter most (latency, consistency, availability), confirm, then compute only the numbers that will influence the design.
- Q: What separates a senior answer from a mid-level one?
  A: Leading the conversation, picking the genuinely hard parts, quantifying, choosing simple parts until numbers demand more, covering failure, operation and cost unasked, and stating what would change the decision. Knowing more product names is not the difference.
- Q: Design round tomorrow. What do you do tonight?
  A: Read the one-page playbook, draw one familiar design quickly for confidence, test your camera, drawing tool and internet, prepare two questions for the interviewer, and sleep. Learning a new topic tonight adds worry and very little usable knowledge.
### Read
- [AWS Builders' Library](https://aws.amazon.com/builders-library/) — keep reading one article a week
- [Tech Interview Handbook: Negotiation](https://www.techinterviewhandbook.org/negotiation/) — free and practical
- [Papers We Love](https://github.com/papers-we-love/papers-we-love) — for continued depth in distributed systems
