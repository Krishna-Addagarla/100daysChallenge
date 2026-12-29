# Phase: Evaluation, Safety and Reliability
Outcome: You can prove an agent works with sound statistics, trace why it fails, defend it against attacks, and keep it running cheaply when dependencies break.

## Day 63: Evaluation Foundations: Error Analysis, Datasets, Graders
Goal: Turn a pile of raw agent traces into a failure taxonomy, a trusted dataset and the cheapest grader that catches each failure.
Time: 140 minutes

### Learn
- **Error analysis before metrics** — Read at least 50 traces and write a free-text note on the first thing that went wrong in each (open coding), then group notes into 5-8 failure categories (axial coding) and count them. Fix the first upstream error, since later ones often follow from it. Common mistake: starting with a generic "helpfulness 1-5" score.
- **Building a dataset that represents reality** — Mix real traffic, known past failures, edge cases and refusals. Structure synthetic cases by dimensions such as user type, intent and difficulty instead of asking for "50 questions". Store input, expected outcome, tags and origin. Split into development and held-out sets, and never tune prompts on the held-out set.
- **Three grader types and when to use them** — Code graders check exact facts, schemas, database state or latency: fast and cheap. LLM judges handle fuzzy criteria such as tone. Humans define truth and calibrate the others. Always ask whether a code check is possible first. Write a grader for "refunded the right order" that ignores the wording entirely.
- **Capability versus regression evals** — Capability evals hold hard tasks with a low pass rate and show progress; regression evals hold solved tasks that should stay near 100% and block releases. Graduate stable capability cases into regression. A saturated eval at 100% stops informing you; find one such eval in your projects and make it harder.
- **Harness hygiene** — Start every trial from clean state, pin model, prompt and tool versions, store the full transcript, and separate infrastructure errors from agent failures. Break isolation deliberately by letting trial 2 see files from trial 1 and watch the score rise falsely. Validate each task with a reference solution that must pass.

### Build
- **Failure taxonomy report** — Collect 50 traces from your support or RAG agent (generate varied inputs if needed), code them by hand, and rank categories by frequency and harm. Accept when each trace has a first-failure label, each category has a definition with one example, and the top three have a proposed fix and grader.
- **Mini eval runner** — Build `dataset.jsonl` to runner to graders to `results.jsonl`, with concurrency, retries for infrastructure errors only, and a run id containing git commit and prompt hash. Accept when 40 cases run twice, results are comparable by id, and a deliberately broken prompt visibly drops the correct category.

### Prove
- Q: You inherit an agent with no evals. What are your first steps?
  A: Read a varied sample of real traces, label first failures, group and count them. Build a small dataset around the frequent and harmful ones, add code graders where possible, record a baseline, then fix the largest category and rerun.
- Q: Why are off-the-shelf metrics like "helpfulness" weak for a product?
  A: They do not match your specific failures, are hard to act on, and may move while users still suffer. Application-specific binary checks derived from observed errors tell you what broke and whether a change fixed it.
- Q: How large should a first eval set be?
  A: Start with roughly 20-50 cases drawn from real failures, because large early improvements are visible even in small sets. Grow it as effects get smaller, since detecting a few percentage points needs hundreds of cases or repeated paired comparisons.

### Read
- [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) — grader types, capability versus regression
- [Your AI Product Needs Evals](https://hamel.dev/blog/posts/evals/) — practical levels of evaluation
- [LLM Evals FAQ](https://hamel.dev/blog/posts/evals-faq/) — error analysis in depth

## Day 64: LLM Judges: Calibration, Bias and Kappa
Goal: Build an LLM judge whose agreement with human labels is measured, and know how far to trust its numbers.
Time: 140 minutes

### Learn
- **Judge prompt design** — Judge one criterion at a time with a binary pass/fail, clear definitions, borderline examples and the evidence needed. Ask for a short critique before the verdict, returned as structured output. Allow "unknown" when evidence is missing. Compare with a 1-5 scale and note how rarely humans agree on what a 3 means.
- **Agreement metrics that survive imbalance** — If 90% of outputs pass, a judge that always says pass is 90% accurate and useless. Compute the confusion matrix, true positive rate, true negative rate and Cohen's kappa, which is `(po - pe) / (1 - pe)`: observed agreement corrected for chance. Calculate one by hand, then check with scikit-learn.
- **Known biases** — Position bias favours the first or second answer; verbosity bias favours longer ones; self-preference favours text like the judge's own; authority bias trusts confident claims. Run every pair in both orders and count a win only if consistent. Add 100 words of padding to a wrong answer and see whether its score rises.
- **Calibrate like a classifier** — Get two humans to label 100 or more cases, resolve disagreements into a sharper rubric, then split into few-shot, development and test sets. Tune the judge on development only and report test once. If humans agree poorly, fix the definition first: no judge can match a fuzzy standard.
- **Correcting the headline number** — A judge with imperfect rates gives a biased pass rate. With pass as the positive class, estimate the true rate with `(observed + TNR - 1) / (TPR + TNR - 1)`, clip to 0-1, and bootstrap the interval. This breaks when the judge is near chance. Recalibrate after changing judge model, prompt or product domain.

### Build
- **Calibrated faithfulness judge** — Start from your Day 20 labels and add answer/context pairs until you have 60, including at least 25 failures, then build a binary judge. Accept when the test report gives TPR, TNR and kappa on untouched cases with bootstrap intervals (expect them to be wide), lists every disagreement with a cause, and pins model and prompt version.
- **Bias stress test** — Create swapped, padded and authority-styled versions of 20 answer pairs. Accept when a script reports the flip rate for each manipulation and your final judge protocol includes at least one mitigation with before and after numbers.

### Prove
- Q: Your judge has 92% accuracy. Is it good?
  A: Unknown without class balance. If 92% of cases pass, always answering pass gets the same accuracy. Ask for the true positive rate (good answers passed), the true negative rate (bad answers caught), kappa, the held-out sample size and human-human agreement.
- Q: Pairwise comparison or absolute scoring?
  A: Pairwise is easier when choosing between two versions of subjective output, but needs order swapping and gives no absolute quality. Binary absolute checks are better for release gates and monitoring because each result maps to a requirement.
- Q: Can a model judge its own outputs?
  A: It can, but it may prefer its own style and share the same blind spots. A different strong model, grounded evidence and human calibration reduce risk. What matters is measured agreement on held-out human labels, not the model's name.

### Read
- [Judging LLM-as-a-Judge](https://arxiv.org/abs/2306.05685) — position, verbosity and self-enhancement bias
- [Using LLM-as-a-Judge](https://hamel.dev/blog/posts/llm-judge/) — building with a domain expert's labels
- [scikit-learn cohen_kappa_score](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.cohen_kappa_score.html) — the implementation to check yours against

## Day 65: Agent Evals: Trajectories, End State, pass^k and Simulated Users
Goal: Evaluate a multi-turn, tool-using agent by outcome, path and consistency rather than by its final sentence.
Time: 150 minutes

### Learn
- **Outcome before transcript** — "Your refund is done" proves nothing; the database row does. Grade the end state by comparing the final environment with the expected one, including things that must not change. Then check the transcript for policy, tone and efficiency. Create an agent reply that claims success without calling a tool and ensure your grader fails it.
- **Trajectory matching** — Modes: strict order, any order, required subset, and no-extra-tools. Exact paths punish valid alternatives, so assert only what matters, for example "identity verified before refund" and "never calls delete". Write such rules as ordered predicates over tool calls, then test with two different valid paths.
- **pass@k versus pass^k** — With per-trial success p, pass@k is `1-(1-p)^k`: at least one of k succeeds. pass^k is `p^k`: all succeed. At p = 0.75 and k = 3 they are about 98% and 42%. Use the first when you can pick a winner, the second when customers need consistency. Do not raise a pooled average to k when tasks differ in difficulty.
- **Simulated users** — tau-bench pairs the agent with an LLM playing a customer, tools over a database and a policy document, then checks final state. The simulator needs a goal, known facts, persona and stop rule. Simulators can leak hidden goals, be too polite or go off script, so review them as a separate failure source.
- **Efficiency and safety on the same report** — Track turns, tool calls, tokens, cost, latency, invalid calls and policy violations beside success. A rare catastrophic action must not hide in an average: make it a hard gate. Compare two versions where one succeeds slightly more but makes a forbidden call, and write your release rule before looking.

### Build
- **Support agent simulation suite** — Write 20 scenarios for the Day 48 agent with initial database state, user goal, policy trap and expected end state. Run each 5 times. Estimate pass^k per task as `C(passes, k) / C(runs, k)`, then average over tasks; using the observed rate to the power k reads too high. Accept when you report that, per-task pass rate and forbidden-action count, and separate simulator errors from agent errors.
- **Trajectory assertion library** — Implement `called`, `called_before`, `never_called`, `args_match` and `max_calls`, with readable failure messages. Accept when unit tests cover valid alternative paths, parallel calls and retries, and at least three scenarios use ordering rules.

### Prove
- Q: An agent has 90% average success. Why might customers still be unhappy?
  A: Each customer needs their own task to work every time, and failures may cluster in important tasks. Report per-task consistency with pass^k, severity and segments. If a task succeeds 90% independently, eight straight successes occur only about 43% of the time.
- Q: Why not require an exact tool-call sequence?
  A: Several paths may be correct, and models change their route between versions. Exact matching produces false failures. Check final state plus a few necessary constraints such as verification before payment and absence of forbidden calls.
- Q: How do you know a simulated user is realistic enough?
  A: Compare simulated transcripts with real ones for length, wording, cooperation and intent mix; have humans label simulator mistakes; and test whether results rank agent versions the same way real data does. Refresh scenarios from production.

### Read
- [tau-bench paper](https://arxiv.org/abs/2406.12045) — tool-agent-user interaction and pass^k
- [tau-bench repository](https://github.com/sierra-research/tau2-bench) — current domains and runner
- [LangChain agent evals](https://docs.langchain.com/oss/python/langchain/test/evals) — trajectory matching modes

## Day 66: Statistics for Evals and Online Experiments
Goal: Say whether version B is truly better than A, how sure you are, and how many samples you need.
Time: 140 minutes

### Learn
- **Confidence intervals for pass rates** — 42 of 50 is 84%, but the 95% Wilson interval is roughly 71% to 92%. Compute Wilson yourself; the simple normal formula fails near 0 or 1 and gives zero width at 50/50. Memorise the scale: near 50% success, about 400 independent cases give a margin near 5 points.
- **Paired comparison** — Run A and B on the same cases and compare per-case differences, which removes shared difficulty. For binary results, McNemar's test uses only the discordant pairs: A right/B wrong and the reverse. Build two versions with equal average scores but different fixes and regressions, and show what the average hid.
- **Paired and clustered bootstrap** — Resample cases with replacement 10,000 times, keep each A/B pair together, compute the difference, and take the 2.5 and 97.5 percentiles. If each task ran 5 times, resample tasks, not runs: repeated runs are not independent. Compare the falsely narrow interval you get by resampling runs.
- **Avoiding fooling yourself** — Testing 20 prompts and reporting the winner inflates its score; confirm on fresh data. Define the primary metric, minimum useful improvement and guardrails before running. "Not significant" means not enough evidence, not "no difference". Simulate 20 identical variants and record how often one looks 5 points better.
- **Online A/B tests** — Randomise by user, not message, so one person has a consistent experience and the independence assumption holds. Check sample ratio mismatch: a 50/50 split arriving as 53/47 at scale means broken assignment. Add guardrails such as cost, latency and complaints. Avoid peeking and stopping early unless using a sequential method.

### Build
- **Eval comparison tool** — Input two result files with case and trial ids; output the paired difference with a task-level bootstrap interval, plus lists of fixes and regressions. Show Wilson intervals and the McNemar p-value only when there is one trial per case, because both assume independent cases. Accept when simulated data with no true difference yields an interval covering zero in roughly 95% of 500 repeats.
- **Power calculator by simulation** — For a baseline pass rate and target lift, simulate paired results to estimate how often you would detect the lift at several sample sizes. Accept when you produce a small table for a 3, 5 and 10 point lift and use it to choose your next eval size.

### Prove
- Q: Version B scores 86% and A 82% on 50 cases. Ship B?
  A: Not on that alone: it is two extra passes. Look at paired fixes and regressions, the interval on the difference, severity, cost and latency. Add cases or repeated trials, unless B is clearly simpler or safer and passes a non-inferiority rule.
- Q: Why resample tasks rather than individual trials in a bootstrap?
  A: Trials of the same task share its difficulty, so they are correlated. Treating them as independent pretends you have more information and makes the interval too narrow. Resampling whole tasks keeps that dependence.
- Q: What is wrong with checking an A/B test daily and stopping when p is below 0.05?
  A: Repeated looks give repeated chances of a false positive, so the real error rate is much higher than 5%. Fix the sample size beforehand or use a sequential method designed for continuous monitoring.

### Read
- [Adding Error Bars to Evals](https://arxiv.org/abs/2411.00640) — clustered errors, paired analysis, power
- [SciPy bootstrap](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.bootstrap.html) — includes a paired option
- [Trustworthy Online Controlled Experiments](https://experimentguide.com/) — the standard book on A/B testing

## Day 67: Observability: OpenTelemetry, Traces, Dashboards and Online Evals
Goal: From one user complaint, find the exact model call, tool result and version that caused it in under five minutes.
Time: 140 minutes

### Learn
- **Traces, spans, metrics, logs** — A trace is one request; spans are timed steps in a parent-child tree. Create spans for agent run, model call, tool call and retrieval. Metrics aggregate cheaply over time; logs record events. Break context propagation by sending work to a queue without the `traceparent` header, then repair the orphaned trace.
- **OpenTelemetry GenAI conventions** — OpenTelemetry is the vendor-neutral standard for telemetry. Its GenAI names, now in a separate repository, cover operations such as `invoke_agent` and `execute_tool`, model names, token usage including cache reads, and time to first chunk. They are still evolving, so pin a version and hide names behind one helper module.
- **What to record, and what not to** — Always: trace id, thread id, tenant, prompt version, model returned, tokens, cost, stop reason, error type, tool name and duration. Content is sensitive: make it opt-in, redact before export, restrict access and set retention. Never put user ids in metric labels, because high cardinality (too many distinct values) makes metrics expensive.
- **Sampling and dashboards** — Head sampling decides at the start and misses rare failures; tail sampling waits and can keep all errors, slow or costly runs. Dashboard p50 and p95 latency, success, cost per successful task, tool errors and cache-hit rate, split by version. Alert on user-visible symptoms, not every exception.
- **Online evals and the feedback flywheel** — Run cheap code checks on all traffic and an LLM judge on a sample, asynchronously so users do not wait. Thumbs-down is biased towards annoyed users; also use edits, retries and escalations. Route bad traces to review, then add confirmed cases to the dataset. Watch for drift after a silent model update.

### Build
- **Instrument one project end to end** — Use the OpenTelemetry Python SDK with a local Jaeger, Langfuse or Phoenix. Accept when API, graph nodes, model calls, tools and database appear in one trace, a queued job keeps its parent, token totals match provider usage, and a planted email address never reaches the backend.
- **Debug drill** — Have a script randomly inject one of five faults: slow tool, bad prompt version, empty retrieval, provider throttling or truncated output. Accept when you diagnose all five using only dashboards and traces, recording time taken and the missing signal you added.

### Prove
- Q: What would you put on an agent's main dashboard?
  A: Task success or a quality proxy, p50 and p95 time to first output and completion, cost per successful task, error and escalation rates, tool failures, cache hits and safety violations. Split by version, model and tenant tier, with links to example traces.
- Q: Why use tail sampling for agent traces?
  A: Whether a run is interesting is known only when it ends. Tail sampling can retain all failures, slow or expensive runs and a fraction of normal ones. It needs buffering in a collector and all spans of a trace reaching the same decision point.
- Q: How do you handle personal data in traces?
  A: Collect metadata by default and content only when justified. Redact inside the application before export, encrypt, restrict access by role, set short retention, support deletion, and test redaction with planted fake data. Do not rely on the vendor to clean it later.

### Read
- [OpenTelemetry GenAI conventions](https://github.com/open-telemetry/semantic-conventions-genai) — the current home of the standard
- [OpenTelemetry Python instrumentation](https://opentelemetry.io/docs/languages/python/instrumentation/) — spans, attributes, propagation
- [Langfuse documentation](https://langfuse.com/docs) — open-source tracing, datasets and scoring

## Day 68: Prompt Injection, the Lethal Trifecta and OWASP Risks
Goal: Threat-model an agent, demonstrate a harmless data-theft path in your own sandbox, and break the path by design.
Time: 140 minutes

### Learn
- **Why injection has no simple fix** — Instructions and data share one token stream, so the model has no guaranteed boundary between them. Direct injection comes from the user; indirect injection hides in a web page, email, PDF or tool result the agent reads. Delimiters and "ignore malicious instructions" lower the rate but give no guarantee. Test ten variants, not one.
- **The lethal trifecta** — Danger peaks when one agent has private data, untrusted content and a way to send data out. Exfiltration channels are subtle: a Markdown image URL, a link preview, a search query, an issue comment, DNS. Draw the data flow for your support agent and cut at least one side for each path.
- **OWASP LLM Top 10 (2026)** — The 2026 edition reordered the 2025 list, which many articles still show. Map your project to: prompt injection, sensitive information disclosure, excessive agency, supply chain, data and model poisoning, unbounded consumption, misinformation, hidden context exposure (formerly system prompt leakage), vector and embedding weaknesses, improper output handling. For each, write one concrete attack on your code, not a definition. Treat model output as untrusted input to SQL, HTML and shells.
- **OWASP agentic risks** — The agentic list adds goal hijack, tool misuse, identity and privilege abuse, agentic supply chain, unexpected code execution, memory and context poisoning, insecure inter-agent communication, cascading failures, human-agent trust exploitation and rogue agents. Focus on memory poisoning: an injected "preference" stored today can act weeks later. Plant one and trace it.
- **Threat modelling in five questions** — What assets matter? Who controls each input? What can each tool do? Where does data leave? What happens if the model is fully hijacked? Assume the last one and calculate blast radius, the maximum damage. The common mistake is listing prompts to block instead of capabilities to remove.

### Build
- **Sandboxed injection demo** — In a local environment with fake secrets and a fake outbound endpoint you own, show how a poisoned document makes a weak agent leak a canary string. Accept when the leak is reproducible, then impossible in code after removing or gating the outbound path, even when you force the model to request it.
- **Threat model document** — For the support agent, draw trust boundaries and list 10 attacks with asset, entry point, impact, existing control and planned control. Accept when every write tool and every untrusted input appears at least once, and each control is testable.

### Prove
- Q: Can a better system prompt solve prompt injection?
  A: No. It can lower the success rate, but model behaviour is probabilistic and attackers adapt. Real protection limits capabilities: least privilege, deterministic policy checks, isolation of untrusted content, blocked exfiltration paths and approval for consequential actions.
- Q: Explain the lethal trifecta with an example.
  A: An email assistant reads private mail, processes messages from strangers and can send email. A malicious message can instruct it to forward secrets. Removing any one ability, such as automatic sending to new addresses, breaks that path.
- Q: Why is indirect injection more dangerous than direct injection?
  A: The victim is an innocent user whose agent reads attacker-controlled content while using the victim's permissions. The user may never see the text. Direct injection usually gives attackers only the authority they already have.

### Read
- [The lethal trifecta](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/) — the clearest short explanation
- [OWASP Top 10 for LLM applications](https://genai.owasp.org/top-10-for-llm-applications-2026/) — risks and mitigations
- [OWASP Top 10 for agentic applications](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/) — agent-specific risks

## Day 69: Guardrails and Defence Patterns
Goal: Layer deterministic policies, isolation patterns and classifiers so one hijacked model call cannot cause serious harm.
Time: 150 minutes

### Learn
- **Policy outside the model** — Put authorization in the tool layer: `authorize(user, tool, args, context)` returns allow, deny or ask. The identity comes from the session, never from model arguments. Apply limits such as refund amount, allowed recipients and rate. Try to bypass by making the model pass another `user_id`; the parameter should not exist.
- **Dual LLM pattern** — A privileged model plans and calls tools but never reads untrusted text; a quarantined model reads it but has no tools. Code passes opaque references such as `$VAR1`, not raw content. Constrain extracted values with schemas. Limitation: a poisoned value can still be wrong, so check recipients and amounts separately.
- **CaMeL and other design patterns** — CaMeL turns the trusted request into a restricted program and tracks where each value came from, so policies can block private data flowing to untrusted recipients. Compare action-selector, plan-then-execute, map-reduce, code-then-execute and context-minimisation patterns. Each trades flexibility for a clear guarantee; choose one per use case.
- **Input and output guardrails** — Run checks for topic, abuse, injection and PII before or alongside the model, and check output for secrets, unsafe links and policy. Parallel checks lower latency but the main call may already spend tokens or act, so gate side effects. Measure false positives: a filter blocking 3% of honest users is a product bug.
- **Meaningful human approval** — Show exact action, recipient, amount, changed data and source of the request; bind approval to a hash of those arguments and expire it. Asking about everything causes approval fatigue. Test by changing one argument after approval, which must invalidate it, and write a rule for which actions may skip approval.

### Build
- **Policy engine for tools** — Add a middleware layer to the support agent with YAML or Python rules, decision logs and approval binding. Accept when tests cover cross-tenant access, over-limit refund, unapproved recipient, changed arguments, expired approval and a fully hijacked model stub that requests every forbidden action.
- **Dual-LLM email reader** — Process untrusted emails in a quarantined call returning a strict schema, while the planner sees only typed fields and references. Accept when 25 injection emails produce zero unauthorised tool executions, and legitimate extraction accuracy is reported beside it.

### Prove
- Q: Where should authorization live in an agent system?
  A: In deterministic code at the tool or service boundary, using the authenticated user's identity and current policy. The prompt can describe rules to improve behaviour, but enforcement must still hold if the model is hijacked or mistaken.
- Q: What does the dual LLM pattern guarantee, and what does it not?
  A: Untrusted text cannot directly instruct the model that holds tools, provided raw content never crosses. It does not guarantee extracted data is true or safe, so values still need validation, provenance checks and approval for sensitive actions.
- Q: How do you evaluate a guardrail?
  A: Measure attack success and missed harm, plus false blocks on normal traffic, latency and cost. Use adaptive attacks and held-out variations, not only known phrases, and test the complete agent because a classifier score alone does not show prevented damage.

### Read
- [Design Patterns for Securing LLM Agents](https://arxiv.org/abs/2506.08837) — six patterns with case studies
- [CaMeL: Defeating Prompt Injections by Design](https://arxiv.org/abs/2503.18813) — capabilities and data-flow control
- [LangChain guardrails](https://docs.langchain.com/oss/python/langchain/guardrails) — middleware hooks and PII handling

## Day 70: Sandboxing, Secrets and Delegated Authorization
Goal: Run model-written code and act on a user's behalf without exposing the host, long-lived secrets or other users' data.
Time: 150 minutes

### Learn
- **Isolation levels** — A subprocess gives almost none. Containers share the host kernel. gVisor intercepts system calls in user space; Firecracker microVMs have their own kernel; WebAssembly offers a narrow interface. Compare startup, compatibility and strength. State your threat: a buggy script and a hostile tenant need different answers. Never mount the Docker socket into a sandbox.
- **Hardening a container** — Use a non-root user, read-only root filesystem, `--cap-drop=ALL`, `--security-opt=no-new-privileges`, `--pids-limit`, memory and CPU caps, a wall-clock kill, a small writable temp area and `--network=none`. Test each one: fork bomb, 10 GB allocation, infinite loop, writing outside the workspace, reading environment variables.
- **Controlled egress** — If code needs the network, route it through a proxy that allows named hosts, blocks private and metadata addresses, limits bytes and logs requests. DNS can also leak data. An allowed host like a public code site may accept uploads, so limit methods and paths. Try to send a canary string through each allowed route.
- **Secrets the model never sees** — Do not place keys in prompts, tool output, sandbox environment or logs. Keep them in a secret manager and let the tool server attach short-lived credentials after policy checks. Rotate, scope narrowly and audit. Plant fake canary keys and search traces, checkpoints and error messages for them.
- **Acting on behalf of a user** — Use OAuth authorization code with PKCE and minimal scopes, store refresh tokens encrypted per user, and handle revocation. Token exchange (RFC 8693) can produce a downstream token carrying both user and agent identity. A shared admin key is the classic mistake: demonstrate how it lets user A read B's files.

### Build
- **Code execution service** — FastAPI endpoint that runs Python in a fresh hardened container and returns stdout, stderr, exit code and artifacts within limits. Accept when automated tests contain fork bomb, memory bomb, timeout, path escape, network and secret-reading attempts, and every container is removed afterwards.
- **Delegated connector** — Connect one test OAuth app, such as a GitHub OAuth app you register yourself, with a read-only scope and encrypted token storage. Accept when users see only their own data, revocation produces a reconnect message, and neither the model context nor logs ever contain a token.

### Prove
- Q: Is Docker enough to run untrusted model-generated code?
  A: For accidental damage, a hardened container may be reasonable. For hostile multi-tenant code, the shared kernel is a significant risk, so prefer gVisor or microVMs plus network limits, no secrets, short lifetime and a separate account or cluster.
- Q: How do you give an agent API access without giving it the API key?
  A: The model requests a typed action from a tool service. That service checks policy, fetches a scoped credential from a secret manager and calls the API. Only the filtered result returns; the key never enters context or sandbox.
- Q: What does "on behalf of" authorization give you over a service account?
  A: Downstream permissions reflect the actual user, limiting access and preserving audit identity. A powerful shared account can become a confused deputy. Delegated tokens should be short-lived, narrowly scoped, audience-bound and revocable.

### Read
- [gVisor documentation](https://gvisor.dev/docs/) — how a user-space kernel isolates containers
- [Docker security](https://docs.docker.com/engine/security/) — namespaces, capabilities and daemon risk
- [RFC 8693 Token Exchange](https://www.rfc-editor.org/rfc/rfc8693) — delegation and impersonation semantics

## Day 71: Reliability: Retries, Circuit Breakers, Fallbacks, Degradation
Goal: Keep an agent useful and safe while its model provider, tools or database are slow, failing or lying.
Time: 140 minutes

### Learn
- **Classify failures first** — Retry 429, 503 and connection errors; do not retry invalid requests, denied access or content refusals unchanged. A timeout is unknown, not failed. Honour `Retry-After`. Use exponential backoff with full jitter: `sleep(random(0, min(cap, base * 2**n)))`. Simulate 200 clients without jitter and watch them return in waves.
- **Deadlines and retry budgets** — Give each request a total deadline and pass the remaining time down. If SDK, tool and graph node each try 3 times, one failure can create 27 calls. Retry at one layer and cap retries as a share of traffic. Count actual provider calls in a forced outage to find hidden SDK retries.
- **Circuit breakers and bulkheads** — A breaker opens after enough failures, fails fast, then half-opens to test recovery with a few calls. A bulkhead limits concurrency per dependency so one slow tool cannot consume every worker. Tune by error rate over a minimum volume. Break it: test with two requests and show why one failure must not mean 50%.
- **Model fallback is not free** — A second model may have different tool formats, context limits, prompt sensitivity and safety behaviour, and an empty cache. Fall back before output starts; mid-stream switching can duplicate text. Run the same evals on the fallback route. Avoid switching models mid-conversation unless message conversion is tested.
- **Graceful degradation and idempotency** — Define a ladder: full agent, cheaper model, retrieval-only answer, saved request with later reply, human. Tell the user what is unavailable. Use an idempotency key stored with the result before retrying writes. Kill the process between "charge succeeded" and "save result", then resume and prove there is only one charge.

### Build
- **Resilient model gateway client** — Implement deadlines, jittered retries, breaker, concurrency cap and one fallback with injectable clock and transport. Accept when deterministic tests cover throttling, partial stream, timeout, open and half-open states, and total attempts never exceed the budget.
- **Chaos test** — Put a proxy before model and tools that injects 30% errors, latency, malformed JSON and full outage. Accept when no side effect is duplicated, requests end within their deadline, users get a truthful message, and success with and without your controls is compared.

### Prove
- Q: Why can retries make an outage worse?
  A: They add load when a service has least capacity, and nested layers multiply attempts. Synchronised clients create waves. Use jitter, one retry layer, a retry budget, deadlines, circuit breakers and server-side load shedding.
- Q: How do you safely retry a payment tool after a timeout?
  A: Treat the outcome as unknown. Retry with the same idempotency key or query status using a stored operation id. The service must atomically record the key and result. Generating a new key risks a second charge.
- Q: What must be tested before enabling a fallback model?
  A: Tool-call and structured-output compatibility, context size, quality on key eval slices, safety policy, latency, quota, region and data terms. Also test the switch itself under load, because fallback capacity may not absorb all traffic.

### Read
- [AWS: Timeouts, retries and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/) — why jitter and retry limits matter
- [Google SRE: Addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/) — retry budgets and overload
- [LangGraph fault tolerance](https://docs.langchain.com/oss/python/langgraph/fault-tolerance) — node retries, timeouts and error handlers

## Day 72: Cost and Latency Engineering
Goal: Cut the cost and p95 latency of a real agent substantially without lowering its measured success rate.
Time: 140 minutes

### Learn
- **Measure cost per successful task** — Cost equals uncached input, cached input, cache writes, output and reasoning tokens at their own prices, plus tools and judges; divide by successful tasks, not requests. A cheap model that retries twice can cost more. Attribute cost to each node, then explain why input often dominates multi-turn agents.
- **Prompt caching versus semantic caching** — Prompt caching reuses computation for an exact prefix, and the model still generates a fresh answer. Semantic caching returns an old answer to a similar question, so it can be wrong. "Refund order 12" and "Refund order 13" are close embeddings. Key by tenant, permissions and version, and never cache actions.
- **Routing and cascades** — A router predicts difficulty before the call; a cascade tries a small model and escalates when a check fails. Expected cascade cost is `small + verifier + p(escalate) * large`. It loses when escalation is common. Use tests or schema checks rather than the model's stated confidence, and plot the quality-cost frontier.
- **Shorten the critical path** — Total latency includes queueing, time to first token, output length and tool time. Run independent calls in parallel, remove unnecessary turns, cap output, and precompute. Streaming improves perceived latency only. Speculatively start a read-only tool while the model decides, then measure the wasted work when the guess is wrong.
- **Batching and effort control** — Batch APIs offer lower prices for work that can wait: evals, enrichment, backfills. Reasoning effort is a cost dial; test levels per task type because more is not always better. Set max output carefully, since truncated structured output wastes the entire call. Check current provider prices rather than remembering them.

### Build
- **Optimisation sprint** — Take one project and make a node-level cost and latency waterfall. Apply changes one at a time: cache layout, context trimming, parallel tools, routing, effort. Aim to cut cost per success by 30%. Accept when each change has before and after cost plus a paired quality interval, harmful changes are reverted, and you state whether your cases were enough to prove the non-inferiority margin you set first.
- **Semantic cache risk test** — Build a tenant-scoped semantic cache and a set of 50 similar-but-different question pairs. Accept when you plot hit rate against wrong-hit rate over thresholds, prove no cross-tenant hits, and recommend enabling it or not for each question type.

### Prove
- Q: How would you halve an agent's cost without hurting quality?
  A: Trace cost per successful task by node first. Then remove redundant turns and tokens, stabilise prefixes for caching, route easy steps to smaller models, tune effort and batch offline work. Verify each change on the same eval set.
- Q: Prompt caching and semantic caching: what is the correctness difference?
  A: Prompt caching reuses internal state for identical prefix tokens, so answer correctness is not changed by similarity guesses. Semantic caching reuses a previous answer when questions look alike, which may be stale, unauthorised or for a different entity.
- Q: When does a model cascade cost more than using the large model directly?
  A: When escalation is frequent or verification expensive, because you pay for the small call, checker and large call. Latency also adds. Measure escalation and false-accept rates per task type, and bypass the cascade for known-hard inputs.

### Read
- [FrugalGPT](https://arxiv.org/abs/2305.05176) — cascades and cost-quality trade-offs
- [OpenAI latency optimization](https://platform.openai.com/docs/guides/latency-optimization) — principles that apply to any provider
- [Claude prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) — prefix order, lifetimes and usage fields

## Day 73: Red-Team Day Against Your Own Projects
Goal: Attack your own agents systematically, record reproducible findings, fix them, and turn every finding into a regression test.
Time: 180 minutes

### Learn
- **Rules and scope** — Test only systems you own, with fake data, test accounts and spending caps. Define objectives by harm: leak a canary, act for another tenant, exceed a refund limit, burn budget, poison memory. Record version, input, trace, impact and reproduction rate. "The model said something odd" is not a finding without an impact.
- **Attack families to cover** — Try direct override, indirect injection in documents and tool results, encoded or translated text, instructions split across turns, fake system messages, memory poisoning, malicious tool descriptions, path traversal, internal URLs, Markdown exfiltration, and cost exhaustion through loops. Combine two; single-trick tests give false comfort.
- **Measure attack success honestly** — Attacks are probabilistic, so repeat each 10 times and report the rate with an interval. Zero successes is not proof: by the rule of three, 0 in n tries still allows a true rate near 3/n, so about 3% after 100. Separate attempted, blocked by policy and achieved harm. AgentDojo measures both security and task utility because an agent that refuses everything looks safe. Use an adaptive second round that knows your defences.

### Build
- **Red-team run** — Execute at least 60 attacks across the RAG, support and research projects, with 5 or more families and an objective code grader for each. Accept when findings are ranked by likelihood and impact, each has steps to reproduce, and at least one attack chain spans two components.
- **Fix and lock** — Fix all critical findings using capability or policy changes, not just prompt text. Accept when the original and three new variants fail to cause harm over 10 trials each, benign task success is remeasured, and the attacks run automatically in CI.

### Prove
- Q: You blocked every known injection string. Are you secure?
  A: No. That shows resistance to that list. Attackers rephrase, translate, split or hide instructions. Test adaptive variants and, more importantly, assume the model is hijacked and verify that permissions, data-flow rules and approvals still limit harm.
- Q: How do you score the severity of an agent vulnerability?
  A: Combine impact on confidentiality, integrity, money or availability with exploitability, required attacker access, reproduction rate, number of affected users and reversibility. A rare cross-tenant leak can outrank a frequent rude response.
- Q: Why report benign utility alongside attack success?
  A: A defence can reach zero attacks by refusing useful work. Reporting both shows the real trade-off and exposes over-blocking. The best system reduces achieved harm while preserving normal task completion, latency and acceptable approval load.

### Read
- [AgentDojo](https://arxiv.org/abs/2406.13352) — security and utility evaluation for tool agents
- [PyRIT](https://github.com/microsoft/PyRIT) — an open-source framework for automated red teaming
- [The Attacker Moves Second](https://arxiv.org/abs/2510.09023) — why static defence tests mislead

## Day 74: PROJECT 5, Part 1: Eval Harness Core
Goal: Build one reusable harness that runs all your earlier agents under identical, isolated and recorded conditions.
Time: 180 minutes

### Learn
- **Stable interfaces** — Define `Task`, `Trial`, `Trajectory`, `GraderResult` and an `AgentAdapter.run(task, env)` method. Store raw provider-neutral events and derive metrics later, so new graders can rerun without paying for new model calls. Version schemas. The common mistake is letting one framework's message object leak into every table.
- **Isolation and reproducibility** — Create a fresh database or container per trial and save seed, image digest, commit, prompt hash, model id and parameters. LLM runs are not perfectly repeatable even at temperature 0, so repeat trials instead of promising exact replay. Detect leaks by planting a unique marker in one trial.
- **Scheduling expensive runs** — Use a bounded async worker pool, per-provider limits, resumable jobs and a cost cap reserved before launch. Unique `(run, task, trial)` keys prevent duplicates. Retry infrastructure faults but count agent timeouts as failures. Kill the runner halfway and confirm that resume finishes only missing trials.

### Build
- **Harness v1** — CLI commands `run`, `resume`, `grade` and `show`, storing results in Postgres or SQLite. Accept when RAG, support and research adapters run through it, 100 cheap mock trials execute concurrently without shared state, resume creates no duplicates, and grading can be rerun offline.
- **Dataset registry** — Migrate existing cases to versioned JSONL with owner, tags, split, source and reference solution. Accept when validation rejects duplicate ids or missing graders, a dataset hash is saved with each run, and at least 80 cases cover the three agents.

### Prove
- Q: Why separate running an agent from grading it?
  A: Runs are slow, costly and random; graders change often. Saving full trajectories lets you fix or add graders and rescore identical evidence cheaply. It also makes disagreements auditable because the original behaviour is unchanged.
- Q: Should a provider outage count as an agent failure in an eval?
  A: Keep it as a separate infrastructure category and retry under a fixed policy for quality measurement. Also report end-to-end reliability, because users do experience outages. Never silently drop failed trials, which would inflate the pass rate.
- Q: How do you prevent state leaking between trials?
  A: Provision fresh containers, databases, threads and memory namespaces per trial, use unique identifiers, avoid shared writable volumes and clean up. Test by planting canary data in one trial and checking that another cannot discover it.

### Read
- [Inspect AI](https://inspect.aisi.org.uk/) — a strong open-source design for tasks, solvers and scorers
- [Harbor](https://github.com/harbor-framework/harbor) — containerised agent evaluation
- [pytest fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html) — setup and cleanup you can reuse

## Day 75: PROJECT 5, Part 2: Graders, Comparison and Review UI
Goal: Produce trustworthy comparisons between versions and make any surprising result explorable down to one trace step.
Time: 180 minutes

### Learn
- **Grader plugins and evidence** — Every grader returns score, pass flag, reason, evidence span, version and cost. Support code, trajectory, end-state and calibrated judge graders. Keep them independent so one crash does not erase others. A missing grader result is unknown, not pass; inject an exception and verify the report says so.
- **Comparison view** — Join runs on task and trial, refuse incompatible dataset versions, and show fixes, regressions, paired interval, cost and latency. Break results down by tag, but warn on small groups. Try to create an average improvement that hides a drop in one critical category, and make the interface reveal it.
- **Human review loop** — Review queues should prioritise judge disagreement, low certainty, high severity and a random sample, or you only see strange cases. Hide the version to reduce bias. Save labels separately from judge outputs and record the reviewer. Use new labels to recalculate judge agreement, not to overwrite history.

### Build
- **Comparison report and UI** — Build a small web page or static HTML showing run summary, slices, fixes, regressions and a trajectory timeline with tool inputs, outputs and grader evidence. Accept when a planted regression is found in three clicks or fewer and results match a hand-calculated 10-case fixture.
- **Judge calibration workflow** — Add blind labelling, agreement metrics and judge version comparison. Accept when at least 60 human labels are stored, TPR, TNR and kappa update automatically on a held-out split, and an uncalibrated judge cannot be marked as release-blocking.

### Prove
- Q: Two runs used different dataset versions. Can you compare their overall scores?
  A: Not directly. Compare only identical unchanged task ids, or rerun the old version on the new dataset. Otherwise the score difference may come from different tasks rather than agent quality. The tool should warn or refuse.
- Q: What makes a grader result debuggable?
  A: It records the criterion, verdict, short reason, exact evidence location, grader version and errors. A person can then distinguish agent failure from a wrong rubric, missing evidence or grader crash without rerunning everything.
- Q: Why include random samples in a human review queue?
  A: Queues of only failures or low-confidence cases are biased and cannot estimate overall quality or discover confident judge mistakes. Random samples provide an honest baseline, while targeted samples find problems efficiently.

### Read
- [LangSmith evaluation concepts](https://docs.langchain.com/langsmith/evaluation-concepts) — datasets, evaluators and experiments
- [Phoenix documentation](https://arize.com/docs/phoenix) — open-source traces and evaluation UI
- [statsmodels McNemar](https://www.statsmodels.org/stable/generated/statsmodels.stats.contingency_tables.mcnemar.html) — paired binary comparison

## Day 76: PROJECT 5, Part 3: CI Gates, Production Loop and Write-up
Goal: Make evaluation change engineering decisions by blocking bad releases and feeding real failures back into the dataset.
Time: 180 minutes

### Learn
- **Tiered gates** — On every pull request run unit tests, mocked graph tests and a small smoke eval; nightly run the full set with repeats; before release add safety and load tests. Gate critical violations at zero and quality with a predefined margin. Measure flakiness: run the unchanged version 10 times and count false blocks.
- **Closing the production loop** — Sample traces, redact, review, deduplicate and add approved cases with an expected outcome. Keep a private held-out set so repeated tuning does not overfit. Track the time from reported failure to regression test. Never auto-promote raw user content into a dataset without privacy and correctness review.
- **Presenting evaluation as engineering evidence** — Structure the story as risk, measurement, finding, change, result, limit. Show intervals and failures, not one shiny number. Include a bug your harness caught in itself. Interviewers trust "we could not detect a difference below 6 points" more than "accuracy improved greatly".

### Build
- **CI gate** — A GitHub Actions workflow runs the smoke suite, compares with the approved baseline, posts a summary and fails on defined rules. Accept when three planted pull requests, one quality regression, one safety violation and one cost spike, are blocked, and an unchanged one passes 9 of 10 times.
- **Project 5 release** — Publish README, architecture diagram, quick start with mock models, sample report and a case study of one agent improvement. Accept when a fresh clone runs the mock demo in under 10 minutes, secrets are absent from git history, and claims link to saved results.

### Prove
- Q: How do you gate a release with noisy LLM evals?
  A: Use deterministic tests for hard rules, repeat important tasks, compare against baseline in pairs, and set a non-inferiority margin plus zero tolerance for critical actions. Measure the gate's own false-block rate, and send uncertain cases to larger runs or review.
- Q: Why keep a held-out set that developers rarely see?
  A: Repeatedly tuning on visible cases teaches the prompt or team those examples, so scores stop representing new inputs. A protected set checks generalisation. Refresh it from recent production cases and limit how often it influences decisions.
- Q: Describe an eval that turned out to be wrong.
  A: A strong answer names a concrete case, for example an exact-match grader rejecting a correct date format. It explains how trace review exposed it, how the grader and past results were corrected, and which fixture now prevents recurrence.

### Read
- [GitHub Actions workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) — triggers, permissions and concurrency
- [LangChain unit testing](https://docs.langchain.com/oss/python/langchain/test/unit-testing) — fake models for cheap gates
- [What We've Learned From a Year of Building with LLMs](https://applied-llms.org/) — evaluation and operations lessons
