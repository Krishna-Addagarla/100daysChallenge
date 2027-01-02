# Phase: Production Platform, Open Models and Fine-Tuning
Outcome: You can run agents as a secure multi-tenant service, serve and fine-tune open models with evidence, and ship a capstone platform that survives a design review.

## Day 77: Serving Agents: Streaming, Background Runs, Cancel, Reconnect
Goal: Build an agent API whose runs survive a closed browser, can be cancelled, and can be rejoined without losing or repeating events.
Time: 150 minutes

### Learn
- **A run is a resource, not a request** — A web request can break after seconds, but an agent may work for minutes. So its work gets an ID.
  Word: run — one execution of an agent on a thread, saved in the database
  - `POST /runs` answers 202 ("accepted") with an ID. A separate worker does the work
  - States: queued, running, waiting, succeeded, failed, cancelled
  - The browser only watches, so a closed tab changes nothing
  Learn: [Asynchronous Request-Reply pattern (Microsoft)](https://learn.microsoft.com/en-us/azure/architecture/patterns/asynchronous-request-reply) — read "Solution"
  Done: you can draw the states and every allowed change.
- **Server-Sent Events in detail** — You streamed events on day 38. Now each one also gets an `id`.
  - After a break, the browser's `EventSource` sends the last ID as `Last-Event-ID`
  - A comment every 15 seconds and `X-Accel-Buffering: no` keep proxies from disturbing the stream
  - `EventSource` can't send an `Authorization` header. Use a cookie or `fetch`
  Learn: [Server-Sent Events (FastAPI docs)](https://fastapi.tiangolo.com/tutorial/server-sent-events/) — read "Resuming with Last-Event-ID" and "Technical Details"
  Done: you saw this header in your browser's network tab.
- **Durable event log** — Save each event with a number before you send it. Then a client can ask for "everything after 41".
  - Count per run: 1, 2, 3, without gaps
  - Send the saved events first, then the live ones
  - The trap: an event that arrives between these two steps is lost
  Learn: [Announcing Durable Streams (Electric)](https://electric.ax/blog/2025/12/09/announcing-durable-streams) — read "Why Durable Streams" and "What are Durable Streams?"
  Done: you can explain the trap with events 41, 42 and 43.
- **Cancellation that really stops work** — A cancel button that only hides the text still costs you money.
  - Save the wish in the database. The worker checks it, and calls `task.cancel()`
  - Python raises `CancelledError`: close the provider's stream, then raise it again
  - A sent email stays sent. Report what was already done
  Learn: [Coroutines and tasks (Python docs)](https://docs.python.org/3/library/asyncio-task.html) — read "Task cancellation" and "Cleaning up on cancellation"
  Done: after a cancel, your token count stops growing.
- **Concurrent messages on one thread** — A user sends "and for two people?" while the agent still works. You need a rule.
  - Refuse (409), queue, interrupt, or roll back
  - Without a rule, two runs change one checkpoint
  - Let the database enforce it: a Python lock doesn't reach the second server
  Learn: [Double texting (LangChain docs)](https://docs.langchain.com/langsmith/double-texting) — read all four options
  Done: you chose a rule for your support agent, and can say why.

### Build
- **Run service** — Build an API and a separate worker that share one database: Postgres, or SQLite in WAL mode.
  1. Tables: `runs` (ID, thread, state, cancel), and `events` with the primary key `(run_id, seq)`.
  2. Create this index: `CREATE UNIQUE INDEX one_active ON runs(thread) WHERE state IN ('queued','running','waiting')`. A second active run now fails: answer 409.
  3. `worker.py`, a second process, takes queued runs, and saves the events of a fake agent. It checks `cancel` every 0.2 seconds.
  4. The stream endpoint reads events after `Last-Event-ID` every 50 ms.
  5. End the stream if nothing is left and the run is over. Otherwise, late clients wait forever.
  6. Test with `httpx`: cut 100 streams at random places, and continue. Restart the API during a run.
  Done: all 100 equal the uninterrupted stream, the worker survives the restart, and cancel stops new model calls within 2 seconds.
- **Minimal client** — Write one page that recovers from a lost connection at any moment.
  1. Show text, tool cards, the state, and buttons for approve and cancel.
  2. Keep the run's ID in the address. After a refresh, read from event 0.
  3. Ignore numbers you already have. Show an error if the stream breaks.
  4. Clean the model's Markdown with DOMPurify: `ALLOWED_TAGS` with a few text tags, without `img`.
  Done: a refresh rebuilds the page. A reply with `<script>` or a remote image runs and loads nothing.

### Prove
- Q: Why not run the agent directly inside the streaming request handler?
  A: Then its life depends on one connection and one server. A refresh, timeout or deploy loses the work. With a saved run and a worker, users can reconnect or cancel, and I can limit parallel runs.
- Q: How do you replay events and switch to live delivery without a gap?
  A: I subscribe first, then read the saved events, and drop numbers I already sent. Or I ask the database repeatedly for newer numbers. Reading first and subscribing later can miss events.
- Q: SSE or WebSocket for an agent chat?
  A: SSE fits tokens from server to browser, and normal POST requests carry the input. A WebSocket suits fast traffic in both directions, such as voice. But I must build reconnecting myself.

### Read
- [DOMPurify (GitHub)](https://github.com/cure53/DOMPurify) — removes dangerous HTML

## Day 78: Data Model, Multi-Tenancy, Budgets and Rate Limits
Goal: Design a Postgres schema where one customer cannot read another's data or spend another's budget, even when application code has a bug.
Time: 150 minutes

### Learn
- **Core schema** — Every row belongs to one tenant (customer company), so every table has a `tenant_id`.
  Word: composite foreign key — a pointer made of two columns, such as `(tenant_id, thread_id)`
  - Tables: users, agents, versions, threads, runs, messages, tool calls, approvals, usage
  - A version never changes. A new prompt makes a new one
  - With a composite key, a run of A can't point to a thread of B
  Learn: [Multi-tenant Applications (Citus docs)](https://docs.citusdata.com/en/stable/use_cases/multi_tenant.html) — read "Preparing Tables and Ingesting Data"
  Done: you drew your tables and their pointers.
- **Isolation choices** — Customers can share tables, or get their own ones. The three ways have names.
  - Pool: shared tables. Cheap, but one forgotten filter leaks
  - Bridge: a schema each, so 500 customers need 500 migrations
  - Silo: a database each, the strongest and most expensive
  - Caches, vector indexes, files, traces and queues need the same wall
  Learn: [Multi-tenant isolation (AWS)](https://aws.amazon.com/blogs/database/multi-tenant-data-isolation-with-postgresql-row-level-security/) — read "Data partitioning options"
  Done: you listed every place with customer data, and its wall.
- **Row-level security** — On day 21, Postgres hid rows of other tenants. Now protect all tables, and shared connections.
  - Set the tenant inside each transaction: `SELECT set_config('app.tenant', %s, true)`
  - `SET LOCAL` does the same, but takes no parameters
  - Superusers and `BYPASSRLS` roles see everything, and so do owners without `FORCE`
  - Foreign keys ignore these rules, so a simple key accepts B's thread
  Learn: [PostgreSQL in a multitenant solution (Microsoft)](https://learn.microsoft.com/en-us/azure/architecture/guide/multitenant/service/postgresql) — read "Row-level security" and "Tenant context for row-level security"
  Done: you know what breaks without `true`.
- **Usage ledger and budgets** — Reserve the highest possible cost before a call, and correct it afterwards.
  Word: ledger — a list of money movements that only grows
  - "Read the balance, then call" shows 50 parallel requests the same money
  - Each entry: unique request ID, model, tokens, price version, amount
  - Use whole numbers: count in millionths of a dollar
  Learn: [Two-Phase Transfers (TigerBeetle docs)](https://docs.tigerbeetle.com/coding/two-phase-transfers/) — read from the start to "Expire Pending Transfer"
  Done: you can follow a $2 reservation that really cost $1.20.
- **Rate limits for agents** — One agent run may make 40 model calls, so counting requests isn't enough.
  - Limit requests, tokens, parallel runs and money, per user and tenant
  - Token buckets (system design, day 10) allow short bursts. Semaphores limit long runs
  - Answer 429 with `Retry-After`, and let no tenant fill the queue
  Learn: [Scaling your API with rate limiters (Stripe)](https://stripe.com/blog/rate-limiters) — read "Request rate limiter" and "Concurrent requests limiter"
  Done: you chose four limits for a free and a paying customer.

### Build
- **Multi-tenant schema with RLS** — Let the database itself protect customers from bugs in your code.
  1. In Postgres, create `threads`, `runs`, `messages` and `usage`, each with `UNIQUE (tenant_id, id)`.
  2. Connect them: `FOREIGN KEY (tenant_id, thread_id) REFERENCES threads (tenant_id, id)`.
  3. Add day 21's tenant policy to each table, with `FORCE`. `app` may read and insert, but owns nothing.
  4. Write `tenant_tx(tenant)`: it starts a transaction, and sets the tenant.
  5. With a connection pool of size 1, query as A, as B, and without a tenant.
  Done: without `WHERE`, `app` sees only allowed rows, and none without a tenant. A's run on B's thread fails.
- **Budget reservation service** — Runs that work in parallel must never spend more than the customer has.
  1. Tables: `budgets` (tenant, free) and `ledger`, with one `start` entry, and at most one `reserve` and `end` per call.
  2. `reserve` runs `UPDATE budgets SET free = free - :m WHERE tenant = :t AND free >= :m`. No changed row means "refused".
  3. `settle` gives back maximum minus real cost. `release` gives back everything. A known call ID changes nothing.
  4. `expire` closes old reservations, after asking the provider.
  5. Start 100 threads with money for 10. Rebuild the balance from the ledger.
  Done: exactly 10 are allowed, retries cost nothing extra, and both balances are equal.

### Prove
- Q: How do you prevent cross-tenant leaks in a RAG or agent platform?
  A: The tenant comes from the login, never the model. Code, RLS, search filters, cache keys, file paths and jobs use it. I test with planted documents and missing filters.
- Q: Why is `SET LOCAL` important with connection pooling and RLS?
  A: It ends with the transaction. A normal setting stays on the shared connection, and the next customer gets it. So every transaction sets the tenant first.
- Q: How would you enforce a monthly budget with concurrent agent runs?
  A: I reserve the highest possible cost in one atomic step, or refuse. Afterwards I book the real cost once, and give back the rest. Reservations of crashed workers expire, after a check.

### Read
- [Row Security Policies (PostgreSQL docs)](https://www.postgresql.org/docs/current/ddl-rowsecurity.html) — all rules and exceptions

## Day 79: Long-Running Agents: Queues, Workers and Durable Workflows
Goal: Run agents for hours or days through crashes, deploys and human waits without losing progress or repeating side effects.
Time: 150 minutes

### Learn
- **Queue semantics** — A queue delivers each job at least once, so a crash at the wrong moment runs a tool twice.
  - A worker sends an email, dies before "done", and the next one sends it again
  - Long jobs must extend their visibility timeout (system design, day 43)
  - After several tries, a job goes to the dead letters
  Learn: [Amazon SQS visibility timeout (AWS)](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.html) — read "Handling failures" and "Best practices"
  Done: you can name the moment when a crash repeats work.
- **Postgres as a queue** — For many agent systems, a table of jobs in Postgres is enough.
  - `SELECT ... FOR UPDATE SKIP LOCKED` gives each worker another row
  - Columns: `lease_until`, `attempt`, and a fencing token (system design, day 40)
  - Commit the claim at once, before the model call
  Learn: [Queue system using SKIP LOCKED (Neon)](https://neon.com/guides/queue-system) — read "Fetch tasks using SKIP LOCKED" and "Track stuck tasks"
  Done: two `psql` windows claimed two different jobs.
- **Durable execution** — A workflow engine such as Temporal saves each finished step, and continues after a crash.
  Word: activity — a step that touches the outside world, such as a model call
  - After a crash, the workflow code runs again, but gets saved results
  - So it must decide the same each time: no clock, random numbers or network
  - An activity can run twice, so it needs an idempotency key
  Learn: [Temporal Workflow (Temporal docs)](https://docs.temporal.io/workflows) — read "How Workflow replay works" and "Resuming a Workflow"
  Done: you know why `if random() < 0.5` breaks a workflow.
- **LangGraph persistence versus a workflow engine** — LangGraph saves the state, but nobody starts a dead run again.
  - You add the restart, the timers and "only one worker per thread"
  - An engine brings these, but is one more system
  - Together: graph inside, engine outside. Only one retries
  Learn: [Checkpoints Are Not Durable Execution (Diagrid, a vendor)](https://diagrid.io/blog/checkpoints-are-not-durable-execution-why-langgraph-crewai-google-adk-and-others-fall-short-for-production-agent-workflows) — read "LangGraph: Checkpointers That Require You to Be the Orchestrator"
  Done: you listed what your own project still lacks.
- **Waiting, versioning and history size** — A run that waits two days for approval uses no worker, and may wake up in newer code.
  - Keep old nodes until no run waits there. New state fields are optional
  - Save the version in the state, and branch on it
  - Temporal's limit per run: 51,200 events or 50 MB (January 2027)
  Learn: [Backward compatibility (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/backward-compatibility) — read "Technical compatibility" and "Recommended patterns"
  Done: you renamed a waiting node. In our test (LangGraph 1.3.6), the run ended without an error, and published nothing.

### Build
- **Crash-safe worker** — Build a job queue that loses nothing, even if its workers often die.
  1. Table `jobs`: state, attempt, token, `lease_until`. In SQLite, use `UPDATE ... RETURNING` instead of `SKIP LOCKED`.
  2. `claim()` takes an open or expired job, and raises attempt and token.
  3. A thread extends the lease. Finish only `WHERE token = :mine`.
  4. After an error, wait longer each time. After 4 tries: `dead`.
  5. The fake payment inserts the key `pay:{job_id}`, and ignores a known one.
  6. Run 200 jobs with 5 workers. With 5% chance, call `os._exit(1)` before or after paying. Every 50th job fails.
  7. Let some workers sleep longer than their lease, without extending it.
  Done: normally, 196 jobs have one payment each, and 4 are dead. Sleepers with an old token were refused.
- **Durable approval flow** — Research, wait for a person, then publish, with everything stopped in between.
  1. Use your queue with LangGraph: `research`, `approve` with `interrupt()`, `publish`, `give_up`.
  2. Save the decision once: `UPDATE approvals SET decision = :d WHERE run = :r AND decision IS NULL`. Then queue a job that resumes the run.
  3. A timer row does the same with `timeout`, which leads to `give_up`.
  4. Stop everything, add a node `check` for new runs, and approve an old run.
  Done: the run continues, a second click changes nothing, and the old run skips `check`.

### Prove
- Q: Can a queue guarantee that an agent's email is sent exactly once?
  A: No. The worker can crash between sending and "done". I use a stable idempotency key, or ask the email service what happened before I try again.
- Q: Why must Temporal workflow code be deterministic?
  A: After a crash, the code runs again against the saved history. If a clock or random number changes a decision, it no longer fits. So such work belongs in activities.
- Q: What problem does a fencing token solve?
  A: A worker sleeps longer than its lease, and another takes the job. When the first wakes up, its token is lower, so the database refuses its write.

### Read
- [Message passing in Python (Temporal docs)](https://docs.temporal.io/develop/python/workflows/message-passing) — "Wait for a Signal or Update to arrive" shows an approval

## Day 80: Docker, CI/CD with Eval Gates, Canary and Prompt Rollout
Goal: Release code, prompts, tools and model changes through one reversible pipeline that blocks measurable regressions.
Time: 140 minutes

### Learn
- **Production Python images** — Make the image, the package your container starts from, small, repeatable and free of secrets.
  Word: multi-stage build — one stage builds, and only its result goes into the final image
  - Copy the lock file and install, then copy your code. So small changes build fast
  - Use a non-root user, a slim base and `.dockerignore`
  - `CMD ["python", "worker.py"]` lets the stop signal reach Python
  Learn: [Building best practices (Docker docs)](https://docs.docker.com/build/building/best-practices/) — read "Use multi-stage builds", "Leverage build cache" and "Pin base image versions"
  Done: you found a fake build-argument secret with `docker history --no-trunc`.
- **Pipeline order** — Cheap checks run first, and production gets exactly the image that was tested.
  - Tests with a fake model, build, security scan, smoke evals, staging (a test copy), production
  - Pass on the image digest (day 74), not a tag like `latest`
  - OIDC gives CI a cloud key for minutes, so you store none
  Learn: [Build Once, Promote Everywhere (OneUptime)](https://oneuptime.com/blog/post/2026-07-28-build-once-promote-everywhere/view) — read "Define the Unit of Promotion" and "Split the Pipeline into Build and Promotion"
  Done: you know why a second build can differ.
- **Version the whole agent** — An agent is more than code, so list all its parts in one file, and save its ID with each run.
  Word: manifest — this list: commit, prompt hash, tool schemas, model ID, settings, search index, policy
  - Old code doesn't bring back an old prompt or index
  - Use exact model IDs, not moving aliases
  Learn: [Why model versioning is not enough (Stack Overflow)](https://stackoverflow.blog/2026/09/28/why-model-versioning-is-not-enough-for-production-ai/) — read "Define the release before automating it"
  Done: for an old run, you can name all seven parts.
- **Canary, shadow and rollback** — A canary answers a few real users. A shadow gets the same requests, but nobody sees its answers.
  - A shadow agent with real tools sends each email twice. Replace everything that writes
  - Compare quality, errors, time, cost and safety
  - Both versions must read the same saved state
  Learn: [What Is Shadow Testing? (Arize)](https://arize.com/glossary/shadow-testing-llms-agents/) — read "Side effects are the whole problem for agents" and "Shadow testing, canaries, and A/B tests"
  Done: you know what only a canary can tell you.
- **Database changes without downtime** — Old and new workers run together, so use expand, migrate, contract (system design, day 52).
  - Delete old columns much later, or you can't go back
  - Test the old image against the new schema
  - Give stopping workers time to finish one safe step
  Learn: [Expand and contract pattern (Prisma)](https://www.prisma.io/dataguide/types/relational/expand-and-contract-pattern) — read "Step 2" to "Step 7"
  Done: you planned the seven steps for one column of your `runs` table.

### Build
- **Release pipeline** — Let GitHub Actions build, test and release your API and worker.
  1. Write a multi-stage Dockerfile. Start API and worker from the same image.
  2. Job 1: test, build, push to GitHub's registry, and output the digest.
  3. Job 2: start the image by digest, and run your smoke evals of day 76. The fake model fails if the prompt lacks a rule.
  4. Job 3, only after job 2: save the digest in an artifact `production.env`.
  5. On your laptop, start this `image@sha256:...` with Docker Compose.
  6. Delete a rule from the prompt. Later, search layers and logs for a planted fake key.
  Done: the bad prompt stops the release, production runs the tested digest, and the key appears nowhere.
- **Prompt canary and rollback** — Give 10% of the threads a new prompt, and stop by itself if it is worse.
  1. Bucket: `int(sha256(f"v2:{thread}".encode()).hexdigest(), 16) % 100`. Below 10 means the new prompt.
  2. Each new run reads the percentage from the database, and saves its prompt version.
  3. After 200 canary runs, set 0% if its error rate is 5 points higher.
  4. Simulate 5% errors, and then 15% for the new prompt.
  Done: about 10% of 10,000 threads get it, always the same ones. Only the bad prompt stops, new runs switch within a minute, and active ones finish.

### Prove
- Q: What must be versioned to reproduce an agent's behaviour?
  A: Code, prompt, model ID and settings, tool schemas, policy, search index and library versions. Answers may still vary, but each run saves its manifest, so I can explain differences.
- Q: How is a shadow deployment risky for agents?
  A: It could send messages, change data or spend money a second time. I replace all writing tools, separate its keys, and limit its cost. It also can't show how users react.
- Q: Why promote an image digest instead of rebuilding for production?
  A: Libraries or the base image can change between two builds. The digest names exactly the package I tested, and makes going back easy. Only the settings differ per environment.

### Read
- [OpenID Connect (GitHub docs)](https://docs.github.com/en/actions/concepts/security/openid-connect) — cloud access without stored keys

## Day 81: Scaling: Capacity, Autoscaling, Kubernetes and Infrastructure as Code
Goal: Calculate agent capacity, run API and workers on Kubernetes, and scale on the correct signal without losing active runs.
Time: 140 minutes

### Learn
- **Capacity from Little's law** — Active runs are arrivals times duration (system design, day 12): 5 per second × 40 seconds = 200.
  Word: quota — the calls or tokens per minute that your provider allows
  - Turn this into slots, connections and tokens per minute
  - Usually the quota is the first limit, not your servers
  - Calculate again for tenfold traffic
  Learn: [API-Based GenAI Capacity Planning (AWS)](https://builder.aws.com/content/3J4lKVONy5bgPw0oKw7jjfLR7b5/api-based-gen-ai-capacity-planning-sizing-managed-llm-apis) — read "2. The Five Numbers You Must Calculate" to "4. Find the Real Bottleneck"
  Done: you can calculate why 2 million tokens per minute allow only 83 runs of 24,000 tokens.
- **Kubernetes objects that matter** — You know pods, Deployments and Services (system design, day 51). Settings and keys come on top.
  Word: ConfigMap — settings that Kubernetes gives to your pods
  - A Secret holds keys, but by default it is only encoded, not encrypted
  - So turn on encryption, and limit who may read it
  - Reserve memory for each worker. Above its limit, it is killed
  Learn: [Good practices for Secrets (Kubernetes)](https://kubernetes.io/docs/concepts/security/secrets-good-practices/) — read "Cluster administrators"
  Done: you decoded a Secret without any password.
- **Probes and graceful termination** — A rollout stops your workers, but it must not stop their runs.
  - Liveness must not ask the model provider, or its outage restarts all pods
  - After SIGTERM: no new job, save the state, release the lease, exit
  - Very long runs: start the new version beside the old one
  Learn: [Graceful shutdown in Kubernetes (LearnKube)](https://learnkube.com/graceful-shutdown) — read "How to gracefully shut down pods" and "Graceful shutdown for long-lived connections and long-running tasks"
  Done: you can list the four steps after SIGTERM.
- **Scale on work, not CPU** — Workers mostly wait for the model, so the CPU stays calm while the queue grows.
  Word: KEDA — an addition to Kubernetes that scales by events, such as waiting jobs
  - Scale by open jobs, or the age of the oldest
  - Set a maximum from your quota. More workers only bring 429 errors
  - Scale down slowly, and treat tenants fairly
  Learn: [Scaling Deployments (KEDA docs)](https://keda.sh/docs/latest/concepts/scaling-deployments/) — read "Long-running executions"
  Done: you know what protects a stopped worker's run.
- **Infrastructure as code** — You write servers and databases into files, and a tool such as OpenTofu or Terraform creates them.
  Word: drift — here: somebody changed reality by hand, and the files don't know
  - `plan` shows the changes, `apply` makes them. Look for "destroy" first
  - The state file remembers what exists. It may contain secrets, so protect it
  Learn: [What is OpenTofu? (OpenTofu docs)](https://opentofu.org/docs/intro/) — read from the start to "Track your infrastructure"
  Done: you created a `local_file` resource, changed the file by hand, and saw drift in `plan`.

### Build
- **Local Kubernetes deployment** — Let the number of workers follow the work, without losing a run.
  1. Install kind, a small Kubernetes inside Docker. Load yesterday's image with `kind load docker-image`.
  2. Deploy Postgres, API and worker, with probes, memory requests and 60 seconds to stop.
  3. Scale the worker with KEDA's PostgreSQL trigger: count open and running jobs, 2 per worker, 1 to 6 workers.
  4. Laptop too small? Write `scaler.py` with the same rule. It starts `worker.py` processes, and stops them with a flag.
  5. Add 40 jobs at once. Later, roll out a new version during 20 runs.
  Done: workers go from 1 to 6 and back, and each accepted run finishes once.
- **Capacity model** — Write a sheet or a small script that turns traffic into workers, tokens and money.
  1. Inputs: runs per second, duration, calls per run, tokens per call, prices, and your real quotas.
  2. Calculate active runs, slots with 30% free, calls and tokens per minute, monthly cost.
  3. Divide each need by its limit. The highest share is your first bottleneck.
  Done: 2 runs per second of 30 seconds, with 8 calls of 3,000 input tokens, give 60 active runs, 86 slots, and 2.88 million input tokens per minute.

### Prove
- Q: Why is CPU a poor autoscaling signal for agent workers?
  A: They wait for models and tools, so the CPU is idle while users wait. The age of the oldest job shows the real delay. Quota and database connections set my maximum.
- Q: How many worker slots are needed for 2 runs per second averaging 30 seconds?
  A: Little's law gives 60 active runs on average. I plan 80 to 90 slots, because traffic isn't even. Then I check quota, memory and connections.
- Q: What should happen when Kubernetes terminates an agent worker?
  A: It takes no new jobs, saves the current step, and releases its lease in time. Another worker continues from there, with idempotent actions.

### Read
- [PostgreSQL trigger (KEDA docs)](https://keda.sh/docs/latest/scalers/postgresql/) — the settings for step 3

## Day 82: Serving Open Models: Batching, KV Memory and Measuring vLLM
Goal: Serve an open model behind an OpenAI-compatible API, benchmark it honestly, and explain the throughput-latency trade-off.
Time: 150 minutes

### Learn
- **Memory budget** — GPU memory holds the weights (the model's numbers), and a KV cache for each chat (day 4).
  - Weights: 8 billion parameters × 2 bytes = 16 GB
  - With 32 layers and 8 key-value heads, 4,000 tokens need 0.52 GB of cache
  - Too big? Tensor parallelism splits each layer. Pipeline parallelism gives each GPU some layers
  Learn: [Mastering LLM Techniques: Inference Optimization (NVIDIA)](https://developer.nvidia.com/blog/mastering-llm-techniques-inference-optimization/) — read "LLM memory requirement", "Pipeline parallelism" and "Tensor parallelism"
  Done: you can show why 24 GB hold at most 15 such chats.
- **Continuous batching and paged KV cache** — A GPU serves many chats together. Continuous batching refills free places at once.
  Word: preempt — stop a request, free its memory, and calculate it again later
  - Static batching waits for the longest: 10, 10, 10 and 100 tokens waste two thirds
  - PagedAttention stores the cache in small blocks, so it wastes little memory
  - If memory runs out, vLLM preempts, and logs a warning
  Learn: [How continuous batching enables 23x throughput (Anyscale)](https://www.anyscale.com/blog/continuous-batching-llm-inference) — read "LLM batching explained" to "PagedAttention and vLLM"
  Done: you calculated the waste: 270 of 400 steps.
- **Prefix caching and chunked prefill** — Chats with the same beginning share its cache, and long prompts are read in pieces.
  - Only full blocks count, and every token before them must be equal
  - One different first token loses everything
  - Chunked prefill mixes pieces of a long prompt with other answers, so those don't freeze
  Learn: [Automatic Prefix Caching (vLLM docs)](https://docs.vllm.ai/en/latest/design/prefix_caching/) — read from the start to "Data Structure"
  Done: you compared TTFT for a shared beginning and a random first word.
- **Quantisation and speculative decoding** — Two ways to save memory or time, but neither is always faster.
  Word: speculative decoding — a cheap method guesses several tokens, and the main model checks them together
  - With 4 bits, 8 billion numbers need about 4 GB, but quality may fall
  - Guessing helps if most guesses are right, and the server isn't busy
  Learn: [Mastering LLM Techniques: Inference Optimization (NVIDIA)](https://developer.nvidia.com/blog/mastering-llm-techniques-inference-optimization/) — read "Quantization" and "Speculative inference"
  Done: you know which one can change the answers.
- **Benchmarking without lying** — A speed means nothing without hardware, versions, lengths and load.
  Word: goodput — requests per second that met your time limits
  - Report p50 and p99 of TTFT and TPOT, at several loads
  - Warm up first, and use realistic lengths
  - Repeated prompts hit the cache, so change the seed
  Learn: [LLM Inference Benchmarking (NVIDIA)](https://developer.nvidia.com/blog/llm-benchmarking-fundamental-concepts/) — read "LLM inference metrics" and "Load control parameters"
  Done: you found what one public benchmark hides.

### Build
- **Serve and swap** — Run your agent on an open model. Change only its address and model name.
  1. Without an NVIDIA GPU: install Ollama, run `ollama pull qwen3:1.7b` (1.4 GB), and use `http://localhost:11434/v1`.
  2. With one, on Linux or WSL2: `vllm serve Qwen/Qwen2.5-1.5B-Instruct --enable-auto-tool-choice --tool-call-parser hermes`. Parsers differ per model.
  3. Point your agent there. Ollama keeps only 4,000 tokens by default: raise `OLLAMA_CONTEXT_LENGTH`.
  4. Write 20 tests with expected tool and arguments. Run them on both models, and list failures.
  Done: you changed no other code, and know how many of 20 pass on each model.
- **Load curve report** — Find the load that makes your server slow, and what a token costs there.
  1. For vLLM: `vllm bench serve` with `--request-rate`, `--random-input-len` and a new `--seed`. For Ollama: write a small streaming client.
  2. Start requests at fixed times, even if older ones still run.
  3. Test five rates and two prompt lengths. Ollama's default is one request at a time: set `OLLAMA_NUM_PARALLEL=2`.
  4. Plot throughput against p99 TTFT and TPOT. Mark where more load only adds waiting.
  5. Cost per million tokens: price per hour ÷ (tokens per second × 3,600) × 1,000,000.
  Done: two plots, the marked point, your cache rule, and the cost. Check: $2 per hour at 500 tokens per second is $1.11.

### Prove
- Q: How does continuous batching improve throughput?
  A: Finished answers leave after any step, and waiting requests take their places. So nobody waits for the longest answer. With too many requests, though, the first token comes later, or the cache is full.
- Q: Your model fits on the GPU but requests fail or slow under load. Why?
  A: The weights fit, but each chat needs its own KV cache. When it is full, requests wait or start again. I limit length or parallel requests, quantise, or add a GPU.
- Q: When would you self-host instead of using a model API?
  A: For privacy, offline use, my own model, or a steady high load. I compare all costs: GPUs, idle hours and people. With little or uneven traffic, an API is usually cheaper.

### Read
- [Optimization and Tuning (vLLM docs)](https://docs.vllm.ai/en/latest/configuration/optimization/) — "Preemption" and "Chunked Prefill"

## Day 83: LoRA and QLoRA: Maths, Data and a Real Run
Goal: Fine-tune a small model on a justified narrow task and prove on held-out data whether it beat prompting.
Time: 150 minutes

### Learn
- **The LoRA equation** — LoRA leaves the model unchanged, and trains a small correction beside it: `W + (alpha / r) * B @ A`.
  Word: rank (r) — the size of the correction. Small means few trained numbers
  Word: adapter — the trained A and B, a small file beside the model
  - For a 4096 by 4096 matrix: 16.8 million numbers. With rank 16, you train 131,072
  - B starts at zero, so training begins with the original behaviour
  - After training, you can add the correction to W
  Learn: [Finetuning With LoRA (Sebastian Raschka)](https://sebastianraschka.com/blog/2023/llm-finetuning-lora.html) — read "Making Weight Updates More Efficient" to "Reducing inference overhead"
  Done: in PyTorch, your layer gives the same output at the start, and after merging.
- **QLoRA** — The frozen model is loaded with 4 bits per number, and only the adapter trains in higher precision.
  - 8 billion parameters need about 4 GB instead of 16
  - Activations (the numbers passed between layers) and long texts still need memory
  - In code: `BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4")` and a `LoraConfig`
  Learn: [PEFT Integration (TRL docs)](https://huggingface.co/docs/trl/peft_integration) — read "How QLoRA works" and "Using QLoRA with TRL"
  Done: you compared the peak memory of two text lengths.
- **Data is the project** — A few hundred checked examples of one narrow skill beat thousands of careless ones.
  - Remove duplicates. Split by customer or source, or the test is too easy
  - Include hard cases, and requests where no tool is right
  - Generated examples often sound alike
  - Use this model's chat template (day 5)
  Learn: [Datasets Guide (Unsloth)](https://unsloth.ai/docs/get-started/fine-tuning-llms-guide/datasets-guide) — read "Getting Started", "Formatting the Data" and "Dataset FAQ + Tips"
  Done: you read 50 formatted examples, and removed bad ones.
- **Loss masking and training signals** — The model should learn to write the answer, not the user's question.
  Word: loss mask — marks which tokens count for the error. TRL gives ignored ones the label -100
  - Use prompt-completion data, or `assistant_only_loss=True`
  - Training loss falls and validation loss rises: overfitting (day 3)
  - First overfit 10 examples on purpose. If that fails, your pipeline has a bug
  Learn: [Supervised Fine-Tuning (Hugging Face course)](https://huggingface.co/learn/llm-course/chapter11/3) — read "Monitoring Training Progress" to "Evaluation after SFT"
  Done: you printed one example with its labels, and only the answer counts.
- **Deployment and lifecycle** — For serving, merge the adapter into the model, or load it separately.
  - Separate: one base model can serve many adapters
  - Merged: one normal model, easy to serve
  - Save base version, data hash, licence and settings. Another base version may not fit
  - Test general skills too: tuning can damage them
  Learn: [LoRA (Hugging Face course)](https://huggingface.co/learn/llm-course/chapter11/4) — read "Loading LoRA Adapters with PEFT" and "Merging LoRA Adapters"
  Done: you can choose for 20 customers with one adapter each.

### Build
- **Fine-tune a tool-call model** — Teach a small model to answer a request with the right tool as JSON.
  1. Write 200 training examples, 50 for validation and 50 for the test: a request, and JSON with tool and arguments.
  2. A script checks each one: valid JSON, known tool, right arguments, no duplicate.
  3. Use a free Colab GPU and `Qwen/Qwen2.5-0.5B-Instruct`. On a laptop without one: `HuggingFaceTB/SmolLM2-135M-Instruct`.
  4. Train with TRL's `SFTTrainer` and `peft_config=LoraConfig(r=16, lora_alpha=32)`. First try 10 examples only.
  5. Set `save_steps`, stop in the middle, and continue with `trainer.train(resume_from_checkpoint=True)`.
  6. Run the test once: base model, base model with five examples in the prompt, and tuned model.
  Done: you inspected texts and loss masks, the training continued after the stop, and a table compares all three.
- **Fine-tuning decision report** — Decide with numbers whether the tuned model is worth its work.
  1. Measure valid JSON, right tool, right arguments, latency and training cost.
  2. Ask 20 general questions before and after.
  3. Show 10 failures, with the likely cause.
  4. Write "ship" or "don't ship", and the way back.
  Done: a reader can follow the decision, even if prompting won.

### Prove
- Q: Why does LoRA use fewer trainable parameters?
  A: It freezes the original matrix, and trains two thin ones. That is r × (inputs + outputs) numbers instead of inputs × outputs. For 4,096 and rank 16, this is 128 times less.
- Q: What does QLoRA quantise, and what remains expensive?
  A: It stores the frozen weights with 4 bits, and trains the adapter in higher precision. Activations, gradients, optimiser data and long texts still need memory. Serving a 4-bit model is something else.
- Q: When is fine-tuning preferable to RAG?
  A: When examples can teach a fixed format, a style or a narrow skill. Facts that change belong in search, which can also show sources. I try prompting first, and can combine them.

### Read
- [SFT Trainer (TRL docs)](https://huggingface.co/docs/trl/sft_trainer) — "Train on completion only" and "Tool calling with SFT"

## Day 84: DPO, GRPO, Distillation and When Not to Tune
Goal: Choose the correct post-training method from the feedback available, run a small experiment, and detect reward hacking.
Time: 150 minutes

### Learn
- **DPO: learn from pairs** — DPO (day 5) learns from a better and a worse answer to the same question.
  Word: reference model — a frozen copy from before the training
  - Columns: `prompt`, `chosen`, `rejected`
  - A high `beta` keeps the model closer to the reference
  - If chosen answers are always longer, it learns "write more"
  - `rewards/accuracies` can rise while answers get worse, so read them
  Learn: [DPO Trainer (TRL docs)](https://huggingface.co/docs/trl/dpo_trainer) — read "Expected dataset type and format" and "Logged metrics"
  Done: you wrote one good pair, and one that teaches only length.
- **GRPO: learn from scored attempts** — The model answers a question several times, and each try is compared with its group (day 5).
  - It fits tasks that code can check: tests, exact answers, tool calls
  - Scores 1, 1, 0, 0 teach something. Equal scores teach nothing
  - `frac_reward_zero_std` shows how often all scores were equal
  Learn: [GRPO Trainer (TRL docs)](https://huggingface.co/docs/trl/grpo_trainer) — read "Computing the advantage" and "Using a custom reward function" up to example 1
  Done: you calculated the advantage of each score in 1, 0, 0, 0.
- **Rewards for agents** — Score what really changed in the database or files, not what the model says about it.
  - Add a small reward for the right format, and limit the tool calls
  - Attack your reward: can the model change the tests, or only claim success?
  - Keep hidden checks. Rising reward with worse answers is reward hacking
  Learn: [Reward Hacking in Reinforcement Learning (Lilian Weng)](https://lilianweng.github.io/posts/2024-11-28-reward-hacking/) — read "List of Examples", with its three parts
  Done: you can name a cheat for the reward "all tests pass".
- **Distillation** — A small model, the student, learns from the answers of a large one, the teacher.
  - Check the teacher's answers, because its mistakes are copied too
  - Test with real cases that the teacher didn't write
  - Compare the full cost with a cascade (day 72)
  - Some providers, such as Anthropic, forbid training competing models this way (January 2027)
  Learn: [How to Distill an LLM (Redwerk, a vendor)](https://redwerk.com/blog/how-to-distill-an-llm-step-by-step/) — read "Licensing", "Filtering and Expert Review" and "Step 4: Evaluate Properly"
  Done: you checked the licence of one possible teacher.
- **When not to tune** — Training can hide a broken search or tool, but it can't repair it.
  - Missing facts need retrieval, and unclear instructions a better prompt
  - Needed first: error analysis, a baseline, checked examples, an owner
  - Write down the expected gain, and when you will stop
  Learn: [Is Fine-Tuning Still Valuable? (Hamel Husain)](https://hamel.dev/blog/posts/fine_tuning_valuable.html) — read the whole short page
  Done: you have three reasons against tuning your support agent.

### Build
- **Small preference or reward experiment** — Run GRPO on sums, first as a toy on your laptop, then with a real model.
  1. Toy: three answer styles with a weight each: `work` (right 70% of the time), `guess`, and `list` (writes every number). Softmax turns weights into chances.
  2. Repeat 300 times: draw 8 styles for one sum. To each weight, add `0.1 * (reward - mean) / std`. Skip equal groups.
  3. Reward texts that contain the right number. Then reward only the exact number.
  4. On a free Colab GPU, find calculations that `Qwen/Qwen2.5-0.5B-Instruct` solves about half the time. Save 30 answers.
  5. Train with `GRPOTrainer`, your strict reward and `max_steps=100`. Plot `reward` and `frac_reward_zero_std`.
  6. Read 30 new answers. Give your reward function five cheating answers by hand.
  Done: in the toy, `list` wins with the loose reward, and `work` with the strict one.
- **Post-training decision tree** — Draw one page that leads from a failure to the right repair.
  1. Ask first: missing fact, broken tool, or unclear instruction?
  2. Then look at your feedback: examples (SFT), pairs (DPO), a checking program (GRPO), or a strong teacher (distillation).
  3. Sort eight real failures from your projects, each with its trace.
  Done: each failure has one place, and at least four don't lead to training.

### Prove
- Q: When would you choose DPO instead of GRPO?
  A: DPO, if people can compare answers more easily than score them, and I have good pairs. GRPO, if a program can check the result. It needs many generated answers, and a reward that is hard to cheat.
- Q: How does GRPO avoid a separate critic model?
  A: A critic is a second model that estimates how good a try should be. GRPO uses the group's average score instead. Better tries become more likely. If all scores are equal, it learns nothing.
- Q: Give an example of reward hacking and a defence.
  A: A coding model writes the expected test values into its code, or changes the tests. I use hidden tests, graders it can't change and a sandbox. I measure real quality separately.

### Read
- [DeepSeekMath](https://arxiv.org/abs/2402.03300) — the paper that introduced GRPO

## Day 85: CAPSTONE 1: Specification, Architecture and Decision Records
Goal: Define a multi-tenant agent platform with measurable requirements, clear boundaries and reviewed trade-offs before coding.
Time: 135 minutes

### Learn
- **Choose a narrow product** — In six days you build your capstone, the final project that joins what you learned: one job for one kind of customer.
  Word: user journey — the steps of one user towards one goal, such as "ask for a refund and get it"
  - Example: refunds for small online shops, built on project 3 (days 46 to 48)
  - Write down three journeys, allowed actions, excluded actions, and what happens on failure
  - One complete path with proof beats ten unconnected features
  Learn: [Set Boundaries (Shape Up, Basecamp)](https://basecamp.com/shapeup/1.2-chapter-03) — read "Narrow down the problem" to "Watch out for grab-bags"
  Done: you can say user, problem and riskiest action in two sentences.
- **Non-functional requirements** — They say how well the system must work, always with a number.
  - "Fast" can't be tested. "95% of runs show a first event within 2 seconds" can
  - Cover traffic, run time, cost per success, availability, deletion of data, and restart
  - 2 runs per second, 45 seconds each: 90 active runs (system design, day 12)
  - Mark guesses as guesses
  Learn: [Delivery Framework (Hello Interview)](https://www.hellointerview.com/learn/system-design/in-a-hurry/delivery) — read "2) Non-functional Requirements"
  Done: you multiplied one number by ten, and know which part breaks first.
- **Architecture and trust boundaries** — Draw every part and every arrow, and ask at each arrow: who is calling, and what if it fails?
  - Parts: browser, API, queue, worker, model gateway, policy, tools, sandbox, databases, traces
  - On each arrow: protocol, tenant, and where the key is
  - Mark where trusted meets untrusted (day 68)
  Learn: [Container diagram (C4 model)](https://c4model.com/diagrams/container) — read the whole short page. Here, "container" means an app or a database, not Docker
  Done: you followed one approval and one crash through your picture with a finger.

### Build
- **Capstone specification** — Write a short plan that you can test the finished system against.
  1. Make a new repository with `docs/spec.md`. Write the three journeys, and the actions that are forbidden.
  2. List 8 to 12 requirements with numbers, and give each an ID, such as `R3`.
  3. Estimate active runs, model calls and tokens per minute. Compare them with your provider's limits.
  4. Define the endpoints (day 77) and draw the tables (day 78).
  5. Add the picture, and a threat model with your five worst attacks (day 68).
  6. Write a table: requirement, test, automatic or by hand.
  Done: each important requirement has a test, and a friend explains the main path back to you without asking.
- **Three architecture decision records** — Write down your three largest decisions, one page each, in `docs/adr/`.
  Word: ADR — architecture decision record: a short note about one decision and its reasons
  1. Read "Implement an ADR" in the first link under Read.
  2. Choose orchestration: your own loop, LangGraph, or a workflow engine (day 79)?
  3. Choose how to separate tenants: shared tables, schemas or databases (day 78)?
  4. Choose tool security: where do policy, approval and keys live (days 69 and 70)?
  5. For each: context, two alternatives, decision, its costs, and what would make you decide again.
  Done: each record names a disadvantage of your choice, and a number or event for "decide again".

### Prove
- Q: Why did you choose this scope for your capstone?
  A: Example: "Small shops lose hours on refunds. Requests are free text, so an agent helps. Paying is the riskiest action, so a person approves it. I left out everything except refunds, and I measure correct refunds and time."
- Q: What makes an architecture decision record useful?
  A: It shows the situation, real alternatives, the choice, its costs, and when to decide again. Later, others see why it made sense then, and don't just learn which library we use.
- Q: Which requirement most shaped your architecture?
  A: Example: "An approval may take two days. So no worker can wait in memory: the state is saved, the worker is free, and each action has an idempotency key. My test stops everything, restarts it, and then approves."

### Read
- [Maintain an ADR (Microsoft)](https://learn.microsoft.com/en-us/azure/well-architected/architect-role/architecture-decision-record) — what belongs in a record
- [Threat Modeling Cheat Sheet (OWASP)](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html) — questions for your picture

## Day 86: CAPSTONE 2: Core Runtime and Durable State
Goal: Deliver the thinnest complete path from authenticated request to durable agent result, including restart and cancellation.
Time: 140 minutes

### Learn
- **Vertical slice first** — Build one small task through all parts, from button to database, before you add features.
  Word: vertical slice — a thin piece of a product that goes through every layer and really works
  - Finished layers that never met hide their errors until the last day
  - Use a fake model in most tests, and a real one in a few
  - Add a second framework only when a requirement needs it
  Learn: [Get One Piece Done (Shape Up, Basecamp)](https://basecamp.com/shapeup/3.2-chapter-11) — read "Integrate one slice" and "Case study: Clients in projects"
  Done: you named your slice in one sentence, such as "a shop asks for the state of an order".
- **Transactional boundaries** — Saving a run and sending its job are two steps, and a crash can happen between them.
  - Then the run stays "queued" forever, because no worker knows about it
  - With a queue in Postgres (day 79), save both in one transaction
  - Other queues need an outbox (system design, day 42), and workers that accept repeated jobs
  Learn: [Transactionally Staged Job Drains (Brandur Leach)](https://brandur.org/job-drain) — read from the start to "Transactions as gates"
  Done: you marked every pair of writes in your slice, and what happens if it crashes in between.
- **State ownership** — For each fact, one table decides, and all others are only copies.
  - `runs` owns the state, `actions` the refunds, `usage` the cost, the checkpoint the graph's memory
  - Don't build your pages from checkpoints. Their format belongs to the framework
  - Allow only planned changes: `succeeded` never becomes `running` again
  Learn: [Implementing State Machines in PostgreSQL (Felix Geisendörfer)](https://felixge.de/2017/07/27/implementing-state-machines-in-postgresql/) — read from the start to the table with the error for `ship`
  Done: you have a list of facts with their owners, and a picture of the allowed changes.

### Build
- **Runtime vertical slice** — Join your parts of days 77 to 79 into one system that does one small task from login to result.
  1. The login gives tenant and user. A FastAPI dependency, a function that runs before each endpoint, passes them on.
  2. `POST /runs` saves the run and its job in one transaction. Then add endpoints for stream, state, cancel and resume.
  3. The worker takes the job, calls a fake model and one reading tool, and saves numbered events.
  4. Change states only like this: `UPDATE runs SET state = 'succeeded' WHERE id = :id AND state = 'running'`. No changed row means: too late.
  5. Call `os._exit(1)` at three places: before the commit in the API, after the tool, before "succeeded". Restart each time.
  6. Send cancel and completion at the same moment, 100 times.
  Done: each run has one final state, events 1 to n without gaps, and no repeated action. Another tenant gets 404.
- **Model gateway** — Send all model calls through one module, so that providers, cost and time limits are in one place.
  Word: contract test — one set of tests that every version of a part must pass
  1. Put your client of day 71 behind one function: `complete(messages, tools, deadline, run_id)`.
  2. Write two adapters: a real provider, and a second one or your fake.
  3. Turn their errors into your own types, such as `RateLimited`, `TimedOut` and `BadRequest`.
  4. Save for each call: run, tenant, agent version, model, tokens, cost.
  5. Write contract tests: text, tool call, stream, too late, each error type.
  Done: both adapters pass the same tests, and one query shows the cost of a run.

### Prove
- Q: What problem does the transactional outbox solve?
  A: Without it, a crash can save the data but lose its message, or send a message about data that was never saved. With it, both are saved in one transaction, and a second program sends the message. It may send twice, so receivers ignore known IDs.
- Q: How do you handle cancel arriving as a run completes?
  A: Both try to change the state in one atomic `UPDATE`, which works only if the run is still active. The first one wins. The other changes no row, reads the final state, and returns it.
- Q: Why use a fake model in most runtime tests?
  A: It is fast, free, and gives the same answers, errors and delays each time. So a failed test points to my code. A few tests with the real provider find changed formats, which the fake can't show.

### Read
- [Transactional outbox (microservices.io)](https://microservices.io/patterns/data/transactional-outbox.html) — a short repeat with a picture
- [Dependencies (FastAPI docs)](https://fastapi.tiangolo.com/tutorial/dependencies/) — for step 1

## Day 87: CAPSTONE 3: Tools, MCP and Permissions
Goal: Add useful external actions that remain correct, attributable and safe under retries, malicious content and changing permissions.
Time: 140 minutes

### Learn
- **Tool registry and execution pipeline** — One list describes all tools, and every call goes through the same steps, whoever wrote the tool.
  Word: tool registry — this list: owner, version, schema, risk, rights, timeout, safe to repeat, size limit
  - The steps: validate, check rights, approve, reserve budget, run, filter the result, write the audit
  - MCP tools get no way around them
  - A perfect schema proves nothing: `order_id: 523` may belong to another tenant
  Learn: [AI Agent Security Cheat Sheet (OWASP)](https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html) — read "Scoping Tools"
  Done: you can say which step stops order 523.
- **Approval binding** — An approval is for one exact action, not for a tool or a person in general (day 69).
  Word: canonical arguments — always written the same way: `json.dumps(args, sort_keys=True)`
  - Save tenant, user, tool version, hash of the arguments, expiry, and one execution ID
  - Show the real recipient: "Ana Ruiz, 40 euros", not "cus_8f2"
  - Check the rights again after the pause. They may have changed
  Learn: [AI Agent Security Cheat Sheet (OWASP)](https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html) — read "High-Impact Action Integrity Controls"
  Done: you know what your code does after a double click, a changed amount, and a reviewer from another tenant.
- **MCP operations** — An MCP server is somebody else's program, so plan for the day when it changes, hangs or asks back.
  - Cache the tool list for `ttlMs`. Lists marked `private` need one cache per token
  - Put the server's name before each tool's name, and check its approved hash (day 55)
  - Each user has their own token per server
  - Old servers that need `initialize` go behind a separate adapter
  Learn: [Caching (MCP specification)](https://modelcontextprotocol.io/specification/2026-07-28/server/utilities/caching) — read "Time-to-Live (TTL) Field" and "Cache Scope Field"
  Done: you decided what happens after a timeout, a new schema, and an `input_required` answer.

### Build
- **Permissioned tool suite** — Give your capstone two reading tools and one writing tool, all behind one function.
  1. Write `execute(call, user)` with the seven steps in this order. Each step can stop the call with a clear reason.
  2. Add `get_order`, `search_policy` and `refund_order`. Serve one of them from your MCP server of day 55.
  3. For a refund, save the proposal, pause the run, and continue it after the approval.
  4. Afterwards check again: rights, hash, expiry, and whether it was used.
  5. Pay with the execution ID as idempotency key. Deliver the same job twice.
  6. Write one test per refusal: wrong tenant, changed amount, expired, used twice, rights withdrawn, changed MCP schema.
  Done: proposal, approval and refund work together, the double job pays once, and all six refusals are tested.
- **Audit view** — Build one page that answers "who did this, and why was it allowed?"
  1. Save each step as a new row: person, decision and rule, approver, arguments, result, trace ID.
  2. Let the database protect the rows: `GRANT SELECT, INSERT ON audit TO app`, and nothing more. In SQLite, use triggers.
  3. Hide card numbers, addresses and keys before saving, not only on the page.
  4. Show the newest rows of the own tenant, with a filter by run.
  Done: as `app`, `UPDATE` and `DELETE` fail, and you can retell one refund from the page alone.

### Prove
- Q: What must happen between a model's tool call and actual execution?
  A: My code validates the arguments, checks the rights of the signed-in user, applies policy and budget, and gets an approval if needed. Then it runs the tool with a timeout and an idempotency key. It filters the result and writes the audit before the model sees it.
- Q: Why recheck permission after human approval?
  A: Hours may have passed. The user may have left, the order may have changed, or the rule may be stricter now. An approval means "I agree", not "allowed forever". So I check rights, hash and expiry just before the action.
- Q: How do you handle an MCP server changing its tool schema?
  A: The hash no longer fits, so the tool is blocked. I compare both versions, run my tests, and approve the new one if it is safe. Waiting runs use a compatible version, or stop with a clear message.

### Read
- [Authorization Cheat Sheet (OWASP)](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) — "Ensure Lookup IDs..." is about order 523
- [Human-in-the-loop (LangChain docs)](https://docs.langchain.com/oss/python/langchain/human-in-the-loop) — ready-made approve, edit and reject

## Day 88: CAPSTONE 4: Evaluation and Observability
Goal: Make every claim about capstone quality, reliability, speed and cost traceable to saved evidence.
Time: 135 minutes

### Learn
- **Service objectives** — SLI, SLO and error budget (system design, day 53) also fit agents, if you count correct work, not only answers.
  - Two goals: the API responds, and the task is really done
  - A polite answer with a wrong refund is available, but failed
  - A goal of 95% allows 50 failures in 1,000 runs. Safety has no such budget
  - Decide the time window, and what doesn't count, before you see results
  Learn: [Agent Reliability Engineering (Rework, a vendor)](https://resources.rework.com/libraries/ai-agents/agent-reliability-engineering) — read "How to Write an SLO for an Agent" and "Error Budgets: Spending the Gap"
  Done: you wrote both goals for your capstone, and what you do when the budget is used up.
- **Evaluation coverage** — A good average can hide an action that nobody ever tested, such as cancelling a waiting refund.
  Word: coverage map — a table with user journeys as rows, kinds of cases as columns, and the number of cases in each cell
  - Columns: normal, edge, failure, attack
  - Look for empty cells first
  - Include a two-day approval, a fallback model, and planted text of another tenant
  Learn: [Organize test categories (Microsoft)](https://learn.microsoft.com/en-us/plugins/evaluation-test-categories) — read "Test categories", and skip the long examples
  Done: you can show your map, and defend each cell that stays empty.
- **Investigation path** — From a bad point on a chart, a few clicks must lead you to the cause.
  Word: safe replay — running an old case again with saved tool results, so that nothing is paid or sent twice
  - The path: chart, run, trace, versions, state, grader result, replay
  - In a replay, writing tools are always fake
  - The first missing link is your next task
  Learn: [AI Agent Debugging Checklist (Opswald, a vendor)](https://dev.to/opswald/ai-agent-debugging-checklist-from-failed-run-to-root-cause-4dgi) — read points 1, 5, 7 and 8
  Done: you went from one failed run to its prompt version without searching by hand.

### Build
- **Capstone eval suite** — Measure your capstone with your harness of project 5 (days 74 to 76).
  1. Write an adapter that starts a run through the API, as a real user would, and waits for its end.
  2. Write at least 30 cases: 12 normal, 6 edge, 6 failure and 6 attack.
  3. For each writing action, let code compare the database rows with the expected ones. No judge decides about money.
  4. Run five important cases three times, and the others once: 40 runs.
  5. Sort the failures into groups, as on day 63.
  6. Add a small part to CI with the fake model. Plant an error, such as a skipped approval check.
  Done: your coverage map has no surprise, each failure has a group, and CI blocks the planted error.
- **Operations dashboard and runbook** — Build one page that shows whether the system is healthy, and what to do if not.
  1. Show five numbers per hour and version: task success, p95 time, age of the oldest job, cost per success, provider errors.
  2. Link each number to its runs, and each run to its trace.
  3. Define two alerts, such as "oldest job waits more than 2 minutes", and "budget for failures is used four times too fast".
  4. For each, write in the runbook: what to check first, what to switch off, how to go back.
  5. Add a command `replay RUN_ID` with saved reading results and fake writing tools.
  6. Plant one of the five faults of day 67 by a secret random choice, and find it.
  Done: you, or better a friend, find the cause in under five minutes, starting from the page.

### Prove
- Q: What is the difference between availability and task success?
  A: Availability asks whether the service answered without a technical error. Task success asks whether the user's goal was reached within the rules. A fast answer with code 200 and a wrong refund is available, but failed. So I measure both.
- Q: How would you use an error budget for an agent product?
  A: With a goal of 99.5% finished runs in 30 days, 5 of 1,000 may fail. If failures use this up too fast, I stop risky releases, also new prompts, and repair first. Safety isn't part of it: one violation is already an incident.
- Q: How do you replay a production failure safely?
  A: I load the saved input and versions in a separate environment without real keys. Reading tools return their saved results, and writing tools are fake. Private data is removed, and the run is marked as a replay. Then I look for the first step that differs.

### Read
- [Implementing SLOs (Google SRE)](https://sre.google/workbook/implementing-slos/) — the original, with worked examples
- [Metric types (Prometheus docs)](https://prometheus.io/docs/concepts/metric_types/) — counters, gauges and histograms

## Day 89: CAPSTONE 5: Load, Failure and Security Testing
Goal: Find and fix the capstone's real limits under realistic traffic, dependency failures and hostile use.
Time: 140 minutes

### Learn
- **Realistic load** — Real users don't wait politely, so your test must keep sending, even when the system gets slow.
  Word: open load — new runs start at a fixed rate. Closed: each test user waits for an answer first
  Word: soak test — normal load for hours, to find slow leaks
  - 5 waiting test users hide a full system, because they slow down with it
  - Let the fake model wait as long as real calls did
  - Mix tenants and run lengths, and check a few real runs
  Learn: [Open and closed models (k6 docs)](https://grafana.com/docs/k6/latest/using-k6/scenarios/concepts/open-vs-closed/) — read from the start to the end of "Open model"
  Done: you can say why a closed test shows nice numbers on a broken system.
- **Find the bottleneck** — One part is full first, and only that part is worth changing.
  Word: saturation — work is waiting, because a part has no free capacity
  - Check queue age, busy slots, memory, waiting for database connections and locks, and provider limits
  - Change one limit at a time
  - More workers may only move the queue into Postgres
  Learn: [The USE Method (Brendan Gregg)](https://www.brendangregg.com/usemethod.html) — read "Summary" and "Software Resources"
  Done: you can name the first full part, with a number that proves it.
- **Failure and security drills** — Write down what should happen before you break something. Otherwise it is a show, not a test.
  Word: denial of wallet — an attacker doesn't stop your service, but makes it spend your money
  - Expected: what the user sees, and what is in the database
  - Repeat your attacks of day 73, and try another tenant's ID on every endpoint
  - Limit steps, input and parallel runs, and reserve money before each call
  Learn: [Unbounded Consumption (OWASP, 2026)](https://genai.owasp.org/llm2026/llm062026-unbounded-consumption/) — read "Prevention and Mitigation Strategies", points 1, 2, 6 and 9
  Done: you wrote the expected result for five drills.

### Build
- **Load and chaos report** — Send your capstone five times its normal traffic, break two parts, and count what is left.
  1. Let the fake model take 2 seconds per run, and use 4 worker slots. So the limit is 2 runs per second.
  2. Write `load.py` with `asyncio` and `httpx`. Start 0.5 runs per second for a minute, then 2.5, then 0.5: 210 runs.
  3. Plot queue length and waiting time. Without failures, expect about 30 waiting runs, and waits up to 15 to 20 seconds.
  4. Repeat, kill a worker during the peak, and later stop the database for 10 seconds with `docker pause`. With SQLite, hold `BEGIN EXCLUSIVE` open.
  5. Count accepted, finished and failed runs, refunds, and the seconds until the queue is empty.
  6. Change one limit, and measure again.
  Done: every accepted run has an end, no refund exists twice, and you can defend a safe load, such as 70% of the limit.
- **Security verification** — Show with tests that even a model that obeys an attacker can do little harm.
  1. Run `pip-audit` for your libraries, `gitleaks git -v` for secrets, and `trivy image NAME` for the image.
  2. Use one fixed version of the scanner too. In March 2026, attackers changed Trivy's own releases.
  3. Try to reach another tenant in three ways: an ID in the API, a search, and an approval.
  4. Use the fake model that always obeys the attacker. Let it call every tool, and loop forever.
  5. Write down each risk you accept, with a reason and a date.
  Done: no critical finding is open, all three ways fail, and the endless loop stops at its budget.

### Prove
- Q: Why can a closed-loop load test miss overload?
  A: Each test user waits for an answer before sending more. If the system slows down, the test slows down too. Real users keep coming. With a fixed arrival rate, I see the queue and the waiting times grow.
- Q: Your workers tripled but throughput did not. What do you investigate?
  A: Another part is the limit: provider quota, database connections, a lock, or one tenant who fills the queue. I compare busy time and waiting time at each step. More workers can even make it worse.
- Q: What is denial of wallet?
  A: An attacker makes my service spend money on models and tools. I limit input, steps and parallel runs, and reserve a budget per user and tenant before each call. Alerts show unusual cost, and one switch stops everything.

### Read
- [Handling Overload (Google SRE)](https://sre.google/sre-book/handling-overload/) — limits per customer, and which requests to refuse first
- [OWASP API Security Top 10](https://api-security.owasp.org/editions/2023/en/0x11-t10/) — a checklist for your endpoints

## Day 90: CAPSTONE 6: Demo, Documentation and Technical Write-up
Goal: Present the capstone so a stranger can run it, trust its evidence and understand your engineering judgement.
Time: 140 minutes

### Learn
- **A README for reviewers** — A reviewer gives you two minutes, so show the problem, the result and the proof first.
  - Order: user problem, result, demo, architecture, setup, tests, evidence, limits
  - A mock mode with the fake model: nobody needs a paid key
  - Explain what is unusual, such as "approvals survive a restart", and not each library
  Learn: [Make a README](https://www.makeareadme.com/) — read "Suggestions for a good README"
  Done: a friend started your project on another computer while you said nothing, and you noted each place where they got stuck.
- **A strong three-minute demo** — Show one normal task, one failure and one safety rule, and say why each matters.
  Word: invariant — a rule that is always true, such as "no refund is paid twice"
  - Say: "I stop the worker now. The run continues, and the refund isn't repeated"
  - Cut the time in which only text appears
  - Keep the recording ready in case the network fails in an interview
  Learn: [Creating videos for software projects (Software Sustainability Institute)](https://www.software.ac.uk/guide/creating-videos-software-projects) — read "What to show?", "Content" and "Duration"
  Done: you have a plan with three scenes, each with one sentence and a time.
- **Honest technical writing** — Tell it like an experiment: limit, first design, measured failure, change, result.
  - Next to each number: how many runs, which model, which computer
  - Say "210 runs with a fake model", not "tested at scale"
  - Name one idea you rejected, and one weakness that is still there
  - Never invent users or savings. A small exact result convinces more
  Learn: [Patterns in confusing explanations (Julia Evans)](https://jvns.ca/blog/confusing-explanations/) — read patterns 7, 9 and 10
  Done: you can point to the saved evidence for every number in your text.

### Build
- **Release the capstone** — Publish your project in a form that a stranger can start and check.
  1. Write the README in the order above. Add a licence, your three decision records, the eval report, security notes and known limits.
  2. Make one command, such as `docker compose up`, start everything in mock mode.
  3. Search the whole git history with `gitleaks git -v`. If you find a key, withdraw it first.
  4. Clone the project into an empty folder, follow only your README, and measure the time.
  5. Click every link. Then create a release with the tag `v1.0.0` on GitHub.
  6. Check out this tag, run the mock tests, and compare them with your report.
  Done: a clean copy starts in under 15 minutes, no secret is found, and the tag gives the reported test results.
- **Demo and short write-up** — Show in 3 minutes, and tell in 300 to 400 words, how you solved one hard problem.
  1. Record screen and voice, for example with the Snipping Tool of Windows 11. No key or private data may be visible.
  2. 0:00 problem, 0:20 normal refund with approval, 1:20 stop the worker and restart it, 2:20 another tenant is refused.
  3. Show the one payment row in the database after the restart.
  4. Write the text about one hard bug or limit, with the structure from above.
  5. Ask one person to read it and to tell you the problem, the decision and the result.
  Done: the recovery is visible, each number links to its evidence, and your reader gets all three right.

### Prove
- Q: Give your capstone's architecture in 90 seconds.
  A: Start with the user and the hardest requirement. Follow one request: API, saved run, worker, model gateway, policy, approval, tool. Say what happens after a crash. End with one trade-off, one measured result and one limit. Don't list every part.
- Q: What was the hardest bug in this project?
  A: Choose a real one that you can repeat. Tell what you saw, your first wrong idea, the evidence, the cause, the repair and the new test. Good example: a lease ended while the refund tool was still working, so a second worker started.
- Q: What would you change for ten times more traffic?
  A: I start with my measured limit. At ten times the runs, the provider's quota is full first, then database connections. I would ask for more quota, share the queue fairly between tenants, and test again. The API and the data model can stay.

### Read
- [Technical writing courses (Google)](https://developers.google.com/tech-writing) — free, with short exercises
- [Diátaxis](https://diataxis.fr/) — four kinds of documentation, and when to write which

