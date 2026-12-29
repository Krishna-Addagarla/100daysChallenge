# Phase: Distributed Systems
Outcome: You can reason about consistency, ordering, consensus and messaging under failure, and choose the cheapest guarantee that keeps a product correct.

## Day 35: CAP, PACELC and Consistency Models
Goal: State which consistency model each feature needs, using an example of what a user would see if it were weaker.
Time: 70 minutes

### Learn
- **CAP stated correctly** — When a network partition separates nodes, a system must either refuse some requests (consistent) or answer with possibly old data (available). Partitions are not optional, so "choose two of three" misleads. CAP's consistency means linearizability, and its availability means every live node answers. Apply it per operation, not per company.
- **PACELC** — If Partition, choose Availability or Consistency; Else, choose Latency or Consistency. The second half matters every day: confirming a write in another region costs a round trip even when nothing is broken. Dynamo-style systems lean PA/EL; Spanner is PC/EC. Use this to justify asynchronous replication for a social feed.
- **Linearizable versus sequential** — Linearizable: the system acts like one copy, and once a write completes every later read, by real time, sees it. Sequential: everyone sees one common order, but it may lag real time. Locks, unique names and leader election need linearizable. Do not confuse it with serializable, which is about transactions.
- **Causal and session guarantees** — Causal: if a reply was written after seeing a comment, nobody sees the reply first; unrelated events may differ in order. Session guarantees give one user read-your-writes and monotonic reads (time never goes backwards). These cover many product needs at far lower cost than linearizability.
- **Eventual consistency honestly** — Copies agree if updates stop and communication works, but it gives no time limit and no promise about intermediate states. Always add: how stale (for example p99 under 2 seconds), how conflicts resolve, and what the user sees. Mistake: saying "eventual is fine" for stock, permissions or money.

### Build
- **Consistency table for a marketplace** — For login permission change, seller price edit, stock decrement, product review, view counter and chat, list the needed model, the visible bug if weaker, the mechanism (leader read, log position, transaction, asynchronous) and the behaviour during a region partition. Acceptance: at least two operations choose availability and two choose consistency, with user-level reasons.

### Prove
- Q: Is a database that is CP unavailable during a partition?
  A: Not completely. The side with a majority continues; the minority side refuses operations that would break linearizability. Clients that can reach only the minority see errors. The practical impact depends on how quickly leadership moves and whether clients can route to the majority.
- Q: What is the difference between linearizable and serializable?
  A: Linearizability concerns single objects and real time: after a write finishes, later reads see it. Serializability concerns multi-object transactions: the result equals some serial order, which need not match real time. Strict serializability provides both, as Spanner does.
- Q: A user blocks someone, then posts a photo. Which guarantee matters?
  A: The block must take effect before the photo becomes visible, which is causal ordering across two objects. If the photo replicates first, the blocked person may see it. Check permission at a consistent source, or attach a version so readers wait until that block is known.

### Read
- [Jepsen: Consistency models](https://jepsen.io/consistency/models) — Clickable map of all models
- [Martin Kleppmann: Please stop calling databases CP or AP](https://martin.kleppmann.com/2015/05/11/please-stop-calling-databases-cp-or-ap.html) — Fixes common CAP mistakes
- [Eventually Consistent - Revisited](https://www.allthingsdistributed.com/2008/12/eventually_consistent.html) — Session guarantees explained

## Day 36: Clocks and Ordering Events
Goal: Decide which kind of clock orders events in a system, and spot designs where clock error loses data.
Time: 70 minutes

### Learn
- **Physical clocks lie** — Quartz clocks drift, and NTP synchronisation over the internet typically leaves errors of milliseconds or more. Wall clocks can jump backwards. Use the monotonic clock for durations and timeouts, and wall time only for showing dates. Last-write-wins with a fast clock lets one server's old value defeat newer ones.
- **Happened-before** — Event a happened before b if they are in one process in that order, or a is a send and b its receipt, or through a chain. Otherwise they are concurrent: neither could have influenced the other. Most ordering questions really need this relation, not exact time.
- **Lamport clocks** — Each process keeps a counter: add 1 per event, attach it to messages, and on receipt set to max(local, received) + 1. If a happened before b, then L(a) < L(b). The reverse is false: a smaller number does not prove causality. Add process ID to break ties and get a total order.
- **Vector clocks** — One counter per process, merged by taking maximum per position. If every position of V(a) is less than or equal to V(b), and at least one is smaller, a happened before b; mixed results mean concurrent. This detects conflicts exactly, but size grows with the number of writers, so systems track replicas instead of clients and prune carefully.
- **Hybrid clocks and TrueTime** — Hybrid logical clocks combine wall time with a counter: close to real time and causally ordered; used by CockroachDB. Spanner's TrueTime returns an interval with bounded error using GPS and atomic clocks; a commit waits out the uncertainty so timestamps reflect real order. Smaller uncertainty means shorter wait.

### Build
- **Clock simulator** — In Python simulate three processes exchanging random messages. Stamp events with skewed wall time, Lamport and vector clocks. Using the true causality graph, count pairs wrongly ordered by wall time, and concurrent pairs that Lamport appears to order. Acceptance: vector clocks classify every pair correctly, and you can point to one example of each error.

### Prove
- Q: Two servers log events at 10:00:00.005 and 10:00:00.010. Which came first?
  A: You cannot know. The five-millisecond difference may be smaller than clock error between servers. If one event caused the other through a message, use a trace, Lamport or vector stamp. For a definite order, send both through a single sequencer such as one log partition.
- Q: Why do lease timeouts use a monotonic clock?
  A: A wall clock can jump forward or back when synchronised, so a lease might end early or appear valid too long. Monotonic time only increases on that machine, making durations trustworthy. It cannot be compared between machines, so send durations rather than monotonic timestamps.
- Q: Why does Spanner wait before confirming a commit?
  A: It chooses a timestamp at the upper edge of clock uncertainty and waits until that time has certainly passed everywhere. Then any transaction starting later receives a larger timestamp, giving real-time order without contacting all nodes. The latency cost depends on how small the uncertainty is.

### Read
- [Time, Clocks, and the Ordering of Events in a Distributed System](https://lamport.azurewebsites.net/pubs/time-clocks.pdf) — Lamport's classic paper
- [Spanner, TrueTime and the CAP Theorem](https://research.google/pubs/spanner-truetime-and-the-cap-theorem/) — Eric Brewer's explanation

## Day 37: Failure Detection and Gossip
Goal: Design failure detection that finds dead nodes quickly without removing nodes that are only slow.
Time: 65 minutes

### Learn
- **Slow and dead look identical** — In an asynchronous network a missing reply may mean crash, lost packet, long garbage collection or overload. No timeout is perfect: short means false alarms and unnecessary failovers, long means slow recovery. So design the reaction to be safe even if the suspected node is still running.
- **Heartbeats and phi accrual** — Fixed rule: declare failure after 3 missed heartbeats at 1 s gaps. Phi accrual instead learns the usual arrival pattern and outputs a suspicion level, so thresholds adapt to network conditions; Cassandra uses it. One monitor for 5,000 nodes becomes a bottleneck, and its own bad network can condemn healthy nodes.
- **Gossip spreading** — Each second a node exchanges state with a few random peers. Information reaches N nodes in around log N rounds, with constant load per node and no central point. The price: nodes temporarily disagree on membership. Each state entry carries a version (and restart generation), so newer information wins.
- **SWIM protocol** — A node pings one random peer; without reply it asks k others to ping it, avoiding blame for one bad link. Then it marks the peer "suspect" and gossips that; the peer can deny it by raising its incarnation number. Only after a delay is it declared dead. Used in Consul's Serf.
- **Partial and grey failures** — A disk ten times slower or a node reachable by only some peers still sends heartbeats. Check real work, such as success rate and latency measured by callers, not only "process is alive". Remove outliers but limit the share removed, or a common problem would eject the whole fleet.

### Build
- **Gossip and SWIM simulation** — In Python simulate 200 nodes with 5% message loss. Kill one node and pause another for 3 seconds. Compare direct ping only with ping plus 3 indirect probes and suspicion. Deliver rounds until 99% know of the death, count of false deaths, and messages per node, for at least 20 runs each.

### Prove
- Q: How quickly should you declare a database leader dead?
  A: Balance downtime against unnecessary failover. Several missed heartbeats over some seconds is common, longer than normal pauses. Safety must not depend on the choice: promotion needs a majority and the old leader must be fenced, so a wrong suspicion costs brief disruption, not data.
- Q: When would you not use gossip?
  A: When all nodes must agree at once, such as choosing one leader or owner. Gossip gives eventually shared information, so two nodes may act on different views. Use consensus for decisions, and gossip for spreading health and membership hints across large clusters.
- Q: A node passes health checks, but its requests time out. What is happening?
  A: A grey failure: the health path works while the real path has a bad disk, exhausted pool or partial network fault. Use caller-side error and latency data, or checks that perform representative work, then eject it temporarily with a limit on ejected nodes.

### Read
- [SWIM: Scalable Weakly-consistent Infection-style Process Group Membership](https://www.cs.cornell.edu/projects/Quicksilver/public_pdfs/SWIM.pdf) — The original paper
- [Gray Failure: The Achilles' Heel of Cloud-Scale Systems](https://www.microsoft.com/en-us/research/publication/gray-failure-achilles-heel-cloud-scale-systems/) — Why health checks miss problems

## Day 38: Raft 1 - Elections and Log Replication
Goal: Walk through a Raft election and a replicated write by hand, including a leader crash in the middle.
Time: 75 minutes

### Learn
- **The replicated state machine idea** — If all nodes apply the same commands in the same order, they reach the same state. Consensus is agreement on that log. A majority of 2f+1 nodes tolerates f failures: 3 tolerate 1, 5 tolerate 2. Four tolerate only 1, with a bigger quorum, so odd sizes are preferred. Multi-Paxos gives the same result; Raft was designed to be easier to understand. Both assume nodes may crash but never lie.
- **Terms and roles** — A node is follower, candidate or leader. Time is divided into numbered terms, each with at most one leader. A node seeing a higher term immediately updates and steps down; messages with lower terms are rejected. Terms act as a logical clock that exposes outdated leaders.
- **Leader election** — A follower hearing nothing within a random timeout (paper suggests 150-300 ms) raises its term, votes for itself and asks others. Each node votes once per term, and stores the vote on disk before replying. A majority wins. Randomness makes repeated split votes unlikely. Forgetting to persist the vote allows two leaders.
- **Log replication and commit** — The leader appends the command, sends AppendEntries with the previous entry's index and term, and commits once a majority store it, then applies and replies. Followers reject if the previous entry does not match; the leader steps back until logs agree, then overwrites the follower's conflicting tail.
- **What the client experiences** — A write costs one round trip to a majority plus disk flush, so spreading nodes over distant regions makes writes slow. The slowest minority does not matter. If the leader dies after commit but before replying, the client does not know the outcome, so commands need a client ID and sequence number for deduplication.

### Build
- **Raft election in Python** — Simulate 5 nodes with an event queue: terms, votes, random timeouts, heartbeats and controllable partitions. Acceptance: never more than one leader per term in 1,000 random runs (a split vote leaves a term with none); a leader in a minority partition cannot get replies from a majority, so it could not commit; after healing it steps down. Print one readable timeline of a crash and re-election, and measure average election time.

### Prove
- Q: Why does Raft need a majority and not just two copies?
  A: Any two majorities share at least one node. So a new leader's voters include someone who has every committed entry, and two leaders cannot both win the same term. With only "any two of five", separate pairs could make conflicting decisions.
- Q: A leader is cut off with one follower out of five nodes. What happens to its writes?
  A: It can append them locally but reaches only two copies, so none commit, and clients time out. The other three elect a leader in a higher term. When the network heals, the old leader steps down and its uncommitted entries are overwritten.
- Q: Does adding nodes to a Raft cluster make writes faster?
  A: No. Every write goes through one leader, which sends to more followers and needs a larger majority. More nodes increase failure tolerance only. For write throughput, split data into many independent Raft groups, each with its own leader spread across machines.

### Read
- [In Search of an Understandable Consensus Algorithm](https://raft.github.io/raft.pdf) — Read sections 5.1 to 5.3 today
- [The Secret Lives of Data: Raft](https://thesecretlivesofdata.com/raft/) — Visual walkthrough
- [Raft visualisation](https://raft.github.io/) — Play with crashes and timeouts

## Day 39: Raft 2 - Safety, Membership, etcd and ZooKeeper
Goal: Explain the subtle Raft safety rules and use a coordination service correctly in a design.
Time: 75 minutes

### Learn
- **Election restriction** — A node refuses to vote for a candidate whose log is less up to date: compare last entry's term first, then length. Since a committed entry is on a majority, any winner must already hold it, so data flows only from leader to followers. Longer log alone is not enough; term comes first.
- **Commit rule for old terms** — A leader must not count copies to commit an entry from an earlier term: figure 8 of the paper shows such an entry could still be overwritten. It commits an entry of its own term, which commits all before it. Hence new leaders often write an empty entry immediately.
- **Linearizable reads** — A leader may have been replaced without knowing, so reading its local state can be stale. ReadIndex confirms leadership with a heartbeat round first; a leader lease avoids that trip but relies on limited clock drift. Followers can serve reads by asking the leader for its commit index and waiting to reach it.
- **Snapshots and membership change** — The log cannot grow forever, so save a state snapshot and drop earlier entries; a far-behind follower receives the snapshot. Changing members directly from old to new could create two separate majorities. Change one server at a time or use joint consensus. Let a new node catch up as non-voter first.
- **Using etcd and ZooKeeper** — They hold small, critical data: configuration, leader election, membership. Features: atomic compare, watches, and leases or temporary nodes that vanish when the client dies. Every write is a consensus round, so do not store user data or queues there. If it is down, services should continue with the last known configuration.

### Build
- **Leader election with etcd or a mock** — Run etcd in Docker, or write a small in-memory lease store with compare-and-set. Start three workers that campaign using a lease; only the leader does work. Kill it, then pause it longer than the lease and resume. Deliver takeover times, and evidence of the moment two workers both believe they lead.

### Prove
- Q: Why must a new Raft leader write an entry in its own term?
  A: It cannot safely declare old-term entries committed by counting copies. Committing one entry from the current term indirectly commits everything before it. A no-op entry achieves this immediately, so the leader learns its true commit position and can serve linearizable reads.
- Q: Should user sessions be stored in etcd?
  A: No. Each write needs a disk flush on a majority and all data is copied to every node, so it suits small, rarely changed data. Sessions change often and can be recreated. Use Redis or a database, and keep etcd for coordination.
- Q: Your etcd cluster loses quorum. What should happen to the services depending on it?
  A: Existing traffic should continue from cached configuration and membership. New leader elections, deployments and configuration changes stop. Leaders whose leases cannot be renewed must stop exclusive work. If everything fails immediately, the dependency was placed wrongly in the request path.

### Read
- [Raft paper](https://raft.github.io/raft.pdf) — Sections 5.4, 6, 7 and 8 today
- [etcd: Data model and guarantees](https://etcd.io/docs/v3.5/learning/api_guarantees/) — What reads and watches promise
- [ZooKeeper: Recipes](https://zookeeper.apache.org/doc/r3.9.4/recipes.html) — Locks, queues and elections

## Day 40: Distributed Locks, Leases and Fencing
Goal: Say when a distributed lock is safe, and make it safe with fencing tokens when correctness depends on it.
Time: 65 minutes

### Learn
- **Efficiency or correctness** — First ask what happens if two clients hold the lock. If it only repeats work, such as refreshing a cache, a simple Redis lock is fine. If it corrupts data or charges twice, the lock alone is not enough and the protected resource must also check. Interviewers want this distinction first.
- **Redis lock done properly** — SET lock value NX PX 10000 creates it only if absent with expiry. The value is random, and release uses a script that deletes only if the value matches; otherwise a slow client deletes someone else's lock. Failover may lose the lock because replication is asynchronous, so two clients can hold it.
- **Leases and the pause problem** — A lease is a lock that expires, preventing a dead client from blocking forever. But a client may check the lease, pause for 15 seconds in garbage collection, then write after another client took over. Checking just before writing cannot close this gap, since the pause can come after the check.
- **Fencing tokens** — The lock service gives a number that increases with each grant. The client sends it with every write; storage remembers the highest seen and rejects lower ones. So the paused client with token 33 fails after 34 has written. This requires the resource to support the check, such as a conditional update on a token column.
- **Avoid the lock** — Often better: a unique constraint, an atomic conditional update, a version check, or sending all work for one key to a single partition consumer. These have fewer failure modes. If you need a lock, hold it briefly, choose narrow keys, and limit waiting time.

### Build
- **Break a lease, then fence it** — In Python build a lock service with 2-second leases and a storage object. Client A takes the lock, sleeps 3 seconds, then writes; client B acquires and writes in between. Show the corrupted final value. Add tokens and make storage reject the stale write. Deliver both timelines and an SQL UPDATE implementing the check.

### Prove
- Q: Is Redlock safe for guarding a payment?
  A: Do not rely on it. It depends on timing assumptions about clocks, pauses and delay, and gives no increasing fencing token. For payment, use an idempotency key under a unique constraint, plus a conditional state change in the database. A lock may reduce duplicate work but not guarantee correctness.
- Q: How long should a lease last?
  A: Longer than usual work and pauses, short enough that recovery after a crash is acceptable. Renew at around one third of its duration, and stop work if renewal fails. Even with good values two holders can overlap, so use fencing when overlap would be harmful.
- Q: How would you make sure a cron job runs once across ten servers?
  A: Insert a row with (job_name, scheduled_time) under a unique constraint; the winner runs it. Record progress and a lease so another can take over after a crash. As a takeover may repeat part of the job, the job itself must be idempotent.

### Read
- [Martin Kleppmann: How to do distributed locking](https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html) — Fencing tokens explained
- [Redis: Distributed Locks](https://redis.io/docs/latest/develop/clients/patterns/distributed-locks/) — The Redlock description
- [The Chubby lock service](https://research.google/pubs/the-chubby-lock-service-for-loosely-coupled-distributed-systems/) — Google's lease and sequencer design

## Day 41: Distributed Transactions - 2PC, Sagas and TCC
Goal: Coordinate a change across several services and show the state after any step fails.
Time: 75 minutes

### Learn
- **Two-phase commit** — Phase 1: the coordinator asks everyone to prepare; each writes to disk and promises it can commit. Phase 2: commit if all agreed. If the coordinator crashes after prepare, participants hold locks and cannot decide alone: 2PC blocks. Acceptable inside one database with a replicated coordinator; poor between independent services.
- **Saga** — Split work into local transactions, each with a compensating action: reserve stock, charge card, create shipment; on failure, refund and release. There is no isolation, so others see intermediate states; model them openly as PENDING. Compensation is a new business action, not an undo: an email cannot be unsent.
- **Orchestration versus choreography** — Orchestration: one component stores the state and commands each step, so progress is visible and testable. Choreography: services react to each other's events; loosely coupled at first but hard to follow after three or four steps. For money or order flows, choose orchestration and state that reason.
- **Step order and the pivot** — Put steps that can fail and be reversed first, then the pivot (point of no return), then steps which can only be retried until they succeed. Example: validate and reserve, then capture payment, then confirm and notify. Badly ordered sagas require compensation for things that cannot be compensated.
- **Try-Confirm-Cancel** — Each service first reserves (try), then confirms or cancels. Money is moved to a hold, seats are blocked. It gives better isolation than a saga because others see the reservation. It needs expiry for abandoned tries, and confirm and cancel must be idempotent and handle a cancel arriving before its try.

### Build
- **Order saga with crash tests** — In Python with SQLite write an orchestrator for reserve, charge, ship, storing state after every step. Inject failure before and after each step, restart, and resume. Acceptance: for all six crash points the final result is either fully completed or fully compensated, with no double charge. Draw the state machine, including the compensation-failed state.

### Prove
- Q: The refund step of a saga keeps failing. What now?
  A: Compensations must be idempotent and retried with backoff, as they need to succeed eventually. After a limit, move the saga to a visible failed state, alert people and give them a tool. Never drop it silently: money is in the wrong place.
- Q: Charge request timed out. Was the customer charged?
  A: Unknown, so neither assume failure nor charge again blindly. Retry with the same idempotency key, or query the provider by your reference. Keep the order in PAYMENT_UNKNOWN until settled, and use the provider's webhook and daily reconciliation as further checks.
- Q: Why not use 2PC across Stripe and your database?
  A: The external provider does not offer prepare and commit to your coordinator, and you would hold database locks during internet calls. Use authorise and capture as a reservation pattern, idempotency keys, local transactions with an outbox, and reconciliation to find differences.

### Read
- [Sagas (1987)](https://www.cs.cornell.edu/andru/cs711/2002fa/reading/sagas.pdf) — Original paper by Garcia-Molina and Salem
- [microservices.io: Saga pattern](https://microservices.io/patterns/data/saga.html) — Orchestration and choreography examples
- [Azure Architecture Center: Compensating Transaction](https://learn.microsoft.com/en-us/azure/architecture/patterns/compensating-transaction) — Practical issues

## Day 42: Outbox, CDC, Idempotency and "Exactly Once"
Goal: Publish events and process them so that crashes cause neither lost nor doubled effects.
Time: 75 minutes

### Learn
- **The dual-write problem** — Saving an order and then publishing an event are two systems with no shared transaction. A crash between them saves the order but never tells anyone; publishing first announces an order that may not exist. A retry in memory does not help after a crash. This bug hides in many interview diagrams.
- **Transactional outbox** — In the same database transaction, insert the order and a row in an outbox table. A relay reads unsent rows, publishes and marks them sent. A crash between publish and mark sends again, so delivery is at least once. Preserve order per entity and delete old rows, as this table grows quickly.
- **Change data capture** — Tools such as Debezium read the database log and emit each committed change, without polling or changing app code. But raw table changes expose your internal schema; combine CDC with an outbox to publish deliberate events. If the consumer stops, PostgreSQL keeps log files for its replication slot and can fill the disk.
- **Idempotent consumers** — Record processed message IDs in the same transaction as the effect: insert into processed(id) with a unique key, then change data; a duplicate insert fails and is skipped. Alternatives: conditional state change, or versioned upsert. "Check Redis, do work, then set Redis" leaves gaps where crashes duplicate or lose work.
- **Exactly-once effect** — Networks cannot guarantee exactly one delivery: a lost acknowledgement forces a choice between resend and give up. Combine at-least-once delivery with idempotent or transactional processing for an exactly-once effect. Kafka's guarantee covers reading and writing within Kafka; an email or external API call is outside it.

### Build
- **Outbox with crash injection** — In Python and SQLite write create_order plus outbox, a relay and a consumer updating a balance. Randomly crash (raise) between every pair of operations and restart, for 1,000 orders. Acceptance: every order affects balance exactly once. Then remove deduplication and later the outbox, and report how many duplicates and losses appear.

### Prove
- Q: How long should you keep processed message IDs?
  A: Longer than any possible redelivery: broker retention, retry delays, dead-letter replays and manual reprocessing. If that is too large, use per-entity versions, where any event at or below the current version is ignored, so storage grows with entities rather than messages.
- Q: Does outbox guarantee that consumers see events in order?
  A: Only if every part preserves it. The relay must read in commit-consistent order, use the entity ID as partition key, and not publish later events while an earlier one fails. Consumers must process each key serially. Including a version lets them detect gaps.
- Q: How do you make sending an email idempotent?
  A: You cannot fully, because the send and your record are not one transaction. Store a sending record with a unique key first, pass an idempotency key if the provider supports it, and choose: a rare duplicate for receipts, or a rare miss for marketing.

### Read
- [microservices.io: Transactional outbox](https://microservices.io/patterns/data/transactional-outbox.html) — Pattern and consequences
- [Debezium: Outbox Event Router](https://debezium.io/documentation/reference/stable/transformations/outbox-event-router.html) — CDC plus outbox
- [Pat Helland: Life beyond Distributed Transactions](https://queue.acm.org/detail.cfm?id=3025012) — Entities, messages and idempotence

## Day 43: Queues, Visibility Timeouts, DLQs and Backpressure
Goal: Design a worker queue that survives crashes, bad messages and overload, and know how its depth behaves.
Time: 65 minutes

### Learn
- **What a queue buys and costs** — It separates producer and consumer speed, absorbs bursts and lets either side fail for a while. Cost: results arrive later, duplicates appear, and debugging is harder. It does not create capacity: if arrivals exceed processing for hours, the backlog grows without limit. Do not queue work the user must see immediately.
- **Visibility timeout and acknowledgement** — A received message is hidden for, say, 30 s; if not acknowledged, it reappears. If work takes 45 s, a second worker gets it while the first still runs. Set timeout above p99 work time, extend it during long jobs, and acknowledge only after the effect is saved. Early acknowledgement loses work on crash.
- **Poison messages and DLQ** — A message that always crashes its worker is retried forever and may block others. After N attempts move it to a dead-letter queue with error and original data. Alert on it: a DLQ nobody watches is hidden data loss. Provide replay after a fix, at limited speed, through the same idempotent consumer.
- **Ordering and fairness** — Many workers on one queue break order even if the queue is first-in first-out. Use a group key: messages of one order are serial, different orders parallel. One customer uploading 1 million jobs delays everyone, so use queues per tenant or round-robin selection, and separate long from short jobs.
- **Backpressure and age** — Watch age of the oldest message, not only length: 10,000 messages may be one second or one hour of work. Autoscale on backlog divided by processing rate. When behind, limit producers, reject with 429, or drop outdated work. Adding workers may just move the overload to the database.

### Build
- **Queue on PostgreSQL or SQLite** — Implement enqueue, claim with visibility timeout, extend, acknowledge, retry with backoff and dead-letter. Run 5 workers on 1,000 jobs, where 1% always fail and workers randomly crash. Acceptance: every good job takes effect once, failing ones reach the DLQ after 3 attempts, and you report oldest age while arrivals double for 10 seconds.

### Prove
- Q: The queue has 2 million messages and is growing. What do you do?
  A: Compare arrival and processing rates to find whether producers surged or consumers slowed. Check errors and the downstream bottleneck before adding workers. Prioritise or drop expired messages, pause low-priority producers, and estimate drain time as backlog divided by spare processing rate.
- Q: SQS or RabbitMQ versus Kafka: when each?
  A: A task queue suits independent jobs with individual acknowledgement, delay, priority and per-message retry. Kafka suits ordered event streams read by several independent consumers, with replay and high throughput. In a normal Kafka consumer group, one stuck slow job delays its whole partition. Kafka 4.2 made share groups production-ready: many consumers share a partition and acknowledge messages one by one, but you give up ordering.
- Q: Why can't you just acknowledge first and process later?
  A: If the worker crashes after acknowledging, the queue has forgotten the message and the work is lost: at-most-once delivery. It is acceptable for replaceable data such as frequent metrics. For orders or payments, acknowledge after committing and make processing idempotent.

### Read
- [AWS SQS: Visibility timeout](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.html) — Exact behaviour
- [AWS Builders' Library: Avoiding insurmountable queue backlogs](https://aws.amazon.com/builders-library/avoiding-insurmountable-queue-backlogs/) — Priorities, age and fairness
- [RabbitMQ: Consumer acknowledgements](https://www.rabbitmq.com/docs/confirms) — Acknowledgements and prefetch

## Day 44: Kafka 1 - Log, Partitions, Replication and Consumer Groups
Goal: Explain where a Kafka message lives, how it is replicated and read, and how to choose partitions and keys.
Time: 75 minutes

### Learn
- **The log abstraction** — A topic is split into partitions, each an append-only file on disk where messages have increasing offsets. Reading does not delete: retention does, by time or size. So many consumer groups can read independently and replay from old offsets. Sequential I/O, page cache and batching give high throughput even on ordinary disks.
- **Keys and ordering** — hash(key) mod partitions selects the partition, and order holds only inside one partition. Use order_id when events of an order must stay ordered. Skewed keys create a hot partition. Adding partitions changes the mapping for existing keys, so order can break across the change; plan ahead or migrate to a new topic.
- **Replication and acks** — Each partition has a leader and followers; the in-sync replica set (ISR) are those keeping up. acks=1 may lose data if the leader dies; acks=all waits for the ISR. Use replication factor 3 with min.insync.replicas=2: one broker may fail without loss or write outage, two failures stop writes.
- **Consumer groups** — In a classic group each partition is read by one member, so 12 partitions allow at most 12 active consumers; others idle. Different groups each get all messages. The group commits its offset, meaning next to read. Commit after processing gives at-least-once, before gives at-most-once.
- **Sizing partitions** — Partitions needed = the maximum of target throughput / producer throughput per partition and target / consumer throughput per partition, plus growth. If a consumer handles 500 messages per second and peak is 10,000, start above 20. Too many partitions add metadata, open files and longer recovery. Measure your own per-partition rates.

### Build
- **Kafka in Docker** — Run a single-broker Kafka, create a 6-partition topic, and send 100,000 keyed events with Python. Run 1, 3, 6 and 8 consumers and record throughput and assigned partitions. Kill a consumer between processing and committing, and count duplicates. Acceptance: show per-key order holds, global order does not, and two consumers sit idle in the last case.

### Prove
- Q: You need strict ordering and high throughput. How does Kafka help?
  A: Find the smallest scope where order matters, such as one account, and use it as key. Events of an account stay in one partition, while different accounts run in parallel. Global ordering requires a single partition, limiting throughput to one leader and one consumer.
- Q: With acks=all, can Kafka still lose data?
  A: Yes, if min.insync.replicas is 1 and only the leader remains in sync, then its loss removes acknowledged data. Unclean leader election can also choose an outdated replica. Kafka also acknowledges before flushing to disk, so losing power on all in-sync replicas at once can lose data. Use three replicas, minimum two in sync, disable unclean election, and spread replicas over zones.
- Q: Consumers are lagging. Is adding consumers the answer?
  A: Only up to the number of partitions, and only if consumers are the bottleneck. First check slow database calls, batch size, a hot key or frequent rebalances. If all partitions are used, speed up each consumer through batching, or plan more partitions with key order in mind.

### Read
- [Apache Kafka: Design](https://kafka.apache.org/documentation/#design) — Persistence, replication and semantics
- [Confluent: Hands-free Kafka replication](https://www.confluent.io/blog/hands-free-kafka-replication-a-lesson-in-operational-simplicity/) — How in-sync replicas are decided

## Day 45: Kafka 2 - Transactions, Rebalancing, Compaction and Operations
Goal: Configure and operate Kafka consumers safely, and state the exact limits of its exactly-once support.
Time: 70 minutes

### Learn
- **Idempotent producer** — If an acknowledgement is lost, the producer resends. With idempotence enabled, the broker uses producer ID and sequence number per partition to discard the duplicate and keep order with several requests in flight. It covers retries within one producer session, not an application that calls send twice for the same event.
- **Transactions** — For consume-transform-produce, output messages and input offsets commit together; readers with isolation.level=read_committed ignore aborted ones. The transactional ID lets a restarted producer fence off its old copy. Adds latency and holds back readers until commit. It does not include your PostgreSQL: there, store offset and result in one database transaction.
- **Rebalancing** — When a member joins, leaves or takes longer than max.poll.interval.ms between polls, partitions are reassigned. The old eager style stops everyone; cooperative assignment moves only what is necessary. Slow processing causes repeated rebalances: reduce batch size or process outside the poll loop. Static membership avoids rebalances during quick restarts.
- **Log compaction** — A compacted topic keeps at least the latest value for each key, so a new service can rebuild current state from it: profiles, configuration, changelogs. A null value (tombstone) deletes the key after a delay. Compaction runs in background, so duplicates still appear while reading; do not expect exactly one record per key.
- **Retry topics and schema change** — A bad message blocks its partition. Send it to a retry topic with delay, then dead-letter, accepting broken order for that key, or pause the key if order is vital. Use a schema registry with compatibility checks: with backward compatibility, upgrade consumers first, since new readers can read old data.

### Build
- **Safe consumer lab** — Using yesterday's Kafka, write a consumer that stores results and offsets in SQLite in one transaction and seeks to the stored offset at start. Crash it randomly 20 times during 50,000 messages. Acceptance: totals match exactly. Then send one malformed message, show the partition blocked, add a dead-letter topic, and trigger a rebalance with a deliberately slow handler.

### Prove
- Q: The team says "we use Kafka exactly-once, so payments cannot be doubled". Do you agree?
  A: No. Kafka transactions cover offsets and messages inside Kafka. Calling a payment provider is outside, so a crash after the call but before commit repeats it. Use a stable idempotency key derived from the event and store the outcome, regardless of Kafka settings.
- Q: Your consumer group rebalances every few minutes. Why?
  A: Often processing a batch exceeds the maximum poll interval, so the member is considered dead, rejoins and repeats. Other causes are missed heartbeats, restarts or autoscaling. Lower records per poll, speed up handling, use cooperative assignment and static membership, and avoid scaling on noisy signals.
- Q: How do you reprocess last week's data after fixing a bug?
  A: If retention still holds it, start a new consumer group from the old timestamp, writing to a new table or version, compare, then switch readers. This avoids mixing old and corrected results. Disable side effects such as email, and limit speed to protect downstream systems.

### Read
- [Confluent: Exactly-once semantics in Apache Kafka](https://www.confluent.io/blog/exactly-once-semantics-are-possible-heres-how-apache-kafka-does-it/) — How idempotence and transactions work
- [Uber: Reliable reprocessing and dead letter queues with Kafka](https://www.uber.com/blog/reliable-reprocessing/) — Retry topic design
- [Apache Kafka: Compaction](https://kafka.apache.org/documentation/#compaction) — Exact guarantees

## Day 46: Stream Processing
Goal: Calculate correct windowed results from late and out-of-order events, and recover state after a crash.
Time: 75 minutes

### Learn
- **Event time versus processing time** — A phone offline in a train sends clicks ten minutes later. Grouping by arrival puts them in the wrong minute, and replaying old data gives different answers each time. Use the event's own timestamp for business metrics, while guarding against wrong device clocks. Processing time is fine for monitoring the system itself.
- **Windows** — Tumbling: fixed, no overlap, such as each minute. Sliding (hopping): last 5 minutes updated every minute, so an event belongs to five windows and state grows. Session: closes after a gap of inactivity, and a late event may merge two sessions. Choose from the business question, then calculate state size.
- **Watermarks and lateness** — A watermark claims "events up to time T have probably arrived", for example maximum seen time minus 30 s. When it passes the window end, emit. Later events are dropped, sent aside or cause a correction. Longer wait: more complete but slower. An idle partition can freeze the watermark, so mark it idle.
- **State and checkpoints** — Operators hold counters and joins in local memory or RocksDB. Flink sends barriers through the stream; when an operator has received them it saves its state, producing one consistent snapshot with source offsets. After a crash, all return to that snapshot and replay. Results outside need idempotent or transactional sinks.
- **Joins and skew** — Joining clicks with impressions requires keeping one side for the allowed gap, so limit time or state never stops growing. Enriching from a table needs the version valid at event time. One popular key overloads a single task: pre-aggregate with random suffix, then combine. Backpressure moves upstream and appears as Kafka lag.

### Build
- **Windowed counter with watermark** — In Python write a processor counting clicks per ad per minute by event time, with 30 s bounded lateness, side output and checkpoint of state plus offset to a file. Feed 100,000 events, 10% delayed up to 60 s. Acceptance: crash and resume gives the same result as no crash; report dropped percentage for 10, 30 and 60 s lateness.

### Prove
- Q: How do you choose the allowed lateness?
  A: Measure the distribution of arrival time minus event time and choose how much completeness the consumer needs, for example 99.5% within one minute. Emit early for dashboards, correct later through updates, and use a daily batch for billing. More waiting also increases stored state.
- Q: What is the difference between a checkpoint and committing a Kafka offset?
  A: An offset records only the reading position. A checkpoint stores offsets together with all operator state at one consistent point. If you restore only offsets, counters in memory are lost or events counted twice, because state and position no longer agree.
- Q: When is stream processing the wrong choice?
  A: When hourly or daily results satisfy the user. Streams bring state, lateness, continuous operation and difficult reprocessing. A scheduled SQL job is cheaper and easier to correct. Choose streaming when acting within seconds has value, such as fraud blocking, live dashboards or alerts.

### Read
- [Tyler Akidau: Streaming 101](https://www.oreilly.com/radar/the-world-beyond-batch-streaming-101/) — Event time and windows explained
- [Apache Flink: Timely stream processing](https://nightlies.apache.org/flink/flink-docs-stable/docs/concepts/time/) — Watermarks and lateness
- [Apache Flink: Stateful stream processing](https://nightlies.apache.org/flink/flink-docs-stable/docs/concepts/stateful-stream-processing/) — Barriers and checkpoints

## Day 47: Batch, Lakehouse, Lambda and Kappa
Goal: Design a data platform that gives daily correct results and can be re-run safely after a bug.
Time: 70 minutes

### Learn
- **MapReduce and the shuffle** — Map emits key-value pairs where the data lives; shuffle moves equal keys to the same reducer; reduce combines. The shuffle writes and transfers most data, so it dominates cost. Combine locally first. Failed tasks simply run again because inputs never change: the lesson still used by every modern engine.
- **Spark execution** — A job becomes stages separated by shuffles, each with one task per partition; results stay in memory when possible. If a small table fits memory, broadcast it to avoid shuffling the large one. One task running far longer than others means key skew: split the hot key by adding a random suffix.
- **Lake and lakehouse** — A lake is cheap files in object storage: flexible, but readers may see half-written data. Table formats such as Iceberg and Delta add a metadata log, giving atomic commits, schema change, time travel and safe concurrent writes. Regularly merge small files and delete old snapshots, or planning and cost grow.
- **Idempotent, backfillable jobs** — A job should take a date parameter and replace that date's partition atomically, not append. Then a retry does not double revenue, and correcting a bug means running past dates again. Avoid now() inside logic. Check row counts, nulls and totals before publishing; wrong data with a green status is worse than failure.
- **Lambda versus Kappa** — Lambda runs a fast stream and an accurate batch, merging at query time: robust, but the same logic exists twice and drifts apart. Kappa uses only a stream and replays the log for corrections: one codebase, needs long retention and enough speed to replay. Engines running the same code in both modes reduce the difference.

### Build
- **Re-runnable daily pipeline** — In Python with DuckDB, read raw JSON events, write a cleaned Parquet partition by event date, then a daily revenue table. Write to temporary location, validate, then swap. Acceptance: running a day three times gives identical totals; late events trigger a correct re-run; an injected bug is fixed by backfilling 7 days with one command.

### Prove
- Q: The nightly job ran twice and revenue doubled. How do you prevent this?
  A: Make output replace a defined partition or merge by a unique event key, never blind append. Commit atomically so readers see old or new, not partial results. Add checks comparing totals with the source, and stop publishing when they differ beyond a tolerance.
- Q: A Spark job has 199 tasks finished and one running for an hour. Why?
  A: Probably data skew: one key, such as null or a huge customer, sends most rows to a single task. Filter meaningless keys, broadcast the smaller table, or salt the hot key and aggregate in two steps. More machines will not help one task.
- Q: Do you need both batch and streaming for ad reporting?
  A: Possibly: advertisers want live numbers, while billing requires completeness and fraud filtering. Use streaming for preliminary counts and a daily batch over raw events as the final figure. Label them clearly and monitor differences, which also exposes stream bugs.

### Read
- [MapReduce: Simplified Data Processing on Large Clusters](https://research.google/pubs/mapreduce-simplified-data-processing-on-large-clusters/) — The original paper
- [Jay Kreps: Questioning the Lambda Architecture](https://www.oreilly.com/radar/questioning-the-lambda-architecture/) — The argument for Kappa
- [Apache Iceberg: Table spec](https://iceberg.apache.org/spec/) — How snapshots make files behave like tables

## Day 48: Papers - GFS, Bigtable and Spanner
Goal: Summarise three classic papers as problem, key idea and trade-off, and reuse their ideas in interviews.
Time: 85 minutes

### Learn
- **How to read a systems paper** — Pass one, 10 minutes: abstract, introduction, figures, conclusion. Pass two: design section, asking what is assumed about workload and failure. Pass three: only parts you will use. Write five lines: problem, assumption, key idea, cost, what is different today. Do not get lost in evaluation graphs.
- **GFS** — Assumes huge files, mostly appends, and constant machine failure. One master keeps metadata in memory; data flows directly between clients and chunkservers holding 64 MB chunks with three copies. A lease chooses the primary that orders changes. Weakness: a single master limits file count, and record append may leave duplicates that readers must handle.
- **Bigtable** — A sorted map: (row, column, timestamp) to value. Tables split into tablets by row range; each tablet is served by one server while files live in GFS and coordination in Chubby. So servers can move quickly without copying data. Row key design decides everything: reversed domain com.example keeps one site's pages together.
- **Spanner** — Data splits into groups, each replicated with Paxos across zones; transactions across groups use 2PC where each participant is a replicated group, so a crash of one machine does not block. TrueTime gives ordered timestamps, allowing consistent snapshot reads without locks. Cost: cross-region write latency and special clock infrastructure.
- **Patterns to reuse** — Separate metadata from data flow; keep the coordinator out of the data path; leases for ownership; immutable files plus log; many small partitions for quick recovery; compute separated from storage. In an interview explain the idea and reason, not only the name: "clients fetch bytes directly, so metadata never becomes the bandwidth bottleneck".

### Build
- **One-page comparison** — For the three papers fill a table: data model, unit of partition, who assigns it, replication method, consistency for a single row and for many rows, failure of the coordinator, and biggest limit. Then draw a write path for each in under 8 boxes. Acceptance: explain each drawing aloud in 2 minutes without the paper.

### Prove
- Q: Why did GFS use 64 MB chunks, and what was the downside?
  A: Large chunks reduce metadata, letting the master keep it in memory, and reduce client requests for sequential reads. The downside is small files: one popular single-chunk file creates a hotspot on its few servers, and many small files still use up metadata memory.
- Q: Does Spanner break the CAP theorem?
  A: No. During a partition it chooses consistency, and the minority side cannot write. Google describes it as effectively available because its private network makes partitions rare enough that they are not the main cause of outages. The theorem still applies.
- Q: Bigtable keeps each tablet on only one server. Is that a single point of failure?
  A: For a short time that tablet is unavailable, but its data and log are replicated in the file system. The master assigns it to another server, which replays the log. Only one owner per tablet simplifies strong single-row consistency, at the cost of a brief pause.

### Read
- [The Google File System](https://research.google/pubs/the-google-file-system/) — Focus on sections 2 and 3
- [Bigtable](https://research.google/pubs/bigtable-a-distributed-storage-system-for-structured-data/) — Focus on sections 2, 5 and 6
- [Spanner: Google's Globally-Distributed Database](https://research.google/pubs/spanner-googles-globally-distributed-database-2/) — Focus on sections 3 and 4

## Day 49: Services - Monolith, Microservices, Gateway, Mesh, CQRS and Event Sourcing
Goal: Decide service boundaries and communication style, and reject complexity a product does not need.
Time: 75 minutes

### Learn
- **Monolith first, split for a reason** — A modular monolith has simple transactions, one deploy and fast calls. Split when teams block each other, when parts need very different scaling, or need failure isolation. Microservices turn function calls into network calls with partial failure. Services sharing one database and deploying together are a distributed monolith: all costs, no benefit.
- **Finding boundaries** — Split by business capability owning its data, such as Orders or Payments, not by technical layer. Test: can one team change and release it alone, and can most requests be completed inside it? If two services call each other constantly or need a shared transaction, merge them.
- **Gateway and service discovery** — An API gateway handles authentication, limits and routing at the edge; keep business logic out or it becomes a shared bottleneck. Discovery maps names to healthy addresses: client-side (client chooses), or server-side through a proxy or Kubernetes Service. Clients should keep the last known list if the registry fails.
- **Service mesh** — Proxies beside services, or on each node, provide mutual TLS (both sides prove who they are with certificates), retries, traffic splitting and metrics without app code. Costs: more latency, resources and operations. Danger: mesh retries combined with app retries multiply traffic. Worth it with many services in several languages; for five services a shared library is enough.
- **CQRS and event sourcing** — CQRS separates write model from read views updated by events: good when screens need different shapes, at the price of delay. Event sourcing stores changes as truth and derives state: full history and replay, but schema evolution, snapshots and personal data deletion are hard. They are independent; choose each only for a stated need.

### Build
- **Boundaries for an online shop** — Draw a modular monolith, then a version with four services. For checkout list each network call, its timeout, sync or async, and behaviour if it is down. Assume each service is 99.9% available and calculate availability of a chain of four synchronous calls. Acceptance: checkout must succeed while recommendations and email are down.

### Prove
- Q: Four services, each 99.9% available, are called in sequence. What is the result?
  A: If all are required and fail independently, 0.999^4 is about 99.6%, roughly four times the downtime of one. Improve by making optional calls asynchronous or degradable, caching data locally, and reducing hops, rather than expecting each service to become perfect.
- Q: How do you show an order list with customer names if services own separate data?
  A: Either compose in the gateway with one batched call per service, or keep a read view inside Orders, updated by customer events. Composition is fresh but slower and depends on both. The view is fast and independent, but slightly stale and needs rebuild support.
- Q: Would you use event sourcing for a to-do app?
  A: No. The app needs current state, simple queries and little audit history. Event sourcing adds replay, versioning and snapshots for no requirement. A normal table with a small history table suffices. Consider it for ledgers or workflows where every change is itself business data.

### Read
- [Martin Fowler: MonolithFirst](https://martinfowler.com/bliki/MonolithFirst.html) — When to split
- [Martin Fowler: CQRS](https://martinfowler.com/bliki/CQRS.html) — Benefits and warnings
- [microservices.io: Pattern language](https://microservices.io/patterns/index.html) — Map of service patterns and trade-offs

## Day 50: Review and Mock Interview 2
Goal: Prove that you can apply distributed systems ideas under time pressure and with injected failures.
Time: 90 minutes

### Learn
- **Failure drill** — For each arrow in a simple order flow (client, API, database, outbox, Kafka, worker, provider), say what happens if the message is lost, repeated, late, or the sender dies just after sending. Name the protection: key, constraint, retry, timeout, reconciliation. Any arrow you cannot answer is today's study topic.
- **Guarantee ladder** — From memory, order these from cheap to costly with an example each: eventual, read-your-writes, causal, linearizable single key, strict serializable. Put serializable on a side branch: it covers many keys but promises nothing about real time. Then do the same for at-most-once, at-least-once and exactly-once effect. Practise saying the weakest level that still protects the user and what bug appears one level lower.
- **Phase self-test** — In two minutes each and without notes, explain Raft commit, fencing tokens, outbox, saga compensation, watermarks, ISR, consumer rebalance and PACELC. Score 0 to 2 for mechanism, failure case and trade-off. Return to the original day for the three lowest scores, and write a new example for each.

### Build
- **Mock 2: payment webhook platform** — In 45 timed minutes design a service delivering webhooks to 100,000 merchants, assumed 5,000 events per second, at least once, ordered per object, with slow and dead receivers. Record it. Score 0-2: scope, numbers, API and signature, outbox, partitioning, retry and DLQ, tenant isolation, ordering, observability, clarity. Target 15 of 20, then redo the lowest part.

### Prove
- Q: One merchant's endpoint takes 30 seconds to answer. How do you protect others?
  A: Use a short timeout, a limit on simultaneous deliveries per merchant, and separate or fair queues so it cannot occupy all workers. After repeated failures open a breaker for that merchant, reduce attempts, and move events to retry storage, notifying the merchant.
- Q: Ordered delivery per object conflicts with retries. What do you do?
  A: Holding later events until an earlier one succeeds preserves order but lets one failure block that object. Usually send with a version number and event ID, state that delivery may be out of order, and let merchants fetch the latest object. Offer strict ordering only if required.
- Q: How can a merchant trust that a webhook came from you?
  A: Sign the timestamp plus raw body with HMAC using a merchant-specific secret, and send the signature in a header. The merchant recomputes it, compares in constant time and rejects old timestamps to limit replay. Support two active secrets during rotation, and use event ID for deduplication.

### Read
- [Stripe: Receive webhooks](https://docs.stripe.com/webhooks) — Compare signing, retries and ordering with your design
- [Jepsen analyses](https://jepsen.io/analyses) — Read one report and name the violated guarantee
- [Distributed Systems lecture series by Martin Kleppmann](https://www.cl.cam.ac.uk/teaching/2122/ConcDisSys/dist-sys-notes.pdf) — Free notes for weak topics
