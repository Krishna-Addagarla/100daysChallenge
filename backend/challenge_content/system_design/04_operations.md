# Phase: Operating Real Systems
Outcome: You can explain how a design is deployed, observed, secured, kept alive across regions and paid for, and you can write clean object-oriented and thread-safe code in a design round.

## Day 51: Containers and Kubernetes
Goal: Explain what happens between `kubectl apply` and a user request reaching your container, and what can break.
Time: 75 minutes

### Learn
- **What a container really is** — A normal Linux process that sees only its own files and network, and may use only so much CPU and memory.
  Word: image — the read-only package a container starts from, built in layers
  Word: kernel — the core of the operating system
  - Namespaces limit what it sees, cgroups limit what it uses
  - Shared kernel: faster to start than a virtual machine, but less separated
  Learn: [What is a container? (Docker)](https://docs.docker.com/learn/content/what-is-a-container/) — "What a container is" and "What an image is"
  Done: you can say why code from strangers should run in a virtual machine.
- **Control loop, not commands** — You write down "3 copies of v2". Kubernetes keeps comparing this with reality, and repairs the difference.
  Word: pod — one or a few containers that run together
  Word: node — here, a server
  - `kubectl apply` only saves your wish, through the API server, in etcd
  - A Deployment (your wish) makes a ReplicaSet (one version), that makes the pods
  - The scheduler picks a node, and its kubelet starts the containers
  - If the API server is down, running pods go on
  Learn: [Kubernetes Components (Kubernetes)](https://kubernetes.io/docs/concepts/overview/components/) — "Core Components"
  Done: you can tell this way from memory.
- **Requests, limits and evictions** — A request is what a container reserves, such as 200 MB. A limit is the most it may use.
  Word: evict — remove a pod because its node has too little memory
  - The scheduler counts requests, not real use
  - Over the CPU limit: slowed down. Over the memory limit: killed (`OOMKilled`)
  - Pods without any request go first, then those above their request
  Learn: [Resources (Kubernetes)](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/) — "Requests and limits" and "How Kubernetes applies resource requests and limits"
  Done: you can judge 300 MB used, 200 requested, 400 allowed.
- **Probes and graceful shutdown** — A probe is a regular health check, such as calling `/health` every 10 seconds.
  Word: SIGTERM — the signal "please stop now"
  - Readiness fails: no traffic. Liveness fails: restart. A startup probe protects slow starts
  - After SIGTERM, finish open requests. The pod is killed after 30 seconds (default)
  Learn: [Probes (Kubernetes)](https://kubernetes.io/docs/concepts/workloads/pods/probes/) — "When to use each probe"
  Done: you can choose a probe for a 2-minute start.
- **Services, Ingress and autoscaling** — Pods come and go, so clients call a Service: one fixed address in front of them.
  Word: HPA — Horizontal Pod Autoscaler, changes the number of pods
  - Ingress, or the newer Gateway API, routes requests from outside
  - HPA: pods × measured ÷ wanted, rounded up. 4 × 90 ÷ 60 = 6
  - Scale queue workers by waiting messages, not CPU
  Learn: [Services and Networking (Kubernetes)](https://kubernetes.io/docs/concepts/services-networking/) — "The Kubernetes network model"
  Done: you can calculate this for 5 pods at 30%, if 50% is wanted.

### Build
- **Break a deployment five ways** — No cluster needed: you write a tiny Kubernetes, and break it.
  1. Save this as `mini_k8s.py`. One round is one second.

  ```
  WAIT = 0                                # seconds a stopping pod still works
  want, pods, seen, lost = {"image": "v1"}, [], [[], []], 0

  class Pod:
      def __init__(self):
          self.image, self.age, self.left = want["image"], 0, None

  def ready(pod):
      return pod.age >= 3 and pod.image != "bad" and pod.left is None

  # put reconcile() here

  for now in range(100):
      # put your breaks here
      reconcile()
      for p in pods[:]:
          p.age += 1
          if p.left == 0:
              pods.remove(p)
          elif p.left:
              p.left -= 1
      seen.append([p for p in pods if ready(p)])
      targets = seen[-3] or [None]        # the Service is 2 seconds late
      for i in range(12 if now >= 10 else 0):
          pod = targets[i % len(targets)]
          lost += pod not in pods or pod.age < 3
  print(lost, [p.image for p in pods])
  ```

  2. Write `reconcile()`. Add a `Pod()` if fewer than 3 have the wanted image, and at most 3 aren't stopping (`left` is `None`).
  3. Otherwise, if more than 3 are ready, stop one with an old image: `left = WAIT`.
  4. Try each alone, at second 30: image `"bad"`, memory kill (`pods[0].age = 0`), and `ready` returning `False` for 10 seconds.
  5. Change the image to `"v2"`, with `WAIT` 0, 1 and 2.
  6. On paper: 4 threads, limit 1 CPU (100 ms of work per 100 ms). How long do 200 ms of work take?
  Done: lost are 0, 8 and 120, then about 21, 9 and 0. The limit turns 50 ms into 125.

### Prove
- Q: Your p99 latency is bad but CPU usage averages 40%. How can CPU limits be the cause?
  A: The limit counts per 100 ms. Several threads use up the share in 25 ms, then the container waits. The average hides that. I check the throttled periods, then raise the limit.
- Q: Why should a liveness probe not check downstream dependencies?
  A: A restart can't repair the database. Instead all copies restart together and lose their caches, and the outage gets longer. Such checks belong in readiness, with care.
- Q: Would you run your primary database on Kubernetes?
  A: It is possible, with StatefulSets, lasting disks and an operator: a program for failover and backups. But we must run all that. A small team should take a managed database.

### Read
- [Horizontal Pod Autoscaling (Kubernetes)](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/) — "Algorithm details"

## Day 52: Safe Deployments and Expand-Contract Migrations
Goal: Ship a breaking schema change to a live table with zero downtime and a rollback plan at every step.
Time: 70 minutes

### Learn
- **Rolling, blue-green and canary** — Three ways to replace version 1 by version 2 while people use your app.
  Word: rollback — going back to the old version
  Word: canary — the new version gets 1% of the traffic first, then 10%, then 50%
  - Rolling: a few servers at a time. Both versions run together
  - Blue-green: two full copies, switch at once. Fast rollback, double the servers
  - Canary: few people see an error, but it needs enough traffic to compare
  Learn: [Deployment strategies (AWS)](https://docs.aws.amazon.com/whitepapers/latest/introduction-devops-aws/deployment-strategies.html) — the whole short page
  Done: you can choose one for a payment service.
- **Separate deploy from release** — The new code is on the servers, but switched off. You switch it on for 5% of the users, without a deploy.
  Word: feature flag — such a switch, read while the program runs
  - Choose users by a hash of their ID, so each always sees the same side
  - Each flag needs an owner, an end date and a default value
  Learn: [Feature Toggles (Martin Fowler's site)](https://martinfowler.com/articles/feature-toggles.html) — "A Toggling Tale", up to "Canary releasing"
  Done: you can write one line of Python that picks the same 5% each time.
- **Expand, migrate, contract** — During a rollout, old and new code use one table. So you never rename a column directly.
  - Add the new column, write both, backfill, compare, read the new one
  - Until then, each step can be undone alone
  - Stop the old writes later, and drop the old column last
  Learn: [Expand and contract pattern (Prisma)](https://www.prisma.io/dataguide/types/relational/expand-and-contract-pattern) — "How to use the expand and contract pattern"
  Done: you can write the seven steps in order, and mark where rollback ends.
- **Locks and backfills that hurt** — In PostgreSQL, `ALTER TABLE` waits for one slow query, and all new queries wait behind it.
  - Set `lock_timeout`, such as 2 seconds, and try again later
  - `CREATE INDEX CONCURRENTLY` lets writes go on
  - One giant `UPDATE` holds its row locks. Backfill small batches, with pauses
  Learn: [Zero-downtime migrations (PostgresAI)](https://postgres.ai/blog/20210923-zero-downtime-postgres-schema-migrations-lock-timeout-and-retries) — "Problem demonstration" and "Graceful schema changes: lock_timeout and retries"
  Done: you can explain how a change of 10 ms can stop a whole app.
- **Rollback limits** — Code goes back, data doesn't. If version 2 wrote JSON, and version 1 reads only XML, rollback breaks the app.
  - First ship code that reads both, then code that writes the new format
  - The same holds for messages and API answers
  - Add optional fields. Never change what a field means
  Learn: [Ensuring rollback safety (AWS)](https://builder.aws.com/content/3F04j2yRAAMBuPSPs50xwXZqg01/ensuring-rollback-safety-during-deployments) — "Two-phase deployment technique"
  Done: you can say why one single deploy isn't enough for a new format.

### Build
- **Rename a column under live traffic** — You rename `name` to `full_name` in SQLite, while a thread reads and writes all the time.
  1. Save this as `rename.py`. Delete `users.db` before each run.

  ```
  import random, sqlite3, threading, time

  N, running, good, bad = 100_000, True, 0, []
  def connect():
      return sqlite3.connect("users.db", timeout=10, isolation_level=None)

  db = connect()
  db.execute("PRAGMA journal_mode=WAL")
  db.execute("CREATE TABLE users(id INTEGER PRIMARY KEY, name)")
  with db:
      db.execute("BEGIN")
      db.executemany("INSERT INTO users VALUES(?, 'Ann')", ((i,) for i in range(N)))
  write = "UPDATE users SET name = :v WHERE id = :id"
  read = "SELECT name FROM users WHERE id = :id"

  def traffic():
      global good
      mine = connect()
      while running:
          time.sleep(0.002)
          x = {"id": random.randrange(N), "v": str(random.random())}
          try:
              mine.execute(write, x)
              assert mine.execute(read, x).fetchone()[0] == x["v"], "wrong value"
              good += 1
          except Exception as error:
              bad.append(str(error))

  thread = threading.Thread(target=traffic)
  thread.start()
  # your steps here, with time.sleep(0.5) after each
  running = False
  thread.join()
  print(good, len(bad), set(bad))
  ```

  2. First the naive way: `ALTER TABLE users RENAME COLUMN name TO full_name`.
  3. Now safely: add `full_name`, and change the text in `write`, so it sets both columns.
  4. Copy old rows in batches of 1,000 IDs, only where `full_name` is empty. Count the rows that differ.
  5. Switch `read` to `full_name`, back, and forward again. Then write only `full_name`, and drop `name`.
  6. Once more, but before the drop, switch `read` back to `name`.
  Done: the naive way fails with "no such column". The safe way has 0 errors and 0 different rows. Step 6 gives "wrong value".

### Prove
- Q: A canary looks healthy at 1% but the full rollout fails. Why?
  A: Some problems come only with load, such as full connection pools or locks. Or the customer with the problem wasn't in the 1%. I go up in stages, wait, and watch how full the resources are.
- Q: How do you keep old and new columns consistent while dual writing?
  A: I write both in one transaction, or let a database trigger do it. The backfill touches only empty rows, so it can't overwrite newer data. I switch the reads when a query finds no differences.
- Q: What should automatically stop a rollout?
  A: I compare the canary with an equally big group on the old version: errors, p99, load, and one business number such as finished checkouts. If a limit is broken for some minutes, traffic goes back without waiting for a person.

### Read
- [Canarying Releases (Google SRE)](https://sre.google/workbook/canarying-releases/) — "Selecting and Evaluating Metrics"

## Day 53: Observability, SLOs and Error Budgets
Goal: Define SLOs for a service, instrument it, and write an alert that pages only when users are being hurt.
Time: 75 minutes

### Learn
- **Metrics, logs and traces** — Metrics, such as errors per minute, say that something is wrong. Traces show where. Logs say why.
  Word: trace — the path of one request through all services. Each part is a span
  Word: sampling — keeping only some traces
  - Put the trace ID in every log line, so you can jump between them
  - Choosing at the start is cheap, but misses rare errors
  - Choosing at the end keeps failed ones, but must hold all first
  Learn: [Observability primer (OpenTelemetry)](https://opentelemetry.io/docs/concepts/observability-primer/) — "Reliability and metrics" and "Understanding distributed tracing"
  Done: you can say which of the three you open first, and which next.
- **Cardinality, the cost trap** — Each combination of labels is stored as its own series of numbers. A label `user_id` makes a million of them.
  Word: label — extra information on a metric, such as `method="GET"`
  - Good labels: method, status, region, and the route `/users/{id}`, not `/users/7`
  - User IDs belong in logs and traces
  - 5 methods × 10 routes × 6 status codes = 300 series
  Learn: [Instrumentation (Prometheus)](https://prometheus.io/docs/practices/instrumentation/) — "Use labels" and "Do not overuse labels"
  Done: you can find the bad label in `method`, `region`, `email`.
- **SLI, SLO and error budget** — Your goal: 99.9% of requests work, over 30 days. So 0.1% may fail. That is the error budget.
  Word: SLI — what you measure: good requests, divided by all valid ones
  Word: SLO — the goal for it. An SLA is a looser promise in a contract, with a penalty
  - 99.9% allows 43 minutes of full outage in 30 days
  - Budget used up: stop risky releases, repair first
  Learn: [Implementing SLOs (Google SRE)](https://sre.google/workbook/implementing-slos/) — "Reliability Targets and Error Budgets" and "What to Measure: Using SLIs"
  Done: you can calculate the minutes for 99.99%.
- **Burn-rate alerting** — Burn rate 1 uses the budget in exactly 30 days. Burn rate 14.4 uses 2% of it in one hour.
  Word: page — here, an alert that wakes somebody up
  - Fast burn pages a person. Slow burn over days opens a ticket
  - A long window (1 hour) avoids false alarms
  - A short one (5 minutes) ends the alert soon after the repair
  Learn: [Alerting on SLOs (Google SRE)](https://sre.google/workbook/alerting-on-slos/) — "4: Alert on Burn Rate" and "6: Multiwindow, Multi-Burn-Rate Alerts"
  Done: you can calculate the burn rate for 5% errors and a goal of 99%.
- **Four signals and histograms** — For each service, watch latency, traffic, errors, and saturation, which means how full it is.
  - Measure failed requests apart: fast errors hide slow answers
  - Never average the p99 of two servers. Add up their histograms, then calculate it
  - Put one edge at your goal, such as 300 ms
  Learn: [Monitoring (Google SRE)](https://sre.google/sre-book/monitoring-distributed-systems/) — "The Four Golden Signals" and "Worrying About Your Tail"
  Done: you can name the four for a queue worker.

### Build
- **Instrument a service and burn its budget** — Two tiny services with traces, an alert, and two faults to find. Nothing to install.
  1. Save this as `budget.py`. It is the second service.

  ```
  import random

  spans = []                    # (second, trace ID, name, ms, ok, bank)

  def payment(now, trace):
      bank, ms, ok = trace % 5, random.randint(20, 120), True
      if bank == 3 and 600 <= now < 900:
          ok = False
      if bank == 3 and 1500 <= now < 1800:
          ms += 500
      spans.append((now, trace, "payment", ms, ok, bank))
      return ms, ok
  ```

  2. Write `checkout(now, trace)`: it calls `payment`, adds 5 to 30 ms, and saves its own span with the same trace ID.
  3. Run 2,400 seconds with 20 checkouts each, trace IDs 1, 2, 3 and so on. Good means: worked, within 300 ms. Goal: 99%.
  4. Write `burn(now, window)`: the bad share of the last `window` seconds, divided by 0.01.
  5. Alert while it is above 14.4 for both 300 and 60 seconds. Print start and end. Then try 300 alone.
  6. Follow the trace IDs of some bad checkouts to `payment`. What do they share?
  7. Count the times from second 1,500 to 1,799 in groups, with edges 100, 200, 300, 500 and 1,000 ms. Where is the p99?
  Done: alerts from about 815 to 916, and 1,715 to 1,816. With 300 alone, the first ends at about 984. All bad ones use bank 3. The p99 is above 500 ms.

### Prove
- Q: Why not promise 100% availability?
  A: Each extra nine costs far more, and users don't notice it, because their own network fails more often. And with 100%, every change is forbidden. I choose the level where users are happy.
- Q: Your dependency offers 99.9%. Can you offer 99.99%?
  A: Not if every request needs it: then I can't be better than it is. I must survive its failures, with cached data, a queue for later, or a second provider.
- Q: Why is alerting on CPU above 80% usually wrong?
  A: CPU is a cause, not what users feel. They may be happy at 90%, and suffer at 30% because of a lock. I page on errors and slow answers, and keep CPU on the dashboard.

### Read
- [Service Level Objectives (Google SRE)](https://sre.google/sre-book/service-level-objectives/) — "Indicators in Practice"

## Day 54: Security: OAuth2, OIDC, JWT, RBAC and Encryption
Goal: Design login, service-to-service trust and permissions for a multi-tenant product, and name the attack each choice prevents.
Time: 85 minutes

### Learn
- **OAuth2 code flow with PKCE** — A print shop may read your Google photos, but never sees your password. OAuth2 gives it a limited token instead.
  Word: PKCE — a secret made for each login. Its hash is sent first, the secret itself at the swap
  Word: OIDC — an addition that says who logged in
  - Your browser comes back with a one-time code. The app swaps it for tokens
  - A stolen code is useless without the secret
  - PKCE or a random `state` also stops logins that somebody else started (CSRF)
  Learn: [Authorization Code Flow with PKCE (Auth0)](https://auth0.com/docs/get-started/authentication-and-authorization-flow/authorization-code-flow-with-pkce) — "How it works"
  Done: you can draw browser, app and login server with their messages.
- **JWT versus server sessions** — A JWT is a signed note: "user 7, valid until 10:15". Any service can check it without asking a database.
  Word: refresh token — a long-lived secret that gets you the next short access token
  - Signed isn't encrypted: everybody can read it
  - You can't easily take it back, so keep it short, such as 10 minutes
  - Use each refresh token once. An old one again means theft
  Learn: [Introduction to JSON Web Tokens (jwt.io)](https://www.jwt.io/introduction) — "What is the JSON Web Token structure?" and "Difference Between Validating and Verifying a JWT"
  Done: you can say what `iss`, `aud` and `exp` protect against.
- **RBAC, ABAC and relationships** — Login says who you are. Permissions say what you may do, such as "edit only this document".
  Word: RBAC — permissions come from roles, such as admin
  Word: ABAC — permissions come from facts, such as department or time
  - Roles fail for single documents: you would need a role for each
  - Relationships ("user 7 views doc 1") solve that. Google's system is Zanzibar
  - The classic hole: the login is checked, but not whose object it is
  Learn: [Authorization Concepts (OpenFGA)](https://openfga.dev/docs/authorization-concepts) — from "What is Role-Based Access Control?" to "What is Zanzibar?"
  Done: you can choose one for Google Docs.
- **Passwords, encryption and keys** — Store only a slow hash of a password, so a thief with your database can't read it.
  Word: salt — random text added to each password, so equal ones look different
  - Use Argon2id. Never SHA-256, it is far too fast
  - Envelope encryption: a data key locks the data, a master key locks the data key
  - So a new master key doesn't touch the data itself
  Learn: [Password Storage (OWASP)](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html) — "Introduction" and "Salting"
  Done: you can explain data key and master key with two boxes.
- **Tenant isolation and web attacks** — One forgotten `WHERE tenant_id = ...` shows company A the bills of company B.
  Word: row-level security — the database itself hides rows of other tenants
  - From cheap to strong: shared tables, a schema each, a database each
  - SQL injection, input that runs as SQL: pass values as parameters
  - XSS, foreign JavaScript in your page: escape what users typed
  - SSRF: your server opens an attacker's link. Block internal addresses
  Learn: [Multi-tenant isolation (AWS)](https://aws.amazon.com/blogs/database/multi-tenant-data-isolation-with-postgresql-row-level-security/) — "Data partitioning options" and "Row Level Security"
  Done: you can choose an isolation for a small shop and for a bank.

### Build
- **Attack your own API** — You build a small API with fake data, and attack it only on your computer.
  1. Save this as `auth_lab.py`. Real projects use a tested library instead.

  ```
  import base64, hashlib, hmac, json, secrets

  KEY = secrets.token_bytes(32)

  def b64(raw):
      return base64.urlsafe_b64encode(raw).rstrip(b"=").decode()

  def sign(text):
      return b64(hmac.new(KEY, text.encode(), hashlib.sha256).digest())

  def make_jwt(claims):
      text = b64(b'{"alg": "HS256"}') + "." + b64(json.dumps(claims).encode())
      return text + "." + sign(text)
  ```

  2. Write `check(token)`: first the signature with `hmac.compare_digest`, then `iss`, `aud` and `exp`. Otherwise answer 401.
  3. In FastAPI, add `POST /login` for users of two tenants, with `hashlib.scrypt`. Return a 10-minute JWT and a random refresh token.
  4. `POST /refresh` swaps a refresh token for a new pair. If a used one returns, delete all tokens of this user.
  5. `GET /bills/{id}` searches by ID and by the tenant in the token. `DELETE` needs the role admin.
  6. With `TestClient`, try: another tenant's ID, an expired token, a wrong `aud`, a changed role, a used refresh token.
  Done: you get 404, then four times 401. Afterwards the newest refresh token is dead too.

### Prove
- Q: A user is fired. How do you cut access immediately when using JWTs?
  A: I delete their refresh tokens, so the access ends within minutes. For immediate effect, sensitive routes also check a list of blocked users in Redis. That costs a lookup.
- Q: Where should a browser app keep tokens?
  A: Not where JavaScript can read them, because XSS could steal them. A small backend keeps the tokens, and the browser gets a cookie with HttpOnly, Secure and SameSite. Cookies are sent automatically, so I add CSRF protection.
- Q: How do internal services trust each other?
  A: Not because of the network. Each service proves who it is with mTLS or a short signed token, and may do only certain things. The user's identity travels separately, so the other side checks both.

### Read
- [Attacks (MDN)](https://developer.mozilla.org/en-US/docs/Web/Security/Attacks) — CSRF, XSS, SSRF and others in a few lines each

## Day 55: Multi-Region and Disaster Recovery
Goal: Choose a multi-region strategy from RPO, RTO and latency needs, and describe the failover minute by minute.
Time: 75 minutes

### Learn
- **RPO, RTO and four strategies** — A whole region is lost. How much data may be gone, and how long may you be down?
  Word: RPO — the data you may lose, in time, such as the last 5 minutes
  Word: RTO — the longest time until the service works again
  - Backup and restore: hours. Pilot light: the data is copied, the servers are off
  - Warm standby: a small copy runs. Active-active: both regions serve users
  - Each step costs more. Ask for the two numbers first
  Learn: [Disaster recovery options in the cloud (AWS)](https://docs.aws.amazon.com/whitepapers/latest/disaster-recovery-workloads-on-aws/disaster-recovery-options-in-the-cloud.html) — the first lines of "Backup and restore", "Pilot light", "Warm standby" and "Multi-site active/active"
  Done: you can choose a strategy for an RTO of 10 minutes and an RPO of 1 minute.
- **The physics limit** — From the US East coast to Europe and back takes about 85 ms, to India or Australia about 200 ms.
  - Synchronous: each write waits for one such trip, but nothing is lost
  - Asynchronous: writes stay fast, but a failover loses the last moments
  - That is PACELC with real numbers
  Learn: [Azure network round-trip latency (Microsoft)](https://learn.microsoft.com/en-us/azure/networking/azure-network-latency) — "How to read the latency tables", then the table "East US"
  Done: you can say how many such writes in a row fit into one second.
- **Active-active writes** — Two regions change the same row at the same time. With last-write-wins, one change disappears, and nobody notices.
  Word: home region — the one region that may write the data of a user
  - Best: send each user's writes home, so each row has one writer
  - For counters and sets: CRDTs, which can be merged
  - Or a consensus database such as Spanner: you pay with latency
  Learn: [Multi-site Active/Active (AWS)](https://aws.amazon.com/blogs/architecture/disaster-recovery-dr-architecture-on-aws-part-iv-multi-site-active-active/) — "Read/write patterns"
  Done: you can say what happens to a user from Berlin on holiday in New York.
- **Failover step by step** — Five steps: notice it, fence the old leader, promote the replica, move the traffic, add servers.
  - Check from several places outside, or one broken cable looks like a disaster
  - Some clients keep old DNS answers too long. A global load balancer is faster
  - With two regions, each must stay below 50% load
  Learn: [Failover and failback (Microsoft)](https://learn.microsoft.com/en-us/azure/reliability/concept-failover-failback) — "How failover works" and "Failback"
  Done: you can tell the five steps, with a time for each.
- **Backups, residency and drills** — A replica isn't a backup: a wrong `DELETE` is copied within milliseconds.
  Word: data residency — laws or contracts say in which country personal data must stay
  - Keep point-in-time recovery, and copies nobody can change, in another account
  - Restore one regularly. Treat an untested failover as broken
  - Split users by country, and keep personal data out of global tables
  Learn: [Redundancy, replication, and backup (Microsoft)](https://learn.microsoft.com/en-us/azure/reliability/concept-redundancy-replication-backup) — only "Backup"
  Done: you can name one accident that only a backup repairs.

### Build
- **Failover runbook and rehearsal** — You play a failover with a pretend clock, and measure what is lost. No Docker needed.
  1. Save this as `failover.py`.

  ```
  class Server:
      def __init__(self, leader):
          self.rows, self.up, self.leader = [], True, leader

      def write(self, number):
          if self.up and self.leader:
              self.rows.append(number)
              return True
          return False

  a, b = Server(True), Server(False)
  ```

  2. Loop 20 seconds in steps of 10 ms. Each step writes the time as a number to the current address, first `a`.
  3. Every 200 ms, copy the rows of `a` to `b`, until the failover. At 5,990 ms, `a` goes down.
  4. Check `a` each second. After 3 failures, make `b` the leader, and change the address.
  5. Until second 15, every 10th write still uses the old address. At second 12, `a` comes back.
  6. Measure the RTO, the rows missing on `b`, and the rows that only `a` accepted later. Then copy every second. Then fence: `a.leader = False`.
  7. Write a one-page runbook: who decides, the commands, how to fence, how to go back.
  Done: the RTO is about 2 seconds. About 18 rows are missing, or 98 with slow copying. Without the fence, `a` takes 30 more, with it none.

### Prove
- Q: The business asks for zero data loss and no added latency across regions. What do you answer?
  A: One write can't have both. Zero loss means waiting for the other region, at least one round trip. I offer synchronous copies to a near zone or region for payments, and asynchronous ones for the rest.
- Q: When is failing back dangerous?
  A: When the old leader is simply switched on. It may have writes that were never copied, and it misses all newer ones. I rebuild it as a replica, repair the lost rows by hand, wait until it is in sync, and switch at a quiet time.
- Q: Should failover be automatic?
  A: Between zones, yes: the check is reliable and the copy is synchronous. Between regions, I want an automatic alarm but a human decision, because a false alarm risks split brain. After the decision, every step is a script.

### Read
- [October 21 incident (GitHub)](https://blog.github.com/news-insights/company-news/oct21-post-incident-analysis/) — 43 seconds without network, 24 hours of repair

## Day 56: Cells, Cost and Chaos
Goal: Limit the blast radius of a failure, estimate the monthly cost of a design, and prove resilience by experiment.
Time: 70 minutes

### Learn
- **Cell-based architecture** — Instead of one big system for all customers, you run ten small complete ones. Each has its own servers, database and queue.
  Word: cell — here, one such complete copy for a part of the customers
  Word: blast radius — how many people one failure hurts
  - A bad deploy or a poison request hurts one cell only
  - A small router knows which customer lives where. Keep it very simple
  - The price: moving customers, questions across cells, spare room in each
  Learn: [What is a cell-based architecture? (AWS)](https://docs.aws.amazon.com/wellarchitected/latest/reducing-scope-of-impact-with-cell-based-architecture/what-is-a-cell-based-architecture.html) — the whole short page
  Done: you can say what a bad deploy does with 1 cell and with 10.
- **Shuffle sharding** — Each customer gets their own random pair of workers. With 8 workers there are 28 pairs.
  - A customer breaks both of their workers. Only 1 pair of 28 is fully down
  - Who shares one worker tries again, and reaches the other
  - Ordinary shards: 4 pairs, so 25% of the customers are down
  Learn: [Workload isolation using shuffle-sharding (AWS)](https://builder.aws.com/content/3F06NpJ8YeoIGP8VHTw4n81pFn8/workload-isolation-using-shuffle-sharding) — "What is shuffle sharding?"
  Done: you can calculate why 8 workers give 28 pairs.
- **Static stability** — One zone of three burns down. The other two must carry everything, without starting a single new server.
  Word: N+1 — you need N parts, and run one more
  - So each zone runs at no more than two thirds of what it can do
  - Autoscaling may fail in just this moment, because everybody wants new servers
  Learn: [Static stability using Availability Zones (AWS)](https://builder.aws.com/content/3K9SiqiJ369TGkkGzqPM95BuYWI/static-stability-using-availability-zones) — "Static stability" and "Static stability patterns"
  Done: you can calculate the servers per zone, if the peak needs 12 and there are 3 zones.
- **Estimating cost** — Four things cost most: computing hours, stored GB, data sent out, and the price per request.
  Word: spot machine — a cheap server that the cloud may take back at any moment
  - Often forgotten: traffic between zones, and logs
  - Say the cost per 1,000 requests or per user, not only the sum
  - To save: caching, cheaper storage for old data, smaller servers, long contracts, spot machines
  Learn: [Overview of Data Transfer Costs (AWS)](https://aws.amazon.com/blogs/architecture/overview-of-data-transfer-costs-for-common-architectures/) — from "Data transfer between AWS and internet" to "Workload components in same AWS Region"
  Done: you can name two kinds of traffic that cost money, and one that is free.
- **Chaos experiments** — You break one thing on purpose, while everybody is awake, to see if your design survives.
  - First write what you expect: "the cache dies, p99 stays below 500 ms"
  - Break one thing, for few users, with a stop button
  - Slow parts teach more than dead ones, because they block threads and connections
  Learn: [Principles of Chaos Engineering](https://principlesofchaos.org/) — "Chaos in Practice" and "Minimize Blast Radius"
  Done: you can write one experiment with expectation, measurement and stop rule.

### Build
- **Cost and failure review of a past design** — You calculate the monthly price of your URL shortener from day 14, and then make its cache and database slow.
  1. Add up these example prices: 6 servers at $70, Redis $300, 3 TB database at $0.25 per GB, 5 TB sent at $0.09.
  2. Add one log line of 300 bytes for each of 10 billion clicks, at $0.50 per GB. What costs most? Save 30%.
  3. Save this as `chaos.py`, and call `measure()`.

  ```
  import random, time
  from concurrent.futures import ThreadPoolExecutor

  slow = {"cache": 0, "database": 0}        # extra seconds

  def call(name, timeout=99):
      seconds = {"cache": 0.001, "database": 0.01}[name] + slow[name]
      time.sleep(min(seconds, timeout))
      if seconds > timeout:
          raise TimeoutError(name)

  def click(start):
      call("cache")
      if random.random() < 0.1:             # not in the cache
          call("database")
      return time.time() - start

  def measure():
      with ThreadPoolExecutor(20) as pool:
          jobs = []
          for _ in range(300):
              jobs.append(pool.submit(click, time.time()))
              time.sleep(0.01)
      times = sorted(job.result() for job in jobs)
      print("p50", times[150], "p99", times[297])
  ```

  4. Write down what you expect with a cache that is 2 seconds slower. Measure it. Then the same for the database.
  5. Give the cache a timeout of 0.05 seconds, and ask the database instead. Measure again.
  Done: $3,420, of which $1,500 are logs. Keeping every 10th line saves 39%. The slow cache gives a p99 of about 27 seconds, and with the timeout 0.06.

### Prove
- Q: How big should a cell be?
  A: So small that we can bear to lose one, and can test it up to its limit. So big that the largest customer fits. I fix a maximum size, and grow by adding cells.
- Q: Isn't the cell router a single point of failure?
  A: It is the one shared part, so it only looks up customer and cell, on several servers. If its database is down, it goes on with the last known list. Clients can also remember their cell.
- Q: Your cloud bill doubled while traffic stayed flat. Where do you look?
  A: I split the bill by service and day, and look for what changed on that day. Often it is logs, traffic between zones, forgotten test servers, old file versions, fewer cache hits, or a loop of retries.

### Read
- [EC2 On-Demand Pricing (AWS)](https://aws.amazon.com/ec2/pricing/on-demand/) — "Data Transfer", with real prices

## Day 57: Low-Level Design 1: SOLID, Patterns and a Parking Lot
Goal: Turn a vague object-design prompt into clean, extensible Python in 45 minutes.
Time: 90 minutes

### Learn
- **How this round is scored** — "Design a parking lot." You get 45 minutes to write classes that work, not boxes for servers.
  Word: low-level design — the classes inside one program, and how they work together
  - Plan: 5 minutes questions, 5 entities, 10 classes, 20 code, 5 extensions
  - Points for clear tasks per class, a working main path, and easy changes
  - The usual mistake: a giant diagram, and no code that runs
  Learn: [Delivery Framework (Hello Interview)](https://www.hellointerview.com/learn/low-level-design/in-a-hurry/delivery) — "1) Requirements (~5 minutes)" to "3) Class Design (~10-15 minutes)"
  Done: you can list five questions to ask about a parking lot.
- **SOLID as symptoms** — Five rules for classes. Don't learn the definitions, learn to notice the problem in code.
  Word: interface — the list of methods a class promises, without the code
  - S: two unrelated reasons to change one class
  - O: each new type adds another `elif`
  - L: a child class answers "not supported"
  - I: a class must write methods it doesn't need
  - D: you can't test the price without the real clock or database
  Learn: [Design Principles (Hello Interview)](https://www.hellointerview.com/learn/low-level-design/in-a-hurry/design-principles) — "Object-Oriented Design Principles (SOLID)"
  Done: you can invent one bad example for each letter.
- **Five patterns that earn their place** — A design pattern is a known solution with a name. Always say what change it makes easy.
  - Strategy: swap a rule, such as the price. In Python, often just a function
  - State: behaviour depends on the status, as in a vending machine
  - Observer: others are told about an event
  - Factory: one place decides which class is built. Decorator: wraps an object to add something
  Learn: [Design Patterns (Hello Interview)](https://www.hellointerview.com/learn/low-level-design/in-a-hurry/patterns) — "Strategy", "Observer" and "State Machine"
  Done: you can name the pattern for "send an email and a text when a car leaves".
- **Parking lot model** — Look for the nouns: lot, level, spot, vehicle, ticket. Two rules will change: which spot, and which price.
  - So `SpotAllocator` and `PricingPolicy` are separate classes
  - Free spots wait in a heap per size, nearest first: `O(log n)`
  - Pass the clock in, so tests can set the time
  Learn: [Parking Lot System (techinterview)](https://www.techinterview.org/post/3233464130/lld-parking-lot/) — "Class Hierarchy" to "Level and Parking Lot". It searches all spots and uses a Singleton. Do better
  Done: you can draw the classes and arrows from memory.
- **State and invariants** — Some things must be true after every step: a spot holds at most one vehicle.
  Word: invariant — such a rule that must always hold
  Word: enum — a fixed list of names, such as `FREE` and `TAKEN`
  - A ticket closes once. Free plus taken spots is always the total
  - The class that owns the data checks it, not the caller
  - Money is whole cents. Two gates at once: finding and taking must be one step
  Learn: [OOP Concepts (Hello Interview)](https://www.hellointerview.com/learn/low-level-design/in-a-hurry/oop-concepts) — "Encapsulation"
  Done: you can name three invariants of a bank account.

### Build
- **Parking lot in 45 minutes** — The real interview task, with a timer, an empty file and no help.
  1. Write 2 levels, 3 sizes, tickets and a fake clock. Each size has its own spots. Take the nearest free one.
  2. Price: 3.00 for each started hour, at most 20.00 per 24 hours.
  3. Test the order of the spots, a freed spot, a full lot, and a ticket used twice.
  4. Test the price for 60 minutes, 61 minutes, 10 hours, and 25 hours and 1 minute.
  5. Take 10 more minutes: add charging spots for electric cars, and a weekend price.
  Done: the prices are 3.00, 6.00, 20.00 and 26.00. For step 5, you changed at most two old classes.
- **Elevator warm-up on paper** — You sketch the second classic question of this round in 15 minutes.
  1. Sketch `Elevator`, `Request` and `Dispatcher`, and the states idle, up and down.
  2. Write only the method for the next stop: go on in the same direction, then turn round.
  3. Start at floor 5, going up. Requests: 2, 9, 3, 8. Count the floors, and compare with first come, first served.
  Done: 11 floors instead of 21, and you can say why nobody waits forever.

### Prove
- Q: Inheritance or composition for vehicle types?
  A: If types differ only in data, such as the size, an enum is enough. I use child classes only for different behaviour. Price and allocation are separate objects that I pass in.
- Q: How would you support two entry gates at the same moment?
  A: Finding and taking a spot must be one step. In one program, I put a lock around it. With a database, I update the spot only where it is still free. If no row changed, I try the next one.
- Q: Isn't Singleton right for the parking lot?
  A: Singleton means a class that allows only one object, for everybody. That hides who uses it, and tests disturb each other. I create one lot at the start and pass it in, so each test can build its own.

### Read
- [Elevator (Hello Interview)](https://www.hellointerview.com/learn/low-level-design/problem-breakdowns/elevator) — "Great Solution: SCAN (Continue Until Clear, Then Reverse)"

## Day 58: Low-Level Design 2: Thread-Safe Queue, Pub/Sub and Rate Limiter
Goal: Write correct concurrent Python from primitives and explain why it cannot deadlock or lose a wake-up.
Time: 90 minutes

### Learn
- **What the GIL does and does not give you** — The GIL lets one thread run Python code at a time. It doesn't make `count += 1` safe.
  - That line reads, adds and writes. Another thread may come in between
  - Tests rarely show it. With `count = f(count) + 1` they often do
  - Python also exists without the GIL. So always use a lock for shared data
  Learn: [Library FAQ (Python docs)](https://docs.python.org/3/faq/library.html) — "What kinds of global value mutation are thread-safe?"
  Done: you can sort three lines into safe and not safe: `L.append(x)`, `D[k] = D[k] + 1`, `x = L.pop()`.
- **Locks and condition variables** — A worker finds the queue empty. It should sleep until something arrives, not ask again and again.
  Word: condition variable — a lock with a waiting room: `wait()` sleeps, `notify()` wakes one
  - `wait()` gives the lock back, sleeps, and takes the lock again
  - Always wait in a `while` loop: another thread may have been faster
  - Use two, "not empty" and "not full", with one shared lock
  Learn: [threading (Python docs)](https://docs.python.org/3/library/threading.html) — "Condition objects"
  Done: you can tell who holds the lock while a worker sleeps in `wait()`.
- **Deadlock and how to rule it out** — A deadlock needs four things at once. Take one away, and it can't happen.
  - Only one may hold it. You hold one, and wait for another
  - Nobody can take it away. The waiting forms a circle
  - Easiest: no circle. Always take locks in the same order, such as by ID
  - Never call foreign code while you hold a lock
  Learn: [Deadlock (AlgoMaster)](https://algomaster.io/learn/concurrency-interview/deadlock) — "Coffman's Four Conditions" and "How to Prevent Deadlock"
  Done: you can repair a transfer that locks first the sender, then the receiver.
- **In-memory pub/sub** — One thread publishes "price changed", and every subscriber gets its own copy.
  Word: pub/sub — publish and subscribe: the sender doesn't know who listens
  - Each subscriber has its own limited queue and thread, so a slow one blocks nobody
  - Queue full? Choose: wait, drop the oldest, drop the newest, or disconnect
  - Copy the list of subscribers under the lock, deliver outside it
  Learn: [Publisher-Subscriber pattern (Microsoft)](https://learn.microsoft.com/en-us/azure/architecture/patterns/publisher-subscriber) — "Solution" and "Problems and considerations"
  Done: you can choose a rule for stock prices and one for orders.
- **Thread-safe token bucket** — The bucket from day 10, now with 50 threads that take tokens at the same moment.
  - Refill, check and take under one lock. Otherwise two threads take the last token
  - Measure with `time.monotonic()`. The normal clock can jump back
  - One bucket and lock per customer. Delete unused ones, or memory fills up
  Learn: [Token bucket with FastAPI (freeCodeCamp)](https://www.freecodecamp.org/news/token-bucket-rate-limiting-fastapi/) — "Implementing the Token Bucket Class" and "Adding Per-User Rate Limiting Middleware"
  Done: you can find the lines in its class that use the wrong clock.

### Build
- **Bounded blocking queue** — You write the classic concurrency question with only `threading.Lock` and `Condition`.
  1. Write `put(item, timeout)` and `get(timeout)` for a queue with at most 10 items. They wait, and raise `TimeoutError` if it takes too long.
  2. Write `close()`, which wakes everybody. Afterwards `put` fails, but `get` still empties the queue.
  3. Test with 4 producers, 4 consumers and the numbers 0 to 99,999.
  4. Change `while` to `if`, and run it again.
  Done: each number arrives exactly once. With `if`, you see `IndexError` from the empty queue, or more than 10 items.
- **Pub/sub and limiter** — You build the two other favourites of this round, and test them under pressure.
  1. Write `subscribe(function)`, `publish(message)` and `close()`. Each subscriber has a thread and a queue of 10, and drops the oldest.
  2. Publish 1,000 messages, one per millisecond, to a fast subscriber and one that sleeps 1 second per message.
  3. Write a token bucket per key: 100 tokens, 10 more per second, and a clock that you pass in.
  4. Let 50 threads ask 20 times each for one key. Move the clock 3 seconds, and repeat.
  Done: the publisher needs about 2 seconds. The fast one gets all, the slow one about 12. The bucket allows exactly 100, then 30.

### Prove
- Q: Why must `wait()` sit in a while loop?
  A: Waking up only means "look again". Another thread may have taken the item, or several woke up for one item, or a thread woke without a reason. I check again while I hold the lock, so none of this matters.
- Q: `notify()` or `notify_all()`?
  A: `notify` is enough if any waiting thread can use the change, and one item serves one thread. I use `notify_all` if threads wait for different things, and when closing. It is safer, but wakes some for nothing.
- Q: How would you shut down workers without losing queued items?
  A: First I accept nothing new. Then I set a closed flag and wake everybody. `get` ends only when the queue is closed and empty. I join the threads with a timeout, and report what is left.

### Read
- [queue.py (CPython)](https://github.com/python/cpython/blob/main/Lib/queue.py) — compare your queue with the real one

