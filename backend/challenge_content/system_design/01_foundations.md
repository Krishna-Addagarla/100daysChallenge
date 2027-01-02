# Phase: Foundations
Outcome: You can trace a request end to end, size a system on paper, choose protocols, caches and limits with reasons, and run a structured 45-minute design interview.

## Day 1: Life of a Request, End to End
Goal: Narrate every step between typing a URL and seeing the page, and say which step dominates the latency.
Time: 70 minutes

### Learn
- **DNS resolution chain** — Computers find each other by number, not by name. DNS is the phone book that turns a name like `shop.com` into that number.
  Word: IP address — the number of a computer on the internet, such as `93.184.216.34`
  Word: resolver — the server that does the lookup for you, usually run by your internet provider
  Word: TTL — "time to live": how long an answer may be remembered before asking again
  - The order of the lookup: browser, operating system, resolver, root server, `.com` server, then the server in charge of `shop.com`
  - What the record types `A`, `AAAA` and `CNAME` hold
  - The TTL choice: short means changes spread fast but more lookups, long means the opposite
  Learn: [What is DNS? (Cloudflare)](https://www.cloudflare.com/learning/dns/what-is-dns/) — read down to "What are the steps in a DNS lookup?", then the part on DNS caching
  Done: you can name the steps of a lookup in order without notes, and say what to do with the TTL the day before you move a site.
- **TCP handshake and slow start** — TCP makes sure data arrives complete and in order. It costs you a greeting before any data moves, and it starts slowly.
  Word: round trip — the time for a message to reach the server and for the reply to come back
  Word: handshake — the greeting that opens a connection
  - The three greeting messages: SYN, SYN-ACK, ACK, and why they cost one round trip
  - Slow start: the server sends about 14 KB first, waits for a reply, then sends about double each time
  - Why programs keep a connection open and use it again
  Learn: [Building Blocks of TCP (free book chapter)](https://hpbn.co/building-blocks-of-tcp/) — read "Three-Way Handshake" and "Slow-Start" only
  Done: you can draw the three messages, and explain why a faster internet plan hardly helps with a small file from a far server.
- **TLS 1.3 handshake** — TLS is the "s" in https. It keeps the connection private and proves that you are talking to the real site.
  Word: certificate — a digital ID card that proves a server really belongs to `shop.com`
  Word: encryption — scrambling data so that only the other side can read it
  - The two jobs of the handshake: agree on a secret key, and check the certificate
  - Why TLS 1.3 needs one round trip and the older TLS 1.2 needed two
  - What 0-RTT is, and why it is unsafe for something like a payment: the message can be sent again by an attacker
  Learn: [What happens in a TLS handshake? (Cloudflare)](https://www.cloudflare.com/learning/ssl/what-happens-in-a-tls-handshake/) — the whole page is short. Focus on what is different in TLS 1.3 and on 0-RTT
  Done: you can say what both jobs protect you from, and how many round trips a new https connection needs before the first request (TCP plus TLS 1.3).
- **Inside the data centre** — Your request doesn't go straight to one server. It passes through a chain of helpers, and each has one job.
  Word: CDN — servers around the world that keep copies of images and files close to users
  Word: load balancer — shares requests out between many app servers
  Word: cache — fast memory that keeps answers that are used often
  - The usual path: CDN, load balancer, app server, cache, database, and the job of each
  - What a reverse proxy does, and how it differs from a load balancer
  - What happens to the rest when one of them is slow or stops
  Learn: [System Design Primer (GitHub)](https://github.com/donnemartin/system-design-primer#content-delivery-network) — read the first paragraphs of "Content delivery network", "Load balancer", "Reverse proxy" and "Cache"
  Done: you can draw the path of a product page request, and say what happens to the database if the cache stops working.
- **Latency budget by round trips** — Latency is how long the user waits. For a user far away, most of that time is round trips, so count those before anything else.
  Word: latency — the waiting time between asking and getting the answer
  Word: bandwidth — how much data fits through per second. More bandwidth does not shorten the distance
  - Count them for a first visit: one round trip for TCP, one for TLS 1.3, one for the request itself
  - A user 100 ms away waits 3 × 100 = 300 ms, plus DNS and server time
  - Why a server closer to the user often helps more than faster code
  Learn: [Primer on Latency and Bandwidth (free book chapter)](https://hpbn.co/primer-on-latency-and-bandwidth/) — read "The Many Components of Latency" and "Speed of Light and Propagation Latency"
  Done: you can calculate the wait for a user 100 ms away when the server works for 20 ms: 320 ms on a first visit, 120 ms on an open connection.

### Build
- **Measure your own request** — See today's steps as real numbers from your own computer, and find out which one costs the most.
  1. Open PowerShell and run the command below. It fetches a page and prints how many seconds had passed at each step.

  ```
  curl.exe -o NUL -s -w "dns %{time_namelookup}\ntcp %{time_connect}\ntls %{time_appconnect}\nfirst %{time_starttransfer}\ntotal %{time_total}\n" https://www.python.org/
  ```

  2. Each number counts from the start, so subtract the one before it to get one step. If dns is 0.052 and tcp is 0.080, TCP took 28 ms.
  3. Run it twice for a site in your country, and twice for one hosted far away.
  4. Put the time of each step for both sites in one table. [A Question of Timing](https://blog.cloudflare.com/a-question-of-timing/) explains what each number means.
  Done: your table is complete, and you have one sentence per site that names the slowest step and says why. Also say why DNS was faster on the second run.

### Prove
- Q: Your API responds in 20 ms on the server, but users in another continent see 400 ms. Where does the time go?
  A: Mostly in round trips. A new connection needs one for TCP, one for TLS and one for the request, plus DNS. To fix it, let users connect to a server near them, keep the connection from there to your main server open, and store copies of the data closer to the users.
- Q: Why can a DNS change take longer than its TTL to reach everyone?
  A: Some resolvers keep answers longer than you asked, and browsers, operating systems and programs keep their own copies. Connections that are already open never look up the name again. So lower the TTL well before a move, and keep the old server running during the change.
- Q: Why does HTTP keep-alive improve throughput as well as latency?
  A: Keep-alive means using the same connection again. That skips the TCP and TLS greetings, which saves waiting. The connection has also grown past slow start, so it sends more data per round trip. A new connection has to start small again.

### Read
- [What happens when...](https://github.com/alex/what-happens-when) — a very detailed answer to this classic interview question. Skim it
- [Transport Layer Security (free book chapter)](https://hpbn.co/transport-layer-security-tls/) — if you want more detail on TLS

## Day 2: Estimation and the Numbers You Must Know
Goal: Turn "many users" into requests per second, storage, bandwidth and a number of servers in under five minutes, and use the result to make a design choice.
Time: 65 minutes

### Learn
- **Latency ladder** — Some steps in a computer system are thousands of times slower than others. Learn the rough size of each step, so that you can see at once which part of a design will be slow.
  Word: ns, µs, ms — a billionth, a millionth and a thousandth of a second
  Word: SSD — a fast storage drive with no moving parts. An older hard disk has to move an arm to find data, which is called a seek
  - The ladder: main memory about 100 ns, a random read from an SSD about 100 µs, a round trip inside one data centre about 0.5 ms, a disk seek about 10 ms, a round trip between continents about 150 ms
  - Remember the size of the steps, not exact values: an SSD is about 1,000 times slower than memory
  - One trip across an ocean takes as long as 1.5 million memory reads, so save trips first
  Learn: [Latency numbers (System Design Primer)](https://github.com/donnemartin/system-design-primer#latency-numbers-every-programmer-should-know) — the table and the short list "Handy metrics" below it
  Done: you can write the five numbers in order from memory, and say how many round trips inside a data centre fit into one trip between continents (about 300).
- **QPS from daily users** — An interviewer says "100 million people use it every day". You can't choose servers from that. First turn it into requests per second.
  Word: QPS — "queries per second": how many requests arrive each second
  Word: peak — the busiest moment of the day
  - The formula: daily users × actions per user ÷ seconds in a day. A day has 86,400 seconds, so round it to 100,000
  - An example: 100 million users × 10 reads is 1 billion reads a day, which is 10,000 QPS on average
  - Multiply by 2 to 5 for the peak, because traffic isn't even. With a factor of 3 you plan for 30,000 QPS
  - Count reads and writes separately. Extra copies of the data help with reads, but not with writes
  Learn: [Back-of-the-envelope Estimation (ByteByteGo)](https://bytebytego.com/courses/system-design-interview/back-of-the-envelope-estimation) — "Example: Estimate Twitter QPS and storage requirements", then "Tips"
  Done: you can turn "20 million users, 5 actions each per day" into average and peak QPS in one minute: 1,000 on average, 3,000 with a peak factor of 3.
- **Storage and bandwidth** — The next two questions are always the same. How much space will the data need after some years, and how much data leaves the servers each second?
  Word: replication — keeping several copies, so that one broken disk loses nothing
  Word: index — extra data that lets a database find a row quickly. It needs space too
  - Storage is record size × records per day × days you keep them × number of copies (often 3). Add a little for indexes
  - An example: 1 KB × 10 million records a day × 365 days × 3 copies is about 11 TB
  - Bandwidth is QPS × size of one answer. Network speed is given in bits, and 1 byte is 8 bits, so multiply by 8
  - An example: 1,000 QPS × 100 KB is 100 MB per second, which is 0.8 Gbps (gigabits per second)
  Learn: [Design Pastebin (System Design Primer)](https://github.com/donnemartin/system-design-primer/blob/master/solutions/system_design/pastebin/README.md) — only "Calculate usage" in Step 1. It covers storage, not bandwidth
  Done: you can calculate the storage for 5 million messages a day, 200 bytes each, kept for one year in 3 copies: about 1.1 TB.
- **Capacity per machine** — Now compare your numbers with what one machine can do. You only want to know the size of the answer: one machine, ten, or a thousand.
  Word: relational database — a database of tables with rows, such as PostgreSQL or MySQL. The server that accepts the writes is called the primary
  Word: load test — sending fake traffic to find out how much a server can take
  Word: sharding — splitting the data over several databases, because one can't handle it all
  - Starting guesses: a simple app server handles about 1,000 requests per second, and one relational primary handles a few thousand writes per second
  - So 30,000 QPS needs about 30 app servers, plus some spare ones
  - The real value depends on the work, so always add: "I would load test this"
  - The two ways to grow: a bigger machine, or more machines
  Learn: [Scale From Zero To Millions Of Users (ByteByteGo)](https://bytebytego.com/courses/system-design-interview/scale-from-zero-to-millions-of-users) — only "Database scaling": what one big machine can do, and what sharding costs you
  Done: you can say if 500 writes per second fit on one database, and what you would do at 50,000.
- **Estimate only what changes the design** — Many candidates do ten minutes of arithmetic and then never use it. An estimate is only worth the time if it helps you to decide something.
  - After every result, say what it decides: "2 TB fits on one machine, so I won't shard yet"
  - Another one: "30,000 reads per second but only 100 writes, so I start with a cache and read-only copies"
  - If a number can't change a decision, skip it and say so
  - Spend one to three minutes on this in an interview, with round numbers
  Learn: [Mastering Estimation (Hello Interview)](https://www.hellointerview.com/blog/mastering-estimation) — "How to Estimate Like an Engineer" and "Common Mistakes"
  Done: you can finish this sentence for three different numbers: "The result is ..., so in my design I will ...".

### Build
- **Size a photo-sharing app** — A complete estimate on one page, as you would do it on a whiteboard. This is the most common sizing exercise in interviews.
  1. Write down the assumptions: 50 million daily users, 0.2 uploads and 40 photo views per user per day, 1.5 MB per photo, photos kept for 5 years, 3 copies.
  2. Calculate uploads per day, then uploads per second on average and at peak. Use 100,000 seconds per day and a peak factor of 3.
  3. Do the same for photo views. These are your reads.
  4. Calculate the total storage: uploads per day × 1.5 MB × 365 days × 5 years × 3 copies.
  5. Calculate the data that leaves your servers at peak (this is called egress), in Gbps: peak views per second × 1.5 MB × 8.
  6. Write three design decisions. Each one must use one of your numbers.
  Done: one page shows average and peak read and write QPS, total storage, peak egress in Gbps, and three decisions that each name their number. To check yourself: about 100 uploads and 20,000 views per second on average, 82 PB (82,000 TB) of storage, and 720 Gbps at peak.

### Prove
- Q: A service gets 500 million requests a day. What peak should you design for?
  A: The average is 500 million ÷ 100,000 = 5,000 per second (5,800 with the exact number of seconds). With a peak factor of 3, plan for about 15,000 to 18,000. Then add spare capacity, so that losing one availability zone (one of the separate data centres in a region) does not overload the rest.
- Q: Does a dataset of 1 billion rows at 1 KB each need sharding?
  A: Not because of its size. That is about 1 TB, or a few TB with indexes and copies, and one large database server can hold it. You would shard for other reasons: too many writes for one machine, more often-used data than fits in memory, or backups and repairs that take too long.
- Q: Why do interviewers want estimates if the numbers are rough?
  A: They show whether you can find the hardest part of the problem. Being wrong by two times rarely changes a design, but being wrong by a thousand times does. A good estimate tells you if reads, writes, storage or bandwidth is the difficult part, and that is where you should spend your time.

### Read
- [Latency numbers every programmer should know](https://gist.github.com/jboner/2841832) — the classic table, short enough to print
- [Google SRE Workbook: Non-Abstract Large System Design](https://sre.google/workbook/non-abstract-design/) — a long worked example from Google, where each estimate changes the design. Come back to it after day 14

## Day 3: HTTP Versions and Real-Time Channels
Goal: Choose the right way to send live updates (polling, SSE or WebSocket) and the right HTTP version, by saying what each one does to connections and what happens when something fails.
Time: 65 minutes

### Learn
- **HTTP/1.1 and head-of-line blocking** — HTTP is the set of rules that browsers and servers use to talk. In version 1.1, one connection answers one request at a time, like a shop with one till. One slow customer holds up everyone behind.
  Word: head-of-line blocking — the first item in a queue is slow, so everything behind it has to wait
  Word: host — the server name in an address, such as `shop.com`
  - Why browsers open about six connections to each host, and what that costs: a handshake and slow start for each one
  - Two old tricks: domain sharding (spreading files over several host names to get more connections) and bundling (joining many small files into one)
  - Why the tricks stopped helping: newer versions send many requests over one connection, so extra host names only add handshakes
  Learn: [HTTP/1.X (free book chapter)](https://hpbn.co/http1x/) — "Using Multiple TCP Connections" and "Domain Sharding"
  Done: you can explain why 12 images that take 100 ms each need at least 200 ms from one host: six connections, so two rounds.
- **HTTP/2 multiplexing** — HTTP/2 cuts every request and answer into small pieces and mixes them on one connection. Many requests travel at the same time. This mixing is called multiplexing.
  Word: stream — one request and its answer inside the shared connection
  Word: header — extra information sent with a request, such as the language or a cookie. HTTP/2 compresses it
  Word: packet — a small parcel of data. Networks sometimes lose one
  - What it fixes: a slow answer no longer blocks the other requests
  - What it doesn't fix: TCP delivers everything in order. One lost packet stops all streams until it is sent again
  - A side effect: a simple load balancer that only sees connections sends thousands of requests to the same server, because they all share one long connection
  Learn: [HTTP/2 (free book chapter)](https://hpbn.co/http2/) — "Request and Response Multiplexing" and "One Connection Per Origin"
  Done: you can say which kind of blocking HTTP/2 removes and which kind stays.
- **HTTP/3 over QUIC** — HTTP/3 replaces TCP with QUIC, a newer way to send data. In QUIC each stream repairs its own losses, so one lost packet no longer stops the others.
  Word: UDP — the simplest way to send packets, with no check that they arrive. QUIC uses UDP and adds its own checks
  - Connecting and encryption happen together in one round trip. TCP plus TLS 1.3 needs two
  - Every connection has an ID, so a phone can move from Wi-Fi to mobile data without starting again
  - The price: more CPU work for each byte, and some networks block UDP
  - So always keep HTTP/2 ready as a fallback (the plan B when the first choice fails)
  Learn: [Guide to HTTP/3 and QUIC (DebugBear)](https://www.debugbear.com/blog/http3-quic-protocol-guide) — the numbered parts "The QUIC Handshake", "Head-of-Line Blocking Removal", "Seamless Connection Migration" and "Some Networks Block UDP"
  Done: you can explain to a friend why someone using a phone on a train benefits from HTTP/3, and why the site still keeps HTTP/2.
- **Polling, long polling and SSE** — Normally the browser asks and the server answers. For a live match score, the server needs to speak first. These are the three simple ways to do that.
  Word: SSE — "Server-Sent Events": one answer that stays open, while the server keeps adding text to it
  - Short polling asks again every few seconds. It is easy, but most answers are "nothing new"
  - Long polling: the server keeps the request open until there is news, answers, and the browser asks again
  - SSE goes one way only, from server to browser. It reconnects by itself and sends `Last-Event-ID`, so the server knows where to continue
  - SSE suits notifications, live scores, and AI answers that appear word by word
  - Use SSE over HTTP/2. On HTTP/1.1 a browser allows only six connections per site, for all its tabs together
  Learn: [WebSockets, SSE and long polling compared (RxDB)](https://rxdb.info/articles/websockets-sse-polling-webrtc-webtransport.html) — "What is Long Polling?", "What are Server-Sent-Events?" and "6-Requests per Domain Limit"
  Done: you can say how many requests one user makes in a minute when nothing changes: 12 with short polling every 5 seconds, and none after the first with SSE.
- **WebSocket trade-offs** — A WebSocket is a connection that stays open and lets both sides send messages at any time. It starts as a normal HTTP request and is then upgraded.
  Word: heartbeat — a tiny message every few seconds, to check that the other side is still there
  Word: deploy — putting a new version of your program on the servers
  Word: jitter — a small random delay, so that many clients don't all act at the same moment
  - It fits chat, games and editing a document together
  - The price is state: the server must remember every open connection, and a deploy disconnects everyone
  - What you have to build yourself: heartbeats, reconnecting with jitter, continuing after the last message, and finding the server that holds a certain user
  - The common mistake: choosing it when data only flows from server to browser. SSE is simpler there
  Learn: [Networking Essentials (Hello Interview)](https://www.hellointerview.com/learn/system-design/core-concepts/networking-essentials) — only "WebSockets: Real-Time Bidirectional Communication"
  Done: you can choose between SSE and WebSocket for a chat, a price ticker and a multiplayer game, with one reason each.

### Build
- **Compare push methods in Python** — You write a small server that sends numbers in two ways, then stop it in the middle to see which client recovers well. FastAPI is a Python tool for building web servers.
  1. In PowerShell run `py -m pip install fastapi uvicorn httpx`, and save this as `app.py`. It has one endpoint (an address that your server answers), called `/stream`.

  ```
  import asyncio
  from fastapi import FastAPI, Header
  from fastapi.responses import StreamingResponse

  app = FastAPI()

  @app.get("/stream")
  async def stream(last_event_id: str | None = Header(None)):
      async def numbers():
          n = int(last_event_id or 0) + 1
          while True:
              yield f"id: {n}\ndata: {n}\n\n"
              n += 1
              await asyncio.sleep(1)
      return StreamingResponse(numbers(), media_type="text/event-stream")
  ```

  2. Start it with `py -m uvicorn app:app`. In a second window, watch the numbers arrive with `curl.exe -N http://127.0.0.1:8000/stream`.
  3. Write `client.py`. Read the lines with `httpx.stream("GET", url, headers=..., timeout=None)`, and remember the last `id`. After an `httpx.TransportError`, wait a second and connect again with the header `Last-Event-ID` set to that number.
  4. While the client runs, stop the server with Ctrl+C (press it twice, because a stream is still open). Then start it again.
  5. Add a second endpoint `/latest`, which returns one number and is finished. Write a client that asks for it once per second. This is short polling.
  6. Count the requests per minute of both clients.
  Done: after the restart the first client continues with no missing and no repeated number. You have written down requests per minute for both (about 1 and 60), and one sentence that says which one you would use for order-status updates.

### Prove
- Q: Would you use WebSocket for a stock price ticker that users only watch?
  A: No, SSE is the better choice. The data flows one way, SSE uses ordinary HTTP, reconnects by itself and continues from the last event ID. Choose WebSocket if the clients also send messages often, if you need binary data (not text), or if users change what they watch so often that extra HTTP requests become clumsy.
- Q: You have 1 million open WebSocket connections and must deploy. What goes wrong?
  A: Restarting the servers disconnects everybody, and all of them reconnect at the same moment. That overloads the login and the loading of user data. So restart servers a few at a time, tell clients to reconnect after a random delay, limit how many new connections you accept per second, and let clients continue from the last message ID they saw.
- Q: Why can HTTP/2 perform worse than HTTP/1.1 on a lossy mobile network?
  A: All HTTP/2 streams share one TCP connection, so one lost packet stops them all until TCP has sent it again. HTTP/1.1 spreads requests over several connections, so one loss stops only one of them. HTTP/3 solves this, because each stream repairs its own losses.

### Read
- [MDN: Using server-sent events](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events) — the exact message format, useful while you build
- [Deploying WebSocket infrastructure (free book chapter)](https://hpbn.co/websocket/) — go to "Deploying WebSocket Infrastructure" to see why long connections are hard to run

## Day 4: API Design That Survives Production
Goal: Design an API that clients can safely retry, read page by page, and keep using after you change it. Be able to say why you chose REST, gRPC or GraphQL.
Time: 75 minutes

### Learn
- **REST, gRPC and GraphQL** — An API is the set of requests that other programs may send to yours. These are the three common styles. They differ in who decides what comes back.
  Word: Protobuf — the compact message format of gRPC. Computers read it fast, people can't
  Word: N+1 queries — one database query for a list, then one more for every item in it
  - REST has a URL for each thing, such as `GET /orders/42`. Easy to debug and to cache, so good for public APIs
  - gRPC calls another service like a function, over HTTP/2. Fast, and good between your own services, but awkward in browsers
  - GraphQL lets the client list the fields it wants. Good when many screens need different data
  - The price of GraphQL: N+1 queries, harder caching, and you must limit expensive queries
  Learn: [API Design (Hello Interview)](https://www.hellointerview.com/learn/system-design/core-concepts/api-design) — the section "API Types" (REST, GraphQL, RPC)
  Done: you can pick a style for a public weather service, for two internal services, and for an app with many different screens, with one reason each.
- **Idempotency keys** — A payment request gets no answer. Did it work? The client can't know, so it sends the request again, and the customer must not pay twice. An idempotency key makes the retry safe.
  Word: idempotent — doing it twice has the same effect as doing it once
  Word: unique constraint — a database rule that refuses a second row with the same value
  Word: transaction — a group of database changes that all succeed or all fail
  - `GET`, `PUT` and `DELETE` are meant to be idempotent. `POST` is not, and `PATCH` is not always
  - The client makes one random key per user action, and sends the same key with every retry
  - The server saves the key, a hash (a short fingerprint) of the request, and the answer. A retry gets the saved answer
  - The unique constraint stops two copies that arrive at the same moment
  - The same key with a different request is refused
  Learn: [Designing robust APIs with idempotency (Stripe)](https://stripe.com/blog/idempotency) — "Making liberal use of idempotency" and "Guaranteeing “exactly once” semantics"
  Done: you can tell the story of a payment that times out and is sent again, step by step, with one charge at the end.
- **Offset versus cursor pagination** — You can't send a list of a million rows at once, so you send it in pages. There are two ways to say where the next page starts: "skip this many rows" (offset) or "continue after this row" (cursor).
  Word: tiebreaker — a second column that decides the order when two rows have the same time
  - Why offset gets slow: for `OFFSET 100000` the database reads 100,000 rows and throws them away
  - Why offset goes wrong: a new row at the top pushes an old one onto the next page, so you see it twice. A deleted row makes you miss one
  - The cursor way, newest first: `WHERE (created_at, id) < (x, y)`, where x and y come from the last row you saw. The `id` is the tiebreaker
  - The price: you can't jump straight to page 57
  Learn: [Paging Through Results (Use The Index, Luke)](https://use-the-index-luke.com/sql/partial-results/fetch-next-page) — from the top down to Figure 7.4. The cursor way is called the "seek method" there
  Done: you can write the SQL for "the next 20 orders" in both ways, and say what each does when a new order arrives in between.
- **Versioning and compatible change** — Old versions of a phone app stay in use for years, and you can't force people to update. So every change to your API has to keep the old clients working.
  Word: tolerant reader — a client that ignores fields it doesn't know, so new fields don't break it
  - Safe: adding an optional field. Not safe: renaming a field, removing one, or refusing input that you accepted before
  - Prefer adding to making a new version, because every version you keep has to be tested and repaired
  - When something has to go, publish the end date long before
  - In Protobuf every field has a number. Never use an old number again for a new field
  Learn: [Web API design best practices (Microsoft)](https://learn.microsoft.com/en-us/azure/architecture/best-practices/api-design) — only "Implement versioning"
  Done: you can say which of these changes break old clients: a new optional field, a renamed field, a removed field, a stricter check, a new endpoint. (The middle three.)
- **Errors, status codes and async work** — When a request fails, the client must know one thing: may I try again? The status code answers that. And when work takes minutes, the server should answer now and finish later.
  Word: status code — a number in every HTTP answer. 2xx means it worked, 4xx means the request was wrong, 5xx means the server failed
  Word: webhook — a URL of the client that your server calls when the work is finished
  - Never retry 400 or 422: the request itself is wrong. After 409 (a conflict), read the data again first
  - After 429 (too many requests) or 503 (overloaded), wait as long as the `Retry-After` header says
  - After 500, retry only if the request is idempotent
  - For slow work, answer 202 ("accepted") at once, with a URL where the client can check the job, or call a webhook
  Learn: [Asynchronous Request-Reply pattern (Microsoft)](https://learn.microsoft.com/en-us/azure/architecture/patterns/asynchronous-request-reply) — "Context and problem" and "Solution". It covers the 202 part
  Done: you can say for 400, 409, 422, 429, 500 and 503 if the client may retry, and when.

### Build
- **Payment API contract** — You write down how an API behaves before you code it, then you prove that the hardest part works: one key, one payment.
  1. In a text file, describe three requests: `POST /payments`, `GET /payments/{id}` and `GET /payments`. Give the input and an example answer for each. The common format for this is OpenAPI, and FastAPI shows it for your own app at `/docs`.
  2. Add an `Idempotency-Key` header to the first, cursor pagination to the list, and one error format for all three: `{"code": "key_reused", "message": "..."}`.
  3. Add a table with the codes 201, 400, 409, 422, 429, 500 and 503, and write for each one if and when the client may retry.
  4. Now code only `POST /payments` with FastAPI. Save the rows with Python's `sqlite3` module, in a table where the key column is `UNIQUE`. Open a new connection in every request.
  5. If the insert raises `sqlite3.IntegrityError`, read the row that exists. Return it if the request is the same. Answer 422 if the amount is different.
  6. Test it: send 20 requests at once with the same key, using `httpx.AsyncClient` and `asyncio.gather`. Then count the rows.
  Done: the contract has the header, the cursor, the error format and a retry rule per status code. The 20 parallel calls return the same payment ID and leave exactly one row, and the same key with another amount gives 422.

### Prove
- Q: The client times out creating an order and retries. How do you avoid two orders?
  A: The client makes one idempotency key per user action and sends it with every try. The server saves that key under a unique constraint, in the same transaction as the order. A retry finds the key and gets the saved result. A copy that arrives at the same moment waits or gets a conflict error.
- Q: Why is a cursor on created_at alone incorrect?
  A: Several rows can have exactly the same time. If the page ends between two of them, the next page skips one or shows one twice. So add a unique tiebreaker such as `id`, sort by both columns, compare them as a pair, and create one index over both columns in the same order.
- Q: When would you refuse GraphQL for a public API?
  A: When you want simple HTTP caching, a predictable cost per request, and easy limits per user. One GraphQL query can ask for deeply nested data and start a lot of work, so you have to add limits on depth and cost, group the database queries, and perhaps allow only known queries. For a small, stable set of things, REST is cheaper to run.

### Read
- [Google API Improvement Proposals](https://google.aip.dev/general) — the rules Google's own teams follow for pagination, errors and compatible changes. Look things up in it
- [We need tool support for keyset pagination (Use The Index, Luke)](https://use-the-index-luke.com/no-offset) — a short, clear argument against offset
- [HTTP response status codes (MDN)](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status) — the full list, for looking up a code

## Day 5: Processes, Threads, Event Loops and Pools
Goal: Choose how a server handles many requests at once, calculate the size of its connection pool, and explain what happens when the pool is empty.
Time: 70 minutes

### Learn
- **Process, thread and coroutine costs** — A server has to handle many requests at once. It can use processes, threads or coroutines. They differ in how much memory they need and how well they are separated from each other.
  Word: CPU core — the part of the chip that runs code. A laptop often has 8 or more
  Word: coroutine — a function that can pause while it waits (`await` in Python), so that others can run
  Word: GIL — a lock in standard Python that lets only one thread run Python code at a time
  - A process has its own memory. If it crashes, the others live on, but it costs the most
  - Threads share the memory of one process. They are cheaper, but two of them can change the same data at once
  - Coroutines are the cheapest: one thread can hold thousands of them
  - In Python, threads help with waiting (network, disk). For heavy calculation, use several processes
  Learn: [Concurrency in Python (freeCodeCamp)](https://www.freecodecamp.org/news/concurrency-in-python/) — "What Are Threads?", "What Are Processes?" and "Global Interpreter Lock (GIL)"
  Done: you can say what you would use for 10,000 open chat connections (coroutines) and for resizing 1,000 photos (processes), and why.
- **Event loop and epoll** — With 10,000 connections, one thread for each is a waste, because most of them only wait. An event loop is one thread that asks "which connections have news?" and handles those, one after the other.
  Word: epoll — the part of Linux that answers this question for the loop
  Word: blocking call — a call that makes the whole thread stand still, such as `time.sleep(1)`
  - Why it suits many connections that are quiet most of the time
  - The danger: one blocking call or long calculation freezes every other request on that loop
  - The way out: use a library that works with `await`, or give the work to a pool (a fixed group of threads or processes)
  Learn: [Don't Block the Event Loop (Node.js)](https://nodejs.org/en/learn/asynchronous-work/dont-block-the-event-loop) — "Why should I avoid blocking the Event Loop and the Worker Pool?" and "A quick review of Node". It is about JavaScript, but Python's loop works the same way
  Done: you can explain it with a waiter: one waiter can serve 20 tables, until the waiter stands still at one of them for ten minutes.
- **Races, locks and deadlocks** — Two threads read the balance 100. Both add 10, and both write 110. One deposit is lost. This is a race: the result depends on who is faster.
  Word: lock — a key that only one thread can hold while the others wait. Also called a mutex
  Word: deadlock — two threads each hold one lock and wait forever for the other's
  - Where races happen: read, change and write back, on data that is shared
  - What a lock costs: the threads queue up for it
  - How to prevent a deadlock: always take locks in the same order, for example the lower account number first
  - Often better than a lock: let the database do it in one step, `SET balance = balance + 10`
  - A lock inside one program does nothing when your app runs on two servers
  Learn: [Locks and Synchronization (MIT course notes)](https://web.mit.edu/6.005/www/fa15/classes/23-locks/) — "Synchronization", "Deadlock" and "Deadlock solution 1: lock ordering". The code is Java, but you can follow it
  Done: you can write down the steps of two threads that lose a deposit, and of two transfers that end in a deadlock.
- **Connection pool sizing** — Opening a database connection is slow: round trips, a login and, in PostgreSQL, a new process on the server. So the app opens a few connections and shares them. That group is the connection pool.
  - How many are busy: requests per second × seconds that each one holds a connection. 200 × 0.02 = 4
  - That is an average, so add room for busy moments, for example 10 in total
  - Why more is often slower: the database has only a few CPU cores, and jumping between hundreds of connections costs time
  - Multiply by your app servers: 20 servers with 10 connections each are 200 at the database
  Learn: [About Pool Sizing (HikariCP wiki)](https://github.com/brettwooldridge/HikariCP/wiki/About-Pool-Sizing) — "But why?", "Limited Resources" and "The Formula"
  Done: you can calculate the busy connections for 500 requests per second that each hold one for 30 ms: 15 on average.
- **Pool exhaustion** — When every connection is in use, the next request has to wait. If this goes on, the whole app stands still, even the parts that have no problem. This is a very common cause of real outages.
  - An example: a payment service slows down from 20 ms to 2 seconds. Requests that wait for it hold their connection 100 times longer, so 4 busy connections become 400
  - Rule 1: never keep a database transaction open while you call another service over the network
  - Rule 2: set a short limit for waiting on a connection, such as one second. Then requests fail fast and don't pile up
  - What you see from outside: low CPU, very slow answers
  Learn: [How to Manage Connections Efficiently in Postgres (Brandur)](https://brandur.org/postgres-connections) — "Connection pools" and "Minimum viable checkouts"
  Done: you can explain why one slow payment service also makes the product page slow, and name both rules that prevent it.

### Build
- **Block an event loop on purpose** — You make the most common mistake in async Python yourself, and measure what it costs. After this you will recognise it in real code.
  1. In `app.py` write three FastAPI endpoints that each wait one second. `/a` is an `async def` with `await asyncio.sleep(1)`. `/b` is an `async def` with `time.sleep(1)`. `/c` is a plain `def` with `time.sleep(1)`.
  2. Write down your guess: how long will 50 requests at once take for each one?
  3. Start the server with `py -m uvicorn app:app`.
  4. In `client.py`, send 50 requests at once to each endpoint with `httpx.AsyncClient(timeout=None)` and `asyncio.gather`. Without `timeout=None`, httpx gives up after 5 seconds.
  5. Measure the total time per endpoint with `time.perf_counter()`.
  6. Explain each result in one sentence. A hint for the third: FastAPI runs a plain `def` in a pool of 40 threads.
  Done: your table shows about 1, 50 and 2 seconds, with one sentence for each. The third sentence says why 50 requests need two rounds in a pool of 40 threads.

### Prove
- Q: An async Python service has 5% CPU but very high latency. What do you suspect?
  A: Something is waiting, not calculating. Either there is a blocking call inside the event loop, such as a database library without `await`, or requests are waiting for a connection from an empty pool. Measure how late the event loop runs and how long requests wait for the pool. Then use an async library or move the call to a thread pool.
- Q: Why not raise the database pool to 1,000 connections per server?
  A: The database has only a few CPU cores and disks. More active connections use memory, make the cores jump between tasks and wait for each other's locks, without finishing more work. And the number is multiplied by your app servers. Keep pools small, let requests wait in the app, and use a pooler such as PgBouncer, which shares few database connections between many clients.
- Q: How would you serve both CPU-heavy image resizing and normal API traffic?
  A: Separate them. The API accepts the job, puts it in a queue (a waiting list that other programs read) and answers at once. Other processes, about one per CPU core, do the resizing. So the heavy work never blocks the event loop, and many uploads at once can't slow down the normal API.

### Read
- [Concurrency and async / await (FastAPI)](https://fastapi.tiangolo.com/async/) — a friendly explanation with burgers, and when to use `def` or `async def`
- [Async IO on Linux: select, poll, and epoll (Julia Evans)](https://jvns.ca/blog/2017/06/03/async-io-on-linux--select--poll--and-epoll/) — if you want to know how epoll works
- [The C10K problem](http://www.kegel.com/c10k.html) — the historic page about handling 10,000 clients on one server. Old and technical, so skim it

## Day 6: Load Balancing, Local and Global
Goal: Put load balancers in the right places, choose how they pick a server, and explain where the traffic goes when a server or a whole region dies.
Time: 65 minutes

### Learn
- **L4 versus L7** — A load balancer can look at traffic in two ways. An L4 balancer sees only addresses, like a postman who reads the envelope. An L7 balancer opens the letter and reads the HTTP request.
  Word: L4 and L7 — layer 4 (TCP connections) and layer 7 (applications, such as HTTP) of the usual network model
  Word: port — the number that says which program on a computer gets the data, such as 443 for https
  - L4 is very fast and works for any kind of traffic, but it picks a server only once per connection
  - L7 can send `/api` and `/images` to different servers, do the TLS work, try again after an error, and pick a server for every request. It needs more CPU
  - Why HTTP/2 and gRPC need L7: they send everything over one long connection, and L4 would leave it all on one server
  Learn: [Networking Essentials (Hello Interview)](https://www.hellointerview.com/learn/system-design/core-concepts/networking-essentials) — in "Load Balancing", the part "Dedicated Load Balancers"
  Done: you can choose L4 or L7 for a gRPC service, for routing by URL path, and for a game that uses its own protocol, with a reason each.
- **Balancing algorithms** — The balancer needs a rule to pick the next server. Taking turns sounds fair, but one request may take 20 times longer than another.
  - Round robin: take turns. Good when all requests and servers are alike
  - Least connections: pick the server with the fewest open requests. Better when request times differ
  - Power of two choices: pick two servers at random and use the less busy one. Almost as good, and it doesn't need to know all servers. The page below leaves it out, so remember it from here
  - Hashing by key: the user ID decides the server. That server's cache stays useful, but one very active user can overload it
  - The trap: a new, empty server has the fewest connections and gets flooded, so give it only a little traffic at first
  Learn: [Load Balancing (samwho.dev)](https://samwho.dev/load-balancing/) — the whole page. The moving pictures do most of the explaining
  Done: you can say which rule you would use when 5% of the requests are very slow, and why taking turns is bad there.
- **Health checks done right** — Every few seconds the balancer asks each server: "are you well?" A server that doesn't answer gets no more requests. Ask the wrong question, and a small problem takes down everything.
  Word: liveness — "is this program stuck?" If yes, restart it
  Word: readiness — "can this server take requests now?" If not, send it none
  - The trap: the check also tests the shared database. After one short database problem, all servers look ill at the same time
  - Remove a server only after several failed checks in a row
  - Fail open: when almost all servers look ill, send traffic to all of them. The check is probably wrong
  Learn: [Implementing health checks (Amazon)](https://aws.amazon.com/builders-library/implementing-health-checks/) — "Liveness checks", "Dependency health checks" and "Fail open"
  Done: you can tell the story of a two-second database problem that takes a whole site offline, and name two ways to prevent it.
- **Balancer redundancy and draining** — If all traffic goes through one balancer and it dies, everything is down. So you run at least two. You also need a way to stop a server without losing the requests it is working on.
  Word: single point of failure — one part that stops everything when it breaks
  Word: ECMP — network routers spread connections over several equal paths, here over several balancers
  - Active-passive: one works, one waits. If the first dies, the second takes over its IP address (called a floating IP)
  - Active-active: all of them work, and DNS or ECMP spreads the traffic
  - Draining, at every deploy: send no new requests, let the running ones finish until a deadline (such as 30 seconds), then stop the server
  Learn: [System Design Primer (GitHub)](https://github.com/donnemartin/system-design-primer#fail-over) — "Fail-over": active-passive and active-active. Draining is explained above
  Done: you can draw a setup without a single point of failure, and list the steps of a deploy that loses no request.
- **Global traffic steering** — Big sites run in several regions. Each user should reach a near one, and when a region fails, its users must be sent to another.
  Word: region — a group of data centres in one part of the world
  Word: GeoDNS — a DNS server that gives you the IP address of a region near you
  Word: anycast — many places announce the same IP address, and the network takes you to a near one
  - GeoDNS is simple but slow to change, because old answers stay in DNS caches (day 1)
  - Anycast moves users faster, because the address stays the same
  - The other regions need room for the extra users. With two regions, each must stay below 50% load. With three, below about 67%
  Learn: [Load Balancing at the Frontend (Google SRE Book)](https://sre.google/sre-book/load-balancing-frontend/) — "Load Balancing Using DNS": why DNS alone isn't enough
  Done: you can explain what users see in the first minutes after a region dies, with GeoDNS and with anycast.

### Build
- **Simulate balancing algorithms** — You compare four rules on the same 100,000 requests, and see how much a good rule helps. No real servers are needed, only a Python list of times.
  1. Create 100,000 requests. Each arrives `random.expovariate(4.1)` time units after the one before. Its work takes 20 units with a chance of 5%, otherwise 1 unit. That keeps 10 servers about 80% busy (4.1 × 1.95 ÷ 10).
  2. For each of the 10 servers, keep a list of finish times. When a request arrives, first remove all finish times that have passed. The length of the list is how busy the server is.
  3. A request starts when its server has finished everything before it. Its wait is the start time minus the arrival time.
  4. Write four functions that choose a server: random, taking turns, the shortest list, and the shorter list of two random servers (`random.sample(range(10), 2)`).
  5. Run all four on the same requests. For each, record the longest queue and the p99 wait: sort the waits and take number 99,000. 99% of the requests wait no longer than that.
  6. Write two sentences on why two random choices come close to the shortest list.
  Done: a table with longest queue and p99 wait for all four rules, and your two sentences. Expect a p99 wait of roughly 100 for random and round robin, 35 for two choices, and 20 for least connections.

### Prove
- Q: Your gRPC service has 10 pods, but one is at 90% CPU and the rest are idle. Why?
  A: A pod is one running copy of a program. gRPC opens one long HTTP/2 connection and sends all calls through it, and an L4 balancer picked a pod only once, when that connection opened. Use an L7 balancer, let the client spread its calls over all pods, or close connections after some time so that clients connect again and spread out.
- Q: Are sticky sessions a good way to keep login state?
  A: Usually not. Sticky means that a user always goes to the same server. If that server crashes or is updated, the login is lost, and some servers get more load than others. Keep logins in a shared store such as Redis, or in a signed token that the client sends. Sticky is fine as a small speed-up, when losing it does no harm.
- Q: What if all servers fail their health check at once?
  A: It is more likely that the check or something shared is broken than every single server. Removing them all makes sure that the site is down. So many balancers fail open and send traffic to all of them. Let readiness checks test only the server itself, and use a separate alarm for shared parts such as the database.

### Read
- [The power of two random choices (Marc Brooker)](https://brooker.co.za/blog/2012/01/17/two-random.html) — a short post with graphs on the rule from your simulation
- [Load Balancing in the Datacenter (Google SRE Book)](https://sre.google/sre-book/load-balancing-datacenter/) — how Google does it inside one data centre. Long and advanced
- [gRPC Load Balancing](https://grpc.io/blog/grpc-load-balancing/) — the choices for gRPC, compared

## Day 7: Caching 1 - Patterns, Eviction and TTL
Goal: Decide what to cache, where to put it, how to write to it and when it should expire. Calculate what that does to the load on your database.
Time: 65 minutes

### Learn
- **Where caches sit** — A cache keeps a copy of data in a faster place. There are several such places between the user and the database. The nearer the copy is to the user, the faster it is, and the harder it is to correct.
  Word: Redis — a very fast data store that keeps everything in memory. Many servers can share it
  Word: invalidate — remove or replace a copy because the real data has changed
  - The places, from near to far: browser, CDN, memory inside your app, shared Redis, and the database's own memory (its buffer pool)
  - Memory inside the app takes less than a microsecond, but each server has its own copy, and the copies can differ
  - Redis takes about a millisecond, but all servers see the same value
  - Very popular data is often kept in both
  Learn: [Caching (Hello Interview)](https://www.hellointerview.com/learn/system-design/core-concepts/caching) — "Where to Cache"
  Done: you can say where you would cache a logo, a product price and a list of countries, and what goes wrong in each place when the data changes.
- **Cache-aside versus read-through** — Somebody has to fill the cache. Either your app does it (cache-aside), or the cache does it by itself (read-through). Cache-aside is by far the most common.
  Word: hit and miss — the data was in the cache, or it was not
  - Cache-aside: the app looks in the cache. On a miss it reads the database, stores the value in the cache, and returns it
  - Read-through: the app only talks to the cache, and the cache reads the database
  - With cache-aside the app can still work without the cache, only slower
  - When data changes: update the database first, then delete the key. Storing the new value is risky, because two writers at the same moment can leave the older value in the cache
  Learn: [Caching (Hello Interview)](https://www.hellointerview.com/learn/system-design/core-concepts/caching) — in "Cache Architectures": "Cache-Aside (Lazy Loading)" and "Read-Through Caching"
  Done: you can write the read and the write of cache-aside in about eight lines of simple code, without looking.
- **Write-through and write-back** — These two are about writing. Do you write to the cache and the database together, or to the cache now and to the database later?
  - Write-through: both are updated before the write counts as done. Reads are fresh, but every write is slower
  - Write-back (also called write-behind): only the cache is updated, and the database follows later in groups. This is fast, and it handles sudden bursts such as view counters
  - The danger of write-back: if the cache crashes, the writes that were not saved yet are gone
  - In an interview, say the loss aloud: "we can lose up to 5 seconds of view counts". Never use it for money
  Learn: [Caching (Hello Interview)](https://www.hellointerview.com/learn/system-design/core-concepts/caching) — "Write-Through Caching" and "Write-Behind (Write-Back) Caching"
  Done: you can choose one for a video's view counter and one for a user's address, and say what is lost in a crash.
- **Eviction: LRU, LFU and friends** — A cache is small, so at some point it is full. Eviction is the rule that decides what to throw out to make room.
  Word: LRU — "least recently used": throw out what nobody has asked for the longest
  Word: LFU — "least frequently used": throw out what is asked for least often
  - LRU's weak spot: one job that reads everything once pushes out all the useful data
  - LFU's weak spot: an old favourite stays too long, so its count has to shrink with time (ageing)
  - Redis doesn't sort all keys. It looks at a few random ones and throws out the worst of them, which is nearly as good
  - TTL is something else: it removes data because it may be out of date, not because space is needed
  Learn: [Key eviction (Redis docs)](https://redis.io/docs/latest/develop/reference/eviction/) — "Eviction policies", "Approximated LRU algorithm" and "LFU eviction"
  Done: you can say which one survives a nightly report that reads every row once, and why.
- **Hit ratio arithmetic** — The hit ratio is the share of requests that the cache can answer. What matters for the database is the rest: the misses.
  Word: cold cache — an empty cache, for example just after a restart
  - Database reads = requests × share of misses. At 10,000 requests per second, 90% hits leave 1,000 reads, and 99% hits leave only 100
  - So going from 90% to 99% cuts database reads ten times, not by 9%
  - The danger is the other direction: at 99% hits, losing the cache means 100 times more database reads
  - Whenever you draw a cache in an interview, say what happens when it is cold
  Learn: [Caches, Modes, and Unstable Systems (Marc Brooker)](https://brooker.co.za/blog/2021/08/27/caches.html) — the whole post, it is short
  Done: you can calculate the database reads for 20,000 requests per second at 95% hits (1,000), and after the cache is lost (20,000, which is 20 times more).

### Build
- **Implement and measure LRU and LFU** — You write both rules, give them the same requests, and see what one big scan does to each.
  1. Write LRU with `collections.OrderedDict`. On a hit call `move_to_end(key)`, and when it is full call `popitem(last=False)`. Both take the same short time for any cache size.
  2. Write LFU with a dictionary of counts and a heap (`heapq`) of entries `(count, request number, key)`. The request number makes the older key leave first when two counts are equal. When you throw something out, skip entries whose count is out of date.
  3. Create the requests: `random.choices(range(10000), weights=[1/(i+1) for i in range(10000)], k=200000)`. A few keys are very popular, as in real life. This is called a Zipf distribution.
  4. Replay them through both caches with room for 100, 500 and 2,000 keys (1%, 5% and 20% of all keys). Write down the hit ratios.
  5. Now ask for 10,000 new keys, once each. This is the scan. Then send 5,000 more requests made as in step 3, and write down the hit ratio for those.
  6. Put everything in one table and explain which rule survived the scan.
  Done: the table shows the hit ratio before and after the scan for both rules and all three sizes, with your explanation. Expect LRU at 2,000 keys to fall from about 76% to 66%, while LFU stays near 80%.

### Prove
- Q: After updating the database, should you delete the cache key or set the new value?
  A: Deleting is safer. If two writers set the value at the same time, they may reach the database in one order and the cache in the other, and the old value stays in the cache. After a delete, the next read loads the newest value. A small risk remains, so keep a TTL as a safety net.
- Q: What data should you not cache?
  A: Data that changes as often as it is read, data that is rarely asked for twice, and data that must be exactly right at this moment, such as the balance used to approve a payment. A cache can be wrong and can fail, so it must bring a real gain in speed or load.
- Q: How would you choose a TTL?
  A: Start with the question: how old may this data be? A price may be seconds old, a profile picture hours. Then check that the database can handle the misses that this TTL causes. Add some jitter, so that keys stored together don't all expire together.

### Read
- [Caching challenges and strategies (Amazon)](https://aws.amazon.com/builders-library/caching-challenges-and-strategies/) — how caches cause outages, from people who run very large ones
- [Caching Best Practices (AWS)](https://aws.amazon.com/caching/best-practices/) — the same patterns with short code examples

## Day 8: Caching 2 - Stampedes, Hot Keys and Redis Internals
Goal: Keep a system that depends on its cache alive when a popular key expires, when one key gets most of the traffic, when data is out of date, and when Redis itself fails.
Time: 75 minutes

### Learn
- **Cache stampede** — A popular key reaches the end of its TTL. At that moment thousands of requests miss together, and all of them ask the database for the same thing. This is a stampede.
  Word: request coalescing — one request loads the value, and the others wait for its result. Also called single-flight
  - Fix 1: request coalescing inside each app server
  - Fix 2: a short lock in Redis, so that only one of all your servers loads the value
  - Fix 3: load it again shortly before it expires. Each request has a small random chance to do this
  - Fix 4: keep giving out the old value while one request fetches the new one (called stale-while-revalidate)
  - Jitter in the TTL helps when many keys expire together, but not when one key is hot
  Learn: [Caching (Hello Interview)](https://www.hellointerview.com/learn/system-design/core-concepts/caching) — "Cache Stampede (Thundering Herd)"
  Done: you can explain two fixes, and say for each what a user notices while the value is being loaded.
- **Hot keys** — One key can be far more popular than all others, for example a celebrity's profile. The Redis server that holds it is overloaded, while the others have almost nothing to do.
  Word: shard — one part of data that is split over several servers. Each key lives on exactly one shard
  - Why adding servers doesn't help: the key still lives on one of them
  - Fix 1: keep it in the memory of each app server for one second. 100 app servers then ask Redis only about 100 times per second
  - Fix 2: store copies such as `user:7#1` to `user:7#10`, and read a random one
  - The price of copies: every change has to update all ten
  Learn: [Redis (Hello Interview)](https://www.hellointerview.com/learn/system-design/deep-dives/redis) — "Hot Key Issues"
  Done: you can say why ten Redis servers don't save you from one hot key, and what you would try first.
- **Penetration and negative caching** — Somebody asks for a product that doesn't exist. It can't be in the cache, so every such request goes to the database. This is called cache penetration, and attackers do it on purpose.
  Word: Bloom filter — a small structure that answers "definitely not there" or "maybe there"
  - Negative caching: store the answer "not found" too, for a short time such as 30 seconds
  - The trap: a product created a moment ago still looks missing. Keep this TTL short, or delete the entry when the product is created
  - With a Bloom filter you ask first: if it says "not there", you skip the database
  - It never wrongly says "not there", but its "maybe" is sometimes wrong
  Learn: [Bloom Filters (samwho.dev)](https://samwho.dev/bloom-filters/) — the parts on what Bloom filters can do and when they are useful. You can play with the pictures
  Done: you can protect a shop against requests for a million invented product IDs in two ways, and name the weak spot of each.
- **Consistency races** — The cache and the database are two places, so for a moment they can disagree. With bad timing, the wrong value stays in the cache.
  - The classic case: a reader misses and loads the old price, 10. Before it stores that, a writer changes the price to 12 and deletes the key. Then the reader stores 10
  - Fix 1: store a version number with each value, and refuse a value with an older version
  - Fix 2: a lease. The cache gives the reader a ticket on a miss, and a delete makes the ticket invalid, so the late store is refused
  - Fix 3: let the database's own list of changes trigger the deletes (called change data capture), so no code path can forget it
  - Always set a TTL, because it limits how long a wrong value can live
  Learn: [Cache consistency strategies (Redis blog)](https://redis.io/blog/cache-consistency-strategies/) — "Write-ordering races", "Multi-instance population races" and "Change data capture for database-side changes"
  Done: you can draw the classic case as two timelines, reader and writer, and show where a version number stops it.
- **Redis internals** — Interviewers like to ask what happens inside Redis. Most answers follow from one fact: a single main thread runs all commands, one after the other.
  Word: atomic — it happens completely or not at all, and nothing else runs in between
  Word: replica — a server that keeps a copy of the main one and can take over (a failover)
  - One thread makes each command atomic, but one slow command such as `KEYS *` makes everybody wait
  - Saving to disk: RDB is a snapshot from time to time, AOF is a log of every write
  - The replica gets its copy a moment later, so a failover can lose writes that were already confirmed
  - A cluster splits the keys over 16,384 slots. A command with several keys works only if they share one slot
  Learn: [Redis (Hello Interview)](https://www.hellointerview.com/learn/system-design/deep-dives/redis) — "Redis Basics", with its part "Infrastructure Configurations"
  Done: you can answer: "Is anything lost when the main Redis server dies?" Name the replica, RDB and AOF in your answer.

### Build
- **Cause and cure a stampede** — You let 200 threads read one key, watch the database calls explode when it expires, and then fix it twice. A dictionary is enough as the cache, so you don't need Redis.
  1. Write `load_from_db()`. It adds 1 to a counter (protect it with a `threading.Lock`), sleeps for 0.2 seconds, and returns a value.
  2. Write `get()` with cache-aside, and store the value together with an expiry time one second ahead.
  3. Start 200 threads that call `get()` for 10 seconds, with a pause of 0.02 seconds between calls. Save how long each call took. Count the database calls per expiry.
  4. Version 2, single-flight: take a lock before loading. After you get the lock, look in the cache again, because another thread may have filled it.
  5. Version 3, stale-while-revalidate: if the value has expired, start one background thread that loads the new one, and return the old value at once.
  6. For each version, sort the saved times and take the value that 99% of the calls stay under. This is the p99 latency.
  Done: a table with database calls per expiry and p99 latency for all three. Expect about 200, 1 and 1 calls, and a p99 of about 200 ms, 200 ms and under 1 ms. You can say why version 2 still has slow calls.

### Prove
- Q: Redis goes down at peak with a 98% hit ratio. How does the system survive?
  A: Normally only 2% of the reads reach the database, so now it would get fifty times more. Don't let them all through. Limit how many database loads may run at once, switch off less important features, and serve old copies from the app's memory. Have a Redis replica ready to take over, and let traffic back slowly while the new cache fills.
- Q: How do you find and fix a hot key?
  A: One shard has a high CPU or network load while the others are calm. Look at a sample of its commands, or use the hot-key report of Redis. First add a short cache in the memory of the app servers. If that isn't enough, store several copies under different names and read a random one. Writes then cost more.
- Q: Is a Redis lock enough to prevent double loading?
  A: For a stampede, yes. If the lock fails once, the value is loaded twice, which does no harm. Use `SET` with `NX` (only if it doesn't exist) and an expiry time, so that a crashed holder doesn't block the others. For money it is not enough. There you need a rule in the database, or fencing: a number that goes up with each lock, so that storage can refuse an old holder.

### Read
- [Scaling Memcache at Facebook](https://www.usenix.org/conference/nsdi13/technical-sessions/presentation/nishtala) — the famous paper about leases and stampedes. There is a video of the talk as well
- [Redis persistence](https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/) — RDB and AOF, with the advantages of each
- [Redis cluster specification](https://redis.io/docs/latest/operate/oss_and_stack/reference/cluster-spec/) — slots and failover in full detail. Only for looking things up

## Day 9: CDN, Blob Storage and Presigned Uploads
Goal: Let users upload and download large files without sending the bytes through your app servers, and control how long a CDN keeps its copies.
Time: 65 minutes

### Learn
- **How a CDN serves a request** — A user in Delhi asks for a picture, and a CDN server nearby answers. If that server doesn't have the picture yet, it fetches it from you once and keeps it for the next user.
  Word: edge — a CDN server near the user
  Word: origin — your own server or storage, where the original file lives
  - On a hit the edge answers at once. On a miss it goes to the origin and stores a copy
  - Pull: the CDN fetches a file when somebody first asks. Push: you upload it before that
  - Origin shield: one more cache between the edges and the origin. When 300 edges miss a new video together, the origin gets about one request instead of 300
  Learn: [Content delivery networks (web.dev)](https://web.dev/articles/content-delivery-networks) — "Overview", then "Performance" under "Choosing a CDN". The shield is described there as tiered caching
  Done: you can describe the way of the first and of the second request for the same picture, and say what the shield changes.
- **Cache keys and headers** — You steer browsers and CDNs with a few HTTP headers. The other half is the cache key: it decides which requests get the same copy.
  Word: cache key — the name under which a copy is stored, usually the URL
  Word: ETag — a version mark for a file. The browser asks "is it still this version?", and the server answers 304, "yes", without sending the file again
  - `max-age=60` in `Cache-Control` means: keep it for 60 seconds. `s-maxage` does the same, but only for shared caches such as a CDN
  - Too much in the key: `?utm_source=mail` creates a second copy of the same page, and the hit ratio falls
  - Too little in the key: if the user or the language is missing, one person may see another person's private page
  Learn: [HTTP caching (MDN)](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Caching) — "Fresh and stale based on age", "Vary" and "ETag/If-None-Match"
  Done: you can choose the header and the key for a logo, for a news page in two languages, and for a page with a user's orders.
- **Versioned URLs over purging** — You publish new code, but browsers still have the old file. You can't delete it on a million computers. So don't change a file: give the new version a new name.
  Word: purge — tell the CDN to delete its copy
  - Put a fingerprint of the content into the name: `app.3f9a.js`. New content means a new name
  - Such a file never changes, so it may be kept for a year: `max-age=31536000, immutable`
  - Why purging is worse: it takes time, it may be limited, and it can't reach browsers
  - The HTML page that names these files keeps its URL, so let caches keep it only for a very short time
  Learn: [HTTP caching (MDN)](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Caching) — in "Common caching patterns": "Cache Busting" and "Main resources"
  Done: you can explain what a returning visitor's browser loads after you publish new code, and what it takes from its cache.
- **Object storage model** — Object storage, such as Amazon S3, is a huge store for files. You give it a name and get the file back. It is cheap, and it almost never loses data.
  Word: bucket — a container for files, with its own name
  Word: metadata — data about a file, such as name, owner and size
  - It is one flat list from name to file. You can't change the middle of a file, only upload it again
  - It answers more slowly than a disk in the server
  - On S3, after a successful write every read sees the new file (strong consistency)
  - Keep the file here, and only its name and metadata in the database
  - A common mistake: pictures inside database rows. Backups become huge, and the pictures push useful rows out of memory
  Learn: [What is Amazon S3? (AWS docs)](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html) — "How Amazon S3 works" (Buckets, Objects, Keys) and "Amazon S3 data consistency model"
  Done: you can say for a photo app what goes into the bucket and what goes into the database.
- **Presigned and multipart upload** — A 5 GB video shouldn't pass through your app servers. Your API only checks the user and hands out a special link. The phone or browser then uploads straight to storage.
  Word: presigned URL — a signed link that allows one certain upload for a few minutes
  Word: multipart upload — a large file sent in many parts
  - Parts can be uploaded at the same time, and only the failed ones are sent again
  - Don't trust the client when it says "finished". Wait for the message from storage itself
  - Then check size and type, scan for viruses, and only then mark the file as ready
  Learn: [Design Dropbox (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/dropbox) — "Great Solution: Upload File Directly to Blob Storage" and "1) How can you support large files?"
  Done: you can explain the steps from "user picks a file" to "others can see it", and say which of them touch your servers.

### Build
- **Design an upload flow** — A drawing of a 5 GB video upload, with an answer for everything that can go wrong. Interviewers ask for exactly this in YouTube, Dropbox and Instagram questions.
  1. On paper or on the free site excalidraw.com, draw four columns: client, API, storage, and worker (a program that does jobs in the background).
  2. Draw the arrows in order: the API creates a database row with the status PENDING, the API signs links for 50 parts of 100 MB, the client uploads them, and the client tells storage to put the parts together.
  3. Continue: storage sends an event ("new file"), the worker scans the file, and the row gets the status READY.
  4. Next to every arrow, write what happens if it fails, and what happens if it runs twice.
  5. Add the cleaning: a job that removes PENDING rows older than one day, and a storage rule that deletes parts of unfinished uploads.
  6. Mark where the file is private and the first moment when it becomes public.
  Done: every arrow has both answers. No file without a row, and no row without a file, can stay forever, and no file is public before its scan.

### Prove
- Q: How do you deliver private files through a CDN?
  A: Keep the bucket private, and allow only the CDN to read from it. Your app checks if the user may see the file, then gives them a signed URL or cookie that is valid for a short time. The edge checks the signature. So the file can still be cached near the user, but only people with a valid link get it.
- Q: What if a client gets a presigned URL and never uploads?
  A: The row in the database stays PENDING. Let the URL expire after minutes, and run a job that removes old PENDING rows. Also set a storage rule that deletes unfinished multipart uploads. Their parts are not visible in the normal file list, but you pay for them.
- Q: The CDN hit ratio is only 40% for images. What do you check?
  A: Start with the cache key. Query parameters, cookies or a `Vary` header may split the same image into many copies. Then look for a missing or very short `Cache-Control`, too many image sizes, and many old pictures that hardly anyone opens. Clean up the key, allow only a few sizes, and add an origin shield.

### Read
- [Multipart upload overview (AWS docs)](https://docs.aws.amazon.com/AmazonS3/latest/userguide/mpuoverview.html) — how the parts work, and why unfinished uploads cost money
- [Uploading objects with presigned URLs (AWS docs)](https://docs.aws.amazon.com/AmazonS3/latest/userguide/PresignedUrlUploadObject.html) — the official steps, with a Python example

## Day 10: Rate Limiting Algorithms
Goal: Write the main rate limiting methods yourself, and say for each how many requests it lets through at once and how much memory it needs.
Time: 65 minutes

### Learn
- **Fixed window** — A rate limiter enforces a rule such as "at most 100 requests per minute for each user". The simplest way is one counter per user that starts again at zero every minute.
  Word: rate limit — the most requests that one client may send in a certain time
  - It is cheap: one number per user, which can delete itself after a minute
  - The weak spot: 100 requests at 11:59:59 and 100 more at 12:00:00 are both allowed. That is double the limit within two seconds
  - Good enough for a daily limit, not good enough to protect a weak service
  Learn: [How Rate Limiting Works (freeCodeCamp)](https://www.freecodecamp.org/news/how-rate-limiting-works-token-bucket-leaky-bucket-and-sliding-window-explained/) — "1. Fixed Window Counter" with "The Boundary Problem"
  Done: you can draw a timeline that shows how a user gets 200 requests through a limit of 100 per minute.
- **Sliding window log and counter** — Instead of starting again every minute, always look back over the last 60 seconds. The log does this exactly. The counter estimates it with only two numbers.
  - The log stores the time of every request and counts those from the last 60 seconds. It is exact, but a limit of 10,000 means up to 10,000 stored times per user
  - The counter keeps the count of this minute and of the last one. The estimate is: this minute + last minute × the share of the last minute that still counts
  - An example: 15 seconds into the minute, 75% of the last one still counts. With 80 then and 30 now, that is 80 × 0.75 + 30 = 90
  - It assumes that last minute's requests were spread evenly. That is usually close enough, so this is often the best default
  Learn: [How Rate Limiting Works (freeCodeCamp)](https://www.freecodecamp.org/news/how-rate-limiting-works-token-bucket-leaky-bucket-and-sliding-window-explained/) — "2. Sliding Window"
  Done: you can calculate the estimate 30 seconds into the minute, with 60 requests in the last minute and 50 now: 80.
- **Token bucket** — Picture a bucket with room for 50 coins. Every request takes one coin. Ten new coins fall in each second until the bucket is full. No coin, no request.
  Word: token — one coin in this picture, the permission for one request
  - Two settings: the size of the bucket (the biggest burst) and the refill rate (the average over a long time)
  - A quiet client saves tokens and may then send a burst. That suits real users, who load a page and then read
  - You store only two values, the number of tokens and the time of the last request. Calculate the new tokens when the next request comes
  - An expensive request can cost more tokens, for example 5 for a search
  Learn: [Visualizing algorithms for rate limiting (smudge.ai)](https://smudge.ai/blog/ratelimit-algorithms) — "Token buckets". You can click and send requests yourself
  Done: you can say how many tokens the bucket above has 3 seconds after it was emptied (30), and when it is full again (after 5 seconds).
- **Leaky bucket** — Picture a bucket with a hole in the bottom. Requests pour in at the top at any speed, and leave through the hole at one steady speed.
  - It is a queue: requests wait in line and are handled at a fixed rate, such as 10 per second. When the queue is full, new ones are refused
  - It is good when the system behind it can't take bursts, such as an old payment system
  - The price is waiting time, and old requests in the line hold up new ones
  - Say the difference aloud: a token bucket limits the average but allows bursts, a leaky bucket makes the output steady
  Learn: [Design A Rate Limiter (ByteByteGo)](https://bytebytego.com/courses/system-design-interview/design-a-rate-limiter) — "Leaking bucket algorithm", then "Token bucket algorithm" to compare
  Done: you can say which bucket you would put in front of a public API, and which in front of a printer that prints one page per second.
- **Limit keys and responses** — Two decisions are left: whom do you count, and what do you tell a client that is over the limit?
  Word: API key — a secret code that shows which customer sends the request
  - Counting by IP address alone is a problem: a whole office or mobile network can share one, and attackers keep changing theirs
  - So combine several limits: per user, per API key, per IP address and per endpoint
  - Answer 429 with `Retry-After`, so that good clients know how long to wait
  - Decide what happens when the limiter itself is down. Fail open lets everybody in, which suits a news page. Fail closed lets nobody in, which suits a login
  Learn: [Design a Rate Limiter (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/distributed-rate-limiter) — "3) When limits are exceeded, reject requests with HTTP 429 and helpful headers" and "2) How do we ensure high availability and fault tolerance?"
  Done: you can write the limits for a login page, and say why an IP limit alone isn't enough there.

### Build
- **Four limiters, one test** — You write four small limiters and send the same requests to all of them. The clock is a function that you pass in, so a two-minute test runs in a moment.
  1. Give each limiter a class with `__init__(self, limit, window, now)` and `allow(self)`. `now` is a function that returns the time. In tests it returns a number that you set yourself.
  2. Write the fixed window and the sliding log. For the log, use `collections.deque` and remove old times from the left.
  3. Write the sliding counter and the token bucket, each with only two or three stored numbers. For the bucket use size 100 and a refill of 100 ÷ 60 tokens per second.
  4. Test A, a burst across the minute: 200 requests in second 59, and 200 more in second 60. The limit is 100 per 60 seconds.
  5. Test B, steady traffic exactly at the limit: one request every 0.6 seconds for ten minutes.
  6. Test C: the burst from test A, then ten requests per second for two more minutes.
  7. For every test, find the most accepted requests in any span of 60 seconds. Measure the stored bytes per user with `sys.getsizeof` (for the log, add the size of every stored time).
  Done: a table with accepted requests and bytes for all four. In test A the fixed window lets 200 through and the others about 100. In test B all accept nearly everything. In test C only the log stays at 100, and you can say why the token bucket gets close to 200 (100 saved, plus 100 refilled).

### Prove
- Q: A partner needs bursts of 50 requests but at most 10 per second on average. What do you choose?
  A: A token bucket with room for 50 tokens and a refill of 10 per second. A quiet partner saves up to 50 tokens, can send 50 requests at once, and then continues at 10 per second. A fixed window can't express both numbers, and it lets double the limit through at the edge of a window.
- Q: Why does a naive read-then-write limiter in Redis fail?
  A: Two servers may both read 99, both decide "allowed", and both write 100. So one request too many gets in, and under heavy traffic many more. Checking and counting must be one atomic step. Use the Redis command `INCR`, or a small Lua script, which Redis runs without letting other commands in between.
- Q: Rate limiting versus load shedding: what is the difference?
  A: Rate limiting is a rule per client, and it applies even when the servers are fine. It is about fairness and abuse. Load shedding means refusing work because the server is overloaded right now, no matter who sent it, with the least important work first. You need both, because many well-behaved clients together can still be too much.

### Read
- [Scaling your API with rate limiters (Stripe)](https://stripe.com/blog/rate-limiters) — the four kinds of limiters that a payment company really uses
- [How we built rate limiting (Cloudflare)](https://blog.cloudflare.com/counting-things-a-lot-of-different-things/) — "Sliding windows to the rescue" shows how good the estimate is on real traffic

## Day 11: Resilience - Timeouts, Retries and Containing Failure
Goal: Add timeouts, retries, circuit breakers and load shedding, so that one slow service can't take down the whole system.
Time: 70 minutes

### Learn
- **Timeouts and deadlines** — Your service asks another one and gets no answer. Without a time limit it waits forever, and every waiting request holds a thread and a connection. Soon your service hangs too.
  Word: timeout — the longest time you are willing to wait for one call
  Word: deadline — the moment when the answer is no longer useful, passed along from service to service
  Word: p99.9 — the time that 999 of 1,000 calls stay under
  - Set two limits: one for connecting, one for the whole answer
  - Choose them from measurements: a little above the p99.9 of the healthy service. Then only about one in 1,000 good calls is cut off
  - Pass the remaining time along: if the user waits 1 second and 800 ms are used, the next service gets 200 ms and stops after that
  Learn: [Timeouts, retries, and backoff with jitter (Amazon)](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/) — the part "Timeouts"
  Done: you can explain how one hanging service stops a healthy one, and calculate what is left of a 1 second budget after calls of 300 ms and 450 ms (250 ms).
- **Retries, backoff and jitter** — Many errors are gone a moment later, so trying again helps. But when a service is down and every client tries again at once, the retries keep it down.
  Word: backoff — wait longer after every failed try, for example 1, 2, then 4 seconds, up to a maximum
  Word: retry budget — an upper limit for retries, for example 10% on top of the normal requests
  - Retry only errors that can go away by themselves, and only idempotent requests
  - Full jitter: wait a random time between 0 and the current backoff. Otherwise all clients come back at the same moment
  - The multiplying trap: four services in a chain, each trying 3 times, can make 3 × 3 × 3 × 3 = 81 calls to the last one. So retry in one place only
  Learn: [Retries (Encore)](https://encore.dev/blog/retries) — from "Retrying with a delay" to "Jitter". You can watch the requests move
  Done: you can explain to a friend why "just try again three times" is dangerous, and name three rules that make it safe.
- **Circuit breaker** — A fuse cuts the power before the house burns. A circuit breaker does the same for calls: after many errors, it stops calling the broken service for a while.
  - Three states. Closed: calls go through. Open: calls fail at once. Half-open: after a pause, a few test calls go through
  - It protects you, because no thread waits for a dead service. It also gives that service time to recover
  - Example settings: open when half of the last 20 calls failed, test again after 30 seconds
  - The danger: one breaker for a service with many shards. One broken shard then blocks all of them, so use one breaker per shard
  Learn: [Circuit Breaker (Martin Fowler)](https://martinfowler.com/bliki/CircuitBreaker.html) — the text and the state diagram. You can skip the Ruby code
  Done: you can draw the three states, with an arrow and a reason for each change.
- **Bulkheads** — A ship has walls inside (bulkheads), so that one hole doesn't sink it. Do the same with your service: give each service it depends on its own small number of slots.
  - An example: product recommendations may use at most 20 threads. If they hang, those 20 are stuck, but checkout goes on
  - The price: some slots are empty most of the time
  - Separate important traffic from the rest, such as customers from nightly jobs
  - You can also give customers different groups of servers, so that one customer's problem reaches only a few others
  Learn: [Bulkhead pattern (Microsoft)](https://learn.microsoft.com/en-us/azure/architecture/patterns/bulkhead) — "Context and problem" and "Solution"
  Done: you can divide 100 threads between checkout, search and recommendations, and say what a user sees when recommendations hang.
- **Load shedding and fallbacks** — A full restaurant turns guests away at the door. That is better than taking every order and serving nobody in time. An overloaded server should do the same.
  Word: load shedding — refusing some requests so that the others are finished in time
  Word: fallback — a simpler answer for when the real one isn't available, such as a saved list
  - Refuse early and cheaply, with a 503, before any real work is done
  - Refuse the least important requests first: recommendations before payments
  - Drop requests whose deadline has passed, because nobody is waiting for them any more
  - Use your fallback now and then. One that never runs in normal times often fails when you need it
  Learn: [Addressing Cascading Failures (Google SRE Book)](https://sre.google/sre-book/addressing-cascading-failures/) — only "Load Shedding and Graceful Degradation"
  Done: you can list what an online shop should switch off first, second and never when it is overloaded.

### Build
- **Retry storm simulation** — You let a server fail for 5 seconds, and see how the way clients retry decides what happens next. It is one Python loop, without a real server.
  1. The loop runs over 200 seconds. In every second 90 new requests arrive. The server accepts up to 100 per second, but none in seconds 20 to 24. All others fail at once.
  2. Keep the retries in a `defaultdict(list)`: the second in which a request comes back, and how often it has been tried.
  3. In each second, put the new requests and the returning ones together, shuffle them, and note how many there are. This is the load. After its 4th failed try, a request is lost.
  4. Write four rules for a failed request: never retry; retry in the next second; retry after 1, 2, then 4 seconds; and a random wait from 1 to 1, 2, then 4 seconds with a budget of 9 retries per second.
  5. For each rule, make a table of the load for seconds 18 to 60. Then add the highest load, the lost requests, and how many seconds after the outage something still failed.
  6. Write down what surprised you.
  Done: you can state the highest load and the recovery time for all four. Expect a highest load of about 90, 360, 290 and 100, and about 0, 11, 19 and 0 seconds. Backoff alone lowers the peak, but only the budget keeps the load near 100. You also name its price: more lost requests.

### Prove
- Q: The dependency recovered but your system stays down. Why?
  A: The first cause is gone, but the retries and the old requests in the queues keep the load above what the servers can do. So calls still time out, and that creates more retries. This is called a metastable failure. Break the circle: refuse some load, throw away old requests in the queue, switch retries off or open the breakers. Then let traffic back in slowly.
- Q: How do you choose a timeout for a call with p50 of 20 ms and p99.9 of 300 ms?
  A: Half of the calls take less than 20 ms, and 999 of 1,000 less than 300 ms. So start a little above 300 ms, if the user's total time allows it. If it doesn't, accept more failed calls, or send a second copy to another server (hedging, tomorrow's topic). Don't trust the default of a library, because it may be "no limit".
- Q: When should you not retry?
  A: When the error is permanent, such as 400 or 403. When the request isn't idempotent and has no key. When there is no time left before the deadline. When the server says that it is overloaded and doesn't tell you how long to wait. And when another layer already retries.

### Read
- [Using load shedding to avoid overload (Amazon)](https://aws.amazon.com/builders-library/using-load-shedding-to-avoid-overload/) — why an overloaded server finishes less work, with experience from real services
- [Metastable Failures in Distributed Systems (PDF)](https://sigops.org/s/conferences/hotos/2021/papers/hotos21-s11-bronson.pdf) — a short research paper on systems that stay down after the cause is gone. Advanced

## Day 12: Percentiles, Little's Law and Tail Latency
Goal: Predict how a service behaves when its load rises, and explain why the slowest 1% of requests matters more than the average.
Time: 65 minutes

### Learn
- **Percentiles, not averages** — If 98 requests take 50 ms and 2 take 5 seconds, the average is 149 ms. No user ever saw 149 ms. Percentiles tell you what users really get.
  Word: percentile — p99 = 800 ms means: 99 of 100 requests are faster, and 1 takes at least that long. p50 is the middle
  Word: tail latency — the time of the slowest few requests, such as p99
  Word: histogram — counts per group: how many requests took 0 to 10 ms, how many 10 to 20 ms, and so on
  - Your most active users meet the slow 1% most often, because they send the most requests
  - You can't average the p99 of several servers. Add up their histograms, then calculate the p99 from the sum
  - Measure in the user's app as well. The server's clock starts when it begins to work, so it misses the waiting before that
  Learn: [Service Level Objectives (Google SRE Book)](https://sre.google/sre-book/service-level-objectives/) — only "Aggregation"
  Done: you can explain why "our average is 50 ms" may hide a problem, and why averaging two p99 values is wrong.
- **Little's law** — Two customers enter a shop every minute, and each stays 10 minutes. So about 20 are inside. That is the whole law, and it works for servers too.
  - The formula is L = λ × W: number inside = arrivals per second × seconds that each one stays (λ is the Greek letter lambda)
  - An example: 500 requests per second × 0.2 seconds = 100 requests in work at the same time
  - Use it to choose the number of threads, connections and workers. The pool formula of day 5 was this law
  - It finds hidden waiting: if traffic is the same but the number inside grows, each request takes longer
  - It only works when the system is stable, which means that as much leaves as comes in
  Learn: [The simple scalability equation (Vlad Mihalcea)](https://vladmihalcea.com/the-simple-scalability-equation/) — "What’s in it for us?", "A real life example" and "A provisioning example"
  Done: you can calculate the requests in work for 2,000 requests per second at 50 ms each: 100.
- **Queueing near full load** — A server that is busy 95% of the time sounds well used. But requests don't arrive evenly, so at 95% nearly everybody waits, and the queue gets long.
  Word: utilisation — the share of time a server is busy, written ρ (the Greek letter rho)
  - The rule for one simple server: the average wait is ρ ÷ (1 - ρ) times the work time
  - If one request takes 10 ms of work, the average wait is 10 ms at 50%, 90 ms at 90%, and 190 ms at 95%
  - So latency shoots up long before you reach 100%
  - Keep room free, and more of it when traffic comes in bursts. Planning for 95% CPU to save money is a classic mistake
  Learn: [The most important thing to understand about queues (Dan Slimmon)](https://blog.danslimmon.com/2016/08/26/the-most-important-thing-to-understand-about-queues/) — the whole post, above all "What about 90%?"
  Done: you can draw the curve of waiting time against utilisation, and mark where you would stop adding load.
- **Fan-out amplifies the tail** — A search page asks 100 servers at once, and has to wait for the slowest one. Each server is slow only 1% of the time, and still most pages are slow.
  Word: fan-out — one request that starts many others at the same time
  - The chance that all 100 are fast is 0.99 multiplied by itself 100 times, which is about 37%. So about 63% of the pages meet a slow server
  - With a fan-out of 10 it is about 10%
  - What helps: ask fewer servers, show the page without the late parts after a deadline, or make each service steadier
  Learn: [Tail Latency Might Matter More Than You Think (Marc Brooker)](https://brooker.co.za/blog/2021/04/19/latency.html) — the introduction and "Parallel Calls"
  Done: you can calculate the share of slow pages for a fan-out of 10 and of 100, and name two ways to lower it.
- **Hedged requests** — Your request is taking longer than usual. Instead of only waiting, you send the same request to a second server, and use the answer that comes first.
  Word: hedge — to protect yourself with a second try, as with a second bet
  - Send the second one only after the p95 time has passed. Then only about 5% of the requests are sent twice, so the extra load is about 5%
  - Cancel the slower one as soon as you have an answer
  - Use it only for reads, or for other idempotent requests
  - Set an upper limit. If everything is slow because of too much load, hedging makes it worse
  Learn: [The Tail at Scale, a summary (Adrian Colyer)](https://blog.acolyer.org/2015/01/15/the-tail-at-scale/) — the numbered list of techniques. Begin with "Hedged requests"
  Done: you can explain why hedging helps when one server is slow, and why it hurts when all are.

### Build
- **Simulate a queue** — You build one server in Python, load it more and more, and watch the waiting time shoot up. Then you add fan-out and see the slow cases become normal.
  1. Write a function for one load value u. The time between two arrivals is `random.expovariate(u)`, and the work for each request is `random.expovariate(1)`.
  2. A request starts when it has arrived and the server is free, whichever is later. Its latency is the finish time minus the arrival time. Do this for 100,000 requests.
  3. Run it for u = 0.5, 0.7, 0.8, 0.9 and 0.95. For each, write down the mean, the p50 and the p99.
  4. Check Little's law. At every arrival, count the earlier requests that aren't finished yet, and take the average of these counts. It should be close to arrivals per time unit × mean latency.
  5. Add fan-out, with the latencies from u = 0.7. A page takes 1, 10 or 100 of them at random, and is as slow as the slowest. Do this for 20,000 pages.
  6. Write down the p99 of the page for 1, 10 and 100.
  Done: one table for the five loads and one for the fan-out, and Little's law fits within a few percent. Expect a mean of about 2, 3.3, 5, 10 and 20. The p99 of the page grows from about 15 to 20 or 25, and then to about 35.

### Prove
- Q: Average latency is 50 ms and p99 is 3 s. What could cause this?
  A: A small group of requests takes a different path: a cache miss, waiting for a lock, a pause while the program cleans up its memory (garbage collection), a new connection, a retry after a timeout, or a customer with far more data. Collect the slow requests and group them by endpoint, server and customer. Making the normal path faster won't help.
- Q: A worker takes 250 ms per job and 400 jobs arrive each second. How many workers?
  A: Little's law gives 400 × 0.25 = 100 busy workers, just to keep up. With exactly 100, the queue grows without end, because jobs don't arrive evenly. So plan for about 70% utilisation: 100 ÷ 0.7 is about 143, so take roughly 145 workers. Then check with a load test.
- Q: Why can adding more servers fail to improve p99?
  A: If everyone waits for the same thing, such as a lock in the database, one overloaded shard or a slow service, more app servers only add pressure to it. And if each request asks more servers because there are more, the chance of meeting a slow one goes up. So first find out where the requests wait.

### Read
- [The Tail at Scale (Google)](https://research.google/pubs/the-tail-at-scale/) — the famous paper behind the last two topics
- [The Fundamental Mechanism of Scaling (Marc Brooker)](https://brooker.co.za/blog/2021/01/22/cloud-scale.html) — a short post on why systems grow well only when their parts don't have to talk to each other

## Day 13: The 45-Minute Interview Framework
Goal: Lead a design interview yourself and on time, without waiting for questions, and finish with two real deep dives.
Time: 75 minutes
### Learn
- **Minutes 0-8: requirements and scale** — "Design Twitter" is far too big for 45 minutes. So first you agree with the interviewer what you will build, and how good it must be.
  Word: functional requirement — what a user can do, such as "post a message"
  Word: non-functional requirement — how well the system must do it: speed, scale, availability, how fresh the data is
  - Choose the 3 most important features, and say aloud what you leave out
  - Give every quality a number: "the timeline loads in 300 ms at p99, and a new post may appear 5 seconds late"
  - Calculate only what changes the design, as on Day 2
  - The most common mistake: ten features listed, none of them designed properly
  Learn: [Delivery Framework (Hello Interview)](https://www.hellointerview.com/learn/system-design/in-a-hurry/delivery) — read "Requirements", with its three parts
  Done: for a parking app, you can say 3 features, 3 things you leave out, and 3 qualities with numbers in four minutes.
- **Minutes 8-15: entities and API** — Next, name the main things in your system and the requests that work with them. This becomes your checklist for the rest of the interview.
  Word: entity — a main thing that the system stores, such as User, Post or Follow
  - Name 3 to 6 entities. The details of each table can wait
  - Write one or two endpoints for each feature, such as `POST /posts` and `GET /timeline?cursor=...`
  - Add pagination for lists, and an idempotency key where a repeated request would do harm (Day 4)
  - Take the user's identity from the login token, never from the request body. Anyone can write another person's ID there
  Learn: [Delivery Framework (Hello Interview)](https://www.hellointerview.com/learn/system-design/in-a-hurry/delivery) — read "Core Entities" and "API or System Interface"
  Done: you can write the entities and endpoints for a parking app, and every feature has at least one endpoint.
- **Minutes 15-28: high-level design** — Now draw the simplest system that works. Take one endpoint after another, add only the boxes it needs, and say aloud how the data flows.
  Word: high-level design — a drawing of the main parts of a system and how they talk to each other
  Word: access pattern — how data is read and written, such as "find one row by its ID" or "newest 20 posts of one user"
  - Choose the database by its access patterns, not by a famous name
  - Every box needs a reason. Don't add a cache, a queue and shards at the start because big companies have them
  - Finish a version that works before you improve any part of it
  Learn: [Delivery Framework (Hello Interview)](https://www.hellointerview.com/learn/system-design/in-a-hurry/delivery) — read "High Level Design"
  Done: you can point at any box in your drawing and name the endpoint that needs it.
- **Minutes 28-42: deep dives** — Your simple design breaks somewhere when the numbers get big. In this part you find that place and repair it. This is where you show what you know.
  Word: deep dive — a close look at one difficult part of the design
  Word: trade-off — you gain one thing and pay for it with another
  - Go back to your numbers and ask: which key is the hottest, which table the largest, which failure the worst?
  - For each problem, give two options, say what each costs, choose one, and say when you would choose the other
  - For a senior job, you suggest the topics yourself. For a junior one, the interviewer often leads
  Learn: [Delivery Framework (Hello Interview)](https://www.hellointerview.com/learn/system-design/in-a-hurry/delivery) — read "Deep Dives"
  Done: for a parking app, you can name the weakest point and give two ways to repair it, with the cost of each.
- **Signals and rescue moves** — The interviewer doesn't look for one correct drawing. They note how you split up a vague problem, how deep your knowledge goes, and how you explain and listen.
  Word: signal — something you say or do that tells the interviewer how you work
  - When you are stuck: say what you assume, solve the simple version, then ask what breaks when it grows
  - When you are corrected: treat it as new information, and change the design. Defending a mistake looks worse than making one
  - When you don't know something: say so, and think aloud
  - Keep the last 3 minutes for what can fail, what you would monitor, and what you would do next
  Learn: [System Design in a Hurry, introduction (Hello Interview)](https://www.hellointerview.com/learn/system-design/in-a-hurry/introduction) — read "Assessment"
  Done: you can name the four things that interviewers score, and one sentence for the moment when you are stuck.
### Build
- **One-page personal script** — One card with everything you want to say in every interview. You practise with it until you don't need it any more.
  1. Write the four time boxes on one page: 0-8, 8-15, 15-28 and 28-42 minutes, plus the last 3 minutes.
  2. Add the questions you always ask first, such as "Who uses it?" and "Which three features matter most?"
  3. Add five prompts for the qualities: speed, scale, availability, how fresh the data must be, and what may never be lost.
  4. Add this sentence: "I choose X over Y because Z. If W changed, I would switch."
  5. Record yourself for the first 15 minutes of "design a parking app". Your phone is enough.
  6. Listen to it, and write down three things to improve.
  Done: the card fits on one page, and you have a recording with a list of three things to improve.
### Prove
- Q: The interviewer says "design Twitter" and nothing else. What are your first two minutes?
  A: I make the problem smaller. I suggest three features: posting, following and the home timeline. I leave out search, ads and private messages, unless the interviewer wants them. Then I ask how many people use it, how late a post may appear, and how available it must be. I repeat the result aloud, so that the rest of the time goes into the hard part: building timelines for people with many followers.
- Q: How do you choose which deep dive to do?
  A: I look at the numbers we agreed on and find the part of the simple design that breaks first. That can be the highest QPS, the largest table, the data that must never be wrong, or the failure that costs the most. I say this reason aloud. If I choose something easy that doesn't matter, such as the login, it looks as if I avoid the hard part.
- Q: The interviewer challenges your database choice. How do you respond?
  A: I repeat which access patterns and requirements led to my choice, and I say what this database is bad at. Then I compare it with one real alternative on the same points. If I see that I missed a requirement, I change my decision openly. Changing for a good reason is a good sign, not a weakness.
### Read
- [A Senior Engineer's Guide to the System Design Interview (interviewing.io)](https://interviewing.io/guides/system-design-interview) — read "Green Flags, Red Flags, and other signposts" for what helps and what hurts
- [The System Design Primer](https://github.com/donnemartin/system-design-primer) — read "How to approach a system design interview question". It also has solved examples for later

## Day 14: Case Study - Design a URL Shortener
Goal: Deliver a complete design for a URL shortener in 35 minutes, including how the short codes are made and how the system answers thousands of clicks per second.
Time: 90 minutes
### Learn
- **Requirements and numbers** — A URL shortener such as Bitly turns a long web address into a short one. Whoever opens the short link is sent on to the long one.
  Word: alias — a name that the user chooses, such as `/my-shop`, instead of a random code
  - The features: create a short link, redirect, and, if wanted, an own alias and an end date
  - New links: 100 million a month is about 40 per second
  - Clicks: with 100 clicks per link, about 4,000 per second on average, and perhaps 12,000 at peak
  - Storage: 6 billion links in five years. At 500 bytes each, that is 3 TB, before copies for safety
  - What the numbers tell you: reading matters far more than writing
  Learn: [Design A URL Shortener (ByteByteGo)](https://bytebytego.com/courses/system-design-interview/design-a-url-shortener) — read "Step 1 - Understand the problem and establish design scope". It assumes 100 million links a day, so its results are larger than ours
  Done: you can calculate the four numbers on paper, without looking.
- **API and data model** — Two endpoints and one table are enough. The interesting question is which database you choose, and why a simple one is fine.
  Word: primary key — the column that identifies a row, here the short code
  Word: key-value store — a database that finds a value by its key, like a Python dictionary, such as DynamoDB
  - `POST /links` with `long_url`, and if wanted `alias` and `expires_at`, returns the code. `GET /{code}` redirects
  - The table: code (primary key), long_url, owner_id, created_at, expires_at
  - Every click needs one row by its key, so a key-value store fits well
  - PostgreSQL also manages 40 writes per second easily. Say so, instead of claiming that you need a special database
  Learn: [Design a URL Shortener Like Bitly (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/bitly) — read "Defining the Core Entities" and "The API"
  Done: you can write both endpoints and the table from memory, and give one reason for your database.
- **High-level read and write paths** — Follow one request of each kind through the system. Creating a link is rare and may take a moment. A click happens all the time and must be fast.
  Word: redirect — an answer that sends the browser on to another address. Its status code is 301 (for ever) or 302 (for now)
  - Creating: check the address, get a new code, save the row
  - Clicking: look in the cache first, then in the database, then redirect
  - With 301, browsers remember the target. You get less load, but you don't see later clicks and can't change the target
  - With 302, browsers normally ask you again. So you can count clicks, and this is the usual choice here
  - Put click events into a queue and count them later. A redirect must never wait for that
  Learn: [Design A URL Shortener (ByteByteGo)](https://bytebytego.com/courses/system-design-interview/design-a-url-shortener) — read "URL redirecting" in step 2, with the comparison of 301 and 302
  Done: you can draw both paths, and say why you choose 302.
- **Deep dive: code generation** — Every link needs a short code that no other link has. There are three common ways, and you should be able to compare them.
  Word: base62 — writing a number with 62 signs: 0-9, a-z and A-Z. Seven signs give about 3.5 trillion codes
  Word: collision — two different links get the same code
  - Hash the long address and keep the first 7 signs. Short, but collisions happen, so you must check for them
  - Random code: save it, and try again if it exists already. Simple, and hard to guess
  - Counter written in base62: never a collision. But people can guess the next code and see how many links you have
  - One counter for all servers is a bottleneck. So each server takes a block, such as 10,000 numbers, and uses it up alone
  Learn: [Design a URL Shortener Like Bitly (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/bitly) — read "1) How can we ensure short urls are unique?"
  Done: you can name one advantage and one problem of each way, and choose one with a reason.
- **Deep dive: hot links and abuse** — A celebrity posts your link, and a million people click on it within minutes. Others use short links to hide dangerous pages. A good design has an answer to both.
  - Let the CDN answer: `Cache-Control: max-age=0, s-maxage=60` keeps the redirect for 60 seconds at the edge, but not in browsers
  - Your servers don't see those clicks, so count them from the CDN's logs
  - Never cache a link for longer than it is still valid, and clear it from the caches when it is deleted
  - Keep "this code doesn't exist" in the cache for a short time too, so that people who try random codes don't reach the database
  - Check new links against lists of dangerous sites in the background. Show a warning page before a suspicious one
  Learn: [Design a URL Shortener Like Bitly (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/bitly) — read "2) How can we ensure that redirects are fast?"
  Done: you can explain what happens to a link that gets 100,000 clicks per second, from the browser to the database.
### Build
- **35-minute closed-book design** — Your first complete interview design. Use yesterday's card for the time, close all pages, and draw on paper or on a free board such as excalidraw.com.
  1. Set a timer to 35 minutes and speak aloud while you draw.
  2. Afterwards, give yourself one point for each of these: the features and what you left out, four numbers with their assumptions, both endpoints, and the table with its primary key.
  3. One point each for: the write path, the read path, and code generation with an option you rejected.
  4. One point each for: the reason for 301 or 302, a plan for hot links, counting clicks outside the redirect, and one failure for each part of the drawing.
  5. Draw the parts you missed again, without looking.
  Done: you have a score out of 11, and a second drawing with everything that was missing.
### Prove
- Q: Two users shorten the same URL. Same code or different?
  A: Different, in the normal case, because each user may want their own click numbers, end date and right to delete it. Sharing one code saves little space, and it needs an extra index on a long text column. If the interviewer wants no duplicates, I store a hash of the cleaned-up address for each user, with a unique constraint.
- Q: What if the counter service that hands out ranges is down?
  A: Each server already holds a block of codes, for example 10,000, and asks for the next block before the current one is empty. So nobody notices a short failure. If a server crashes, the rest of its block is lost, but with trillions of codes that doesn't matter. For longer failures, I run copies of the counter service.
- Q: How do you count clicks without slowing redirects?
  A: I send the redirect at once and put a small event into a queue that is stored on disk. Other programs read these events, remove duplicates by the event ID, and add up the clicks per link and minute. The numbers are a few seconds late, which is fine. If the queue is down, I keep events in memory for a short time and then drop them, because the redirect is more important.
### Read
- [Design Pastebin or Bit.ly (System Design Primer)](https://github.com/donnemartin/system-design-primer/blob/master/solutions/system_design/pastebin/README.md) — another solution with calculations. Compare it with yours after the exercise
- [Redirections in HTTP (MDN)](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Redirections) — read "Permanent redirections" and "Temporary redirections"
- [Cache-Control header (MDN)](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Cache-Control) — look up `max-age` and `s-maxage`

