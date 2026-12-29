# Phase: Operating Real Systems
Outcome: You can explain how a design is deployed, observed, secured, kept alive across regions and paid for, and you can write clean object-oriented and thread-safe code in a design round.

## Day 51: Containers and Kubernetes
Goal: Explain exactly what happens between `kubectl apply` and a user request reaching your container, and what breaks along the way.
Time: 75

### Learn
- **What a container really is** — A normal Linux process with restricted views: namespaces hide other processes, networks and mounts; cgroups cap CPU and memory. Images are stacked read-only layers. It shares the host kernel, so it starts in well under a second but isolates less than a virtual machine. Say this trade-off when asked about running untrusted code.
- **Control loop, not commands** — You store desired state in etcd through the API server. Controllers keep comparing desired with actual and fix the gap; the scheduler picks a node; the kubelet starts containers. Trace Deployment to ReplicaSet to Pod. Common mistake: thinking `kubectl` starts containers, or that running pods die when the control plane is down (they keep running).
- **Requests, limits and evictions** — The scheduler places pods by requests, not real usage. Going over the CPU limit throttles you, which looks like mystery latency; going over the memory limit kills the container (OOMKilled). Explore the QoS classes Guaranteed, Burstable and BestEffort, and which is evicted first when a node runs out of memory.
- **Probes and graceful shutdown** — Readiness failing removes the pod from traffic; liveness failing restarts it; startup protects slow boots. A liveness probe that checks the database restarts every pod during a database blip and turns it into an outage. On shutdown: SIGTERM, stop taking work, drain in-flight requests, exit before the grace period (30 s default) ends.
- **Services, Ingress and autoscaling** — A Service gives a stable virtual IP over changing pods; Ingress or Gateway does L7 routing. The Horizontal Pod Autoscaler computes replicas = current × (metric / target). CPU is a poor signal for I/O-bound or queue workers, so scale those on queue lag. Scaling takes minutes when new nodes are needed, so keep headroom for spikes.
### Build
- **Break a deployment five ways** — On kind or minikube run a small API with 3 replicas, probes, requests/limits and an HPA. Install metrics-server first, or the HPA has no numbers (`minikube addons enable metrics-server`; on kind add its `--kubelet-insecure-tls` flag). Then cause and diagnose: a wrong image tag, an OOM kill, a failing readiness probe, CPU throttling under load, and dropped requests during a rollout. Fix the last one with SIGTERM handling and a short preStop delay. Record symptom, command used and fix for each.
### Prove
- Q: Your p99 latency is bad but CPU usage averages 40%. How can CPU limits be the cause?
  A: Limits are enforced per short period, 100 ms by default. A multi-threaded process can burn its quota in the first few milliseconds, then sleeps until the next period. Averages hide it; check the throttled-periods metric, then raise or remove the CPU limit.
- Q: Why should a liveness probe not check downstream dependencies?
  A: Liveness answers "would a restart fix this process?". A restart cannot fix a database outage, so every replica restarts together, loses warm caches and connections, and extends the incident. Put dependency checks in readiness, carefully, or use circuit breakers.
- Q: Would you run your primary database on Kubernetes?
  A: Possible with StatefulSets, persistent volumes and a mature operator that handles failover and backup. But you own that complexity. With a small team I would use a managed database and keep Kubernetes for stateless services, unless portability or cost demands otherwise.
### Read
- [Kubernetes: Cluster architecture](https://kubernetes.io/docs/concepts/architecture/) — official map of every component
- [Kubernetes: Resource management for pods](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/) — requests and limits precisely
- [Kubernetes: Liveness, readiness and startup probes](https://kubernetes.io/docs/concepts/configuration/liveness-readiness-startup-probes/) — short and essential

## Day 52: Safe Deployments and Expand-Contract Migrations
Goal: Ship a breaking schema change to a live table with zero downtime and a rollback plan at every step.
Time: 70

### Learn
- **Rolling, blue-green and canary** — Rolling replaces instances in batches, so old and new versions run together. Blue-green keeps two full environments and flips traffic: fast rollback, double capacity. Canary sends perhaps 1% then 10% then 50%, comparing errors and latency against the old version. Say the trade-off: canary limits blast radius but needs enough traffic for a trustworthy comparison.
- **Separate deploy from release** — A feature flag lets code ship dark, then turn on per user, tenant or percentage, and off in seconds without a redeploy. Hash the user ID so the same person always sees the same side. The cost is combinations nobody tests; give each flag an owner and removal date, and decide the default if the flag service is down.
- **Expand, migrate, contract** — During any rollout both code versions hit one schema, so never rename in place. Order: add the new nullable column; write both; backfill old rows; compare; switch reads; stop old writes; drop the old column in a later release. Every step up to the read switch can be rolled back alone. Once old writes stop, the old column goes stale, so wait until you are sure; after the drop, only a restore brings it back.
- **Locks and backfills that hurt** — In Postgres an `ALTER TABLE` waiting for its lock also queues every query behind it: set `lock_timeout` and retry. Create indexes with `CONCURRENTLY`. Backfill in small primary-key batches with pauses, watching replica lag. One giant `UPDATE` bloats the table, holds row locks and floods replication.
- **Rollback limits** — Code rolls back; data does not. If the new version wrote a format the old one cannot read, rollback breaks. Ship tolerant readers first, writers second. The same rule covers queue messages and API payloads: add optional fields, never change a field's meaning, and keep old consumers working until all have moved.
### Build
- **Rename a column under live traffic** — In Postgres, load 1M rows, and run a script doing constant reads and writes. Rename `name` to `full_name` using expand-contract: dual write, batched backfill, verification query, read switch, drop. Prove zero failed requests in the script log, and practise rolling back after each step before old writes stop. Then try the naive rename and record the errors.
### Prove
- Q: A canary looks healthy at 1% but the full rollout fails. Why?
  A: Some failures depend on scale or audience: connection pools, cache hit rate, lock contention, or a tenant not in the 1%. Increase in stages with soak time, choose representative traffic, and watch saturation metrics as well as error rate.
- Q: How do you keep old and new columns consistent while dual writing?
  A: Write both in the same transaction, or use a trigger so no code path is missed. Backfill only rows not yet migrated, so it cannot overwrite newer data. Then compare the columns with a query and switch reads only at zero mismatches.
- Q: What should automatically stop a rollout?
  A: Compare the canary with a same-size group on the old version: error rate, p99 latency, saturation and one business metric such as successful checkouts. If a threshold is crossed for a set window, shift traffic back automatically, without waiting for a person.
### Read
- [Martin Fowler: Parallel Change](https://martinfowler.com/bliki/ParallelChange.html) — expand, migrate, contract in one page
- [Stripe: Online migrations at scale](https://stripe.com/blog/online-migrations) — four-step dual-write migration of real data
- [Google SRE Workbook: Canarying Releases](https://sre.google/workbook/canarying-releases/) — how to evaluate a canary

## Day 53: Observability, SLOs and Error Budgets
Goal: Define SLOs for a service, instrument it, and write an alert that pages only when users are being hurt.
Time: 75

### Learn
- **Metrics, logs and traces** — Metrics are cheap numbers over time that tell you something is wrong. Traces follow one request across services and show where. Logs hold the detail that says why. Put a trace ID in every log line so you can jump between them. Head sampling is cheap but misses rare errors; tail sampling keeps slow and failed traces but must buffer.
- **Cardinality, the cost trap** — Each unique label combination is a separate stored time series. Adding `user_id` to a request metric with a million users creates a million series and can take down Prometheus. Keep labels bounded: route template, method, status class, region. Put high-cardinality values in logs or traces. This is the most common production metrics mistake.
- **SLI, SLO and error budget** — An SLI is a measured ratio: good events over valid events. The SLO is the target, such as 99.9% over 30 days, which allows about 43 minutes of full outage. The remainder is a budget: when it is spent, slow feature releases and fix reliability. An SLA adds contractual penalties and is set looser.
- **Burn-rate alerting** — Alert on how fast the budget is being used, not on CPU. A burn rate of 14.4 for one hour uses 2% of a 30-day budget, so it should page; a slow burn over days should open a ticket. Use a long window for confidence plus a short window so the alert clears quickly.
- **Four signals and histograms** — For every service chart latency, traffic, errors and saturation, separating the latency of failures from successes. You cannot average p99 values across servers; store histogram buckets, add them together, then compute the percentile. Choose bucket edges near your SLO threshold, or the answer will be a rough guess.
### Build
- **Instrument a service and burn its budget** — Add OpenTelemetry traces and Prometheus histograms to two small services calling each other. Set an SLO that 99% of requests succeed within 300 ms, build a four-signal dashboard and a multi-window burn-rate alert (for this lab, shrink the windows to about 5 minutes and 1 minute). Inject 20% errors (burn rate 20, above 14.4), then make 20% of requests slow, and confirm the right alert fires. Find the cause using only the trace and linked logs.
### Prove
- Q: Why not promise 100% availability?
  A: Each extra nine costs far more, while users cannot notice beyond their own network and device failures. A 100% target also leaves zero budget for any change. Choose the level where users stay satisfied and spend the rest on shipping.
- Q: Your dependency offers 99.9%. Can you offer 99.99%?
  A: Not if every request needs it synchronously, since your availability cannot exceed it. You need a way to survive its failure: cached or stale data, a queue for later work, a second provider, or degrading that feature.
- Q: Why is alerting on CPU above 80% usually wrong?
  A: It is a cause, not a symptom: users may be fine at 90% and suffering at 30% because of a lock. Page on user-visible error and latency budget burn. Keep CPU on dashboards for diagnosis and in capacity-planning tickets.
### Read
- [Google SRE Book: Service Level Objectives](https://sre.google/sre-book/service-level-objectives/) — the original explanation
- [Google SRE Workbook: Alerting on SLOs](https://sre.google/workbook/alerting-on-slos/) — burn-rate maths step by step
- [OpenTelemetry: Observability primer](https://opentelemetry.io/docs/concepts/observability-primer/) — vocabulary and trace structure

## Day 54: Security: OAuth2, OIDC, JWT, RBAC and Encryption
Goal: Design login, service-to-service trust and permissions for a multi-tenant product, and name the attack each choice prevents.
Time: 85

### Learn
- **OAuth2 code flow with PKCE** — OAuth2 grants an app limited access without sharing a password. The browser is redirected, returns with a one-time code, and the app swaps it for tokens. PKCE sends a hashed secret first and reveals it at the swap, so a stolen code is useless. `state` blocks cross-site request forgery. OIDC adds an ID token saying who logged in.
- **JWT versus server sessions** — A JWT is signed, not encrypted: anyone can read it. Any service can verify it without a lookup, but you cannot easily revoke it. Use short access tokens (perhaps 5-15 minutes) and rotating refresh tokens stored server-side; reuse of an old one signals theft. Check signature, `iss`, `aud`, `exp` and fix the allowed algorithm.
- **RBAC, ABAC and relationships** — RBAC maps users to roles to permissions: simple, until you need "edit only this document", when roles multiply. ABAC evaluates attributes such as department. Relationship-based access (Google Zanzibar) stores tuples like doc:1#viewer@user:7 and walks the graph. Biggest real-world hole: checking that a user is logged in but not that the object is theirs.
- **Passwords, encryption and keys** — Hash passwords with slow, salted Argon2id or bcrypt, never SHA-256. Use TLS in transit and mutual TLS between services. At rest use envelope encryption: a data key encrypts data and a key service encrypts the data key, so rotating the master key does not rewrite the data. Disk encryption does not stop a SQL injection.
- **Tenant isolation and web attacks** — Options from cheap to strong: shared tables with `tenant_id` plus row-level security, schema per tenant, database per tenant. For the web know SQL injection (parameterised queries), XSS (escape output, content security policy), CSRF (SameSite cookies, tokens) and SSRF (block internal addresses when the server fetches user URLs).
### Build
- **Attack your own API** — In a local FastAPI app add login, short JWTs, rotating refresh tokens with reuse detection, roles and Postgres row-level security by tenant. Connect as a role that is neither superuser nor table owner, because those bypass it. Write tests that try to: read another tenant's row by guessing its ID, use an expired token, use a token with the wrong audience, and replay a used refresh token. All must fail.
### Prove
- Q: A user is fired. How do you cut access immediately when using JWTs?
  A: Revoke their refresh tokens so no new access token is issued, and keep access tokens short. For immediate effect, check a small revocation list or a per-user token version in Redis on sensitive routes. That adds one lookup, trading some statelessness for control.
- Q: Where should a browser app keep tokens?
  A: Preferably not in JavaScript-readable storage, because any XSS can steal them. Keep tokens on a backend-for-frontend and give the browser an HttpOnly, Secure, SameSite cookie. Cookies are sent automatically, so add CSRF protection for state-changing requests.
- Q: How do internal services trust each other?
  A: Do not trust the network. Give every service an identity through mutual TLS or short-lived signed tokens, then authorise per caller and action. Pass the end user's identity along separately, so the callee checks both who is calling and on whose behalf.
### Read
- [OAuth 2.0 Security Best Current Practice (RFC 9700)](https://datatracker.ietf.org/doc/html/rfc9700) — what is recommended and deprecated
- [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html) — practical access-control rules
- [Zanzibar: Google's Global Authorization System](https://research.google/pubs/zanzibar-googles-consistent-global-authorization-system/) — relationship-based access at scale

## Day 55: Multi-Region and Disaster Recovery
Goal: Choose a multi-region strategy from RPO, RTO and latency needs, and describe the failover minute by minute.
Time: 75

### Learn
- **RPO, RTO and four strategies** — RPO is how much data you may lose; RTO is how long you may be down. Backup and restore is hours. Pilot light keeps data replicated with compute off. Warm standby runs a small copy. Active-active serves from both. Cost rises at each step. Always ask for these two numbers before proposing multi-region.
- **The physics limit** — A round trip between US East and Europe is roughly 70-90 ms, and to India or Australia often 200 ms or more. Synchronous cross-region commit adds at least one such trip per write. Asynchronous replication keeps writes fast but loses the last moments of data on failover. That is the PACELC trade-off with real numbers.
- **Active-active writes** — Letting both regions write the same row creates conflicts, and last-write-wins silently drops one. Preferred: give each user or tenant a home region and route their writes there, so each row has one writer. Otherwise use mergeable types for counters and sets, or a consensus database such as Spanner and pay the latency.
- **Failover step by step** — Detect from several outside vantage points, fence the old primary so it cannot accept writes, promote the replica, move traffic, then scale up. DNS failover is slowed by clients that ignore TTL; anycast or a global load balancer reacts faster. The surviving region needs capacity already in place: with two regions, each must run below about 50%.
- **Backups, residency and drills** — Replication is not a backup: a bad delete replicates in milliseconds. Keep point-in-time recovery plus immutable copies in another account, and test restores. Laws may require personal data to stay in a region, so partition by residency and keep global tables free of personal data. An untested failover should be assumed broken.
### Build
- **Failover runbook and rehearsal** — Run a Postgres primary and streaming replica in Docker, with a writer inserting numbered rows every 10 ms. Kill the primary, promote the replica, repoint the app. Measure real RTO in seconds and RPO in missing rows. Write a one-page runbook with who decides, exact commands, how to fence the old primary, and how to fail back.
### Prove
- Q: The business asks for zero data loss and no added latency across regions. What do you answer?
  A: Both are not possible for the same write. Zero loss needs a synchronous remote commit, costing a round trip. I would offer synchronous replication to a nearby zone or region for critical data such as payments, and asynchronous for the rest.
- Q: When is failing back dangerous?
  A: The old primary may hold writes that were never replicated and lacks everything written since. Rebuild it as a replica from the new primary, reconcile unreplicated rows manually, wait until it is in sync, then switch during low traffic. Never simply turn it back on.
- Q: Should failover be automatic?
  A: Within a region across zones, yes: detection is reliable and data is synchronous. Across regions I prefer automatic detection with a human decision, because a false alarm risks split brain or data loss. Automate every step after the decision so it takes minutes.
### Read
- [AWS: Disaster recovery options in the cloud](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html) — the four strategies compared
- [Netflix: Active-Active for Multi-Regional Resiliency](https://netflixtechblog.com/active-active-for-multi-regional-resiliency-c47719f6685b) — how a real migration was done
- [Google Cloud: Disaster recovery planning guide](https://cloud.google.com/architecture/dr-scenarios-planning-guide) — RPO and RTO in planning

## Day 56: Cells, Cost and Chaos
Goal: Limit the blast radius of a failure, estimate the monthly cost of a design, and prove resilience by experiment.
Time: 70

### Learn
- **Cell-based architecture** — Split the whole stack into independent copies (cells), each serving a slice of customers with its own database and queues. A bad deploy or poison request then hurts one cell. A thin router maps customer to cell and must stay extremely simple, since every cell depends on it. Cost: moving tenants, cross-cell queries, and spare capacity in each cell.
- **Shuffle sharding** — Give each customer a small random subset of workers. With 8 workers and 2 per customer there are 28 pairs, so an abusive customer fully overlaps with few others. Combined with client retries, most customers still reach a healthy worker. Compare with ordinary sharding, where everybody on the bad shard is down together.
- **Static stability** — Design so that recovery needs no new action. If one of three zones fails, the other two must already hold enough capacity: provision for N+1, each zone running at no more than about two thirds. Autoscaling during a failure depends on a control plane that may itself be failing or flooded.
- **Estimating cost** — Price the big four: compute hours, storage per GB-month, data transfer out, and per-request charges. Data transfer and cross-zone traffic are what people forget; logs are next. Work out cost per 1,000 requests or per user. Levers: caching, storage tiers, committed-use discounts, spot machines for interruptible work, right-sizing and batching.
- **Chaos experiments** — State a hypothesis ("if the cache dies, p99 stays below 500 ms"), pick a steady-state metric, inject one failure with a small blast radius, and have a stop button. Slow dependencies reveal more than dead ones, because timeouts and pools are where systems really fail. Fix, then repeat it as an automated test.
### Build
- **Cost and failure review of a past design** — Take your URL shortener. Estimate monthly cost with a cloud pricing calculator for your assumed traffic, name the top two items and cut the total by 30%. Then run it locally with Toxiproxy and add 2 s of latency to Redis and then the database. Record what happened, compared with your written hypothesis.
### Prove
- Q: How big should a cell be?
  A: Small enough that losing one is acceptable and that you can load test it to its limit; large enough to hold your biggest tenant and keep overhead reasonable. Fix a maximum size, and grow by adding cells, never by growing a cell.
- Q: Isn't the cell router a single point of failure?
  A: It is the shared part, so keep it minimal: a replicated, cached mapping with no business logic. If the mapping store fails, routers continue with the last known map. Clients can also cache their cell address, bypassing the lookup.
- Q: Your cloud bill doubled while traffic stayed flat. Where do you look?
  A: Break cost down by service and tag, then compare with the date of change. Usual suspects: cross-zone or outbound transfer, log volume, forgotten environments, un-expired object versions, a falling cache hit rate, or a retry loop multiplying requests.
### Read
- [AWS: Reducing the scope of impact with cell-based architecture](https://docs.aws.amazon.com/wellarchitected/latest/reducing-scope-of-impact-with-cell-based-architecture/reducing-scope-of-impact-with-cell-based-architecture.html) — routing, sizing, migration
- [AWS Builders' Library: Workload isolation using shuffle-sharding](https://aws.amazon.com/builders-library/workload-isolation-using-shuffle-sharding/) — the idea with diagrams
- [Principles of Chaos Engineering](https://principlesofchaos.org/) — the method on one page

## Day 57: Low-Level Design 1: SOLID, Patterns and a Parking Lot
Goal: Turn a vague object-design prompt into clean, extensible Python in 45 minutes.
Time: 90

### Learn
- **How this round is scored** — Interviewers look for clarified scope, sensible entities, clear responsibilities, working code for the main flow, and an easy extension when they change a rule. Plan: 5 minutes of requirements, 5 of entities, 10 of class interfaces, 20 of code, 5 of extensions. Common failure: a giant class diagram and no running code.
- **SOLID as symptoms** — Skip the definitions; learn the smell. Single responsibility: a class changes for two unrelated reasons. Open-closed: every new type edits the same if/else chain. Liskov: a subclass raises "not supported". Interface segregation: classes implement empty methods. Dependency inversion: you cannot test pricing without a real clock or database. Fix each once in code.
- **Five patterns that earn their place** — Strategy swaps an algorithm (pricing). State makes behaviour depend on status (vending machine). Observer tells listeners of events. Factory hides which class is built. Decorator adds behaviour in layers. In Python a function or dict often replaces a Strategy class; say that. Naming a pattern without the change it protects against scores nothing.
- **Parking lot model** — Entities: `ParkingLot`, `Level`, `Spot(type, vehicle)`, `Vehicle(plate, type)`, `Ticket(id, spot, entry_time)`. Interfaces: `SpotAllocator.find(vehicle)` and `PricingPolicy.price(ticket, exit_time)`. Keep free spots per type in a heap ordered by distance for O(log n) allocation instead of scanning. Inject the clock so tests control time.
- **State and invariants** — List what must always be true: a spot holds at most one vehicle; a ticket closes once; free plus occupied equals total. Put checks inside the class that owns the data, never in callers. Use enums for status and money as integer cents. Two gates allocating at once is a race; allocation must be one atomic step.
### Build
- **Parking lot in 45 minutes** — From a blank file, timed: multiple levels, three vehicle sizes, nearest-spot allocation, tickets, hourly pricing with a daily cap, and tests with a fake clock. Then take 10 minutes to add electric charging spots and weekend pricing. Count how many existing classes changed; more than one or two means your boundaries need work.
- **Elevator warm-up on paper** — In 15 minutes sketch classes for an elevator bank: `Elevator`, `Request`, `Dispatcher` strategy, and states idle, moving up, moving down. Write only the method that picks the next stop, continuing in the current direction before turning around. Explain why this beats first-come-first-served and how to prevent one floor waiting forever.
### Prove
- Q: Inheritance or composition for vehicle types?
  A: If types differ only in data such as size, use an enum or field. Use subclasses only when behaviour differs. For pricing or allocation, compose a strategy object, because rules vary independently of the vehicle and may change at runtime.
- Q: How would you support two entry gates at the same moment?
  A: Make find-and-reserve one atomic operation: a lock around the allocator in one process, or a conditional database update that sets the spot occupied only where it is still free. If zero rows change, try the next spot.
- Q: Isn't Singleton right for the parking lot?
  A: Usually not. It is global state that hides dependencies and makes tests interfere with each other. Create one instance at start-up and pass it in. You still have one lot, but tests can build their own.
### Read
- [Refactoring.Guru: Design Patterns catalog](https://refactoring.guru/design-patterns/catalog) — intent and structure of each pattern
- [awesome-low-level-design (GitHub)](https://github.com/ashishps1/awesome-low-level-design) — free list of practice problems
- [Python Patterns Guide](https://python-patterns.guide/) — which patterns Python makes unnecessary

## Day 58: Low-Level Design 2: Thread-Safe Queue, Pub/Sub and Rate Limiter
Goal: Write correct concurrent Python from primitives and explain why it cannot deadlock or lose a wake-up.
Time: 90

### Learn
- **What the GIL does and does not give you** — CPython's global lock lets one thread run bytecode at a time, but that is no promise that `count += 1` (read, add, write) is safe. A simple loop may lose nothing on recent versions, yet a function call between the read and the write brings lost updates back. Threads help with I/O, not CPU work; use processes for that. Free-threaded builds without the lock also exist, so always protect shared state explicitly.
- **Locks and condition variables** — A Condition is a lock plus a waiting room. `wait()` releases the lock, sleeps, then retakes it. Always wait in a `while` loop: by the time you wake, another thread may have taken the item. Use separate not-empty and not-full conditions sharing one lock, so you do not wake the wrong side.
- **Deadlock and how to rule it out** — Four conditions are needed: exclusive access, hold-and-wait, no forced release, and a cycle. Breaking the cycle is easiest: always take locks in one global order, such as by account ID. Also never call unknown code, such as a subscriber callback, while holding a lock, and use timeouts as a safety net.
- **In-memory pub/sub** — Give each subscriber its own bounded queue and worker, so a slow one cannot block the publisher. When its queue is full choose and state a policy: block, drop oldest, drop newest or disconnect. Copy the subscriber list under the lock and deliver outside it. Decide whether ordering holds per topic and whether late subscribers see old messages.
- **Thread-safe token bucket** — Store `tokens` and `last_refill`; on each call add elapsed × rate, cap at capacity, then take one if available. Refill, check and take must be under one lock. Use a monotonic clock, since wall time can jump backwards. With many keys, use a lock per key or striped locks, and evict idle keys or memory grows forever.
### Build
- **Bounded blocking queue** — Using only `threading.Lock` and `Condition`, write `put(item, timeout)`, `get(timeout)`, and `close()` that wakes every waiter. Test with 4 producers, 4 consumers, 100,000 items and capacity 10: every item appears exactly once. Then change `while` to `if` and find the failing case.
- **Pub/sub and limiter** — Build a pub/sub with per-subscriber queues, a drop-oldest policy and clean shutdown, plus a per-key token bucket with an injected clock. Test that a subscriber sleeping 1 s per message does not slow the publisher, and that 50 threads sharing one key never exceed capacity.
### Prove
- Q: Why must `wait()` sit in a while loop?
  A: Waking means only "check again". Another consumer may have taken the item first, `notify_all` may wake several threads for one item, and some platforms allow spurious wake-ups. Re-checking the condition while holding the lock makes all three harmless.
- Q: `notify()` or `notify_all()`?
  A: `notify` is enough when any waiter can use the change and one slot serves one thread, as with separate not-full and not-empty conditions. Use `notify_all` when waiters wait for different things or on close. It is safer but wakes threads for nothing.
- Q: How would you shut down workers without losing queued items?
  A: Stop accepting new items first, then let workers drain: either put one sentinel per worker or set a closed flag, wake everyone, and have `get` return only when closed and empty. Join the threads with a timeout and report anything left.
### Read
- [Python docs: threading](https://docs.python.org/3/library/threading.html) — Condition objects section is the key part
- [The Little Book of Semaphores](https://greenteapress.com/wp/semaphores/) — free book of concurrency puzzles
- [CPython source: queue.py](https://github.com/python/cpython/blob/main/Lib/queue.py) — compare your queue with the real one
