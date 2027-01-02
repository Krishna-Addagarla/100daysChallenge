# Phase: Interview Conversion
Outcome: You can perform under time pressure: drive an unseen design, defend trade-offs, tell strong behavioural stories, and know your remaining weak spots.

## Day 93: Trade-Off and Deep-Dive Drills
Goal: Answer any "why did you choose X?" in 60 seconds: decision, reason, cost, and what would change your mind.
Time: 80 minutes

### Learn
- **The four-part answer** — "I choose X because of R. It costs us C. I would switch to Y if Z." Five minutes for each topic today.
  - Example: "Cassandra, because we have 200,000 writes per second by a known key"
  - The cost: "no joins, and one table per question"
  - The switch: "with a few thousand writes per second, I would keep Postgres" (day 2)
  - The typical mistake: praising both sides, and never deciding
  Learn: [The Role of Trade-offs (Educative)](https://www.educative.io/blog/the-role-of-trade-offs-in-system-design-interview-answers) — "4. Make a justified decision" and "5. Mitigate the downside"
  Done: you can say all four parts about the database of your last mock.
- **Ten pairs to drill** — For each pair, first write the question that decides it. For hash or range: "Do we read ranges?"
  - Stores: SQL or NoSQL (day 20), hash or range partitioning (23)
  - Copies: strong or eventual consistency (35), cache-aside or write-through (7)
  - Calls: REST or gRPC (4), WebSocket or SSE (3), sync or queue (43)
  - Design: push or pull (59), monolith or services (49), batch or stream (47)
  Learn: [The Role of Trade-offs (Educative)](https://www.educative.io/blog/the-role-of-trade-offs-in-system-design-interview-answers) — "Sample Snippet: Using Trade-offs in a Design Walkthrough"
  Done: you have ten cards: the pair in front, the deciding question on the back.
- **Going three levels deep** — Interviewers often ask until you stop. So prepare three levels for the five components that you use most.
  - Level 1: "We use Kafka"
  - Level 2: "Partitioned by `user_id`, so each user's events stay in order"
  - Level 3: "A hot user overloads one partition. I split the key, and lose its order"
  - Don't name anything that you can't take to level 2
  Learn: [Kafka (Hello Interview)](https://www.hellointerview.com/learn/system-design/deep-dives/kafka) — "How can we handle hot partitions?"
  Done: you can say the three levels for Redis.
- **Failure walk** — Take each arrow of a drawing and ask: what if it is slow, down, doubled, out of order or full?
  - For each, say how you notice it, what users feel, and what you do
  - Start with the size of the damage, then the repair
  - In an interview, do it unasked in the last ten minutes
  - Don't know? Say so, then think aloud. Never bluff
  Learn: [Failure mode analysis (Microsoft)](https://learn.microsoft.com/en-us/azure/well-architected/reliability/failure-mode-analysis) — "Evaluate failure points in your flows" and "Plan mitigation strategies"
  Done: you can walk one arrow, from the API to the database, in one minute.

### Build
- **Sixty-second drill, recorded** — 30 minutes. Short answers need practice, because the first version is always too long.
  1. Mix the cards. Record an answer to all ten pairs, 60 seconds each, without notes.
  2. Score right after each. One point each: decision, requirement, cost, condition for a switch. Listen only if unsure.
  3. Repeat every answer below 3 points.
  4. Take two of your case studies. In 4 minutes each, write one line per arrow: failure, sign, reaction.
  Done: ten answers with 3 or 4 points, and two failure lists.
- **Component cheat sheets** — 28 minutes. Half a page each for Postgres, Redis, Kafka, Elasticsearch, and Cassandra or DynamoDB.
  1. Four minutes each, from memory: how it stores data, how it scales, what consistency it offers.
  2. Add a throughput that you measured or read, with its source. Then three failures, and when not to use it.
  3. Compare with your portal days or the official docs for 8 minutes. Mark mistakes in red.
  Done: five sheets, and the two with the most red are on your list for day 98.

### Prove
- Q: "Why not just use Postgres for this?" How do you respond?
  A: I take it seriously, because it is often right. I compare our load with one primary plus replicas, and name the limit we would hit: writes, data size, or kind of search. If none is near, I agree and simplify the design.
- Q: The interviewer says your choice is wrong. What now?
  A: I ask what worries them, repeat it, and test it against the requirements. If they are right, I change the design and say what else changes. If not, I explain calmly, with numbers. They want to see how I use new information.
- Q: How do you show depth without being asked?
  A: After the simple design, I name the two riskiest parts and offer one: "The hard part is a post by a star. Shall I go there?" That shows judgement and uses the time well.

### Read
- [The Follow-Up Questions (Mohammad Wasi, DEV)](https://dev.to/numb_code_07/the-follow-up-questions-that-decide-system-design-interviews-and-how-to-pre-empt-them-32n3) — "Family 5: The Justification Audit" and "Family 8: The Simplifier"
- [Marc Brooker's blog](https://brooker.co.za/blog/) — short essays on trade-offs by an engineer at AWS

## Day 94: Behavioural 1: Your STAR Story Bank
Goal: Collect eight true stories that answer most questions about how you work, each told in two to three minutes.
Time: 90 minutes

### Learn
- **STAR with the right weights** — "Tell me about a time when..." wants one true story, in an order that is easy to follow. Five minutes for each topic today.
  Word: STAR — situation, task, action, result: the four parts of a story
  - Our rule of thumb for 150 seconds: situation and task 30, action 90, result 30
  - Action: your steps, your reasons, and what you rejected
  - Result: a number if you have one, then what you learned
  - Say "I" for your work, and "we" only for the team
  Learn: [Preparing for behavioral interviews (Tech Interview Handbook)](https://www.techinterviewhandbook.org/behavioral-interview/) — "1. Learn the STAR answer format"
  Done: you can mark the four parts in the example on that page.
- **Eight stories to collect** — Write one real event beside each line. No long career? Studies, internships, open source and this challenge count.
  - Hardest technical problem. A failure that was your fault
  - Disagreement with a teammate or manager. Unclear requirements
  - Tight deadline with a compromise. Something you improved unasked
  - Helping or convincing others. Learning something fast
  Learn: [Preparing for behavioral interviews (Tech Interview Handbook)](https://www.techinterviewhandbook.org/behavioral-interview/) — "2. Organize your key stories"
  Done: you have eight events that really happened. A gap stays empty: never fill it with an invented one.
- **Numbers without inventing any** — A number makes a story easy to believe, but only a true one survives the next question.
  - Look for before and after: waiting time, errors, hours, users, tests, money
  - Google suggests: "Accomplished [X], as measured by [Y], by doing [Z]"
  - Not measured? Say so: "I didn't measure it, but the complaints stopped"
  - Expect "How did you measure that?"
  Learn: [Interviewing at Google (Google Careers)](https://www.google.com/about/careers/applications/interview-tips/) — "Focus on data"
  Done: each story has a true number with its source, or an honest "not measured".
- **How it gets scored** — Interviewers compare your story with the company's values. They also judge your level: how big was it, and how much was yours?
  - Helps: your own decision, a hard choice, honest reflection
  - Hurts: blaming others, no result, "we" everywhere
  - Also hurts: a "failure" that is secretly a success
  Learn: [Behavioral interview rubrics (Tech Interview Handbook)](https://www.techinterviewhandbook.org/behavioral-interview-rubrics/) — "How behavioral interviews are evaluated" and "Example questions and responses"
  Done: you can say what makes a conflict story junior or senior.

### Build
- **Write and record eight stories** — 57 minutes. Bullets, not a script: a text learned by heart sounds like one.
  1. Three minutes per story, five bullets: context, your responsibility, three actions with reasons, result, lesson.
  2. Record each in two to three minutes. Leave out names and secrets of employers.
  3. Right after each, give 0 to 2 points for: my role is clear, a real decision, honest result, true lesson.
  4. Listen to the two weakest, and change their bullets. Below 6 of 8 points? Record them again tomorrow.
  Done: every true story you have is recorded and scored. Gaps are marked as gaps.
- **Story-question grid** — 12 minutes. It shows which questions would still surprise you.
  1. Rows: your stories. Columns: 20 questions from the [question list](https://www.techinterviewhandbook.org/behavioral-interview-questions/), such as "a tight deadline".
  2. Mark every story that really fits.
  3. No mark? Look for another true event. One story with more than six marks? Find a second one.
  Done: each question has a story, or is on your list for tomorrow.

### Prove
- Q: How do you answer when you have no matching experience?
  A: I say so, and offer the closest true example: "I haven't had that at work, but in a student team..." Then I add how I would act. An idea alone is weak evidence, and an invented story is worse.
- Q: "Tell me about yourself." What belongs in it?
  A: About 90 seconds: what I do now, one or two pieces of work that fit this role, with their results, and why this role is next. It invites the questions I would like to get. It doesn't repeat my resume.
- Q: Which failure should you choose?
  A: A real one, with consequences, for which I was responsible. I noticed or admitted it quickly, repaired it, and changed a habit. Best is proof that the new habit helped later. I avoid hidden strengths, and failures of honesty.

### Read
- [Introducing yourself (Tech Interview Handbook)](https://www.techinterviewhandbook.org/self-introduction/) — "Make an elevator pitch", with examples

## Day 95: Behavioural 2: Amazon Principles, Googleyness, Conflict and Failure
Goal: Connect your stories with what each company looks for, and survive three follow-up questions in a row.
Time: 85 minutes

### Learn
- **Amazon Leadership Principles** — Amazon's 16 working rules. Each interviewer gets some of them, and asks for real examples. Five minutes.
  Word: Bar Raiser — a trained Amazon interviewer from another team, who protects the hiring standard
  - Two stories each: Customer Obsession, Ownership, Dive Deep, Bias for Action, Deliver Results
  - Two more for Have Backbone; Disagree and Commit. One story may serve twice
  - Dive Deep means details: the exact query, the exact number
  - Amazon's page (2 January 2027): two or three such questions per interviewer
  Learn: [Leadership Principles (Amazon)](https://atoz.amazon/en-us/discover/leadership-principles) — read these six
  Done: 12 fields, each with a true story or an honest gap.
- **Google, Meta and others** — Read each company's own page before you apply, because the wording changes. Five minutes.
  Word: Googleyness — a popular nickname for fitting Google's way of working. Its interview page doesn't use it today
  - Google (2 January 2027): unclear situations, teamwork, conflict, leading without the title
  - Netflix's memo: candour, which means open feedback, courage, "disagree then commit"
  - Meta's blog (October 2022): conflict, feedback, pushing an idea
  - Change which part you stress, never the facts
  Learn: [Interviewing at Google (Google Careers)](https://www.google.com/about/careers/applications/interview-tips/) — from "Demonstrate how you navigate complexity and ambiguity" to "Think about your leadership style"
  Done: you have one story for each of the four Google points.
- **Conflict stories that work** — A good one has no villain: two people wanted different things, both for good reasons. Five minutes.
  - What did each side want, and why was that sensible?
  - How did you look for proof: a test version, data, a user?
  - Who decided, and how did you work together afterwards?
  - You lost? Show that you really supported the decision
  Learn: [Conflict Stories 3 of 5 (Austen McDonald)](https://thebehavioral.substack.com/p/conflict-stories-3-of-5-actions-that) — the seven actions
  Done: you can tell the other side's view so fairly that they would agree.
- **The follow-up ladder** — After the story come the harder questions. True details are easy to remember, invented ones are not. Ten minutes.
  - What exactly did you do? What did you reject?
  - What did your manager or teacher think?
  - What would you do differently? What happened afterwards?
  Learn: [Follow-up Questions (AlgoMaster)](https://algomaster.io/learn/behavioral/follow-up-questions) — "The Four Main Types of Follow-up Questions". The rest is paid
  Done: for your four best stories, you have a few true words on each question.

### Build
- **Forty-minute grilling** — Ask a friend or an AI chat to play a strict interviewer. Alone? Draw the questions from cards.
  1. Five cards: disagreed with your manager, decided with missing data, simplified something, got hard feedback, missed a commitment.
  2. Three to four minutes each, recorded: the story, then three questions from the ladder, one after the other.
  3. Tell an AI: "Ask one question at a time. Don't help. Always ask for details." Don't name employers or people.
  4. Score 1 to 4 each: your responsibility, details, reflection, short answers. 10 minutes, with the recording.
  5. Improve the two weakest with true details, and repeat them.
  Done: five scores out of 16, and two stories that got better. Our target is 12.
- **Questions to ask them** — 15 minutes. You choose them too, so ask what you really want to know.
  1. Write two each for an engineer, a manager and a recruiter.
  2. Examples: "What was your last outage, and what changed?" "How do you decide what not to build?"
  3. Delete what the careers page already answers.
  Done: six questions on one card.

### Prove
- Q: "Tell me about a time you disagreed with your manager." What is being tested?
  A: If I raise doubts with proof and respect, and then support the decision. I say what was at stake, how I raised it, the data, the decision, and what I did afterwards, especially if it went against me.
- Q: The interviewer keeps interrupting with questions. Is that bad?
  A: Usually not. They need details for their notes, or want to save time. I answer in one or two sentences and ask if I should go on. I don't start the prepared story again.
- Q: How do you answer "What is your biggest weakness?"
  A: With a real one that doesn't rule me out, what it once cost, what I do about it, and a sign of progress. "I work too hard" sounds like an excuse. A missing core skill without a plan may end the talk.

### Read
- [Culture memo (Netflix)](https://jobs.netflix.com/culture) — how Netflix describes candour, freedom and the "keeper test"
- [What is an Amazon bar raiser? (Amazon, 2019)](https://www.aboutamazon.com/news/workplace/amazon-bar-raiser) — what this interviewer does
- [Questions to ask your interviewer (Tech Interview Handbook)](https://www.techinterviewhandbook.org/final-questions/) — a long list to choose from

## Day 96: Full Mock 5: Design a Hotel Booking Platform
Goal: Finish a complete design for an unseen task in 45 minutes, and score yourself honestly.
Time: 90 minutes

### Learn
- **Prompt and timing** — Read this 5 minutes before the mock. Don't open the third topic or the questions below yet.
  - The task: "Design a hotel booking site such as Booking.com. People search by city and dates, see prices, and book a room"
  - Minutes 0 to 6: questions and numbers. 6 to 10: API and tables
  - 10 to 22: the whole design. 22 to 40: two deep dives
  - 40 to 45: failures, and a summary in three sentences
  Learn: [Delivery Framework (Hello Interview)](https://www.hellointerview.com/learn/system-design/in-a-hurry/delivery) — only the headings. Its minutes differ a little from ours
  Done: an alarm is set for minutes 6, 10, 22 and 40.
- **Rubric out of 20** — The same five parts as on day 69, 0 to 4 points each, so you can compare.
  - Numbers that you used later. Tables whose keys answer the questions
  - Every requirement has its boxes. Two deep dives at level 3 (day 93)
  - Speaking: you led, gave trade-offs, and asked if they agree
  - One sentence that you really said proves each score
  - Our target: 15. Below 12, repeat this mock within a week
  Learn: [A Senior Engineer's Guide (interviewing.io)](https://interviewing.io/guides/system-design-interview) — "What your interviewer looks for, and what they don't"
  Done: the five parts are on your score sheet.
- **What a strong answer contains** — Open this only after the mock. The heart is one counter per night, not one per room.
  - 1 million bookings and 100 million searches a day: 12 and 1,200 per second
  - `room_type_inventory(hotel_id, room_type_id, date, total, reserved)`
  - One transaction counts up every night. A hold while paying, and an idempotency key
  - Search index: seconds old, checked again when booking
  - Overbooking as a percentage. Cancelling and refund by a saga (day 41)
  Learn: [Hotel Reservation System (ByteByteGo)](https://bytebytego.com/courses/system-design-interview/hotel-reservation-system) — "Improved data model" and "Concurrency issues"
  Done: you have marked each of these points that your drawing lacks.

### Build
- **Run the mock** — It works alone. Better is a friend, or an AI chat with voice as the interviewer.
  1. Write two cards: "Minute 25: two people act at the same moment. Show me that it stays correct." "Minute 35: ten times more traffic."
  2. With an AI, say instead: "Act as a strict senior interviewer. Don't help. Interrupt me twice, about correctness and about scale."
  3. Paper, a timer, a recorder. Read the task aloud, and talk all the time. Answer each card within two minutes.
  4. Stop at 45 minutes. Score yourself in 10, then open the third topic and compare for 10.
  5. Write down three moments when you hesitated, and the one repair that would bring the most points.
  6. Do this repair now, aloud, for 15 minutes. Put gaps in your knowledge on the list for day 98.
  Done: a score out of 20 beside those of Mocks 3 and 4, and one repair done.

### Prove
- Q: Two users book the last room for overlapping dates. What prevents both succeeding?
  A: One transaction locks the row of each night, in date order, so there is no deadlock. It adds 1 only where `reserved < total`. Fewer rows changed than nights? Roll back. The second user gets a clear "full" and other offers.
- Q: Search shows a room that is gone when clicked. Acceptable?
  A: Yes, if the booking step always checks the real counter. The search index serves many reads and may be seconds late. To annoy fewer people, I check again when the hotel page opens, before they type in their card.
- Q: Payment succeeded but your service crashed before confirming. What then?
  A: The booking is still `payment_pending`, with its payment key saved. A sweeper (day 75) or the provider's webhook finds out the result by this key. Then it confirms the booking or refunds. The hold may end only after this check.

### Read
- [Excalidraw](https://excalidraw.com/) — a free drawing board. Use it for a mock with another person
- [Peer mock interviews (Aced, formerly Exponent)](https://www.aced.io/practice) — practise with other candidates. Needs an account, and free users get a few per month

## Day 97: Full Mock 6: Design a Collaborative Code Review Tool
Goal: Handle a task that is far too big, and lead the interviewer instead of following.
Time: 90 minutes

### Learn
- **Prompt and timing** — Read this 5 minutes before the mock. Don't open the third topic or the questions below yet.
  Word: pull request — a proposed code change that others check before it is merged, so added to the main code
  - The task: "Design GitHub pull requests: open a change, view the differences, comment on lines, approve, merge"
  - Minutes 0 to 5: suggest three features, and say what you leave out
  - 5 to 10: numbers and tables. 10 to 22: design
  - 22 to 40: two deep dives. 40 to 45: failures and summary
  Learn: [A Senior Engineer's Guide (interviewing.io)](https://interviewing.io/guides/system-design-interview) — "Green Flag #3: Your role determines who should drive the focus and pace of the interview"
  Done: you can say your first sentence, which makes the task smaller.
- **Curveballs to include** — New wishes come in the middle. Say what changes in your design and what stays.
  Word: curveball — an unexpected question or new condition
  - Cards: "A change has 200,000 lines." "One customer's data must stay in the EU"
  - "Tests take 40 minutes before each merge." "Comments must appear live"
  - Write the four cards, but don't solve them
  - Don't rebuild everything, and don't ignore the wish
  Learn: [The Follow-Up Questions (Mohammad Wasi, DEV)](https://dev.to/numb_code_07/the-follow-up-questions-that-decide-system-design-interviews-and-how-to-pre-empt-them-32n3) — "Family 4: The Change Request"
  Done: four cards lie face down, with alarms at minutes 20 and 32.
- **Strong answer checklist** — Open this only after the mock. The trick: a commit (a saved version) never changes, so its diffs can be kept.
  Word: diff — the list of lines that differ between two versions. `sha` below is the ID of a commit
  - `pull_request`, `revision(pr_id, base_sha, head_sha)`, `comment(pr_id, revision_id, path, line, thread_id)`, `check_run`
  - Cache each diff by both commits. Load huge ones file by file
  - Move comments along when new commits arrive
  - Merge queue, webhooks through an outbox (day 42), live comments by SSE (day 3)
  Learn: [Code Review Platform (techinterview.org)](https://www.techinterview.org/post/3233462988/system-design-code-review-pull-request-platform/) — "Diff Computation" to "Merge Queue"
  Done: you have marked each point that your drawing lacks.

### Build
- **Run it with a stranger or strict AI** — Alone works too: the cards play the stranger. The rules are those of day 96.
  1. Mix the cards. Record yourself for 45 minutes, and turn one over at minutes 20 and 32.
  2. Each time, say in two minutes: what breaks, what changes, what stays. Then go back to your plan.
  3. Score the five parts of day 96, so 20 points.
  4. Then one point each for leading: you suggested the scope, chose the deep dives, watched the time, and handled both cards.
  5. Open the third topic and compare for 10 minutes. Then compare with day 96, line by line.
  6. Write down what got better, what didn't, and the habit that still costs points. Practise against it for 10 minutes.
  Done: a score out of 24, and one habit with a plan. Our target is 18.

### Prove
- Q: Why can the diff between two commits be cached forever?
  A: A commit's name is a hash of its content, so the same two commits always give the same diff. The key is both hashes plus the options. Nothing must be invalidated. I only delete old entries to save space. A new push makes a new key.
- Q: Two approved pull requests each pass tests but break the main branch together. Fix?
  A: A merge queue. It tests each change together with the main branch and all changes ahead of it. At 40 minutes per test, one after another allows only 36 merges a day. So several run in parallel. One fails? Remove it, and test those behind it again.
- Q: How do line comments survive a new commit?
  A: I save the comment with its revision, file, line, and some lines around it. For a new revision, the diff tells how far the line moved. If the line was changed or deleted, I mark the comment "outdated" and show it with the old code.

### Read
- [Managing a merge queue (GitHub)](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue) — "How merge queues work": compare with your answer
- [Repository limits (GitHub)](https://docs.github.com/en/repositories/creating-and-managing-repositories/repository-limits) — "Diff limits": how the real product treats huge changes

## Day 98: Repair Your Weak Areas
Goal: Use your mock scores to repair the one topic that would hurt you most. The full mock in the Agentic AI track is today's main work.
Time: 40 minutes

### Learn
- **Find the pattern in your scores** — Lay your six mocks side by side: days 34, 50, 69, 81, 96 and 97. Five minutes.
  - Count lost points by area. Days 34 and 50 had other parts: compare only topics
  - Add the gaps from days 93 to 97, and Prove questions you couldn't answer
  - Three kinds: never understood it, knew it but froze, or bad order and time
  - Choose one for today. Write down two more for after day 100
  Learn: [Introduction (Hello Interview)](https://www.hellointerview.com/learn/system-design/in-a-hurry/introduction) — "Assessment": the common ways to fail in each area
  Done: one sentence names your topic and its kind.
- **Repair method for a knowledge gap** — Explaining from memory shows exactly where your knowledge ends. Three minutes to read.
  - Never understood it? Learn only the missing part, then explain again
  - Froze? Recall it again and again, without learning more
  - Bad order? Practise aloud with a timer
  - Repeat tonight and tomorrow morning, one minute each
  Learn: [Spaced Practice (The Learning Scientists)](https://www.learningscientists.org/blog/2016/7/21-1) — "What should you do during these short learning sessions?"
  Done: two reminders are set in your phone.
- **The usual repeat offenders** — Topics that many people only half know. Say one sentence about each, in four minutes.
  - Write skew (day 17), and why a quorum isn't linearizable (22)
  - Late writes into the cache (8), hot partitions (23)
  - "Exactly once" (42), and what a Kafka rebalance stops (45)
  - A compensation that fails (41), and estimates without a calculator (2)
  Learn: [Transaction Isolation (PostgreSQL)](https://www.postgresql.org/docs/current/transaction-iso.html) — only the table "Transaction Isolation Levels" and the four words above it
  Done: each sentence has an example, or the topic is on your list.

### Build
- **One repair cycle of 25 minutes** — 25 minutes. Small and complete: recall, study, teach, answer. You end with a recording as proof, not only with a good feeling.
  1. Minutes 0 to 5: write all you know on an empty page. Mark where you stop.
  2. 5 to 15: read only this part, in the portal day and one official page.
  3. 15 to 20: explain it aloud, recorded, as if to a colleague. Include one failure and one trade-off.
  4. 20 to 25: answer three hard questions, from Prove or from an AI chat.
  5. This week, build the smallest demo of the failure, such as two terminals that lose an update.
  Done: you explained it without a long pause, and answered two of three questions. If not, repeat it tomorrow.

### Prove
- Q: Does R + W > N guarantee linearizable reads?
  A: No. While a write is running, one read can meet the new value, and a later read the old one. Writes that failed halfway do the same. Consensus solves it, or a read that first copies the newest value to a quorum.
- Q: In cache-aside, how can a stale value stay after an update?
  A: A reader misses and loads the old value. A writer changes the database and deletes the key. Then the reader stores the old value. A version number or a lease refuses this late store, and a short TTL limits the damage.
- Q: Two transactions each check that another doctor is on call, then both go off call. Which anomaly, and the fix?
  A: Write skew. Both read the same rows, but change different ones, so snapshot isolation allows it. I use serializable with retries, or lock the rows that I read with `SELECT ... FOR UPDATE`.

### Read
- [Distributed Systems notes (Martin Kleppmann, PDF)](https://www.cl.cam.ac.uk/teaching/2122/ConcDisSys/dist-sys-notes.pdf) — only the chapter on your topic

## Day 99: Full Loop Simulation
Goal: Do four interview rounds in one sitting, with the energy of the real day.
Time: 240 minutes

### Learn
- **The loop plan** — Coding 45 minutes, system design 45, behavioural 30, project 30, with breaks of 10. First read this and the last topic, 10 minutes.
  - Amazon's page (2 January 2027): four interviews of 55 minutes
  - interviewing.io reports about eight at Netflix, and says you may ask for two days
  - Your recruiter knows your real plan: ask
  - No phone, no music, no AI help, camera on
  Learn: [Guide to Netflix Interviews (interviewing.io)](https://interviewing.io/guides/hiring-process/netflix) — "Step 4: Onsite"
  Done: timers, paper and recorder are ready.
- **Unseen design prompts** — Stop reading here until minute 55 of the loop. Then roll a die and take that task. A 6? Roll again.
  - 1: a calendar with invitations and repeated events. 2: lending e-books for 3,000 libraries
  - 3: an online exam that 1 million students start together
  - 4: coupons and discounts for a shop. 5: printing photos, from upload to parcel
  Learn: [Problem breakdowns (Hello Interview)](https://www.hellointerview.com/learn/system-design/in-a-hurry/problem-breakdowns) — after the loop, open the solved task that is closest to yours
  Done: you designed one task in 45 minutes, without a second roll.
- **Scoring the way a panel does** — First a decision for each round, with two proofs. No average: one very weak round can sink the others.
  Word: panel — all your interviewers together
  - Our scale: strong yes, yes, no, strong no
  - interviewing.io quotes a Google interviewer: five times "leaning hire" often ends in a no
  - Your target: no "no", and one "strong yes"
  Learn: [Guide to Google Interviews (interviewing.io)](https://interviewing.io/guides/hiring-process/google) — "How Google makes hiring decisions"
  Done: four decisions, each with two sentences that you really said.
- **Recovering from a bad round** — You often misjudge your own round, and the next interviewer usually starts fresh.
  - Stuck? Say what you know, state an assumption, and take the simplest version that works
  - In the break: write one line, drink water, stand up, read your card (day 13)
  - Then stop thinking about it
  Learn: [How to Recover from a Bombed Round (techinterview.org)](https://www.techinterview.org/post/3233474685/recover-from-bombed-interview-round/) — "In-Round Recovery"
  Done: one rescue sentence is on your card.

### Build
- **Run the loop and write the debrief** — 210 minutes, after the 40-minute warm-up of the DSA track. Everything here works alone.
  1. Minutes 0 to 45: LeetCode 1376 and 1658, in a plain editor, aloud. Open them only now.
  2. 55 to 100: the design task. 110 to 140: three random questions from day 94's list, with follow-ups from day 95.
  3. 150 to 180: one project in 10 minutes. Then ask yourself: why this way, what failed, what at ten times the users?
  4. Without listening, write the four decisions. 5 minutes.
  5. Replay 5 minutes of each round, and decide again. Was your feeling too kind or too hard?
  6. Write the three most important repairs, each with a date. 5 minutes.
  Done: four recordings, eight decisions and three repairs.

### Prove
- Q: Your design round reaches 35 minutes and you have not done a deep dive. What do you do?
  A: I say it: "I want to use the rest for the riskiest part, which is X." I leave the drawing, explain one mechanism and how it fails, and keep two minutes for the gaps that I know.
- Q: Recurring calendar events: store each occurrence or the rule?
  A: The rule with its time zone, plus a table of changed or cancelled dates. I calculate the dates when somebody opens a week. Only the next weeks are saved as rows, for reminders and free times. Endless events would never fit as rows.
- Q: One million students start an exam at 9:00:00. What do you prepare?
  A: 1 MB each within ten seconds would be 100 GB per second. So devices load the encrypted paper in the hour before, at random times. At nine they only need a tiny key. Answers are saved on the device and sent repeatedly, without doubles.

### Read
- [RRULEs in Calendar Events (Nylas)](https://www.nylas.com/blog/calendar-events-rrules/) — after the loop: "Exceptions to the rule". An RRULE is the standard text for a repeating date
- [Coding interview rubrics (Tech Interview Handbook)](https://www.techinterviewhandbook.org/coding-interview-rubrics/) — for the coding round

## Day 100: Final Checklist and Interview Plan
Goal: Finish with a one-page summary, an honest answer to "Am I ready?", and a plan for the next eight weeks.
Time: 90 minutes

### Learn
- **One-page playbook** — Write it from memory in 10 minutes. You read this page 15 minutes before an interview, and nothing new.
  Word: playbook — your fixed steps for a situation
  - Your opening questions and the minutes of each part
  - Five numbers for time and size (day 2)
  - The four-part answer and the failure walk (day 93)
  - Your closing summary in three sentences
  Learn: [System Design Primer (GitHub)](https://github.com/donnemartin/system-design-primer) — "Latency numbers every programmer should know", to check your five numbers
  Done: all of it fits on one page.
- **Honest readiness check** — Four minutes. This is our rule of thumb, and no course can promise an offer.
  - Two recent mocks with 15 of 20, scored by another person or a strict AI
  - Any case study drawn in 35 minutes
  - Five parts of a system explained to level 3 (day 93)
  - Something missing? Two more weeks of mocks. Luck counts too: plan several attempts
  Learn: [What is Expected at Each Level (Hello Interview)](https://www.hellointerview.com/blog/the-system-design-interview-what-is-expected-at-each-level) — "Depth" and "Proactiveness", for your level
  Done: three times yes or no, each with a proof.
- **Keeping it without burning out** — Four minutes. Each week: one mock, two old case studies, a real day of rest, and the coding plan of the DSA track.
  - Practise with companies you care less about. Then your favourites, close together
  - Google (2 January 2027): at most three applications in 30 days
  - After a rejection there, usually wait a year for the same kind of role
  - After each interview, write notes within an hour
  Learn: [How we hire (Google Careers)](https://www.google.com/about/careers/applications/how-we-hire/) — "Apply online" and the questions at the end
  Done: your companies stand in three groups: first, later, last.
- **After the interviews** — Four minutes. A rejection often comes without reasons, so your own notes are the best source.
  Word: equity — shares of the company as part of the pay, usually handed out over years
  - Look for patterns over three loops, not one
  - An offer: ask for it in writing, with base pay, bonus, equity and level
  - Negotiate politely, and only with offers that really exist
  - Ask about the level too: later pay depends on it
  Learn: [Negotiation (Tech Interview Handbook)](https://www.techinterviewhandbook.org/negotiation/) — only "Always negotiate". The rest recommends paid services
  Done: you can say one polite sentence that asks for more.

### Build
- **Final cold design** — 55 minutes. Cold means without preparation: no notes, no similar solution, only the name of a product.
  1. Choose a product that you use daily and that this track never covered, such as a language app.
  2. Design it alone in 45 minutes, recorded, with the times of day 96.
  3. Score it in 5 minutes, out of 20.
  4. Then listen to two minutes of your mock from day 34, or read its notes.
  5. Write five sentences: "Now I can..., and on day 34 I couldn't."
  Done: a score and five true sentences.
- **Eight-week calendar** — 13 minutes. A plan helps only if it is in your calendar, and small enough that you really do it.
  1. Enter one mock per week, with a name beside it: a friend, a peer or an AI.
  2. Enter two case studies to repeat each week, your three repairs from day 99, and days of rest.
  3. Enter the dates of your applications. Use the list of companies from Agentic AI, day 100.
  4. On your resume, each project gets a true result with its source, and a link.
  5. Write three short messages that ask for a referral, so a recommendation. Name the job, and send them today.
  Done: eight weeks are planned, and three messages are sent.

### Prove
- Q: In two minutes, how do you open any system design interview?
  A: I repeat the task, suggest two or three features, and say what I leave out. I ask who uses it, how many, and what matters most: speed, correctness or availability. I check that they agree. Then I calculate only what changes the design.
- Q: What separates a senior answer from a mid-level one?
  A: Seniors lead, find the hard parts themselves, and use numbers. They keep it simple until a number demands more, and cover failures, running it, and cost without being asked. They say what would change their mind. More product names don't make it senior.
- Q: Design round tomorrow. What do you do tonight?
  A: I read my one page, and quickly draw one design that I know. I test camera, drawing tool and internet, prepare two questions, and sleep. A new topic tonight brings worry, and hardly any knowledge.

### Read
- [Builders' Library (AWS)](https://builder.aws.com/learn/topics/builders-library) — one article a week keeps you fresh
- [Papers We Love (GitHub)](https://github.com/papers-we-love/papers-we-love) — for more depth in distributed systems

