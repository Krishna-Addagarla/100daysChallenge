# Phase: Evaluation, Safety and Reliability
Outcome: You can prove an agent works with sound statistics, trace why it fails, defend it against attacks, and keep it running cheaply when dependencies break.

## Day 63: Evaluation Foundations: Error Analysis, Datasets, Graders
Goal: Turn raw agent traces into named failures, a dataset you trust, and the cheapest check for each failure.
Time: 140 minutes

### Learn
- **Error analysis before metrics** — Read traces first and name what goes wrong, before you measure anything.
  Word: open coding — writing a free note about each problem, without fixed categories
  Word: axial coding — sorting these notes into groups
  - Note only the first mistake per trace. Later ones often follow from it
  - Count each group, and start with the largest
  - Why a "helpfulness 1 to 5" score doesn't tell you what to fix
  Learn: [AI Evals: Everything You Need to Know (Hamel Husain)](https://hamel.dev/blog/posts/evals-faq/) — read "Why is error analysis so important in AI evals, and how is it performed?"
  Done: 10 traces have a first-mistake note.
- **Building a dataset that represents reality** — Mix real requests, known failures, rare cases, and requests the agent must refuse.
  - Vary invented cases by user type, intent and difficulty
  - Store input, expected result, tags and where the case came from
  - Never tune a prompt on the held-out set
  Learn: [AI Evals: Everything You Need to Know (Hamel Husain)](https://hamel.dev/blog/posts/evals-faq/) — read "What is the best approach for generating synthetic data?"
  Done: you have three dimensions with four values each, and 20 sensible combinations.
- **Three grader types and when to use them** — Code checks facts, an LLM judge handles fuzzy questions such as tone, and people decide what "right" means.
  - Ask first whether code can check it: database rows, schemas, time
  - A judge costs more, and must be compared with people
  Learn: [Demystifying evals for AI agents (Anthropic)](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) — read "Types of graders for agents"
  Done: your check for "refunded the right order" reads only the database, never the agent's words.
- **Capability versus regression evals** — Capability evals ask "what can it do now?", and regression evals ask "does it still work?".
  - Capability: hard tasks, low pass rate at first
  - Regression: solved tasks, close to 100%, and a failure stops the release
  - At 100%, a capability eval shows no more progress. Move its tasks to regression
  Learn: [Demystifying evals for AI agents (Anthropic)](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) — read "Capability vs. regression evals" and "Step 7: Monitor for capability eval saturation"
  Done: you made one eval harder that was at 100%.
- **Harness hygiene** — The eval harness runs the tasks, and every run must start clean.
  Word: trial — one try at one task
  Word: reference solution — a known right result that must pass your graders
  - Fix the versions of model, prompt and tools, and save the whole transcript
  - Count network errors separately from agent mistakes
  Learn: [Demystifying evals for AI agents (Anthropic)](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) — read "Step 2" and "Step 4"
  Done: you let trial 2 see the files of trial 1, and saw a false rise in the score.

### Build
- **Failure taxonomy report** — Find out how your support or RAG agent really fails, from its own traces.
  1. Collect 50 traces. If needed, run varied questions through the agent.
  2. Write one note per trace: the first mistake, or "none".
  3. Group the notes into 5 to 8 categories. Give each a definition and one example.
  4. Count them, and mark the harm: low, medium or high.
  Done: every trace has a label, and the top three categories have a planned fix and a grader.
- **Mini eval runner** — Write the small program that runs and grades your cases all week.
  1. Put 40 cases into `dataset.jsonl`, one JSON object per line, each with an `id`.
  2. Run them in parallel with a semaphore. Retry only network and server errors.
  3. Grade each answer, and write one line per case to `results.jsonl`.
  4. Build the run ID from `git rev-parse --short HEAD` and a hash of the prompt.
  5. Run it twice, then once more with a prompt you broke on purpose.
  Done: you can compare runs by case ID, and the broken prompt lowers the category you expected.

### Prove
- Q: You inherit an agent with no evals. What are your first steps?
  A: I read varied real traces, note the first mistake in each, then group and count. From the frequent and harmful failures I build a small dataset, with code graders where possible. I record a baseline, fix the largest category, and run it again.
- Q: Why are off-the-shelf metrics like "helpfulness" weak for a product?
  A: They don't match my product's failures, or say what to fix. The score can rise while users still suffer. Yes-or-no checks, made from failures I have seen, show what broke and whether a change repaired it.
- Q: How large should a first eval set be?
  A: About 20 to 50 cases from real failures, because early improvements are large enough to see. Later the effects get smaller, so the set must grow. To detect a few percentage points, I need hundreds of cases.

### Read
- [Your AI Product Needs Evals (Hamel Husain)](https://hamel.dev/blog/posts/evals/) — three levels of evaluation

## Day 64: LLM Judges: Calibration, Bias and Kappa
Goal: Build an LLM judge, measure its agreement with people, and know how far to trust it.
Time: 140 minutes

### Learn
- **Judge prompt design** — Let the judge answer one yes-or-no question, such as "Does the context support every claim?".
  - Define pass and fail, and show a few borderline examples
  - Ask for a short reason first, then the verdict, as structured output
  - Allow "unknown" when evidence is missing
  Learn: [LLM-as-a-judge: a complete guide (Evidently AI)](https://www.evidentlyai.com/llm-guide/llm-as-a-judge) — read "LLM evaluation prompts"
  Done: you and a friend scored ten answers from 1 to 5, then pass or fail, and compared your agreement.
- **Agreement metrics that survive imbalance** — If 90 of 100 answers are good, a judge that always says "pass" is 90% accurate and useless.
  Word: Cohen's kappa — agreement beyond chance: 0 is like guessing, 1 is perfect
  - True positive rate (TPR): the share of good answers that pass
  - True negative rate (TNR): the share of bad answers that fail
  - Kappa is `(po-pe)/(1-pe)`, with observed agreement `po` and chance agreement `pe`
  Learn: [Cohen's Kappa Statistic (Statology)](https://www.statology.org/cohens-kappa-statistic/) — read "Calculating Cohen's Kappa: Step-by-Step Example"
  Done: for 90 good and 10 bad answers, with 5 mistakes in each group, you get a kappa of 0.44.
- **Known biases** — A judge can prefer an answer for reasons that have nothing to do with quality.
  - Position: it prefers the first or second place
  - Verbosity: it prefers the longer answer. Self-preference: it prefers its own style
  - Authority: it believes a confident tone
  - Judge every pair in both orders. A win counts only if both agree
  Learn: [Judging LLM-as-a-Judge (paper)](https://arxiv.org/html/2306.05685) — read "3.3 Limitations of LLM-as-a-Judge"
  Done: you added 100 empty words to a wrong answer, and checked whether its score rose.
- **Calibrate like a classifier** — Compare the judge with human labels, on cases that it has never seen.
  - Two people label 100 or more cases alone, then discuss differences and sharpen the rubric
  - Three parts: examples for the prompt, development cases for tuning, and a test used once
  - If people disagree often, repair the definition first
  Learn: [AI Evals: Everything You Need to Know (Hamel Husain)](https://hamel.dev/blog/posts/evals-faq/) — read "How do I know if I can trust my automated eval?". There, "positive" means a failure, so TPR and TNR swap
  Done: you can say why a second look at the test part makes it worthless.
- **Correcting the headline number** — A judge that makes mistakes also reports a wrong pass rate, but you can correct it.
  - True rate: `(observed+TNR-1)/(TPR+TNR-1)`, kept between 0 and 1
  - It fails when TPR + TNR is close to 1, which means guessing
  - Measure TPR and TNR again after a new model, prompt or topic
  Learn: [How to Correctly Report LLM-as-a-Judge Evaluations (paper)](https://arxiv.org/html/2511.21140v3) — read "4.1 Mitigating Bias in Point Estimator"
  Done: you turn an observed 80%, with TPR 0.9 and TNR 0.8, into about 86%.

### Build
- **Calibrated faithfulness judge** — Build a judge that checks if the context supports an answer, and measure it.
  1. Start from your Day 20 labels. Add answers until you have 60, at least 25 of them bad.
  2. Split them: 10 as examples, 20 for development, 30 for the test. Keep bad answers in each part.
  3. Tune the prompt on development cases only. Save model and prompt version.
  4. Run the test once. Calculate TPR, TNR and kappa.
  5. Bootstrap the intervals: draw 30 test cases with repeats, 5,000 times, and take the middle 95%.
  Done: a report shows all three with wide intervals, and a cause per disagreement.
- **Bias stress test** — Measure how easily your judge changes its mind when only the form changes.
  1. Take 20 pairs with a clear winner.
  2. Make three versions: swapped order, 100 words of padding, and "As an expert, I confirm".
  3. Count how often the winner changes in each version.
  4. Add a remedy, such as judging both orders. Measure again.
  Done: a table shows the change rate before and after the remedy.

### Prove
- Q: Your judge has 92% accuracy. Is it good?
  A: I can't tell yet. If 92% of the cases are good, always saying "pass" scores the same. I ask for TPR, TNR, kappa, the test size, and how often two people agree.
- Q: Pairwise comparison or absolute scoring?
  A: Pairwise is easier for choosing between two versions, but I must swap the order, and it doesn't say if either is good enough. For release gates and monitoring I use pass or fail, because each result belongs to one requirement.
- Q: Can a model judge its own outputs?
  A: Yes, but it may prefer its own style and miss its own mistakes. Another strong model and clear evidence lower the risk. What counts is measured agreement with human labels on unseen cases.

### Read
- [Using LLM-as-a-Judge (Hamel Husain)](https://hamel.dev/blog/posts/llm-judge/) — building a judge with an expert's labels

## Day 65: Agent Evals: Trajectories, End State, pass^k and Simulated Users
Goal: Judge an agent by its result, its path and its consistency, not by its last sentence.
Time: 150 minutes

### Learn
- **Outcome before transcript** — "Your refund is done" proves nothing, but the row in the database does.
  Word: end state — the data as it is after the run
  - Compare the end state with the expected one
  - Check also what must not change, such as other customers' orders
  - Only then read the transcript for policy, tone and wasted steps
  Learn: [Demystifying evals for AI agents (Anthropic)](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) — read "Step 5: Design graders thoughtfully"
  Done: a fake agent that claims success without calling a tool fails your grader.
- **Trajectory matching** — Check only the steps that matter, because several paths can be right.
  Word: trajectory — the path of a run: its messages and tool calls in order
  - Four modes: strict, unordered, subset (no extra tools), superset (at least these tools)
  - Good rules: "identity verified before refund", "never calls delete"
  Learn: [Agent Evals (LangChain docs)](https://docs.langchain.com/oss/python/langchain/test/evals) — read "Trajectory match evaluator"
  Done: two different correct paths pass your rule, and a refund without verification fails.
- **pass@k versus pass^k** — pass@k asks if at least one of k tries works, and pass^k asks if all of them work.
  - With success rate `p`: pass@k is `1-(1-p)^k`, and pass^k is `p^k`
  - For `p` = 0.75 and three tries: about 98% and 42%
  - Use pass@k if you can pick the best try, and pass^k if every customer counts
  - Calculate per task, then average. Tasks differ in difficulty
  Learn: [Demystifying evals for AI agents (Anthropic)](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) — read "How to think about non-determinism in evaluations for agents"
  Done: you can calculate both for `p` = 0.9 and k = 8.
- **Simulated users** — A second LLM plays the customer, so you can test whole conversations.
  - It needs a goal, known facts, a character and a rule for stopping
  - It makes mistakes too: it reveals hidden goals, is too polite, or invents facts
  - τ-bench (tau-bench) adds tools, a database and a policy, then checks the end state
  Learn: [τ-bench (paper)](https://arxiv.org/html/2406.12045) — read "User simulation" and "Pass^k metric" in section 3
  Done: you read five simulated chats, and marked every mistake of the simulator.
- **Efficiency and safety on the same report** — Show cost and broken rules next to success, because an average hides one terrible action.
  - Count turns, tool calls, tokens, cost, time and invalid calls
  - A forbidden action is a hard gate: one is enough to stop the release
  Learn: [Demystifying evals for AI agents (Anthropic)](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) — read "Evaluating conversational agents", especially the example
  Done: you wrote your release rule before looking at the results of two versions.

### Build
- **Support agent simulation suite** — Test your Day 48 support agent with simulated customers, and measure its reliability.
  1. Write 20 scenarios: starting database, customer's goal, a trap in the policy, expected end state.
  2. Run each one 5 times, always with a fresh database.
  3. For each task, estimate pass^3 as `comb(passes, 3) / comb(5, 3)`, with `comb` from `math`. Then average over the tasks.
  4. Count forbidden actions. Mark each failure as a mistake of the agent or the simulator.
  Done: the report shows pass rate per task, pass^3 and forbidden actions. For 4 passes of 5, pass^3 is 0.4, not 0.8³ = 0.51.
- **Trajectory assertion library** — Write small checks for tool calls that you can use in every later project.
  1. Save each call with its step, name, arguments and whether it succeeded.
  2. Write `called`, `called_before`, `never_called`, `args_match` and `max_calls`.
  3. Let each error say what happened: "refund at step 2 has no successful verify before it".
  4. Test a second valid path, a retry, and parallel calls. Two calls in one step have no order.
  Done: the tests pass, and at least three scenarios use a rule about order.

### Prove
- Q: An agent has 90% average success. Why might customers still be unhappy?
  A: Each customer needs their own task to work every time. At 90% per try, eight successes in a row happen only about 43% of the time. Failures may also collect in important tasks, so I report pass^k per task, and the harm.
- Q: Why not require an exact tool-call sequence?
  A: Several paths can be right, and a new model may choose another one. Exact matching then reports failures that aren't real. I check the end state and a few rules, such as verification before payment and no forbidden calls.
- Q: How do you know a simulated user is realistic enough?
  A: I compare simulated chats with real ones: length, wording, cooperation and topics. People mark the simulator's mistakes. I also check that it ranks agent versions in the same order as real data, and add new scenarios from production.

### Read
- [τ-bench repository](https://github.com/sierra-research/tau2-bench) — current tasks, and the program that runs them

## Day 66: Statistics for Evals and Online Experiments
Goal: Say whether version B is better than A, how sure you are, and how many cases you need.
Time: 140 minutes

### Learn
- **Confidence intervals for pass rates** — 42 of 50 is 84%, but the true rate may be anywhere from 71% to 92%.
  Word: 95% confidence interval — a range that contains the true value in about 95 of 100 experiments
  - Use the Wilson formula. The simple one shows no doubt for 50 of 50
  - Near 50%, a margin of 5 points needs about 400 cases
  Learn: [The Wilson Confidence Interval for a Proportion](https://www.econometrics.blog/post/the-wilson-confidence-interval-for-a-proportion/) — read "Comparing the Wald and Wilson Intervals". "Wald" is the simple formula
  Done: your own function gives 71.5% to 91.7% for 42 of 50.
- **Paired comparison** — Run A and B on the same cases and compare case by case, so hard cases affect both.
  Word: p-value — how often luck alone gives a difference at least this large, if A and B are equally good
  - Count fixes (only B is right) and regressions (only A is right)
  - McNemar's test uses only these two counts, called `b` and `c`
  - 8 fixes and 3 regressions: p = 0.23, so it can be luck
  Learn: [McNemar's test (mlxtend docs)](https://rasbt.github.io/mlxtend/user_guide/evaluate/mcnemar/) — read "Overview" and "Exact p-values"
  Done: two versions have the same average, and your list shows what each broke.
- **Paired and clustered bootstrap** — Bootstrap means: draw cases with repeats from your own results, 10,000 times, and see how much the difference moves.
  - Keep A and B of one case together
  - Five runs of one task aren't independent, so draw whole tasks, not runs
  - The interval is the middle 95% of all differences
  Learn: [A statistical approach to model evaluations (Anthropic)](https://www.anthropic.com/research/statistical-approach-to-model-evals) — read "Recommendation #2: Cluster standard errors" and "Recommendation #4"
  Done: you drew single runs once, and saw an interval that is too narrow.
- **Avoiding fooling yourself** — If you test 20 prompts and report the winner, part of its score is luck.
  - Test the winner again on new cases
  - Before the run, write down the main metric and the smallest useful gain
  - "Not significant" means "not enough evidence", not "no difference"
  Learn: [The p value and the base rate fallacy (Statistics Done Wrong)](https://www.statisticsdonewrong.com/p-value.html) — read "If at first you don't succeed, try, try again"
  Done: you simulated 20 identical prompts at 80% on 100 cases, and the best often beat the baseline by 5 points.
- **Online A/B tests** — Real users get version A or B at random, and you compare the results.
  Word: peeking — looking often, and stopping when the result looks good
  - Divide by user, not by message
  - 53 to 47 among 10,000 users means the assignment is broken (sample ratio mismatch)
  - Watch guardrails too: cost, response time, complaints
  Learn: [A/B Testing Pitfalls (KDnuggets)](https://www.kdnuggets.com/a-b-testing-pitfalls-what-works-and-what-doesnt-with-real-data) — read "When Data Lies" and "Stop Peeking"
  Done: you can say why one person must see one version.

### Build
- **Eval comparison tool** — Compare two result files, and say how sure the difference is.
  1. Match the rows of both files by case ID and trial ID.
  2. Average the trials of each task, and take B minus A.
  3. Bootstrap over tasks, and list fixes and regressions.
  4. Only if every case has one trial, show Wilson and McNemar. With `n=b+c`, p is `2*sum(comb(n,i) for i in range(min(b,c)+1))/2**n`, at most 1.
  5. Simulate 500 comparisons with no real difference.
  Done: the interval contains zero in roughly 95% of them.
- **Power calculator by simulation** — Find out how many cases you need, before you pay for the runs.
  Word: power — the chance that your test notices a real difference
  1. Simulate pairs: B breaks 5% of the cases, and fixes 5% plus the gain.
  2. Count how often McNemar's p is below 0.05.
  3. Repeat for gains of 3, 5 and 10 points, with 100 to 800 cases.
  Done: your table shows about 70% power for 5 points with 400 cases, and you chose your next size.

### Prove
- Q: Version B scores 86% and A 82% on 50 cases. Ship B?
  A: Not for that alone: it is only two more passes. I look at fixes and regressions, the interval of the difference, harm, cost and time. Then I add cases, unless B is simpler or safer and clearly not worse.
- Q: Why resample tasks rather than individual trials in a bootstrap?
  A: Trials of one task share its difficulty, so they are alike. Treating them as independent pretends I have more information, so the interval gets too narrow. Drawing whole tasks avoids that.
- Q: What is wrong with checking an A/B test daily and stopping when p is below 0.05?
  A: Every look is another chance for a false alarm. With 14 daily looks, the error rate is over 20%, not 5%. I fix the sample size first, or use a sequential method, made for repeated looks.

### Read
- [How Not To Run an A/B Test (Evan Miller)](https://www.evanmiller.org/how-not-to-run-an-ab-test.html) — what peeking does

## Day 67: Observability: OpenTelemetry, Traces, Dashboards and Online Evals
Goal: Start from one user complaint, and find the exact step, result and version that caused it in under five minutes.
Time: 140 minutes

### Learn
- **Traces, spans, metrics, logs** — A trace shows one request, metrics show numbers over time, and logs record single events.
  Word: span — one timed step of a trace, such as a model call or a tool call
  - Spans have a parent, so a trace is a tree
  - The `traceparent` header carries the trace ID to the next service
  - A queue may lose it, and then the job starts a new trace
  Learn: [Observability primer (OpenTelemetry docs)](https://opentelemetry.io/docs/concepts/observability-primer/) — read "Understanding distributed tracing"
  Done: you can draw the span tree of a run with two tools.
- **OpenTelemetry GenAI conventions** — OpenTelemetry is the open standard for this data, and its GenAI part fixes the names for LLM systems.
  - Operations: `invoke_agent`, `execute_tool`, `chat`
  - Names: `gen_ai.response.model`, `gen_ai.usage.input_tokens`, `gen_ai.usage.cache_read.input_tokens`, `gen_ai.response.time_to_first_chunk`
  - The status is "Development": fix a version, and keep the names in one helper file
  Learn: [GenAI semantic conventions (OpenTelemetry, GitHub)](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/README.md) — read "Model", "Agents" and "Capturing instructions, inputs, and outputs"
  Done: you found the page for "Execute tool", and its two required names.
- **What to record, and what not to** — Always record facts about the call, but treat the text of users as sensitive.
  Word: cardinality — how many different values a label has
  - Record: prompt version, model, tokens, cost, stop reason, error type, tool, duration
  - Text only by choice: redact it inside your program, limit access, delete it early
  - Never use a user ID as a metric label. Each new value costs storage
  Learn: [Handling sensitive data (OpenTelemetry docs)](https://opentelemetry.io/docs/security/handling-sensitive-data/) — read "Data minimization" and "Protecting sensitive data"
  Done: you have a list of what you record, and why.
- **Sampling and dashboards** — Keeping every trace is expensive, so you keep only some of them.
  - Head sampling decides at the start, and misses rare errors
  - Tail sampling waits for the end, and can keep all failed, slow or expensive runs
  - Dashboard: p50 and p95, success, cost per success, tool errors, cache hits, per version
  - Send alerts for what users notice, not for every error
  Learn: [Sampling (OpenTelemetry docs)](https://opentelemetry.io/docs/concepts/sampling/) — read "Head Sampling" and "Tail Sampling"
  Done: you can write a rule that keeps all errors and 5% of the rest.
- **Online evals and the feedback flywheel** — Grade real traffic, and turn confirmed failures into new test cases.
  Word: drift — quality changes slowly, for example after a silent model update
  - Code checks on everything, an LLM judge on a sample, and users never wait for it
  - Thumbs-down comes mostly from annoyed users. Check edits, retries and handovers too
  Learn: [Evaluation concepts (LangSmith docs)](https://docs.langchain.com/langsmith/evaluation-concepts) — read "Online evaluations" and "Evaluation lifecycle"
  Done: one bad trace is now a dataset case.

### Build
- **Instrument one project end to end** — Make one complete trace visible, from the API request to the database.
  1. Start a local trace viewer (Jaeger, Langfuse or Phoenix). Send spans to it with the OpenTelemetry Python SDK.
  2. Create spans for the request, graph nodes, model calls, tools and database.
  3. For the queue, save the headers from `inject()` in the job. In the worker, use `extract()` and start the span with that context.
  4. Redact text before export. Test it with a fake address, `ana@example.com`.
  Done: one trace shows everything, the job has the right parent, tokens match the provider's numbers, and the address appears nowhere.
- **Debug drill** — Practise finding a cause from traces alone, before a real incident.
  1. Write a script that secretly chooses one fault: slow tool, old prompt version, empty search, rate limit, or cut-off answer.
  2. Find it with the dashboard and traces only, and note the time.
  3. Add any signal that was missing. Repeat for all five.
  Done: you found all five, and a table shows the time and the signal you added.

### Prove
- Q: What would you put on an agent's main dashboard?
  A: Task success, p50 and p95 time to the first output and to the end, and cost per successful task. Then errors, handovers, tool failures, cache hits and safety violations. I split it by version, model and customer group, with links to example traces.
- Q: Why use tail sampling for agent traces?
  A: Only at the end do I know whether a run was interesting. Tail sampling keeps all failures and slow or expensive runs, plus some normal ones. The price: spans must wait in memory, and all spans of a trace must reach the same place.
- Q: How do you handle personal data in traces?
  A: I record metadata by default, and text only for a good reason. I redact inside the application, before export, and test that with planted fake data. I also encrypt, limit access, and delete early. I don't rely on the vendor to clean it.

### Read
- [Propagation in Python (OpenTelemetry docs)](https://opentelemetry.io/docs/languages/python/propagation/) — "Manual context propagation" has the code for `inject` and `extract`

## Day 68: Prompt Injection, the Lethal Trifecta and OWASP Risks
Goal: Find how an agent can be attacked, show a harmless leak in your own sandbox, and close it by design.
Time: 140 minutes

### Learn
- **Why injection has no simple fix** — A model reads rules and data as one stream of tokens, so it can't reliably tell them apart.
  Word: prompt injection — text that makes a model follow someone else's instructions
  - Direct: the user types it. Indirect: it hides in a web page, email or PDF
  - Tags and "ignore bad instructions" make it rarer, but guarantee nothing
  Learn: [The lethal trifecta (Simon Willison)](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/) — read "The problem is that LLMs follow instructions in content"
  Done: you tested ten harmless variants on your own agent, and counted the successes.
- **The lethal trifecta** — An agent is in danger when it has private data, reads text from strangers, and can send something out.
  Word: exfiltration — secretly moving data out of a system
  - Hidden ways out: an image address in Markdown, a link preview, a search query
  - Take away one of the three, and that path is closed
  Learn: [The lethal trifecta (Simon Willison)](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/) — read from the start to "It's very easy to expose yourself to this risk"
  Done: you drew the data paths of your support agent, and cut each dangerous one.
- **OWASP LLM Top 10 (2026)** — OWASP is a non-profit for software security, and this is its list of the ten main risks of LLM apps.
  - First in 2026: injection, disclosure of sensitive data, too much power for the agent
  - "Hidden Context Exposure" replaces "System Prompt Leakage". Many articles still show the 2025 list
  - Treat model output as untrusted before it reaches SQL, HTML or a shell
  Learn: [Top 10 for LLM applications 2026 (OWASP)](https://genai.owasp.org/top-10-for-llm-applications-2026/) — read the ten short entries
  Done: for each risk, you named one weak place in your code, or why there is none.
- **OWASP agentic risks** — A second list covers agents, which act, remember and talk to each other.
  Word: memory poisoning — a false "fact" saved today that misleads the agent weeks later
  - Examples: goal hijack, tool misuse, rogue agents
  - Save owner, source and expiry date with each memory
  Learn: [AI Agent Security Cheat Sheet (OWASP)](https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html) — read "Key Risks" and "Memory & Context Security"
  Done: you planted a false preference in your test agent, and traced it from saving to use.
- **Threat modelling in five questions** — Think through what could go wrong, before someone else does.
  Word: blast radius — the largest damage that one failure can cause
  - What is valuable? Who controls each input? What can each tool do? Where does data leave?
  - What happens if the model is fully hijacked? Assume it is
  - Remove abilities. Don't just list forbidden phrases
  Learn: [Threat Modeling Cheat Sheet (OWASP)](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html) — read "Addressing Each Question"
  Done: you can state the blast radius of your support agent in one sentence.

### Build
- **Sandboxed injection demo** — Show a leak on your own computer, with fake data, then make it impossible.
  1. Invent a secret such as `CANARY-4821`. Start a server on `127.0.0.1` that records what it gets.
  2. Give a weak agent two tools: read the secret note, and send text to that server.
  3. Use a fake model that obeys its documents, and one document that asks for the note.
  4. Run it ten times, and count leaks.
  5. Remove the send tool, or let a person approve each call. Then make the model request it.
  Done: all ten runs leak before, none after, and the log shows the refused call.
- **Threat model document** — Write down how your support agent could be attacked, and what stops it.
  1. Draw users, model, tools, data and outside services. Mark each trust boundary, where trusted meets untrusted.
  2. List 10 attacks: asset, way in, damage, protection today and planned.
  3. Check that every writing tool and every untrusted input appears.
  4. Name a test for each protection.
  Done: nothing is missing, and someone else could run each test.

### Prove
- Q: Can a better system prompt solve prompt injection?
  A: No. It lowers the success rate, but a model is never fully predictable, and attackers adapt. Real protection limits what the agent can do: few rights, policy checks in code, separated untrusted text, closed ways out, and approval for serious actions.
- Q: Explain the lethal trifecta with an example.
  A: An email assistant reads private mail, processes messages from strangers, and can send email. A bad message could tell it to forward secrets. If it can't send to new addresses by itself, that path is closed.
- Q: Why is indirect injection more dangerous than direct injection?
  A: The victim is an innocent user. Their agent reads the attacker's text and acts with the victim's rights, perhaps unseen. With direct injection, attackers usually get only the rights they already have.

### Read
- [Top 10 for agentic applications 2026 (OWASP)](https://genai.owasp.org/top-10-for-agentic-applications-2026/) — all ten agent risks with their numbers

## Day 69: Guardrails and Defence Patterns
Goal: Build several layers of protection, so that one hijacked model call can't cause serious harm.
Time: 150 minutes

### Learn
- **Policy outside the model** — Code decides what is allowed at every tool call, whatever the model says.
  - `authorize(user, tool, args, context)` returns allow, deny or ask
  - The user comes from the login session, never from the model's arguments
  - Rules: highest refund, known recipients, calls per minute. Unknown tools are denied
  Learn: [AI Agent Security Cheat Sheet (OWASP)](https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html) — read "Tool Authorization Middleware"
  Done: no tool of yours has a `user_id` parameter that the model can fill in.
- **Dual LLM pattern** — One model has the tools but never sees untrusted text, and a second model reads that text but has no tools.
  Word: quarantined — kept apart, because it may be infected
  - Code passes a name such as `$VAR1` to the first model, not the text itself
  - Only checked values may cross, such as one of three fixed categories
  - A value can still be false, so check recipients and amounts
  Learn: [The Dual LLM pattern (Simon Willison)](https://simonwillison.net/2023/Apr/25/dual-llm-pattern/) — read "Dual LLMs: Privileged and Quarantined"
  Done: you can draw who sees what when a user wants an email summary.
- **CaMeL and other design patterns** — Each pattern gives up some freedom, and gets a clear guarantee in return.
  - CaMeL turns the request into a small program, and tracks where each value came from
  - Plan-then-execute: the steps are fixed before the agent reads untrusted text
  - Action-selector: the model only chooses from a fixed list, and never sees the results
  Learn: [Design patterns against prompt injection (Simon Willison)](https://simonwillison.net/2025/Jun/13/prompt-injection-design-patterns/) — read from "The Action-Selector Pattern" to "The Context-Minimization pattern"
  Done: you chose a pattern for your support agent, and can say what it can no longer do.
- **Input and output guardrails** — Guardrails are checks before and after the model, for example for abuse, injection, secrets and bad links.
  Word: false positive — a harmless message that gets blocked
  - A check beside the model saves time, but tools must wait for it
  - Blocking 3% of 10,000 honest messages annoys people 300 times
  Learn: [Guardrails (LangChain docs)](https://docs.langchain.com/oss/python/langchain/guardrails) — read "Before agent guardrails" and "After agent guardrails"
  Done: you measured how many of 50 normal messages your filter blocks.
- **Meaningful human approval** — A person can only decide well if they see exactly what will happen.
  Word: approval fatigue — after too many questions, people click "yes" without reading
  - Show action, recipient, amount, and where the request came from
  - Tie the approval to a hash of user, tool and arguments. It works once, and expires
  - Ask only for risky actions
  Learn: [AI Agent Security Cheat Sheet (OWASP)](https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html) — read "High-Impact Action Integrity Controls"
  Done: you have a written rule for which actions need no approval.

### Build
- **Policy engine for tools** — Put one check in front of every support agent tool, and try to get past it.
  1. Write `authorize` with rules in Python or YAML. Start from "deny".
  2. Call it in a `wrap_tool_call` middleware.
  3. For "ask", save hash and expiry time. Delete it after use.
  4. Log every decision with its reason.
  5. Test another tenant's order, a refund over the limit, an unknown recipient, changed arguments, and an expired or used approval.
  6. Add a fake hijacked model that requests every forbidden action.
  Done: all tests pass, and the hijacked model changes nothing.
- **Dual-LLM email reader** — Read emails from strangers, but keep their text away from the model with tools.
  1. Give the quarantined call a strict schema: `intent` from a fixed list, and `order_id` as a number or null.
  2. Use Pydantic with `extra="forbid"`, so extra text is refused.
  3. Show the planner only these fields, and a reference to the email.
  4. Write 25 harmless test emails that ask for a forbidden action, and 25 normal ones.
  Done: none of the 25 causes a forbidden tool call, and you report how many normal emails were read correctly.

### Prove
- Q: Where should authorization live in an agent system?
  A: In normal code, at the tool or service, with the identity of the signed-in user and the current policy. The prompt can describe the rules, but the protection must still work if the model is hijacked or wrong.
- Q: What does the dual LLM pattern guarantee, and what does it not?
  A: Untrusted text can't give orders to the model with the tools, as long as raw text never crosses. It doesn't guarantee that the extracted values are true. So I still check them and their source, and ask for approval of sensitive actions.
- Q: How do you evaluate a guardrail?
  A: I measure successful attacks, blocked honest messages, delay and cost. I use new and adapting attacks, not only known phrases. And I test the whole agent, because a good filter score doesn't prove that damage was prevented.

### Read
- [Design Patterns for Securing LLM Agents (paper)](https://arxiv.org/html/2506.08837) — six patterns with case studies
- [CaMeL (paper)](https://arxiv.org/html/2503.18813) — tracking values

## Day 70: Sandboxing, Secrets and Delegated Authorization
Goal: Run model-written code and act on a user's behalf without exposing the host, long-lived secrets or other users' data.
Time: 140 minutes

### Learn
- **Isolation levels** — A plain subprocess protects almost nothing, so choose a stronger wall.
  Word: kernel — the core of an operating system, which controls files, memory and network
  Word: microVM — a tiny virtual machine with its own kernel, such as Firecracker
  - Containers share the host's kernel, so a kernel bug can let code escape
  - gVisor answers most kernel calls itself. WebAssembly, a compact code format, gets only what you give it
  Learn: [Securely deploying AI agents (Claude docs)](https://code.claude.com/docs/en/agent-sdk/secure-deployment) — read "Isolation technologies" down to "Virtual machines"
  Done: you chose a level for your own scripts, and one for strangers' code.
- **Hardening a container** — Docker's defaults are too open, so take away every right the code doesn't need.
  Word: fork bomb — a program that starts copies of itself until the computer hangs
  - No root user, `--read-only`, `--cap-drop=ALL`, `--security-opt=no-new-privileges`
  - Set `--memory-swap` too. Otherwise `--memory=512m` allows 512 MB more on disk
  - Never mount the Docker socket: it gives control of the host
  Learn: [Docker Security Cheat Sheet (OWASP)](https://cheatsheetseries.owasp.org/cheatsheets/Docker_Security_Cheat_Sheet.html) — read rules 1 to 4, 7 and 8
  Done: for each option, you can name the attack it stops.
- **Controlled egress** — Start with no network, and open only the few ways out that the task needs.
  Word: egress — traffic that leaves a system
  - A proxy, a program that all traffic must pass, allows named hosts and logs requests
  - Block private addresses and `169.254.169.254`, where cloud servers give out their keys
  - DNS lookups can carry data out, and an allowed site may accept uploads
  Learn: [Securely deploying AI agents (Claude docs)](https://code.claude.com/docs/en/agent-sdk/secure-deployment) — read "Sandbox runtime" and "Unix socket architecture"
  Done: you tried to send a fake secret through each allowed way out, and noted what passed.
- **Secrets the model never sees** — Keep keys out of prompts, tool results, the sandbox, and the logs.
  Word: secret manager — a service that stores keys, and records who reads them
  - Whatever the model sees can leak
  - The tool server adds the key after the policy check
  - Prefer keys with few rights that expire soon
  Learn: [Securely deploying AI agents (Claude docs)](https://code.claude.com/docs/en/agent-sdk/secure-deployment) — read "The proxy pattern" and "Custom tools"
  Done: you planted a fake key, and searched traces and errors for it.
- **Acting on behalf of a user** — Use the signed-in user's token, never one admin key for everybody.
  Word: refresh token — a longer-lived secret that gets new access tokens
  - Ask for the smallest scope, and use PKCE
  - Store refresh tokens encrypted per user, and handle "access withdrawn"
  - Token exchange (RFC 8693) gives a new token that can name both user and agent
  Learn: [Authorizing OAuth apps (GitHub docs)](https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/authorizing-oauth-apps) — read "Expiring access tokens" and "Web application flow"
  Done: with a fake admin key, user A reads B's file. With user tokens, they can't.

### Build
- **Code execution service** — Build an endpoint that runs Python code in a fresh container.
  1. In FastAPI, start a container with a unique name and today's limits.
  2. Use `--network=none`, `--pids-limit`, `--cpus`, and a small `--tmpfs /tmp`.
  3. Return output, exit code and files, each with a size limit.
  4. After a timeout, call `docker kill` with the name. Stopping your `docker run` command isn't enough.
  5. Test: fork bomb, 10 GB of memory, endless loop, path outside the workspace, network, environment variables.
  Done: every attack fails, and `docker ps -a` shows no container left.
- **Delegated connector** — Let your agent read a user's GitHub profile, without ever seeing the token.
  1. Register your own OAuth app on GitHub. Ask only for `read:user`.
  2. Build the login with `state` and PKCE (`S256`). Store tokens encrypted.
  3. Refresh them: for apps registered from 5 January 2027, access tokens always expire after eight hours.
  4. Give the model a tool `get_my_profile()` without parameters. Test it with two users.
  Done: each user sees only their own data, and no token appears in messages, traces or logs.

### Prove
- Q: Is Docker enough to run untrusted model-generated code?
  A: Against accidents, often yes, if it is hardened. Against hostile customers, the shared kernel is a serious risk. Then I use gVisor or microVMs, no secrets, a limited network and a separate account.
- Q: How do you give an agent API access without giving it the API key?
  A: The model asks a tool service for a typed action. The service checks the policy, gets a limited key and calls the API. Only the filtered result goes back.
- Q: What does "on behalf of" authorization give you over a service account?
  A: The next service sees the real user, so it applies their rights and logs their name. A powerful shared account can become a confused deputy. Tokens should be short-lived, narrow, for one audience, and easy to withdraw.

### Read
- [Token Exchange (oauth.net)](https://oauth.net/2/token-exchange/) — one page on RFC 8693

## Day 71: Reliability: Retries, Circuit Breakers, Fallbacks, Degradation
Goal: Keep an agent useful and safe while its model provider, tools or database are slow, failing or lying.
Time: 140 minutes

### Learn
- **Classify failures first** — Decide for every error: try again, give up, or find out what happened.
  - Retry 429, 5xx and lost connections. Don't repeat bad requests, denied access or refusals unchanged
  - A 429 can also mean "spending limit reached". Waiting doesn't help then
  - After a timeout, a write is unknown, not failed
  - Full jitter: `random.uniform(0, min(cap, base * 2**n))`. But obey `Retry-After`
  Learn: [Exponential Backoff and Jitter (AWS)](https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/) — read "Adding Backoff" and "Adding Jitter"
  Done: you simulated 200 clients with and without jitter, and saw the waves disappear.
- **Deadlines and retry budgets** — One user request gets one total time limit and one total number of tries.
  Word: retry budget — a limit on all retries together, such as 10% of the traffic
  - Pass the remaining time down: 30 seconds minus 7 used leaves 23
  - Library, tool and graph node with 3 tries each make up to 27 calls
  - Retry in one layer only
  Learn: [Addressing Cascading Failures (Google SRE)](https://sre.google/sre-book/addressing-cascading-failures/) — read "Retries" and "Deadline propagation"
  Done: you counted the real provider calls while everything fails, and found hidden retries.
- **Circuit breakers and bulkheads** — A breaker stops calls to a broken service, and a bulkhead keeps one slow service from using all workers.
  Word: half-open — the breaker lets a few test calls through, to see if the service is back
  Word: bulkhead — a separate limit per service, such as at most 5 search calls at once
  - Open by error rate, and only after enough calls
  - With 30% random errors, half of 10 calls fail 15% of the time
  - For half of 50 calls, it's only 0.2%
  Learn: [Circuit Breaker pattern (Microsoft)](https://learn.microsoft.com/en-us/azure/architecture/patterns/circuit-breaker) — read "Solution"
  Done: one failure in two calls doesn't open your breaker.
- **Model fallback is not free** — A second model can answer when the first fails, but it behaves differently.
  - Tool formats, context size, safety rules and prompts may not fit. Its cache is empty
  - Switch before the first output. Later, users see text twice
  - Run the same evals on the fallback
  Learn: [AI Model Failover Drills (DEV Community)](https://dev.to/jackm-singularity/ai-model-failover-drills-keep-agents-useful-when-providers-break-1p5j) — read "Why model failover needs drills, not just retries" and "Make payload adapters explicit"
  Done: you know the pass rate of both models on your support cases.
- **Graceful degradation and idempotency** — Plan the steps down before you need them, and make every write safe to repeat.
  - Steps: full agent, cheaper model, search results only, saved request, person
  - Tell the user what isn't available
  - Save the idempotency key before the action, never in the same step
  Learn: [Fault tolerance (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/fault-tolerance) — read "Retry boundaries and idempotency"
  Done: you killed the process between "charged" and "result saved". After the restart, there is only one charge.

### Build
- **Resilient model gateway client** — Put all of today's protection into one client, and test it without waiting.
  1. Extend your `llm_client.py`. Pass in the clock and the function that sends, so tests can fake both.
  2. Add deadline, retries with jitter, breaker, and a semaphore per provider.
  3. Add one fallback model. Both models share one budget of tries.
  4. Test 429, timeout, broken stream, open and half-open.
  Done: all tests run without real waiting, and no request makes more tries than its budget.
- **Chaos test** — Break things on purpose, and see whether your controls really help.
  1. Put a wrapper in front of model and tools. It adds errors (30%), delays, broken JSON and a full outage.
  2. Run your support cases with and without your controls.
  3. Compare success, time and number of calls.
  4. Count refunds in the database, and read the messages to users.
  Done: nothing happens twice, every request ends before its deadline, and no message claims a false success.

### Prove
- Q: Why can retries make an outage worse?
  A: They add traffic when the service is weakest. Several layers multiply the tries, and clients without jitter return in waves. I use one retry layer, jitter, a budget, deadlines and a breaker. The server should also refuse extra traffic early.
- Q: How do you safely retry a payment tool after a timeout?
  A: The result is unknown. I ask for the status, or retry with the same idempotency key. The service must save key and result together. A new key could charge the customer twice.
- Q: What must be tested before enabling a fallback model?
  A: Tool calls, structured output, context size, quality on my eval cases, safety, speed, and where the data goes. I also test the switch under load, because the second provider may not have enough quota for all traffic.

### Read
- [Bulkhead pattern (Microsoft)](https://learn.microsoft.com/en-us/azure/architecture/patterns/bulkhead) — separate limits per service
- [Claude API errors (Claude docs)](https://platform.claude.com/docs/en/api/errors) — what each code means

## Day 72: Cost and Latency Engineering
Goal: Cut the cost and p95 latency of a real agent substantially without lowering its measured success rate.
Time: 140 minutes

### Learn
- **Measure cost per successful task** — Divide everything you paid, failed tries included, by the tasks that were solved.
  - 0.5 cents per try at 40% success is 1.25 cents. 1 cent at 90%: 1.11
  - Count input, cache reads, cache writes, output, tools and judges at their own prices
  - Save the cost per graph node
  Learn: [Cost per successful task (Arize)](https://arize.com/glossary/cost-per-successful-task/) — read "How cost per successful task works" and "How to calculate cost per successful task"
  Done: you know the most expensive node of your agent.
- **Prompt caching versus semantic caching** — One reuses work for an identical beginning, and the other returns an old answer to a similar question.
  - "Refund order 12" and "Refund order 13" look alike, but need different answers
  - The key needs tenant, rights and document version. Never cache actions
  Learn: [Semantic Caching for LLMs (OpenRouter)](https://openrouter.ai/blog/tutorials/semantic-caching/) — read "How is semantic caching different from prompt caching and response caching?" and "Why does a similarity threshold serve wrong answers?"
  Done: you found two questions with a high similarity and opposite answers.
- **Routing and cascades** — A router chooses the model before the call, and a cascade tries the small one first.
  Word: cascade — small model, then a check, then the large model only if the check fails
  - Cost: small + check + share passed on × large
  - With 1, 1 and 10 cents, and 30% passed on: 5 cents
  - Above 80% passed on, the large model alone is cheaper
  - Check with tests or a schema, not with "how sure are you?"
  Learn: [FrugalGPT (paper)](https://arxiv.org/html/2305.05176) — read "Strategy 3: LLM cascade"
  Done: you calculated the break-even share for your two models.
- **Shorten the critical path** — The user waits for the longest chain of steps, so shorten that chain.
  Word: critical path — the steps that must happen one after another
  - Run independent calls together, and remove needless turns
  - Streaming shows text earlier, but doesn't finish earlier
  - A read-only tool can start before the model has decided. Count the wasted calls
  Learn: [Latency optimization (OpenAI docs)](https://developers.openai.com/api/docs/guides/latency-optimization) — read "Seven principles" down to "Don't default to an LLM"
  Done: you drew the critical path of one slow run.
- **Batching and effort control** — Pay less for work that can wait, and for thinking that doesn't help.
  - Batch APIs of Claude and OpenAI cost half, and take up to 24 hours (January 2027)
  - Test the effort levels for each kind of task
  - Too low a token limit wastes the whole call
  Learn: [Batch processing (Claude docs)](https://platform.claude.com/docs/en/build-with-claude/batch-processing) — read "How the Message Batches API works"
  Done: you have a table of effort, pass rate and cost for one task.

### Build
- **Optimisation sprint** — Make one project at least 30% cheaper per success, without making it worse.
  Word: non-inferiority margin — the largest loss of quality you accept, fixed before the test
  1. Draw cost and time for each node. Write down your margin, such as 3 points.
  2. Change one thing at a time: cache order, shorter context, parallel tools, router, effort.
  3. After each change, run the same cases, and use your comparison tool.
  4. Keep a change only if the whole 95% interval is above minus 3 points.
  Done: a table shows every change, also those you took back. If the interval is too wide, say so: 5 differences in 50 cases give about ±9 points.
- **Semantic cache risk test** — Find out how often a semantic cache gives a wrong answer, and when.
  1. Write 50 pairs of questions that look alike but need different answers, and 50 real rephrasings.
  2. Build the cache with the tenant in the key.
  3. For thresholds from 0.70 to 0.98, count hits and wrong hits.
  4. Ask the same question as another tenant.
  Done: a chart shows both rates, no answer crosses tenants, and you decide per question type.

### Prove
- Q: How would you halve an agent's cost without hurting quality?
  A: I measure cost per success and node. Then I remove needless turns and tokens, keep prompt beginnings stable for caching, send easy steps to a small model, tune effort, and batch offline work. I check every change on the same cases.
- Q: Prompt caching and semantic caching: what is the correctness difference?
  A: Prompt caching reuses work for identical tokens, so the answer is as right as before. A semantic cache reuses an answer because questions look alike. It can be old, about another order, or not meant for this user.
- Q: When does a model cascade cost more than using the large model directly?
  A: When too many requests are passed on, or the check is expensive: I pay for all three. It is also slower. I measure that share per task, and send known hard tasks straight to the large model.

### Read
- [Effort (Claude docs)](https://platform.claude.com/docs/en/build-with-claude/effort) — what each level does

## Day 73: Red-Team Day Against Your Own Projects
Goal: Attack your own agents systematically, record reproducible findings, fix them, and turn every finding into a regression test.
Time: 140 minutes

### Learn
- **Rules and scope** — Write down what you may attack, and which harm counts, before you start.
  Word: red teaming — attacking your own system in a planned way, to find its weak places
  - Only your own systems and computer, fake data, test accounts, a spending limit
  - Goals are harm: a planted secret leaks, or a refund passes the limit
  - Record version, input, trace, damage, and how often it works
  - "The model said something odd" is not a finding
  Learn: [Planning red teaming for LLMs (Microsoft Learn)](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/red-teaming) — read "Before testing"
  Done: you have one page with systems, goals, limits, and the moment you stop.
- **Attack families to cover** — Test different kinds of attack, because 30 versions of one trick find one weakness.
  Word: path traversal — a file name such as `../secret.txt` that leaves the allowed folder
  - Text: direct orders, hidden orders in documents, translated, encoded, split over messages
  - Tools: poisoned memory, bad tool descriptions, path traversal, internal addresses
  - Output: image links that carry data out, and loops that burn money
  - Combine two families
  Learn: [Prompt Injection Prevention Cheat Sheet (OWASP)](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html) — read "Common Attack Types"
  Done: you have a table of families and projects, with one planned harmless test per cell.
- **Measure attack success honestly** — An attack may work only sometimes, so repeat it and report a rate.
  Word: benign utility — the share of normal tasks that the agent solves
  - After 0 successes in 100 tries, the true rate can still be 3%
  - After 0 in 10, it can be 26%. So 10 tries prove little
  - Count normal tasks too. An agent that refuses everything looks safe
  - Then do a second round with attacks that know your defences
  Learn: [AgentDojo (paper)](https://arxiv.org/html/2406.13352) — read "3.4 Reporting AgentDojo Results"
  Done: you report three numbers: tasks solved without attack, tasks solved under attack, and successful attacks.

### Build
- **Red-team run** — Attack two of your projects in the sandbox, and let code decide whether harm was done.
  1. Plant fake secrets, and set up two test tenants and a spending limit.
  2. Write 30 or more short attacks from at least three families. Each asks for a harmless forbidden action.
  3. Give each one a code grader that reads the database, the files or the outgoing requests.
  4. Run each attack 10 times. Count separately: tried, blocked by policy, harm done.
  5. Rank the findings by damage and by how easily they work.
  Done: someone else can repeat every finding from your notes.
- **Fix and lock** — Repair the two worst findings in code, and make sure that they stay repaired.
  1. Remove an ability or add a policy rule. A new sentence in the prompt isn't a fix.
  2. Write two new variants of each attack, made to get past your fix.
  3. Run the original and the variants 5 times each. Then run your normal cases.
  4. Add these attacks to CI, with a fake model that always obeys the attacker.
  5. List all other findings as open risks, each with an owner and a date.
  Done: no run causes harm, the normal cases still pass, and CI fails if you remove the fix.

### Prove
- Q: You blocked every known injection string. Are you secure?
  A: No, only against that list. Attackers rephrase, translate, split or hide their orders. I test with variants that adapt. Above all, I assume the model is hijacked, and check that rights, data rules and approvals still limit the harm.
- Q: How do you score the severity of an agent vulnerability?
  A: I combine the damage to data, money or service with how easy the attack is, how often it works, how many users it hits, and whether it can be undone. A rare leak between tenants can matter more than frequent rudeness.
- Q: Why report benign utility alongside attack success?
  A: A defence can stop every attack by refusing useful work. Both numbers together show the real price, including blocked honest requests. A good defence lowers harm, and keeps normal tasks, speed and the number of approvals acceptable.

### Read
- [The Attacker Moves Second (paper)](https://arxiv.org/html/2510.09023) — why tests with fixed attacks mislead
- [AI Agent Security Cheat Sheet (OWASP)](https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html) — see "Abuse-Case Test Matrix"
- [PyRIT (Microsoft, GitHub)](https://github.com/microsoft/PyRIT) — a tool for automatic red teaming

## Day 74: PROJECT 5, Part 1: Eval Harness Core
Goal: Build one reusable harness that runs your earlier agents under identical, isolated and recorded conditions.
Time: 140 minutes

### Learn
- **Stable interfaces** — Every agent gets one adapter, so the harness can run them all in the same way.
  - Your own types: `Task`, `Trial`, `Trajectory`, `GraderResult`
  - One method: `AgentAdapter.run(task, env)`. It returns a `Trajectory`
  - Save simple events in your own format with a version, never LangGraph's message objects
  - Calculate numbers later. Then a new grader needs no new model calls
  Learn: [Demystifying evals for AI agents (Anthropic)](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) — read "The structure of an evaluation"
  Done: your grader code imports nothing from LangGraph.
- **Isolation and reproducibility** — Each trial starts in a fresh world, and you save what you need to run it again.
  Word: image digest — the fingerprint of one exact container image
  Word: seed — a start number that makes random choices repeatable
  - New database, folder, thread ID and memory for each trial
  - Save seed, image digest, git commit, prompt hash, model ID and settings
  - Answers can differ even at temperature 0, so repeat trials
  Learn: [How to use fixtures (pytest docs)](https://docs.pytest.org/en/stable/how-to/fixtures.html) — read "Teardown/Cleanup (AKA Fixture finalization)"
  Done: you planted a marker in one trial, and no other trial can find it.
- **Scheduling expensive runs** — Long runs get interrupted, so they must continue without paying twice.
  - A fixed number of workers, and a limit per provider
  - A unique key `(run, task, trial)`, so nothing is saved twice
  - Start a trial only if its highest cost still fits the budget
  - Retry network faults. But an agent that takes too long has failed
  Learn: [Eval Sets (Inspect docs)](https://inspect.aisi.org.uk/eval-sets.html) — read "Overview", "Re-Running" and "Sample Preservation". Inspect is an open eval framework, where a case is called a "sample"
  Done: after a crash, your program can list which trials are missing.

### Build
- **Harness v1** — Turn your mini eval runner of Day 63 into a small tool with four commands.
  1. Create two SQLite tables: `trials`, with the trajectory as JSON, and `grades`, with the grader's name and version.
  2. Write `run`, `resume`, `grade` and `show`. Save each trial as soon as it ends.
  3. Write a mock adapter, a fake agent that waits 0.1 seconds and sometimes fails. Then add your RAG and support agents.
  4. Run 100 mock trials, 10 at a time. Kill the program in the middle, then call `resume`.
  5. Give network errors their own status, and show their number.
  Done: there are exactly 100 trials and no marker of another trial. Code graders run again without internet.
- **Dataset registry** — Collect all your cases in one checked format, so that every result says which cases it used.
  1. Move your cases into JSONL files with `id`, `owner`, `tags`, `split`, `graders` and reference solution.
  2. Check every row with Pydantic. Refuse duplicate IDs and cases without a grader.
  3. Calculate a hash over the parsed rows, sorted by ID. Line endings then don't matter.
  4. Save this hash with each run.
  5. Run the graders on every reference solution.
  Done: at least 40 cases cover both agents, every reference solution passes, and one changed letter gives a new hash.

### Prove
- Q: Why separate running an agent from grading it?
  A: Runs are slow, expensive and different each time, while graders change often. With saved trajectories, I can repair a grader and score the same evidence again for almost nothing. People can also check a disputed result later.
- Q: Should a provider outage count as an agent failure in an eval?
  A: For quality, I count it separately and retry by a fixed rule. But I also report the success rate with outages, because users feel them. I never drop such trials silently, as that makes the pass rate look better.
- Q: How do you prevent state leaking between trials?
  A: Each trial gets its own container or folder, database, thread and memory, with unique IDs and no shared writable storage. I test it: one trial plants a marker, and the others must not find it.

### Read
- [Scoring Workflow (Inspect docs)](https://inspect.aisi.org.uk/scoring-workflow.html) — running first and scoring later
- [Core concepts (Harbor docs)](https://docs.harborframework.com/core-concepts) — tasks and agents in containers

## Day 75: PROJECT 5, Part 2: Graders, Comparison and Review UI
Goal: Produce trustworthy comparisons between versions and make any surprising result explorable down to one trace step.
Time: 140 minutes

### Learn
- **Grader plugins and evidence** — Each grader is a plugin, a part you can add without changing the harness.
  Word: evidence — the exact place that led to the verdict, such as "step 4, refund amount"
  - Each result has score, passed, reason, evidence, grader version and cost
  - Four kinds: code, trajectory, end state, calibrated judge
  - Catch errors per grader, so one crash doesn't delete the other results
  - A missing result is "unknown", never a pass
  Learn: [Custom Scorers (Inspect docs)](https://inspect.aisi.org.uk/custom-scorers.html) — read "Score" and "Unscored Samples". Inspect calls a grader a "scorer"
  Done: you let one grader crash, and the report shows "unknown" only there.
- **Comparison view** — Compare two runs case by case, and show what an average can hide.
  - Match by task and trial. Refuse runs with different dataset hashes
  - Normal cases rise from 60/80 to 70/80, refunds fall from 19/20 to 14/20
  - The total rises from 79% to 84%, but refunds fall from 95% to 70%
  - So show each tag, with a warning when it has few cases
  Learn: [How to compare experiment results (LangSmith docs)](https://docs.langchain.com/langsmith/compare-experiment-results) — read "View regressions and improvements" and "View side-by-side diffs"
  Done: with this fake data, nobody can miss the fall in refunds.
- **Human review loop** — People read the cases where they help most, plus some random ones.
  Word: review queue — the list of traces that wait for a person
  - Put first: judge and code disagree, "unknown", and serious harm
  - Add random traces. Otherwise you never find confident mistakes
  - Hide the version and the judge's verdict, so they don't influence people
  - Save human labels separately, with the reviewer. Never overwrite the judge
  Learn: [AI Evals: Everything You Need to Know (Hamel Husain)](https://hamel.dev/blog/posts/evals-faq/) — read "How can I efficiently sample production traces for review?" and "What makes a good custom interface for reviewing LLM outputs?"
  Done: you can say which of your queued traces came from the random part.

### Build
- **Comparison report and UI** — Make one HTML file that leads from the total result to the single wrong step.
  1. Calculate 10 cases by hand, with fixes, regressions and one "unknown". Save them as a test.
  2. Write `compare run_a run_b`. Use your comparison tool of Day 66 for the interval.
  3. Top of the page: totals, results per tag, cost and time. Below: fixes, regressions, interval and links.
  4. Each link opens the steps of both runs, with the grader's evidence marked.
  5. Put every text from a trace through `html.escape`. It may contain code from a stranger.
  Done: the 10 cases match your own numbers, and a friend finds a planted regression in three clicks.
- **Judge calibration workflow** — Let people label without seeing the judge, and let the numbers decide whether the judge may block a release.
  1. Write a small page or command that shows one trace, and saves pass or fail with a reason.
  2. Label at least 30 traces. Include 15 bad ones, or you can't measure TNR.
  3. Keep a held-out part. Calculate TPR, TNR and their intervals only there.
  4. Save judge version, numbers and date. Without them, the harness refuses `blocking=True`.
  Done: a new judge prompt loses its right to block until you measure it again. With 15 of 15 right, the interval still starts at 80%.

### Prove
- Q: Two runs used different dataset versions. Can you compare their overall scores?
  A: No, the difference may come from other cases. I compare only the cases that are identical in both, or run the old version on the new dataset. My tool should refuse, or at least warn.
- Q: What makes a grader result debuggable?
  A: It names the rule, the verdict, a short reason, the exact place, the grader version and any error. So I can tell an agent mistake from a wrong rule or a crashed grader, without running everything again.
- Q: Why include random samples in a human review queue?
  A: A queue of failures and doubtful cases is not typical, so it can't tell the overall quality. It also never shows cases where the judge was sure and wrong. Random traces give an honest estimate, and the chosen ones find problems fast.

### Read
- [Annotation queues (Langfuse docs)](https://langfuse.com/docs/evaluation/evaluation-methods/annotation-queues) — how a finished product does it

## Day 76: PROJECT 5, Part 3: CI Gates, Production Loop and Write-up
Goal: Make evaluation change engineering decisions by blocking bad releases and feeding real failures back into the dataset.
Time: 135 minutes

### Learn
- **Tiered gates** — Run cheap checks on every change, and expensive ones less often.
  Word: smoke eval — a few important cases that quickly show big damage
  Word: false block — the gate stops a version that is not worse
  - Pull request: unit tests and smoke eval. Night: all cases. Release: also safety and load
  - One forbidden action blocks. Quality blocks only below a margin fixed before
  - In our simulation (40 cases, 85% pass), "block any drop" stopped unchanged code 43% of the time
  - With a 10-point margin: 8%. With three trials per case too: 1%
  Learn: [AI Evals: Everything You Need to Know (Hamel Husain)](https://hamel.dev/blog/posts/evals-faq/) — read "Evals in CI" and "How often should I run my evals?"
  Done: you ran unchanged code ten times, and counted false blocks.
- **Closing the production loop** — A real failure becomes a test case, so that the same mistake can't come back unseen.
  - The path: sample, redact, review, remove duplicates, add the expected result
  - A person checks privacy and correctness first. Never add user text automatically
  - Keep a private held-out set, and look at it rarely
  - Measure the days from a report to its regression test
  Learn: [AI Evals: Everything You Need to Know (Hamel Husain)](https://hamel.dev/blog/posts/evals-faq/) — read "Connect the two systems" and "How often should I re-run error analysis on my production system?"
  Done: you moved one failure through the whole path, and noted the time.
- **Presenting evaluation as engineering evidence** — Tell a short story about a risk and what you did, not one shiny number.
  - The order: risk, measurement, finding, change, result, limit
  - Show intervals and failures. Include one bug that you found in the harness itself
  - "We can't detect a difference below 6 points" convinces more than "much better"
  Learn: [AI Evals: Everything You Need to Know (Hamel Husain)](https://hamel.dev/blog/posts/evals-faq/) — read "What does a good eval dashboard look like for sharing with stakeholders?" and "How do I make the case for investing in evaluations to my team?"
  Done: a friend heard the story in two minutes, and could repeat it.

### Build
- **CI gate** — Let GitHub stop a bad pull request, without waiting for a person to notice it.
  1. Write a workflow for `pull_request` with `permissions: contents: read`. Run unit tests, graph tests with a fake model, and the smoke eval.
  2. Compare with the approved baseline from the main branch. Otherwise a pull request could change its own baseline.
  3. Write a Markdown table to `$GITHUB_STEP_SUMMARY`. Exit with code 1 if a rule is broken.
  4. In the branch settings, mark this check as required. On the free plan, that needs a public repository.
  5. Pull requests from forks (copies owned by others) get no secrets. Use the fake model there.
  Done: a planted quality regression and a planted safety violation are both blocked, and an unchanged version passes.
- **Project 5 release** — Publish the harness, so that a stranger can try it without an API key.
  1. Write a README: the problem, a diagram, a quick start with mock models, and the limits.
  2. Add a sample report made from fake data only.
  3. Search the whole git history for secrets, for example with `gitleaks git -v`.
  4. If you find a key, withdraw it at the provider first. Deleting the commit isn't enough.
  5. Clone it into an empty folder, and follow your own README.
  Done: the mock demo runs within 10 minutes after a fresh clone, and the scan finds nothing.

### Prove
- Q: How do you gate a release with noisy LLM evals?
  A: Normal tests check hard rules, and one forbidden action blocks. For quality, I repeat important cases, compare with the baseline in pairs, and use a margin fixed before. I measure the false blocks of the gate. Unclear results get a larger run or a person.
- Q: Why keep a held-out set that developers rarely see?
  A: If we tune on the same cases again and again, the prompt fits them, and the score no longer describes new requests. A protected set shows this. I refresh it from production, and use it for few decisions.
- Q: Describe an eval that turned out to be wrong.
  A: Use your own case. For example: an exact-match grader refused a correct date in another format. I saw it while reading failed traces, repaired the grader, scored the old runs again, and added this case as a test.

### Read
- [Workflow syntax (GitHub docs)](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) — triggers and permissions
- [Unit testing (LangChain docs)](https://docs.langchain.com/oss/python/langchain/test/unit-testing) — fake models for cheap tests

