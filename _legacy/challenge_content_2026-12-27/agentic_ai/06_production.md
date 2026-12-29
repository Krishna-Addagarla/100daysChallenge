# Phase: Production Platform, Open Models and Fine-Tuning
Outcome: You can run agents as a secure multi-tenant service, serve and fine-tune open models with evidence, and ship a capstone platform that survives a design review.

## Day 77: Serving Agents: Streaming, Background Runs, Cancel, Reconnect
Goal: Build an agent API whose runs survive a closed browser, can be cancelled, and can be rejoined without losing or repeating events.
Time: 150 minutes

### Learn
- **A run is a resource, not a request** — An HTTP request may die while an agent works for minutes. Model `thread`, `run` and `event` separately: `POST /runs` returns 202 and an id, a worker executes, and clients observe. Define states queued, running, waiting, succeeded, failed, cancelled. Compare with running inside the request handler, then close the tab halfway.
- **Server-Sent Events in detail** — SSE is one-way text over HTTP with `id`, `event` and `data` lines ending in a blank line. Send heartbeats so proxies do not close idle connections, and disable proxy buffering. Browser `EventSource` reconnects with `Last-Event-ID` but cannot set an Authorization header, so use cookies or a fetch-based reader.
- **Durable event log** — Give each event a per-run increasing sequence number and store it before publishing. On reconnect, replay events after the last seen number, then follow live ones without a gap between the two steps. Token deltas can be batched to reduce writes. Test by disconnecting at random points 100 times.
- **Cancellation that really stops work** — Store a cancel request, check it between steps, cancel the async task and close the provider stream. Python raises `CancelledError`; clean up, then re-raise it. A side effect already sent cannot be cancelled, so report what completed. Verify token usage stops growing after cancel.
- **Concurrent messages on one thread** — A user may send again while a run is active. Options: reject with 409, queue, interrupt and keep progress, or roll back. Without a rule, two runs update the same checkpoint and corrupt history. Enforce one active run per thread with a database constraint, not a Python lock.

### Build
- **Run service** — FastAPI endpoints for create, status, stream and cancel, with Postgres for runs and events and a separate worker process. Accept when 100 random disconnect tests reproduce exactly the uninterrupted event sequence, API restart does not stop a worker, and cancel stops new model calls within 2 seconds.
- **Minimal client** — A page that shows text, tool cards, status, approve and cancel controls. Accept when refresh rebuilds the full view, duplicate events are ignored by sequence, stream errors are visible, and model Markdown cannot execute HTML or load remote images.

### Prove
- Q: Why not run the agent directly inside the streaming request handler?
  A: Its life is tied to one connection and server process. A refresh, proxy timeout or deploy can lose work. A durable run executed by a worker allows reconnecting, cancelling, limiting concurrency and recovering independently.
- Q: How do you replay events and switch to live delivery without a gap?
  A: Persist ordered events. Subscribe first or use database polling, read all rows after the client's sequence, then deliver live items while discarding duplicate sequence numbers. Fetching history and only then subscribing can miss events in between.
- Q: SSE or WebSocket for an agent chat?
  A: SSE fits server-to-browser token and status streams over ordinary HTTP, with normal POST requests for input. WebSocket suits frequent two-way low-latency data such as audio. It needs more connection management and custom resume logic.

### Read
- [MDN: Using server-sent events](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events) — event format and reconnect behaviour
- [FastAPI custom and streaming responses](https://fastapi.tiangolo.com/advanced/custom-response/) — StreamingResponse
- [LangChain: join and rejoin streams](https://docs.langchain.com/oss/python/langchain/frontend/join-rejoin) — the same problem solved in a framework

## Day 78: Data Model, Multi-Tenancy, Budgets and Rate Limits
Goal: Design a Postgres schema where one customer cannot read another's data or spend another's budget, even when application code has a bug.
Time: 150 minutes

### Learn
- **Core schema** — Model tenants, users, memberships, agents, immutable agent versions, threads, runs, messages, tool calls, approvals and usage entries. Keep queryable fields as columns and variable payloads as JSONB. Put `tenant_id` on every tenant row and use composite foreign keys so a run cannot point to another tenant's thread.
- **Isolation choices** — Shared tables are cheapest and need strict filters; schema per tenant complicates migrations; database per tenant gives strong isolation at higher operating cost. Remember caches, vector indexes, object storage, traces and queues also need tenant boundaries. Most leaks happen in these forgotten side stores, so test each one.
- **Row-level security** — Postgres RLS adds policies such as `tenant_id = current_setting('app.tenant_id')::uuid`. Set it per transaction, because pooled connections are reused: `SET LOCAL` takes no bound parameters, so use `SELECT set_config('app.tenant_id', %s, true)`. Table owners bypass policies unless `FORCE ROW LEVEL SECURITY` is used; superusers and `BYPASSRLS` roles always bypass. Connect with a non-owner role and prove an unfiltered query is safe.
- **Usage ledger and budgets** — Append immutable usage entries with a unique provider request id, model, token classes and price version. Before a call, atomically reserve estimated maximum cost; afterwards settle the actual amount. "Read balance, then call" lets 50 parallel requests overspend. Expire abandoned reservations. Use integers or decimals for money, never floats.
- **Rate limits for agents** — Limit requests, tokens, concurrent runs and spend, per user and tenant. A token bucket allows short bursts while controlling average rate; a semaphore controls long-running work. Requests alone are misleading because one agent run may make 40 model calls. Return 429 with `Retry-After`, and prevent one tenant filling the queue.

### Build
- **Multi-tenant schema with RLS** — Write migrations for the core tables with constraints, indexes and policies. Accept when tests run as a non-owner role, forgetting `WHERE tenant_id` returns only allowed rows, pooled connections do not retain an old tenant, and cross-tenant foreign keys fail.
- **Budget reservation service** — Implement reserve, settle, release and expire in transactions. Accept when 100 concurrent requests against a budget for 10 allow exactly 10, retries do not charge twice, and the balance can be rebuilt from ledger entries.

### Prove
- Q: How do you prevent cross-tenant leaks in a RAG or agent platform?
  A: Take tenant identity from authentication, enforce it in service code and RLS, use tenant-scoped retrieval and cache keys, separate object paths, and propagate it to workers. Test with canary documents and deliberately missing filters.
- Q: Why is `SET LOCAL` important with connection pooling and RLS?
  A: It limits the tenant setting to the current transaction. A normal session setting can remain on a pooled connection and affect the next customer. Every query must run in a transaction that sets the authenticated tenant first.
- Q: How would you enforce a monthly budget with concurrent agent runs?
  A: Atomically reserve worst-case cost before each call, reject when available balance is insufficient, then settle actual usage with an idempotent ledger entry and release the rest. Expire reservations from crashed workers after reconciliation.

### Read
- [PostgreSQL row security policies](https://www.postgresql.org/docs/current/ddl-rowsecurity.html) — policies, owners and bypass rules
- [Stripe: Scaling your API with rate limiters](https://stripe.com/blog/rate-limiters) — request, concurrency and load-shedding limits
- [PostgreSQL explicit locking](https://www.postgresql.org/docs/current/explicit-locking.html) — row locks for reservations

## Day 79: Long-Running Agents: Queues, Workers and Durable Workflows
Goal: Run agents for hours or days through crashes, deploys and human waits without losing progress or repeating side effects.
Time: 150 minutes

### Learn
- **Queue semantics** — Most queues deliver at least once: if a worker dies after acting but before acknowledging, the job runs again. A visibility timeout or lease hides a job while processed; heartbeats extend it. Dead-letter queues hold repeated failures. Crash immediately after a tool call and prove the handler is idempotent.
- **Postgres as a queue** — `SELECT ... FOR UPDATE SKIP LOCKED` lets workers claim different rows. Add `lease_until`, `attempt` and a fencing token (a number that increases on each claim) so an old paused worker cannot overwrite a new one. Commit the claim quickly; never hold a transaction open during a model call.
- **Durable execution** — Temporal-style systems record each completed step in an event history. After a crash, workflow code replays and receives saved results instead of repeating activities. Workflow code must be deterministic: no direct clock, random or network calls. Put model and tool calls in activities, which can still run twice.
- **LangGraph persistence versus a workflow engine** — LangGraph checkpoints agent state at graph boundaries but something must still schedule, restart and monitor runs. A workflow engine provides timers, retries and worker recovery across services. Compare using one alone and wrapping the graph in a durable workflow. Avoid two layers both retrying the same action.
- **Waiting, versioning and history size** — A run waiting two days for approval must release its worker and wake from a signal or timer. In-flight runs may resume after deployment, so keep old nodes, state migrations or version markers. Histories have limits: Temporal allows 51,200 events or 50 MB per run, so continue as a new run before that, and trim long checkpoint state. Rename a node mid-run and observe.

### Build
- **Crash-safe worker** — Build a Postgres queue with leases, heartbeats, fencing, retry backoff and dead letters. Accept when randomly killing workers across 200 jobs leaves every job finished or dead-lettered, stale workers cannot commit, and a simulated payment records exactly one effect per job.
- **Durable approval flow** — Implement research, wait for approval, publish using Temporal's Python SDK or your queue plus LangGraph. Accept when all processes stop during the wait and resume later, approval is accepted once, timeout takes a different path, and a new code version handles an older run.

### Prove
- Q: Can a queue guarantee that an agent's email is sent exactly once?
  A: Usually not across an external service. The worker can crash between sending and acknowledging. Use at-least-once processing with a stable idempotency key or a recorded provider operation id, and reconcile unknown outcomes before retrying.
- Q: Why must Temporal workflow code be deterministic?
  A: Recovery replays code against saved history. If time, randomness or network results change its decisions, commands no longer match the record. Use workflow-safe timers and values, and put non-deterministic work in activities whose results are recorded.
- Q: What problem does a fencing token solve?
  A: A worker may pause beyond its lease while another takes over. When it wakes, its older token is lower than the current one, so storage rejects its write. A lease alone cannot stop the stale worker.

### Read
- [Temporal Python documentation](https://docs.temporal.io/develop/python) — workflows, activities and versioning
- [PostgreSQL SKIP LOCKED](https://www.postgresql.org/docs/current/sql-select.html#SQL-FOR-UPDATE-SHARE) — queue-like consumers
- [LangGraph backward compatibility](https://docs.langchain.com/oss/python/langgraph/backward-compatibility) — changing graphs with in-flight threads

## Day 80: Docker, CI/CD with Eval Gates, Canary and Prompt Rollout
Goal: Release code, prompts, tools and model changes through one reversible pipeline that blocks measurable regressions.
Time: 140 minutes

### Learn
- **Production Python images** — Use multi-stage builds, a locked dependency file, slim base image, non-root user and `.dockerignore`. Copy dependency files before source for layer caching. Use `exec` form commands so shutdown signals reach Python. Never put secrets in build arguments: inspect image history and try to recover one. Pin important images by digest.
- **Pipeline order** — Run format, types and unit tests; mocked graph tests; image build and vulnerability scan; smoke evals; then deploy the same image digest through each environment. Do not rebuild for production. Give CI short-lived cloud credentials through OIDC and minimum permissions. Forked pull requests must not access model keys.
- **Version the whole agent** — An agent release is a manifest: code commit, prompt hash, tool schemas, model id, parameters, retrieval index and policy version. Changing any one can change behaviour. Store it on every run. Avoid "latest" model aliases for gated releases, and show why code rollback alone does not restore a changed prompt or index.
- **Canary, shadow and rollback** — Shadow traffic compares outputs without showing them, but tools must be mocked to prevent duplicate actions. A canary serves a small consistent user group. Promote on quality, errors, latency, cost and safety over enough samples. Keep old and new state formats compatible while both versions run.
- **Database changes without downtime** — Expand, migrate, contract: add nullable structures, write compatible code, backfill in batches, switch reads, then remove old fields later. Destructive migrations make application rollback impossible. Test the old image against the new schema, and drain workers with a grace period longer than one safe step.

### Build
- **Release pipeline** — Containerise API and worker, then create a GitHub Actions pipeline with tests, eval gate, digest promotion and staged deployment to a local or low-cost environment. Accept when a failed eval blocks release, production uses the tested digest, and no secret appears in layers or logs.
- **Prompt canary and rollback** — Route 10% of threads by stable hash to a new prompt version. Accept when a thread stays on one version, metrics are split, a planted error increase stops rollout, and rollback affects new runs in under one minute without breaking active ones.

### Prove
- Q: What must be versioned to reproduce an agent's behaviour?
  A: Code, prompt, model id and settings, tool schemas and implementations, policy, retrieval index or data snapshot, and framework versions. Exact output may still vary, but recording the full manifest makes behaviour and evaluation differences explainable.
- Q: How is a shadow deployment risky for agents?
  A: The shadow agent might send messages, change data, spend money or expose private content. Mock writes, isolate storage and credentials, cap cost and mark traffic. Shadowing also cannot observe how users would respond to its different answers.
- Q: Why promote an image digest instead of rebuilding for production?
  A: Dependencies or base images can change between builds. A digest identifies the exact artifact tested in CI and staging, improving traceability and rollback. Configuration may differ by environment, but code contents should not.

### Read
- [Docker build best practices](https://docs.docker.com/build/building/best-practices/) — layers, users and multi-stage images
- [GitHub Actions OIDC](https://docs.github.com/en/actions/concepts/security/openid-connect) — credentials without stored cloud keys
- [Google SRE Workbook: Canarying releases](https://sre.google/workbook/canarying-releases/) — how to judge a canary

## Day 81: Scaling: Capacity, Autoscaling, Kubernetes and Infrastructure as Code
Goal: Calculate agent capacity, run API and workers on Kubernetes, and scale on the correct signal without losing active runs.
Time: 150 minutes

### Learn
- **Capacity from Little's law** — Average concurrency equals arrival rate times average duration. At 5 runs per second lasting 40 seconds, about 200 runs are active. Convert this to worker slots, database connections and provider tokens per minute. Usually a provider quota, not CPU, is the ceiling. Recalculate for a tenfold spike and slower p95 duration.
- **Kubernetes objects that matter** — A Pod runs containers; Deployment keeps replicas; Service gives a stable address; Ingress or Gateway exposes it; ConfigMap and Secret provide settings. Requests guide placement; memory limits can kill a process. Secrets are only encoded unless encryption at rest is enabled, so restrict access too.
- **Probes and graceful termination** — Startup tells whether boot finished, readiness controls traffic, liveness restarts a stuck process. Do not make liveness depend on the model provider, or an outage restarts everything. On `SIGTERM`, stop claiming jobs, checkpoint and exit within the grace period. Roll out during 20 active runs and count losses.
- **Scale on work, not CPU** — Agent workers often wait on network, so CPU remains low while the queue grows. Scale on queue depth or oldest-job age, for example with KEDA. Cap replicas by provider quota and database connections, or scaling just creates 429 errors. Add cooldown and per-tenant fairness.
- **Infrastructure as code** — Terraform or OpenTofu records desired cloud resources in files. Learn plan, apply, state, modules and drift. State may contain secrets and needs locking and restricted remote storage. Review destructive replacements in the plan. Change one setting manually, detect drift, and decide whether code or reality should win.

### Build
- **Local Kubernetes deployment** — Run API, workers and dependencies using kind or minikube with probes, resource requests, disruption-safe shutdown and queue-based worker scaling. Accept when a load spike adds workers, load removal reduces them, and a rolling update loses zero accepted runs.
- **Capacity model** — Create a script or sheet converting traffic, calls per run, tokens, duration and quotas into workers and monthly cost. Accept when a load test compares predicted and observed concurrency, identifies the first bottleneck, and leaves explicit safety headroom.

### Prove
- Q: Why is CPU a poor autoscaling signal for agent workers?
  A: They spend much time waiting for models and tools, so CPU may be low while users wait. Queue age and active slots reflect backlog better. Limit scaling using downstream quotas, connections and tenant fairness.
- Q: How many worker slots are needed for 2 runs per second averaging 30 seconds?
  A: Little's law gives about 60 active runs on average. Provision above that for variability, for example 80-90 slots after measuring peaks and p95, then check that provider quotas, memory and database connections support it.
- Q: What should happen when Kubernetes terminates an agent worker?
  A: It becomes unready, stops claiming work, finishes or checkpoints the current safe step, releases or lets its lease expire, and exits before the grace deadline. Another worker resumes from durable state using idempotent actions.

### Read
- [Kubernetes concepts](https://kubernetes.io/docs/concepts/) — workloads, services and configuration
- [Kubernetes probes](https://kubernetes.io/docs/concepts/workloads/pods/probes/) — what each probe should mean
- [KEDA concepts](https://keda.sh/docs/latest/concepts/) — scaling from event sources

## Day 82: Serving Open Models: Batching, KV Memory and Measuring vLLM
Goal: Serve an open model behind an OpenAI-compatible API, benchmark it honestly, and explain the throughput-latency trade-off.
Time: 150 minutes

### Learn
- **Memory budget** — Weights take about parameters times bytes per parameter: 8 billion at 16-bit is roughly 16 GB before runtime memory. The KV cache stores attention keys and values and grows with layers, cached tokens and active sequences. Estimate how many 4,000-token chats fit on one GPU, then compare with the server's startup report. If weights do not fit on one GPU, split each layer across GPUs in one machine (tensor parallelism), and split groups of layers across machines (pipeline parallelism).
- **Continuous batching and paged KV cache** — Static batching waits for the longest answer. Continuous batching adds and removes sequences between generation steps. PagedAttention stores KV blocks non-contiguously, reducing fragmentation. When memory runs out, vLLM can preempt and recompute requests. Watch its logs or Prometheus metrics for preemption while slowly increasing concurrency and context length.
- **Prefix caching and chunked prefill** — Automatic prefix caching reuses full KV blocks only when every preceding token matches. Chunked prefill mixes pieces of long prompts with ongoing decoding so streams do not freeze. Compare a shared system prompt against a unique first token, and record time to first token and between-token delay separately.
- **Quantisation and speculative decoding** — Quantisation stores weights with fewer bits, trading some quality or compatibility for memory. Speculative decoding proposes several tokens and the main model verifies them; benefit depends on acceptance rate and load. Neither is automatically faster for your traffic. Benchmark quality, latency and throughput before enabling either.
- **Benchmarking without lying** — Learn TTFT, TPOT, inter-token latency, throughput and goodput (requests meeting your latency target). Use realistic input and output lengths, warm up, sweep request rate and report p50 and p99. Repeating the same dataset can inflate prefix-cache hits, so change the seed or reset cache. State hardware and versions.

### Build
- **Serve and swap** — Run a small instruct model with `vllm serve` on Linux, WSL2 or a rented GPU; without a GPU use Ollama and mark which tests do not apply. For tool calls vLLM needs `--enable-auto-tool-choice` and a `--tool-call-parser` matching your model. Accept when your existing agent switches by base URL and model name, you report how many of 20 structured tool-call tests pass, and failures and incompatibilities are listed.
- **Load curve report** — Use `vllm bench serve` or GuideLLM at five request rates and two prompt lengths. Accept when plots show throughput against p99 TTFT and TPOT, the saturation point is marked, cache handling is documented, and cost per million output tokens is calculated from hardware price.

### Prove
- Q: How does continuous batching improve throughput?
  A: Completed sequences leave and waiting ones join between decoding steps, so GPU capacity is not held idle for the longest response. Throughput rises, but excessive concurrency can increase first-token delay, between-token delay or KV-cache preemption.
- Q: Your model fits on the GPU but requests fail or slow under load. Why?
  A: Weights are only part of memory. KV cache grows with active sequences and context length, causing queueing or preemption. Reduce context or concurrency, quantise if quality permits, add GPU capacity, and inspect cache utilisation.
- Q: When would you self-host instead of using a model API?
  A: When privacy, customisation, offline operation or sustained utilisation justifies it. Compare the full cost of GPUs, idle capacity, engineering, availability and quality. Low or bursty traffic often favours an API; measure at your actual usage.

### Read
- [vLLM optimization and tuning](https://docs.vllm.ai/en/latest/configuration/optimization/) — memory, preemption and chunked prefill
- [vLLM benchmark CLI](https://docs.vllm.ai/en/latest/benchmarking/cli/) — exact metric definitions and load controls
- [PagedAttention paper](https://arxiv.org/abs/2309.06180) — the idea behind vLLM's memory management

## Day 83: LoRA and QLoRA: Maths, Data and a Real Run
Goal: Fine-tune a small model on a justified narrow task and prove on held-out data whether it beat prompting.
Time: 150 minutes

### Learn
- **The LoRA equation** — Freeze weight matrix W and learn `W + (alpha/r) * B * A`, where rank r is small. B starts at zero, so training begins from the original model. For a 4096 by 4096 layer, full weights have 16.8 million values; rank 16 adds 131,072. Verify the count and explain why inference can merge them.
- **QLoRA** — The base is loaded in 4-bit NF4 while adapters train at higher precision. With PEFT use `BitsAndBytesConfig`, `prepare_model_for_kbit_training` and `LoraConfig`, including `r`, `lora_alpha`, `lora_dropout` and `target_modules`. It reduces base-weight memory, not all activation memory. Shorten sequence length and compare peak memory to see the difference.
- **Data is the project** — Start with a few hundred carefully checked examples for a narrow behaviour. Remove duplicates, split by source or customer to avoid leakage, cover refusals and hard cases, and use the exact model chat template. The common mistake is synthetic data that all sounds alike. Manually read at least 50 formatted examples after tokenisation.
- **Loss masking and training signals** — Usually learn only from assistant tokens, using prompt-completion data or `assistant_only_loss=True` in TRL. Watch training and validation loss, but judge generated task results. If training falls while validation rises, you are overfitting. First overfit 10 examples deliberately; failure suggests a pipeline bug.
- **Deployment and lifecycle** — Decide whether to merge the adapter or load it separately, which allows many task adapters on one base. Record base revision, tokenizer, data hash, licence and training settings. Test general abilities for forgetting. An adapter for one base revision may be incompatible with another even when names look similar.

### Build
- **Fine-tune a tool-call model** — Use TRL `SFTTrainer` with PEFT on 200 or more examples for one structured task and a small open model, using a free Colab GPU if you have none. Check every example with a validation script and read 50 yourself. Accept when formatted samples and loss masks were inspected, checkpoints resume, and an untouched test compares base, few-shot base and tuned model.
- **Fine-tuning decision report** — Accept when it includes valid JSON, correct tool, correct arguments, general regression, latency, training cost and 10 failure examples, plus an honest ship or do-not-ship decision with a rollback plan.

### Prove
- Q: Why does LoRA use fewer trainable parameters?
  A: It freezes the original matrix and learns two low-rank factors. For dimensions d_in and d_out, it adds r times their sum instead of d_in times d_out. A small r limits the update but is enough for many adaptations.
- Q: What does QLoRA quantise, and what remains expensive?
  A: It quantises the frozen base weights, commonly to 4-bit, while training adapters at higher precision. Activations, gradients for adapters, long sequences and optimiser state still consume memory. It is not the same as simply serving a 4-bit model.
- Q: When is fine-tuning preferable to RAG?
  A: When you need consistent behaviour, format or a narrow skill that examples can teach. Use retrieval for changing facts and citations. First try prompting, and combine approaches if needed; fine-tuning does not reliably provide updatable, source-backed knowledge.

### Read
- [LoRA paper](https://arxiv.org/abs/2106.09685) — equation and rank experiments
- [QLoRA paper](https://arxiv.org/abs/2305.14314) — NF4 and memory-efficient adaptation
- [TRL SFT Trainer](https://huggingface.co/docs/trl/sft_trainer) — formats, masking, PEFT and tool calling

## Day 84: DPO, GRPO, Distillation and When Not to Tune
Goal: Choose the correct post-training method from the feedback available, run a small experiment, and detect reward hacking.
Time: 150 minutes

### Learn
- **DPO: learn from pairs** — Direct Preference Optimization uses prompt, chosen and rejected answers. It raises the chosen answer's relative likelihood against a reference model; a higher `beta` keeps the model closer to that reference, a lower one lets it move further. Pairs should differ in the quality you care about, not only length. Track margins and generated quality, because better preference accuracy may still produce worse answers.
- **GRPO: learn from scored attempts** — For each prompt, sample several answers, score them, and compare each with its group rather than training a separate value model. It fits verifiable tasks such as tests, exact answers or tool success. If all samples get equal reward, there is no useful ranking signal; watch `frac_reward_zero_std`.
- **Rewards for agents** — Prefer verified end state plus small format rewards, and cap turns. TRL can expose `tools` and stateful environments to `GRPOTrainer`. Attack your own reward: can the model edit tests, exploit a parser or claim success? Keep hidden checks. A rising reward with falling human quality is reward hacking.
- **Distillation** — A smaller student learns from a stronger teacher's outputs or token distributions. Filter teacher answers with verification because errors transfer too. Measure on real cases the teacher did not generate. Compare total training plus serving cost with a cascade. Check provider and model licences, since some restrict using outputs for training.
- **When not to tune** — Do not tune before error analysis, a baseline, enough reviewed data and an owner for future retraining. Missing facts need retrieval, broken tools need engineering, vague instructions need prompting. Write the expected gain and stop condition before training. The most common waste is tuning a model to hide a retrieval bug.

### Build
- **Small preference or reward experiment** — Run DPO on 200 or more reviewed pairs, or GRPO on a tiny arithmetic or schema task with a deterministic reward. Accept when you save the base comparison, inspect 30 outputs, plot training signals, and test at least one attempted reward exploit.
- **Post-training decision tree** — Create a one-page guide from failure and available feedback to prompt, RAG, tool fix, SFT, DPO, GRPO or distillation. Accept when eight real failures from your projects are classified with evidence and at least four do not lead to training.

### Prove
- Q: When would you choose DPO instead of GRPO?
  A: Use DPO when you have good chosen/rejected pairs and quality is easier to compare than score. Use GRPO when you can generate attempts and automatically verify rewards. GRPO needs more sampling and careful environment design.
- Q: How does GRPO avoid a separate critic model?
  A: It samples a group of answers for the same prompt and uses each reward relative to the group's average, often normalised, as advantage. Better-than-group answers become more likely. Without reward variation, that prompt gives little learning signal.
- Q: Give an example of reward hacking and a defence.
  A: A coding model hard-codes visible test values or changes tests to gain reward. Use hidden tests, immutable graders, sandboxing, diverse cases and manual inspection. Monitor real task quality separately from the training reward.

### Read
- [TRL DPO Trainer](https://huggingface.co/docs/trl/dpo_trainer) — preference data and metrics
- [TRL GRPO Trainer](https://huggingface.co/docs/trl/grpo_trainer) — rewards, tools and environments
- [DeepSeekMath paper](https://arxiv.org/abs/2402.03300) — introduces GRPO

## Day 85: CAPSTONE 1: Specification, Architecture and Decision Records
Goal: Define a multi-tenant agent platform with measurable requirements, clear boundaries and reviewed trade-offs before coding.
Time: 180 minutes

### Learn
- **Choose a narrow product** — Pick one buyer and job, such as finance document operations or engineering support, not "an agent for everything". Define three user journeys, allowed actions, excluded actions and failure behaviour. State what earlier projects are reused. A narrow end-to-end product with evidence is stronger than ten disconnected features.
- **Non-functional requirements** — Specify active tenants, runs per second, p95 first event, completion time, cost per successful task, availability, retention and recovery. Mark assumptions. "Fast" and "scalable" are not testable. Calculate concurrency and token load from the numbers, then change one assumption by ten times and identify what fails first.
- **Architecture and trust boundaries** — Draw browser, API, queue, worker, model gateway, policy service, tool server, sandbox, databases and telemetry. Mark data owner, protocol, tenant identity and secret location on each arrow. Trace an approval and a crash through the diagram. If an arrow has no failure behaviour, the design is incomplete.

### Build
- **Capstone specification** — Write journeys, requirements, capacity estimate, API contract, database diagram, threat model and test plan. Accept when every critical requirement maps to an automated or manual test and a friend can explain the main flow without asking you.
- **Five architecture decision records** — Cover orchestration, durable execution, tenancy, tool security and model routing. Accept when each ADR has context, at least two alternatives, decision, consequence and a trigger for reconsidering it.

### Prove
- Q: Why did you choose this scope for your capstone?
  A: A strong answer names one user problem, why agent flexibility is needed, the riskiest action, and what is deliberately excluded. It connects scope to measurable success and production risks instead of listing technologies.
- Q: What makes an architecture decision record useful?
  A: It captures context and constraints, credible alternatives, the choice, its costs and when to revisit it. Future engineers can see why it was reasonable then, rather than only learning which library was installed.
- Q: Which requirement most shaped your architecture?
  A: Name one number or rule, such as surviving multi-day approvals. Explain how it forced durable state, worker release and idempotent actions, which alternatives failed it, and how a restart test proves the requirement.

### Read
- [Architecture decision records](https://adr.github.io/) — formats and examples
- [C4 model](https://c4model.com/) — clear diagrams at useful levels
- [OWASP threat modeling](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html) — trust boundaries and practical questions

## Day 86: CAPSTONE 2: Core Runtime and Durable State
Goal: Deliver the thinnest complete path from authenticated request to durable agent result, including restart and cancellation.
Time: 180 minutes

### Learn
- **Vertical slice first** — Build one boring real task through API, queue, worker, model, tool, event log and UI before adding features. Horizontal layers hide integration bugs until late. Use a fake model for deterministic tests and a real provider for a small contract suite. Delay a second framework or service until a requirement needs it.
- **Transactional boundaries** — Creating a run and publishing its queue message can fail between the two. Use one Postgres transaction for a queue, or a transactional outbox: save the event with the business data, then publish later. Consumers remain idempotent. Crash between each pair of writes and record expected recovery.
- **State ownership** — Decide which store is authoritative for run status, messages, checkpoints, tool effects and usage. Checkpoints are not a user-facing database. Use a state machine that rejects illegal changes such as `succeeded` to `running`. Test simultaneous cancel and completion, then define which event wins.

### Build
- **Runtime vertical slice** — Implement tenant-authenticated create, stream, status, cancel and resume using the durable worker from earlier days. Accept when killing API or worker at five injected points produces one coherent final status, ordered events and no repeated external effect.
- **Model gateway** — Add provider adapters, typed errors, token accounting, deadlines, budget reservation and routing by capability. Accept when two providers or one provider plus a mock pass the same contract tests, and every model call links to run, tenant and agent version.

### Prove
- Q: What problem does the transactional outbox solve?
  A: It prevents saving business data successfully but losing its queue message, or the reverse. Data and an outbox event commit together; a publisher retries delivery. Because publishing can repeat, consumers must handle duplicate event ids.
- Q: How do you handle cancel arriving as a run completes?
  A: Use an atomic state transition with a version or row lock. Define terminal states and which first commit wins. The loser reads the final state and returns it, rather than overwriting it or repeating effects.
- Q: Why use a fake model in most runtime tests?
  A: It makes tool calls, errors and timing deterministic, fast and free, so tests isolate runtime behaviour. A small live suite is still needed for provider schemas, streaming, usage and changes the fake cannot reveal.

### Read
- [Transactional outbox pattern](https://microservices.io/patterns/data/transactional-outbox.html) — solving the two-write problem
- [LangGraph test guide](https://docs.langchain.com/oss/python/langgraph/test) — testing graphs and partial execution
- [FastAPI dependencies](https://fastapi.tiangolo.com/tutorial/dependencies/) — clean authentication and tenant context

## Day 87: CAPSTONE 3: Tools, MCP and Permissions
Goal: Add useful external actions that remain correct, attributable and safe under retries, malicious content and changing permissions.
Time: 180 minutes

### Learn
- **Tool registry and execution pipeline** — For each tool store owner, version, schema, risk, scopes, timeout, retry safety and result limit. Execute in order: validate, authorise, approve, reserve budget, run, filter result, audit. Do not let MCP tools bypass the same pipeline. Break it with a valid schema but unauthorised object id.
- **Approval binding** — Bind approval to tenant, user, tool version, canonical arguments, expiry and one execution id. Recheck permissions when resuming because they may have changed. Show the user the resolved recipient, not just an opaque id. Attempt double-clicks, argument edits, expired approvals and an approver from another tenant.
- **MCP operations** — Discover through the current stateless protocol, cache within `ttlMs`, namespace tools and pin approved definition hashes. Support older servers only through an adapter's explicit legacy mode. Use one credential per user and server, not one global token. Test server timeout, changed schema and `input_required` responses.

### Build
- **Permissioned tool suite** — Add at least three read tools and two write tools, including one through your MCP server and one code-sandbox tool. Accept when read, propose, approve and execute work end to end, duplicate delivery produces one write, and all denied cases have tests.
- **Audit view** — Show who requested, which agent version proposed, policy decision, approver, exact arguments, result and trace id, with sensitive fields redacted. Accept when entries are append-only to the application role and an incident timeline can be reconstructed for one write.

### Prove
- Q: What must happen between a model's tool call and actual execution?
  A: Parse and validate it, authorise with the authenticated user, check policy and budget, obtain bound approval if needed, then execute with timeout and idempotency. Filter the result and write an audit record before returning it.
- Q: Why recheck permission after human approval?
  A: Time may have passed: the user could be removed, the object changed or policy tightened. Approval records consent, not permanent authority. Resume must verify current access, unchanged arguments and an unexpired approval.
- Q: How do you handle an MCP server changing its tool schema?
  A: Detect a new definition hash, stop automatic use, compare the change, run contract and safety tests, and request approval again if risk changed. Existing runs either keep a compatible version or fail with a clear recovery path.

### Read
- [MCP authorization](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization) — current token and discovery rules
- [LangChain human-in-the-loop](https://docs.langchain.com/oss/python/langchain/human-in-the-loop) — approve, edit and reject tool calls
- [OWASP authorization cheat sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) — deny by default and object-level checks

## Day 88: CAPSTONE 4: Evaluation and Observability
Goal: Make every claim about capstone quality, reliability, speed and cost traceable to saved evidence.
Time: 180 minutes

### Learn
- **Service objectives** — Define a service-level indicator (a measurement), objective (target) and error budget (allowed failures). Separate API availability from successful task completion. A run that returns a polite wrong answer is available but unsuccessful. Choose windows and exclusions before reading results, and alert when the budget burns quickly.
- **Evaluation coverage** — Map user journeys, tools, languages, permissions and failures to cases. Use Project 5 for deterministic state, trajectory, consistency and calibrated judge checks. Include multi-day approval, provider fallback and cross-tenant canaries. Look for empty cells in the coverage map, because an average cannot reveal an untested action.
- **Investigation path** — From a dashboard point, open a run, trace, prompt and tool versions, checkpoint summary, grader result and safe replay. Do not re-execute writes during replay. Ask someone else to diagnose a planted issue, or plant five, shuffle them and diagnose one blind; the first missing link they encounter is your next observability task.

### Build
- **Capstone eval suite** — Add at least 60 cases across normal, edge, failure and adversarial categories, with 10 critical journeys repeated 5 times. Accept when code grades every write, judge calibration is reported, failures are categorised, and CI blocks two planted regressions.
- **Operations dashboard and runbook** — Show task success, p95 stages, queue age, cost, budget reservations, provider errors, policy denials and approvals. Accept when three alerts have clear owners and actions, and a planted failure is diagnosed in under five minutes from the dashboard.

### Prove
- Q: What is the difference between availability and task success?
  A: Availability asks whether the service responded correctly at a technical level. Task success asks whether the user's goal was completed under policy. A fast 200 response containing a wrong refund is available but failed.
- Q: How would you use an error budget for an agent product?
  A: Set a target such as 99.5% valid run completion over 30 days and track allowed failures. When it burns too quickly, pause risky releases and prioritise reliability. Keep safety violations as separate zero-tolerance gates.
- Q: How do you replay a production failure safely?
  A: Load recorded inputs and versions into an isolated environment, use saved read-tool results and mocked write tools, remove private data, and mark the replay. Then compare graph decisions; never reuse real side-effect credentials.

### Read
- [Google SRE Workbook: Implementing SLOs](https://sre.google/workbook/implementing-slos/) — useful measurements and error budgets
- [Prometheus metric types](https://prometheus.io/docs/concepts/metric_types/) — counters, gauges and histograms
- [OpenTelemetry traces](https://opentelemetry.io/docs/concepts/signals/traces/) — context and span relationships

## Day 89: CAPSTONE 5: Load, Failure and Security Testing
Goal: Find and fix the capstone's real limits under realistic traffic, dependency failures and hostile use.
Time: 180 minutes

### Learn
- **Realistic load** — Use an open workload: requests arrive at a chosen rate even when the service slows. A closed loop where users wait hides overload. Simulate model latency from recorded distributions to avoid high bills, then validate a small live sample. Test steady, ramp, spike and soak loads with varied tenants and run lengths.
- **Find the bottleneck** — Track queue age, active slots, event-loop delay, CPU, memory, pool wait, database locks and provider quota. Change one limit at a time. Raising worker count may only move the queue into Postgres. Report the first saturated resource, evidence and safe capacity, not just peak requests per second.
- **Failure and security drills** — Kill workers, pause database, throttle provider, corrupt tool output, fill the queue, expire approval and revoke access. Repeat cross-tenant, injection, SSRF, stored script and denial-of-wallet attacks. Define expected user message and data state beforehand. A test without an expected result becomes a demonstration, not evidence.

### Build
- **Load and chaos report** — Run at least 500 mocked agent runs with a spike to 5 times normal traffic and three injected outages. Accept when no accepted run disappears, no write duplicates, tenants remain fairly served, recovery time is measured, and safe capacity has a stated margin.
- **Security verification** — Rerun red-team cases plus automated dependency, secret and container scans. Accept when critical findings are fixed, accepted risks have owner and expiry date, five cross-tenant paths fail, and a forced malicious model cannot exceed its granted authority.

### Prove
- Q: Why can a closed-loop load test miss overload?
  A: Each simulated user waits for a response before sending another, so arrival rate automatically falls when the system slows. Real traffic may keep arriving. An open-loop test holds arrival rate and reveals queue growth and latency collapse.
- Q: Your workers tripled but throughput did not. What do you investigate?
  A: Look for a downstream limit: provider quota, database connections or locks, one noisy tenant, sandbox capacity or a shared rate limiter. Compare utilisation and wait time by stage; more workers may worsen contention.
- Q: What is denial of wallet?
  A: An attacker causes expensive model or tool use rather than simply crashing the service. Defend with authentication, input limits, per-user and tenant budgets reserved atomically, concurrency caps, loop detection, anomaly alerts and an emergency stop.

### Read
- [k6 documentation](https://grafana.com/docs/k6/latest/) — arrival-rate executors and thresholds
- [Google SRE: Handling overload](https://sre.google/sre-book/handling-overload/) — quotas and load shedding
- [OWASP API Security Top 10](https://owasp.org/API-Security/editions/2023/en/0x11-t10/) — object authorization and resource consumption

## Day 90: CAPSTONE 6: Demo, Documentation and Technical Write-up
Goal: Present the capstone so a stranger can run it, trust its evidence and understand your engineering judgement.
Time: 180 minutes

### Learn
- **A README for reviewers** — Start with user problem, result, demo and architecture, then setup, tests, evidence and limits. Provide mock mode so reviewers need no paid key. Explain unusual engineering, not every library. Ask a friend to start from a clean machine, stay silent, and record every place they get stuck.
- **A strong five-minute demo** — Show one normal task, one injected failure and one safety control. Narrate user value and invariant: "I kill the worker here; the run resumes and the refund is not repeated." Keep a recording for network problems. Avoid watching tokens for two minutes or presenting only a perfect path.
- **Honest technical writing** — Structure the case study as constraint, first design, measured failure, change and result. Include sample size, conditions, limitations and one rejected option. Distinguish mock load from real users. Never claim customers, scale or savings you did not have; a precise small result is more credible than a grand estimate.

### Build
- **Release the capstone** — Publish the repository with licence, setup, architecture, ADRs, tests, eval report, security notes and known limits. Accept when a clean clone starts in under 15 minutes, all links work, git history contains no secrets, and a tagged release reproduces the reported mock tests.
- **Demo and article** — Record a 3-5 minute demo and write 800-1,200 words about one hard problem. Accept when the failure-and-recovery scene is visible, every metric links to evidence, and two reviewers can state the problem, design choice and result after reading.

### Prove
- Q: Give your capstone's architecture in 90 seconds.
  A: Name the user and requirement, trace one request through API, durable run, worker, model gateway, policy and tool, then explain state recovery. Finish with one trade-off, one measured result and one limitation rather than listing every component.
- Q: What was the hardest bug in this project?
  A: Choose a real, reproducible bug. Explain symptoms, the evidence that narrowed it, wrong hypothesis, root cause, fix, regression test and lesson. A race between lease expiry and tool completion is a stronger story than package installation.
- Q: What would you change for ten times more traffic?
  A: Start from the measured bottleneck and new arrival rate. Explain provider quotas, queue partitioning, tenant fairness, database growth and regional needs. Change only the constrained parts, add a load test, and state what can remain unchanged.

### Read
- [Google technical writing courses](https://developers.google.com/tech-writing) — concise engineering explanations
- [GitHub: About READMEs](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-readmes) — helping readers start
- [Diátaxis](https://diataxis.fr/) — separate tutorials, guides, reference and explanation
