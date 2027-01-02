# Phase: Data at Scale
Outcome: You can choose, model, index, replicate and partition a datastore from its access patterns, explain its internals, and design storage systems yourself.

## Day 15: Storage Engines - B-Trees, LSM Trees and the WAL
Goal: Explain what physically happens on a write and a read in both engine types, and choose one for a workload.
Time: 75 minutes

### Learn
- **Write-ahead log** — A database first adds each change to the end of a log file, and only later updates the real data files. It is like a ship's logbook: write it down at once, tidy up later.
  Word: WAL — short for write-ahead log
  Word: fsync — the command that forces data out of memory and onto the disk, so that it survives a power cut
  - Why it is safe: after a crash, the database reads the log and repeats every change that is missing in the data files
  - Why it is fast: adding to the end of one file is much cheaper than changing pieces all over the disk
  - Group commit: many transactions share one fsync. If one takes 1 ms and nobody shares, the limit is 1,000 transactions per second. With 50 sharing each, it is 50,000
  - Why fsync must stay on: without it, a power cut can damage the data beyond repair
  Learn: [Write-Ahead Logging (PostgreSQL docs)](https://www.postgresql.org/docs/current/wal-intro.html) — the whole page, it is short
  Done: you can tell what happens when the power fails after the log is written, but before the data file is updated. Nothing is lost.
- **B-tree engine** — PostgreSQL, MySQL and SQLite keep their indexes in a B-tree. It works like the signs in a library: floor, shelf, book. A few steps find one row among billions.
  Word: page — the block that is read and written as one piece: 8 KB in PostgreSQL, 16 KB in InnoDB
  Word: InnoDB — the storage engine of MySQL, the part that puts the data on disk
  Word: heap — here: the file where PostgreSQL keeps its rows in no special order
  - Why the tree stays flat: if a page holds 300 keys, 3 levels reach 27 million rows and 4 levels reach 8.1 billion. The top levels stay in memory
  - A write changes the page where the key belongs, anywhere on the disk. A full page is split into two
  - InnoDB keeps whole rows in the primary key's tree. Its other indexes store the primary key, so they search twice
  - In PostgreSQL, every index points into the heap
  Learn: [B-trees and database indexes (PlanetScale)](https://planetscale.com/blog/btrees-and-database-indexes) — from "What is a B-tree?" to "B+trees in MySQL", then "Pages and InnoDB"
  Done: you can calculate why 4 levels are enough for a billion rows, and say where MySQL and PostgreSQL keep the rows.
- **LSM tree engine** — Databases such as Cassandra and RocksDB never change a file that they have written. New data goes into a sorted table in memory, the memtable. When it is full, it is saved as a new sorted file. This is called a log-structured merge tree, or LSM tree.
  Word: SSTable — "sorted string table": such a file, sorted by key and never changed afterwards
  Word: tombstone — a marker that says "this key is deleted", because the old files can't be changed
  - The way of a write: first the log, then the memtable. No search on the disk, so it is very fast
  - The way of a read: first the memtable, then the files from new to old, until the key is found
  - Each file has a Bloom filter, so a read skips most files that don't have the key
  Learn: [Mini-LSM Course Overview](https://skyzh.github.io/mini-lsm/00-overview.html) — only "Overview of LSM" with "Write Path" and "Read Path". It calls the files SSTs
  Done: you can draw the way of one write and one read, and say why a key that doesn't exist is the slowest to look for without Bloom filters.
- **Compaction and its cost** — An LSM engine gets more files all the time, with old values and tombstones in them. So a background job keeps merging them into fewer files. That makes later reads faster.
  Word: compaction — merging several sorted files into one, where only the newest value of each key survives
  - Size-tiered: wait until there are a few files of similar size, then merge them. Little rewriting, but more files to read, and up to twice the space during a big merge
  - Leveled: each level is about 10 times larger than the one above, and below the top one, no key is in two files of a level. Better for reads and space, but more rewriting
  - The danger: if writes come in faster than compaction can merge, files pile up, reads get slow, and in the end the engine holds back the writes. So watch the number of waiting compactions
  Learn: [Compaction overview (Cassandra docs)](https://cassandra.apache.org/doc/latest/cassandra/managing/operating/compaction/overview.html) — from "What is compaction?" to "How does compaction work?". The points above explain the two kinds
  Done: you can say why size-tiered suits a log that is hardly ever read, and leveled suits user profiles that are read all day.
- **Three amplifications** — Every engine does more work than you asked for. This is called amplification. There are three kinds, and no engine keeps all three small.
  Word: write amplification — bytes written to the disk for each byte that you saved
  Word: read amplification — pages or files that are read for one query
  Word: space amplification — disk space used for each byte of data that is still valid
  - B-tree: you change a row of 100 bytes, and a whole page of 8 KB is written, about 80 times as much
  - LSM: each row goes to the log, to a file, and again into a new file at every compaction
  - A good interview answer: a B-tree for many reads, ranges and steady response times. An LSM tree when a huge stream of writes comes in
  Learn: [B-Tree versus LSM-Tree (TiKV)](https://tikv.org/deep-dive/key-value-engine/b-tree-vs-lsm/) — read "Metrics" and the last paragraph of "Summary". You can skip the formulas
  Done: an app saves 1 GB. The disk writes 12 GB, 2 GB stay on it, and each query reads 3 files. You can give the three numbers: write 12, read 3, space 2.

### Build
- **Mini LSM store** — You write a tiny database in about 100 lines of Python. Afterwards Cassandra and RocksDB are no longer a black box, because you have built the same parts yourself.
  1. Write a class `Store` with `put(key, value)`. It adds one line of JSON to `wal.log`, calls `flush()` and `os.fsync(log.fileno())` on that file, and only then changes a dict. This dict is the memtable.
  2. When the dict has 1,000 keys, write it sorted by key into a new file such as `sst_0001`, and call fsync on that file too. Only then empty the dict and the log.
  3. `delete(key)` is a `put` with the value `None`. This is your tombstone.
  4. `get(key)` looks in the dict first, then in the files from new to old. Count how many files it checks.
  5. When the program starts, read the sorted files and then replay `wal.log` into the dict.
  6. `compact()` saves the dict as a file, and merges all files into one. The newest value of each key wins. Tombstones may be dropped here only because you merge all the files at once. Otherwise an older file could bring the deleted key back.
  7. Test it. Save 10,000 keys, delete 100 of them, and then end the program brutally with `os._exit(1)`. Start it again and read every key, before and after `compact()`.
  Done: the 100 deletes come back from the log, and deleted keys stay deleted after `compact()`. Reading every key checks about 5.5 files on average before and 1 after. A key that never existed needs 10 files before and 1 after. Now remove the two calls in step 1 and repeat with an empty folder: the 100 deletes are lost.

### Prove
- Q: Why do Cassandra and RocksDB favour writes over reads?
  A: They use LSM trees. A write only adds a line to the log and updates a table in memory, so it never has to search for the right page on the disk. A read may have to look in memory and in several sorted files. Bloom filters, caches and compaction make this cheaper, but the extra work never disappears completely.
- Q: Why can deleting many rows make an LSM database slower?
  A: A delete doesn't remove anything at first, it adds a tombstone. A query over a range of keys must read all these markers and skip them, until compaction removes them. In a database with several copies they must stay for a while, so that every copy hears about the delete. Tables used as a queue suffer most. It helps to group the data by time and drop whole files.
- Q: If everything is written to the log first, why have data files at all?
  A: The log is sorted by time, not by key. To find one row you would have to read the whole log, and a restart after a crash would take longer every day. Data files make searching fast. From time to time the database makes a checkpoint: all changes up to this point are now in the data files, so the older part of the log can go.

### Read
- [The Secret Sauce Behind NoSQL: LSM Tree (ByteByteGo, video)](https://www.youtube.com/watch?v=I6jB0nM9SKU) — the LSM tree as a short animation, 7.5 minutes
- [RocksDB Overview](https://github.com/meta/rocksdb/wiki/RocksDB-Overview) — a real LSM engine. Read "3. High Level Architecture" and skim the rest
- [CMU Database Group (videos)](https://www.youtube.com/@CMUDatabaseGroup) — a free university course. Open the newest playlist "Intro to Database Systems (15-445/645)" and watch the lectures on storage and indexes

## Day 16: Indexing and Reading EXPLAIN
Goal: Design a composite index for a query, predict the plan, and prove the improvement with EXPLAIN ANALYZE.
Time: 75 minutes

### Learn
- **Composite index order** — An index can have several columns. It is then sorted like a phone book: by last name, and inside each last name by first name. You find "Rao, Asha" at once. But to find everyone called Asha, you must read the whole book.
  Word: composite index — an index on two or more columns
  - An index on `(a, b, c)` helps with a search on `a`, on `a` and `b`, or on all three. It hardly helps with `b` alone. PostgreSQL 18 and later can skip through it if `a` has only a few different values
  - The order to choose: first the columns with `=`, then the one column with a range (`>`, `<`) or the sorting
  - Why the range comes last: for `age > 30` you read a long stretch of the index. Columns after `age` can't make this stretch shorter
  Learn: [Concatenated Indexes (Use The Index, Luke)](https://use-the-index-luke.com/sql/where-clause/the-equals-operator/concatenated-keys) — the whole page. Skip the long plans of other databases
  Done: for `WHERE city = 'Pune' AND age > 30` you choose `(city, age)`, and can explain with the phone book why `(age, city)` reads far more.
- **Covering indexes** — An index normally tells the database where the row is, and then the row must be fetched from the table. If the index already holds every column that the query needs, this second step disappears.
  Word: covering index — an index that contains everything one query asks for
  Word: index-only scan — answering a query from the index alone
  - Example: `SELECT total FROM orders WHERE user_id = 7` needs only an index on `(user_id, total)`
  - PostgreSQL can also carry a column along without sorting by it: `CREATE INDEX ON orders (user_id) INCLUDE (total)`
  - The price: the index gets bigger, and changing `total` now means changing the index too
  - In PostgreSQL this works well only if `VACUUM`, the clean-up job, ran recently. Otherwise the database looks at the table again, to check that the row is still valid
  Learn: [Index-Only Scan (Use The Index, Luke)](https://use-the-index-luke.com/sql/clustering/index-only-scan-covering-index) — the text at the start, and "INCLUDE: Non-key Columns"
  Done: you can say which column you must add so that `SELECT status FROM orders WHERE user_id = 7` never opens the table.
- **Selectivity and why indexes are ignored** — Sometimes the database has an index and doesn't use it. Often it is right. If you need a third of a book, you read it from front to back, and don't look up every page in the index.
  Word: planner — the part of the database that chooses how to run your query
  Word: sequential scan — reading the whole table from start to end
  Word: selectivity — the share of the rows that a condition keeps
  - Take 100 rows per page, and a search that keeps 1% of them, spread at random. It already touches 63% of all pages, because 0.99 to the power of 100 is about 0.37
  - A column with few values, such as `status`, is a poor index alone. A partial index stores only the rows you search for: `... WHERE status = 'pending'`
  - The planner estimates with statistics about your data. After a big change they are old, and it chooses badly. `ANALYZE` renews them
  Learn: [Why isn't Postgres using my index? (pgMustard)](https://www.pgmustard.com/blog/why-isnt-postgres-using-my-index) — from "The two main reasons" to "Bad row count estimates"
  Done: you can name three reasons for a sequential scan, and say which one means that everything is fine.
- **Reading a plan** — `EXPLAIN` shows the planner's steps as a tree. `EXPLAIN ANALYZE` also runs the query and shows what really happened. So be careful: a `DELETE` really deletes.
  Word: node — here: one step of the plan, such as a scan, a sort or a join (putting rows of two tables together)
  - Read from the innermost line outwards. The deepest lines run first and pass their rows up
  - Compare the two `rows` numbers, the estimate and the real one. If they differ by 100 times, the planner was working with a wrong picture
  - `loops=1000` means the step ran 1,000 times, and the time is the average of one run. 0.05 ms is then really 50 ms
  - Warning signs: many "Rows Removed by Filter", a sort with "external merge" (it didn't fit in memory), a nested loop (for each row here, search there) over many rows
  - "Buffers" shows how many pages were read. Before version 18, ask for it with `EXPLAIN (ANALYZE, BUFFERS)`
  Learn: [Reading a Postgres EXPLAIN ANALYZE Query Plan (thoughtbot)](https://thoughtbot.com/blog/reading-an-explain-analyze-query-plan) — the whole article
  Done: you can take the plan in the article and say which step runs first, and where the estimate is close to the real number of rows.
- **What indexes cost** — An index is a second, sorted copy of some columns. Every new row must be put into every index at the right place. So indexes make reading faster and writing slower.
  Word: HOT update — a cheap update in PostgreSQL that leaves all indexes alone. It is impossible if you change an indexed column
  - Unused indexes cost the same as useful ones, and take up memory and disk. Look for them from time to time and delete them
  - A function hides the column: `lower(email) = 'a@b.com'` can't use an index on `email`. Create one on `lower(email)` instead
  - `LIKE 'abc%'` can use a sorted index, `LIKE '%abc'` can't, just as you can't look up the end of a name in a phone book. For searches inside text there are trigram indexes, which store every piece of three letters
  Learn: [Insert (Use The Index, Luke)](https://use-the-index-luke.com/sql/dml/insert) — the whole page. Look at the figure: the first index costs the most
  Done: you can explain to a colleague why "let's index every column" is a bad plan, and name one search where an index on the column doesn't help.

### Build
- **Tune three queries** — You make three slow queries fast and measure it. One of them gets slower first, and finding out why is the best part. SQLite is enough, because it comes with Python.
  1. Save this as `orders.py` and run it once. It creates 2 million orders of the year 2026 in about 10 to 20 seconds.

  ```
  import random, sqlite3
  from datetime import datetime, timedelta

  def rows(n):
      r, start = random.Random(1), datetime(2026, 1, 1)
      for _ in range(n):
          when = start + timedelta(seconds=r.randrange(365 * 86400))
          status = "pending" if r.random() < 0.01 else "done"
          yield r.randrange(20_000), status, when.isoformat(" "), r.randrange(500, 20_000)

  db = sqlite3.connect("orders.db")
  db.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, user_id INT, status TEXT, created_at TEXT, total INT)")
  db.executemany("INSERT INTO orders (user_id, status, created_at, total) VALUES (?, ?, ?, ?)", rows(2_000_000))
  db.commit()
  ```

  2. Write the three queries in a second file. A: the latest 20 orders of user 42. B: the 100 oldest orders with `status = 'pending'` and `created_at < '2026-12-30'`. C: `user_id` and `sum(total)` for everyone since `'2026-12-01'`, with `GROUP BY user_id`.
  3. For each one, print the time with `time.perf_counter()`, and the plan with `EXPLAIN QUERY PLAN` in front of the query. `SCAN` means reading everything, `SEARCH` means using the order of an index.
  4. Write down the index you want for A, and only then create it: `CREATE INDEX i_user ON orders (user_id, created_at)`. Measure all three again. C is now slower. Look at its plan.
  5. For B, create a partial index: `CREATE INDEX i_pending ON orders (created_at) WHERE status = 'pending'`. For C, create a covering index with the name `i_month` on `(created_at, user_id, total)`, and make SQLite use it by writing `FROM orders INDEXED BY i_month`.
  6. Measure the size of each index: multiply `PRAGMA page_count` by `PRAGMA page_size`, before and after creating it.
  7. In two new, empty databases, insert 200,000 rows: one without indexes, and one with your three and a fourth on `(status)`. Compare the times.
  8. Optional, with PostgreSQL from day 17: run A there with `EXPLAIN ANALYZE`, and compare the estimated with the real rows.
  Done: you have a table with plan, time and size before and after. Expect A and B to fall from roughly 200 or 300 ms to about 1 ms. C rises to over 1 second after step 4, because SQLite walks through the whole index of A to avoid sorting, and then falls to about 100 ms. The partial index has less than 1 MB, the other two over 60 MB each. Inserting with four indexes is more than 10 times slower.

### Prove
- Q: Query: WHERE user_id = ? AND created_at > ? ORDER BY created_at DESC LIMIT 20. Which index?
  A: A composite index on `(user_id, created_at DESC)`. The `=` column comes first and leads to the part of the index that belongs to one user. There, the orders are already sorted by time. So the database reads 20 entries and stops, with no sorting. With the columns the other way round, it would read the recent orders of all users.
- Q: You added an index, but the planner still does a sequential scan. Why?
  A: Perhaps it is right: the query keeps too many rows, or the table is tiny. Otherwise the statistics may be old, or the index can't be used, because the condition puts the column inside a function or compares it with another data type. Look at the estimated and the real rows in `EXPLAIN ANALYZE` before you try to force anything.
- Q: How do you add an index to a busy production table?
  A: In PostgreSQL, use `CREATE INDEX CONCURRENTLY`. Writes can continue while it runs. But it takes longer, can't run inside a transaction, and leaves an invalid index behind if it fails. So do it at a quiet time, watch the disk space and whether the replicas keep up, and drop an invalid index before you try again.

### Read
- [Use The Index, Luke](https://use-the-index-luke.com/) — the best free guide to SQL indexes. Chapters 1 and 2 are the most useful
- [Using EXPLAIN (PostgreSQL docs)](https://www.postgresql.org/docs/current/using-explain.html) — the official explanation of every number in a plan. Long, so start with "EXPLAIN Basics"

## Day 17: Transactions, Isolation and MVCC
Goal: Name the anomaly in a concurrent workload and pick the weakest isolation level or constraint that prevents it.
Time: 75 minutes

### Learn
- **What ACID really promises** — You move 100 from your account to a friend. That is two changes: minus 100 here, plus 100 there. A transaction makes sure that you never get only one of them. ACID is the short name for its four promises.
  Word: commit — finish a transaction and make its changes count. The opposite is a rollback, which undoes them all
  - Atomicity: all or nothing, even if the server crashes halfway. It says nothing about other users at the same moment
  - Consistency: your rules always hold. This is mostly your job: the database only checks rules that you give it, such as "no negative balance"
  - Isolation: how much transactions notice of each other while they run. You can choose how strict this is
  - Durability: what is committed survives a crash. But if the copy on a second server comes a moment later, the newest data may exist only once
  Learn: [Transactions (PostgreSQL tutorial)](https://www.postgresql.org/docs/current/tutorial-transactions.html) — the page up to the part about savepoints
  Done: you can say which letter protects you from a power cut in the middle of a transfer (A), and which one from two people who book at the same time (I).
- **Anomalies to recognise** — If transactions run at the same time, strange results are possible. Each of them has a name. Interviewers describe the situation and want to hear the name.
  Word: anomaly — a wrong result that could not happen if the transactions ran one after the other
  - Dirty read: you see a change that is not committed yet, and that may still be undone
  - Non-repeatable read: you read the same row twice, and it has changed in between
  - Phantom: you repeat a search, and new rows have appeared
  - Lost update: the balance is 100. Two people read it. One takes 30 and writes 70, the other takes 50 and writes 50. The first payment has vanished. Correct would be 20
  - Write skew: two doctors are on call, and one must stay. Each one checks, sees two, and leaves. They changed different rows, so nobody noticed the conflict. Now there is no doctor
  Learn: [Database Transactions (PlanetScale)](https://planetscale.com/blog/database-transactions) — "Isolation Levels" and "Concurrent writes". The doctors are not in it, the point above is enough
  Done: you can tell a short story for each of the five, without looking.
- **Isolation levels in real databases** — The isolation level decides which anomalies can happen. Stricter means fewer surprises, but more waiting or more failed transactions. The trap: the same name means different things in different databases.
  Word: snapshot — a frozen picture of the data at one moment
  - Read Committed: every single statement gets a fresh snapshot. This is the default in PostgreSQL. Lost updates are possible
  - Repeatable Read in PostgreSQL: one snapshot for the whole transaction, also called snapshot isolation. No phantoms, and a lost update ends with an error. Write skew is still possible
  - Repeatable Read in MySQL (InnoDB), the default there: it does not notice a lost update
  - Serializable: the result is always as if the transactions had run one after the other
  - So in an interview, always say which database you mean
  Learn: [Transaction Isolation (PostgreSQL docs)](https://www.postgresql.org/docs/current/transaction-iso.html) — the first part with the table, "Read Committed Isolation Level" and "Repeatable Read Isolation Level"
  Done: you can name, for PostgreSQL, the weakest level that stops a lost update (Repeatable Read) and the one that stops write skew (Serializable).
- **MVCC** — How can you read a row while someone else is changing it? The database keeps several versions of the row. You see the old one, until the new one is committed.
  Word: MVCC — "multiversion concurrency control": many versions, so that people can work at the same time
  Word: vacuum — the job in PostgreSQL that removes row versions nobody can see any more
  - Each version carries the numbers of the transactions that created it and replaced it. Your snapshot decides which version is right for you
  - The gain: reading never blocks writing, and writing never blocks reading
  - The price: old versions stay behind. 1,000 updates of one row can leave 1,000 dead versions
  - The danger: a transaction that stays open for hours may still need the old versions. So vacuum must keep them, and tables get bigger and slower. Raise an alarm when a transaction gets too old
  Learn: [Database Transactions (PlanetScale)](https://planetscale.com/blog/database-transactions) — "Consistent Reads" and "Multi-row versioning in Postgres". Press the play buttons
  Done: you can draw a row that was changed twice, with its three versions, and say which one a transaction sees that began between the two changes.
- **Serializable and retries** — Serializable is the strictest level. You write your code as if you were alone in the database. In return, the database may refuse your transaction, and you have to run it again.
  Word: serializable — the result equals some order in which the transactions run one after the other
  Word: SQLSTATE 40001 — the error code for "this transaction doesn't fit with the others, try again"
  - PostgreSQL lets everyone work, looks for dangerous patterns, and stops one of the transactions. MySQL uses locks, so others wait
  - Repeat the whole transaction: read again, decide again, write again. Repeating only the last `UPDATE` would use old facts
  - Keep transactions short, so that fewer of them collide
  - Never send an email inside: a transaction that runs three times would send three
  Learn: [Serialization Failure Handling (PostgreSQL docs)](https://www.postgresql.org/docs/current/mvcc-serialization-failure-handling.html) — the whole page, it is short
  Done: you can write the retry loop in a few lines of pseudocode, with a highest number of tries, and the email after the commit.

### Build
- **Produce write skew and fix it** — You let both doctors go home, in a real database, and then prevent it in two ways. After this, isolation levels are something you have seen and not only read about.
  1. Install PostgreSQL with the free installer from postgresql.org/download/windows, and remember the password you choose. Open "SQL Shell (psql)" from the Start menu twice. Press Enter at each question until it asks for the password. These are your sessions A and B.
  2. In A, create the table:

  ```
  CREATE TABLE doctors (name text PRIMARY KEY, on_call boolean NOT NULL);
  INSERT INTO doctors VALUES ('Asha', true), ('Ben', true);
  ```

  3. Type the next lines in both windows, always one line in A and then the same line in B. In B, use `'Ben'` instead of `'Asha'`.

  ```
  BEGIN ISOLATION LEVEL REPEATABLE READ;
  SELECT count(*) FROM doctors WHERE on_call;
  UPDATE doctors SET on_call = false WHERE name = 'Asha';
  COMMIT;
  ```

  4. Both saw 2, and both commits worked. Look at the table: nobody is on call. That is write skew.
  5. Fix 1: reset with `UPDATE doctors SET on_call = true;`. Repeat step 3 with `SERIALIZABLE` instead of `REPEATABLE READ`. The second `COMMIT` fails. Copy the error. Then repeat the whole transaction in B. The count is now 1, so Ben must stay: type `ROLLBACK;`.
  6. Fix 2: reset again. Start with a plain `BEGIN;` in both, and replace the count by `SELECT name FROM doctors WHERE on_call FOR UPDATE;`. This locks the rows it finds. B now waits. Finish A with its `UPDATE` and `COMMIT`, and look at what B gets.
  7. Write both runs down as a timeline: one column for A, one for B, one line per step.
  Done: your timeline shows the run with no doctor on call, and both fixes. You have the exact error, "could not serialize access due to read/write dependencies among transactions". And you can explain why B sees only one doctor after waiting in step 6.

### Prove
- Q: Does wrapping "read balance, then write balance - 100" in a transaction make it safe?
  A: Not at Read Committed. Two transactions can read the same balance, and the second write replaces the first. The best way is one single statement: `UPDATE ... SET balance = balance - 100 WHERE id = ? AND balance >= 100`. Or lock the row first with `FOR UPDATE`. Or use a stricter level and retry: Repeatable Read is enough in PostgreSQL. MySQL needs Serializable, because its Repeatable Read doesn't notice lost updates.
- Q: Snapshot isolation prevents dirty reads and phantoms. Why is it not serializable?
  A: Two transactions can read the same snapshot and then change different rows. No row was changed twice, so the database sees no conflict. But together they give a result that is impossible if one runs after the other, like the two doctors who both leave. This is write skew. Lock the rows that you read, or use Serializable.
- Q: Why is a transaction idle for six hours harmful even if it holds no locks you care about?
  A: It may still need the old row versions from six hours ago, so vacuum isn't allowed to remove them. Tables and indexes fill up with dead rows, reading gets slower and the disk fills up. Set `idle_in_transaction_session_timeout`, so that the database ends such sessions. Run long reports on a replica or in a separate database for analysis.

### Read
- [Hermitage: Testing the "I" in ACID (Martin Kleppmann)](https://martin.kleppmann.com/2014/11/25/hermitage-testing-the-i-in-acid.html) — why isolation levels are so confusing, and a real theft that used a race
- [Hermitage test results](https://github.com/ept/hermitage) — a table that shows what each database really prevents. The tests are some years old
- [A Critique of ANSI SQL Isolation Levels](https://www.microsoft.com/en-us/research/publication/a-critique-of-ansi-sql-isolation-levels/) — the 1995 research paper that defined snapshot isolation and write skew. Hard, so only if you are curious

## Day 18: Locking, Hot Rows and Optimistic Control
Goal: Prevent double booking and lost updates while keeping throughput on a heavily contended row.
Time: 65 minutes

### Learn
- **Pessimistic locking** — You expect trouble, so you lock first. It is like a changing room in a shop: you lock the door, and the others wait outside until you come out.
  Word: pessimistic locking — lock the row before you read and change it
  Word: throughput — how much work is finished per second
  - In SQL: `SELECT ... FOR UPDATE` locks the rows it finds until your transaction ends. Everyone else who wants to change them waits
  - Good when many people want the same row, and doing the work again would be expensive
  - The limit: if each transaction holds the lock for 10 ms, one row can be changed at most 100 times per second
  - Never call a payment service while you hold the lock. If it takes 2 seconds, everyone else waits 2 seconds too
  Learn: [What is SELECT FOR UPDATE in SQL? (Cockroach Labs)](https://www.cockroachlabs.com/blog/select-for-update/) — down to the end of "How does SELECT FOR UPDATE work in action?"
  Done: you can calculate how many buyers per second one stock row can serve if the lock is held for 4 ms: 250.
- **Optimistic locking** — You expect no trouble, so you don't lock. You only check at the end whether somebody was faster, as when two people edit the same web page and the second one is told "this page has changed".
  Word: optimistic locking — change the row only if it still has the version number that you read
  - Example: you read version 7. Then `UPDATE items SET stock = 4, version = 8 WHERE id = 1 AND version = 7`
  - If this changes 0 rows, somebody was first. Read again and retry, or tell the user
  - Very good when two people rarely want the same row: nobody ever waits
  - Bad when everybody wants the same row. If 20 clients start together and only one wins each round, they need up to 20 + 19 + ... + 1 = 210 tries for 20 changes
  Learn: [Optimistic versus Pessimistic Locking (Vlad Mihalcea)](https://vladmihalcea.com/optimistic-vs-pessimistic-locking/) — from "Conflicts" to "Optimistic Locking"
  Done: you can write the `UPDATE` with the version check from memory, and say what it means when 0 rows were changed.
- **Constraints as the final guard** — Your code asks "is seat 12 free?" and then books it. Two servers can ask at the same moment, and both hear "yes". A rule inside the database has no such gap.
  Word: exclusion constraint — a rule in PostgreSQL that refuses a row that conflicts with another one, for example two bookings at overlapping times
  - For seats: a unique constraint on `(event_id, seat_id)`. The second booking fails, whatever your code does
  - For rooms, a unique constraint is not enough, because 10:00 to 11:00 and 10:30 to 11:30 are different values. An exclusion constraint compares whole time ranges
  - Use locks so that people get a friendly answer, and constraints so that the data is always right
  Learn: [Range Types (PostgreSQL docs)](https://www.postgresql.org/docs/current/rangetypes.html) — only "Constraints on Ranges". It shows the room booking
  Done: you can say which constraint you would use for cinema seats and which for meeting rooms, and what your code does when the database refuses the row.
- **Hot rows** — One video goes viral, and a million people press "like". If all of them change the same counter row, they form one long queue, and more servers don't help.
  Word: hot row — one row that very many clients want to change at the same time
  - Split it: use 10 counter rows, add to a random one, and sum them up when you read. Each row then gets a tenth of the writes
  - Collect it: write each like as a new row, or into a queue, and add them up every few seconds
  - Why splitting is harder for stock: 3 tickets are left, but they are in rows 2, 5 and 9. A buyer who looks only in row 1 hears "sold out"
  Learn: [The slotted counter pattern (PlanetScale)](https://planetscale.com/blog/the-slotted-counter-pattern) — the beginning and "Tradeoffs of the slotted counter pattern"
  Done: you can choose for a like counter and for the last 100 tickets, and say why the answers differ.
- **Deadlocks and SKIP LOCKED** — On day 5 you saw two threads that wait for each other forever. The same happens with rows. A database notices this and ends one of the two transactions with an error.
  Word: SKIP LOCKED — an addition to `FOR UPDATE`: don't wait for locked rows, take the next free ones
  - Prevent it: lock rows always in the same order, such as the smallest ID first. Retry the transaction that was ended
  - Many workers, one table of jobs: with a plain `FOR UPDATE`, all of them wait for the same first job
  - With `SELECT id FROM jobs WHERE status = 'pending' ORDER BY id LIMIT 1 FOR UPDATE SKIP LOCKED`, each worker gets a different job
  - If a worker crashes, its transaction ends and the job is free again. So PostgreSQL can be a simple queue
  Learn: [Using FOR UPDATE SKIP LOCKED for queues (Netdata)](https://www.netdata.cloud/academy/update-skip-locked/) — "The Classic Job Queue Problem" and "The Elegant Solution", with "Building A Robust Worker"
  Done: you can explain what three workers do with jobs 1 to 5, with and without `SKIP LOCKED`.

### Build
- **Sell 100 tickets to 1,000 buyers** — You write the same shop in four ways: one is wrong, three are right. Then you see which right one is fast. SQLite and Python are enough.
  1. In `tickets.py`, create `tickets.db` with a table `event (id, left_over, version)` holding one row `(1, 100, 0)`, and an empty table `sales (buyer)`. Run `PRAGMA journal_mode=WAL` once, so that reading and writing don't block each other. Reset both tables before every test.
  2. Let 1,000 buyers run on 20 threads, with `ThreadPoolExecutor(20).map(buy, range(1000))`. Give every thread its own connection in a `threading.local()`: `sqlite3.connect("tickets.db", isolation_level=None, timeout=60)`.
  3. Naive: read `left_over`, wait 5 ms with `time.sleep(0.005)` as if there were work to do, then write the number minus 1 and add a row to `sales`.
  4. Lock: the same, but between `BEGIN IMMEDIATE` and `COMMIT`. This is SQLite's replacement for `FOR UPDATE`. It locks the whole database, while PostgreSQL would lock only the row.
  5. Version: read both numbers, wait the 5 ms, and then run the `UPDATE` with `AND version = ?`. If `rowcount` is 0, count a retry and start again.
  6. One statement: `UPDATE event SET left_over = left_over - 1 WHERE id = 1 AND left_over > 0`. Add the sale only if `rowcount` is 1, in the same transaction.
  7. For each way, print the number of sales, the total time and the retries.
  Done: the naive way sells far more than 100 tickets, in our tests between 500 and 1,000, and you can explain it with two buyers who read the same number. The other three sell exactly 100. The lock needs more than 5 seconds, because 1,000 buyers wait 5 ms one after the other. The version check has over 100 retries but is much faster. The single statement has no retries and is about as fast.

### Prove
- Q: How do you hold a seat for 10 minutes while the user pays?
  A: Not with a database lock. Store it as data: status `HELD`, the user, and a time `expires_at`. Set it with one `UPDATE` that works only if the seat is free or the old hold has run out. When the payment arrives, check that the hold still belongs to this user. Check the time whenever you read the seat. A clean-up job is useful, but nothing should depend on it.
- Q: When is optimistic locking the wrong choice?
  A: When many clients change the same row at once, as in a flash sale. Almost all of them fail, try again, and the database does work for nothing. Better are a single `UPDATE` with a condition, a very short lock, or a queue that handles the requests for this item one after the other.
- Q: Your job workers sometimes deadlock updating several accounts. What do you do?
  A: Let every transaction lock the accounts in the same order, for example sorted by ID. Then two transactions can't wait for each other in a circle. Keep transactions small, and retry the one that the database ended. If it still happens, the database log shows both statements, and so the place in the code with a different order.

### Read
- [Explicit Locking (PostgreSQL docs)](https://www.postgresql.org/docs/current/explicit-locking.html) — "Row-Level Locks" and "Deadlocks" are the useful parts
- [SELECT (PostgreSQL docs)](https://www.postgresql.org/docs/current/sql-select.html) — search for "The Locking Clause" to see every form of `FOR UPDATE`, including `NOWAIT` and `SKIP LOCKED`

## Day 19: Data Modelling by Access Pattern
Goal: Turn a list of queries into a schema, normalised or denormalised, and defend each duplicated field.
Time: 65 minutes

### Learn
- **List access patterns first** — Before you build a kitchen, you ask what will be cooked there. With data it is the same: first write down every question that the app will ask, then design the tables.
  Word: schema — the plan of your data: which tables exist, with which columns and rules
  - Write down for each question: what you search by, how it is sorted, how many rows, how often per second, how fast, and how fresh the answer must be
  - Example: "the last 20 trips of one rider, newest first, 500 times per second, under 50 ms, a few seconds old is fine"
  - Mark the three that are asked most often, and design for those
  - Two typical mistakes: a beautiful schema that needs five joins for the most popular page, and one that is built around a report that runs once a week
  Learn: [NoSQL design for DynamoDB (AWS docs)](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/bp-general-nosql-design.html) — "Two key concepts for NoSQL design" and "Approaching NoSQL design". The advice helps with every database
  Done: you can write five access patterns for a food delivery app, each with all six details.
- **Normalisation as the default** — Store every fact in exactly one place. If a customer's city is written in each of her 40 orders, a move means 40 changes. Forget one, and she lives in two cities.
  Word: normalisation — splitting data into tables so that each fact is stored once
  Word: join — putting rows from two tables together in one query, for example each order with its customer
  Word: foreign key — a column that points to a row in another table. The database refuses a pointer to nothing
  - Third normal form, in simple words: each column describes the thing that the key names, and nothing else. The customer's city belongs in `customers`, not in `orders`
  - Joins are not slow as such. Inside one database, with an index, finding 20 matching rows is quick
  - The sentence for interviews: "I start normalised, and duplicate only where I can show that reading is too expensive"
  Learn: [Database Normalization (freeCodeCamp)](https://www.freecodecamp.org/news/database-normalization-1nf-2nf-3nf-table-examples/) — from "What is Database Normalization?" to the examples of all three forms
  Done: you can take an `orders` table with the columns customer name, customer city, product name and price, and split it into tables where each fact is stored once.
- **Denormalisation and its bill** — Sometimes you copy a fact on purpose, because reading is then faster. Each post stores `author_name`, so showing a post needs no join. The bill comes when the author changes her name.
  Word: denormalisation — storing the same fact in several places on purpose, to make reading faster
  - Ask three questions: how often does the original change? Is an old value acceptable for a while? Who repairs the copies if they differ?
  - Example: 500 posts are read 1 million times a day, and the name changes once a year. 500 updates a year save 365 million joins
  - A copy that is no duplicate: `price_at_purchase` in an order. It must stay as it was, even if the product gets more expensive tomorrow
  Learn: [Data Modeling (Hello Interview)](https://www.hellointerview.com/learn/system-design/core-concepts/data-modeling) — "Normalization vs Denormalization". You can skip the rest for now
  Done: you can decide for `author_name`, `like_count` and `price_at_purchase` whether to store a copy, with one reason each.
- **Keys and relationships** — Every row needs an ID. Which kind you choose decides where new rows land in the B-tree of day 15, and what strangers can guess.
  Word: UUID — an ID of 128 bits that any server can create alone, without asking a central counter
  - UUIDv4 is random. Each new row lands on another page of the index, so nearly the whole index must stay in memory
  - UUIDv7 starts with the time. New rows land next to each other at the end, as with a counter. PostgreSQL 18 and later has the function `uuidv7()`
  - Counters tell secrets: your order has number 1,005 today and 1,065 tomorrow, so the shop sells about 60 a day. Also, anyone can try number 1,006
  - Many students take many courses: this needs a third table with `student_id` and `course_id`, and an index for each direction
  Learn: [The Problem with Using a UUID Primary Key in MySQL (PlanetScale)](https://planetscale.com/blog/the-problem-with-using-a-uuid-primary-key-in-mysql) — "UUIDv4", "UUIDv7" and "Insert performance"
  Done: you can explain with the picture of a B-tree why random IDs slow down a table that is bigger than memory, and name both indexes for the students and courses.
- **Single-table and wide-row design** — DynamoDB and Cassandra have no joins. So you store together what is shown together. One request then brings everything for one screen.
  Word: partition key — the part of the key that decides on which server the data is stored
  Word: sort key — the second part of the key. It sorts the items that have the same partition key. Cassandra calls it the clustering key
  - Example: partition key `USER#1`, sort keys `PROFILE`, `ORDER#2026-03-05` and `ORDER#2026-03-09`. One query for `USER#1` brings the user with all orders, sorted by date
  - Why the date is written as year, month, day: it is sorted as text, and only this way the text order is also the time order
  - The price: a new kind of question later may need a new index, a second table, or a job that rewrites all existing data
  Learn: [Single-Table Design with DynamoDB (Alex DeBrie)](https://www.alexdebrie.com/posts/dynamodb-single-table/) — "What is single-table design" and "Downsides of a single-table design"
  Done: you can write the keys for a blog, so that one request brings a post with its newest 20 comments.

### Build
- **Model a ride-history feature two ways** — You design the trip history of a taxi app, once for PostgreSQL and once for DynamoDB. It is a typical interview task, and you need no cloud account for it.
  1. Write down four access patterns with all details from today's first topic: the last 20 trips of a rider, the trips of a driver on one day, the details of one trip, and the earnings of a driver in one week.
  2. First way: write the `CREATE TABLE` statements for riders, drivers and trips, with primary and foreign keys, and the smallest set of indexes. Two indexes on `trips` are enough.
  3. Write the four queries. Test them in Python with `sqlite3`, and put `EXPLAIN QUERY PLAN` in front of each.
  4. Second way: on paper, make a table with the columns partition key, sort key and other fields. Fill in example items, such as `RIDER#7` with `TRIP#2026-03-05T10:00#881`.
  5. Decide how to find the same trip by driver. Either write a second item with the key `DRIVER#9`, or use a global secondary index, which is a copy of the data with another key that DynamoDB keeps up to date itself.
  6. For the earnings, store one item per driver and week, such as `DRIVER#9` with `EARNINGS#2026-W10`, and add to it after every trip.
  7. Make the final table: one line per access pattern, with the query for each of the two ways. Below it, list every duplicated field, and say how it stays correct.
  Done: every access pattern is exactly one query in both designs. The plans of step 3 all start with `SEARCH`, and none contains `TEMP B-TREE`, which would mean extra sorting. For each duplicated field there is one sentence that says who updates it and what happens if that fails halfway.

### Prove
- Q: Should a post row store its like_count?
  A: Usually yes, because a post is read far more often than it is liked, and counting all likes for every view is expensive. The table of likes stays the truth, with a unique constraint on user and post, so nobody can like twice. Update the counter in the same transaction or a little later in the background. Count everything again from time to time, to repair small differences.
- Q: When would you store JSON in a relational column?
  A: For details that differ from item to item and are always read as a whole, such as settings or product specifications. Not for fields that you often search, join or check with rules. There you would lose data types, foreign keys and good statistics for the planner. If such a field becomes important, turn it into a real column.
- Q: Why are natural keys such as email risky as primary keys?
  A: People change their email address, and then every table that points to it must change too. It is also personal data, which would end up in many tables and logs. And is `Asha@X.com` the same as `asha@x.com`? Use a generated ID that never changes as primary key, and put a unique constraint on the email, after bringing it into one standard form.

### Read
- [Constraints (PostgreSQL docs)](https://www.postgresql.org/docs/current/ddl-constraints.html) — the rules that keep your data correct. Read "Unique Constraints", "Primary Keys" and "Foreign Keys"
- [Denormalization: When, Why, and How (Redgate)](https://www.red-gate.com/blog/denormalization-when-why-and-how/) — a longer example with a small customer database
- [UUID Functions (PostgreSQL docs)](https://www.postgresql.org/docs/current/functions-uuid.html) — how to create a UUIDv7 in the database

## Day 20: NoSQL Families and How to Choose
Goal: Choose a database type from access patterns and guarantees, and name the main weakness of your choice.
Time: 65 minutes

### Learn
- **Key-value stores** — The simplest database: you give a key, and you get what is stored under it, like a coat check with numbered tickets. It is fast and easy to spread over many servers, but it can only answer one kind of question.
  Word: NoSQL — a loose name for databases that don't work with tables and joins like PostgreSQL
  - Redis keeps the data in memory and offers useful types, such as counters and sorted lists. DynamoDB keeps everything safely on disk, and answers within a few milliseconds at any size
  - Good for login sessions, shopping carts and looking up one thing by its ID
  - The weakness: "which users live in Pune?" is impossible without an extra index, because the key is the user ID and not the city
  - Two things hurt: very large values, and one key that everybody wants at the same time
  Learn: [What Is a Key-Value Database? (AWS)](https://aws.amazon.com/nosql/key-value/) — open "How do key-value databases work", "What are the use cases of key-value databases" and "What are the limitations of key-value databases"
  Done: you can name two questions about shopping carts that a key-value store answers well, and two that it can't.
- **Document stores** — A document is one nested object, like a JSON file: a product with its sizes, colours and photos all in one piece. You save and load it as a whole, and each document may have different fields.
  Word: embed — store the details inside the document. The opposite is a reference: store only the ID of another document
  - MongoDB is the best-known one. It suits a product catalogue, where a shoe and a laptop have different fields
  - Embed what is always read together and stays small. Use a reference for what grows without end, such as the comments on a popular post
  - The limit is 16 MB per document in MongoDB. And long before that, loading a huge document for one small field is slow
  - Transactions over several documents exist. If you need them all the time, a relational database probably fits better
  Learn: [Data Modeling in MongoDB (docs)](https://www.mongodb.com/docs/manual/data-modeling/) — "Document Relationships" and "Schema Design: Differences Between Relational and Document Databases"
  Done: you can decide for a blog post whether you embed or reference its tags, its author and its comments, and why.
- **Wide-column stores** — Made for huge streams of writes, such as sensor data. Rows with the same first part of the key lie next to each other, already sorted. So "the latest 50 of this device" is one short read.
  Word: wide-column store — a table in which you always search by the key, and each row may have its own columns
  - Cassandra: the partition key chooses the server, and inside a partition the rows are sorted by the clustering key
  - Bigtable and HBase: one single row key. The whole table is sorted by it and cut into ranges. If the key starts with the time, all new rows go to the same server. This is a hot spot
  - A question that doesn't start with the key means reading everything
  - The classic mistake: one partition that grows forever. One reading per second gives 86,400 rows a day, but 31.5 million a year. So put the day into the key too
  Learn: [Schema design best practices (Bigtable docs)](https://docs.cloud.google.com/bigtable/docs/schema-design) — "General concepts" and "Row keys"
  Done: you can write a good row key for "the last hour of one device", and say why a key that begins with the time is bad.
- **Graph and search stores** — Two specialists. A graph database follows connections, such as friends of friends of friends. A search engine finds words in text, and puts the best matches first.
  Word: hop — one step along a connection, for example from you to a friend
  Word: facet — the filter with numbers beside a result list, such as "Nike (42)"
  - Why graphs get hard in SQL: if everyone has 100 friends, three hops already lead to 1 million paths, and each hop is one more join
  - If you need only direct friends, a normal table with an index is enough. Neo4j is worth it for questions such as "which accounts share a phone, a card or an address, over four hops?"
  - A search engine such as Elasticsearch holds a copy. The truth stays in the main database, and every change is sent on to the copy. So it is always a little behind
  Learn: [What is a graph database (Neo4j docs)](https://neo4j.com/docs/getting-started/graph-database/) — "How it works" and "Why use a graph database". Search engines get their own day, day 27
  Done: you can say for "show my friends", "find a fraud ring" and "search for red shoes" which store you would use.
- **SQL, NoSQL and distributed SQL** — "NoSQL scales and SQL doesn't" is a weak answer in an interview. One large PostgreSQL server is enough for many real companies. A strong answer names what exactly breaks first.
  Word: distributed SQL — databases such as Spanner and CockroachDB, which spread the tables over many servers, but keep SQL and transactions
  - The price of distributed SQL: several servers must agree on each write. So every write waits for at least one round trip between them
  - The sentence to remember: "I start with PostgreSQL, and move only the part that it can't handle, for a reason that I can name"
  - Good reasons: more writes than one server can take, more data than fits on it, or a special kind of question, such as text search
  - Weak reasons: "it is modern", "it is web scale", "we don't want to plan a schema"
  Learn: [What is distributed SQL? (Cockroach Labs)](https://www.cockroachlabs.com/blog/what-is-distributed-sql/) — "What is a distributed SQL database?" with its five short parts. The company sells one, so expect some advertising
  Done: you can finish this sentence for a chat app with real numbers: "PostgreSQL is fine until ..., and then I would move ... to ..., because ..."

### Build
- **Decision table for six workloads** — You choose a database for six typical systems and defend each choice. Choosing a store and defending it is part of many system design interviews.
  1. Make a table with these columns: main access pattern, how fresh and correct the data must be, requests per second, chosen store, rejected store with the reason, and what breaks first.
  2. Make six rows: shopping cart, chat messages, bank ledger (the list of all money movements), product catalogue with filters, readings from IoT devices (sensors that send data over the internet), and fraud rings.
  3. Estimate the requests with a short calculation. For example, 100,000 devices that each send one reading every 10 seconds make 10,000 writes per second. And 10 million chat messages a day are about 116 per second on average.
  4. Write the access pattern as one sentence, such as "the newest 50 messages of one chat". Only then choose the store.
  5. For each store that you reject, name the exact thing that it does badly here.
  6. For "what breaks first", name one concrete part: a hot key, a partition that grows, a slow join, the memory.
  7. Read each reason aloud. If it also fits another row, it is too general: rewrite it.
  Done: all six rows are complete, and no reason says only "it scales" or "it is fast". For at least two rows PostgreSQL is your choice, or you can say what exactly speaks against it. You can defend any row for two minutes without the table.

### Prove
- Q: Why not use MongoDB for a payments ledger?
  A: It could work, because MongoDB has transactions. But a ledger needs strict rules over several rows, for example that every debit has its credit. It also needs new questions from auditors, and joins. Relational databases offer all that as their normal way of working. And the flexible fields of MongoDB are no advantage here. Choose the tool whose normal behaviour protects you from mistakes.
- Q: You need to store 1 million sensor writes per second and query one device's last hour. What fits?
  A: A wide-column store such as Cassandra, or a database made for time series. The partition key is the device plus the day, and inside it the rows are sorted by time, newest first. So the writes spread over many servers, and the query reads one sorted piece. Collect readings into small batches before sending them, let old data expire by itself, and send a copy to a column-based store for analysis over all devices.
- Q: Is using many different databases in one product good design?
  A: Each of them may fit its job very well. But every one needs backups, monitoring, updates and people who know it, and the copies between them must be kept in step. So start with one main database. Add another only when you can name what the first one can't do. And decide for every fact which database holds the truth.

### Read
- [Polyglot Persistence (Martin Fowler)](https://martinfowler.com/bliki/PolyglotPersistence.html) — one short page on using several databases in one company, and what it costs
- [Data Modeling (Hello Interview)](https://www.hellointerview.com/learn/system-design/core-concepts/data-modeling) — the part "Database Model Options" repeats today's families, from the view of an interviewer
- [Bigtable: A Distributed Storage System for Structured Data](https://research.google/pubs/bigtable-a-distributed-storage-system-for-structured-data/) — the research paper behind the wide-column stores. Hard to read, so start with the data model in section 2

## Day 21: Leader-Follower Replication
Goal: Add copies of a database for more reads and for safety, and handle copies that are late, writes that get lost, and two servers that both think they are in charge.
Time: 70 minutes

### Learn
- **How the log is shipped** — One server takes all the changes. It writes each change to its log, as on day 15, and sends the log to the other servers. They repeat the same changes in the same order, so they end up with the same data.
  Word: leader — the only server that accepts writes. Also called the primary
  Word: follower — a server that copies the leader and can answer reads. Also called a replica or a standby
  - Sending the SQL text: `random()` or `now()` gives another result on each server, so the copies drift apart
  - Physical: sending the changed bytes of the pages. Exact and simple, but leader and follower need the same major version of PostgreSQL
  - Logical: sending "row 7 now has the price 20". This works between versions, and other programs can read it too
  - A new follower starts with a snapshot, and then applies the log from exactly that moment on
  Learn: [Comparison of Different Solutions (PostgreSQL docs)](https://www.postgresql.org/docs/current/different-replication-solutions.html) — only the paragraphs "Write-Ahead Log Shipping", "Logical Replication" and "SQL-Based Replication Middleware"
  Done: you can name the three ways to send a change, with one problem or one advantage for each.
- **Synchronous versus asynchronous** — When may the leader tell the user "saved"? It can answer at once and send the change to the followers a moment later. Or it can wait until a follower has the change too. The first is fast, the second is safe.
  Word: asynchronous — the leader doesn't wait for the followers
  Word: synchronous — the leader waits until a follower confirms
  - Asynchronous can lose data. With 1,000 writes a second and followers half a second behind, a crash loses about 500 writes that users saw as saved
  - Synchronous makes each write slower, by at least one round trip to the follower
  - With only one synchronous follower, all writes stop when it dies
  - The usual compromise: several followers, and any one of them must confirm. In PostgreSQL this is `ANY 1 (s1, s2)`
  Learn: [Log-Shipping Standby Servers (PostgreSQL docs)](https://www.postgresql.org/docs/current/warm-standby.html) — in "Synchronous Replication", read the first two paragraphs and "Multiple Synchronous Standbys"
  Done: for a leader with two followers, you can say what happens to writes and to data when one follower dies, and when the leader dies, in both modes.
- **Replication lag effects** — You post a comment and reload the page. The reload reads from a follower that doesn't have the comment yet. It seems lost, so you post it again. The data is fine, but what you see is wrong.
  Word: replication lag — how far a follower is behind the leader, usually in seconds
  Word: read-your-writes — the promise that you always see your own changes
  Word: LSN — "log sequence number": a position in PostgreSQL's log, like a page number
  - Fix 1: for some seconds after a write, this user reads from the leader. Simple, but wrong when the lag is longer than that
  - Fix 2: remember the LSN of the write. Only a follower that has reached it may answer. PostgreSQL 19 has a command for this: `WAIT FOR LSN`
  - Time that runs backwards: one follower shows 5 comments, the next one only 4. Fix: a user always reads from the same follower
  Learn: [Scaling Postgres with Read Replicas (Brandur Leach)](https://brandur.org/postgres-reads) — from "A complication: stale reads" to the end of "Routing reads based on replica WAL position"
  Done: you can explain both fixes to a colleague, and say why fix 1 can fail.
- **Failover and split brain** — The leader stops answering, so a follower takes its place. But "no answer" can mean dead, slow, or cut off from the network. If the old leader still lives, you suddenly have two.
  Word: split brain — two servers both believe they are the leader and accept different writes
  Word: fencing — making sure that the old leader can't write any more, for example by switching it off
  - The steps: notice the failure, promote the follower with the newest data (make it the leader), stop the old one, redirect the clients
  - A majority must vote for the new leader. With 3 voters you need 2, and when the network is cut, only one side can have 2
  - Why voting is not enough: it doesn't stop the old leader. Fencing does
  - Wait only 2 seconds, and a busy leader is replaced for nothing. Wait 5 minutes, and users wait too
  Learn: [Leader-Based Replication (Sharief's dev docs)](https://sharief007.github.io/dev-docs/design-concepts/replication/leader-based-replication/) — "Handling Leader Failure (Failover)" and "Challenges in Failover"
  Done: you can draw a network cut that leads to split brain, and mark the two places where voting and fencing help.
- **What replicas do not solve** — Followers are extra hands for reading. They don't help with writing, and they don't protect you from your own mistakes.
  Word: point-in-time recovery — restoring the database as it was at a moment you choose, from a full copy plus the saved log
  - Reads are shared between the servers. But every server must apply every write, so if 10,000 writes a second are too much for one, they are too much for each
  - A follower is not a backup. A wrong `DROP TABLE` reaches it within moments. Backups can take you back to the minute before
  - A backup counts only if you have restored it once. The team in the link below had several kinds, and hardly any worked
  - A long report on a follower can block new changes. PostgreSQL waits 30 seconds by default, and then cancels the report
  Learn: [Postmortem of database outage of January 31 (GitLab)](https://about.gitlab.com/blog/postmortem-of-database-outage-of-january-31/) — only "Broken recovery procedures" with its three parts
  Done: you can say which of these a second follower helps with: too many reads (yes), too many writes (no), a deleted table (no), a broken server (yes).

### Build
- **Simulate lag and read-your-writes** — You build a leader with two late followers in Python, and count how often users see old data. Then you repair it and look at the price. The clock is simulated, so the program doesn't wait.
  1. Create `lag.py` with the three servers. Write number `i` happens at second `i`. Each follower gets it 0 to 2 seconds later, but never before the write in front of it: that is what `max` is for.

  ```
  import random
  from bisect import bisect_right

  N = 10_000
  leader = [float(i) for i in range(N)]

  def follower(delay=2):
      times, last = [], 0.0
      for t in leader:
          last = max(last, t + random.uniform(0, delay))
          times.append(last)
      return times

  nodes = [leader, follower(), follower()]

  def position(node, t):      # the newest write this server has at second t
      return bisect_right(nodes[node], t) - 1
  ```

  2. Let 10,000 clients use it. Client `i` makes write `i`, and reads at second `i + 0.5` and again at `i + 1`. Each read goes to a random server, `random.randrange(3)`. Server 0 is the leader.
  3. Count three things. Stale: the first read gives a position smaller than `i`, so the client doesn't see its own write. Backward: the second read gives a smaller position than the first. Leader share: how many of the 20,000 reads went to server 0. Print them in percent.
  4. Now add the repair. Each client remembers `need`, the highest position it has written or seen. If the chosen follower hasn't reached `need`, read from the leader instead. After each read, raise `need` to the position you got.
  5. Print the same three numbers again, next to the first ones.
  6. Change the delay from 2 to 0.2 seconds and run it again. What happens to the work of the leader?
  Done: without the repair, about 54% of the first reads are stale, about 13% go backward, and 33% of the reads hit the leader. With it, stale and backward are 0, but the leader now gets about 77% of the reads. With a delay of 0.2 it is back to 33%. You can explain in two sentences why short lag makes this repair cheap.

### Prove
- Q: The leader dies and an asynchronous follower is promoted. What happened to the last second of writes?
  A: Every write that had not reached this follower is lost, although the users were told "saved". If the old leader comes back, it has extra writes that don't fit with the new history. They are normally thrown away, or somebody must sort them out by hand. If you can't accept this, make at least one follower confirm each write, and promote only a follower that has them all.
- Q: Should all reads go to replicas?
  A: No. Some reads decide something, such as checking the balance before you pay out money. Others show users what they have just changed. Both need the newest data, so read from the leader, or from a follower that has reached the right log position. Followers are good for browsing, search pages and reports, where a second of delay hurts nobody.
- Q: Replica lag jumped from milliseconds to minutes. What do you check?
  A: Look for a sudden mass of writes or one huge transaction. Then look for a long query on the follower that blocks new changes, a slow disk or network, and a follower that applies changes one after the other while the leader works in parallel. Meanwhile, send no users to followers that are far behind. But first check that the leader can carry those extra reads.

### Read
- [PostgreSQL: High Availability and Replication](https://www.postgresql.org/docs/current/warm-standby.html) — "Read-Your-Writes Consistency" shows the repair of today's exercise as real commands
- [GitHub: October 21 post-incident analysis](https://github.blog/news-insights/company-news/oct21-post-incident-analysis/) — 43 seconds without a network led to a day of trouble, because two sides had accepted different writes

## Day 22: Multi-Leader, Leaderless, Quorums and Conflicts
Goal: Decide when more than one server may accept writes, and say exactly how you notice a conflict and how you solve it.
Time: 75 minutes

### Learn
- **When multi-leader makes sense** — With one leader in Virginia, a user in Sydney waits about 200 ms for every write. So you put a leader in each region. Each one accepts writes at once and sends them to the others later. The price: two leaders can change the same row at the same time.
  Word: multi-leader — several servers accept writes and exchange them afterwards. Also called multi-master
  Word: conflict — two different changes to the same data, made without knowing about each other
  - What you gain: fast writes everywhere, and writing goes on when a whole region fails
  - A calendar app on your phone works the same way. Offline, each phone is its own little leader
  - What you don't gain: room for more writes. Every leader still has to apply every change
  - The best trick is to avoid conflicts: give each user a home region where all their writes go
  Learn: [Multi Leader Replication (KodeKloud notes)](https://notes.kodekloud.com/docs/DevOps-Interview-Questions-and-Answers-Scenario-Based-Prep/Databases/Multi-Leader-Replication/page) — the whole page, it is short. Skip words such as CRDT for now, they come below
  Done: you can name two good reasons for several leaders, and explain how a home region makes conflicts rare.
- **Quorum arithmetic** — Some databases have no leader. A write goes to all copies, and you wait for some of them. A read also asks several copies. If you ask enough, at least one has the newest value.
  Word: quorum — the number of copies that must answer before a request counts as done
  Word: linearizable — it looks as if there were only one copy: once a write is finished, every read sees it
  - N is the number of copies, W the answers you wait for when writing, R when reading. If W + R is more than N, the two groups overlap
  - N=3, W=2, R=2 gives 4, more than 3. One copy may be down, and everything still works
  - W=1, R=1 is fastest, but a read can hit an old copy
  - Overlap is not linearizable. While a write has reached only copy 1, a read of copies 1 and 2 sees it, but a later read of copies 2 and 3 doesn't
  Learn: [Distributed Systems 5.2: Quorums (Martin Kleppmann, video)](https://www.youtube.com/watch?v=uNxl3BFcKSA) — the whole video
  Done: for N=5 and W=3, you can say the smallest R that overlaps (3), and how many copies may be down (2).
- **Repairing replicas** — A copy that was offline misses writes. There are three ways to bring it up to date, and real systems use them together.
  Word: read repair — a read notices an old copy and sends it the newest value
  Word: hinted handoff — another server keeps the missed writes as a note, and delivers them when the copy is back
  Word: Merkle tree — a tree of hashes (short fingerprints of data). Each hash covers the two below it, so the top one covers everything
  - Read repair only helps data that somebody reads. Notes are kept for a limited time only
  - So a background job also compares whole copies. It is called anti-entropy, or simply repair
  - Why Merkle trees make this cheap: equal top hashes mean equal data. If not, compare the two hashes below and follow the different one. With 1,024 parts and one difference, 21 comparisons find it
  Learn: [Dynamo (Cassandra docs)](https://cassandra.apache.org/doc/latest/cassandra/architecture/dynamo.html) — only "Replica Synchronization"
  Done: you can say which of the three repairs a value that was written during an outage and that nobody ever reads.
- **Detecting conflicts** — Two copies hold different values. Is one simply newer, or did two people change the data at the same time? Clocks can't tell you that, but counting can.
  Word: last-write-wins — keep the value with the later timestamp and throw the other away
  Word: version vector — one counter per server, stored with the value. It shows which changes this value already contains
  Word: concurrent — neither of two changes knew about the other
  - Last-write-wins is simple, but it deletes real data without a word. With a clock that runs 5 seconds fast, even the older value wins
  - Compare vectors place by place: [2, 1] is newer than [1, 1], because no number is smaller. [2, 0] and [1, 1] are concurrent
  - If they are concurrent, keep both values and let the app merge them
  Learn: [Vector Clocks Explained with a Worked Example (Design Gurus)](https://www.designgurus.io/blog/vector-clocks-explained) — from "What a vector clock is" to "What the system does with a conflict". The page says vector clock, the exact name for this use is version vector
  Done: you can tell which pairs are concurrent: [1, 0] and [1, 1] (no), [3, 0] and [0, 1] (yes).
- **CRDTs** — Some data can be built so that merging always works, in any order, even if a message arrives twice. Then you never need to ask who was first.
  Word: CRDT — "conflict-free replicated data type": data with a built-in rule for merging
  - G-counter, for counting likes: each server has its own slot and only raises that one. To merge, take the larger number of each slot. The sum is the value
  - Example: [3, 0, 1] merged with [2, 4, 1] gives [3, 4, 1], so 8 likes
  - OR-set, a set with add and remove: every add gets its own tag, and a remove deletes only the tags it has seen. So if one person adds while another removes, the item stays
  - The price: old tags use memory. And no CRDT can promise "never below zero", because that needs agreement before the sale
  Learn: [Conflict-Free Replicated Data Types (third-bit.com)](https://third-bit.com/sdxpy/crdt/) — "Counters" and "Observed-Remove Set (OR-Set)", with Python code
  Done: you can explain why merging with the larger number is safe if the same message arrives twice, and why adding is not.

### Build
- **G-counter and OR-set** — You write two CRDTs in Python and attack them with random order and double messages. Then you watch last-write-wins lose an update. That makes the difference very clear.
  1. Create `crdt.py` with the counter. `me` is the number of the server: 0, 1 or 2.

  ```
  class GCounter:
      def __init__(self, me):
          self.me, self.slots = me, [0, 0, 0]
      def add(self):
          self.slots[self.me] += 1
      def value(self):
          return sum(self.slots)
      def merge(self, slots):
          self.slots = [max(a, b) for a, b in zip(self.slots, slots)]
  ```

  2. Write `ORSet` in the same style, with two sets, `added` and `removed`. `add(item)` puts `(item, me, count)` into `added`, with a count that goes up each time. `remove(item)` copies all tags of this item that it can see into `removed`. `items()` gives the items of `added - removed`. `merge` joins both sets with `|=`.
  3. Write `one_run()`: make three servers, each with a counter and a set. Do 30 random steps. Each step is a count, an add, a remove (items "a", "b" and "c"), or sending a copy of the state to a random server. Copy with `list(...)` and `set(...)`.
  4. At the end, each server receives the final state of all three, every message twice and in random order (`random.shuffle`). Check that all three sets are equal and that all three counters show the true number of counts.
  5. Run it 1,000 times and count the successes. Then replace `max(a, b)` by `a + b` and run it again. Put `max` back.
  6. Now last-write-wins. The clock of server A is 5 seconds fast. At 12:00:00 Ana saves "Park Street" on A, which stamps it 12:00:05. Three seconds later Ben saves "Lake Road" on B, stamped 12:00:03. Keep the one with the later stamp and print it.
  7. Write `compare(a, b)` for version vectors. It answers "same", "a is newer", "b is newer" or "concurrent". Test it with A = [1, 0] and B = [0, 1], where B had not seen Ana's change, and with B = [1, 1], where it had.
  Done: 1,000 of 1,000 runs end with equal servers, and with `a + b` almost none do. Last-write-wins keeps "Park Street", although "Lake Road" came later. `compare` says "concurrent" for the first pair and "b is newer" for the second. You can say in two sentences why the vectors notice what the clock hides.

### Prove
- Q: With N=3, W=2, R=2, are reads always strongly consistent?
  A: Not strictly. While a write is still on its way, one reader may see it and a later reader may not. A write that failed can still remain on one copy. And some systems use a "sloppy quorum": other servers stand in for copies that are down, so the two groups may not overlap. Usually you see the newest finished write. For a real guarantee, the servers must agree on one order (consensus), or a read needs extra steps.
- Q: Two users edit the same shopping cart in different regions at once. What do you do?
  A: I treat the cart as a set of items with "add" and "remove", and merge both changes, for example with an OR-set. Last-write-wins would throw away one user's item. The price is that a removed item may sometimes come back. For a cart that is the smaller problem, because the customer sees it before paying.
- Q: Why avoid multi-leader for inventory counts?
  A: Two regions can both sell the last unit, because neither knows about the other yet. Merging later can't undo a sale. So use one leader per product. Or give each region its own part of the stock, for example 60 and 40. Then a region sells only its own part, and asks the other one only when it runs out.

### Read
- [Dynamo: Amazon's Highly Available Key-value Store](https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf) — the famous paper behind today's ideas. Sections 4.4 to 4.7 are enough, and day 25 comes back to it
- [crdt.tech](https://crdt.tech/) — a collection by CRDT researchers: introductions, papers and talks

## Day 23: Partitioning, Hot Partitions and Rebalancing
Goal: Choose how to split data over many servers, predict which server gets too much, and move data while users keep working.
Time: 70 minutes

### Learn
- **Range versus hash partitioning** — You split a big table over 16 servers. Which row goes where? Either neighbours stay together, like the volumes of an encyclopedia (A to C, D to F). Or you mix everything evenly.
  Word: hash — a function that turns a key into a number. It looks random, but the same key always gives the same number
  - Range: "all orders from 1 to 7 May" sits on one or two servers, so it is fast. But all new orders go to the server that holds today
  - Hash: `hash(order_id) % 16` spreads rows evenly. But neighbours are scattered, so a date range must ask all 16 servers
  - Both together: hash the user to find the server, and sort by time on that server. "The latest 20 orders of this user" then needs one server and one short read
  Learn: [Database Sharding (PlanetScale)](https://planetscale.com/blog/database-sharding) — "Range sharding" and "Hash sharding", with pictures that move
  Done: for a table of chat messages, you can say what goes wrong if you split by date, and what goes wrong if you hash the message ID.
- **Choosing a shard key** — The column you split by decides everything later. A good one has many different values, gets even traffic, and appears in nearly every query.
  Word: shard key — the column that decides on which shard a row lives
  Word: tenant — one customer company, in an app that serves many companies
  - Bad: `country`. There are only about 200 values, and a few are huge. Bad: a growing number or date, because all new rows land on the last shard
  - Good for business apps: `tenant_id`. Joins and transactions of one company stay on one shard. But one giant company can fill it
  - A query without the key must ask every shard, and the slowest one decides. If each shard is slow in 1% of cases, a query over 16 shards is slow in about 15%
  - Changing the key later means rewriting all the data
  Learn: [Choose a Shard Key (MongoDB docs)](https://www.mongodb.com/docs/manual/core/sharding-choose-a-shard-key/) — the parts on cardinality (the number of different values), frequency, monotonically (always growing) changing keys, and query patterns
  Done: for an app you know, you can name a shard key, one query that hits a single shard, and one that hits them all.
- **Hot partitions** — A star writes in a chat, and 20,000 messages a second arrive for one key. Hashing doesn't help: the same key always goes to the same shard.
  Word: hot partition — the one part of the data that gets far more traffic than the others
  - The fix: add a number from 0 to 9 to this key, such as `chat42#7`. Now ten partitions share the work, with 2,000 each
  - The price: to read the chat you ask all ten and merge the answers
  - So do it only for the few hot keys, and keep a list of them. Normal keys stay cheap
  - Other ways: put a cache in front if the key is hot for reading, or give a giant customer its own shard
  Learn: [Using write sharding to distribute workloads evenly (DynamoDB docs)](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/bp-partition-key-sharding.html) — the whole page, it is short
  Done: you can show with numbers what splitting a key into ten does to one write (still 1) and to one read (10 instead of 1).
- **Secondary indexes** — Products are split by product ID. Now somebody searches for all red ones. You need an index on the colour, but where does it live?
  Word: secondary index — an index on any column that is not the main key
  Word: local index — each shard keeps an index of its own rows only
  Word: global index — one index for all rows, itself split over the shards by the indexed value
  - Local: a write touches one shard. But the search for red must ask every shard and merge
  - Global: all red products are listed on one shard, so the search asks only that one. But a write now touches the shard of the row and the shard of the colour
  - Global indexes are therefore often updated a moment later. A new red product is missing for a short time
  - In an interview, say which price you accept: slow searches, or an index that is slightly old
  Learn: [Local vs Global Indexes in Partitioned Databases (Arpit Bhayani)](https://arpitbhayani.me/blogs/how-indexes-work-on-partitioned-and-sharded-data/) — from "Indexing" to the end
  Done: with 16 shards, you can say how many a search by colour touches with a local index (16) and with a global one (1).
- **Rebalancing** — Your 16 servers are full, so you add a 17th. Some data has to move there. The question is how much, and whether users notice.
  Word: rebalancing — moving data between servers so that each has a fair share
  Word: logical partition — a small fixed piece of the data. Many of them live on one server
  - With `hash % 16` changed to `hash % 17`, about 94% of all keys get a new home. That is almost everything
  - Better: cut the data into 1,024 logical partitions once, for ever. Only the list "partition 7 is on server 3" changes. The new server takes 60 whole partitions, about 6% of the data
  - Moving while users work: copy a snapshot, send the changes that came after it, compare both sides, switch over in seconds, delete the old copy later
  - Limit the copy speed, or the move itself slows the users down. And don't let it start by itself during an outage
  Learn: [The Great Re-shard (Notion)](https://www.notion.com/blog/the-great-re-shard) — from "Solution: Add more databases!" to "Failover"
  Done: you can list the five steps of a live move in order, and say what goes wrong if you skip the comparison.

### Build
- **Shard-key experiment** — You spread 1 million chat messages over 16 shards in three ways, and measure which is fair and which is quick to read. Then you add a 17th server. A full run takes about ten seconds.
  1. Create `shards.py` with a hash that gives the same number on every run:

  ```
  import hashlib, random
  from collections import Counter

  def h(text):
      return int(hashlib.md5(text.encode()).hexdigest(), 16)
  ```

  2. Make the messages. There are 10,000 chats and 30 days. The first 100 chats (1%) get half of all messages. So `chat` is `random.randrange(100)` in half of the cases, and otherwise `random.randrange(100, 10_000)`. `day` is `random.randrange(30)`. Store 1,000,000 pairs `(chat, day)`. The place in the list is the message ID.
  3. Count the messages per shard for three keys, with a `Counter` and `h(key) % 16`. The keys are `str(message_id)`, `f"chat{chat}"` and `f"chat{chat}-{day}"`.
  4. For each key, divide the largest shard by the average, 62,500. A result of 1 is perfectly fair.
  5. For each key, find out how many shards "the last 50 messages of a chat" touches. For chat and day, start at the last day and go back until you have 50 messages, and collect the shards in a `set`. Take the average once for the 100 busy chats and once for the quiet ones.
  6. Grow to 17 servers. First way: count the message IDs where `h(id) % 16` and `h(id) % 17` differ. Second way: make a list `owner = [p % 16 for p in range(1024)]`, and give the first 60 partitions to the new server 16. Count the messages whose owner changed, with the partition `h(id) % 1024`.
  7. Write a small table and choose a key for a chat app, with a reason.
  Done: the largest shard is about 1.01 times the average for the message ID, 1.45 for the chat and 1.05 for chat and day. Reading 50 messages touches all 16 shards, 1 shard, and for chat and day 1 shard in busy chats but about 13 in quiet ones. Growing moves about 94% with the first way and 6% with the second.

### Prove
- Q: How would you shard an orders table queried by both customer and seller?
  A: I split by customer, because customers wait for their page, and one order belongs to one customer. For the sellers I keep a second copy, or a global index, that is split by seller. A stream of changes updates it a few seconds later. The data is stored twice, but each of the two questions then needs only one shard.
- Q: When should you shard at all?
  A: Only when the cheaper steps are used up: better queries and indexes, a cache, read replicas, moving old data away, a bigger machine, or moving unrelated tables to another database. Shard when the writes, the data in daily use, or the time for maintenance are too much for one server. The price is high: joins, transactions and unique values across shards become hard.
- Q: How do you handle a transaction across two shards?
  A: First I try to choose a key that keeps related data on one shard. If that fails, there are two ways. A saga is a row of separate small transactions, each with a step that undoes it. It fits when the data may be wrong for a short time. In a two-phase commit all shards first promise, and then all commit. That is exact, but slower, and one dead server can block the others. I also say which rule must never break, such as "money is never created".

### Read
- [Notion: Lessons learned from sharding Postgres](https://www.notion.com/blog/sharding-postgres-at-notion) — the story before the one above: when they decided to shard, and how they chose the key
- [Vitess: Sharding](https://vitess.io/docs/reference/features/sharding/) — "Resharding" shows how a real system splits MySQL while it runs

## Day 24: Consistent Hashing, Implemented
Goal: Build a hash ring with virtual nodes, and measure how many keys move when you add or remove a server.
Time: 65 minutes

### Learn
- **The problem with modulo** — You have 4 cache servers, and the key with hash 17 lives on server 17 mod 4 = 1. That is simple and fair. Then you add a fifth server. Now 17 mod 5 = 2, so you look on the wrong server.
  Word: modulo — the remainder of a division, written `%` in Python: `17 % 5` is 2
  - From 4 to 5 servers, about 80% of the keys move. Of the hashes 0 to 19, only 0, 1, 2 and 3 have the same remainder for both
  - For a cache, this means that most keys are suddenly missing, and all those requests hit the database at once
  - For a database, it means copying most of the data over the network
  - The best possible: the new server takes its fair share, one fifth, and nothing else moves
  Learn: [Consistent Hashing Explained (AlgoMaster)](https://blog.algomaster.io/p/consistent-hashing-explained) — only "The Problem with Traditional Hashing"
  Done: you can work out by hand which of the hashes 0 to 19 move when 4 servers become 5 (4 to 19, so 16 of 20).
- **The ring** — Imagine a clock face with positions from 0 to 99. You hash the servers onto it as well as the keys. A key belongs to the first server that you meet when you walk clockwise.
  Word: consistent hashing — placing keys so that a new or lost server moves only a small part of them
  - Example: servers A at 20, B at 50, C at 80. A key at 35 belongs to B. A key at 90 walks over the top to A
  - Add D at 40: only the keys from 21 to 40 move, all from B to D. The others notice nothing
  - Finding the server is a binary search in the sorted positions, so it is fast even with thousands of them
  - Use a hash such as MD5 or MurmurHash. Python's own `hash()` gives other numbers for text after each start
  Learn: [Consistent Hashing (Arpit Bhayani)](https://arpitbhayani.me/blogs/consistent-hashing/) — from "Consistent Hashing" to "Associating an item to a node", with Python code
  Done: you can draw a ring with three servers, add a fourth, and mark exactly which keys move and from where.
- **Virtual nodes** — Three random points rarely cut a circle into equal parts. One server may get half of all keys. So you give each server many points, and its share becomes the sum of many small pieces.
  Word: virtual node — one of the many positions of the same server on the ring
  - With 100 to 200 positions per server, the shares become nearly equal
  - When a server dies, its keys go to many others. With one position, a single neighbour would get them all and might fail too
  - A machine that is twice as strong gets twice as many positions
  - The price: a longer list to keep, and more small pieces to copy and compare when servers are repaired
  Learn: [Consistent Hashing (Tom White)](https://tom-e-white.com/2007/11/consistent-hashing.html) — the whole page is short. Look at the graph: it is the experiment you do today. The code is Java, so skim it
  Done: you can give two different reasons for virtual nodes: fair shares, and what happens when a server dies.
- **Replication and placement** — For safety you want three copies of each key. The ring tells you where: walk on clockwise and take the next servers. But there is a trap.
  Word: rack — a cabinet full of servers that share power and network, so they can fail together
  - The trap: with virtual nodes, the next three positions may all belong to the same machine. If it dies, all three copies are gone
  - So skip every position of a server that you already have, until you have three different servers
  - Better still: three different racks, or three data centres of one region
  Learn: [Dynamo (Cassandra docs)](https://cassandra.apache.org/doc/latest/cassandra/architecture/dynamo.html) — "Multiple Tokens per Physical Node (vnodes)" and "Replication Strategy" up to the end of "NetworkTopologyStrategy". A token is a position on the ring
  Done: the next positions clockwise belong to A, A, C, A, B. You can say where three copies go (A, C, B).
- **Alternatives and limits** — The ring is the most famous answer, but not the only one. Knowing one alternative makes a strong impression in an interview.
  Word: rendezvous hashing — score every server for this key, and take the one with the highest score
  - Rendezvous: compute `hash(key + server)` for each server. No ring and very even. But you must score all servers for each lookup, so it suits tens of servers, not thousands
  - Jump hash: a few lines of code, no list in memory, very even. But you can only add or remove the last server
  - Bounded loads: no server may have more than, for example, 25% above the average. If it is full, the key goes to the next one
  - None of them helps with one very hot key, because one key still has one home. Copy or split that key, as on day 23
  Learn: [Rendezvous Hashing Explained (Randorithms)](https://randorithms.com/2020/12/26/rendezvous-hashing.html) — "Rendezvous Hashing Algorithm", and the advantages and disadvantages. Skip the mathematics
  Done: you can explain rendezvous hashing in two sentences, and say what happens to the keys of a server that dies (each goes to its second-best server).

### Build
- **Hash ring library** — You build the ring in about 40 lines of Python and measure its two promises: fair shares and few moves. Interviewers sometimes ask for exactly this code. A node is another word for a server in a group.
  1. Create `ring.py` and start with this. `points` is the sorted list of positions, and `owner` says whose position it is. Keep the names as they are, then you get the same numbers as below.

  ```
  import hashlib
  from bisect import bisect_right, insort

  def h(text):
      return int(hashlib.md5(text.encode()).hexdigest(), 16)

  class Ring:
      def __init__(self, vnodes):
          self.vnodes, self.points, self.owner = vnodes, [], {}

      def add_node(self, name):
          for i in range(self.vnodes):
              p = h(f"{name}#{i}")
              insort(self.points, p)      # insert, and keep the list sorted
              self.owner[p] = name
  ```

  2. Write `remove_node(name)`: take all positions of this server out of `points` and `owner`.
  3. Write `get_node(key)`. `bisect_right(self.points, h(key))` gives the place of the next position. Behind the last one, start again at 0: that is `% len(self.points)`.
  4. Write `get_replicas(key, r)`: walk on from there, and collect servers that you don't have yet, until you have `r` of them.
  5. Test with the servers "server0" to "server9" and the keys "user0" to "user99999". For 1, 10, 100 and 500 virtual nodes, count the keys per server. Print the largest, the smallest and `statistics.pstdev`, the standard deviation. That is the typical distance from the average of 10,000.
  6. Add "server10" and count how many keys changed their server. Do the same with `h(key) % 10` against `h(key) % 11`.
  7. Remove "server10" again, and then "server3". How many servers share its keys, with 1 and with 100 virtual nodes?
  Done: the standard deviation falls from 7,283 to 2,516, 671 and 338. Adding a server moves 17.8%, 11.0%, 9.6% and 8.7% of the keys, close to the ideal 9.1% (one eleventh), while modulo moves 90.9%. The keys of "server3" go to 1 server without virtual nodes and to all 9 others with 100. For 10,000 keys, `get_replicas(key, 3)` always gives three different servers.

### Prove
- Q: Where is consistent hashing used in practice?
  A: In clients of Memcached, a simple cache server, where the client itself chooses the right server. In databases in the style of Dynamo, such as Cassandra, which place their data this way. And in load balancers that must send the same key to the same server. Redis Cluster does it differently: it has a fixed number of 16,384 slots and gives each server some of them.
- Q: A cache node dies. What happens to load with and without virtual nodes?
  A: Without them, the next server on the ring gets all the work of the dead one. It may fail too, then the next one, and so on. With many virtual nodes, the keys spread over all remaining servers, and each gets only a little more. In both cases, the lost keys are missing once and must be read from the database.
- Q: How do clients agree on the ring?
  A: All clients need the same list of servers and the same hash function. The list can come from a small service that everyone trusts, such as etcd. Servers can also tell each other (gossip), or a proxy in the middle knows the ring so that clients don't have to. While the list changes, clients may disagree for a moment. So a server should pass on or refuse requests for keys that aren't its own.

### Read
- [Consistent hashing with bounded loads](https://research.google/blog/consistent-hashing-with-bounded-loads/) — Google explains how to stop one server from getting too full
- [A Fast, Minimal Memory, Consistent Hash Algorithm](https://arxiv.org/abs/1406.2294) — the paper on jump hash. Short, and the code fits in a few lines

## Day 25: Dynamo and Cassandra
Goal: Follow a read and a write through a database that has no leader, and design a Cassandra table that stays healthy for years.
Time: 70 minutes

### Learn
- **Dynamo's design goals** — Dynamo is a database that Amazon built for things like the shopping cart. Its first rule: never refuse a write, even while servers are failing. The price is that two copies may disagree, and somebody has to sort that out later.
  Word: node — one server in a group of servers that work together
  Word: gossip — once a second, each node tells another random node which nodes it believes are up or down
  - Why an old cart is better than an error page, and why Dynamo therefore merges conflicts when you read, not when you write
  - Which problem each tool solves: consistent hashing spreads the data, version vectors detect conflicts, hinted handoff covers a short failure, Merkle trees repair copies, gossip shares who is alive
  - The name trap: the DynamoDB service on AWS works differently. There, each part of the data has a leader that takes the writes
  Learn: [Amazon's Dynamo (the original paper)](https://www.allthingsdistributed.com/2007/10/amazons_dynamo.html) — read "2.3 Design Considerations" and Table 1 at the start of part 4. It says "vector clocks" where day 22 says version vectors
  Done: you can name the problem that each of the five tools solves, without looking.
- **Cassandra write path** — Cassandra spreads data over nodes like Dynamo, and adds tables with rows and columns. You can send a write to any node. It passes the write to every copy, and waits until enough of them say "saved".
  Word: coordinator — the node that received your request and talks to the others for you. Any node can do this job
  - What each copy does: write to the commit log (its write-ahead log), then to the memtable, and later save the memtable as an SSTable file. This is the LSM engine of day 15
  - The write always goes to all copies. You only choose how many answers to wait for
  - Nothing is read first. So an `INSERT` with an existing key overwrites the old row without a warning
  - If two writes disagree, the later timestamp wins, for each column separately
  Learn: [Storage Engine (Cassandra docs)](https://cassandra.apache.org/doc/latest/cassandra/architecture/storage-engine.html) — read the introduction, "Logging writes to commit logs" and "Memtables"
  Done: you can draw a write with three copies of which one is offline, and say why the client still gets a "saved" when it waits for two.
- **Cassandra read path and levels** — A read asks as many copies as you choose. Each copy looks in its memtable and in its SSTables, and the newest value of each column wins.
  Word: consistency level — how many copies must answer before you get your result. You can choose it for every query
  - `ONE` waits for one copy: fast, but maybe old. `QUORUM` waits for a majority of all copies
  - `LOCAL_QUORUM` waits for a majority in the nearest data centre only, so nobody waits for another continent
  - Why quorums work: with 3 copies, write to 2 and read from 2. 2 + 2 is more than 3, so at least one copy you read has the newest value
  - The common default inside one region is `LOCAL_QUORUM` for both reads and writes
  Learn: [Dynamo (Cassandra docs)](https://cassandra.apache.org/doc/latest/cassandra/architecture/dynamo.html) — only "Tunable Consistency" and "Picking Consistency Levels"
  Done: for two data centres with 3 copies each, you can say how many answers each level needs: `ONE` 1, `LOCAL_QUORUM` 2, `QUORUM` 4.
- **Designing partitions** — Think of a table as a cupboard with many drawers. The partition key chooses the drawer, and the clustering key sorts what is inside. A good query opens one drawer.
  - How to read `PRIMARY KEY ((device_id, day), ts)`: one drawer per device per day, sorted by time
  - Why the day belongs in there: without it, a drawer grows for ever. A common guideline is to stay below about 100 MB
  - One table per question is normal. You store the same data twice, sorted in different ways
  - `ALLOW FILTERING` in a query is a warning sign: the database reads many rows only to throw them away
  Learn: [How Discord Stores Billions of Messages](https://discord.com/blog/how-discord-stores-billions-of-messages) — only the part "Data Modeling"
  Done: you can calculate that a sensor with one 100-byte row per second fills 8.6 MB a day but 3.2 GB a year, and say what that means for the key.
- **Operational traps** — Cassandra doesn't delete at once. It writes the tombstone of day 15, a marker that says "this is gone", because a node that is offline must hear about it later. Many problems in real systems come from these markers.
  Word: repair — a job that compares all copies and sends each one what it missed
  Word: lightweight transaction — a write with a condition, such as `IF NOT EXISTS`
  - Why a chat with a million deleted messages opens slowly: every marker is read and skipped. Writing an empty value (`null`) also makes a marker
  - How deleted data comes back: a node is offline for longer than `gc_grace_seconds` (ten days by default) and misses the marker
  - Why lightweight transactions should be rare: the copies must first agree with each other, which takes several extra round trips
  - Why clocks matter: the newest timestamp wins, so a server whose clock is 5 seconds fast wins wrongly
  Learn: [Tombstones (Cassandra docs)](https://cassandra.apache.org/doc/latest/cassandra/managing/operating/compaction/tombstones.html) — read down to the end of "Grace period"
  Done: you can tell the story of the returning "zombie" row step by step, and say what prevents it: a repair within the ten days.

### Build
- **Chat storage in Cassandra terms** — Design the tables behind a chat app, as Discord did. Interviewers love this one. You need no database: a text file and three lines of Python are enough.
  1. Create `chat.cql`. CQL is Cassandra's query language and looks like SQL. Start with the table for the messages. A `timeuuid` is an ID that contains its creation time, so sorting by ID sorts by time. The `bucket` is your slice of time, for example the week number.

  ```
  CREATE TABLE messages_by_chat (
    chat_id    bigint,
    bucket     int,
    message_id timeuuid,
    sender_id  bigint,
    body       text,
    PRIMARY KEY ((chat_id, bucket), message_id)
  ) WITH CLUSTERING ORDER BY (message_id DESC);
  ```

  2. Choose the size of the bucket. Assume a busy chat with 20,000 messages a day of 300 bytes each. In Python, print `20_000 * 300 * days / 1_000_000` for 1, 7, 30 and 365 days, and compare the megabytes with the 100 MB guideline.
  3. Write the query for "last 50 messages in a chat" (`WHERE chat_id = ? AND bucket = ? LIMIT 50`). Then write "load older messages": the same query plus `AND message_id < ?`, with the oldest ID on the screen. Note what the app does when a bucket gives fewer than 50 rows.
  4. Write a second table `chats_by_user` for "a user's chats by latest activity", with the key `(user_id, last_message_at, chat_id)` and the newest first. Write its query.
  5. Work out what one new message costs there. The time is part of the key, and a key can't be changed. So for every member you delete one row and insert another. Count this for a group of 200 people. Each delete also leaves a tombstone, which is one more reason to keep this table small.
  6. Write how you avoid duplicates. The phone creates `message_id` once, so sending again after an error writes the same row. If an old row in the chat list survives, the app shows only the newest row per chat.
  7. Give each of the three queries a consistency level, with one reason.
  Done: your file has both tables with time buckets and sort order, all three queries with a level, the partition sizes (6 MB, 42 MB, 180 MB and 2,190 MB) with your choice, the cost of a message in the second table (200 deletes and 200 inserts), and your rule against duplicates.

### Prove
- Q: Why must Cassandra tables be designed around queries?
  A: Cassandra finds data by the partition key, and sorts rows only by the clustering key. There are no joins, and a filter on any other column must search many nodes. So you decide the questions first and make one table for each. The same data is then written several times, which this database does cheaply.
- Q: How can deleted data come back in Cassandra?
  A: A node is offline and misses the tombstone. After the grace period, the other nodes remove the tombstone during compaction. When the old node returns, it still has the value, nobody remembers the delete, and the value is copied back to everyone. So run a repair within the grace period, or rebuild a node that was away for longer.
- Q: When would you not choose Cassandra?
  A: When you need joins, filters you can't plan ahead, transactions over many rows, or values that must be unique. Also when everything fits comfortably on one normal database server. Its strengths are many writes, simple lookups by key, and surviving the loss of a node or a region. Running it well needs real experience.

### Read
- [How Discord Stores Billions of Messages](https://discord.com/blog/how-discord-stores-billions-of-messages) — now read "Eventual Consistency" and "The Big Surprise": tombstones in real life
- [Evaluating and refining data models (Cassandra docs)](https://cassandra.apache.org/doc/latest/cassandra/developing/data-modeling/data-modeling_refining.html) — the exact way to calculate partition sizes, and how to split large ones
- [Amazon DynamoDB: a scalable, predictably performant NoSQL service](https://www.usenix.org/conference/atc22/presentation/elhemali) — how the AWS service differs from the 2007 paper. The PDF and the talk are free

## Day 26: PostgreSQL at Scale
Goal: Take one PostgreSQL database as far as it can go, with the right steps in the right order, before you suggest splitting it over many servers.
Time: 70 minutes

### Learn
- **Connections and pooling** — PostgreSQL starts a separate process (a running program with its own memory) for every connection. A few hundred are fine. With thousands, memory runs short and the database is busy switching between them.
  Word: connection pool — a small set of open connections that many requests borrow and give back
  Word: PgBouncer — a small program between your app and PostgreSQL that shares out connections
  - The surprise: 40 app servers with 25 connections each make 1,000, though perhaps 30 work at any moment
  - Transaction mode: an app gets a real connection only while a transaction runs, so 1,000 app connections can share 30 real ones
  - What this breaks: everything that must last longer than one transaction, such as `SET` or a session lock (`pg_advisory_lock`)
  - Prepared statements (queries the database has checked in advance) work since PgBouncer 1.21. The page below is older and says no
  Learn: [How to Manage Connections Efficiently in Postgres (Brandur Leach)](https://brandur.org/postgres-connections) — read "The practical limits of concurrency" without the C code, and "PgBouncer & inter-node pooling"
  Done: you can explain why a pool of 30 can serve 1,000 app connections, and name one feature that stops working.
- **Vacuum and bloat** — When you change a row, PostgreSQL writes a new version and keeps the old one for a while. Vacuum is the cleaner that makes the space of dead versions free for new rows.
  Word: bloat — dead rows and empty space that make a table much bigger than its data
  Word: autovacuum — the built-in job that runs vacuum by itself
  - A normal vacuum makes space reusable inside the file. The file itself usually stays as big as it was
  - On a busy table, let autovacuum run more often, never less. By default it waits until about 20% of the rows are dead: 20 million in a table of 100 million
  - Every transaction gets a number, and the numbers run out after about 4 billion and start again. So vacuum marks old rows as "frozen", meaning old for good
  - If that falls far behind, PostgreSQL refuses new writes to protect your data
  Learn: [Routine Vacuuming (PostgreSQL docs)](https://www.postgresql.org/docs/current/routine-vacuuming.html) — read 24.1.1, 24.1.2 and the first two paragraphs of 24.1.5
  Done: you can explain why a table stays at 50 GB after you delete most of its rows.
- **Table partitioning** — One big table is stored as several smaller ones, for example one per month. You still ask the big table, and PostgreSQL opens only the months it needs. All of it stays on one server, so this is not sharding.
  Word: partition — here: one of the small tables behind the big one
  Word: pruning — skipping the partitions that can't contain the answer
  - Why the date must be in your `WHERE`: without it, PostgreSQL has to look into every partition
  - Why old data becomes easy: dropping a month deletes a file at once. Deleting its rows takes long and leaves dead rows behind
  - The limit with unique rules: a unique key must include the partition column, because each small table can only check itself
  Learn: [Table Partitioning (PostgreSQL docs)](https://www.postgresql.org/docs/current/ddl-partitioning.html) — read 5.13.1 "Overview", the example in 5.13.2.1 and the first point of 5.13.2.3 "Limitations"
  Done: you can write the two commands that create a table split by month and its first partition, and name one query that gets no faster.
- **Safe schema changes** — A schema change such as `ALTER TABLE` often needs the whole table for itself, if only for a millisecond. If a slow query is running, the change waits. Every new query then queues behind the change, and your site stands still.
  Word: backfill — filling a new column for the rows that already exist
  - The queue: slow query first, `ALTER TABLE` second, everybody else behind it
  - The fix: `SET lock_timeout = '2s'`. The change gives up after two seconds, the queue clears, and you try again later
  - Add a rule in two steps: with `NOT VALID` it only checks new rows, and `VALIDATE CONSTRAINT` checks the old ones later without stopping reads and writes
  - Build indexes with `CREATE INDEX CONCURRENTLY`, and backfill in small groups, such as 5,000 rows at a time
  Learn: [lock_timeout and retries (PostgresAI)](https://postgres.ai/blog/20210923-zero-downtime-postgres-schema-migrations-lock-timeout-and-retries) — read "Problem demonstration" and "Graceful schema changes". Skip the long query that draws the lock tree
  Done: you can draw the queue, and say why the timeout helps even though the change fails.
- **Order of scaling steps** — Splitting a database over many servers is the last step, not the first. ChatGPT, with 800 million users, runs on one PostgreSQL server for writes and nearly 50 copies for reads. OpenAI moved only some of the heaviest writes elsewhere.
  Word: replica — a copy of the database that answers reads and follows the main server
  - Cheap steps first: 1. fix the slowest queries (the extension `pg_stat_statements` lists them), 2. pool connections, 3. cache
  - Then more hardware: 4. a bigger server, so the data in daily use fits in memory, 5. replicas for reads
  - Then the design: 6. split large tables by date and move old data away, 7. give one busy area its own database, 8. shard
  - Why step 5 doesn't help with writes: every replica must repeat every write
  Learn: [Scaling PostgreSQL to power 800 million ChatGPT users (OpenAI)](https://openai.com/index/scaling-postgresql/) — read "Query optimization", "Connection pooling", "Caching" and "Scaling read replicas"
  Done: you can say the eight steps in order, with the problem that each one solves.

### Build
- **Partition and pool lab** — See on your own computer why partitions make cleaning up easy, how one small change can block a table, and what opening connections costs. You need PostgreSQL from day 17. If it is missing, get the free Windows installer from postgresql.org.
  1. Open "SQL Shell (psql)" from the Start menu and type `\timing on`, so that every command shows its time. Create the same table twice, once in one piece and once split by month. Repeat the last line for months 02 to 05.

  ```
  CREATE TABLE events_plain (id bigint, created_at timestamp NOT NULL, user_id int, note text);
  CREATE TABLE events_part (LIKE events_plain) PARTITION BY RANGE (created_at);
  CREATE TABLE events_2026_01 PARTITION OF events_part
    FOR VALUES FROM ('2026-01-01') TO ('2026-02-01');
  ```

  2. Fill both with the same 5 million rows, from January to the end of May:

  ```
  INSERT INTO events_plain
  SELECT n, timestamp '2026-01-01' + n * interval '2.6 seconds', n % 1000, repeat('x', 50)
  FROM generate_series(0, 4999999) AS n;
  INSERT INTO events_part SELECT * FROM events_plain;
  ```

  3. Count one week in both: `EXPLAIN ANALYZE SELECT count(*) FROM events_part WHERE created_at >= '2026-03-09' AND created_at < '2026-03-16';`. Do the same with `events_plain`. Note the times, and which tables each plan opens.
  4. Get the sizes with `SELECT pg_size_pretty(pg_total_relation_size('events_plain'));` and `SELECT pg_size_pretty(sum(pg_total_relation_size(relid))) FROM pg_partition_tree('events_part');`. Now remove January: `DELETE FROM events_plain WHERE created_at < '2026-02-01';` and then `VACUUM events_plain;`. For the other table, use `DROP TABLE events_2026_01;`. Get both sizes again.
  5. Open two more psql windows. In window A: `BEGIN; SELECT count(*) FROM events_plain;` and leave it open. In B: `ALTER TABLE events_plain ADD COLUMN extra int;`. In C: `SELECT * FROM events_plain LIMIT 1;`. B and C now both wait.
  6. Press Ctrl+C in B: now C gets its answer. Type `SET lock_timeout = '2s';` in B and run the `ALTER TABLE` again, then quickly repeat the `SELECT` in C. After two seconds B gives up, and C works by itself. Type `COMMIT;` in A, then try once more in B.
  7. For the pool, open PowerShell in PostgreSQL's `bin` folder. Run `.\pgbench -i -U postgres postgres` once. Compare `.\pgbench -S -c 10 -T 10 -U postgres postgres` with the same command plus `-C`, which opens a new connection for every transaction.
  Done: you have a table with the commands and times for the one-week query, for deleting against dropping January, and the sizes before and after each. You saw C wait, and saw `lock_timeout` free it. You also have the transactions per second (tps) with and without open connections.

### Prove
- Q: A one-millisecond ALTER TABLE caused a five-minute outage. How?
  A: The change needed the table for itself, and waited for a slow query that was already running. PostgreSQL works through waiting requests in order, so every later query queued behind the change. For five minutes nobody could use the table. Set a short `lock_timeout`, look for long transactions first, and try again if it fails.
- Q: You deleted 80% of a table but disk usage did not fall. Why?
  A: Deleting only marks rows as dead. Vacuum then makes the space free for new rows inside the same file. To give space back to the disk, the table must be written again: `VACUUM FULL` does that but locks the table, while pg_repack, or `REPACK (CONCURRENTLY)` from version 19, blocks it only briefly. For data that expires regularly, use one partition per month and drop it.
- Q: What finally forces you to shard PostgreSQL?
  A: More steady writes than the log, processor or disk of one main server can handle. Or data in daily use that is far bigger than memory, or cleaning, backups and index builds that take too long. Many reads alone are not a reason, because caches and replicas handle them more cheaply.

### Read
- [PgBouncer features](https://www.pgbouncer.org/features.html) — the table shows what each mode breaks
- [The growing pains of database architecture (Figma)](https://www.figma.com/blog/how-figma-scaled-to-multiple-databases/) — a real company takes these steps: a bigger server, replicas, PgBouncer, then separate databases
- [ALTER TABLE (PostgreSQL docs)](https://www.postgresql.org/docs/current/sql-altertable.html) — the "Notes" explain `NOT VALID` and which changes rewrite the table

## Day 27: Search and the Inverted Index
Goal: Explain how a text search finds and sorts its results, and design a search service that stays in step with the main database.
Time: 70 minutes

### Learn
- **Inverted index** — The index at the end of a book lists each word with its pages. An inverted index does the same: for each word, it lists the documents that contain it. So a search reads two short lists instead of every text.
  Word: term — one word as it is stored in the index
  Word: postings — the sorted list of document IDs that belong to a term
  - "red" is in documents 2, 5, 9 and 14, and "shoes" in 5, 7 and 14. Walk along both lists together, and you find 5 and 14
  - Long lists also store jump marks, so the search can skip parts that can't match
  - Why `LIKE '%shoes%'` is slow: a normal index doesn't help here, so every row is read
  - To find the exact phrase "red shoes", the index must also store the position of each word. That makes it bigger
  Learn: [Elasticsearch from the Bottom Up, Part 1 (Elastic)](https://www.elastic.co/blog/found-elasticsearch-from-the-bottom-up) — "Inverted Indexes and Index Terms" and "Building Indexes"
  Done: you can write the inverted index for three short sentences on paper, and use it to answer a search for two words.
- **Text analysis** — A customer types "running shoe", and the product is called "Running Shoes". Without help, this is no match. So the texts and the search words are both cleaned in the same way first.
  Word: analyzer — the steps that turn a text into terms: split it, make it lowercase, remove accents
  Word: stemming — cutting words down to a root, so "shoes" and "shoe" become the same term
  Word: edge n-grams — all the beginnings of a word: "s", "sh", "sho", "shoe"
  - Why both sides need the same analyzer: if the index holds "shoe" and the query asks for "Shoes", nothing is found
  - Too much stemming gives wrong results: "university" and "universe" can both become "univers"
  - Synonyms: "sofa" should also find "couch"
  - Edge n-grams give you results while the user is still typing. The price is a much bigger index
  Learn: [Text analysis (Elastic docs)](https://www.elastic.co/docs/manage-data/data-store/text-analysis) — "Tokenization" and "Normalization"
  Done: you can list what happens to "The Running Shoes!" step by step, until only the terms are left.
- **Ranking with BM25** — A search finds 4,000 documents. Which ten come first? BM25 is the classic formula that gives every document a score.
  Word: BM25 — "best match 25", a scoring formula. Most search engines use it by default
  Word: IDF — "inverse document frequency": rare words count more than common ones
  - Rare words: in "the temporary directory", the word "the" is almost worthless, and "temporary" says a lot
  - More often is better, but less and less: ten times the word gives about twice the points, not ten times
  - Long documents lose points, because they contain many words by accident
  - Real shops add popularity, freshness, stock or distance. Then a slower and better model sorts the best few hundred again
  - Judge the ranking with clicks, or with queries rated by people. Your own feeling is not a test
  Learn: [Understanding TF-IDF and BM-25 (KMW Technology)](https://kmwllc.com/index.php/2020/03/20/understanding-tf-idf-and-bm-25/) — from "Reviewing TF-IDF" to "Step 2: Document Length". It builds the formula up piece by piece
  Done: you can name the three forces in BM25 (rare words, repeated words, length of the document) and the direction each one pushes the score.
- **Elasticsearch architecture** — One machine can't hold the index of a big shop. Elasticsearch splits it into shards and keeps copies of them, as you know from days 21 and 23. Inside each shard works Lucene, a library that does the real searching.
  Word: segment — a small finished index file inside a shard. It is never changed, only merged with others later
  Word: refresh — the moment when new documents become searchable, by default once a second
  - So a new product isn't found at once. This is called near real-time
  - A query goes to all shards. Each one finds its best results, and one server merges them
  - Deep pages are expensive: for results 9,991 to 10,000, every shard must send its best 10,000. By default, Elasticsearch refuses to go further
  Learn: [Elasticsearch (Hello Interview)](https://www.hellointerview.com/learn/system-design/deep-dives/elasticsearch) — "Pagination and Cursors" and "How it works"
  Done: you can draw a query over 3 shards, and say how many results are merged for page 1,000 with 10 per page (30,000).
- **Keeping the index in sync** — The truth is in your main database, and the search index is only a copy. Your app saves a product in the database, then crashes before it updates the index. Now the two disagree for ever.
  Word: dual write — writing the same change to two systems, one after the other
  Word: outbox — a table for events. The event is saved in the same transaction as the change itself
  - With an outbox, both are saved or neither. A small program then reads the events and updates the index, and tries again after an error
  - Or read the changes from the database's own log. This is called change data capture
  - Events can arrive late or twice. So each one carries a version number, and the index ignores older ones
  - Rebuilding without a break: fill a new index, then move the alias. That is the name the app uses, such as `products`
  Learn: [Understanding the Dual-Write Problem (Confluent)](https://www.confluent.io/blog/dual-write-problem/) — "What is the dual-write problem?", "Anti-patterns" and "The transactional outbox pattern"
  Done: you can show where a dual write breaks, and why the outbox survives a crash at the same place.

### Build
- **Tiny search engine** — You build a search engine for Python's own documentation, which is already on your computer. It has an inverted index and real BM25 scores, and about 50 lines are enough.
  1. Create `search.py` and collect the texts. Each function or class with an explanation becomes one document.

  ```
  import ast, math, pathlib, re, sysconfig, time
  from collections import Counter, defaultdict

  docs = []
  for file in pathlib.Path(sysconfig.get_paths()["stdlib"]).glob("*.py"):
      for node in ast.walk(ast.parse(file.read_text(encoding="utf-8"))):
          if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
              text = ast.get_docstring(node)
              if text:
                  docs.append((f"{file.stem}.{node.name}", text))
  print(len(docs))
  ```

  2. Write the analyzer: `tokens(text)` returns `re.findall(r"[a-z0-9]+", text.lower())`.
  3. Build the index: `postings[term][doc_number] = how often`. Use `defaultdict(dict)` and a `Counter` per document. Also store the length of each document and the average length.
  4. Write `find(query)`: take the postings of each term, start with the shortest, and keep only the documents that are in all of them.
  5. Add the BM25 score. N is the number of documents, n the number that contain the term, tf how often it is in this document. The document's score is the sum over the terms of the query:

  ```
  idf = math.log(1 + (N - n + 0.5) / (n + 0.5))
  part = idf * tf * (1.2 + 1) / (tf + 1.2 * (1 - 0.75 + 0.75 * length / average))
  ```

  6. Test the effect of rare words with the three texts "the dog runs", "the cat runs" and "the cat sleeps". The idf of "dog" must be larger than that of "cat", and "cat" larger than "the".
  7. Search for `the temporary directory`, and print the best three with the part of each term. Then write a full scan that calls `tokens` on every document. Check that it finds the same documents, and compare the times.
  Done: you have about 3,500 documents (with Python 3.13), and the test passes. The scan finds the same documents but takes at least 100 times longer. The best result is `tempfile.mkdtemp` or something similar, with a score near 10.8. Its parts are about 0.9 for "the", 4.0 for "temporary" and 5.9 for "directory". Other Python versions give slightly different numbers.

### Prove
- Q: A user renames a product but search shows the old name for a few seconds. Is it a bug?
  A: No, this is expected. The change travels through a stream of events to the program that updates the index, and then waits for the refresh. The copy is late, but it catches up (eventual consistency). Decide how late it may be, for example 10 seconds, and raise an alarm above that. Right after an edit, show the user the value from the main database. And load the details of a product from there too, not from the index.
- Q: Why is page 1,000 of search results expensive?
  A: With 10 results per page, it shows results 9,991 to 10,000. No shard knows which of its results will be there, so each one must send its best 10,000. One server then merges them all and shows only ten. Better use `search_after`: it continues after the last result of the page before. Or simply end the list earlier, because almost nobody goes that deep.
- Q: When is PostgreSQL full-text search enough?
  A: When you don't have huge amounts of text, simple ranking is fine, and results must be correct right after a change. PostgreSQL has its own inverted index for this, called GIN. Then you need no second system, and nothing has to be kept in sync. Move to a search engine when you need better ranking, tolerance for typing mistakes, or filters with counts over a lot of data. Also when searching slows down your main database.

### Read
- [Practical BM25: the algorithm and its variables](https://www.elastic.co/blog/practical-bm25-part-2-the-bm25-algorithm-and-its-variables) — what the numbers 1.2 (k1) and 0.75 (b) in your formula do
- [Elasticsearch: Near real-time search](https://www.elastic.co/docs/manage-data/data-store/near-real-time-search) — segments and refresh in one short page
- [PostgreSQL: Full Text Search](https://www.postgresql.org/docs/current/textsearch.html) — the simpler option. Start with its first section, "Introduction"

## Day 28: Probabilistic Data Structures
Goal: Save a lot of memory by accepting a small error that you can calculate, with Bloom filters, HyperLogLog and the count-min sketch.
Time: 65 minutes

### Learn
- **Bloom filter** — On day 8 you saw what it answers: "definitely not there" or "maybe there". This is how: it is a row of bits, all 0 at first. To add a name, several hash functions choose places, and you set those bits to 1.
  Word: false positive — the filter says "maybe there", but the item was never added
  - Looking up: check the same places. One 0 proves that it was never added. Only 1s means maybe, because other items may have set them
  - The size: about 10 bits per item and 7 hash functions give roughly 1% false positives, however long the items are
  - You can't delete: setting a bit back to 0 might remove other items too
  - If you add far more items than planned, nearly all bits are 1, and the answer is always "maybe"
  - Databases use them to avoid reading files for nothing
  Learn: [Bloom Filters (samwho.dev)](https://samwho.dev/bloom-filters/) — now the second half: "How bloom filters work", "False-positive rates" and "Removing items from a bloom filter"
  Done: you can draw 10 bits, add two words with 3 places each, and show a false positive.
- **HyperLogLog** — How many different people visited today? Remembering every visitor takes a lot of memory. HyperLogLog only remembers how surprising the hashes were.
  Word: HyperLogLog — a tiny structure that estimates how many different items it has seen
  - The idea: a hash looks like random bits. One that starts with 10 zeros turns up once in about 1,000 hashes. So if 10 is your record, you have probably seen about 1,000 different items
  - The same visitor always gives the same hash. So coming back changes nothing
  - One record can be luck. So the items are split into many groups, and each group keeps its own record
  - In Redis: at most 12 KB with a typical error of 0.81%, so about 8,000 in a million
  - Two of them can be merged without counting anyone twice: 30 days become one month. But you can't ask who came, or remove anyone
  Learn: [HyperLogLog in Presto (Engineering at Meta)](https://engineering.fb.com/2018/12/13/data-infrastructure/hyperloglog/) — from "What led to HyperLogLog?" to "HLL: Improving accuracy even further"
  Done: you can explain why a visitor who comes ten times is counted once, and why adding up the daily numbers doesn't give the monthly number.
- **Count-min sketch** — Which products were viewed most in the last hour? One counter per product can get huge. This sketch uses a small table of counters that the products share.
  Word: count-min sketch — a small table of shared counters that estimates how often each item came
  Word: heavy hitter — an item that appears far more often than the others
  - Adding: each row has its own hash function, which chooses one counter in that row. Raise it by 1
  - Asking: look at the item's counter in every row and take the smallest. Others have raised it the least
  - The answer is never too low, but often too high, because others raise the same counters
  - So rare items look too frequent. An error of 70 is nothing for a count of 40,000, but everything for a count of 1
  - For the top 10 heavy hitters, keep a small list of the ten highest estimates
  Learn: [Count-Min Sketch (Florian Hartmann)](https://florian.github.io/count-min-sketch/) — from the start to the end of "Fewer Hash Conflicts"
  Done: you can explain to a friend why the smallest counter is the best guess, and why it can't be too low.
- **Reservoir sampling and t-digest** — Two more tools for endless streams. One keeps a fair sample, the other estimates percentiles such as p99.
  Word: reservoir sampling — keeping a fair random sample of a stream when you don't know how long it will be
  Word: t-digest — a small summary of many numbers that can estimate any percentile
  - Reservoir: keep the first 10 items. Item number i then gets in with the chance 10/i and replaces a random one. Item 1,000 gets in with 1%. At every moment, each item so far had the same chance
  - t-digest: it puts similar numbers into groups and keeps only the average and size of each group. Groups near the ends are very small, so p99 stays exact enough
  - Why it is useful: you can't average the p99 of ten servers. That gives a wrong number. But you can merge their ten t-digests and then ask for the p99
  Learn: [Reservoir Sampling (samwho.dev)](https://samwho.dev/reservoir-sampling/) — from "Sampling when you don't know the size" to "Applying this to log collection". For t-digest the points above are enough
  Done: you can write the reservoir loop in five lines, and name one job for each of the two tools.

### Build
- **Bloom filter and count-min from scratch** — You write both in Python and compare them with the exact answer. Then you have seen the error yourself, and can say what it buys. The whole program runs for about 15 seconds.
  1. Create `sketch.py` with one helper for both. It turns a text into several places in a table, each from another part of one long hash:

  ```
  import hashlib

  def positions(text, count, size):
      d = hashlib.sha256(text.encode()).digest()
      return [int.from_bytes(d[4*i:4*i+4], "big") % size for i in range(count)]
  ```

  2. Bloom filter for 100,000 keys and 1%: that needs 958,506 bits and 7 places per key. Use `bits = bytearray(958_506 // 8 + 1)`. A byte holds 8 bits. `bits[p // 8] |= 1 << (p % 8)` sets bit p, and `bits[p // 8] & (1 << (p % 8))` reads it.
  3. Add "key0" to "key99999". Check that the filter finds them all. Then ask for "other0" to "other99999", and count the wrong answers. Compare with the prediction: `(1 - math.exp(-7 * n / 958_506)) ** 7`, with n = 100,000.
  4. Add 900,000 more keys, so that it holds ten times what you planned. Ask for the others again, and compare with the formula for n = 1,000,000.
  5. Make a stream in which a few items are very common (a Zipf distribution: item number i comes with weight 1/i). Use the names "item1" to "item100000", and `random.choices(names, weights, k=500_000)`.
  6. Count-min with 5 rows of 2,000 counters, `array("I", [0]) * 2000` from the module `array`. Feed it the stream, and count exactly with a `Counter` at the same time. After each item, save its new estimate in a dictionary `top`. If `top` has more than 10 items, delete the smallest.
  7. Compare the two top 10 lists. Look also at the estimates of items that came only once. Then compare the memory with `sys.getsizeof`: for the set and the dictionary, add the size of every text in it.
  Done: no key is missing. Between 0.9% and 1.1% of the other keys are false positives, and the formula says 1.0%. Overfilled, it is about 99.5%. The filter uses 120 KB, and a `set` about 9 MB. Both top 10 lists contain the same items, with estimates that are 30 to 120 too high and never too low. Items that came once look like about 70. The sketch uses 40 KB, and the dictionary about 5 MB.

### Prove
- Q: How would a Bloom filter help username availability checks, and what is the risk?
  A: If the filter says "definitely not there", the name was free when the filter was last updated, and you save a database read. If it says "maybe", ask the database, because it can be a false positive. The risk is a name that was taken a second ago and isn't in the filter yet. So the last word belongs to a unique constraint in the database when the user signs up.
- Q: Count daily unique visitors for 1 million pages. Exact or approximate?
  A: Approximate. An exact set of visitor IDs for a popular page needs many megabytes, and there are a million pages. HyperLogLog needs at most 12 KB per page, so at most 12 GB in total, with a typical error below 1%. The days can also be merged into months. Count exactly only when money or a legal report depends on it.
- Q: Which errors can count-min make, and why does that matter for abuse detection?
  A: It can only count too high, because other items share the counters. So somebody who really sends too many requests is never missed. But an innocent user could look guilty. Use the sketch as a first filter, and give the suspicious users an exact counter before you block anyone.

### Read
- [Redis: Probabilistic data structures](https://redis.io/docs/latest/develop/data-types/probabilistic/) — ready-made versions of everything from today
- [Bloom Filters by Example](https://llimllib.github.io/bloomfilter-tutorial/) — type in your own words and watch the bits change
- [Redis: t-digest](https://redis.io/docs/latest/develop/data-types/probabilistic/t-digest/) — "What is t-digest?" and "Use cases", if you want to know more about percentiles in streams

## Day 29: Geospatial Indexing
Goal: Answer "what is near me?" efficiently for both fixed places and moving vehicles.
Time: 65 minutes

### Learn
- **Why two normal indexes fail** — You want all cafés within 2 km. A place on Earth is two numbers: latitude (how far north) and longitude (how far east). An index sorts by one number at a time, and that is the problem.
  Word: geospatial — about places on the Earth
  - For a circle of 2 km in Paris, an index on latitude finds every café in a strip 4 km high that runs around the whole globe. That is about 105,000 km², for a circle of 13 km²
  - An index on longitude gives another huge strip, from pole to pole. Finding what lies in both means reading a lot of rows for nothing
  - What you need: one key that keeps places close together if they are close on the map
  - One degree of longitude is 111 km at the equator, 56 km in Oslo and 0 at the pole. So compare real distances at the end, never degrees
  Learn: [What is GeoHashing? (AlgoMaster)](https://blog.algomaster.io/p/geohashing) — only "1. The Problem: Finding Nearby Entities Efficiently"
  Done: you can draw the two strips on a map, and show the small piece that you really wanted.
- **Geohash** — Cut the world map into left and right, then top and bottom, and so on. Each cut adds a bit: 1 for right or top, else 0. The bits become a short text, such as `u09tun` for the Eiffel Tower.
  Word: cell — one rectangle of the map, where all places have the same code
  - At the equator, 5 letters mean 4.9 × 4.9 km, 6 mean 1.2 × 0.6 km, and 7 mean 153 × 153 m. Further north, cells are narrower
  - The same first letters mean the same larger cell, so a normal B-tree finds such places together
  - The trap: two houses in Greenwich, 14 m apart, have the codes `gcpuzg` and `u10hb5`, because a border runs between them
  - The fix: search the 8 neighbours too. That is enough if cells are at least as wide and high as the search radius. Otherwise add another ring
  Learn: [What is GeoHashing? (AlgoMaster)](https://blog.algomaster.io/p/geohashing) — "2. How GeoHashing Works?", then "The Edge Case Problem". A slip there: the code for San Francisco ends in k, not f
  Done: you can find the first three bits of Paris (latitude 49, longitude 2): right, top, left, so 110.
- **Quadtree and R-tree** — Geohash cells have a fixed size. But a city is full of cafés and a desert is empty. These two trees adapt to that.
  Word: quadtree — a square that is cut into four, again and again, until no piece holds more than, say, 100 places
  Word: bounding box — the smallest upright rectangle around a shape
  - A quadtree has tiny squares in the city and huge ones in the desert. So every search reads about the same number of places
  - It usually lives in memory, so it must be built again after a restart
  - An R-tree puts neighbouring shapes into a box, and boxes into bigger boxes. So it also handles streets and parks, not only points
  - PostGIS, the add-on for maps in PostgreSQL, uses an R-tree. It checks the boxes first (fast), then the exact shapes of the few that are left (slow)
  Learn: [An interactive explanation of quadtrees (Jim Kang)](https://jimkang.com/quadtreevis/) — click on the map and add 100 points. For the R-tree, the points above are enough
  Done: you can draw ten points, most of them in one corner, and cut the square until no piece holds more than two.
- **S2 and H3 cells** — Two free libraries that cover the globe with cells. S2 from Google uses squares. H3 from Uber uses hexagons, shapes with six sides.
  Word: space-filling curve — one long line that visits every cell, so that neighbours on the line are neighbours on the map
  - S2 puts the globe on a cube and numbers its cells along such a curve. So a whole district becomes a few ranges of numbers, which any B-tree can read
  - A square has near neighbours at its sides and farther ones at its corners. All six neighbours of a hexagon are about equally far. That suits maps of supply and demand
  - The price: seven small hexagons don't fit exactly into a big one, so sums for larger cells are slightly wrong. Four squares fill a square exactly
  Learn: [S2 and H3 compared (H3 docs)](https://h3geo.org/docs/comparisons/s2/) — the whole page is short. Look at the map at the end
  Done: you can choose one for a map of taxi demand (H3) and one for "which shops are inside this district?" (S2), each with a reason.
- **Moving objects** — Cafés stay where they are. Taxis don't. With 1 million drivers who report every 4 seconds, you get 1,000,000 ÷ 4 = 250,000 writes per second. That is too many for a normal index on disk.
  - Only the latest position counts, so keep it in memory. In Redis, `GEOADD` saves a position and `GEOSEARCH` finds the nearest. Redis uses a geohash inside
  - One Redis key lives on one shard. So use one key per city or large cell, to spread the load
  - Drivers who switch off must disappear. Save the time of each report, and remove everyone who has been silent for 30 seconds
  - If a server dies, the positions are gone. That is acceptable, because 4 seconds later every driver sends a new one
  - Send the history of all trips to a log or queue, separately, for bills and statistics
  Learn: [Design a Ride-Sharing Service Like Uber (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/uber) — deep dive "1) How do we handle frequent driver location updates and efficient proximity searches on location data?"
  Done: you can say why losing all positions is no disaster, while losing the list of cafés would be.

### Build
- **Nearby search with geohash** — You write the search yourself and compare it with the slow way that checks every point. So you can prove that nothing is missed, not even at the borders. Plain Python is enough.
  1. Write `encode(lat, lon, length)`. Start with longitude from -180 to 180 and latitude from -90 to 90. Take turns, longitude first: cut the range in half. In the upper half write 1, else 0, and keep that half. Every 5 bits give a number from 0 to 31, which chooses one letter of `0123456789bcdefghjkmnpqrstuvwxyz`. Test it: `encode(48.8584, 2.2945, 6)` is `u09tun`.
  2. Add the distance in metres, a formula called haversine:

  ```
  import math

  def dist(lat1, lon1, lat2, lon2):
      lat1, lon1, lat2, lon2 = map(math.radians, (lat1, lon1, lat2, lon2))
      x = (math.sin((lat2 - lat1) / 2) ** 2
           + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2)
      return 2 * 6_371_000 * math.asin(math.sqrt(x))
  ```

  3. Make 200,000 random points in London: latitude 51.35 to 51.65, longitude -0.35 to 0.10. Put them in a dictionary from cell to points.
  4. Write the neighbours. A cell with 5 letters is 180/4096 degrees high and 360/8192 wide, with 6 letters 180/32768 and 360/32768, and with 7 letters 180/131072 and 360/262144. Take the middle of your cell, go that many steps up, down, left or right, and call `encode` again.
  5. Write `nearby(lat, lon)`: the 10 nearest points within 2 km. Search your own cell, then the ring around it, then the next ring. Stop when the 10th result is closer than the nearest edge of the area you have searched, or when that edge is more than 2 km away.
  6. Make 200 queries: 150 random ones, and 50 that lie 1 m north of the border of a 6-letter cell. Compare each result with brute force, which measures the distance to all 200,000 points. That takes one to two minutes.
  7. For 5, 6 and 7 letters, write down the points that you looked at per query and the time. Then search only your own cell, and count the wrong results.
  Done: all 200 results equal brute force, for all three lengths. You look at about 5,000, 570 and 50 points per query instead of 200,000, and the time falls from hundreds of milliseconds to about 10 or less. With only your own cell, about 20, 125 and 200 of the 200 results are wrong.

### Prove
- Q: How do you pick the cell size?
  A: I start with the usual search radius and take cells of about that size, so that a query reads about nine of them. Cells that are too small mean many lookups, and cells that are too large mean measuring the distance to many useless points. Cities and countryside differ a lot. So I store codes of several lengths, or search outward in rings until I have enough results.
- Q: Design storage for restaurants versus drivers. Same system?
  A: No. Restaurants rarely change, must never be lost, and need filters such as "Italian, open now". So PostgreSQL with PostGIS, or a search engine that knows places, fits well. Drivers move every few seconds and only the latest position counts. So I keep them in memory, split by city or cell, and remove silent ones after some seconds. The history goes to a queue.
- Q: Sharding drivers by geography: what breaks?
  A: The load becomes uneven: the city centre at rush hour is hot while the suburbs sleep. And a rider near a border needs drivers from two shards. So I cut the map into many small cells, and a table says which server has which cell. Then I can move or split hot cells, and add copies for reading. A search asks for all neighbouring cells, wherever they live.

### Read
- [Geohashes (Movable Type Scripts)](https://www.movable-type.co.uk/scripts/geohash.html) — type in the position of your home and see its cell on a map
- [H3: Uber's Hexagonal Hierarchical Spatial Index](https://www.uber.com/us/en/blog/h3/) — why Uber chose hexagons for prices and demand
- [Redis geospatial](https://redis.io/docs/latest/develop/data-types/geospatial/) — a ready-made nearby search with two commands

## Day 30: Time Series and Columnar Analytics
Goal: Explain why analytics runs on different storage from the app database, and control cost with partitions, roll-ups and cardinality limits.
Time: 70 minutes

### Learn
- **OLTP versus OLAP** — A shop's database does two very different jobs. "Save this order" touches a few rows and must take milliseconds. "Revenue per country for the whole year" reads millions of rows.
  Word: OLTP — online transaction processing: many small reads and writes, such as orders and logins
  Word: OLAP — online analytical processing: few but huge questions, such as reports. Also called analytics
  - OLTP wants whole rows, found by their key. OLAP wants a few columns of nearly all rows
  - Why you don't run the yearly report on the main database: it reads so many pages that it pushes the useful ones out of memory, and customers wait
  - So copy the data to a second system: every night as a file, or all the time by change data capture, as on day 27
  - Always ask how fresh a report must be. "Yesterday" is much cheaper than "now"
  Learn: [OLAP and OLTP compared (AWS)](https://aws.amazon.com/compare/the-difference-between-olap-and-oltp/) — "Key differences: OLAP vs. OLTP" and "Example of OLAP vs. OLTP"
  Done: you can sort these into the two groups: show one order, top 10 products of the year, change an address, average basket per month.
- **Columnar storage** — A normal database stores row after row. A columnar database stores column after column: first all dates, then all countries, then all prices. So a question about prices never touches the rest.
  Word: columnar — the values of one column lie together on the disk
  - An example: 100 million rows with 100 columns of 8 bytes are 80 GB. A question about 3 columns reads 2.4 GB
  - Similar values lie together, so they shrink well. "DE, DE, DE, DE" becomes "4 × DE". Country names become small numbers with a list beside them. 1000, 1005, 1010 becomes 1000, +5, +5
  - The price: changing one row means touching 100 places. So write in large batches
  - Names to know: ClickHouse and BigQuery are columnar databases, and Parquet is a columnar file format
  Learn: [What is a columnar database? (ClickHouse)](https://clickhouse.com/resources/engineering/what-is-columnar-database) — from "What is a columnar database?" to "When to pick which", and "Updates"
  Done: you can write a table of 3 rows and 3 columns on paper in both orders, and mark what "sum of the prices" reads.
- **Skipping data** — The fastest way to read data is not to read it. Big files are stored in blocks, and each block notes its smallest and largest value. If you ask for March and a block goes from May to July, it is skipped.
  Word: row group — a block of rows in a Parquet file, in DuckDB usually 122,880 rows
  - It only works if the data is sorted by the column you filter on. Unsorted, every block holds a bit of every month, and nothing can be skipped
  - The usual choice: one partition per day or month, and inside it sorted by customer or type of event
  - The common mistake: one partition per user. That makes millions of tiny files, and opening them costs more than reading them
  Learn: [Parquet Tips (DuckDB docs)](https://duckdb.org/docs/2.0/data/parquet/tips.html) — "Selecting a ROW_GROUP_SIZE" and "Sorting Rows to Improve Row Group Pruning". DuckDB is a small analytics database that runs inside your Python program
  Done: 10 blocks hold the days 1 to 100, sorted. You can say how many blocks a question about day 35 reads (1), and how many if the rows are mixed (10).
- **Time-series engines** — The temperature of a server every 10 seconds, a share price every second: such data only grows at the end. Special databases store it in very little space.
  Word: time series — measurements of one thing, each with its time
  - Times come at a steady beat. Store the gaps: 10, 10, 10, 11. Then store how the gaps change: 0, 0, 1. Most are 0, and a 0 needs one bit
  - Values often stay the same or change little. So store only the bits that differ from the last value
  - Facebook's Gorilla database got from 16 bytes per point down to 1.37 on average. For 100,000 points per second, that is 12 GB a day instead of 138 GB
  - The price: a point that comes late doesn't fit into a finished block. So many systems refuse points that are too old
  Learn: [Time-series compression algorithms, explained (Tiger Data)](https://www.tigerdata.com/blog/time-series-compression-algorithms-explained) — "Delta-encoding", "Delta-of-delta encoding" and "XOR-based compression"
  Done: you can turn the times 100, 110, 120, 130, 141 into gaps (10, 10, 10, 11) and into changes of gaps (0, 0, 1).
- **Cardinality and retention** — A metric is a number that you watch, such as requests per second. It has labels, such as the endpoint. Every combination is a series of its own and costs memory.
  Word: cardinality — the number of different values or combinations
  Word: roll-up — a summary that replaces many raw points, such as one row per hour
  - 5 methods × 20 endpoints × 50 servers are 5,000 series. Add a label with 200 customers, and it is 1,000,000. That can stop the whole monitoring, so IDs belong in logs
  - Old data needs less detail: keep raw points for days, 5-minute values for months, hourly values for years. That is 8,640, then 288, then 24 points a day
  - A roll-up must keep the sum and the count, not the average. 100 requests of 10 ms and then one of 1,000 ms: the average of the two averages is 505 ms, but the true average is 20 ms
  - Percentiles can't be averaged either. Keep a t-digest (day 28)
  Learn: [Instrumentation (Prometheus docs)](https://prometheus.io/docs/practices/instrumentation/) — "Use labels" and "Do not overuse labels"
  Done: you can calculate the two averages, and say why `user_id` must never be a label.

### Build
- **Row versus column comparison** — You store the same 5 million events twice: in SQLite, which works in rows, and in a Parquet file, which works in columns. Then you ask both the same question. You need about 1 GB of free disk space.
  1. Create `events.db` with Python's `sqlite3`: one table `events` with 15 columns. Take `id` (primary key), `day` (text such as 2026-03-01), `country`, `revenue`, `user_id`, `product_id`, `quantity`, `event`, `device`, `browser`, `currency`, `campaign`, `page`, `session` (16 random letters) and `duration_ms`. Fill it with 5 million rows of random values. Each row gets a random day of one year. Use `executemany` with a generator (a function with `yield`). That takes about half a minute.
  2. Ask SQLite for the revenue per country per day, and measure it three times: `SELECT day, country, sum(revenue) FROM events GROUP BY day, country`.
  3. Run `pip install duckdb`. Copy the table into a Parquet file:

  ```
  import duckdb

  duckdb.sql("ATTACH 'events.db' AS old (TYPE sqlite)")
  duckdb.sql("COPY (SELECT * FROM old.events) TO 'events.parquet' (FORMAT parquet)")
  ```

  4. Ask the same question with `FROM 'events.parquet'`. Write down the file size and the time for both. Put `EXPLAIN` before the query, and look for the list of columns that DuckDB reads.
  5. Make a second file `sorted.parquet`. It is the same, but with `ORDER BY day` in the inner query.
  6. Ask both files for one day: the revenue per country `WHERE day = '2026-03-01'`. Measure the time.
  7. Now look at the reason. Count the row groups that could contain this day, for both files: `SELECT count(*) FROM parquet_metadata('events.parquet') WHERE path_in_schema = 'day' AND '2026-03-01' BETWEEN stats_min_value AND stats_max_value`.
  8. Last, read 1,000 single rows by `id` from SQLite, and 20 from the Parquet file.
  Done: a table with size, time and columns read. SQLite needs about 560 MB (a bit more or less, depending on your texts) and several seconds, because it reads all 15 columns. DuckDB reads 3. 5 million rows are about 41 row groups. In the mixed file all of them may contain the day, in the sorted file only 1 or 2, and you can explain why. For single rows by their key, SQLite wins: 1,000 take about a tenth of a second.

### Prove
- Q: Why not run dashboards on a read replica of PostgreSQL?
  A: For a small company that is fine, and it protects the main server. But the replica still stores whole rows, so a question about 3 columns reads all 100. Long queries can also get in the way of the changes that the replica must copy. When reports read many gigabytes, a columnar database is much faster and cheaper. The price is a second system and the job that fills it.
- Q: Your metrics database keeps running out of memory after a deploy. What do you suspect?
  A: A new label with too many values, such as the user ID, a request ID or the full URL. Every value starts a new series. I list the metrics with the most series, and remove the label or shorten it, for example `/orders/123` to `/orders/{id}`. Then I set a limit per team, so that one mistake can't break the monitoring for all.
- Q: How do you provide unique users for any date range quickly?
  A: I store one HyperLogLog sketch per day and country, and merge the sketches of the days that are asked for. Adding up the daily numbers would count someone who comes every day many times. If the number must be exact, I keep the set of user IDs per day, or read the raw data. Both cost far more.

### Read
- [Why is ClickHouse so fast?](https://clickhouse.com/docs/get-started/about/why-clickhouse-is-so-fast) — "Storage layer: data pruning" and "Storage layer: data compression"
- [Gorilla: A Fast, Scalable, In-Memory Time Series Database](https://www.vldb.org/pvldb/vol8/p1816-teller.pdf) — the paper from Facebook. The introduction is enough for now
- [File Format (Parquet docs)](https://parquet.apache.org/docs/file-format/) — one short page with a drawing of row groups and columns

## Day 31: Case Study - Design a Distributed Key-Value Store
Goal: Combine partitioning, replication, storage and failure handling into one coherent key-value store.
Time: 90 minutes

### Learn
- **Requirements and numbers** — "Design a key-value store such as DynamoDB." You know the parts from days 15 to 25. Today you put them together. First you ask, then you calculate.
  Word: zone — one of several separate data centres in a region
  - Ask: how big are the values? Must a read see the newest write? What may fail? Do we search by range?
  - Agree on: `put`, `get`, `delete`, values up to 1 MB, and no lost data if a zone fails
  - Storage: 10 TB with 3 copies is 30 TB. Put 2 TB on each 4 TB disk, because compaction needs room. That is 15 nodes, 5 in each of 3 zones
  - Load: 100,000 reads per second from 2 copies each, and 20,000 writes to 3 copies. Per node, that is 200,000 ÷ 15 = 13,300 reads and 60,000 ÷ 15 = 4,000 writes
  - If a zone fails, 10 nodes remain, with 20,000 reads each. An SSD manages that
  Learn: [Design A Key-value Store (ByteByteGo)](https://bytebytego.com/courses/system-design-interview/design-a-key-value-store) — the first two parts, up to "Single server key-value store"
  Done: you can calculate the 15 nodes and their load on paper, and then the nodes for 40 TB (60).
- **API and data model** — Three calls are enough for the client. The interesting part is a small extra value that travels with them: the version. It tells the store what the client knew when it wrote.
  Word: compare-and-set — write only if the value is still the one that I read. Otherwise the store refuses
  Word: checksum — a short number calculated from the data. If the data is damaged, the number no longer fits
  - `get(key, consistency)` returns the value and a `context`, which holds the version. `put(key, value, context)` sends it back
  - So the store can see whether two changes followed each other or were concurrent, as on day 22
  - Store for each entry: key, value, version, time, a mark for deleted (the tombstone) and a checksum
  - Decide early: does a write simply overwrite, or is it a compare-and-set? For the second, all copies must agree on one order, so you need a leader
  Learn: [Design A Key-value Store (ByteByteGo)](https://bytebytego.com/courses/system-design-interview/design-a-key-value-store) — "Consistency models" and "Inconsistency resolution: versioning"
  Done: you can write the three calls and the six stored fields from memory, and say what the context is good for.
- **High-level design** — Begin with the simplest thing that works: one server with an LSM engine, as on day 15. Then say what breaks. 30 TB don't fit, 100,000 reads are too many, and if it dies, everything is gone. So you split the keys and copy them.
  - Split: cut the keys by their hash into 1,024 logical partitions (day 23). A table says which nodes hold which partition
  - Copy: each partition lives on 3 nodes, one in each zone
  - The way of a `put`: any node can take it and becomes the coordinator. It finds the 3 nodes, sends to all of them, and answers after 2 have said "saved"
  - On each node: first the log, then the memtable, later an SSTable. A `get` looks in the memtable, then in the files, and Bloom filters skip most of them
  - The table of partitions comes from gossip, or from a small group of servers that all trust
  Learn: [Design A Key-value Store (ByteByteGo)](https://bytebytego.com/courses/system-design-interview/design-a-key-value-store) — "System architecture diagram", "Write path" and "Read path"
  Done: you can draw a `put` from the client to the three disks, and mark the moment when the client gets its answer.
- **Deep dive: consistency choice** — The most important decision: what happens if the copies can't reach each other? There are two good answers. Choose one aloud.
  Word: Raft — a method by which a few servers elect a leader and agree on every write, as long as a majority is up
  - Option 1, no leader: any 2 of 3 copies are enough. Writing goes on during most failures. But concurrent writes happen, and somebody has to merge them
  - Option 2, one Raft group per partition: every write goes through the leader and counts once a majority has stored it. Reads from the leader are always new, and compare-and-set works. But if the leader dies, this partition can't write for a few seconds, until a new one is elected
  - Say: "For shopping carts I take option 1, because being able to write matters most. For account balances I take option 2, because a wrong value costs more than a short wait"
  Learn: [Raft, step by step (The Secret Lives of Data)](https://thesecretlivesofdata.com/raft/) — an animation. Watch the leader election and the log replication
  Done: you can explain both options in two minutes, and choose one for a shop's stock numbers, with a reason.
- **Deep dive: failure and growth** — The interviewer now pulls out plugs. Go from small to big: a node is away for a minute, a node is gone for ever, the data doubles.
  - Away for a minute: another node keeps the missed writes as hints and delivers them later (day 22)
  - Gone for ever: a new node copies 2 TB from the others. At 200 MB per second, that takes 2.8 hours. Limit the speed, so that customers don't notice. Merkle trees show which parts differ
  - Growing: each zone holds one copy of all 1,024 partitions, each about 10 GB. Its 5 nodes have about 205 each. A 6th one takes over about 171, and no key is ever split again. So add one node per zone
  - The trap while a piece moves: a write that reaches only the old node is missing after the switch. So copy first, send new writes to both, switch when the new one has everything, and only then delete
  Learn: [Design A Key-value Store (ByteByteGo)](https://bytebytego.com/courses/system-design-interview/design-a-key-value-store) — "Handling failures", with all its parts
  Done: you can tell the story of one write that arrives in the middle of a move, and say why it isn't lost.

### Build
- **35-minute closed-book design** — Now you do the whole interview alone, aloud and with a clock. Close all pages. Use paper or a free board such as excalidraw.com, and your card from day 13.
  1. Set a timer to 35 minutes. Minutes 0 to 5: your questions, the features, what you leave out, and the numbers up to the count of nodes.
  2. Minutes 5 to 9: the three calls with the version, and the stored fields.
  3. Minutes 9 to 20: one server first, what breaks, then partitions and copies. Draw the way of one write and one read.
  4. Minutes 20 to 33: the consistency choice, and then failure and growth. For every decision say the other option and its price.
  5. Minutes 33 to 35: three numbers that you would watch in production.
  6. Give yourself one point for each: features and limits; numbers with the node count; the calls with a version; how keys are split; copies in different zones; the write path down to the disk; the read path with Bloom filters; both consistency options and your default; what happens with concurrent writes; a short and a permanent failure; adding a node; three numbers to watch.
  7. Take the weakest part, read only that topic again, and explain it once more without looking.
  Done: you have a score out of 12. With 9 or more, go on. With less, repeat the design in three days. Three good numbers to watch are the p99 time of reads and writes, how far copies are behind, and how full the disks are.

### Prove
- Q: How does a read behave when one replica returns an older version?
  A: The coordinator compares the versions. If one clearly follows the other, it returns the newer one and sends it to the copy that is behind. That is read repair. If the two are concurrent, it returns both or merges them by a fixed rule. If I use last-write-wins, I say openly that one of the two changes can get lost.
- Q: How do you support range scans?
  A: With a hash, neighbouring keys land on different nodes, so a range would ask all of them. Instead I can cut by ranges of keys, such as A to F, and split a range when it gets too big. The price is hot spots, for example when all new keys start with today's date. A middle way is to hash only the first part of the key, and keep the second part sorted inside the partition.
- Q: How do you detect silent disk corruption?
  A: I store a checksum with every block and check it at every read. If it doesn't fit, I take a good copy from another node and replace the bad block. Data that nobody reads needs a background job that checks everything slowly, for example once every few weeks. Without it, all three copies could be damaged before anyone notices.

### Read
- [Dynamo: Amazon's Highly Available Key-value Store](https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf) — the famous paper. Compare your design with sections 4 and 5
- [TiKV Deep Dive](https://tikv.org/deep-dive/introduction/) — a real store that took option 2, with one Raft group per partition
- [Fixed Partitions (Unmesh Joshi, martinfowler.com)](https://martinfowler.com/articles/patterns-of-distributed-systems/fixed-partitions.html) — one short page on why the 1,024 partitions stay the same when nodes come and go

## Day 32: Case Study - Design a Distributed Rate Limiter
Goal: Enforce limits across many servers with minimal delay, and defend the accuracy versus latency trade-off.
Time: 85 minutes

### Learn
- **Requirements and numbers** — On day 10 you wrote a rate limiter for one server. Now an API has 20 servers at the entrance, and a user may reach any of them. The limit must hold for all of them together.
  - Ask: whom do we limit: users, API keys or IP addresses? May a few requests too many get through? What happens if the limiter itself fails?
  - Agree on: limits per user and endpoint, a few milliseconds of extra time, a clear 429 answer, and no outage if one part breaks
  - Memory: 100 million users × 100 bytes are 10 GB. That fits into one server
  - Speed: 1 million requests per second. One Redis server manages roughly 50,000 to 100,000 checks per second. So you need 10 to 20 shards, and the speed decides, not the memory
  - With two rules per request, for example per user and per endpoint, the number of checks doubles
  Learn: [Design a Rate Limiter (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/distributed-rate-limiter) — "Understanding the Problem", then "1) How do we scale to handle 1M requests/second?"
  Done: you can calculate memory and shards on paper, and say which of the two decides the size.
- **API and rule model** — The limiter answers one question: may this request pass? Everything else is in the rules, and rules change more often than code.
  Word: gateway — the servers at the entrance of an API. Every request passes them before it reaches a service
  - The call: `check(key, rule, cost)` returns `allowed`, `remaining` and `retry_after`
  - A rule is a small record: who (user or IP), which endpoint, 50 tokens at most, 10 new ones per second, and what to do if the limiter fails
  - Keep the rules in a database, send changes to all gateways, and hold a copy in their memory. So a new limit works within seconds, without a deploy
  - Try a new rule in "report only" mode first. It counts whom it would block, but lets everybody pass. That way you find mistakes before your customers do
  Learn: [Design a Rate Limiter (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/distributed-rate-limiter) — "5) How do we handle dynamic rule configuration?"
  Done: you can write one rule for a login page and one for a search page, and say why the two differ.
- **High-level design** — Start simple: each gateway counts alone, in its own memory. That breaks at once, because a user who reaches 20 gateways gets 20 times the limit. So all gateways share one place for the counters: Redis.
  - Check in the gateway, before any expensive work. A refused request should cost almost nothing
  - Store two values per key, the tokens and the time of the last request, as on day 10. Split the keys over the shards by their hash
  - Reading, calculating and writing must be one atomic step. Otherwise two gateways read the same last token and both let a request through. A Lua script does it in one round trip
  - Take the time from the Redis server, not from the gateways. Their clocks differ by some milliseconds
  - Let idle keys expire. With 50 tokens and 10 new ones per second, a bucket is full after 5 seconds, so forget it
  Learn: [Design A Rate Limiter (ByteByteGo)](https://bytebytego.com/courses/system-design-interview/design-a-rate-limiter) — "High-level architecture", "Detailed design" and "Race condition"
  Done: you can draw the way of an allowed and of a refused request, and show where the two gateways would collide without the script.
- **Deep dive: accuracy versus delay** — Asking Redis for every request is exact, but each question costs a trip over the network, usually around a millisecond. The interviewer will ask whether you can avoid it. You can, if you accept small mistakes.
  - Only local: each of 20 gateways allows a twentieth, 5 of 100. Very fast. But a user whose requests all land on one gateway gets only 5
  - Count locally, compare later: every gateway lets requests through and reports its counts every 100 ms. A user who sends 1,000 per second gets up to 100 extra through before the others know
  - Borrow in advance: a gateway fetches 10 tokens at once and hands them out alone. That means ten times fewer questions, and never too many requests. But borrowed tokens may lie unused
  - Say: "I ask Redis for logins and payments, because they must be exact. For normal traffic I count locally and report every 100 ms"
  Learn: [High Performance Ratelimiting (Databricks)](https://www.databricks.com/blog/high-performance-ratelimiting-databricks) — "Scaling Efficiently" and "Enforcement Accuracy". A real team made exactly this decision
  Done: you can name the mistake that each of the three ways makes: too strict, too loose, or wasted tokens.
- **Deep dive: failure and hot keys** — A limiter protects the system, so it must not become the thing that breaks it. Two questions come in nearly every interview: what if Redis is down, and what if one key gets most of the traffic?
  - Wait only a few milliseconds for Redis. After many errors, a circuit breaker stops asking for a while, and the gateways use local limits
  - If even that is impossible: let normal traffic in (fail open), but keep logins and payments closed (fail closed)
  - One attacker with 200,000 requests per second has one key, so one shard gets everything. More shards don't help
  - The fix: when Redis says "blocked for 3 seconds", the gateway remembers that and refuses by itself. The flood never reaches Redis
  - Keep a copy of every shard that can take over. Lost counters are no disaster, because all buckets simply start full again
  Learn: [Design a Rate Limiter (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/distributed-rate-limiter) — "2) How do we ensure high availability and fault tolerance?" and "4) How do we handle hot keys (viral content scenarios)?"
  Done: you can say what a normal user notices when one Redis shard dies, second by second.

### Build
- **Design plus atomic script** — First the interview, then the one piece of code that interviewers like to see: a token bucket that stays correct when everybody asks at the same moment.
  1. Set a timer to 25 minutes, and design the limiter aloud, with all pages closed. Plan 5 minutes for questions and numbers, 3 for the API and rules, 7 for the drawing, and 10 for the two deep dives.
  2. Give yourself one point each: where the check happens; how rules reach the gateways; the algorithm with its burst; the atomic step; how keys are split; whose clock counts; several regions; what happens if Redis fails; hot keys; the 429 answer with its headers.
  3. Write a class `Bucket(capacity, rate)` in Python. `take()` does four things: read the time, add the new tokens (never more than the capacity), check, and subtract one. It returns the answer and the seconds until the next try. Use `time.monotonic()`, a clock that never goes backwards.
  4. Put a `threading.Lock` around all four steps. The lock plays the role of the Lua script.
  5. Test it with capacity 50 and rate 10. Start 1,000 threads that call `take()` once each, and measure the seconds from the first start to the last end. Then run it again, and let each thread first wait a random time from 0 to 3 seconds.
  6. Now make a copy without the lock, with `time.sleep(0.01)` between reading and writing. It stands for the way over the network. Run the first test again.
  7. If you have Redis running, write the same four steps as a Lua script, with the commands `TIME`, `HMGET`, `HSET` and `PEXPIRE`, and call it with `EVAL`. This step is optional.
  Done: a score out of 10 for the design. With the lock, about 50 of the 1,000 calls pass when they come at once, and about 80 when they are spread over 3 seconds. It is never more than 50 + 10 × the measured seconds. Without the lock, several hundred pass, often all 1,000.

### Prove
- Q: How do limits work across three regions?
  A: One counter for the whole world would add 100 ms or more to requests from far away. So I give each region its own share of the limit, based on recent traffic, and compare in the background. For a moment a user can get a little more than the total. If the limit is about money, I give each customer a home region that decides, or I calculate the exact use afterwards.
- Q: Why Lua rather than MULTI/EXEC?
  A: `MULTI` collects commands and runs them together at `EXEC`. But I can't look at a result in between, and I must know the tokens before I can decide. I would need `WATCH`, which cancels everything if somebody else changed the key, and then try again. With many requests for one key, that happens all the time. A Lua script reads, decides and writes in one step and one round trip.
- Q: A legitimate customer reports random 429 errors. How do you investigate?
  A: I look in the logs for the rule and the key that refused them. The usual reasons are: a whole office shares one IP address, their program repeats failed requests too fast, they send short bursts that are bigger than the bucket, or local limits are uneven between gateways. I put their requests and the state of the bucket on one timeline. Only then do I change the limit.

### Read
- [Scaling your API with rate limiters (Stripe)](https://stripe.com/blog/rate-limiters) — four kinds of limiters that a payment company really uses
- [Build 5 Rate Limiters with Redis](https://redis.io/tutorials/howtos/ratelimiting/) — "Why Lua scripts?" and "4. Token bucket" help with the optional step
- [Global rate limiting (Envoy docs)](https://www.envoyproxy.io/docs/envoy/latest/intro/arch_overview/other_features/global_rate_limiting) — how a well-known gateway combines local and global limits

## Day 33: Case Study - Design a Unique ID Generator
Goal: Generate unique, roughly time-ordered IDs at high rate without a central bottleneck, and handle clocks that go backwards.
Time: 80 minutes

### Learn
- **Requirements and numbers** — Every order, message and photo needs an ID that nothing else has. One database can simply count 1, 2, 3. But with 500 servers, who does the counting? That is the whole question today.
  - Ask: must the IDs sort by time? How many bits may they have? May people guess the next one? Are gaps allowed?
  - Agree on: 1 million IDs per second from 500 servers, roughly in order of time, and 64 bits. That is 2,000 per second for each server
  - Why 64 bits matter: 86.4 billion IDs a day need 691 GB with 8 bytes each. With 128 bits it is double, and again in every index and foreign key
  - "Without gaps" is a trap. It needs one counter that everybody waits for. Only a few things such as invoice numbers need it, so give them their own slow way
  Learn: [Snowflake (Twitter, on GitHub)](https://github.com/twitter-archive/snowflake/tree/snowflake-2010) — "Requirements". The original list from Twitter is short and reads like the start of an interview
  Done: you can ask the four questions from memory, and calculate the 2,000 per server.
- **Options compared** — Start with the simplest design, one counter in one database. It breaks twice: a million writes per second are too many, and if it is down, nobody gets an ID. Then compare the ways out.
  Word: UUIDv4 — a UUID of 122 random bits. Version 7, UUIDv7, starts with the time in milliseconds instead
  - Blocks of numbers: each server fetches 10,000 at once from a central counter, as on day 14. Fast and short, but the order between servers is lost
  - UUIDv4: no server has to ask anybody. But new rows land all over the B-tree, and that slows down writing
  - UUIDv7: also without asking, and new rows land at the end. The price is 128 bits
  - Snowflake, invented at Twitter: 64 bits and sorted by time. The price: every server needs its own number
  - Say: "If 128 bits are fine, I take UUIDv7 and build nothing. If it must be 64, I take Snowflake"
  Learn: [Generating Unique IDs in a Distributed System (CalliCoder)](https://www.callicoder.com/distributed-unique-id-sequence-number-generator/) — "What the requirement actually is" and "The options, and what each costs"
  Done: you can name one advantage and one price for each of the five ways, counter included.
- **Snowflake layout and flow** — An ID is built from three small numbers: when, where and how many. Put the time in front, and sorting by ID means sorting by time.
  Word: epoch — the moment from which a clock counts, here a date that you choose, such as 1 January 2026
  - 1 bit stays 0, so that the number is never negative
  - 41 bits for the milliseconds since your epoch. That lasts almost 70 years
  - 10 bits for the machine: numbers 0 to 1,023
  - 12 bits for a counter inside the millisecond: 0 to 4,095. So one machine can make about 4 million per second
  - It all happens in memory, without the network. If the counter is full, wait for the next millisecond
  - In JSON, send these IDs as text. JavaScript rounds whole numbers above 2⁵³, and two IDs could look the same
  Learn: [Generating Unique IDs in a Distributed System (CalliCoder)](https://www.callicoder.com/distributed-unique-id-sequence-number-generator/) — "Sixty-four bits, spent" and "An implementation". The code is Java, but you can read it like Python
  Done: you can draw the 64 bits with their four parts, and say what changes if you need 4,096 machines (12 bits for the machine, so only 10 for the counter).
- **Deep dive: assigning machine IDs** — The scheme has one weak point: two machines with the same number make the same IDs. So who gives out the 1,024 numbers?
  Word: lease — a right that ends by itself after a fixed time, unless you renew it
  - Not by hand, and not by a hash of the server's name. With only 40 machines, the chance that two share one of 1,024 numbers is already 54%
  - Better: a small, reliable store such as etcd or ZooKeeper lends each new server a free number, for example for 60 seconds. The server renews it every 20
  - If it can't renew in time, it must stop making IDs, because somebody else may get the number
  - The trap: a server freezes for two minutes, wakes up, and doesn't know that its lease is over. So look at the lease time before every batch of IDs
  - Don't give a returned number to the next server at once. Wait a little, so that the clocks can't overlap
  Learn: [Generating Unique IDs in a Distributed System (CalliCoder)](https://www.callicoder.com/distributed-unique-id-sequence-number-generator/) — "Assigning node ids is the hard part"
  Done: you can tell the story of the frozen server, and say which check prevents the duplicates.
- **Deep dive: clocks** — A computer's clock is never exact. So it asks time servers on the internet and corrects itself. Sometimes that moves it backwards, and the same milliseconds come a second time.
  Word: NTP — "Network Time Protocol", the usual way for computers to correct their clocks
  - Remember the last time that you used. If the clock shows less, don't make an ID
  - A few milliseconds back: wait until the clock has caught up. Nobody notices
  - More than that: refuse, raise an alarm, and let other servers do the work. No ID is better than a duplicate
  - After a restart, the last time is forgotten. So save it now and then, or wait a few seconds before the first ID
  - Between servers, the order is only as good as their clocks. If one is 5 ms ahead, its IDs look 5 ms newer
  Learn: [Generating Unique IDs in a Distributed System (CalliCoder)](https://www.callicoder.com/distributed-unique-id-sequence-number-generator/) — "The clock" and "What an id gives away". It prefers to refuse at once, even for a few milliseconds
  Done: you can say what your generator does if the clock jumps back by 3 ms, by 10 seconds, and during a restart.

### Build
- **Thread-safe Snowflake** — Give yourself 30 minutes for the code. Interviewers like this exercise, because it is short and has three traps: threads, a full counter, and a clock that goes back.
  1. Start with this. `<<` moves the bits of a number to the left and so makes room for the next part. `now` is a function, so that a test can bring its own clock.

  ```
  import threading, time

  EPOCH = 1_767_225_600_000      # 1 January 2026 in milliseconds (UTC)

  class Snowflake:
      def __init__(self, machine, now=lambda: time.time_ns() // 1_000_000):
          self.machine, self.now = machine, now
          self.last, self.seq = -1, 0
          self.lock = threading.Lock()

      def build(self, t):
          return (t - EPOCH) << 22 | self.machine << 12 | self.seq

  def decode(i):                 # time, machine, counter
      return (i >> 22) + EPOCH, (i >> 12) & 1023, i & 4095
  ```

  2. Write `next_id()`, all of it inside `with self.lock`. First read the time. In the same millisecond as before, add 1 to `seq`. In a new one, set it to 0.
  3. If `seq` would reach 4,096, set it to 0 and ask for the time again and again until the next millisecond has come.
  4. If the time is smaller than `last`: up to 10 ms, ask again until it has caught up. Above that, raise an error.
  5. Test with threads: 8 threads make 125,000 IDs each with the same generator. Put them into a `set` and count. Check also that the IDs of each thread always grow.
  6. Write a fake clock for the other tests: an object with a time `t`, which moves on by 1 ms after every `n` calls. Set it back by 5 ms, then by 10 seconds. With n = 5,000, ask for 4,097 IDs and decode the last two.
  7. Draw on paper how a server gets its machine number: start, lease, renewing, a freeze of two minutes, and the end.
  Done: the set contains exactly 1,000,000 IDs, after a few seconds. After a step back of 5 ms, the next ID comes late but is larger than the one before. After 10 seconds back, you get an error. ID number 4,096 has the counter 4,095, and the next one has the counter 0 and a time that is 1 ms later.

### Prove
- Q: Can you use these IDs to order chat messages?
  A: Only roughly. IDs from one server always grow. But two servers have slightly different clocks, so two messages sent within a few milliseconds can change places. If the order matters, the one shard that stores this chat gives each message a running number. The Snowflake ID then only makes the message unique.
- Q: Why not simply use UUIDv7?
  A: Often that is the best answer: no machine numbers, an official standard, and sorted by time. There are three reasons against it. It has 128 bits, which cost space in every index and foreign key. Some old systems only accept numbers of 64 bits. And everybody can read from it when it was made, which is also true for Snowflake.
- Q: Are Snowflake IDs safe in public URLs?
  A: They are not secret. Everybody can read the time of creation, estimate how many objects you make, and try neighbouring numbers. So the server must check for every request whether this user may see this object. If guessing is a problem, I show a second, random ID in the URL and keep the Snowflake ID inside.

### Read
- [RFC 9562: Universally Unique IDentifiers](https://www.rfc-editor.org/rfc/rfc9562.html) — the standard. Read only "5.7. UUID Version 7", with its picture of the bits
- [Discord API Reference](https://docs.discord.com/developers/reference) — "Snowflakes" shows the layout that a big public service uses, and "ID Serialization" why they send IDs as text
- [How and why the leap second affected Cloudflare DNS](https://blog.cloudflare.com/how-and-why-the-leap-second-affected-cloudflare-dns/) — a real failure, because a program believed that time never goes backwards

## Day 34: Review and Mock Interview 1
Goal: Recall the data phase without notes, then pass a full timed mock on a storage-heavy problem.
Time: 90 minutes

### Learn
- **Rebuild the decision map** — Today there is nothing new. First you draw one page that connects each need with the right tool, without looking. That takes 12 minutes. Searching your memory is hard work, and that is why it helps.
  - Close all pages, and set a timer to 8 minutes. For each need, write the tool, the reason and its main weakness
  - The needs: one row by its key. The newest 20 of something. A huge stream of writes. Words in a text. What is near me? Reports over millions of rows. Counting different visitors. A rule that may never break
  - An example: "Words in a text: an inverted index, because it leads from a word to its documents. Weakness: a second copy, which is about a second late"
  - Then compare for 4 minutes with days 14 to 30. One point each for tool, reason and weakness, so 24 in all
  Learn: [Retrieval practice (The Learning Scientists)](https://www.learningscientists.org/blog/2016/6/23-1) — one short page on why remembering teaches more than reading again
  Done: you have a page with 8 rows and a score. 16 or more is good. Every empty field is on a list.
- **Explain ten trade-offs aloud** — In an interview you must talk while you think. So now you explain ten pairs, each in two minutes, and record yourself with your phone. That is 20 minutes.
  - Use one sentence as a frame: "X gives me A but costs me B, so I choose it when C"
  - Pairs 1 to 5: B-tree or LSM tree (day 15). Delete or update the cache after a write (8). Synchronous or asynchronous copies (21). Split by range or by hash (23). Local or global index (23)
  - Pairs 6 to 10: optimistic or pessimistic locking (18). Quorums of 1 or 2 out of 3 (22). Normalised or denormalised (19). Last-write-wins or version vectors (22). Exact or approximate counting (28)
  - One point if A, B and C were all there. No point if you only said "faster" or "scales better" without saying why
  Learn: [Feynman Technique (Farnam Street)](https://fs.blog/feynman-technique/) — "Step 2" and "Step 3": explain it so simply that a child understands, and find the gaps that way
  Done: you have ten recordings and a score out of 10. 7 or more is good.
- **Repair the three weakest topics** — You now have two lists of gaps. Nobody can repeat 16 days in one evening, and you don't have to. Take the three topics with the fewest points, and give each of them 3 minutes.
  - Read only the "Prove" answers of that day, once. Then close the page
  - Write one of the answers again in your own words, with a small example and a number
  - If you don't know what the day's program would print, run it again tomorrow and guess the result first
  - Don't read whole days again. A text that you know feels easy, but that doesn't mean that you can explain it
  Learn: [System Design Key Technologies (Hello Interview)](https://www.hellointerview.com/learn/system-design/in-a-hurry/key-technologies) — only the parts on your weak topics, for example "Relational Databases", "NoSQL Databases" or "Distributed Cache"
  Done: you have three new answers on paper, and can say each of them aloud without looking.

### Build
- **Mock 1: photo comments at scale** — A mock is a practice interview under real conditions. This one is about storing data, so you can use nearly everything since day 15. Do it alone, or with a friend who plays the interviewer.
  1. Prepare for 2 minutes: paper, a timer of 45 minutes, and your phone to record. Your card from day 13 may lie beside you. Everything else is closed.
  2. Read the task aloud: "Design the comments of a photo app with 100 million users a day. People can add and delete comments, and see a list with the newest first and the number of comments. One post can get 5,000 comments per second."
  3. Keep to the time. Minutes 0 to 8: questions and numbers. 8 to 15: entities and API. 15 to 28: the simple design. 28 to 42: two deep dives. 42 to 45: what can fail, and what you would watch. Never stop talking for more than half a minute.
  4. Stop at 45 minutes, even if you aren't finished. Then give yourself 0, 1 or 2 points for each of these ten: scope, numbers, API with a cursor, tables and shard key, cache, hot post, failures, trade-offs, time, and clear speaking. 0 means it is missing. 1 means you mentioned it. 2 means you gave a number or a reason, and the price.
  5. Compare with this sketch of the numbers. If each user opens 10 comment lists a day, that is 1 billion, or about 12,000 per second and 35,000 at a peak of three times that. If one user in five writes one comment, that is 230 per second. At 500 bytes each, you store 10 GB a day.
  6. Compare with this sketch of the design. Comments are sharded by `post_id` and sorted by a Snowflake ID, so the newest come first without an extra index. The first page of each list is in the cache. A hot post is spread over 10 buckets with 500 writes per second each, and a read merges them. The number of comments is counted in the background.
  7. Listen to the recording tomorrow, and write down your two lowest areas.
  Done: you have a recording of 45 minutes, a score out of 20, and two areas to work on. 14 or more is the target. With less, repeat the same task in a week, before you try a new one.

### Prove
- Q: Which shard key would you choose for comments, and what is its weakness?
  A: The `post_id`. All comments of one post then lie together, sorted by time, and one shard can answer the whole list. The weakness is a post that goes viral: all its writes hit one shard. So I watch for such posts and split only those into numbered buckets, for example 10. Reading them means merging 10 lists. Normal posts stay simple.
- Q: Is the comment count allowed to be wrong?
  A: For a short time, yes. The comments themselves are the truth. The count is only a copy that is updated in the background, many changes at once, so that a viral post doesn't create a hot row. Every event has an ID, so nothing is counted twice, and a job recalculates the numbers now and then. For big numbers the app shows "12K" anyway.
- Q: How do users see their own comment immediately if reads use replicas?
  A: The app puts the new comment on the screen itself, as soon as the server has answered. For the next reads, I send this user to the leader for a few seconds, or I send the log position along, and only a replica that has reached it may answer. All other users keep reading from replicas. It would be wrong to send everybody to the leader because of one person.

### Read
- [FB Live Comments (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/fb-live-comments) — a similar task with a solution. Read it only after your mock
- [Consistency (Jepsen)](https://jepsen.io/consistency) — a map of all the consistency words, from weak to strong. Click on a word to read what it promises

