# Phase: Data at Scale
Outcome: You can choose, model, index, replicate and partition a datastore from its access patterns, explain its internals, and design storage systems yourself.

## Day 15: Storage Engines - B-Trees, LSM Trees and the WAL
Goal: Explain what physically happens on a write and a read in both engine types, and choose one for a workload.
Time: 75 minutes

### Learn
- **Write-ahead log** — Before changing data pages, the engine appends the change to a log and forces it to disk with fsync. After a crash it replays the log. Sequential appends are far cheaper than updating scattered pages. Group commit shares one fsync between many transactions. Turning fsync off buys speed by risking acknowledged writes.
- **B-tree engine** — Fixed-size pages (8 KB in PostgreSQL, 16 KB in InnoDB) form a wide, shallow tree; a few levels reach billions of rows, with upper levels in memory. InnoDB keeps whole rows inside the primary-key tree (clustered index), and other indexes store the primary key. PostgreSQL keeps rows in an unordered heap that every index points to. Updates modify pages in place, so random writes touch random pages, and a full page must split. Reads are predictable.
- **LSM tree engine** — Writes go to the log and a sorted in-memory table, which is flushed as an immutable sorted file (SSTable). Writes are therefore sequential and fast. A read may check memory and several files, so each file has a Bloom filter to skip it. Deletes write a marker called a tombstone.
- **Compaction and its cost** — Background merging removes old versions and tombstones. Leveled compaction keeps fewer overlapping files: better reads and space, more rewriting. Size-tiered rewrites less but needs more space and reads more files. If writes outrun compaction, files pile up, reads slow and the engine stalls writes. Monitor pending compaction.
- **Three amplifications** — Write amplification is bytes written to disk per byte of user data; read amplification is pages or files read per query; space amplification is disk used per live byte. No engine minimises all three. Say in interviews: B-tree for read-heavy and range queries with steady latency, LSM for heavy ingestion.

### Build
- **Mini LSM store** — In about 100 lines of Python write put, get, delete and compact: a log file, a dict flushed as a sorted file at 1,000 keys, and newest-first lookup. Acceptance: kill the process after writes and recover everything from the log, deleted keys stay deleted after compaction, and print files checked per read before and after.

### Prove
- Q: Why do Cassandra and RocksDB favour writes over reads?
  A: They use LSM trees. A write appends to a log and updates memory, avoiding random page updates. A read may need to merge the memory table and several sorted files. Bloom filters, caching and compaction lower that cost but do not remove it.
- Q: Why can deleting many rows make an LSM database slower?
  A: Each delete adds a tombstone. Range reads must scan and discard those markers until compaction removes them, and compaction must keep them long enough for replicas to learn about the delete. Queue-like tables suffer most, so use time-based partitions and drop whole files.
- Q: If everything is written to the log first, why have data files at all?
  A: The log is ordered by time, not key, so finding one row would mean scanning it, and recovery would take ever longer. Data files give quick lookup. Checkpoints record that changes up to a point are in data files, allowing older log to be removed.

### Read
- [PostgreSQL: Write-Ahead Logging](https://www.postgresql.org/docs/current/wal-intro.html) — Official short explanation
- [RocksDB Overview](https://github.com/facebook/rocksdb/wiki/RocksDB-Overview) — A real LSM engine
- [CMU Database Group lectures](https://www.youtube.com/@CMUDatabaseGroup) — Free university course (15-445); watch the storage and index lectures

## Day 16: Indexing and Reading EXPLAIN
Goal: Design a composite index for a query, predict the plan, and prove the improvement with EXPLAIN ANALYZE.
Time: 75 minutes

### Learn
- **Composite index order** — An index on (a, b, c) is sorted by a, then b, then c, so it serves filters on a, or a and b, but usually not b alone (PostgreSQL 18+ can do it when a has few distinct values). Put equality columns first, then the range or sort column. After the first range condition, later columns cannot narrow the scan further, only filter.
- **Covering indexes** — If the index holds every column the query needs, the database can skip the table (index-only scan). PostgreSQL's INCLUDE adds payload columns without sorting by them. It still needs the visibility map to be recent, so vacuum matters. Cost: a larger index and slower writes for each included column that changes.
- **Selectivity and why indexes are ignored** — Fetching 30% of a table through an index means many random page reads, so a sequential scan is cheaper and the planner is right. Low-variety columns such as status are poor alone; use a partial index, for example WHERE status = 'pending'. Stale statistics mislead the planner; run ANALYZE.
- **Reading a plan** — Read from the innermost node out. Compare estimated with actual rows: a difference of 100 times explains most bad plans. Watch loops (time is per loop), rows removed by filter, sorts spilling to disk, and nested loops over large inputs. Use BUFFERS to see how many pages were read.
- **What indexes cost** — Every insert updates every index, and updating an indexed column prevents PostgreSQL's cheaper in-page (HOT) update. Unused indexes also consume memory. Functions on a column, such as lower(email), or a leading wildcard LIKE '%x' stop a normal index from helping; use an expression or trigram index.

### Build
- **Tune three queries** — Load 2 million generated orders (user_id, status, created_at, total) into PostgreSQL, or SQLite with EXPLAIN QUERY PLAN. Optimise: latest 20 orders for a user, pending orders older than a day, and total per user this month. Deliver before and after plan, time, index size, and insert speed with zero versus four indexes.

### Prove
- Q: Query: WHERE user_id = ? AND created_at > ? ORDER BY created_at DESC LIMIT 20. Which index?
  A: A composite index on (user_id, created_at DESC). The equality column finds one user's section, already sorted by time, so the database reads 20 entries and stops without sorting. Reversing the columns would scan recent orders from every user.
- Q: You added an index, but the planner still does a sequential scan. Why?
  A: The query may match too many rows, the table may be tiny, statistics may be stale, or the condition may wrap the column in a function or mismatched type. Check estimated versus actual rows in EXPLAIN ANALYZE before trying to force anything.
- Q: How do you add an index to a busy production table?
  A: In PostgreSQL use CREATE INDEX CONCURRENTLY, which avoids blocking writes but takes longer, cannot run in a transaction, and may leave an invalid index if it fails. Run at low traffic, check replication lag and disk space, and drop and retry invalid ones.

### Read
- [Use The Index, Luke](https://use-the-index-luke.com/) — The best free guide to SQL indexing
- [PostgreSQL: Using EXPLAIN](https://www.postgresql.org/docs/current/using-explain.html) — How to read plans

## Day 17: Transactions, Isolation and MVCC
Goal: Name the anomaly in a concurrent workload and pick the weakest isolation level or constraint that prevents it.
Time: 75 minutes

### Learn
- **What ACID really promises** — Atomicity is all-or-nothing on failure, not about concurrency. Consistency is mostly your job through constraints. Isolation is how concurrent transactions affect each other, and it is adjustable. Durability means committed data survives, but with asynchronous replication it may exist on one machine only. Interviewers probe these exact confusions.
- **Anomalies to recognise** — Dirty read sees uncommitted data. Non-repeatable read sees a row change midway. Phantom: a repeated search returns new rows. Lost update: two read-modify-writes, one vanishes. Write skew: two transactions read the same facts, update different rows, and together break a rule, such as both doctors going off call.
- **Isolation levels in real databases** — Read Committed is PostgreSQL's default; each statement sees a fresh snapshot. MySQL InnoDB defaults to Repeatable Read. PostgreSQL's Repeatable Read is snapshot isolation: it stops phantoms and aborts on lost updates but allows write skew. MySQL's Repeatable Read does not catch lost updates. Same names behave differently, so state the database.
- **MVCC** — Each update creates a new row version tagged with transaction IDs, and a snapshot decides which versions you see. So readers do not block writers. The price is dead versions: a transaction left open for hours prevents cleanup, tables bloat and every scan slows. Alert on the oldest open transaction.
- **Serializable and retries** — Serializable makes results equal to some one-at-a-time order. PostgreSQL detects dangerous patterns and aborts one transaction; others use range locks. Your code must retry the whole transaction, including reads and decisions, on error 40001. Keep transactions short and move external calls such as email outside them.

### Build
- **Produce write skew and fix it** — Install PostgreSQL (free installer from postgresql.org) and open two psql sessions. In them, create an on-call table with two doctors and the rule "at least one on call". Under Repeatable Read, make both leave successfully. Then fix it two ways: Serializable with retry, and SELECT FOR UPDATE on both rows. Deliver the step-by-step timeline and the exact error received.

### Prove
- Q: Does wrapping "read balance, then write balance - 100" in a transaction make it safe?
  A: Not at Read Committed. Two transactions may read the same balance and one update overwrites the other. Use one atomic UPDATE with balance >= 100 in the condition, lock the row with FOR UPDATE, or use a higher isolation level with retry: Repeatable Read is enough in PostgreSQL, but MySQL needs Serializable, because its Repeatable Read does not detect lost updates.
- Q: Snapshot isolation prevents dirty reads and phantoms. Why is it not serializable?
  A: Two transactions can each read the same consistent snapshot, then write different rows, so no write conflict is detected, yet the combined result could not happen in any one-after-another order. That is write skew. Lock the rows read, or use serializable isolation.
- Q: Why is a transaction idle for six hours harmful even if it holds no locks you care about?
  A: Its old snapshot may still need old row versions, so vacuum cannot remove them. Tables and indexes grow with dead rows, reads slow and disk fills. Set an idle-in-transaction timeout and move long reports to a replica or warehouse.

### Read
- [PostgreSQL: Transaction Isolation](https://www.postgresql.org/docs/current/transaction-iso.html) — Precise behaviour with examples
- [A Critique of ANSI SQL Isolation Levels](https://www.microsoft.com/en-us/research/publication/a-critique-of-ansi-sql-isolation-levels/) — Defines snapshot isolation and write skew
- [Hermitage](https://github.com/ept/hermitage) — Tests showing what each database really does

## Day 18: Locking, Hot Rows and Optimistic Control
Goal: Prevent double booking and lost updates while keeping throughput on a heavily contended row.
Time: 65 minutes

### Learn
- **Pessimistic locking** — SELECT ... FOR UPDATE locks rows until commit, so others wait. Right when conflicts are common and retry is expensive. Throughput on one row is limited to 1 / lock time: holding it 10 ms allows about 100 updates per second. Never call a payment provider while holding it.
- **Optimistic locking** — Read a version number, then UPDATE ... SET version = version + 1 WHERE id = ? AND version = ?. Zero rows changed means someone was first, so re-read and retry or tell the user. Excellent when conflicts are rare; under heavy contention most work is wasted in retries.
- **Constraints as the final guard** — Application checks race, database constraints do not. A unique index on (seat_id, event_id) makes double booking impossible whatever the code does. PostgreSQL exclusion constraints reject overlapping time ranges for room booking. Use locks for good experience and constraints for correctness.
- **Hot rows** — A single counter or stock row updated by everyone becomes a queue. Options: split it into N sub-rows and sum on read; append events and aggregate later; or batch updates in one consumer. Splitting stock makes "is any left?" harder near zero, because units can be stranded in different sub-rows.
- **Deadlocks and SKIP LOCKED** — Two transactions locking A then B, and B then A, wait forever; the database kills one. Lock in a fixed order, such as ascending ID, and retry the victim. FOR UPDATE SKIP LOCKED lets many workers each take different jobs from a table, turning PostgreSQL into a workable queue.

### Build
- **Sell 100 tickets to 1,000 buyers** — With Python threads sharing a pool of about 20 connections to PostgreSQL (or SQLite, using BEGIN IMMEDIATE in place of FOR UPDATE), implement naive read-then-write, FOR UPDATE, version check with retry, and a single conditional UPDATE. Report tickets sold, total time and retries for each. Acceptance: explain the oversell in the naive run and rank the other three.

### Prove
- Q: How do you hold a seat for 10 minutes while the user pays?
  A: Do not keep a database lock. Store a status of HELD with holder and expires_at, set by a conditional update that succeeds only if free or expired. Payment confirmation checks the hold is still yours. Treat expiry at read time, with a cleanup job as extra.
- Q: When is optimistic locking the wrong choice?
  A: When many clients update the same row at once, such as a flash sale. Nearly all attempts fail, retry and waste database work. Use one atomic conditional update, a short pessimistic lock, or a queue that processes requests for that item one by one.
- Q: Your job workers sometimes deadlock updating several accounts. What do you do?
  A: Make every transaction lock accounts in the same order, for example sorted by ID, so a cycle cannot form. Keep transactions small, and retry the transaction the database aborts. Check the deadlock log to find another code path using a different order.

### Read
- [PostgreSQL: Explicit Locking](https://www.postgresql.org/docs/current/explicit-locking.html) — Row lock modes and deadlocks
- [PostgreSQL: SELECT, the locking clause](https://www.postgresql.org/docs/current/sql-select.html) — FOR UPDATE and SKIP LOCKED

## Day 19: Data Modelling by Access Pattern
Goal: Turn a list of queries into a schema, normalised or denormalised, and defend each duplicated field.
Time: 65 minutes

### Learn
- **List access patterns first** — Write each query with filter, sort, page size, frequency, latency goal and freshness. Only then design tables. A schema that looks clean but needs five joins for the busiest screen is wrong; so is one tuned for a report run once a week. Mark the top three by QPS and optimise those.
- **Normalisation as the default** — Store each fact once so an update cannot leave two versions. Third normal form roughly means each column depends on the key alone. Joins on indexed keys within one database are cheap. In interviews say: start normalised, denormalise only for a measured or clearly calculated read cost.
- **Denormalisation and its bill** — Copying author_name into posts removes a join, but renaming a user means updating many rows. Ask how often the source changes, whether staleness is acceptable, and who repairs differences. Historical copies are different: price_at_purchase in an order must be copied, since it records what happened.
- **Keys and relationships** — Random UUIDv4 keys insert all over a B-tree and hurt cache locality; time-ordered IDs such as UUIDv7 append near the end. Many-to-many needs a join table with an index for each direction. Do not expose sequential IDs publicly if they reveal volume or invite guessing.
- **Single-table and wide-row design** — In DynamoDB or Cassandra joins are absent, so items read together share a partition key and are ordered by a sort key: USER#1 with ORDER#date. One request then returns a screen. The cost: a new access pattern later may need a new index, a backfill or a second table.

### Build
- **Model a ride-history feature two ways** — Access patterns: rider's last 20 trips, driver's trips for a day, trip details, and weekly driver earnings. Write a PostgreSQL schema with indexes and a DynamoDB-style design with partition and sort keys. Acceptance: a table maps each pattern to one query per design, listing duplicated fields and how each stays correct.

### Prove
- Q: Should a post row store its like_count?
  A: Yes, usually, because reads greatly outnumber changes and counting likes per view is expensive. Keep the likes table as the truth, with a unique user and post pair, update the counter asynchronously or in the same transaction, and recompute periodically to correct drift.
- Q: When would you store JSON in a relational column?
  A: For attributes that vary by item and are read as a whole, such as settings or product specifications. Do not use it for fields you filter, join or constrain often, as you lose types, foreign keys and simple statistics. Promote such fields to real columns.
- Q: Why are natural keys such as email risky as primary keys?
  A: They change, and every foreign key must change too. They may also be personal data spread through many tables and logs, and formatting rules vary. Use a stable generated ID as primary key and put a unique constraint on the normalised email.

### Read
- [AWS DynamoDB: NoSQL design](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/bp-general-nosql-design.html) — Access-pattern-first modelling
- [PostgreSQL: Constraints](https://www.postgresql.org/docs/current/ddl-constraints.html) — Tools that keep a model honest

## Day 20: NoSQL Families and How to Choose
Goal: Choose a database type from access patterns and guarantees, and name the main weakness of your choice.
Time: 65 minutes

### Learn
- **Key-value stores** — Get, put and delete by key, easily spread over many nodes. Redis is memory-first with useful data types; DynamoDB is durable with predictable latency. Perfect for sessions, carts and lookups. You cannot ask "which users live in Pune?" without a separate index, and big values or hot keys hurt.
- **Document stores** — MongoDB stores nested JSON-like documents, which suits data read as one unit with varying fields. Modern versions support multi-document transactions, though designs relying on them heavily may fit relational better. Watch arrays that grow without limit: documents have a size cap (16 MB in MongoDB) and rewrites become costly.
- **Wide-column stores** — Cassandra groups rows by partition key, sorted inside by clustering key. HBase and Bigtable instead have one row key: the whole table is sorted by it and split into ranges, so sequential keys create a hot spot. Strong for high write volume and "latest N for this device". Queries that do not start from the key are not practical. One partition growing forever is the classic mistake, so add a time bucket to the key.
- **Graph and search stores** — Graph databases such as Neo4j follow relationships many hops deep, where SQL joins multiply. If you only need direct friends, a normal indexed table is fine. Search engines handle text relevance and facets but should be a copy fed from the main database, not the source of truth.
- **SQL, NoSQL and distributed SQL** — "NoSQL scales, SQL does not" is a weak answer. One large PostgreSQL server serves many real companies. Systems such as Spanner and CockroachDB shard with SQL and transactions, paying extra coordination latency. Say: PostgreSQL by default, and move only a workload that breaks it for a named reason.

### Build
- **Decision table for six workloads** — For shopping cart, chat messages, bank ledger, product catalogue with filters, IoT readings and fraud rings, write: main access pattern, consistency need, rough QPS assumption, chosen store, rejected store with reason, and first bottleneck. Acceptance: no reason may be only "it scales" or "it is fast".

### Prove
- Q: Why not use MongoDB for a payments ledger?
  A: It could work, since it supports transactions, but the ledger needs multi-row invariants, strict constraints, ad hoc audit queries and joins, which relational databases provide naturally. Flexible schema is no advantage there. Choose the tool whose default behaviour protects correctness.
- Q: You need to store 1 million sensor writes per second and query one device's last hour. What fits?
  A: A wide-column or time-series store. Partition by device and time bucket, cluster by timestamp descending, so writes spread and the query reads one ordered slice. Batch at the edge, expire by TTL, and send data to columnar storage for analysis across devices.
- Q: Is using many different databases in one product good design?
  A: Each may fit its workload, but every one adds operations, backups, monitoring, skills and a synchronisation problem between copies. Begin with one main database, add another only when a specific requirement fails, and define which system owns each fact.

### Read
- [Bigtable: A Distributed Storage System for Structured Data](https://research.google/pubs/bigtable-a-distributed-storage-system-for-structured-data/) — Origin of wide-column stores
- [MongoDB: Data modeling](https://www.mongodb.com/docs/manual/data-modeling/) — Embedding versus referencing
- [Martin Fowler: Polyglot Persistence](https://martinfowler.com/bliki/PolyglotPersistence.html) — Why and when to mix stores

## Day 21: Leader-Follower Replication
Goal: Add replicas for reads and failover, while handling lag, lost writes and two leaders.
Time: 70 minutes

### Learn
- **How the log is shipped** — The leader sends its change log to followers, which apply it in order. Statement-based replication breaks on functions that give a different result on each server, like uuid(); physical log shipping copies page changes but ties versions; logical (row-based) works across versions and feeds change capture. New followers start from a snapshot plus the log position.
- **Synchronous versus asynchronous** — Asynchronous: the leader confirms before followers have the data, so writes are fast but a crash can lose the latest ones. Synchronous: waits for a follower, no loss, but slower and stuck if that follower dies. Common compromise: any one of several followers must confirm.
- **Replication lag effects** — A user posts, then reads from a lagging replica and sees nothing. Fixes for read-your-writes: read from the leader briefly after a write, or pass the log position and wait until the replica reaches it. Pin a user to one replica to stop time moving backwards between requests.
- **Failover and split brain** — Steps: detect failure, choose the most up-to-date follower, redirect clients, and stop the old leader. If the old leader was only slow, two leaders accept different writes: split brain. Prevent with majority election and fencing (blocking the old one). Too short a timeout causes unnecessary failovers under load.
- **What replicas do not solve** — Replicas scale reads, not writes: every replica applies every write. At heavy write load followers also fall behind. A replica is not a backup either, because DROP TABLE replicates immediately; keep point-in-time backups and practise restoring. Long queries on a replica may delay replay or be cancelled.

### Build
- **Simulate lag and read-your-writes** — In Python model a leader and two followers applying a log with random 0-2 s delay. Run clients that write then read a random node; count stale reads and backward reads. Add log-position tokens so reads wait or go to the leader. Deliver stale counts and share of reads hitting the leader, before and after.

### Prove
- Q: The leader dies and an asynchronous follower is promoted. What happened to the last second of writes?
  A: Any not yet replicated are lost, even though clients were told they succeeded. If the old leader returns, its extra writes conflict and are normally discarded. If that is unacceptable, require at least one synchronous confirmation and only promote a follower that has it.
- Q: Should all reads go to replicas?
  A: No. Reads that decide something, such as checking balance before withdrawal or a user viewing a change just made, need current data, so use the leader or a position-aware read. Replicas suit browsing, search and reports where slight delay is harmless.
- Q: Replica lag jumped from milliseconds to minutes. What do you check?
  A: A burst of writes or a huge transaction, long queries on the replica blocking replay, slower disk or network, or single-threaded apply. Meanwhile remove very stale replicas from rotation, but ensure the leader can handle the reads you push back.

### Read
- [PostgreSQL: High Availability and Replication](https://www.postgresql.org/docs/current/warm-standby.html) — Streaming, synchronous modes and failover
- [GitHub: October 21 post-incident analysis](https://github.blog/news-insights/company-news/oct21-post-incident-analysis/) — A real failover that left diverged data

## Day 22: Multi-Leader, Leaderless, Quorums and Conflicts
Goal: Decide when to accept writes in more than one place and state exactly how conflicts are detected and resolved.
Time: 75 minutes

### Learn
- **When multi-leader makes sense** — Several regions accept writes locally and exchange changes later: low write latency and survival of a region loss, plus offline apps where each device is a leader. The price is conflicting edits. Avoid by giving each user a home region, so conflicts become rare instead of normal.
- **Quorum arithmetic** — With N copies, W write confirmations and R read responses, W + R > N means read and write sets overlap. N=3, W=2, R=2 tolerates one failure. W=1, R=1 is fastest but may be stale. Overlap is not full linearizability (behaving like one copy, where every read sees the latest finished write): concurrent and partly failed writes can still produce surprising reads.
- **Repairing replicas** — Read repair writes the newest value back to stale replicas seen during a read. Anti-entropy compares replicas in the background using Merkle trees (hash trees that find differences without sending everything). Hinted handoff keeps writes for a down node and delivers later. Rarely read keys depend on anti-entropy.
- **Detecting conflicts** — Last-write-wins compares timestamps: simple, but clock error silently discards real data. Version vectors keep one counter per replica, so you can tell "newer than" from "concurrent" and keep both versions for the application to merge. Say which one you use and what is lost.
- **CRDTs** — Data types whose merge gives the same result in any order, with repeats. G-counter: each node increments only its own slot, merge takes the maximum per slot, value is the sum. OR-set handles add and remove. They converge without coordination but keep metadata, and cannot enforce rules such as "stock never below zero".

### Build
- **G-counter and OR-set** — Implement both in Python with three replicas that apply random operations, then merge in random order with duplicated messages. Acceptance: property test with 1,000 random runs shows every replica ends equal. Then demonstrate last-write-wins losing an update with a clock five seconds wrong, and note how version vectors would detect it.

### Prove
- Q: With N=3, W=2, R=2, are reads always strongly consistent?
  A: Not strictly. A write in progress may be visible to one reader and not a later one, a failed write may remain on one replica, and sloppy quorums may use other nodes. You usually see the latest completed write, but linearizability needs consensus or extra read steps.
- Q: Two users edit the same shopping cart in different regions at once. What do you do?
  A: Treat the cart as a set of items with add and remove operations and merge both, for example using an OR-set. Last-write-wins could drop a user's item. The trade-off is that a removed item may occasionally reappear, which is safer for a cart.
- Q: Why avoid multi-leader for inventory counts?
  A: Each region can independently sell the last unit, and merging later cannot undo the sale. Use one leader per item, or split stock into regional allocations so each region sells only its share and coordinates only when it needs more.

### Read
- [Dynamo: Amazon's Highly Available Key-value Store](https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf) — Quorums, hinted handoff, version vectors
- [crdt.tech](https://crdt.tech/) — Papers and explanations from CRDT researchers

## Day 23: Partitioning, Hot Partitions and Rebalancing
Goal: Choose a shard key, predict where it becomes uneven, and move data without downtime.
Time: 70 minutes

### Learn
- **Range versus hash partitioning** — Range keeps neighbouring keys together, so scans by date are efficient, but today's date receives all writes. Hash spreads keys evenly but a range scan must ask every shard. A compound key gives both: hash the user, sort by time inside. That fits "latest items for one user".
- **Choosing a shard key** — Look for many distinct values, even traffic, and presence in nearly every query. For a business app, tenant_id keeps joins and transactions on one shard, but a giant tenant can overload it. Queries without the key go to all shards, and the slowest answers last. Changing the key later means rewriting everything.
- **Hot partitions** — Hashing cannot split one celebrity key. Add a suffix 0-9 for that key only, spreading writes over ten partitions, then merge ten reads. Keep a list of split keys so normal keys stay cheap. Alternatives: cache for hot reads, or isolate large customers on their own shard.
- **Secondary indexes** — Local index: each shard indexes its own rows; writes are simple, but a search by another field asks every shard. Global index: partitioned by the indexed value; reads hit one shard, but one write touches several, so it is often updated asynchronously and slightly stale. State which you accept.
- **Rebalancing** — hash mod N moves nearly every key when N changes. Instead create many fixed logical partitions, for example 1,024, and move whole partitions between machines. Move live: copy a snapshot, stream changes, verify, switch routing briefly, then delete. Limit the copy speed so it does not hurt users, and avoid fully automatic moves during incidents.

### Build
- **Shard-key experiment** — Generate 1 million messages where 1% of chats hold 50% of traffic. Partition over 16 shards by message_id, chat_id and chat_id plus day bucket. Report largest shard as a multiple of average, and how many shards "last 50 messages of a chat" touches. Then grow to 17 shards using mod versus 1,024 logical partitions and report the percentage moved.

### Prove
- Q: How would you shard an orders table queried by both customer and seller?
  A: Shard by customer, the stronger latency need and transaction boundary. Keep a second copy or global index partitioned by seller, updated through a change stream and a few seconds late. This duplicates storage but keeps both queries on one shard.
- Q: When should you shard at all?
  A: After cheaper steps fail: better queries and indexes, caching, read replicas, archiving old data, a larger machine, or splitting unrelated tables. Shard when write rate, active data size or maintenance time exceeds one node, because you lose easy joins, transactions and unique constraints.
- Q: How do you handle a transaction across two shards?
  A: First try to choose a key that keeps related data together. If impossible, use a saga (separate local transactions, each with an undo step) when temporary inconsistency is acceptable, or two-phase commit (all shards first promise, then all commit) where the database supports it, accepting blocking and latency. State which invariant needs protection.

### Read
- [Notion: Lessons learned from sharding Postgres](https://www.notion.com/blog/sharding-postgres-at-notion) — Shard key and logical partitions in practice
- [Vitess: Sharding](https://vitess.io/docs/reference/features/sharding/) — How a production system reshards MySQL

## Day 24: Consistent Hashing, Implemented
Goal: Implement a hash ring with virtual nodes and quantify how many keys move when nodes change.
Time: 65 minutes

### Learn
- **The problem with modulo** — With hash(key) mod N, going from 4 to 5 nodes keeps a key in place only when both remainders agree, so about 80% move. For a cache this is a mass miss that floods the database; for storage it is a huge copy. Aim: move only about 1/N of keys.
- **The ring** — Hash nodes and keys onto the same circle and assign each key to the first node clockwise. Adding a node takes keys only from its next neighbour. Lookup is binary search over sorted positions, O(log V). Use a stable hash such as MurmurHash or SHA; Python's built-in hash changes per process.
- **Virtual nodes** — One position per server gives very uneven arcs, and a failure dumps all its load on one neighbour. Give each server 100-200 positions so arcs average out and a failed server's keys spread over everyone. Stronger machines get more positions. Cost: more metadata and more ranges to track during repair.
- **Replication and placement** — Store copies on the next R distinct physical servers clockwise, skipping positions belonging to the same machine, and preferably different racks or zones. Forgetting "distinct physical" is a classic bug: three copies may sit on one box, and its failure loses the data.
- **Alternatives and limits** — Rendezvous hashing scores every node for a key and takes the highest: simple, no ring, O(N) lookup. Jump hash is tiny and even but only adds or removes at the end. Bounded-load hashing passes overflow to the next node. None fixes a single hot key; only copying or splitting does.

### Build
- **Hash ring library** — In Python write add_node, remove_node, get_node and get_replicas with configurable virtual nodes using bisect. With 100,000 keys and 10 nodes, report the standard deviation of load for 1, 10, 100 and 500 virtual nodes, and percentage moved when adding node 11, versus modulo. Acceptance: near 9% moves, and replicas are always distinct servers.

### Prove
- Q: Where is consistent hashing used in practice?
  A: In client-side cache sharding for Memcached, in Dynamo-style databases such as Cassandra for data placement, and in load balancers that need the same key to reach the same server. Redis Cluster differs: it uses a fixed set of 16,384 hash slots assigned to nodes.
- Q: A cache node dies. What happens to load with and without virtual nodes?
  A: Without them, the next node on the ring receives the entire load of the dead one and may fail too, causing a chain reaction. With many virtual nodes, its keys spread across all remaining nodes. Either way those keys miss once and hit the database.
- Q: How do clients agree on the ring?
  A: They need the same membership list and hash function. Get it from a coordination service such as etcd, from gossip between nodes, or via a proxy. During changes, clients may briefly disagree, so storage nodes should forward or reject requests for ranges they do not own.

### Read
- [Consistent hashing with bounded loads](https://research.google/blog/consistent-hashing-with-bounded-loads/) — Google's improvement, clearly explained
- [A Fast, Minimal Memory, Consistent Hash Algorithm](https://arxiv.org/abs/1406.2294) — The jump hash paper

## Day 25: Dynamo and Cassandra
Goal: Trace a read and write through a leaderless database, and design a Cassandra table that stays healthy.
Time: 70 minutes

### Learn
- **Dynamo's design goals** — Amazon wanted a cart that always accepts writes, even during failures, so Dynamo chose availability and moved conflict handling to reads. It combines consistent hashing, quorums, version vectors, hinted handoff, Merkle trees and gossip (nodes pass membership news to random peers). Learn why each part exists. Note: the DynamoDB service is a different, leader-based design per partition.
- **Cassandra write path** — Any node acts as coordinator and sends the write to all replicas, waiting for as many as the consistency level needs. Each replica appends to a commit log and memtable, later flushed to SSTables. No read happens first, so an insert silently overwrites: last timestamp wins per column.
- **Cassandra read path and levels** — A read merges memtable and SSTables, helped by Bloom filters. QUORUM means a majority over all replicas; LOCAL_QUORUM a majority inside the local data centre, avoiding cross-region delay. ONE is quick and possibly stale. LOCAL_QUORUM for both reads and writes is a common default within a region.
- **Designing partitions** — PRIMARY KEY ((device_id, day), ts) puts one device-day in one partition, sorted by time. Without the day, partitions grow forever and reads and repairs slow down. A frequently cited guideline is staying below about 100 MB per partition. One table per query is normal; ALLOW FILTERING is a warning sign.
- **Operational traps** — Tombstones from deletes or null inserts slow scans. If a replica is down longer than gc_grace_seconds and rejoins without repair, deleted data can return. Lightweight transactions use Paxos, need several round trips, and should be rare. Clock error decides who wins, so time synchronisation is critical.

### Build
- **Chat storage in Cassandra terms** — Write CQL tables for "last 50 messages in a chat", "load older messages", and "a user's chats by latest activity". Include time bucketing, clustering order and consistency levels. Calculate partition size for a busy chat of 20,000 messages a day at 300 bytes (assumption). State what the second table's update costs and how duplicates are avoided.

### Prove
- Q: Why must Cassandra tables be designed around queries?
  A: Data is found by hashing the partition key, and rows are ordered only by clustering columns. There are no joins, and filtering on other columns scans many nodes. So you store data once per query shape and accept duplicate writes, which this engine handles cheaply.
- Q: How can deleted data come back in Cassandra?
  A: A replica that was offline misses the tombstone. After the grace period other replicas remove the tombstone during compaction. When the old replica returns, it still holds the value, and repair copies it back. Run repair within the grace period or rebuild long-dead nodes.
- Q: When would you not choose Cassandra?
  A: When you need joins, ad hoc filters, multi-row transactions or strict uniqueness, or when data fits comfortably on one relational server. Its strengths are high write volume, simple key-based queries and surviving node or region loss, and its operations require real expertise.

### Read
- [Cassandra documentation: Dynamo architecture](https://cassandra.apache.org/doc/latest/cassandra/architecture/dynamo.html) — How Cassandra uses Dynamo's ideas
- [Discord: How Discord Stores Billions of Messages](https://discord.com/blog/how-discord-stores-billions-of-messages) — Real bucketing and tombstone problems
- [Amazon DynamoDB: a scalable, predictably performant NoSQL service](https://www.usenix.org/conference/atc22/presentation/elhemali) — How the service differs from the 2007 paper

## Day 26: PostgreSQL at Scale
Goal: Take one PostgreSQL database as far as it can go, in the right order, before proposing shards.
Time: 70 minutes

### Learn
- **Connections and pooling** — Each PostgreSQL connection is a separate process with its own memory, so thousands of mostly idle ones hurt. PgBouncer in transaction mode lets many clients share few server connections. Consequence: session features such as session-level advisory locks or SET no longer behave as expected, and prepared statements need version support.
- **Vacuum and bloat** — Updates and deletes leave dead rows; vacuum makes the space reusable but normally does not shrink the file. On hot tables, tune autovacuum to run more often, not less. Transaction IDs are 32-bit, so old rows must be frozen; if vacuum falls far behind, PostgreSQL stops accepting writes to protect data.
- **Table partitioning** — Split a large table by month: queries with the date touch few partitions, and dropping an old month is instant instead of deleting millions of rows. It is still one server, not sharding. A unique constraint must include the partition key, and queries without the date check every partition.
- **Safe schema changes** — Many ALTER TABLE forms need an exclusive lock. Even a quick one waits behind a long query, and every new query then queues behind it, causing an outage. Set lock_timeout and retry, add constraints as NOT VALID then validate, build indexes concurrently, and backfill in small batches.
- **Order of scaling steps** — 1) fix the worst queries using pg_stat_statements, 2) pool connections, 3) cache, 4) bigger machine and memory for the active data, 5) read replicas, 6) partition and archive, 7) move one heavy domain to its own database, 8) shard. Naming this order shows maturity.

### Build
- **Partition and pool lab** — Create an events table with 5 million rows, plain and partitioned by month. Compare a one-week query, deletion of one month versus dropping its partition, and table size after each. Then start a transaction that blocks ALTER TABLE and show new SELECTs waiting; fix it with lock_timeout. Record timings and commands.

### Prove
- Q: A one-millisecond ALTER TABLE caused a five-minute outage. How?
  A: It needed an exclusive lock and waited for a long-running query. PostgreSQL queued all later queries on the table behind the waiting ALTER. Set a short lock_timeout, find long transactions first, and retry, so the migration gives up instead of blocking traffic.
- Q: You deleted 80% of a table but disk usage did not fall. Why?
  A: Deletion only marks rows dead, and vacuum marks space reusable inside the file. Returning it to the system needs a rewrite: VACUUM FULL, which locks the table, or an online tool such as pg_repack. For regular expiry, use time partitions and drop them.
- Q: What finally forces you to shard PostgreSQL?
  A: Sustained writes beyond one primary's log, CPU or disk capacity; active data far larger than memory; or vacuum, backups and index builds that take too long. Read volume alone is not enough, because caches and replicas handle it more cheaply.

### Read
- [PostgreSQL: Routine Vacuuming](https://www.postgresql.org/docs/current/routine-vacuuming.html) — Dead rows and transaction ID wraparound
- [PostgreSQL: Table Partitioning](https://www.postgresql.org/docs/current/ddl-partitioning.html) — Pruning and limits
- [PgBouncer features](https://www.pgbouncer.org/features.html) — What each pooling mode breaks

## Day 27: Search and the Inverted Index
Goal: Explain how text search finds and ranks results, and design a search service kept in sync with the main database.
Time: 70 minutes

### Learn
- **Inverted index** — A map from each term to a sorted list of document IDs (postings), often with positions and frequency. "red shoes" intersects two lists by walking them together, using skip data for speed. LIKE '%shoes%' must read every row. Phrase search needs positions, which makes the index larger.
- **Text analysis** — Analysers split text into terms, lowercase, remove accents, and may reduce words to a root (stemming) or add synonyms. Query and document must be analysed compatibly, or matches vanish. Too much stemming returns wrong items. For search-as-you-type, index edge n-grams (prefixes) and accept a bigger index.
- **Ranking with BM25** — Score rises with rare terms, with term frequency but with diminishing gains, and falls for long documents. Real products combine it with popularity, freshness, stock or distance, then re-rank the top few hundred with a costlier model. Measure using judged queries or clicks, not by opinion.
- **Elasticsearch architecture** — An index is split into shards, each a Lucene index of immutable segments; replicas serve reads and failover. New documents become searchable after a refresh, one second by default, so it is near real time. A query goes to every shard and results merge. Deep paging is costly: each shard returns from+size results.
- **Keeping the index in sync** — Writing to database and index in the app (dual write) diverges when one fails. Instead, publish committed changes through an outbox (an events table written in the same transaction) or change data capture (reading the database's own log) and let an indexer update, using document version numbers to ignore old events. Rebuild by creating a new index and switching an alias.

### Build
- **Tiny search engine** — In Python index 1,000 or more text documents: tokenise, build postings with frequencies, support AND queries, and rank with BM25 (k1=1.2, b=0.75). Acceptance: unit test the rare-term effect, compare time with a full scan, and print the score breakdown for one query, showing each term's contribution.

### Prove
- Q: A user renames a product but search shows the old name for a few seconds. Is it a bug?
  A: It is expected eventual consistency: the change passes through a stream, indexer and refresh. Decide an acceptable delay and alert on it. After the user's own edit, show the value from the main database, and load the final details from it, not the index.
- Q: Why is page 1,000 of search results expensive?
  A: With 10 results per page, every shard must find and return its top 10,000 entries, and the coordinator merges them all to show ten. Use search_after, a cursor based on the last sort values, or cap the depth, since users rarely go there.
- Q: When is PostgreSQL full-text search enough?
  A: With modest data, simple relevance and a need for transactional freshness, a GIN index avoids another system and all sync problems. Move to a search engine for advanced relevance, typo tolerance, facets across large data, or search load that harms the main database.

### Read
- [Practical BM25: the algorithm and its variables](https://www.elastic.co/blog/practical-bm25-part-2-the-bm25-algorithm-and-its-variables) — What k1 and b do
- [Elasticsearch: Near real-time search](https://www.elastic.co/docs/manage-data/data-store/near-real-time-search) — Segments and refresh
- [PostgreSQL: Full Text Search](https://www.postgresql.org/docs/current/textsearch.html) — The simpler option

## Day 28: Probabilistic Data Structures
Goal: Trade a small, calculated error for a large memory saving using Bloom filters, HyperLogLog and count-min sketch.
Time: 65 minutes

### Learn
- **Bloom filter** — k hash functions set k bits per item. On lookup, any zero bit means definitely absent; all ones means probably present. About 10 bits per item with 7 hashes gives roughly 1% false positives, whatever the item size. Deletion is not possible, and overfilling makes everything look present. Used to skip needless disk reads.
- **HyperLogLog** — Estimates how many distinct items were seen. Hash each item and remember the longest run of leading zeros per bucket: rare long runs suggest many items. Redis uses at most 12 KB with 0.81% standard error. Sketches merge without double counting, so daily unique users combine into monthly. You cannot list or remove members.
- **Count-min sketch** — A small grid of counters with one hash per row. Add increments one cell per row; estimate is the minimum across rows. It never underestimates but may overestimate by a small share of the total stream, so rare items look too frequent. Pair with a heap to track top-K heavy hitters.
- **Reservoir sampling and t-digest** — Reservoir sampling keeps a fair sample of k from a stream of unknown length: item i replaces a random slot with probability k/i. t-digest stores clusters that are finer near the extremes, so p99 can be estimated in small memory and merged across servers, unlike raw percentiles.

### Build
- **Bloom filter and count-min from scratch** — Write both in Python. Insert 100,000 keys in a Bloom filter sized for 1%, test 100,000 others, and compare measured with predicted false positives; then insert ten times more and observe. Feed a Zipf stream to count-min and compare the top 10 with exact counts. Deliver memory used versus a set and dict.

### Prove
- Q: How would a Bloom filter help username availability checks, and what is the risk?
  A: If the filter says absent, the name is certainly free as of the last filter update, avoiding a database read. If it says present, check the database, as it may be a false positive. The final decision still belongs to a unique constraint at registration.
- Q: Count daily unique visitors for 1 million pages. Exact or approximate?
  A: Exact sets could need enormous memory for popular pages. HyperLogLog uses at most about 12 KB each with under 1% typical error and merges by day or region. Use exact counts only when money or legal reporting depends on them.
- Q: Which errors can count-min make, and why does that matter for abuse detection?
  A: It only overestimates, because collisions add other items' counts. So a real heavy abuser is never missed, but an innocent user could be flagged. Use it as a first filter, then confirm suspicious keys with exact counters before blocking.

### Read
- [Redis: Probabilistic data structures](https://redis.io/docs/latest/develop/data-types/probabilistic/) — Practical versions with error settings
- [Bloom Filters by Example](https://llimllib.github.io/bloomfilter-tutorial/) — Interactive explanation
- [Algorithm R and reservoir sampling](https://en.wikipedia.org/wiki/Reservoir_sampling) — Proof and variations

## Day 29: Geospatial Indexing
Goal: Answer "what is near me?" efficiently for both fixed places and moving vehicles.
Time: 65 minutes

### Learn
- **Why two normal indexes fail** — An index on latitude selects a band around the whole Earth and one on longitude another; intersecting them reads huge numbers of rows. Nearby search needs one structure that keeps close points together. Also, a degree of longitude shrinks towards the poles, so use real distance formulas for final filtering.
- **Geohash** — Repeatedly halve longitude and latitude, interleave the bits and encode as text. A shared prefix means the same cell: 6 characters is about 1.2 km x 0.6 km. Easy to store in any B-tree. Edge problem: two shops across a cell border have different prefixes, so search the cell plus its 8 neighbours, with cells at least as wide as the search radius; with smaller cells, add more rings.
- **Quadtree and R-tree** — A quadtree divides a square into four until each has at most, say, 100 places: small cells in cities, large in deserts. In memory it is quick but must be rebuilt or carefully updated. R-trees group nearby shapes in bounding boxes and power PostGIS; they handle areas, not only points.
- **S2 and H3 cells** — S2 projects the sphere onto a cube and orders cells along a space-filling curve, so a region becomes a few integer ranges. H3 uses hexagons, whose neighbours are all at similar distance: good for supply and demand maps. Hexagon parents do not contain children exactly, so roll-ups are approximate.
- **Moving objects** — If 1 million drivers report every 4 seconds (assumption), that is 250,000 writes per second: too many for a disk index. Keep latest positions in memory, sharded by city or cell, with a short expiry so vanished drivers disappear. Send history to a log separately. Losing a few seconds of positions is acceptable.

### Build
- **Nearby search with geohash** — In Python implement geohash encoding and neighbours, load 200,000 random points in one city, and return the 10 nearest within 2 km using cell lookup plus haversine distance. Keep adding rings of neighbouring cells until the 10th result is closer than the nearest unsearched edge, or 2 km is covered. Acceptance: results match brute force on 200 random queries, including points near borders; report points examined and speed for precisions 5, 6 and 7.

### Prove
- Q: How do you pick the cell size?
  A: Match it to the usual search radius, so a query touches a handful of cells. Too small means many lookups, too large means filtering many irrelevant points. Dense cities and rural areas differ, so use several precisions, or expand outward until enough results are found.
- Q: Design storage for restaurants versus drivers. Same system?
  A: No. Restaurants change rarely, need rich filters and durability, so PostGIS or a search engine with geo support works. Drivers update every few seconds and only the latest position matters, so use sharded in-memory cells with expiry. History goes to a stream.
- Q: Sharding drivers by geography: what breaks?
  A: Load is uneven: city centres at rush hour are hot while other areas idle, and queries near borders touch two shards. Use smaller cells assigned dynamically to servers, split hot ones, replicate for reads, and query neighbouring cells wherever they live.

### Read
- [Uber: H3 hexagonal hierarchical spatial index](https://www.uber.com/blog/h3/) — Why hexagons
- [S2 Geometry overview](https://s2geometry.io/about/overview) — Cells on a sphere
- [Redis geospatial indexes](https://redis.io/docs/latest/develop/data-types/geospatial/) — Ready-made nearby search

## Day 30: Time Series and Columnar Analytics
Goal: Explain why analytics runs on different storage from the app database, and control cost with partitions, roll-ups and cardinality limits.
Time: 70 minutes

### Learn
- **OLTP versus OLAP** — Transaction systems read or change few whole rows by key with many users. Analytics scans millions of rows but few columns. Running a yearly report on the main database evicts its cached pages and slows customers. Move data by change capture or batch export, and state how fresh reports must be.
- **Columnar storage** — Storing each column together means a query on 3 of 100 columns reads only those, and similar values compress very well: run-length, dictionary and delta encoding. Execution on batches of values uses the CPU efficiently. Updating one row is costly, so write in large batches. Parquet, ClickHouse and BigQuery work this way.
- **Skipping data** — Files store minimum and maximum per block; if data is sorted by the filtered column, most blocks are skipped. So partition by date and sort by customer or event type. Mistake: partitioning by a column with many values, producing millions of tiny files where opening files costs more than reading.
- **Time-series engines** — Data is append-mostly, recent and queried by time window. Engines group points by series (metric plus labels) and compress timestamps with delta-of-delta and values with XOR; the Gorilla paper reports about 1.37 bytes per point. Late data complicates compressed blocks, so systems limit how late it may arrive.
- **Cardinality and retention** — Each unique label combination is a new series: adding user_id to a metric can create millions and exhaust memory. Keep IDs in logs or traces instead. Store raw data for days, 5-minute roll-ups for months, hourly for years. Roll-ups must keep sum and count, or a sketch, never average percentiles.

### Build
- **Row versus column comparison** — Generate 5 million event rows with 15 columns. Store in SQLite and in Parquet, query both with DuckDB or SQLite for revenue per country per day. Report file size, time and columns read. Then sort the Parquet by date, repeat a one-day filter, and explain the difference using row-group minimum and maximum values.

### Prove
- Q: Why not run dashboards on a read replica of PostgreSQL?
  A: It protects the primary and is fine at small scale. But row storage still reads unnecessary columns, long queries can conflict with replay, and indexes suit transactions. When scans reach many gigabytes, a columnar store is much cheaper and quicker, at the cost of a pipeline.
- Q: Your metrics database keeps running out of memory after a deploy. What do you suspect?
  A: A new label with too many values, such as user ID, request ID or full URL, creating a series for each. Find metrics by series count, drop or normalise the label at ingestion, and add per-team limits so one mistake cannot break monitoring.
- Q: How do you provide unique users for any date range quickly?
  A: Store a HyperLogLog sketch per day and dimension, then merge the sketches for the requested range. Adding daily unique counts would count returning users repeatedly. If exact values are required, use bitmaps of user numbers or scan raw data, accepting more cost.

### Read
- [ClickHouse: Why is ClickHouse so fast?](https://clickhouse.com/docs/concepts/why-clickhouse-is-so-fast) — Columnar design decisions
- [Gorilla: A Fast, Scalable, In-Memory Time Series Database](https://www.vldb.org/pvldb/vol8/p1816-teller.pdf) — The compression paper
- [Apache Parquet: File format](https://parquet.apache.org/docs/file-format/) — Row groups, pages and statistics

## Day 31: Case Study - Design a Distributed Key-Value Store
Goal: Combine partitioning, replication, storage and failure handling into one coherent key-value store.
Time: 90 minutes

### Learn
- **Requirements and numbers** — put, get, delete; values up to 1 MB; tunable consistency; survives one node or zone loss; scales by adding nodes. Assume 10 TB of data, 100,000 reads and 20,000 writes per second. With 3 copies that is 30 TB; at 2 TB used per node, 15 nodes for storage, then check throughput per node.
- **API and data model** — put(key, value, context), get(key, consistency), delete(key). Context carries the version the client last saw, so the store can recognise concurrent updates. Internally store key, value, version, timestamp, tombstone flag and checksum. Decide early whether writes are blind overwrites or conditional (compare-and-set); conditional ones need a leader or consensus.
- **High-level design** — Clients call any node or a router. The coordinator hashes the key, finds its virtual partition and replicas in different zones, sends to all, and waits for the quorum. Each node runs an LSM engine with log, memtable, SSTables, Bloom filters. Membership and partition map come from gossip or a small consensus group.
- **Deep dive: consistency choice** — Leaderless quorum stays writable during failures but needs conflict resolution and repair. A Raft group per partition (replicas elect a leader, and a majority must store each write) gives linearizable reads and compare-and-set, but a partition cannot write for a short time during election. Choose from use: cart or sessions favour the first; configuration, locks or balances favour the second.
- **Deep dive: failure and growth** — For a short outage, keep hints on another node. For permanent loss, rebuild from replicas using hash-tree comparison, with limited speed. Adding nodes moves whole virtual partitions while old owners continue serving. Trace a write during movement: both old and new owners must receive it, or it disappears at the switch.

### Build
- **35-minute closed-book design** — Checklist: functional scope, assumed numbers with node count, API with version context, partition scheme, zone-aware replicas, write path to disk, read path with Bloom filters, consistency options with a chosen default, conflict handling, short and permanent failure handling, adding a node, three key metrics. Score out of 12 and redo the weakest section.

### Prove
- Q: How does a read behave when one replica returns an older version?
  A: The coordinator compares versions, returns the newest if one clearly follows the other, and sends it to the stale replica as read repair. If versions are concurrent, it returns both or applies the configured merge rule. It should not choose silently without stating data may be lost.
- Q: How do you support range scans?
  A: Hash partitioning scatters neighbours, so partition by key range instead and split ranges as they grow. This introduces hotspots for sequential keys, requiring key design or load-based splitting. Alternatively hash only the first key part and keep the second sorted inside a partition.
- Q: How do you detect silent disk corruption?
  A: Store a checksum with each block, verify it on reads and through background scanning, and fetch a good copy from another replica on mismatch. Without scanning, rarely read data could be damaged on several replicas before anyone notices, making recovery impossible.

### Read
- [Dynamo paper](https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf) — Reread sections 4 and 5 against your design
- [TiKV deep dive](https://tikv.org/deep-dive/introduction/) — A Raft-based alternative

## Day 32: Case Study - Design a Distributed Rate Limiter
Goal: Enforce limits across many servers with minimal delay, and defend the accuracy versus latency trade-off.
Time: 85 minutes

### Learn
- **Requirements and numbers** — Limit by user, API key and endpoint; add under a few milliseconds; return clear 429 responses; keep working if one part fails. Assume 1 million requests per second and 100 million active users. At about 100 bytes per user state, 10 GB fits in memory, but the request rate requires several shards.
- **API and rule model** — check(key, rule, cost) returns allowed, remaining, retry_after. Rules live in configuration: {scope, endpoint, limit, window, burst, on_failure}. Push rules to gateways and cache locally, so changes apply in seconds without a deploy. Allow a "report only" mode to measure a new rule before it blocks real customers.
- **High-level design** — Place the check in the API gateway so rejected requests cost little. The gateway computes the key and runs an atomic Lua script in a Redis cluster, sharded by key, storing tokens and last refill time with expiry. Use the Redis server's clock, avoiding differences between gateways. Emit metrics by rule.
- **Deep dive: accuracy versus delay** — A central check is accurate but adds a network trip and dependency. Purely local limits (limit / servers) are fast but wrong when traffic is uneven. Middle way: each gateway leases a batch of tokens, or counts locally and syncs every 100 ms. The excess is limited to what is spent between syncs.
- **Deep dive: failure and hot keys** — If Redis is slow, use a tiny timeout and a circuit breaker, then fall back to local limits. Fail open for general traffic, closed for login or payment abuse. One attacker makes one shard hot: remember locally that a key is blocked until its retry time, so rejected traffic never reaches Redis.

### Build
- **Design plus atomic script** — Draw the design in 25 minutes. Checklist: placement, rules distribution, algorithm with burst, atomicity, sharding, clock source, multi-region choice, failure mode, hot key, response headers. Then write the token bucket as a Redis Lua script (or Python with a lock) and prove that 1,000 parallel calls never get more than capacity + refill rate x elapsed seconds.

### Prove
- Q: How do limits work across three regions?
  A: A global counter adds cross-region delay to each request. Usually enforce a limit per region with quotas shared according to recent traffic, reconciled asynchronously. Users may briefly exceed the global total. For strict billing quotas, assign the key a home region or settle usage afterwards.
- Q: Why Lua rather than MULTI/EXEC?
  A: The decision depends on reading the current tokens and then calculating. MULTI queues commands without letting you use intermediate results, so you would need WATCH and retry under contention. A Lua script reads, decides and writes as one atomic step in a single round trip.
- Q: A legitimate customer reports random 429 errors. How do you investigate?
  A: Check which rule and key rejected them, from structured logs. Common causes: many users behind one IP, client retries multiplying traffic, bursts above bucket capacity, or uneven local limits. Compare their request timeline with the bucket state before changing the limit.

### Read
- [Envoy: Global rate limiting](https://www.envoyproxy.io/docs/envoy/latest/intro/arch_overview/other_features/global_rate_limiting) — Local plus global limiting in production
- [Redis: Scripting with Lua](https://redis.io/docs/latest/develop/programmability/eval-intro/) — Atomicity rules
- [Hello Interview: Distributed Rate Limiter](https://www.hellointerview.com/learn/system-design/problem-breakdowns/distributed-rate-limiter) — Compare with your solution

## Day 33: Case Study - Design a Unique ID Generator
Goal: Generate unique, roughly time-ordered IDs at high rate without a central bottleneck, and handle clocks that go backwards.
Time: 80 minutes

### Learn
- **Requirements and numbers** — Ask: must IDs be ordered, 64-bit, unguessable, without gaps? Assume 1 million IDs per second across 500 servers, sortable by time, fitting in 64 bits. Strict gap-free ordering requires one coordinator and is rarely needed, except for things like invoice numbers, which need a separate, slower path.
- **Options compared** — Database auto-increment: simple, central, limited. Ticket ranges: a server takes 10,000 IDs at once; quick, but order between servers is loose. UUIDv4: no coordination, 128 bits, random insertion hurts B-trees. UUIDv7: 48-bit millisecond timestamp first, standard, sortable, 128 bits. Snowflake: 64-bit and sortable but needs machine IDs.
- **Snowflake layout and flow** — 1 unused sign bit, 41 bits of milliseconds since a custom epoch (about 69 years), 10 bits for machine (1,024), 12 bits sequence (4,096 per millisecond per machine, roughly 4 million per second). Each service instance creates IDs in memory with no network call. If the sequence is full, wait for the next millisecond.
- **Deep dive: assigning machine IDs** — Two live machines sharing an ID produce duplicates. Lease IDs from etcd or ZooKeeper, renew them, and stop generating once the lease may have expired. A paused process waking after expiry is dangerous, so check lease time before every batch. Autoscaling can use up 1,024 values; release with a safety delay.
- **Deep dive: clocks** — Time sync can move a clock backwards, repeating timestamps. Keep the last timestamp: for a few milliseconds, wait; for more, refuse and alert. After restart, the last timestamp is lost, so persist it or wait briefly. IDs from different servers are ordered only as well as their clocks agree.

### Build
- **Thread-safe Snowflake** — In 30 minutes write a Python generator with injectable clock, sequence overflow handling and rollback protection, plus a decode function. Acceptance: 8 threads create 1 million IDs with no duplicates; a simulated 5 ms rollback waits; a 10 s rollback raises an error; IDs from one instance strictly increase. Then draw machine-ID leasing.

### Prove
- Q: Can you use these IDs to order chat messages?
  A: Roughly. Within one generator they increase, but between servers clock differences can swap messages milliseconds apart. If order matters, assign a sequence number per chat at the single partition that stores it. Use the Snowflake ID for uniqueness and approximate sorting.
- Q: Why not simply use UUIDv7?
  A: Often you should: no machine ID management, a standard format and time order. Reasons against it are 128-bit storage in every index and foreign key, systems requiring 64-bit integers, and creation time being visible. State these costs rather than building a service automatically.
- Q: Are Snowflake IDs safe in public URLs?
  A: They are not secret. They reveal creation time, and a person can estimate volume or guess neighbours. Authorisation must always be checked, never replaced by an unguessable ID. If enumeration matters, expose a separate random identifier mapped to the internal one.

### Read
- [RFC 9562: Universally Unique IDentifiers](https://www.rfc-editor.org/rfc/rfc9562) — UUIDv7 definition and ordering advice
- [Twitter: Announcing Snowflake](https://blog.x.com/engineering/en_us/a/2010/announcing-snowflake) — The original reasoning
- [Discord: Snowflake IDs](https://discord.com/developers/docs/reference) — See the Snowflakes section for a real layout in a public API

## Day 34: Review and Mock Interview 1
Goal: Recall the data phase without notes, then pass a full timed mock on a storage-heavy problem.
Time: 90 minutes

### Learn
- **Rebuild the decision map** — From memory, draw a page linking needs to tools: point lookup, range scan, heavy writes, text, nearby, analytics, unique count, strict invariant. For each write the store or structure, the reason and its main weakness. Compare with Days 15-30 and mark every item you could not explain.
- **Explain ten trade-offs aloud** — Two minutes each: B-tree/LSM, cache delete/set, sync/async replication, range/hash partition, local/global index, optimistic/pessimistic, quorum sizes, normalised/denormalised, LWW/version vector, exact/approximate. Use the form "X gives A but costs B, so I choose it when C". Record and listen for vague words such as fast or scalable.
- **Repair the three weakest topics** — Pick the lowest three from the two exercises. For each, reread only that day's Prove answers, rewrite one from memory with a concrete example, and run the small experiment again if you cannot predict its result. Do not reread everything: retrieving from memory teaches more than familiarity.

### Build
- **Mock 1: photo comments at scale** — In 45 timed minutes design comments for 100M daily users: add, delete, newest-first list, reply count, and one post receiving 5,000 comments per second. Record it. Score 0-2 each: scope, numbers, API with cursor, schema and shard key, cache, hot post, failure, trade-offs, time control, clarity. Target 14 of 20; write the two lowest areas.

### Prove
- Q: Which shard key would you choose for comments, and what is its weakness?
  A: post_id, so listing one post's comments reads one partition in time order. Its weakness is a viral post, whose writes all hit one partition. Split only detected hot posts into numbered buckets and merge on read, leaving normal posts simple.
- Q: Is the comment count allowed to be wrong?
  A: Temporarily, yes. Keep comments as the source of truth and update a counter asynchronously in batches, so a viral post does not contend on one row. Make updates idempotent and recalculate periodically. Show "12K" at large sizes, where exactness has no user value.
- Q: How do users see their own comment immediately if reads use replicas?
  A: The client can insert the returned comment into the screen straight away. For later reads, send a log position or route that user to the leader for a few seconds after writing. Do not make every viewer read from the leader for one user's benefit.

### Read
- [Jepsen: Consistency models](https://jepsen.io/consistency) — Map to review isolation and consistency terms
- [Hello Interview: System design key technologies](https://www.hellointerview.com/learn/system-design/in-a-hurry/key-technologies) — Free revision summary
