# Phase: Interview Conversion
Outcome: You can design AI systems aloud, code core components from memory, defend your projects under pressure, and follow a data-driven application plan.

## Day 91: AI System Design Framework and Enterprise RAG Assistant
Goal: Lead a 45-minute AI system design interview from vague prompt to defended trade-offs, using an enterprise assistant as the example.
Time: 150 minutes

### Learn
- **A 45-minute structure** — Spend about 6 minutes on users, scope and success; 5 on scale and constraints; 12 on data flow; 15 on two deep dives; 7 on evaluation, safety and rollout. These are guides, not rules. Common mistake: drawing a vector database before learning what users need. Practise asking only questions that change the design.
- **Numbers that shape AI systems** — Estimate requests, tokens per request, concurrent generations, document chunks, embedding storage and monthly cost. For 20 million vectors of 1,024 float32 values, raw data alone is about 82 GB before index and replicas. State assumptions, round aggressively, then use the result to justify one choice.
- **Enterprise ingestion and permissions** — Connect sources through incremental sync, parse, chunk, embed and index with source version and access lists. Propagate deletes and permission changes quickly. Filter by authorised users before the model sees content, and recheck source access when stale metadata would be harmful. Design the exact path after an employee loses access.
- **Answer path and failure behaviour** — Trace rewrite, hybrid retrieval, permission filter, reranking, context assembly, generation, citation validation and streaming. Give each step a latency budget. Define what happens with no evidence, contradictory policies or a failed reranker. "The model will say it does not know" is not a sufficient control.
- **Evaluation, rollout and trade-offs** — Separate retrieval recall, answer support, task success, refusal quality and access violations. Start with one department and read-only actions; compare with current search. Prepare two alternatives, such as managed search versus self-hosted retrieval, and say which measurement would change your decision.

### Build
- **Timed enterprise assistant design** — Record a 45-minute spoken answer for 100,000 employees, 10 million documents and multiple source permissions. Accept when the diagram includes write and read paths, permission revocation, capacity, evaluation, observability and two deep dives, and you finish within time.
- **Design scorecard** — Create a reusable rubric for scope, estimation, data, model use, reliability, safety, evaluation, trade-offs and communication. Accept when you score your recording with timestamps, then redo the weakest 10 minutes and show a specific improvement.

### Prove
- Q: How is AI system design different from ordinary system design?
  A: Outputs are uncertain and quality must be evaluated, not assumed. Token cost, context, model changes, unsafe actions and feedback become design concerns. Normal requirements for APIs, data, scaling and reliability still remain.
- Q: How do you enforce document permissions in enterprise RAG?
  A: Sync source identities and access lists, authenticate the user, filter before retrieved content reaches the model, and handle revocations quickly. Recheck sensitive documents at source, scope caches by permission, and test every path using cross-user canaries.
- Q: What would you deep-dive on for an enterprise assistant?
  A: I would prioritise permission-aware incremental indexing and answer evaluation because they create the greatest correctness and security risk. I would then discuss latency or model routing if interviewer requirements make those the larger constraint.

### Read
- [Microsoft RAG solution design guide](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/rag/rag-solution-design-and-evaluation-guide) — detailed ingestion-to-evaluation decisions
- [Google Rules of ML](https://developers.google.com/machine-learning/guides/rules-of-ml) — practical production principles
- [LangChain retrieval](https://docs.langchain.com/oss/python/langchain/retrieval) — retrieval architectures and trade-offs

## Day 92: Design a Support Agent at Scale and an LLM Gateway
Goal: Design one customer-facing agent and one shared infrastructure platform while handling the deep follow-up questions each attracts.
Time: 150 minutes

### Learn
- **Support agent requirements** — Clarify channels, supported intents, languages, allowed actions, identity, escalation and service hours. Success should be correct resolution without repeat contact, not simply "no human involved". Segment simple status queries from refunds and account recovery. Decide which should never be automated, then explain that boundary to a product manager.
- **Policy, state and action design** — Keep verified identity, order and refund status in trusted systems, not conversation memory. Separate policy lookup from action execution. Use a constrained workflow for refunds, with idempotency, limits and approval. Force these cases: ownership mismatch, duplicate refund, outage after payment, user changing accounts mid-chat.
- **Human handoff and learning** — Pass a concise case summary, evidence, completed actions and transcript link, then prevent the bot and human replying together. Measure containment (kept in automation) with satisfaction and repeat contacts, because containment alone rewards refusing to escalate. Turn reviewed failures into eval cases, never automatically into policy.
- **LLM gateway responsibilities** — A gateway centralises authentication, provider adapters, streaming, routing, quotas, budgets, redaction, usage and failover. Keep it stateless in the request path, with fast shared rate-limit storage and an asynchronous telemetry path. Do not hide important provider features behind the lowest common denominator.
- **Gateway deep dives** — Reserve token quota before a call, settle actual usage and account for cancelled streams. Route on capability, region, latency and health. Fallback must respect data policy and output compatibility. Explain fail-open versus fail-closed: missing analytics may continue, missing authorization or strict budget state should usually stop.

### Build
- **Two timed designs** — Spend 35 minutes on each system with one diagram and one deep dive. Accept when support includes a safe refund state machine and human ownership transfer, while gateway includes atomic quota flow, stream failure and noisy-tenant protection.
- **Trade-off drill** — Write concise answers for build versus buy, workflow versus agent, global versus regional quotas, and synchronous versus background logging. Accept when each names your choice, reason, cost, risk and the evidence that would reverse it.

### Prove
- Q: What is the main success metric for a support agent?
  A: Correctly resolved customer problems, segmented by intent and confirmed through final state and repeat contact. Balance it with satisfaction, safe escalation, latency and cost. Raw containment can improve while customers receive wrong answers.
- Q: How can an LLM gateway enforce token rate limits before output length is known?
  A: Reserve input tokens plus the maximum allowed output or a conservative estimate atomically. When the stream ends, settle actual usage and return the difference. Expire orphaned reservations and count partial output after cancellation.
- Q: Should gateway failover always switch providers automatically?
  A: No. Check data residency, model compatibility, tool schemas, quality, prompt cache, quota and whether output already started. Use pre-approved fallback groups with evals and tests; otherwise return a clear temporary failure.

### Read
- [LiteLLM proxy](https://docs.litellm.ai/docs/simple_proxy) — a concrete gateway to compare with your design
- [Agent Router (formerly Envoy AI Gateway)](https://theagentrouter.ai/docs/) — proxy-based model routing and token limits
- [tau-bench blog](https://sierra.ai/blog/benchmarking-ai-agents) — why support-agent consistency matters

## Day 93: Design a Coding Agent and Deep Research System
Goal: Defend architectures for two long-running agents, especially isolation, verification, state and cost.
Time: 150 minutes

### Learn
- **Coding agent scope and lifecycle** — Clarify issue-to-pull-request versus interactive editing, repository size, languages, permissions and concurrency. Give each task a sandbox on a clean branch, collect a diff, test and request review. Decide how to resume after crash without mixing two attempts. Merging should remain separate from generating code.
- **Coding context and correctness** — Combine repository instructions, file search, symbols and test evidence. Avoid sending the entire repo. Define proof: a reproduced failure, relevant tests, wider regression checks and a reviewable diff. Discuss tests that are missing, flaky or malicious. A green visible test suite may still hide a wrong solution.
- **Research plan and evidence** — Start with a research brief, create independent questions, isolate workers, store quoted evidence and let one writer synthesise. Budget breadth and depth. Explain duplicate sources, conflicting dates, inaccessible pages and prompt injection. Show exactly how a sentence in the report links back to evidence.
- **Long-running execution** — Both need a durable run, event stream, cancel, checkpoints, artifacts and worker recovery. Their isolation differs: coding needs a writable repository and execution sandbox; research needs a restricted fetcher. Do a crash drill at the whiteboard and identify what is repeated, resumed or lost.
- **Compare quality and cost fairly** — Evaluate coding with hidden tests, review findings and accepted changes; research with claim support, coverage and human usefulness. Compare against a simple baseline at equal budget. Report p90 cost, not just average, because a few runaway runs dominate spending. State which human checks remain.

### Build
- **Two whiteboard interviews** — Conduct 40 minutes for each prompt, including one unexpected change midway. Accept when recordings contain requirements, state flow, security boundary, verification, scaling and failure recovery, and you explicitly update the design after the changed requirement.
- **Deep-dive cards** — Write 10 follow-ups you could not answer smoothly and prepare 90-second answers with an example or small diagram. Accept when, after a break of at least an hour and in shuffled order, you answer at least 8 without notes and distinguish facts from your design choice, and a repeat rehearsal is booked for next week.

### Prove
- Q: How would you scale a coding agent to 1,000 concurrent tasks?
  A: Separate durable control plane from ephemeral sandbox workers, estimate slots and image startup, warm common environments, enforce tenant quotas and store artifacts externally. Limit model throughput separately. Measure repository setup, test time and queue delay before choosing capacity.
- Q: How do you evaluate a deep research product?
  A: Use a versioned set of expert questions and score coverage, claim-level citation support, source quality, contradictions, clarity, latency and cost. Include blind human comparisons and equal-budget baselines; popularity or fluent prose is not proof of correctness.
- Q: Where is multi-agent useful in these systems, and where is it harmful?
  A: Independent research directions or isolated code review can benefit. Many agents editing connected files can conflict and lose assumptions. Parallelise separable discovery, but keep synthesis or integrated edits under one coherent owner with verification.

### Read
- [Open SWE](https://github.com/langchain-ai/open-swe) — an open coding-agent system to inspect
- [Claude multi-agent research](https://www.anthropic.com/engineering/multi-agent-research-system) — architecture and production lessons
- [SWE-bench site](https://www.swebench.com/) — benchmark variants and grading details

## Day 94: ML Fundamentals Interviewers Still Ask
Goal: Derive, implement and explain the small set of machine-learning basics that support every AI engineering decision.
Time: 150 minutes

### Learn
- **Loss, gradients and backpropagation** — For softmax cross-entropy, derive why the gradient with respect to logits is predicted probabilities minus the one-hot target. Trace a two-layer network with the chain rule. Compare SGD, momentum and AdamW, which separates weight decay from its adaptive update. Check one derivative numerically by changing a weight slightly.
- **Generalisation and data splits** — Bias is error from a model too restricted for the pattern; variance is sensitivity to training data. Use learning curves to distinguish them. Prevent leakage by splitting users, documents or time before preprocessing. Deliberately fit a scaler on all data, then describe how information reached validation.
- **Classification metrics** — Calculate precision, recall, F1, ROC-AUC and PR-AUC from a small table. Precision is correctness among predicted positives; recall is coverage of real positives. Change the threshold and watch both. With rare positives, PR-AUC often exposes problems hidden by accuracy or ROC. Choose metrics from error cost, not habit.
- **Core models and regularisation** — Explain linear and logistic regression, decision trees, random forests, gradient boosting, k-means and PCA. Know assumptions, objective, one failure and inference cost. L1 encourages exact zeros; L2 shrinks weights smoothly; dropout randomly removes activations during training only. Test scaling with k-means and trees.
- **Calibration and drift** — A calibrated score of 0.8 should be correct about 80% of the time across similar cases. Plot a reliability curve and compute a log loss. Covariate drift changes inputs; concept drift changes the input-output relation; label drift changes class frequency. Decide which signals are available when labels arrive two weeks late.

### Build
- **NumPy classifier** — Implement logistic regression with vectorised cross-entropy, L2, mini-batches and a gradient check. Accept when gradient error is below 1e-6 on a tiny case, held-out performance is close to scikit-learn, and a data-leakage version demonstrates its misleading result.
- **Rapid explanation set** — Record 90-second explanations for 12 fundamentals above. Accept when each contains intuition, one formula or number, one use and one failure mode, and you redo any answer that contains an unsupported "always" or "never".

### Prove
- Q: Precision is 90% and recall is 30%. What does that mean?
  A: Most cases the model flags are truly positive, but it finds only 30% of all real positives. This may suit expensive actions but is weak for safety detection. Lowering the threshold may increase recall at a precision cost.
- Q: Training loss is low and validation loss is high. What do you do?
  A: First check split leakage, mismatched preprocessing and metric bugs. If it is overfitting, use more representative data, simpler or regularised models, early stopping or augmentation. Inspect errors by group rather than changing every setting together.
- Q: Why can ROC-AUC look good on rare-event detection but the product still fail?
  A: ROC compares true and false positive rates. With many negatives, a small false-positive rate can produce far more false alarms than real events. PR-AUC and precision at the operating threshold better reveal that burden.

### Read
- [Google Machine Learning Crash Course](https://developers.google.com/machine-learning/crash-course) — metrics, data and generalisation
- [CS229 notes](https://cs229.stanford.edu/main_notes.pdf) — mathematical derivations
- [scikit-learn calibration](https://scikit-learn.org/stable/modules/calibration.html) — reliability curves and calibration methods

## Day 95: LLM Theory Rapid Fire
Goal: Answer 60 LLM questions clearly in 30-90 seconds each, with a formula, trade-off or small example instead of buzzwords.
Time: 140 minutes

### Learn
- **Transformer reasoning chain** — Explain tokenisation, embeddings, position encoding, queries, keys, values, causal mask, attention heads, residuals, normalisation and output logits in one connected flow. Derive `softmax(QK^T / sqrt(d_k))V` and explain scaling. Trace shapes for batch 2, sequence 8, width 64 and 4 heads without looking up code.
- **Inference mechanics** — Compare prefill and decode, KV cache, multi-query and grouped-query attention, temperature, top-p and speculative decoding. Attention computation without cached decoding repeats old work; caching trades memory for speed. Explain why low temperature reduces random choice but does not guarantee truth or identical output across systems.
- **Training and adaptation** — Connect pretraining, supervised tuning, preference tuning, reinforcement learning, LoRA and distillation to their data and objective. Explain what each cannot fix. For example, supervised tuning can teach format but does not provide reliable updated facts. Compare full fine-tuning with LoRA using memory, cost and expressiveness.
- **RAG and agent theory** — Answer retrieval recall versus precision, hybrid search, reranking, context placement, tool loops, memory, MCP, handoffs and evaluation. Tie each theory answer to a failure in your projects. If asked "how do you stop hallucination?", explain reduction and verification instead of claiming elimination.
- **Follow-up ladder** — Practise each answer in four layers: plain definition, mechanism, trade-off, production example. Then face "why?", "when not?" and "how would you measure it?". Say when you are unsure and reason from known facts. Memorised phrases usually fail at the second follow-up, so change one assumption mid-answer.

### Build
- **Sixty-card oral exam** — Randomly draw 60 cards from the previous 94 days and record answers in three groups of 20. Accept when each is marked correct, partial or wrong against notes, no answer exceeds 90 seconds, and at least 45 are correct with a trade-off or example.
- **Weak-concept repairs** — Select three missed concepts and demonstrate each with a small calculation or code experiment. Accept when, after at least an hour's break, you can explain each without notes and answer two new follow-ups, rather than merely rereading the original answer.

### Prove
- Q: Why divide attention scores by the square root of key dimension?
  A: If query and key components are independent with unit variance, their dot product variance grows with d_k. Dividing by its square root controls score size, preventing softmax from becoming too sharp and gradients from becoming very small.
- Q: Does temperature 0 make an LLM deterministic and correct?
  A: It usually selects the highest-scoring token, reducing sampling randomness. Numerical execution, batching or provider changes can still alter output, and the likeliest token may be wrong. Correctness needs evidence, verification or better system design.
- Q: Why does grouped-query attention reduce serving memory?
  A: Several query heads share key and value heads, so fewer KV tensors are stored per layer and token. This sits between separate KV heads and one shared KV head, trading memory efficiency against possible quality loss.

### Read
- [The Illustrated Transformer](https://jalammar.github.io/illustrated-transformer/) — visual refresher before oral practice
- [Attention Is All You Need](https://arxiv.org/abs/1706.03762) — original mechanism and scaling reason
- [Lil'Log: LLM Powered Autonomous Agents](https://lilianweng.github.io/posts/2023-06-23-agent/) — connected agent concepts

## Day 96: Implement-from-Scratch Coding Round
Goal: Code six common AI components correctly under time pressure while explaining shapes, edge cases and tests.
Time: 180 minutes

### Learn
- **Tensor questions** — Before coding attention, write every shape: batch, heads, query length, key length and head width. Mask before softmax with negative infinity, not after. Test one token, padding, causal masking and broadcast errors. State time and memory complexity, then explain how a KV cache changes the decoding step.
- **Ranking and sampling questions** — For sampling, apply temperature, top-k and top-p, always keep at least one token and renormalise. For BM25, include document frequency and length normalisation. Reciprocal rank fusion adds `1/(k + rank)` across lists. Handle empty queries, tied scores and duplicate documents, then test tiny hand-calculated examples.
- **Agent loop and async limiter** — An agent loop needs message history, tool validation, matched result ids, errors, maximum steps and cancellation. An async token bucket needs a lock, monotonic clock and refill calculation, while a semaphore limits simultaneous work instead. Avoid holding a lock during network calls. Use an injectable clock so tests are fast.

### Build
- **Six-part timed set** — Without assistance, implement masked multi-head attention, a top-p sampler, BM25, RRF, a tool agent loop with fake model, and an async token-bucket limiter. Spend at most 20 minutes each. Accept when each has at least four edge-case tests and stated complexity.
- **Debug and redo** — After the clock, run hidden or independently written tests, record defects and rewrite the weakest two from a blank file. Accept when all tests pass, second-attempt time improves or clarity improves, and you can explain each line that previously failed.

### Prove
- Q: How do you test a causal attention implementation?
  A: Change a future token and check that all earlier outputs remain unchanged. Also verify output shapes, attention rows sum to one over allowed keys, padding is ignored, one-token input works, and results match a trusted implementation with copied weights.
- Q: What is the difference between a semaphore and a token bucket?
  A: A semaphore controls how many operations run simultaneously. A token bucket controls work allowed over time and permits a burst up to capacity. Agent systems often need both, because short calls and long calls stress different limits.
- Q: What are common bugs in top-p sampling?
  A: Filtering unsorted probabilities, removing the token that crosses the threshold, allowing an empty set, forgetting to map sorted indices back, and failing to renormalise. Extremely low temperatures also need a greedy path to avoid division problems.

### Read
- [PyTorch scaled dot-product attention](https://docs.pytorch.org/docs/stable/generated/torch.nn.functional.scaled_dot_product_attention.html) — reference semantics after your own attempt
- [Python asyncio synchronization](https://docs.python.org/3/library/asyncio-sync.html) — locks and semaphores
- [Reciprocal Rank Fusion paper](https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf) — the original two-page method

## Day 97: Project Deep Dives, Resume and Portfolio
Goal: Turn six projects into truthful, testable evidence of engineering ability that survives aggressive follow-up questions.
Time: 150 minutes

### Learn
- **The project story arc** — Prepare context, user problem, constraint, your exact contribution, architecture, hardest failure, measured result, trade-off and next change. Create 2-minute and 10-minute versions. If AI assistance or tutorials helped, state what you designed, verified and changed. Ownership means defending every important decision, not pretending every line was original.
- **Depth questions** — For each project prepare: why this approach, simpler alternative, incorrect hypothesis, data model, failure recovery, security, evaluation, cost and tenfold scale. Bring actual numbers with sample size. Ask a friend or an AI to pick one component and continue asking "how?" until you reach the implementation or honestly reach your limit.
- **Resume evidence** — Use action, technical decision, measured outcome and scope. "Reduced mocked p95 from A to B on a 500-run load test" is honest; "served 500 users" is not. Make agent engineering, Python and system design visible in two seconds. Replace technology lists that have no project evidence.
- **Portfolio order** — Lead with the capstone and one contrasting project, such as RAG or research. Place demo, architecture, eval results and repository links close together. Remove broken demos, exposed keys and untested claims. Compare your materials with five current job descriptions and close a genuine evidence gap, not every keyword.
- **Behavioural stories from technical work** — Write STAR stories (situation, task, action, result) for failure, conflict, ambiguity, prioritisation and learning. Emphasise your actions and reflection. A solo project can show ambiguity or failure, but use real teamwork for conflict when available. Never invent a colleague, metric or company impact.

### Build
- **Interview evidence pack** — Produce one-page project sheets for the top three projects and a one-page resume. Accept when every number links to evidence, every bullet can survive five follow-ups, links work, and another person can identify your target role within 10 seconds.
- **Story rehearsal** — Record two project deep dives and five behavioural answers. Accept when project versions meet 2 and 10 minutes, behavioural answers are 2-3 minutes with clear actions and result, and a rerecording corrects at least three specific weaknesses.

### Prove
- Q: What did you personally contribute to this project?
  A: Name components, decisions and tests you owned, separate them from framework defaults, open-source code and assistance, then prove depth through one implementation detail and one hard failure. Honest boundaries make the rest of the claim more credible.
- Q: Tell me about a technical decision you would now change.
  A: Use a real decision, explain why it was reasonable then, the evidence that showed its cost, the migration you would make, and what you learned. Do not disguise a trivial library preference as a deep mistake.
- Q: How do you present project metrics without real users?
  A: State environment, sample, method, comparison and uncertainty: for example, 500 mocked runs on named hardware. Explain what the test proves and what it does not. Never call synthetic requests customers or lab estimates business savings.

### Read
- [Google: How we hire](https://www.google.com/about/careers/applications/how-we-hire/) — official stages and resume advice
- [Amazon interview preparation](https://www.amazon.jobs/en/software-development-interview-prep) — technical topics and leadership principles
- [Tech Interview Handbook: Behavioral](https://www.techinterviewhandbook.org/behavioral-interview/) — question bank and structure

## Day 98: Full Mock Interview 1
Goal: Complete a realistic multi-round interview day and collect evidence about what blocks a hiring decision.
Time: 240 minutes

### Learn
- **Interview conditions** — Use unseen prompts, a visible timer, no notes or assistance, and a shared editor without automatic completion. Treat breaks as real. State assumptions and recover aloud when wrong. The common mistake is pausing the clock to look something up, which measures an open-book exam you will not receive.
- **Signal by round** — Coding shows decomposition, correctness and tests; AI design shows prioritisation and judgement; project discussion shows ownership; behavioural answers show actions and learning. Correct final output with silent reasoning can still give weak evidence. After each round, write what an interviewer actually observed, not what you intended.
- **Rubric scoring** — Score each dimension 1-4 with quoted evidence: 1 missing, 2 needs help, 3 hireable independent work, 4 strong depth. Have another person, or an AI given this rubric, score before discussing. Do not average away a critical gap: excellent RAG knowledge cannot compensate for failing all coding tests in a coding interview.

### Build
- **Three-hour loop** — Do 45 minutes unseen DSA, 25 minutes AI component coding, 45 minutes AI system design, 30 minutes project deep dive and 20 minutes behavioural, with short breaks. Accept when all rounds are recorded, timed and completed without solutions or assistance.
- **Evidence-based review** — Score every round from your notes straight after it, then rewatch only the two weakest rounds, with a peer or mentor if available. Accept when every score cites an observation, those two rounds have timestamps or code lines, and you choose the top three weaknesses by interview impact rather than personal embarrassment.

### Prove
- Q: You realise halfway through a design that your database choice is wrong. What do you do?
  A: State the new requirement or evidence, explain the mismatch and compare one replacement. Update affected data flow and migration cost, then continue. A calm correction shows judgement; silently redrawing or defending a known mistake hides it.
- Q: What should you do when stuck for two minutes in coding?
  A: Restate the invariant or smallest example, explain the current obstacle and test a simpler approach. Ask a focused clarification if needed. Preserve working partial code and avoid jumping randomly between algorithms without explaining why.
- Q: How do you decide which mock weakness to fix first?
  A: Choose the gap that most often blocks a required interview signal and can improve soon. Use evidence from recordings and tests. Correct coding under time may matter more than adding another rarely asked framework feature.

### Read
- [interviewing.io guides](https://interviewing.io/guides) — detailed interview expectations
- [Google: How we hire](https://www.google.com/about/careers/applications/how-we-hire/) — official assessment stages
- [Tech Interview Handbook: Coding rubric](https://www.techinterviewhandbook.org/coding-interview-rubrics/) — signals beyond a passing solution

## Day 99: Repair Weak Areas with Evidence
Goal: Turn the three most damaging mock failures into demonstrated improvement instead of comfortable rereading.
Time: 150 minutes

### Learn
- **Find the real root cause** — "Bad at system design" may mean no estimates, poor prioritisation, weak storage knowledge or fear of speaking. Trace the first observable breakdown and write an if-then correction. For example: if I start naming tools before scope, then ask user, action, scale and failure questions first.
- **Deliberate practice** — Work at the edge of ability: attempt without notes, compare, correct one defect, then retrieve again. Change numbers or constraints so you cannot repeat a memorised answer. Limit each session to one measurable skill. Watching three solution videos feels productive but provides little evidence that you can perform independently.
- **Transfer and spacing** — Confirm the repair with an unfamiliar but related question later the same day and again tomorrow. A practised RAG diagram is not proof of design skill if a coding-agent prompt fails. Record success rate, time and hints. Keep a small error log with trigger, correction and next review date.
- **Performance recovery** — Practise a reset for freezing: pause, breathe, summarise known facts, choose the smallest next step. Say uncertainty precisely: "I know the queue is at least once; I would verify the exact visibility default." Do not fill silence with invented numbers. Repeat with one deliberately unfamiliar term.

### Build
- **Three repair cycles** — For each priority weakness run diagnose, 20-minute focused practice, new timed attempt and comparison. Accept when before and after evidence shows a concrete change, such as no missed edge case, clear estimation in five minutes, or a complete answer without hints.
- **Final review sheet** — Create one handwritten page of personal reminders, formulas, failure checks and story cues. Accept when it contains no full solutions, every cue came from an observed mistake, and you can expand each one aloud before looking elsewhere.

### Prove
- Q: How do you respond when you do not know an answer?
  A: Clarify the term, state what you know, reason through a likely approach and identify what must be checked. Separate fact from assumption. One honest boundary with sound reasoning gives more useful evidence than confident invention.
- Q: What is a better practice goal than "study system design more"?
  A: "In a new 35-minute design, define scope in five minutes, calculate concurrency, compare two storage choices and test one failure path without notes." It is observable, timed and based on previous mistakes.
- Q: How do you know a weakness is repaired?
  A: You solve a different problem under the original constraints without help, then repeat success after a delay. Immediate repetition of the same example measures memory. Compare the original error rate, time and explanation quality.

### Read
- [Learning How to Learn](https://www.coursera.org/learn/learning-how-to-learn) — retrieval, spacing and deliberate practice
- [Retrieval practice guide](https://www.retrievalpractice.org/) — evidence-informed ways to test memory
- [Google SRE: Postmortem culture](https://sre.google/sre-book/postmortem-culture/) — useful blameless root-cause thinking

## Day 100: Final Full Mock and Application Plan
Goal: Demonstrate interview readiness on unseen problems and begin a focused, measurable application process based on your actual evidence.
Time: 240 minutes

### Learn
- **Readiness decision** — Compare the final loop with Day 98 on the same rubric but new prompts. Mark each round ready, nearly ready or needs work, with evidence. Do not claim certainty: hiring depends on role, level, interviewer and competition. A strong decision may be to apply broadly now while scheduling target companies after two more mocks.
- **Application system** — Segment companies into dream, strong-fit and practice roles; read level, location, visa and domain requirements. Tailor the top resume evidence to each role. Track submitted date, referral, response, stage, feedback and next action. Aim for consistent weekly volume plus quality rather than waiting for a perfect portfolio.
- **Interview funnel diagnosis** — Few responses suggest targeting, resume or referral problems; failed screens suggest communication or fundamentals; failed loops need round-level evidence. Do not change everything after one rejection. Review weekly numbers and hypotheses, keeping sample sizes in mind. Ask recruiters for format and level, never for confidential questions.

### Build
- **Final unseen loop** — Complete 45 minutes DSA, 20 minutes AI coding, 50 minutes AI system design, 25 minutes project deep dive and 20 minutes behavioural. Accept when performance is recorded, scored independently if possible, and compared with Day 98 without hiding a declining area.
- **Thirty-day launch plan** — Plan 30 days that reach 30 suitable roles and 10 referral conversations, with final resume, portfolio links and weekly practice blocks. Accept when the first 10 roles are listed, one tailored application and one respectful message are ready for your review, a tracker exists, and each day has a realistic time limit.

### Prove
- Q: Why are you ready for an Agentic AI Engineer role?
  A: Connect the role's needs to evidence: a durable multi-tenant agent, measured retrieval and trajectory evals, safety controls and production failure tests. Explain one decision deeply, acknowledge one current gap and show how you learn from evidence.
- Q: Why this company and this team?
  A: Name a specific user problem or engineering challenge from their product or role, connect it to work you have done, and explain what you want to learn there. Avoid generic praise that could fit any company.
- Q: What will you do in your first 30 days in the role?
  A: Learn users, data and existing failure patterns; run the system locally; study traces, evals and incidents; ship a small safe improvement; then agree on a measured priority. Confirm team context instead of promising an immediate rewrite.

### Read
- [Google interview process](https://www.google.com/about/careers/applications/how-we-hire/) — review role-specific preparation
- [Meta interview preparation](https://www.metacareers.com/hiring-process/) — current process overview
- [Levels.fyi](https://www.levels.fyi/) — compare role levels and compensation context
