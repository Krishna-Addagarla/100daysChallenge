# Phase: Foundations
Outcome: You can trace a request end to end, size a system on paper, choose protocols, caches and limits with reasons, and run a structured 45-minute design interview.

## Day 1: Life of a Request, End to End
Goal: Narrate every step between typing a URL and seeing the page, and say which step dominates the latency.
Time: 70 minutes

### Learn
- **DNS resolution chain** — Trace browser cache, OS cache, recursive resolver, root, TLD, then authoritative server. Compare A, AAAA and CNAME records. TTL is the trade-off: a low TTL lets you fail over quickly but sends more queries; a high TTL leaves clients on a dead IP. Mistake: assuming every resolver honours your TTL.
- **TCP handshake and slow start** — SYN, SYN-ACK, ACK costs one round trip before any data moves. Then the congestion window starts small (commonly 10 segments, about 14 KB) and grows each round trip, so the first bytes of a new connection are slow even on fast links. This is why connection reuse matters so much.
- **TLS 1.3 handshake** — One round trip to agree keys and verify the certificate, versus two in TLS 1.2. Session resumption can send data with zero round trips, but that 0-RTT data can be replayed by an attacker, so only use it for safe, repeatable requests such as GET.
- **Inside the data centre** — Follow the request through CDN edge, load balancer, reverse proxy, app server, cache and database, then back. At each hop ask: is TLS terminated here, is the connection reused, what happens on timeout? Each hop adds a queue and a failure mode, not only latency.
- **Latency budget by round trips** — For a user 100 ms away (round trip), a cold HTTPS request spends one round trip each on TCP, TLS 1.3 and the HTTP exchange: about 300 ms plus DNS before server time counts. In interviews, count round trips first; physical distance usually beats code optimisation.

### Build
- **Measure your own request** — Run curl with -w printing time_namelookup, time_connect, time_appconnect, time_starttransfer and time_total against one nearby site and one distant site, twice each. Deliver a table splitting DNS, TCP, TLS, server and download time, plus one sentence naming the largest cost for each site and why.

### Prove
- Q: Your API responds in 20 ms on the server, but users in another continent see 400 ms. Where does the time go?
  A: Mostly round trips. A cold connection needs TCP, TLS and the request itself, each costing one full round trip, plus DNS. Fix it by terminating connections at a nearby edge, keeping connections warm to the origin, and caching or replicating data closer.
- Q: Why can a DNS change take longer than its TTL to reach everyone?
  A: Some resolvers enforce their own minimum TTL, and browsers, operating systems and language runtimes cache separately. Long-lived connections also never look up DNS again. So lower the TTL well before a migration and keep the old address serving during the change.
- Q: Why does HTTP keep-alive improve throughput as well as latency?
  A: Reuse skips the TCP and TLS handshakes, and it keeps a congestion window that has already grown. A fresh connection starts sending small bursts and needs several round trips to reach full speed, so many short connections waste bandwidth and CPU.

### Read
- [High Performance Browser Networking: Building Blocks of TCP](https://hpbn.co/building-blocks-of-tcp/) — Free book chapter on handshakes and slow start
- [Cloudflare Learning: What is DNS?](https://www.cloudflare.com/learning/dns/what-is-dns/) — Clear walk through the lookup chain
- [What happens when...](https://github.com/alex/what-happens-when) — Extremely detailed answer to the classic interview question

## Day 2: Estimation and the Numbers You Must Know
Goal: Turn vague scale into QPS, storage, bandwidth and server counts in under five minutes, and use the result to make a design choice.
Time: 65 minutes

### Learn
- **Latency ladder** — Memorise orders of magnitude, not exact values: main memory about 100 ns, SSD random read about 100 µs, same-data-centre round trip about 0.5 ms, disk seek about 10 ms, cross-continent round trip about 150 ms. The useful insight is the ratio: one ocean crossing costs as much as over a million memory reads.
- **QPS from daily users** — A day has 86,400 seconds; round to 100,000. QPS = daily users x actions per user / 100,000. Then multiply by an assumed peak factor of 2 to 5 and split reads from writes. Example: 100M users x 10 reads = 10,000 average QPS, perhaps 30,000 at peak.
- **Storage and bandwidth** — Estimate bytes per record including metadata, times records per day, times retention, times replication factor (often 3). Add index overhead. Bandwidth = QPS x response size; remember network links are quoted in bits, so multiply bytes by 8. Always keep units on the page.
- **Capacity per machine** — Use stated assumptions, for example a simple app server handling around 1,000 requests per second and a single relational primary a few thousand writes per second. Real values depend on the workload, so say "I would load test this". The number only decides whether you need one machine, ten or a thousand.
- **Estimate only what changes the design** — The common failure is ten minutes of arithmetic that leads nowhere. After every result, say the consequence: "2 TB fits on one node, so no sharding yet" or "30k reads per second against 100 writes, so cache and replicas first". If it cannot change a decision, skip it.

### Build
- **Size a photo-sharing app** — Assume 50M daily users, 0.2 uploads and 40 photo views per user per day, 1.5 MB per photo, 5-year retention, 3 copies. On one page calculate average and peak read and write QPS, total storage and peak egress in Gbps. Finish with three design decisions, each tied to one number.

### Prove
- Q: A service gets 500 million requests a day. What peak should you design for?
  A: Average is about 500M / 100k, so 5,000 per second (5,800 with exact seconds). Assuming a peak factor of 3, plan for about 15,000 to 18,000, plus headroom so losing one availability zone does not overload the rest.
- Q: Does a dataset of 1 billion rows at 1 KB each need sharding?
  A: Not because of size alone. That is about 1 TB, or a few terabytes with indexes and copies, which one large database server can hold. Sharding would be driven by write throughput, working set exceeding memory, or operational limits such as backup and rebuild time.
- Q: Why do interviewers want estimates if the numbers are rough?
  A: They show whether you can find the dominant constraint. Being wrong by two times rarely changes a design, but being wrong by a thousand does. A good estimate identifies whether reads, writes, storage or bandwidth is the hard part and directs the deep dive.

### Read
- [Latency numbers every programmer should know](https://gist.github.com/jboner/2841832) — The classic table
- [Google SRE Workbook: Non-Abstract Large System Design](https://sre.google/workbook/non-abstract-design/) — A full worked example of estimation driving design

## Day 3: HTTP Versions and Real-Time Channels
Goal: Pick between polling, SSE and WebSocket, and between HTTP versions, by naming what each does to connections and failures.
Time: 65 minutes

### Learn
- **HTTP/1.1 and head-of-line blocking** — One connection handles one outstanding request at a time in practice, so browsers open around six per host. A slow response blocks everything behind it on that connection. Old workarounds such as domain sharding and bundling exist only because of this limit; know why they stopped helping.
- **HTTP/2 multiplexing** — Many streams share one TCP connection as interleaved binary frames, with compressed headers. It removes blocking at the HTTP layer but not at TCP: one lost packet stalls every stream until it is resent. It also breaks simple L4 balancing, since one long connection carries thousands of requests.
- **HTTP/3 over QUIC** — QUIC runs over UDP, gives each stream independent loss recovery, merges transport and TLS setup into one round trip, and survives a phone moving from Wi-Fi to mobile using connection IDs. Costs: more CPU per byte and networks that block UDP, so always keep an HTTP/2 fallback.
- **Polling, long polling and SSE** — Short polling wastes requests when nothing changes. Long polling holds the request until data arrives, then reconnects. Server-Sent Events keep one HTTP response open and push text one way, with automatic reconnect and Last-Event-ID to resume. SSE suits notifications, live scores and LLM token streaming. Serve it over HTTP/2: on HTTP/1.1 browsers allow only six connections per domain across all tabs.
- **WebSocket trade-offs** — A two-way channel after an HTTP upgrade, right for chat, games and collaborative editing. The price is state: servers hold connections, deploys disconnect everyone, and you must build heartbeats, reconnect with jitter, resume and routing to the correct server. Mistake: choosing it when data only flows server to client.

### Build
- **Compare push methods in Python** — With FastAPI, write one SSE endpoint sending a counter every second with an id field, and one short-poll endpoint. Kill the server mid-stream and restart it; make the client resume from Last-Event-ID without missing numbers. Record requests per minute for both and note which you would choose for order-status updates.

### Prove
- Q: Would you use WebSocket for a stock price ticker that users only watch?
  A: Prefer SSE. Data flows one way, SSE runs over ordinary HTTP, reconnects automatically and resumes by event ID. Choose WebSocket if clients also send frequent messages, need binary data, or subscriptions change so often that separate HTTP calls become awkward.
- Q: You have 1 million open WebSocket connections and must deploy. What goes wrong?
  A: Restarting servers disconnects users who all reconnect together, overloading login and state loading. Drain servers gradually, tell clients to reconnect after a random delay, cap connection acceptance rate, and let clients resume from a last-seen message ID.
- Q: Why can HTTP/2 perform worse than HTTP/1.1 on a lossy mobile network?
  A: All streams share one TCP connection, so a single lost packet stalls them all while TCP waits for retransmission. HTTP/1.1 spreads requests over several connections, so one loss affects only one. HTTP/3 fixes this with independent streams over QUIC.

### Read
- [High Performance Browser Networking: HTTP/2](https://hpbn.co/http2/) — Frames, streams and flow control
- [MDN: Using server-sent events](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events) — Message format and reconnect rules
- [Cloudflare Learning: What is HTTP/3?](https://www.cloudflare.com/learning/performance/what-is-http3/) — Short explanation of QUIC

## Day 4: API Design That Survives Production
Goal: Design an API that clients can retry, paginate and upgrade safely, and justify REST, gRPC or GraphQL.
Time: 75 minutes

### Learn
- **REST, gRPC and GraphQL** — REST: cacheable, universal, easy to debug; good for public APIs. gRPC: binary Protobuf over HTTP/2 with generated clients and streaming; good between services, awkward in browsers. GraphQL: client selects fields, which helps varied screens, but brings N+1 queries, harder caching and the need for query cost limits.
- **Idempotency keys** — Idempotent means repeating has the same effect as doing it once. GET, PUT and DELETE are by definition; POST is not (nor is PATCH guaranteed to be), so the client sends a unique key; the server stores key, request hash and response, using a unique constraint to stop two concurrent copies. Return the saved response on retry. Reject the same key with a different body.
- **Offset versus cursor pagination** — OFFSET 100000 makes the database read and throw away 100,000 rows, and new inserts cause duplicates or gaps. A cursor encodes the last sort key plus a unique tiebreaker: WHERE (created_at, id) < (x, y). It is stable and fast, but you cannot jump to page 57.
- **Versioning and compatible change** — Adding optional fields is safe; renaming, removing, or tightening validation breaks clients. Mobile apps you cannot force to update may call old versions for years. Prefer additive changes, tolerant readers, and a published deprecation date over many live versions. In Protobuf never reuse a field number.
- **Errors, status codes and async work** — Clients must know whether to retry: 400 and 422 never, 409 after re-reading, 429 and 503 after Retry-After, 500 only if idempotent. For slow work return 202 with a job URL to poll or a webhook, rather than holding a connection for a minute.

### Build
- **Payment API contract** — Write an OpenAPI-style spec for creating a payment, fetching it, and listing payments. Include an idempotency header, cursor pagination, an error body with a machine-readable code, and a retry rule per status. Then implement only the create endpoint with SQLite and prove that 20 parallel calls with one key create exactly one row.

### Prove
- Q: The client times out creating an order and retries. How do you avoid two orders?
  A: The client sends an idempotency key generated once per user action. The server inserts that key under a unique constraint in the same transaction as the order. A retry finds the key and returns the stored result; a concurrent duplicate waits or gets a conflict.
- Q: Why is a cursor on created_at alone incorrect?
  A: Several rows can share a timestamp, so rows at the page boundary may be skipped or repeated. Add a unique tiebreaker such as id, order by both columns, compare them as a pair, and back the query with a composite index on the same columns.
- Q: When would you refuse GraphQL for a public API?
  A: When you need simple HTTP caching, predictable cost per request and easy rate limiting. One GraphQL query can trigger expensive nested work, so you must add depth and cost limits, batching and persisted queries. For a small stable set of resources, REST is cheaper to operate.

### Read
- [Google API Improvement Proposals](https://google.aip.dev/general) — Real design rules on pagination, errors and compatibility
- [Stripe: Designing robust and predictable APIs with idempotency](https://stripe.com/blog/idempotency) — Why retries need keys
- [Use The Index, Luke: No Offset](https://use-the-index-luke.com/no-offset) — Why offset pagination is slow

## Day 5: Processes, Threads, Event Loops and Pools
Goal: Choose a concurrency model for a workload and size its connection pool, explaining what happens when it runs out.
Time: 70 minutes

### Learn
- **Process, thread and coroutine costs** — Processes have separate memory, so they isolate crashes but cost more. Threads share memory, reserve stack space and need locks. Coroutines are cheap tasks that pause at await, so one thread holds thousands. In Python the traditional build has a global lock (GIL), so threads help waiting, not CPU work.
- **Event loop and epoll** — Instead of one thread per connection, the kernel (epoll on Linux) tells one thread which sockets are ready. Ideal for many mostly idle connections. It breaks when any handler runs CPU work or a blocking call: every other request on that loop freezes. Send such work to a pool.
- **Races, locks and deadlocks** — Read-modify-write on shared data without protection loses updates. A mutex fixes this but creates contention, and taking two locks in different orders can deadlock. Prefer not sharing state, atomic database operations, or a consistent lock order. An in-process lock does nothing across two servers.
- **Connection pool sizing** — Opening a database connection costs round trips, authentication and, in PostgreSQL, a whole server process. Reuse through a pool. Connections needed roughly equal throughput x time held: 200 requests per second x 20 ms = 4 busy on average, so add headroom. Bigger is often slower, as the database context-switches and contends.
- **Pool exhaustion** — If a downstream call slows from 20 ms to 2 s, each request holds its connection 100 times longer, the pool empties and even healthy endpoints wait. Never hold a transaction open across an external HTTP call; set a short pool-acquire timeout so requests fail quickly instead of piling up.

### Build
- **Block an event loop on purpose** — In FastAPI write three endpoints: async with asyncio.sleep(1), async with time.sleep(1), and plain def with time.sleep(1). Send 50 concurrent requests to each with httpx, setting timeout=None because the default 5 seconds is too short here, and record total time. Deliver the table and explain each result in one sentence, including the thread pool limit affecting the third.

### Prove
- Q: An async Python service has 5% CPU but very high latency. What do you suspect?
  A: A blocking call inside the event loop, such as a synchronous HTTP or database client, or waiting on an exhausted connection pool. Both leave CPU idle while requests queue. Check event loop lag and pool wait time, then use an async client or a thread pool.
- Q: Why not raise the database pool to 1,000 connections per server?
  A: The database has limited CPU cores and I/O. Extra active connections add memory use, context switching and lock contention without more throughput. Multiply by the number of app servers too. Keep pools small, queue in the application, and use a pooler such as PgBouncer.
- Q: How would you serve both CPU-heavy image resizing and normal API traffic?
  A: Separate them. The API accepts the job, stores it in a queue and returns quickly. Worker processes sized to CPU cores do the resizing and scale independently. This stops heavy work blocking the event loop and prevents a traffic spike in images from harming the API.

### Read
- [The C10K problem](http://www.kegel.com/c10k.html) — Historic paper on handling many connections
- [HikariCP: About Pool Sizing](https://github.com/brettwooldridge/HikariCP/wiki/About-Pool-Sizing) — Why small pools win
- [FastAPI: Concurrency and async / await](https://fastapi.tiangolo.com/async/) — When def and async def differ

## Day 6: Load Balancing, Local and Global
Goal: Place load balancers at each layer, choose an algorithm, and explain how traffic moves when a server or region dies.
Time: 65 minutes

### Learn
- **L4 versus L7** — An L4 balancer forwards by IP and port without reading content: very fast, any protocol. An L7 balancer understands HTTP: routes by path or header, terminates TLS, retries, and balances individual requests. L7 costs more CPU. Use L7 for HTTP/2 and gRPC, because L4 pins a whole long connection to one server.
- **Balancing algorithms** — Round robin assumes equal requests and servers. Least connections adapts when request times vary. Power of two choices picks two random servers and sends to the less loaded one: close to best results without global knowledge. Hashing by key gives cache affinity but can create hot servers. A new empty server can be flooded under least connections, so use slow start.
- **Health checks done right** — Liveness asks "should this process restart?"; readiness asks "should it get traffic?". If readiness checks a shared database, a brief database fault marks every server unhealthy and turns a partial problem into a full outage. Require several failures before removal, and fail open when most servers look unhealthy.
- **Balancer redundancy and draining** — The balancer itself must not be a single point of failure: run active-passive with a floating IP, or several active nodes behind DNS or ECMP (routers spreading flows over equal paths). On deploy, stop new requests, let running ones finish within a deadline, then stop the server.
- **Global traffic steering** — GeoDNS returns a nearby region's IP but fails over slowly due to caching. Anycast announces one IP from many places so network routing finds a near one, with faster failover. Either way, the surviving region needs spare capacity: with two regions, each must run below 50% load.

### Build
- **Simulate balancing algorithms** — In Python simulate 10 servers at about 80% load and 100,000 requests where 5% take 20 times longer (average 1.95 time units, so about 4.1 arrivals per unit). Compare random, round robin, least connections and power of two choices, reporting maximum queue length and p99 wait (the wait that 99% of requests stay under). Deliver a table and two sentences on why two random choices comes close to least connections.

### Prove
- Q: Your gRPC service has 10 pods, but one is at 90% CPU and the rest are idle. Why?
  A: gRPC keeps one long HTTP/2 connection and sends all calls through it. An L4 balancer chose a pod once at connect time. Use an L7 proxy, client-side balancing across endpoints, or limit connection age so clients reconnect and spread.
- Q: Are sticky sessions a good way to keep login state?
  A: Usually not. They tie users to one server, so a crash or deploy loses sessions and load becomes uneven. Keep servers stateless with sessions in Redis or signed tokens. Stickiness is acceptable as an optimisation, such as local cache warmth, where losing it is harmless.
- Q: What if all servers fail their health check at once?
  A: More likely the check or a shared dependency broke than every server. Removing all of them guarantees an outage, so many balancers fail open and send traffic to all. Keep readiness checks about the instance itself and alert separately on dependencies.

### Read
- [Google SRE Book: Load Balancing at the Frontend](https://sre.google/sre-book/load-balancing-frontend/) — DNS and virtual IP balancing
- [Google SRE Book: Load Balancing in the Datacenter](https://sre.google/sre-book/load-balancing-datacenter/) — Subsetting and policies
- [AWS Builders' Library: Implementing health checks](https://aws.amazon.com/builders-library/implementing-health-checks/) — Fail-open and dependency checks

## Day 7: Caching 1 - Patterns, Eviction and TTL
Goal: Decide what to cache, where, with which write pattern and expiry, and calculate the effect on the database.
Time: 65 minutes

### Learn
- **Where caches sit** — Browser, CDN, in-process memory, shared Redis, and the database's own buffer pool. Closer is faster but harder to invalidate and duplicated more. In-process cache takes nanoseconds but each server may hold a different version; Redis costs about a millisecond but is shared. Combining both is common for very hot data.
- **Cache-aside versus read-through** — Cache-aside: app checks cache, on miss reads the database, then stores it. Simple, and the app survives a cache failure, though slower. Read-through hides loading behind the cache. With cache-aside, on write update the database then delete the key; updating the key instead lets two writers leave an old value.
- **Write-through and write-back** — Write-through updates cache and database together: reads are fresh, writes are slower. Write-back acknowledges after the cache and flushes later: fast and absorbs bursts such as view counters, but a crash loses unflushed writes. Say that data-loss window out loud; never use it for money.
- **Eviction: LRU, LFU and friends** — When memory is full, LRU drops the least recently used, but one large scan can push out everything useful. LFU keeps frequently used items yet can hold stale favourites, so it needs ageing. Redis uses sampling to approximate both. TTL is expiry for freshness; eviction is for space. They are different things.
- **Hit ratio arithmetic** — Database load = traffic x miss rate. Going from 90% to 99% hits cuts database reads ten times, not by 9%. The reverse is the danger: at 99% hits, losing the cache multiplies database load by 100. Always say what happens on a cold cache.

### Build
- **Implement and measure LRU and LFU** — Write both in Python with O(1) LRU operations (LFU may use a simple heap). Using 10,000 keys, replay 200,000 requests from a Zipf distribution (few items very popular), then a sequential scan of 10,000 new keys, then 5,000 more Zipf requests. Deliver hit ratios before and after the scan for cache sizes of 1%, 5% and 20% of the keys, and explain which policy survived.

### Prove
- Q: After updating the database, should you delete the cache key or set the new value?
  A: Delete is safer. With set, two concurrent writers may update the database in one order and the cache in the other, leaving stale data. Deletion makes the next read reload. A small race remains, so also keep a TTL as a safety limit.
- Q: What data should you not cache?
  A: Data that changes as often as it is read, has a low repeat rate, or must be exactly current, such as an account balance used to approve a payment. Caching adds inconsistency and another failure mode, so it needs a real hit ratio or latency benefit.
- Q: How would you choose a TTL?
  A: Start from the business question: how stale may this be? Prices might allow seconds, profile pictures hours. Then check that database load at the resulting miss rate is acceptable. Add random jitter so keys created together do not expire together.

### Read
- [AWS: Caching best practices](https://aws.amazon.com/caching/best-practices/) — Patterns and TTL advice
- [Redis: Key eviction](https://redis.io/docs/latest/develop/reference/eviction/) — Policies and approximated LRU and LFU
- [AWS Builders' Library: Caching challenges and strategies](https://aws.amazon.com/builders-library/caching-challenges-and-strategies/) — When caches become dangerous

## Day 8: Caching 2 - Stampedes, Hot Keys and Redis Internals
Goal: Keep a cache-heavy system alive through expiry storms, celebrity keys, stale data and a Redis failover.
Time: 75 minutes

### Learn
- **Cache stampede** — A popular key expires and thousands of requests miss together and hit the database. Fixes: request coalescing (one loader, others wait), a short lock or lease in Redis, refreshing slightly early with a random chance, and serving the old value while refreshing. Jitter helps many keys but not one hot key.
- **Hot keys** — One Redis shard owns a key, so a celebrity profile can saturate one node while others idle; adding shards does not help. Put a small in-process cache with a one-second TTL in front, or store copies under key#1 to key#N and read one at random. Writes must then update every copy.
- **Penetration and negative caching** — Requests for IDs that do not exist always miss and always hit the database, sometimes deliberately. Cache "not found" briefly, or check a Bloom filter (small structure that can say "definitely absent"). Keep the negative TTL short, or delete the entry on creation, or new items appear missing.
- **Consistency races** — A reader misses and loads old value v1, a writer commits v2 and deletes the key, then the slow reader stores v1. The cache is stale until TTL. Reduce this with versioned sets, leases that refuse a late set, or driving invalidation from the database change log. TTL limits the damage.
- **Redis internals** — Commands execute on one main thread, so each is atomic, but one KEYS * or huge sorted-set range blocks everyone. Know RDB snapshots versus AOF command log, and that replication is asynchronous: a failover can lose acknowledged writes. Cluster splits keys over 16,384 hash slots; multi-key commands need one slot.

### Build
- **Cause and cure a stampede** — With Python threads and a dict or Redis, simulate a 200 ms database query behind a key with a 1 s TTL and 200 concurrent readers. Count database calls per expiry. Add single-flight locking, then stale-while-revalidate. Deliver call counts and p99 read latency for all three versions.

### Prove
- Q: Redis goes down at peak with a 98% hit ratio. How does the system survive?
  A: Database reads would rise fifty times, so do not simply pass misses through. Limit concurrent database loads, shed or degrade less important features, serve stale in-process copies, and run Redis replicas with failover. Then warm the cache gradually instead of opening all traffic.
- Q: How do you find and fix a hot key?
  A: Notice one shard with high CPU or network while others are normal, then sample commands or use Redis hot-key reporting. Add a short local cache in app servers first. If still hot, spread copies across suffixed keys and read randomly, accepting costlier writes.
- Q: Is a Redis lock enough to prevent double loading?
  A: For a stampede, yes: a duplicate load is only wasted work, so an occasional lock failure is harmless. Use SET with NX and an expiry so a crashed holder does not block others. For correctness, such as money, you need database constraints or fencing (a rising number that lets storage reject an old lock holder).

### Read
- [Scaling Memcache at Facebook](https://www.usenix.org/conference/nsdi13/technical-sessions/presentation/nishtala) — Leases, stampedes and regional consistency
- [Redis persistence](https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/) — RDB and AOF trade-offs
- [Redis cluster specification](https://redis.io/docs/latest/operate/oss_and_stack/reference/cluster-spec/) — Hash slots and failover

## Day 9: CDN, Blob Storage and Presigned Uploads
Goal: Move large files without passing bytes through your app servers, and control how the edge caches them.
Time: 65 minutes

### Learn
- **How a CDN serves a request** — The user reaches a nearby edge; on a hit it responds locally, on a miss it fetches from a mid-tier shield or origin and stores it. Pull CDNs load on demand; push means you upload first. An origin shield merges misses from many edges so a new video does not cause hundreds of origin fetches.
- **Cache keys and headers** — Cache-Control max-age controls browsers, s-maxage shared caches; ETag allows cheap revalidation with 304. The cache key must include everything that changes the response and nothing else: tracking parameters destroy hit ratio, while forgetting a user or language variation can show one person's private page to another.
- **Versioned URLs over purging** — Name files by content hash, for example app.3f9a.js, and cache for a year as immutable; a deploy simply references a new name. Purging is slower, may be limited, and cannot clear browsers. Keep the HTML that points to assets on a very short TTL.
- **Object storage model** — A flat map from key to immutable bytes, very durable and cheap, with higher latency than a disk and no partial update. Amazon S3 gives strong read-after-write consistency. Store files here and only metadata and the key in the database. Mistake: images in database rows, which bloats backups and buffer cache.
- **Presigned and multipart upload** — The API authorises the user and returns a signed URL valid for minutes; the client uploads directly to storage. For large files, split into parts, upload in parallel and retry only failed parts. Never trust the client's "done": confirm by storage event, check size and type, scan, then mark ready.

### Build
- **Design an upload flow** — Draw the sequence for a 5 GB video upload: create record as PENDING, presign parts, upload, complete, storage event, scan, READY. For each arrow write what happens if it fails or runs twice. Acceptance: no orphaned file or database row can remain forever, and no unscanned file is ever public.

### Prove
- Q: How do you deliver private files through a CDN?
  A: Keep the bucket private and allow only the CDN to read it. After checking permission, the app issues a short-lived signed URL or cookie that the edge verifies. The file can still be cached at the edge, while access is controlled per user and expires.
- Q: What if a client gets a presigned URL and never uploads?
  A: The metadata row stays PENDING. Expire the URL in minutes, run a cleanup job that removes old pending rows, and set a storage lifecycle rule that aborts incomplete multipart uploads, because uploaded parts otherwise keep costing money while remaining invisible.
- Q: The CDN hit ratio is only 40% for images. What do you check?
  A: Look at the cache key first: query parameters, cookies or a Vary header may split identical images. Then check short or missing Cache-Control, too many size variants, and a long tail of rarely viewed files. Normalise keys, standardise sizes and add an origin shield.

### Read
- [MDN: HTTP caching](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Caching) — Exact meaning of each header
- [AWS S3: Uploading objects with presigned URLs](https://docs.aws.amazon.com/AmazonS3/latest/userguide/PresignedUrlUploadObject.html) — Official flow and limits
- [Cloudflare Learning: What is a CDN?](https://www.cloudflare.com/learning/cdn/what-is-a-cdn/) — Edge caching basics

## Day 10: Rate Limiting Algorithms
Goal: Implement the main limiting algorithms, and state the burst behaviour and memory cost of each.
Time: 65 minutes

### Learn
- **Fixed window** — Count requests per user per minute with one counter and an expiry. Cheap, but with a limit of 100 a user can send 100 at 11:59:59 and 100 more at 12:00:00: double the limit within two seconds. Acceptable for daily quotas, weak for protecting a fragile service.
- **Sliding window log and counter** — The log stores each request timestamp: exact, but memory grows with the limit. The sliding counter weighs the previous window: current + previous x remaining overlap fraction. It needs two numbers and is a good approximation, assuming requests were spread evenly in the previous window. Often the best default.
- **Token bucket** — Tokens refill at rate r up to capacity b; each request spends one. It permits short bursts of b while holding the long-run average at r. Store only token count and last refill time, calculating the refill on read. Charge more tokens for expensive operations to express cost-based limits.
- **Leaky bucket** — Requests enter a queue that drains at a constant rate, giving smooth output to a downstream that cannot take bursts. The price is waiting time, and old requests can block newer ones. Contrast aloud: token bucket shapes average while allowing bursts; leaky bucket enforces steady output.
- **Limit keys and responses** — Limiting by IP hurts offices and mobile networks sharing one address, and attackers rotate addresses. Combine user, API key, IP and endpoint limits. Return 429 with Retry-After so good clients wait. Decide whether to fail open (allow if the limiter is down) or closed, depending on what is being protected.

### Build
- **Four limiters, one test** — Implement fixed window, sliding log, sliding counter and token bucket in Python with an injectable clock. Test each with a burst across a minute boundary and with steady traffic at the limit. Deliver a table with maximum requests accepted in any 60-second span and bytes stored per user.

### Prove
- Q: A partner needs bursts of 50 requests but at most 10 per second on average. What do you choose?
  A: A token bucket with refill rate 10 per second and capacity 50. A quiet client saves tokens and can burst up to 50, then continues at 10. Fixed windows cannot express both numbers cleanly and allow boundary doubling.
- Q: Why does a naive read-then-write limiter in Redis fail?
  A: Two servers may both read 99, both decide they are allowed, and both write 100, admitting extra requests. Make check and update one atomic step using INCR or a Lua script, which Redis runs without interleaving other commands.
- Q: Rate limiting versus load shedding: what is the difference?
  A: Rate limiting enforces a policy per client regardless of system health, for fairness and abuse control. Load shedding rejects work because the server is overloaded now, whoever sent it, ideally lowest priority first. You need both, since many well-behaved clients can still overload you together.

### Read
- [Stripe: Scaling your API with rate limiters](https://stripe.com/blog/rate-limiters) — Four limiter types used in production
- [Cloudflare: How we built rate limiting](https://blog.cloudflare.com/counting-things-a-lot-of-different-things/) — Sliding window counter at scale

## Day 11: Resilience - Timeouts, Retries and Containing Failure
Goal: Add timeouts, retries, breakers and shedding so that one slow dependency cannot take down the whole system.
Time: 70 minutes

### Learn
- **Timeouts and deadlines** — Without a timeout, one hung dependency holds threads and connections until your service hangs too. Set separate connect and request timeouts from measured p99.9 plus margin. Pass a deadline downstream: if 200 ms of a 1 s budget remain, the next service should stop at 200 ms rather than finish useless work.
- **Retries, backoff and jitter** — Retry only transient errors on idempotent operations. Exponential backoff spreads load over time; full jitter (random between 0 and the current backoff, which doubles each time up to a cap) stops clients retrying in step. Making 3 attempts at each of 4 layers can create 81 calls at the bottom, so retry at one layer and use a budget, for example 10% extra traffic.
- **Circuit breaker** — After an error threshold the breaker opens and calls fail immediately; after a pause, half-open lets a few test calls through. It protects your threads and gives the dependency time to recover. Danger: one shared breaker for a sharded service opens for everyone when only one shard is broken.
- **Bulkheads** — Give each dependency its own small pool or concurrency limit, like watertight sections in a ship. If recommendations hang, only their 20 slots fill, and checkout continues. The cost is some idle capacity. Also separate critical from batch traffic, and consider giving customers different subsets of servers.
- **Load shedding and fallbacks** — An overloaded server that accepts everything finishes nothing in time. Reject early and cheaply with 503, lowest priority first, and drop requests whose deadline has passed. Degrade: cached or default results instead of an error. Beware of fallbacks never exercised in normal operation; they fail when finally needed.

### Build
- **Retry storm simulation** — In Python simulate a server with fixed capacity of 100 requests per second, 90 per second normal load and a 5-second outage. Compare no retry, immediate retry, backoff, and backoff with jitter plus a retry budget. Plot or tabulate load per second and state how long each takes to recover.

### Prove
- Q: The dependency recovered but your system stays down. Why?
  A: This is a metastable failure: retries and queued old requests keep load above capacity, so timeouts continue and cause more retries. Break the loop by shedding load, clearing expired queue items, disabling retries, or opening breakers, then raise traffic gradually.
- Q: How do you choose a timeout for a call with p50 of 20 ms and p99.9 of 300 ms?
  A: Start slightly above 300 ms so only about one in a thousand healthy calls is cut, if the caller's budget allows it. If the total user budget is lower, accept more failures or hedge (send a second copy to another replica, covered tomorrow). Do not use library defaults, which may be unlimited.
- Q: When should you not retry?
  A: When the error is permanent, such as 400 or 403; when the operation is not idempotent and has no key; when the deadline has no time left; when the server signals overload without a Retry-After you can respect; or when another layer already retries.

### Read
- [AWS Builders' Library: Timeouts, retries and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/) — The standard reference
- [Google SRE Book: Addressing Cascading Failures](https://sre.google/sre-book/addressing-cascading-failures/) — How overload spreads
- [Metastable Failures in Distributed Systems](https://sigops.org/s/conferences/hotos/2021/papers/hotos21-s11-bronson.pdf) — Why systems stay down after the trigger is gone

## Day 12: Percentiles, Little's Law and Tail Latency
Goal: Predict how a service behaves as load rises, and explain why p99 matters more than the average.
Time: 65 minutes

### Learn
- **Percentiles, not averages** — p99 of 800 ms means 1 in 100 requests takes at least that long. Averages hide this. Heavy users make many requests, so they meet the tail often. You cannot average p99 across servers: merge histograms, then compute. Measure at the client as well, since server timing misses queueing before the handler.
- **Little's law** — Items in system = arrival rate x time in system (L = λW), for any stable system. At 500 requests per second and 200 ms, 100 are in flight. Use it to size threads, connections and queue consumers, and to find hidden waiting: if in-flight count grows at constant traffic, latency has risen.
- **Queueing near full load** — In a simple single-server model waiting grows like ρ/(1-ρ), where ρ is utilisation: at 50% factor 1, at 90% factor 9, at 95% factor 19. So latency climbs sharply before 100%. Keep headroom, and more for bursty traffic. Mistake: planning for 95% CPU to save money.
- **Fan-out amplifies the tail** — If a page calls 100 servers in parallel and each is slow 1% of the time, the chance that at least one is slow is 1 - 0.99^100, about 63%. The rare case becomes normal. Reduce fan-out, return partial results after a deadline, or cut variance in each service.
- **Hedged requests** — Send the request to a second replica only if the first has not answered by about p95, and use whichever returns first, cancelling the other. Adds roughly 5% load and can cut the tail strongly. Only for idempotent reads, and it must be capped, or it worsens a true overload.

### Build
- **Simulate a queue** — Write a Python simulation of one server with random (exponential) arrivals and service times at 50%, 70%, 80%, 90% and 95% utilisation, at least 100,000 requests each. Report mean, p50 and p99. Check Little's law from your measured numbers, then add fan-out of 1, 10 and 100 and report page p99.

### Prove
- Q: Average latency is 50 ms and p99 is 3 s. What could cause this?
  A: A small group of requests takes a different path: cache misses, lock waits, garbage collection pauses, connection setup, retries after a timeout, or customers with much more data. Group slow traces by endpoint, host and customer rather than tuning the average path.
- Q: A worker takes 250 ms per job and 400 jobs arrive each second. How many workers?
  A: Little's law gives 400 x 0.25 = 100 busy workers just to keep up. At exactly 100 the queue grows without limit when arrivals vary, so target about 70% utilisation: roughly 145 workers, then verify with a load test.
- Q: Why can adding more servers fail to improve p99?
  A: If the bottleneck is shared, such as a database lock, a hot partition or a slow dependency, more app servers only add pressure. If fan-out grows with server count, more servers also raises the chance of meeting a slow one. Find where requests wait first.

### Read
- [The Tail at Scale](https://research.google/pubs/the-tail-at-scale/) — Fan-out and hedged requests
- [Google SRE Book: Service Level Objectives](https://sre.google/sre-book/service-level-objectives/) — Choosing and aggregating indicators
- [Marc Brooker: The Fundamental Mechanism of Scaling](https://brooker.co.za/blog/2021/01/22/cloud-scale.html) — Why avoiding coordination is what scales

## Day 13: The 45-Minute Interview Framework
Goal: Run a design interview yourself, on time, without being led, and finish with two real deep dives.
Time: 75 minutes

### Learn
- **Minutes 0-8: requirements and scale** — Ask for the 3 core features, then name what you leave out. Agree non-functional needs as numbers: "timeline loads in 300 ms at p99, posts may appear 5 seconds late, availability over consistency". Do only the estimates that matter. Mistake: listing ten features and designing none properly.
- **Minutes 8-15: entities and API** — Name 3 to 6 core entities and write the few endpoints serving each requirement, with pagination and idempotency where needed. This gives you a checklist: each endpoint must later be traceable through the diagram. Take user identity from the auth token, never from the request body.
- **Minutes 15-28: high-level design** — Build the simplest diagram that works, one endpoint at a time, saying the data flow aloud. Choose storage from access patterns, not brand names. Avoid adding Kafka, Redis and shards at once; every box needs a requirement. Finish a working version before optimising any part.
- **Minutes 28-42: deep dives** — Return to the non-functional numbers and attack the weakest point: hottest key, largest table, worst failure. For each, offer two options, state the trade-off, choose one and say when you would change your mind. For senior level, you propose the topics instead of waiting for the interviewer.
- **Signals and rescue moves** — Interviewers score problem navigation, technical depth, trade-offs and communication. When stuck, say your assumption, solve the simple version, then break it with scale. When corrected, treat it as new information. Reserve the last 3 minutes for failure modes, monitoring and what you would do next.

### Build
- **One-page personal script** — Write a card with the time boxes, your opening questions, five non-functional prompts, and a trade-off sentence template: "I choose X over Y because Z; if W changed I would switch". Then record yourself running the first 15 minutes for "design a parking app" and list three things to fix.

### Prove
- Q: The interviewer says "design Twitter" and nothing else. What are your first two minutes?
  A: Narrow it: posting, following and the home timeline; exclude search, ads and messages unless wanted. Then ask about scale, acceptable timeline delay and availability. Confirm this scope aloud, so the remaining time goes into the hard part: building timelines for many followers.
- Q: How do you choose which deep dive to do?
  A: Pick the component where the agreed numbers break the simple design: highest QPS, largest data, strongest consistency need, or costliest failure. State that reason. A deep dive on a comfortable but irrelevant topic, such as login, shows avoidance rather than depth.
- Q: The interviewer challenges your database choice. How do you respond?
  A: Restate the access patterns and requirements behind the choice, admit what it is bad at, and compare one real alternative on those same points. If the challenge reveals a missed requirement, change your decision openly. Changing for a stated reason is a positive signal.

### Read
- [Hello Interview: System Design Delivery Framework](https://www.hellointerview.com/learn/system-design/in-a-hurry/delivery) — Free guide with time boxes
- [The System Design Primer](https://github.com/donnemartin/system-design-primer) — Worked examples and references

## Day 14: Case Study - Design a URL Shortener
Goal: Deliver a complete URL shortener design in 35 minutes, including key generation and a read path at scale.
Time: 90 minutes

### Learn
- **Requirements and numbers** — Core: create a short link, redirect, optional custom alias and expiry. Assume 100M new links a month and 100 reads per write: about 40 writes and 4,000 reads per second on average, perhaps 12,000 at peak. Five years gives 6 billion links; at 500 bytes, about 3 TB before replication. Reads dominate.
- **API and data model** — POST /links {long_url, alias?, expires_at?} returns the code; GET /{code} redirects. Table: code (primary key), long_url, owner_id, created_at, expires_at. All reads are one-key lookups, so a key-value store fits; a relational database also handles 40 writes per second easily. Say this rather than assuming scale requires NoSQL.
- **High-level read and write paths** — Write: API validates the URL, obtains a code, inserts it. Read: edge or Redis cache first, then store, then redirect. Use 302 to keep counting clicks and be able to change targets; 301 lets browsers cache permanently, reducing load but losing analytics. Send click events to a queue (a buffer that other workers read later), never block the redirect.
- **Deep dive: code generation** — Seven base62 characters give about 3.5 trillion codes. Option A: hash and truncate, requires collision checks. Option B: random code with unique insert and retry; simple and hard to guess. Option C: counter encoded in base62; no collisions, but reveals volume and is guessable, so scramble it. Servers can take counter ranges to avoid a bottleneck.
- **Deep dive: hot links and abuse** — A viral link hits one key: cache at the CDN edge and in process, with coalesced misses. Use s-maxage so the edge caches the 302 but browsers do not, and count those clicks from edge logs, since the app never sees them. Cache "not found" briefly to stop scanning from hitting storage. Expired and deleted links must also leave caches, so set the cache TTL no longer than the remaining life. Check links against malware lists asynchronously, with an interstitial for flagged ones.

### Build
- **35-minute closed-book design** — Draw it from memory with a timer. Checklist: scoped requirements, four numbers with assumptions, both endpoints, schema with primary key, write path, read path, code generation with a rejected alternative, 301 versus 302 reason, hot-link plan, analytics off the main path, one failure per component. Score out of 11, then redraw what you missed.

### Prove
- Q: Two users shorten the same URL. Same code or different?
  A: Different by default, because each may need separate analytics, expiry and ownership. Sharing codes saves little storage and needs an extra index on a long URL. If the requirement is deduplication, store a hash of the normalised URL per user with a unique constraint.
- Q: What if the counter service that hands out ranges is down?
  A: Each API server already holds a block, for example 10,000 codes, and fetches the next before it finishes, so short outages are invisible. A crash wastes the unused rest of a block, which is harmless with trillions of codes. Replicate the counter for longer outages.
- Q: How do you count clicks without slowing redirects?
  A: Return the redirect immediately and emit an event to a durable log. Consumers aggregate per link and minute, removing duplicates by event ID, and store totals. Counts are seconds late, which is fine. If the log is down, buffer briefly then drop, because redirects matter more.

### Read
- [Hello Interview: Design Bitly](https://www.hellointerview.com/learn/system-design/problem-breakdowns/bitly) — Free full breakdown to compare against yours
- [System Design Primer: Design Pastebin / Bitly](https://github.com/donnemartin/system-design-primer/blob/master/solutions/system_design/pastebin/README.md) — Alternative solution with calculations
