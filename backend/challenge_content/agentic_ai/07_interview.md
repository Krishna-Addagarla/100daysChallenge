# Phase: Interview Conversion
Outcome: You can design AI systems aloud, code core components from memory, defend your projects under pressure, and follow a data-driven application plan.

## Day 91: AI System Design Framework and Enterprise RAG Assistant
Goal: Lead a 45-minute AI system design interview from a vague prompt to defended trade-offs, with an enterprise assistant as the example.
Time: 140 minutes

### Learn
- **A 45-minute structure** — "Design an assistant for company documents" is far too big, so plan your minutes, and draw only when you know the users.
  - 6 minutes: users, limits, success. 5: numbers. 12: data flow
  - 15: two deep dives. 7: evaluation, safety, rollout
  - Ask only what changes the design: "May it act, or only answer?"
  - New since system design, day 13: minutes for evaluation
  Learn: [Agentic System Design Delivery Framework (Hello Interview)](https://www.hellointerview.com/learn/agentic-system-design/in-a-hurry/delivery) — read the table, "Requirements", "Deep Dives" and "Evals". Its minutes differ a little
  Done: you can say the five parts and their minutes without notes.
- **Numbers that shape AI systems** — Calculate only what decides something, such as "do the vectors fit into memory?"
  - 20 million vectors × 1,024 numbers × 4 bytes: about 82 GB, without the index
  - 16 questions per second, 10 seconds each: 160 answers at once (system design, day 12)
  - Tokens per question × questions per month × price: the monthly cost
  - Round, and say your guesses aloud
  Learn: [Capacity Planning (Qdrant docs)](https://qdrant.tech/documentation/capacity-planning/) — read "Dense Vectors", down to "HNSW Vector Indexes"
  Done: you can say how many GB remain with 1 byte per number: about 20.
- **Enterprise ingestion and permissions** — The index holds a copy of the documents and of their access lists, and both copies get old.
  - Each chunk carries source, version, tenant and allowed groups (days 21 and 25)
  - Filter inside the search, before the model sees any text
  - Follow one person who loses access: source, event, index, caches, old chats
  - For secret documents, ask the source again
  Learn: [Stale Permissions in RAG (First Given, a vendor)](https://firstgiven.com/blog/rag-document-acl-sync-stale-permissions) — read "Why revoked access still returns documents: two clocks"
  Done: you can say how many minutes a removed person could still find a document in your design.
- **Answer path and failure behaviour** — Draw the path of day 26, and say at each step what happens when it fails.
  - Rewrite, search with filter, rerank, pack, write, check citations, stream
  - Each step has a time limit
  - No evidence: code stops before the model is asked
  - Two rules disagree: show both, with dates
  Learn: [RAG (Hello Interview)](https://www.hellointerview.com/learn/agentic-system-design/core-concepts/rag) — read "Latency and Caching" and "RAG in Interviews"
  Done: you can say what the user sees if the reranker is down, and if nothing was found.
- **Evaluation, rollout and trade-offs** — Say how you will know that it works, before the interviewer asks.
  - Measure apart: right text found, answer supported, good refusals, forbidden texts shown
  - Start with one department and reading only, beside the old search
  - Prepare an alternative, such as a managed search. Which measurement would change your mind?
  Learn: [Evals (Hello Interview)](https://www.hellointerview.com/learn/agentic-system-design/evals) — read "Evals in System Design Interviews"
  Done: you can name one number that stops your rollout at once.

### Build
- **Timed enterprise assistant design** — Answer the whole question aloud and alone, as if an interviewer sat there.
  1. Prompt: an assistant for 100,000 employees and 10 million documents from several sources, each with its own permissions.
  2. Start a recording and a timer of 45 minutes. Take paper, and no notes.
  3. Ask your questions aloud, and answer them with a sensible guess.
  4. Draw two paths: how a document gets in, and how a question gets answered.
  5. Choose two deep dives. One is the lost permission.
  6. Compare with "Done". Note the largest gap.
  Done: in time, with both paths, lost permission, size of the vectors, evaluation, tracing and two deep dives. With 10 chunks per document, you got about 410 GB.

### Prove
- Q: How is AI system design different from ordinary system design?
  A: The same input can give different outputs, so I must measure quality and can't assume it. Tokens cost money, models change, and an agent can do harm. So evaluation, budgets and limits on actions join the design. APIs, data and scaling stay important.
- Q: How do you enforce document permissions in enterprise RAG?
  A: The user comes from the login. I copy access lists with each document, and filter inside the search, before the model sees text. Changes arrive quickly, and secret documents are checked at the source again. Cache keys contain the groups. I test with planted documents.
- Q: What would you deep-dive on for an enterprise assistant?
  A: First, updates with permissions, because a mistake shows secrets. Second, evaluation of answers, because nobody notices a wrong answer that sounds good. If speed or cost is the harder limit here, I change my choice and say why.

### Read
- [Agentic System Design in a Hurry: Introduction (Hello Interview)](https://www.hellointerview.com/learn/agentic-system-design/in-a-hurry/introduction) — what interviewers look for, as of January 2027
- [Design and develop a RAG solution (Microsoft)](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/rag/rag-solution-design-and-evaluation-guide) — every decision, step by step

## Day 92: Design a Support Agent at Scale and an LLM Gateway
Goal: Design one customer-facing agent and one shared platform, and handle the deep follow-up questions each of them attracts.
Time: 120 minutes

### Learn
- **Support agent requirements** — First agree which problems the agent may solve, and what "solved" means.
  - Ask for channels, languages, allowed actions and login
  - "Where is my order?" is easy, a refund is risky
  - Name one thing you would never automate, and why
  - Success: right result, and the customer doesn't come back
  Learn: [Support Agent (Hello Interview)](https://www.hellointerview.com/learn/agentic-system-design/problem-breakdowns/support-agent) — read "Functional Requirements" and "Non-Functional Requirements"
  Done: you can explain your "never" in two sentences.
- **Policy, state and action design** — Project 3 (days 46 to 48) is your answer: the model proposes, and code decides and pays.
  - Customer, order and refund status live in the database, not in the chat
  - Four cases: stranger's order, double refund, no reply after paying, account switched mid-chat
  Learn: [Support Agent (Hello Interview)](https://www.hellointerview.com/learn/agentic-system-design/problem-breakdowns/support-agent) — read "2) How do we prevent refunds that violate policy?" and "3) How does the agent recover if the worker restarts?"
  Done: for each case, you can name the check that stops the harm.
- **Human handoff and learning** — The person gets the whole case, and then the agent is silent.
  Word: containment — the share of chats that end without a person
  - Pass on: summary, evidence, actions, link to the chat
  - 7,500 of 10,000 chats end without a person: 75%. If 1,800 come back, 57%
  - Checked failures become test cases, not new rules
  Learn: [Containment Rate (Nextiva, a vendor)](https://www.nextiva.com/blog/containment-rate.html) — read "Why a High Containment Rate Can Hide Failure" and "Score the quality of every human handoff"
  Done: you can say why hiding the "talk to a person" button improves the number.
- **LLM gateway responsibilities** — Many teams call many models through one service, so keys, limits and costs are in one place.
  - Login, adapters, streaming, routing, budgets, fallback
  - Any copy of it serves any request. Counters live in a shared store
  - Write logs in the background
  Learn: [What Is an AI Gateway? (OpenRouter, a vendor)](https://openrouter.ai/blog/insights/llm-gateway/) — read "What an AI Gateway Actually Does"
  Done: you can draw it between three teams and two providers.
- **Gateway deep dives** — You don't know how long an answer will be, so reserve first and correct later (day 78).
  Word: fail open, fail closed — when a check is broken, let requests through, or stop them
  - Logging broken: go on. Login or strict budget broken: stop
  - Fallback must respect data rules, tool format and quality (day 71)
  Learn: [Multi-Tenant Token Budgets (DEV Community)](https://dev.to/gabrielanhaia/multi-tenant-token-budgets-quota-patterns-that-dont-starve-your-best-customers-2op6) — read "Pattern 1: token bucket sized in upstream tokens, not requests"
  Done: prompt 3,000 tokens, at most 1,000 out, cancelled after 200: 4,000 were reserved, and 800 go back.

### Build
- **One timed design** — Choose the system that is harder for you, and design it aloud in 25 minutes.
  1. Start a timer and a recording. Use no notes.
  2. Minutes 0 to 5: requirements and two numbers. 5 to 15: one picture. 15 to 25: one deep dive.
  3. Support agent: draw the states of a refund, and the moment when a person takes over.
  4. Gateway: show atomic reservation, a broken stream, and one customer who sends too much.
  5. Take 5 minutes to add what is missing in another colour.
  Done: all points of step 3 or 4 are on paper, and you know which you forgot.
- **Trade-off drill** — Practise four choices that interviewers question in both designs.
  1. Take: build or buy, and workflow or agent.
  2. Then: one limit worldwide or per region, and logging before or after the answer.
  3. For each, write five short lines: choice, reason, cost, risk, what would change your mind.
  4. Say each one aloud in 60 seconds.
  Done: each answer names a disadvantage of your choice, and a number that reverses it.

### Prove
- Q: What is the main success metric for a support agent?
  A: Correctly solved problems, counted per kind of request. I check the final state in the database, and whether the customer comes back. I also watch satisfaction, handoffs, time and cost. Containment alone misleads, because annoyed customers leave too.
- Q: How can an LLM gateway enforce token rate limits before output length is known?
  A: It reserves the input plus the highest allowed output in one atomic step, or refuses. When the stream ends, it books the real use and gives back the rest. Cancelled answers count too, and forgotten reservations expire.
- Q: Should gateway failover always switch providers automatically?
  A: No. The data may not be allowed there, and tools, quality or quota may not fit. If text was already sent, a switch repeats it. I switch only between models I tested, and otherwise return a clear error.

### Read
- [LiteLLM AI Gateway (docs)](https://docs.litellm.ai/docs/simple_proxy) — a real gateway
- [τ-Bench (Sierra)](https://sierra.ai/blog/benchmarking-ai-agents) — why one success isn't enough

## Day 93: Design a Coding Agent and Deep Research System
Goal: Defend the design of two agents that run for a long time, especially isolation, checking, state and cost.
Time: 130 minutes

### Learn
- **Coding agent scope and lifecycle** — One task goes from issue to pull request, in its own sandbox and branch.
  - Ask: in the background, or together with a person? How many at once?
  - After a crash, start the branch clean. Never mix two attempts
  - The agent opens the pull request. A person merges it
  Learn: [Background and cloud agents (Flavio Copes)](https://flaviocopes.com/background-cloud-agents/) — read "The five-phase unattended worker"
  Done: you can draw the five phases, and mark where the keys are.
- **Coding context and correctness** — The agent finds the few files it needs, and proves its fix (day 59).
  Word: flaky test — a test that sometimes passes and sometimes fails, with the same code
  - Context: repository rules, search, test errors. Never the whole repository
  - Proof: a failing test turns green, all others stay green, small diff
  - Keep hidden tests, because green can still be wrong
  Learn: [AI Code Review Bot (Hello Interview)](https://www.hellointerview.com/learn/agentic-system-design/problem-breakdowns/code-review-bot) — read deep dive 1, "How can we make the bot more efficient at finding relevant code?"
  Done: you can say what your agent does without any tests.
- **Research plan and evidence** — Project 4 (days 61 and 62) is your answer: brief, questions, evidence, one writer.
  - Limit the number of questions, and the depth of each
  - Explain copies, different dates, closed pages and planted orders
  - Code checks every citation, and removes unknown ones
  Learn: [Deep Researcher Agent (NVIDIA docs)](https://docs.nvidia.com/aiq-blueprint/latest/architecture/agents/deep-researcher.html) — read "Phase 2" to "Phase 5", and skip the file names
  Done: you can follow one sentence of a report back to its quote and its page.
- **Long-running execution** — Both are runs as on day 77: saved state, events, cancel, replaceable workers.
  - Coding needs a place to run code. Research needs a limited fetcher
  - A crash: what is repeated, what continues, what is lost?
  Learn: [How we built our multi-agent research system (Anthropic)](https://www.anthropic.com/research/multi-agent-research-system) — read "Production reliability and engineering challenges"
  Done: you drew a crash during the tests and one during a page fetch.
- **Compare quality and cost fairly** — Test your agent against a simpler version with the same budget.
  - Coding: hidden tests, review comments, changes that were accepted
  - Research: supported claims, covered questions, value for an expert
  - Eight runs at $1, two at $16: average $4. So show p90 too
  Learn: [Demystifying evals for AI agents (Anthropic)](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) — read "Evaluating coding agents" and "Evaluating research agents"
  Done: you can name one check per system that a person must still do.

### Build
- **One whiteboard interview** — Take the system that is harder for you, and let a surprise change it.
  1. Write surprises on paper slips: ten times more tasks, no internet, half the budget, secret data.
  2. Start a recording and a timer of 30 minutes. Draw and speak without notes.
  3. At minute 15, draw one slip without looking.
  4. Say what stays and what changes. Correct the picture visibly.
  5. Listen only to minutes 15 to 20, and note one sentence you would say better.
  Done: the picture shows requirements, states, security wall, checking, scaling and a crash, and the surprise changed something.
- **Deep-dive cards** — Collect the questions that still hurt, and answer them from memory.
  1. Write 10 follow-up questions that you couldn't answer well, one per card.
  2. On the back, write key words and one example. Mark each: fact, or your own choice.
  3. After a break of an hour or more, shuffle. Answer each card aloud in at most 90 seconds.
  4. Put a repeat into your calendar for next week.
  Done: 8 of 10 worked without looking at the back.

### Prove
- Q: How would you scale a coding agent to 1,000 concurrent tasks?
  A: A small, durable part keeps tasks and states, and many short-lived sandboxes do the work. Images are prepared, each customer has a limit, and results are saved outside. Model quota is a separate limit. First I measure setup, test and waiting time.
- Q: How do you evaluate a deep research product?
  A: With a fixed set of questions written by experts. I score covered points, claims supported by their source, quality of sources, time and cost. People compare blind with a simple agent on the same budget. Fluent text proves nothing.
- Q: Where is multi-agent useful in these systems, and where is it harmful?
  A: Useful for separate work: research questions, or a review by a fresh agent. Harmful when several agents edit connected files, because each makes other assumptions. So I search in parallel, but one agent writes.

### Read
- [Open SWE, now called Robin (LangChain, GitHub)](https://github.com/langchain-ai/open-swe) — read "How it works" and "Control and safety"
- [Effective harnesses for long-running agents (Anthropic)](https://www.anthropic.com/research/effective-harnesses-for-long-running-agents) — how work continues in a new session

## Day 94: ML Fundamentals Interviewers Still Ask
Goal: Derive, build and explain the small set of machine-learning basics that stand behind AI engineering decisions.
Time: 135 minutes

### Learn
- **Loss, gradients and backpropagation** — Training asks for every weight: if it grows, does the error rise or fall?
  Word: backpropagation — calculating all gradients from the last layer back to the first
  - Softmax with cross-entropy: each score's gradient is probability minus target
  - Plain steps against it: SGD. Momentum keeps part of the last step
  - AdamW adapts each step, and shrinks weights separately
  Learn: [Minimal Neural Network Case Study (Stanford CS231n)](https://cs231n.github.io/neural-networks-case-study/) — read "Compute the loss" and "Computing the Analytic Gradient with Backpropagation"
  Done: for scores 2, 1, 0 and the first class correct, you get -0.33, 0.24 and 0.09.
- **Generalisation and data splits** — A model must work on new data, so the test data must stay unseen.
  Word: bias — error because the model is too simple for the pattern
  Word: leakage — test data influences the training
  - 20% error in training, 21% in the test: bias. 1% and 15%: variance, or overfitting
  - Split first. Only then calculate averages or choose columns
  - Keep each customer on one side
  Learn: [Common pitfalls (scikit-learn docs)](https://scikit-learn.org/stable/common_pitfalls.html) — read "Data leakage"
  Done: you can explain why scaling before the split leaks.
- **Classification metrics** — Precision: how many alarms are real? Recall: how many real cases did you find?
  Word: ROC-AUC — how often a real case gets a higher score than a negative one
  - F1 joins both: `2PR/(P+R)`
  - 10 real cases in 1,000: you flag 8, and 99 others. Recall 80%, precision 7%
  - ROC-AUC can hide this. PR-AUC, made of precision and recall, shows it
  Learn: [Accuracy, recall, precision (Google Crash Course)](https://developers.google.com/machine-learning/crash-course/classification/accuracy-precision-recall) — read "Recall" to "Precision"
  Done: scores .9, .8, .7, .4, .3, .2 with truth 1, 0, 1, 1, 0, 0: you get 67% and 67% at .5, and 75% and 100% at .35.
- **Core models and regularisation** — For each model, know its idea, one weakness and its running cost.
  - Regression: a weighted sum. Tree: questions in a row
  - Random forest: many trees vote. Boosting: each corrects the last ones
  - k-means finds groups, PCA finds fewer columns. Both need scaled data
  - Against overfitting: L1 makes weights zero, L2 small. Dropout only in training
  Learn: [Supervised Learning cheatsheet (Stanford CS 229)](https://stanford.edu/~shervine/teaching/cs-229/cheatsheet-supervised-learning/) — read "Linear models" and "Tree-based and ensemble methods"
  Done: you can say why metres or millimetres change k-means, not a tree.
- **Calibration and drift** — When a model says 80%, it should happen about 8 times in 10.
  - Log loss for "80%": 0.22 if it happens, 1.61 if not
  - Three drifts: inputs change, a class gets more frequent, the rule changes
  - Labels come late? Until then, watch inputs and predictions
  Learn: [Probability calibration (scikit-learn docs)](https://scikit-learn.org/stable/modules/calibration.html) — read the start and "Calibration curves"
  Done: you can draw the curve of a model that is too sure.

### Build
- **NumPy classifier** — Write logistic regression yourself, prove the gradient, then fool yourself on purpose.
  1. Draw 2,000 rows with 5 normal columns, and true weights `[2, -1, 0.5, 0, 1]`. `y` is 1 with probability `1/(1+exp(-X@w))`.
  2. Write `loss_and_grad(w, b, X, y, l2)`: average cross-entropy plus `l2/2*sum(w**2)`, no loop over rows.
  3. Check on 5 rows: change one weight at a time, and compare with `(loss(w+h)-loss(w-h))/(2*h)`, `h=1e-5`.
  4. Train on 1,500 rows: batches of 64, learning rate 0.1, `l2` 0.01, 20 passes. Test on 500, also with the true weights.
  5. Leak: 200 rows, 10,000 random columns, `y` by coin. Keep the 25 columns most correlated with `y`, split 150 to 50, train and test.
  6. Repeat, but split first, and choose from the 150 only.
  Done: gradients differ by less than `1e-6`. Your accuracy is within 3 points of the true weights. The leak shows about 75 to 98%, the honest test swings around 50%.

### Prove
- Q: Precision is 90% and recall is 30%. What does that mean?
  A: Nine of ten alarms are right, but 7 of 10 real cases are missed. That suits expensive actions, not safety. A lower threshold finds more, usually with more false alarms.
- Q: Training loss is low and validation loss is high. What do you do?
  A: First I look for mistakes: different preprocessing, a wrong split, a bug in the metric. For overfitting: more data, a simpler model, regularisation or stopping earlier.
- Q: Why can ROC-AUC look good on rare-event detection but the product still fail?
  A: ROC uses the share of negatives that are flagged. With 10 real cases in 1,000, flagging 10% of the rest means 99 false alarms. The curve looks good, but people ignore the alarms. So I check precision too.

### Read
- [The AI/ML Engineer Interview Guide, Part 1 (Substack, June 2026)](https://thecuriousmak.substack.com/p/the-aiml-engineer-interview-guide) — says these basics may still be tested
- [What applied-AI engineer interviews test (techinterview.org, July 2026)](https://www.techinterview.org/post/3233476824/ai-engineer-interview-rag-agents-evals/) — says RAG and agent teams mostly dropped them

## Day 95: LLM Theory Rapid Fire
Goal: Answer 60 LLM questions clearly in 30 to 90 seconds each, with a formula, a trade-off or a small example, and no buzzwords.
Time: 115 minutes

### Learn
- **Transformer reasoning chain** — Explain in one story how text goes in and the next token comes out (days 1 to 3).
  - The chain: tokens, embeddings, position, attention, MLP, scores, softmax
  - Around each step: residual connection and normalisation
  - Write `softmax(Q K^T / sqrt(d_k)) V`, and say where the causal mask goes
  Learn: [Transformer Explainer (Georgia Tech)](https://poloclub.github.io/transformer-explainer/) — type a sentence, click through the picture, and read "Transformer Architecture"
  Done: batch 2, 8 tokens, width 64, 4 heads: you can derive `[2, 4, 8, 16]` for Q and `[2, 4, 8, 8]` for the scores.
- **Inference mechanics** — Explain why the first token is slow, and why memory runs out (days 4 and 82).
  - Prefill reads all at once, decode writes one token at a time
  - The KV cache saves work and costs memory. GQA makes it smaller
  - Low temperature means less chance, not more truth
  - Speculative decoding helps little when the server is already busy
  Learn: [What LLM interviewers ask about transformers (techinterview.org, July 2026)](https://www.techinterview.org/post/3233476821/what-llm-interviewers-ask-about-transformers/) — read "KV cache and why long context gets expensive" and "Inference tricks worth naming out loud"
  Done: you can say what you check when only the first word is slow.
- **Training and adaptation** — For each method, say what data it needs and what it can't repair (days 5, 83 and 84).
  - Examples teach format, pairs teach taste, checkable rewards teach problem solving
  - None of them reliably adds fresh facts. Retrieval does
  - LoRA: a small correction. Full training changes more, and costs more
  - Distillation copies the teacher's mistakes too
  Learn: [What LLM interviewers ask about transformers (techinterview.org, July 2026)](https://www.techinterview.org/post/3233476821/what-llm-interviewers-ask-about-transformers/) — read "RAG versus fine-tuning, the answer that fails people"
  Done: for "it must know our new prices" and "it must always answer in our style", you can choose a method and defend it.
- **RAG and agent theory** — Connect every answer with something that broke in your own projects.
  - Search: recall or precision, hybrid, reranking, place in the prompt
  - Agents: loop, limits, memory, MCP, handoffs, end state
  - "How do you stop hallucination?" Say reduce and check, never "eliminate"
  Learn: [Agents & Harnesses (Hello Interview)](https://www.hellointerview.com/learn/agentic-system-design/core-concepts/agents-and-harnesses) — read "Common deep dives". Answer each question yourself first
  Done: you have one true failure of your own for each.
- **Follow-up ladder** — Expect deeper and deeper questions, so build each answer in four steps.
  - Definition, how it works, trade-off, example from a project
  - Then expect: "Why?", "When not?", "How would you measure it?"
  - Change one assumption yourself: "With only 20 documents, I wouldn't search at all"
  - Not sure? Say so, and reason from what you know
  Learn: [What applied-AI engineer interviews test (techinterview.org, July 2026)](https://www.techinterview.org/post/3233476824/ai-engineer-interview-rag-agents-evals/) — read "The retrieval round" and "Agents, and the ways they fail"
  Done: you climbed all four steps for "reranking", and then answered the three questions.

### Build
- **Sixty-card oral exam** — The "Prove" questions of days 1 to 94 are your cards: three per day, 282 in total.
  1. In Python, run `import random`, then `[(d, random.randint(1, 3)) for d in random.sample(range(1, 95), 60)]`. Each pair: day, question.
  2. Start a recording. Answer 20 cards, each in about 30 seconds and without looking at the answer.
  3. Then open the answers: right, half or wrong. Take about 3 minutes per group.
  4. Do the second and the third group in the same way.
  5. Take the three worst cards into tomorrow. Answer each in 90 seconds, with all four steps of the ladder.
  Done: at least 45 of 60 are right, with a trade-off or an example. Fewer? Repeat the weak days first.

### Prove
- Q: Why divide attention scores by the square root of key dimension?
  A: A score is a sum of `d_k` products, so its variance grows with `d_k`. Without the division, softmax gives almost everything to one token, and the gradients become tiny. Dividing by the square root brings the variance back to about 1.
- Q: Does temperature 0 make an LLM deterministic and correct?
  A: Neither is guaranteed. It takes the most likely token, so there is less chance. But batching, hardware or a model update can still change the output, and the most likely token can be wrong. Truth needs sources, checks or tests.
- Q: Why does grouped-query attention reduce serving memory?
  A: Several query heads share one key head and one value head, so the KV cache stores fewer numbers per token and layer. With 32 query heads and 8 shared ones, it is four times smaller. The price can be a little quality.

### Read
- [45+ AI Engineer Interview Questions (Aced, formerly Exponent)](https://www.aced.io/blog/ai-engineer-interview-questions) — questions that candidates reported, as of January 2027
- [The Illustrated Transformer (Jay Alammar)](https://jalammar.github.io/illustrated-transformer/) — if a step of the chain is still unclear

## Day 96: Implement-from-Scratch Coding Round
Goal: Code four common AI components correctly under time pressure, while you explain shapes, edge cases and tests.
Time: 125 minutes

### Learn
- **Tensor questions** — Write the shape beside every line of attention, before you write the code (day 2).
  - Scores: `[batch, heads, query length, key length]`
  - Mask first, softmax second: never the other way round
  - No row may look at padding, so mask these keys too
  - With a KV cache, the query length is 1, and the key length grows
  Learn: [Scaled dot product attention (PyTorch docs)](https://docs.pytorch.org/docs/2.15/generated/torch.nn.functional.scaled_dot_product_attention.html) — read the code under "Efficient implementation equivalent to the following"
  Done: you can say what `True` means in its mask (this token takes part) and in yours of day 2 (blocked).
- **Ranking and sampling questions** — Both look easy on paper, so the points are in the edge cases.
  - Order: temperature, top-k, top-p, divide by the new sum, draw
  - Chances 40, 30, 20, 10% and p = 0.5: keep two, now 57% and 43%
  - BM25 needs rarity and length, RRF only places (day 16)
  - Test equal scores, an empty question, and the same document twice
  Learn: [Top-k / Top-p Sampling (TorchCode)](https://albanna-tutorials.com/torchcode/32_topk_sampling.html) — read "Algorithm" now, and "Reference Solution" only after the exercise
  Done: you can explain why keeping only tokens with `cumsum <= p` is a bug. With p = 0.3, it keeps nothing.
- **Agent loop and async limiter** — Both are short, and both are judged by what happens when something goes wrong.
  - Loop: every call ID gets a result, also an unknown tool or broken JSON
  - A step limit, with its own status
  - Bucket: refill, check and take under one lock. Wait and call the network outside it
  - Pass the clock in, so tests don't wait
  Learn: [Build a Tool-Using Agent in 80 Lines (DEV Community, older model name)](https://dev.to/gabrielanhaia/build-a-tool-using-agent-in-80-lines-of-python-5aj2) — read "The shape of the loop" and "The agent loop"
  Done: you can name three ways a tool call fails, and what the model gets back.

### Build
- **Four-part timed set** — 80 minutes: empty files, no notes, no AI. At most 20 minutes each, tests included. Speak while you work.
  1. Attention: `forward(x, pad, causal)`, where `pad` is `True` for real tokens. Use `nn.Linear`, but no ready attention function.
  2. Sampler: `top_p(logits, p, temperature)`. Return the kept tokens with their new chances, then draw one. Temperature 0 takes the best.
  3. Agent: `run(model, tools, task, max_steps)`. The fake model returns prepared replies.
  4. Limiter: `TokenBucket(rate, capacity, now, sleep)` with `async acquire(n)`. In tests, `sleep` only moves your clock forward.
  5. For each one: two edge-case tests, and time and memory as a comment. Time over? Stop, and note what is missing.
  Done: four files with at least eight tests, and you know which one stopped you.
- **Debug and redo** — 20 minutes. Now check with tests that you didn't choose yourself.
  1. Attention: change the last token. Earlier outputs stay equal. Then `causal=False`: change a padding token, and real outputs stay equal. Try one token.
  2. Sampler: p = 0 keeps one token. The example above gives 57% and 43%, also when the tokens are mixed.
  3. Agent: one reply with a good call, an unknown tool and broken JSON gives three results. An endless model stops at `max_steps`.
  4. Limiter, 10 per second, capacity 5: the 5th call starts at 0.0, the 6th at 0.1, the 15th at 1.0. `acquire(6)` is refused.
  5. Write each bug down in one line. Then write the weakest file again, from empty.
  Done: all tests pass, and you can explain each line that was wrong.

### Prove
- Q: How do you test a causal attention implementation?
  A: I change a later token: all earlier outputs must stay the same. I also check shapes, rows that sum to 1, padding that has no effect, and a single token. Finally, I copy the weights and compare with PyTorch's function.
- Q: What is the difference between a semaphore and a token bucket?
  A: A semaphore limits how many calls run at once. A token bucket limits how many start over time, and allows a burst up to its capacity. Long calls hit the first limit, and many short ones hit the second. So agents often need both.
- Q: What are common bugs in top-p sampling?
  A: Not sorting first, dropping the token that crosses the limit, or keeping nothing. Also forgetting the original positions after sorting, or the new sum. Temperature 0 divides by zero, so it needs its own path.

### Read
- [Rate Limiters (asyncio for AI Applications)](https://abdulsaleh.github.io/asyncio-for-ai/rate-limiters.html) — "Step 2 - Solution" shows why the lock is free while you wait
- [45+ AI Engineer Interview Questions (Aced)](https://www.aced.io/blog/ai-engineer-interview-questions) — "AI-assisted and practical coding": other tasks that candidates reported, such as retries and a key-value store

## Day 97: Project Deep Dives, Resume and Portfolio
Goal: Turn your strongest projects into true, checkable proof of your engineering that survives hard follow-up questions.
Time: 135 minutes

### Learn
- **The project story arc** — A stranger must understand your project in two minutes, and still find something to ask after ten.
  - Short: user problem, your part, hardest choice, result
  - Long: also failure, trade-off, next change
  - End with: "Where shall I go deeper?"
  - Tutorial or AI helped? Say so, and what you designed, checked and changed
  Learn: [The Project Deep Dive Interview (Star Interview, November 2026)](https://www.starinterview.io/blog/the-project-deep-dive-interview-walk-them-through-your-work) — read "Lead the walkthrough, then hand it back" and "The we trap"
  Done: you can say your capstone's two minutes, with the result before the end.
- **Depth questions** — The interviewer asks "how?" until you reach your limit, so go there first yourself.
  - Nine cards: reason, simpler way, wrong idea, data, crash, security, evaluation, cost, ten times more
  - Give each number its sample: "210 runs with a fake model"
  - A limit is fine if you say it
  Learn: [The Project Deep Dive Interview (Star Interview)](https://www.starinterview.io/blog/the-project-deep-dive-interview-walk-them-through-your-work) — read "Four passes to prepare"
  Done: for one part, you answered "how?" five times in a row.
- **Resume evidence** — Each line says what you did, how you did it, and what came out.
  - Honest: "Cut p95 from 9 to 4 seconds in 500 runs with a fake model"
  - Not honest: "served 500 users"
  - Remove every tool that no project proves
  - Google (2 January 2027): start from an empty page for each job, and include data
  Learn: [Our hiring process (Google Careers)](https://www.google.com/about/careers/applications/how-we-hire/) — read "Your resume"
  Done: each line has an action, a decision and a true result.
- **Portfolio order** — Show two projects, not nine: the capstone, and one that is different, such as RAG or research.
  - For each, close together: demo, architecture, eval results, code
  - Delete broken demos, keys, and claims without a test
  - A decision record (day 85) shows your judgement
  Learn: [Software Engineer Job Search (Underdog.io, a job platform, October 2026)](https://underdog.io/blog/software-engineer-job-search) — read "Three Artifacts That Carry Weight"
  Done: a stranger reaches your eval results with two clicks.
- **Behavioural stories from technical work** — Your eight stories exist already (system design, days 94 and 95). Today, check what your projects add.
  - Working alone can show failure, unclear goals, priorities and learning
  - A conflict needs real other people
  - AI may polish your words, never invent the event
  Learn: [Guidance on Candidates' AI Usage (Anthropic, updated July 2025)](https://www.anthropic.com/candidate-ai-guidance) — read "How to collaborate with Claude during each stage of our process", and the table below it
  Done: your story list has two project events, or you know why none fits.

### Build
- **Interview evidence pack** — 65 minutes: one page for each of your two projects, and a resume of one page.
  1. Write each project page in five parts: two-minute story, decisions, what broke, numbers, what you would change.
  2. Put a link beside every number: eval report, load test or commit. No link? Delete the number.
  3. Open five current job ads. Mark what at least three of them ask for.
  4. Write the resume for these jobs, with your target role and best proof at the top.
  5. Click every link in a private browser window.
  6. Show somebody the resume for 10 seconds: which job do you want? Alone? Look yourself tomorrow morning.
  Done: every number has a link, every line survives five questions, and you know your largest gap to the ads.
- **Story rehearsal** — 35 minutes, recorded, with your project pages turned face down.
  1. Tell one project in 2 minutes. Then tell it in 10.
  2. Mix your nine cards. Answer four of them, one minute each.
  3. Tell three behavioural stories: a failure, unclear requirements, and a choice between two tasks. Two to three minutes each.
  4. Listen only to the 2-minute version and the weakest answer. Say both again.
  Done: both versions fit their time, and each story has your own action and a true result.

### Prove
- Q: What did you personally contribute to this project?
  A: Example: "I designed the approval flow and wrote the tests for it. The queue is a library, and an AI assistant drafted the page. My hardest bug was a lease that ended too early." Use only your own, true parts.
- Q: Tell me about a technical decision you would now change.
  A: I take a real one: why it made sense then, which evidence showed its price, how I would change it, and what I learned.
- Q: How do you present project metrics without real users?
  A: I say how I measured: "500 runs, fake model, my laptop, compared with the version before." Then I say what this proves, and what it doesn't. I never call test requests customers.

### Read
- [Writing your résumé (Tech Interview Handbook)](https://www.techinterviewhandbook.org/resume/) — "How to write projects for a Software Engineer" has examples

## Day 98: Full Mock Interview
Goal: Complete a realistic interview day with five rounds, and collect proof of what would block a yes.
Time: 240 minutes

### Learn
- **Interview conditions** — Do this before the other two tracks, while you're fresh. First read all three topics.
  - Unseen tasks, a visible timer, a plain editor. No notes, no AI, no pause
  - OpenAI's page (2 January 2027): final interviews typically take 4 to 6 hours
  - It also says that some rounds allow AI tools. Your recruiter knows
  - A mistake? Say it aloud and repair it
  Learn: [Interview guide (OpenAI)](https://openai.com/interview-guide/) — read "Interview process"
  Done: recorder, timer, paper and water are ready, and your phone is in another room.
- **Signal by round** — An interviewer can only write down what you say or show. A right answer in silence proves little.
  - Coding: a plan, correct code, your own tests
  - AI design: what you do first, what you leave out, and why
  - Project: your own decisions. Behaviour: your actions, and what you learned
  Learn: [Agentic System Design: Introduction (Hello Interview)](https://www.hellointerview.com/learn/agentic-system-design/in-a-hurry/introduction) — read "What Interviewers Are Probing"
  Done: for each of the five rounds, you can name one sentence that you want to be quoted.
- **Rubric scoring** — Four points, and each score needs a quote or a line of code.
  - 1: missing. 2: needed help. 3: good, alone. 4: strong and deep
  - In system design, day 99, the same scale runs from "strong no" to "strong yes"
  - Never take the average. Great RAG answers don't repair failed coding
  Learn: [Coding interview rubrics (Tech Interview Handbook)](https://www.techinterviewhandbook.org/coding-interview-rubrics/) — read "Candidate scoring methodology" and "How does your score impact the result?"
  Done: five empty score lines are on paper.

### Build
- **Three-hour loop** — 185 minutes, recorded and aloud. Read each step only when its time starts. In the breaks, write a score and a quote, then rest.
  1. 0 to 45, coding: LeetCode 1209 and 1642. Test by hand, then submit each one once.
  2. 50 to 75, AI component: flip a coin. Heads is task A below, tails is task B.
  3. 80 to 125, AI design: flip again. Heads: "An agent that investigates alerts at night". Tails: "A personal assistant with email, calendar and browser".
  4. 130 to 160, project: 10 minutes of story. Then draw your cards from day 97, two minutes each.
  5. 165 to 185, behaviour: three random questions from the list in system design, day 94. One follow-up each (day 95).

  **Task A, beam search:** `nxt(text)` gives the chance of each next letter, and `#` ends a text. At each step, keep only the `width` best texts. Return the best ended one. Here, width 1 gives `ax#` (20%), and width 2 gives `bz#` (36%):

  ```python
  T = {"": {"a": .5, "b": .4, "#": .1}, "b": {"z": .9, "#": .1},
       "a": {"x": .4, "y": .35, "#": .25}}
  nxt = lambda text: T.get(text, {"#": 1.0})
  ```

  **Task B, join a stream:** pieces of several tool calls arrive mixed, such as `{"i": 0, "args": "{\"x\":"}`. Join them by `i`, and parse the arguments. Mark broken JSON, and don't crash.
  Done: five rounds are recorded, each ended on time, and nobody helped you.
- **Evidence-based review** — 35 minutes. Your feeling can be wrong, so use the recording.
  1. Check your five scores. No quote or code line? Then the score goes down by one.
  2. Replay 10 minutes of each of the two weakest rounds. Write down the minute where it went wrong.
  3. Compare your design with its solution under "Read".
  4. Choose three weaknesses that block a yes, not the three most embarrassing ones.
  Done: five scores with proof, two exact minutes, and three weaknesses in order. Number one is tomorrow's work.

### Prove
- Q: You realise halfway through a design that your database choice is wrong. What do you do?
  A: I say it: "We need X, and this store can't do it." I compare one replacement, change the drawing where data flows differently, and name the cost of moving. Then I go on. Hiding it looks worse.
- Q: What should you do when stuck for two minutes in coding?
  A: I go back to the smallest example, and say what blocks me. I offer the simple slow solution, and keep code that works. If I still don't see it, I ask one exact question. I don't jump silently between ideas.
- Q: How do you decide which mock weakness to fix first?
  A: I take the one that most often turns a yes into a no, and that can improve within days. The recording decides, not my feeling. Correct code in time usually beats one more rare framework feature.

### Read
- [Incident Investigation Agent (Hello Interview)](https://www.hellointerview.com/learn/agentic-system-design/problem-breakdowns/incident-investigation-agent) — only after the loop: heads, step 3
- [Personal Assistant (Hello Interview)](https://www.hellointerview.com/learn/agentic-system-design/problem-breakdowns/personal-assistant) — only after the loop: tails, step 3
- [What Meta and Google's AI-enabled coding rounds test (techinterview.org, August 2026)](https://www.techinterview.org/post/3233477234/meta-google-ai-enabled-coding-interview/) — both are new, so ask if your loop has one

## Day 99: Repair Weak Areas with Evidence
Goal: Turn your most damaging mock failure into proof of improvement, instead of comfortable rereading.
Time: 45 minutes

### Learn
- **Find the real root cause** — "Bad at design" can't be repaired. "I drew boxes before asking for numbers" can. Leave hours between this and today's full loop.
  - Go to the minute you noted yesterday, and find the first wrong step
  - Was it knowledge, speaking or time?
  - Write a rule: "If I want to name a tool, then I ask for users first"
  Learn: [How to Make the Most of Mock Interviews (Formation, a vendor, March 2025)](https://formation.dev/blog/how-to-make-the-most-of-mock-interviews) — read the three parts that start with "If you"
  Done: one sentence with "if" and "then" stands on a card.
- **Deliberate practice** — Practise one small skill at the edge of what you can do, and check yourself each time.
  - The circle: try without notes, compare, correct one thing, try again
  - Change the numbers each time, or you only learn the answer by heart
  - Watching three solutions feels good, and proves nothing
  Learn: [Retrieval Practice (The Learning Scientists)](https://www.learningscientists.org/blog/2016/6/23-1) — read from "How should you practice retrieval?" to the end
  Done: your goal for today has a number and a time, such as "scope and load in five minutes".
- **Transfer and spacing** — You have repaired it only when it also works on another question, on another day.
  - Near: new numbers. Far: another system, such as a coding agent instead of RAG
  - Repeat tomorrow, and after a week
  - Your log gets one line: what went wrong, rule, minutes, help needed, next date
  Learn: [Learning and transfer (MIT Open Learning)](https://openlearning.mit.edu/news/learning-and-transfer) — read "Learning Strategies for Transfer"
  Done: two dates are in your calendar, each with a question you haven't solved yet.
- **Performance recovery** — Everybody freezes sometimes in interviews, so practise the way back.
  - Stop, breathe out, say what you know, take the smallest next step
  - Name the gap: "This queue can deliver twice. I'd look up its default timeout"
  - Never invent a number to fill the silence
  Learn: [How to say "I don't know" (Krzysztof Fraus, DEV)](https://dev.to/krzysztof_fraus/how-to-say-i-dont-know-in-a-technical-interview-ajk) — read "What works better" and "A couple of examples"
  Done: you spoke 60 seconds about a word you don't know, from a random page of docs, without bluffing.

### Build
- **One repair cycle** — 20 minutes for weakness number one of yesterday. You end with two results side by side.
  1. 2 minutes: write down yesterday's result: score, minutes, mistakes, help.
  2. 8 minutes: practise only the broken step, twice, with other numbers each time.
  3. 8 minutes: a new test with the same step, recorded, no notes. Use the table.
  4. 2 minutes: write the new result beside the old one, and fill in your log.

  | Weak round | New test |
  |---|---|
  | Coding | Plan, edge cases and cost for LeetCode 1871. Write the code this week |
  | AI component | The plan and two tests for the task you didn't get yesterday |
  | AI design | The first 8 minutes of the design you didn't get |
  | Project, behaviour | A card or question you haven't answered yet |

  Done: one thing is measurably better, such as "load calculated in minute 4, yesterday never". If not, make the step smaller, and repeat tomorrow.

### Prove
- Q: How do you respond when you do not know an answer?
  A: I ask what the word means, if it's unclear. Then I say what I do know, think aloud towards a likely answer, and name what I would check. I keep facts and guesses apart. An invented answer costs more trust than a gap.
- Q: What is a better practice goal than "study system design more"?
  A: One that I can check: "In a new design, I fix the scope in five minutes, calculate active runs, compare two stores, and test one failure, without notes." It has a time, and comes from a mistake I really made.
- Q: How do you know a weakness is repaired?
  A: I solve a different question, with the same time limit and no help, and again some days later. The same question again only tests my memory. I compare mistakes, minutes and hints with my first try.

### Read
- [Postmortem Culture (Google SRE Book)](https://sre.google/sre-book/postmortem-culture/) — how engineers look for causes without blame. It works for your mocks too

## Day 100: Readiness Decision and Application Plan
Goal: Decide honestly how ready you are, and start a focused application process that you can measure.
Time: 110 minutes

### Learn
- **Readiness decision** — Lay two loops side by side: yours of day 98, and yesterday's from system design. Take 15 minutes.
  - For each round: ready, nearly, or needs work. Write the proof beside it
  - Ready: 3 or more in both loops, or "yes" in yesterday's words
  - Nobody can promise an offer. Level, interviewer and other candidates count too
  - A round that only one loop has? Then that one decides
  - One or two gaps? Apply now, but to your favourites only after two more mocks
  Learn: [Support Agent (Hello Interview)](https://www.hellointerview.com/learn/agentic-system-design/problem-breakdowns/support-agent) — read "What is Expected at Each Level?"
  Done: every round has one of the three words and a quote.
- **Application system** — A short list with good reasons beats a hundred quick clicks.
  - Three groups: dream, good fit, practice
  - Read level, place, visa and required experience first
  - Google's "agentic" jobs (2 January 2027) often ask 2 years for Engineer III, 5 for Senior
  - Log: date, referral, answer, stage, feedback, next step
  Learn: [Software Engineer Job Search (Underdog.io, a job platform, October 2026)](https://underdog.io/blog/software-engineer-job-search) — read "Designing Your Search Before You Start Applying"
  Done: you can say your role, level and three "no" points in 20 seconds.
- **Interview funnel diagnosis** — The stage where your applications stop tells you what to repair.
  Word: funnel — the stages from application to offer, with fewer people at each one
  - No answers: wrong roles, too late, no referral, or resume
  - Stopped after the first call: your story. After the loop: single rounds
  - Change one thing at a time. Ten applications prove little
  Learn: [Job search stalled? (Formation, a vendor, June 2026)](https://formation.dev/blog/software-engineering-job-search-stalled-heres-how-to-debug-it) — read "Map your software engineering job search as a funnel" and "Fix one stage at a time"
  Done: for 30 applications and no call, you can name the first two things you would check.

### Build
- **Thirty-day launch plan** — 70 minutes. It fills the first 30 days of the eight-week calendar (system design, today).
  1. Make a table with the columns of your log. Enter 10 real roles with links, and mark each with its group.
  2. Plan up to 30 suitable roles in 30 days, about 7 a week. Google allows three applications in 30 days.
  3. List 10 people for a talk or a referral: former colleagues, classmates, open-source contacts. Two or three per week.
  4. Take one role. Change your resume for it, with the lines from day 97 that prove its first three requirements.
  5. Write one message, at most 80 words: you, the role, one proof with a link, one easy question. System design asks for two more today.
  6. For each day, enter at most two hours: applications, one practice block (day 99), and one free day a week.
  Done: 10 roles, one application, one message and 30 planned days are ready. You read both texts aloud once before you send them.

### Prove
- Q: Why are you ready for an Agentic AI Engineer role?
  A: Example: "You need agents that act safely. I built one for refunds: it survives a restart, and a person approves payments. I can show the tests and evals. My gap is real traffic, and here is how I learn it." Use your own proof.
- Q: Why this company and this team?
  A: I name one real problem from their product or blog, link it to something I built, and say what I want to learn there. If my answer also fits their competitor, it isn't good enough yet.
- Q: What will you do in your first 30 days in the role?
  A: First I listen: users, data, and what broke lately. I run the system on my computer, and read traces, evals and incident reports. Then I ship one small, safe improvement, and agree with the team on the next goal. I don't promise a rewrite.

### Read
- [Levels.fyi](https://www.levels.fyi/t/software-engineer) — pay by company and level, reported by users. Compare before you name a number
- [Careers (Anthropic)](https://www.anthropic.com/careers) — "The interview process": an example of what a company tells you itself

