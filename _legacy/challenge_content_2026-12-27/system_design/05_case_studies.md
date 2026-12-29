# Phase: Case Studies
Outcome: You can design 26 classic systems from a blank page in 35-45 minutes, and hold your ground on the two deep dives each one is famous for.

## Day 59: Design a News Feed (Twitter/X, Facebook)
Goal: Design a home timeline that loads in 200 ms even when one author has 100 million followers.
Time: 85

### Learn
- **Requirements and numbers** — Post, follow, read home timeline. Assume 200M daily users, each reading 10 times and posting 0.5 times a day: about 23k reads/s and 1.2k posts/s average, 3× at peak. Reads outnumber writes 20 to 1, so do the work at write time where possible. New posts may appear a few seconds late; posts must never vanish for their own author.
- **API and data model** — `POST /posts`, `GET /feed?cursor=`. Tables: `post(post_id, author_id, text, media_ids, created_at)`, `follow(follower_id, followee_id)` plus the reverse copy keyed by `followee_id`. The timeline cache is a Redis sorted set `feed:{user_id}` of post IDs only, trimmed to about 800. Use time-sortable IDs and cursor paging, because offsets shift as new posts arrive.
- **Flow** — Write path: save the post, publish an event, fan-out workers read follower IDs in pages and push the post ID into each active follower's list. Read path: get IDs from the cache, fetch post bodies, authors and counters in one batch each, remove blocked or deleted posts, return. Storing IDs rather than bodies makes edits and deletes cheap.
- **Deep dive: celebrity fan-out** — Pushing one post to 100M lists takes minutes and swamps the queue. Resolution: hybrid. Push for ordinary authors; for accounts above a threshold (say 100k followers) do not push, and merge their recent posts at read time from a heavily cached author timeline. Skip inactive users too, rebuilding their feed when they return. Threshold is a tuning knob, not a constant.
- **Deep dive: ranked feed** — Chronological order is a merge; ranking adds a stage. Gather about 1,000 candidates from the pushed list and celebrity pulls, score them with a model using author affinity and recent engagement, then apply diversity rules. Precompute features, give the scorer about 100 ms, and fall back to time order on timeout. Save the ranked page for a session so scrolling does not repeat items.
### Build
- **Draw it from memory in 35 minutes** — Must appear: read/write numbers, post store, follow table both ways, fan-out queue and workers, timeline cache with IDs only, hybrid celebrity path, read-time merge, batch hydration, cursor, deletes and blocks, feed rebuild for a cache miss, ranking stage with timeout, and what users see if fan-out lags.
### Prove
- Q: A user follows someone new. How does their feed change?
  A: Follow updates the graph, then an asynchronous job merges that author's recent post IDs into the cached timeline. If the author is a celebrity nothing is needed, since they are pulled at read time. On unfollow, filter at read and clean up later.
- Q: The Redis node holding a user's timeline is lost. What happens?
  A: The timeline is derived data. A replica takes over, or on a miss we rebuild by pulling recent posts from followees and merging. Protect the database during mass misses with request coalescing and a rebuild rate limit.
- Q: How do you make sure authors see their own post at once?
  A: Fan-out is asynchronous, so add the post ID to the author's own timeline synchronously, or have the client insert it locally. Read the post from the primary or a cache written at posting, avoiding replica lag.
### Read
- [Facebook: TAO, distributed data store for the social graph](https://www.usenix.org/conference/atc13/technical-sessions/presentation/bronson) — how the graph is cached
- [Twitter: The infrastructure behind Twitter: scale](https://blog.x.com/engineering/en_us/topics/infrastructure/2017/the-infrastructure-behind-twitter-scale) — real operational context
- [System Design Primer: Twitter timeline](https://github.com/donnemartin/system-design-primer/blob/master/solutions/system_design/twitter/README.md) — compare with your drawing

## Day 60: Design Instagram
Goal: Design photo upload, processing and delivery so uploads never block and images load fast worldwide.
Time: 80

### Learn
- **Requirements and numbers** — Upload photos, view profile and feed. Assume 100M photos/day at 2 MB original plus 0.5 MB of resized copies: 250 TB/day, about 90 PB/year. Views at 100 per photo mean 10 billion image loads/day, about 115k/s, so nearly all must come from a CDN. Storage and bandwidth, not database queries, dominate the cost.
- **API and data model** — `POST /uploads` returns a media ID and a presigned URL; `POST /posts` attaches the media. Tables: `media(media_id, owner_id, status, original_key, variants)`, `post(post_id, author_id, media_ids, caption, created_at)` sharded by author; `like(post_id, user_id)` with a unique key; `comment(post_id, comment_id)`. Object keys contain the media ID, never the user's filename.
- **Flow** — The client uploads straight to object storage, so app servers never carry image bytes. The storage event triggers workers: verify type and size, strip location metadata, create 4-5 sizes in a modern format such as WebP or AVIF, run safety checks, mark ready. The post becomes public only when media is ready. Images are immutable and cached for a year.
- **Deep dive: like counts on a viral post** — Updating one `like_count` row for each like serialises on a lock. Resolution: insert into `like` (unique key makes double taps harmless), emit an event, combine counts in a stream worker every second or so, and write the total to cache. Show approximate totals, but always check exactly whether this viewer has liked it.
- **Deep dive: upload reliability and cost** — On mobile networks use resumable multipart upload, retrying only failed parts, with a client-made idempotency key so a retry does not create two posts. Clean up uploads never attached with an expiry rule. For cost, move old originals to cold storage and generate rare sizes on demand at the CDN rather than storing everything.
### Build
- **Draw it from memory in 35 minutes** — Must appear: storage and bandwidth arithmetic, presigned upload, processing queue and states, variants, CDN with immutable URLs, sharding key and why, like aggregation, feed reuse from Day 59, moderation step, deletion across CDN and storage, and cold-storage tiering.
- **Working upload pipeline** — With MinIO, a queue and Pillow, build presigned upload, then a worker producing three sizes and a status change. Upload the same file twice with one idempotency key and kill the worker halfway; show that exactly one post exists and that processing finishes after restart.
### Prove
- Q: Why shard posts by author and not by post ID?
  A: The profile page lists one author's posts by time, so author sharding makes it a single-shard range read. Post-ID sharding balances better but turns profiles into scatter-gather. Very popular authors are handled by caching, since their load is reads.
- Q: A user deletes a photo. Why might others still see it, and what do you do?
  A: CDN edges and devices hold cached copies. Block it in metadata so new pages omit it, purge the CDN URLs, and delete the objects asynchronously. For private content use short-lived signed URLs, so old links stop working by themselves.
- Q: How do private accounts work with a public CDN?
  A: The app checks follower permission, then issues URLs or cookies signed with an expiry; the CDN verifies the signature at the edge. A leaked link works only until it expires, which is the accepted trade-off for cacheable content.
### Read
- [Facebook: Finding a needle in Haystack](https://www.usenix.org/conference/osdi10/finding-needle-haystack-facebooks-photo-storage) — why photo storage needed a special design
- [AWS S3: Presigned URL upload](https://docs.aws.amazon.com/AmazonS3/latest/userguide/PresignedUrlUploadObject.html) — the direct-upload mechanism

## Day 61: Design WhatsApp
Goal: Design one-to-one and group chat that delivers in order, survives offline phones and syncs several devices.
Time: 90

### Learn
- **Requirements and numbers** — One-to-one and group (up to 1,000) text chat, delivery and read marks, offline delivery, last seen. Assume 500M daily users × 40 messages = 20B/day, about 230k/s average. With 200M simultaneous connections and perhaps 200k per server, you need about 1,000 gateway servers. Never lose an accepted message; order matters within a chat only.
- **Protocol and data model** — A WebSocket carries `send(client_msg_id, chat_id, body)`, `ack`, `deliver` and `receipt`. Tables: `message(chat_id, seq, sender_id, client_msg_id, body, ts)` partitioned by `chat_id`, sorted by `seq`, with a unique `(chat_id, sender_id, client_msg_id)`; `inbox(device_id, chat_id, seq)` for undelivered items, since `seq` is only unique inside a chat; `chat_member(chat_id, user_id)`; and a session map `device_id → gateway` in Redis with a heartbeat expiry.
- **Flow** — Sender's gateway passes the message to the chat service, which assigns `seq`, stores it, then acknowledges (one tick). It looks up each recipient device's gateway and forwards it; the device acknowledges (two ticks) and the inbox entry is removed. No live session means it stays in the inbox and a push notification wakes the phone, which then syncs from its last sequence number.
- **Deep dive: ordering and duplicates** — Phone clocks are wrong, so order cannot depend on them. One owner per chat (a partition or conditional write) hands out increasing `seq` values. The client creates `client_msg_id`; after a timeout it resends, and a unique key returns the original result. Devices show a gap if `seq` jumps from 7 to 9 and ask for 8. This is at-least-once delivery plus deduplication.
- **Deep dive: gateway failure and groups** — If a gateway dies, 200k clients reconnect at once: use random back-off, spread connections, and resume from the last `seq`. Messages are safe because they are stored before delivery. Groups: save the message once, and fan out only small references per device. For end-to-end encryption, each sender uses a group key shared pairwise, so the server stores only ciphertext.
### Build
- **Draw it from memory in 35 minutes** — Must appear: connection arithmetic, gateways, session map, chat service assigning sequence, message store key, inbox, acknowledgements on each hop, push notification path, group fan-out, multi-device sync, presence, reconnect storm handling, media by object storage, and what end-to-end encryption removes (server search, moderation).
- **Chat with lossy network** — Build a WebSocket chat with two gateway processes linked by Redis and messages in Postgres. Make the client drop 20% of acknowledgements and disconnect at random. Send 1,000 messages and prove that the receiver gets each once, in order.
### Prove
- Q: Why not send presence changes to all contacts?
  A: Phones connect and disconnect constantly, so users × contacts produces more traffic than messages. Send presence only to people currently viewing that chat, wait several seconds before declaring someone offline, and fetch last seen on demand.
- Q: Two people send at the same moment. What do participants see?
  A: The chat's owner gives them different sequence numbers in arrival order, so everyone displays the same order. A sender briefly shows their own message locally and moves it if necessary after the acknowledgement. No global order across chats is promised.
- Q: How would a new linked device get history?
  A: Without end-to-end encryption, page backwards by chat and sequence. With it the server cannot read messages, so the primary phone encrypts a history bundle for the new device's key, uploads it temporarily, and the new device downloads it.
### Read
- [Signal protocol: Double Ratchet](https://signal.org/docs/specifications/doubleratchet/) — how message keys change
- [Discord: How Discord stores trillions of messages](https://discord.com/blog/how-discord-stores-trillions-of-messages) — partition keys and hot channels
- [Slack: Real-time messaging](https://slack.engineering/real-time-messaging/) — gateways and channel servers

## Day 62: Design a Notification System
Goal: Design a service that sends push, SMS and email reliably without spamming users or delaying urgent messages.
Time: 75

### Learn
- **Requirements and numbers** — Many internal teams call one API; channels are mobile push, SMS and email. Assume 500M notifications/day, about 6k/s average, with campaigns of 50M to be sent within an hour (14k/s). One-time codes must be sent in seconds. Respect user preferences, quiet hours and unsubscribe laws. Duplicates annoy; a lost security alert is worse.
- **API and data model** — `POST /notifications {idempotency_key, user_id, template_id, params, category}`. Tables: `preference(user_id, category, channel, enabled)`, `device(user_id, token, platform, last_seen)`, `notification(id, user_id, category, status)`, `delivery(notification_id, channel, provider, attempt, status)`. Producers send intent and category; the service decides the channel, so rules live in one place.
- **Flow** — API validates, removes duplicates by key and stores the request. A router checks preferences, quiet hours and frequency limits, renders the template in the user's language, then puts one job per channel on a queue. Channel workers call APNs, FCM, SMS or email providers and record the result. Provider webhooks later update delivered, bounced or opened.
- **Deep dive: priority isolation** — A 50M campaign in the same queue makes login codes wait an hour. Give transactional and marketing traffic separate queues, workers and provider quotas, not just a priority flag, since shared workers can still be busy. Expand campaigns gradually from the audience query, with a rate cap, so they can be paused halfway. Give codes a time-to-live and drop expired ones.
- **Deep dive: retries, duplicates and provider failure** — A timeout from a provider is ambiguous: it may have been sent. Retry with back-off, reuse the provider's idempotency or collapse key where offered, and admit that exactly-once delivery to a phone is impossible. Use a circuit breaker per provider and switch SMS to a second one. Remove device tokens when the provider reports them invalid.
### Build
- **Draw it from memory in 35 minutes** — Must appear: producer API with idempotency, preference check, template rendering, separate critical and bulk paths, per-channel queues and workers, provider failover, dead-letter queue, webhooks, invalid-token cleanup, frequency cap, quiet hours by time zone, campaign expansion with pause, and metrics from accepted to opened.
### Prove
- Q: How do you limit a user to three marketing messages a day across channels?
  A: Before queueing, atomically increment a Redis counter keyed by user, category group and local date, expiring after a day. If it exceeds three, drop or move to a digest. Transactional messages bypass it. Checking at the router avoids races between channel workers.
- Q: The preference changed after the message was queued. Which wins?
  A: Check preferences again just before sending, at least for marketing, because a campaign can wait in the queue for an hour. It costs one cached read per send, and prevents messaging somebody who has already unsubscribed.
- Q: How do you send at 9 am local time to users worldwide?
  A: Store each user's time zone, split the campaign into one job per zone, and schedule each at the correct UTC instant. Calculate with the time zone database rather than fixed offsets because of daylight saving. Spread each zone's sends over several minutes.
### Read
- [Firebase Cloud Messaging: Architecture](https://firebase.google.com/docs/cloud-messaging/fcm-architecture) — path of a push message
- [Apple: Sending notification requests to APNs](https://developer.apple.com/documentation/usernotifications/sending-notification-requests-to-apns) — priority, expiry and collapse ID
- [AWS Builders' Library: Timeouts, retries, and backoff with jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/) — retry rules in depth

## Day 63: Design YouTube or Netflix
Goal: Design video upload, transcoding and adaptive streaming, and explain where the money goes.
Time: 85

### Learn
- **Requirements and numbers** — Upload, process, watch on any device and network. Assume 500 hours of video uploaded per minute and 100M viewers a day × 1 hour at 5 Mbps. Average outgoing bandwidth: 100M × 3,600 s × 5 Mb / 86,400 s ≈ 21 Tbps. That number decides the design: delivery must come from caches near viewers, not from your data centre.
- **API and data model** — `POST /videos` gives a resumable upload session; `GET /videos/{id}/manifest` gives the playlist. Tables: `video(video_id, owner_id, title, status, duration)`, `rendition(video_id, codec, height, bitrate, segment_prefix)`, `watch_progress(user_id, video_id, position)`. Segments live in object storage under `video_id/rendition/segment_n`. View counts are events, never direct row updates.
- **Transcoding pipeline** — Split the original into chunks at keyframes, encode every chunk × rendition in parallel on interruptible machines, then assemble manifests. Model it as a graph of tasks: inspect, split, encode, thumbnails, captions, copyright check, publish. A failed task retries only its own chunk. Publish low resolutions first so the video is watchable sooner.
- **Deep dive: adaptive bitrate** — HLS and DASH cut video into segments of about 2-6 s in several bitrates and list them in a manifest. The player measures download speed and buffer level and picks the next segment's quality, so the server stays a plain file host. Short segments adapt faster and lower live delay, but raise request count and reduce compression efficiency.
- **Deep dive: CDN strategy and popularity** — A few videos get most views; millions get almost none. Push predicted hits to edge caches overnight (Netflix places its own appliances inside internet providers), pull the rest on demand through a mid-tier cache that shields storage. Encode popular videos in expensive codecs such as AV1, since bandwidth saved repays the compute; rare ones get a cheap encode only.
### Build
- **Draw it from memory in 35 minutes** — Must appear: bandwidth arithmetic, resumable upload, task graph with retries, renditions, object storage, manifest and segments, tiered CDN with origin shield, player logic, metadata cache, view-count stream, watch progress writes in batches, signed URLs or DRM, and cost levers.
- **Make your own stream** — Use ffmpeg to turn a short clip into three HLS renditions with 4-second segments. Serve them locally and play with hls.js. Throttle the network in browser tools and record in the network tab when the player changes quality. Compare total size for 2-second and 6-second segments.
### Prove
- Q: How does live streaming differ?
  A: There is no time to pre-encode: encode in real time, publish segments as they finish, and viewers all want the same newest one. Shorter or partial segments cut delay. The CDN must collapse simultaneous misses, or the origin gets a request per viewer.
- Q: How do you count views accurately at this scale?
  A: Clients send watch events with a session ID to a log. A stream job removes duplicates, applies the rule for a valid view, filters bots, and aggregates by video per minute. Show an approximate live number and correct it with a daily batch.
- Q: Playback starts slowly for some users. What do you check?
  A: Split start time into manifest fetch, licence, and first segments, by region, provider and device. Common causes: edge cache misses, starting at too high a bitrate, a large player bundle, or distant DNS routing. Begin at a modest quality and preload the first segment.
### Read
- [Netflix: Open Connect overview (PDF)](https://openconnect.netflix.com/Open-Connect-Overview.pdf) — caches inside internet providers
- [Apple: HTTP Live Streaming](https://developer.apple.com/documentation/http-live-streaming) — segments and playlists
- [Netflix TechBlog: Per-title encode optimization](https://netflixtechblog.com/per-title-encode-optimization-7e99442b62a2) — bitrate chosen by content

## Day 64: Design Uber
Goal: Design driver tracking and matching so one ride is never given to two drivers and matching takes seconds.
Time: 90

### Learn
- **Requirements and numbers** — Drivers share location, riders request, system matches, trip is tracked. Assume 2M online drivers sending every 4 s: 500k location writes/s. Ride requests are only about 300/s (25M/day). So location is a huge stream of short-lived data, while trips are few but precious; treat them differently instead of choosing one database for both.
- **API and data model** — `POST /rides`, `POST /rides/{id}/accept`, and a persistent connection for locations and offers. Tables: `ride(ride_id, rider_id, driver_id, status, version, pickup, fare)` in a transactional database; `driver_state(driver_id, status, cell, lat, lng, updated_at)` in memory with a 15 s expiry; location history goes to a log, then cheap storage.
- **Flow** — Locations enter through gateways to a location service sharded by city or map cell. A request computes the pickup's H3 cell (hexagon grid), gathers free drivers in it and neighbouring rings, calculates road travel time for about 20 of them, ranks, then offers. Acceptance changes ride state; both phones receive updates through their connections.
- **Deep dive: no double assignment** — Two requests may choose the same driver. Take a short lease: atomically set the driver from `available` to `offered(ride_id)` with a 10 s expiry; only one request succeeds. Acceptance is a conditional update, `WHERE status='offered' AND version=?`. If the offer expires, the next candidate is asked. The lease lives in memory and can be lost, so the database is final: a unique index on `driver_id` over active rides stops one driver accepting two.
- **Deep dive: better matching and surge** — Choosing the nearest driver immediately is greedy: a slightly longer wait can lower total pickup time. Gather requests in a cell for about two seconds and solve the assignment as a group. For surge, count demand and supply per cell in a stream over a few minutes, smooth it, and lock the price shown at request so it cannot change at checkout.
### Build
- **Draw it from memory in 35 minutes** — Must appear: 500k/s arithmetic, location gateways, in-memory cell index with expiry, neighbour search, travel-time service, offer lease, ride state machine, conditional updates, trip events log, surge stream, payment after the trip, city-level partitioning, and behaviour when a phone loses signal.
- **Matching simulator** — In Python simulate 5,000 drivers and 500 simultaneous requests using H3 cells and Redis. Compare nearest-first with two-second batched assignment (`scipy.optimize.linear_sum_assignment`) on average pickup distance. Run requests in parallel and assert no driver ever holds two rides.
### Prove
- Q: Why not store driver locations in PostGIS?
  A: 500k updates/s of values that expire in seconds would generate massive index churn, log volume and vacuum work, for data that needs no durability. Memory with an expiry fits. If a node is lost, drivers report again within four seconds.
- Q: What if a city-centre cell has 5,000 drivers?
  A: Split hot areas with finer cells and shard by cell instead of whole city. For a query, begin with the pickup cell, add rings until there are enough candidates, and cap at about 20 before the costly travel-time call.
- Q: The driver's app crashes mid-trip. What happens?
  A: The trip state is on the server, so nothing is lost. The app reconnects, fetches the active ride and continues. Buffered locations upload with timestamps. The fare uses the server record and fills gaps by matching to roads; a timer alerts support if silence continues.
### Read
- [Uber: H3, hexagonal hierarchical spatial index](https://www.uber.com/blog/h3/) — why hexagons
- [H3 documentation](https://h3geo.org/docs/) — cells, rings and resolutions
- [Lyft Engineering: Matchmaking in Lyft Line](https://eng.lyft.com/matchmaking-in-lyft-line-9c2635fe62c4) — evolution of batched matching

## Day 65: Design Yelp (Proximity Service)
Goal: Design "restaurants near me" over 200 million places and justify the geospatial index you select.
Time: 75

### Learn
- **Requirements and numbers** — Find places by location, radius and category; view details; write reviews. Assume 200M places, 100M daily users × 5 searches = 5,800/s, 20k/s peak. Places change rarely, perhaps a few per second. This is the opposite of Uber: a read-heavy, almost static index that can be replicated and cached freely.
- **API and data model** — `GET /search?lat&lng&radius&category&cursor`. Tables: `business(id, name, lat, lng, geohash, category, rating_sum, rating_count)`, `review(business_id, review_id, user_id, stars, text)` with a unique key on (business, user). The index `(geohash_prefix, business_id)` fits in memory: 200M × roughly 50 bytes = 10 GB, so each replica can hold everything.
- **Flow** — Convert the radius to a cell size, compute the user's cell and its 8 neighbours, read IDs, discard those outside the true distance, filter by category and open hours, rank by a blend of distance and rating, and hydrate from cache. Cache by rounded cell and category, not exact coordinates, or no two users will ever share an entry.
- **Deep dive: geohash, quadtree or S2/H3** — Geohash encodes position as a string, so a prefix is a rectangle: works in any database, but neighbours may have very different prefixes, so always query 9 cells. A quadtree splits crowded areas more, adapting to density, but is an in-memory tree to build and keep. S2 and H3 have more even cells and good libraries. Choose geohash or S2 for simplicity.
- **Deep dive: ratings and ranking** — Averages mislead: one 5-star review beats 4.8 from 900. Use a Bayesian average, blending in the global mean as if it were several extra reviews. Update sum and count in the same transaction as the review, or through an event for hot places. Pre-ranking inside dense cells avoids fetching 3,000 cafés to show 20.
### Build
- **Draw it from memory in 35 minutes** — Must appear: memory arithmetic, geo index with replicas, 9-cell lookup, exact distance filter, expansion when results are few, category and hours filter, cache key, details service, review write path, rating maths, index update by change events, and stable paging while ranking by score.
- **Index comparison** — Generate 1M points clustered around 20 cities. Compare latitude/longitude B-tree, geohash prefix with 9 cells, and PostGIS GiST for a 2 km search: rows examined and latency, in a dense and an empty area. Show one case where searching only a single geohash cell misses a nearby result.
### Prove
- Q: Why is a composite index on (lat, lng) poor?
  A: The database can use the first column's range only: all places in a thin band around the world at that latitude, then filter by longitude. Cell encodings turn two dimensions into one, keeping nearby points mostly together.
- Q: Few results in a rural area. How do you respond?
  A: Expand step by step: shorten the geohash prefix or add rings until enough candidates are found or a maximum radius is reached. Bound the number of rounds, and tell the user the area was enlarged rather than silently returning far results.
- Q: How do you show places currently open?
  A: Store weekly opening intervals with the place's time zone and compute at query time after candidate selection. Do not cache an "open" flag for long, since it changes every hour. Holiday exceptions need their own table that overrides the weekly entry.
### Read
- [Redis: Geospatial data type](https://redis.io/docs/latest/develop/data-types/geospatial/) — geohash in a sorted set
- [S2 Geometry](https://s2geometry.io/) — Google's cell system explained
- [PostGIS workshop: Spatial indexing](https://postgis.net/workshops/postgis-intro/indexing.html) — how R-tree indexes help

## Day 66: Design Ticketmaster
Goal: Sell 50,000 seats to a million waiting people without double-selling or crashing.
Time: 85

### Learn
- **Requirements and numbers** — Browse events, view seat map, hold a seat, pay. Assume 50,000 seats and 1M people arriving in the first minute, each refreshing: easily 100k requests/s, for perhaps 50k successful sales. Correctness (never sell a seat twice) beats availability for booking, while browsing can be slightly stale. State this split early.
- **API and data model** — `POST /holds {event_id, seat_ids}`, `POST /orders {hold_id, idempotency_key}`. Tables: `seat(event_id, seat_id, section, price, status, hold_id, hold_expires_at)` keyed by event and seat, `hold(hold_id, user_id, expires_at)`, `order(order_id, hold_id, status, payment_ref)` with a unique `hold_id`. Partition by event, because all contention is within one event.
- **Flow** — A static event page comes from the CDN. The user enters a waiting room and receives a signed admission token when their turn comes. Admitted users load the seat map, hold seats for about 8 minutes, pay, and get tickets. Seat status changes are pushed by SSE or refreshed every few seconds; the map is a hint, while the hold decides.
- **Deep dive: holds without double booking** — Hold in one transaction: lock the chosen seats in ID order (`SELECT … ORDER BY seat_id FOR UPDATE`), then set held where the seat is `available` or its hold has expired. If the row count differs from the request, roll back. Expiry is checked at read time, so no cleanup job is needed for correctness. A Redis lock alone is unsafe: it may vanish on failover.
- **Deep dive: the waiting room** — Admit only as many people as checkout can serve: admission rate ≈ checkout capacity / average time spent. People arriving before opening get a random order; later arrivals join behind. Position is held in a sorted set, clients poll with increasing intervals through the CDN, and the backend rejects calls without a valid token, so bots cannot skip the line by calling the API.
### Build
- **Draw it from memory in 35 minutes** — Must appear: traffic arithmetic, CDN for static parts, waiting room and token check, seat table with states, hold transaction, expiry rule, payment with idempotency, late-payment handling, ticket issue through an outbox, bot limits, per-event isolation, and the message shown when sold out.
- **Race 2,000 buyers** — In Postgres create 100 seats and launch 2,000 concurrent buyers wanting two random seats, some abandoning payment. Verify that no seat has two orders and that expired holds become available again. Remove the ordering of seat IDs and show the deadlocks that appear.
### Prove
- Q: Payment succeeds one second after the hold expired. What now?
  A: Before charging, extend the hold or move it to `paying`, which cannot expire during the payment window. If a late success still arrives, try to confirm where the seat is still free; otherwise refund automatically and tell the user.
- Q: Pessimistic or optimistic locking here?
  A: For chosen seats a conditional update is enough: short, and losers fail immediately. For "best available" many users target the same rows, so select with `FOR UPDATE SKIP LOCKED`, giving each buyer different seats rather than making them wait in line.
- Q: The database for a hot event is the bottleneck. Options?
  A: First reduce admissions, since only a few thousand buyers need to be active. Give the event its own partition or instance, serve seat maps from cache, and split by section. Selling 50k seats is a small write load once retries are removed.
### Read
- [PostgreSQL: Explicit locking](https://www.postgresql.org/docs/current/explicit-locking.html) — row locks and deadlocks
- [Cloudflare: Building Waiting Room on Workers and Durable Objects](https://blog.cloudflare.com/building-waiting-room-on-workers-and-durable-objects/) — a real queue design

## Day 67: Design Dropbox
Goal: Design file sync that uploads only what changed and never silently loses an edit.
Time: 85

### Learn
- **Requirements and numbers** — Upload, download, sync across devices, share, view versions. Assume 100M daily users, 1B file changes/day (about 12k/s), files up to 50 GB. The hard part is not storage but knowing what changed, moving few bytes over poor networks, and handling two offline edits. Metadata must be strongly consistent; content is immutable and easy to cache.
- **Blocks and data model** — Split files into blocks of about 4 MB, each named by its SHA-256 hash. Tables: `file(file_id, namespace_id, path, latest_version)`, `file_version(file_id, version, block_hashes[], size, device_id)`, `block(hash, storage_key, ref_count)`, `journal(namespace_id, seq, file_id, version)`. The journal is an ordered change list per folder space; each device remembers its last `seq`.
- **Flow** — A client watcher detects a change, hashes blocks and calls `commit(file, base_version, hashes)`. The server answers with the hashes it lacks; the client uploads just those directly to storage and commits again. The commit locks the namespace row, takes the next `seq`, checks `base_version`, and adds a version and journal row in one transaction; without the lock, `seq` 8 could appear before 7 and a device would skip 7. Other devices hold a long poll, learn there is something new, and read the journal from their last `seq`.
- **Deep dive: conflicts** — Every commit names the version it was based on. If the latest version is newer, the commit is rejected, and the client saves its edit as a "conflicted copy" next to the server's version. Never merge binary files automatically or use last-write-wins, which destroys work. This is optimistic concurrency with a human as final judge.
- **Deep dive: chunking and deduplication** — With fixed-size blocks, inserting one byte at the start shifts every block, so everything uploads again. Content-defined chunking uses a rolling hash to cut where the data matches a pattern, so only nearby chunks change; it costs more CPU. Deduplicating across users saves storage but can reveal that a file exists, so require proof of possession or deduplicate only within an account.
### Build
- **Draw it from memory in 35 minutes** — Must appear: client watcher and local database, block hashing, missing-block negotiation, direct upload, metadata transaction, journal with sequence, long poll or push, conflict copy, version restore, sharing with namespaces and permissions, garbage collection of blocks, and encryption keys.
- **Mini sync client** — In Python sync two local folders through a small server, using 4 MB blocks and a journal. Show: editing one block of a 100 MB file uploads one block; interruption resumes; two offline edits create a conflicted copy. Then insert a byte at the start and record how many blocks upload.
### Prove
- Q: When can you delete a block?
  A: When no retained version refers to it. Reference counts can drift after failures, so use mark-and-sweep: scan versions, list unreferenced blocks older than a safety period, then delete. The delay protects uploads whose commit has not yet happened. When the server tells a client it already has a block, refresh that block's age, or the sweep may delete it just before the commit.
- Q: Why separate metadata from blocks?
  A: Metadata is small, relational and needs transactions; blocks are huge, immutable and need cheap durable storage. Separation lets clients transfer content straight to object storage, scales each part independently, and makes rename or move a metadata-only operation.
- Q: A device was offline for a month. How does it catch up?
  A: It sends its last journal sequence and receives changes in pages, keeping only the final state per file to avoid downloading intermediate versions. If the journal was trimmed beyond that point, it gets a full listing and compares hashes locally.
### Read
- [Dropbox: Streaming File Synchronization](https://dropbox.tech/infrastructure/streaming-file-synchronization) — block sync in practice
- [Dropbox: Rewriting the heart of our sync engine](https://dropbox.tech/infrastructure/rewriting-the-heart-of-our-sync-engine) — why sync correctness is difficult
- [rsync algorithm technical report](https://rsync.samba.org/tech_report/) — rolling checksums explained

## Day 68: Design Google Docs
Goal: Explain how several people type in one paragraph and all end up with the same text.
Time: 90

### Learn
- **Requirements and numbers** — Real-time editing, cursors, comments, history, offline edits. Assume 50M daily users, 5M documents open at once, usually 2-3 editors, at most 100. Each editor sends a few small batches per second. The load per document is tiny, but every edit needs one agreed order, so the document is the natural unit of sharding.
- **Data model and connection** — `op(doc_id, revision, client_id, client_seq, payload, ts)` is an append-only log keyed by document and revision. `snapshot(doc_id, revision, storage_key)` is saved about every few hundred operations. Also `doc(doc_id, owner, title)` and `permission(doc_id, principal, role)`. Loading means latest snapshot plus later operations. Edits travel by WebSocket to the one server that owns the document.
- **Deep dive: operational transformation** — Text "abc": A inserts X at position 0 while B deletes position 2. If B's operation runs after A's unchanged, it deletes the wrong letter. OT shifts it to position 3. With a central server giving revision numbers, a client sends (operation, base revision), the server transforms it against everything newer, then broadcasts. The client keeps one unacknowledged batch and transforms incoming edits against it.
- **Deep dive: CRDT alternative** — Every character gets a unique ID and a reference to its left neighbour, so inserts merge in any order without a central server. Excellent for offline and peer-to-peer. Costs: extra metadata per character and markers for deleted ones, though libraries such as Yjs compress this well. Say: OT with a server for an online product; CRDT when offline or no central authority matters.
- **Ownership, failure and presence** — A lease assigns each document to one server; a router finds it. If it dies, another takes the lease with a higher epoch number, loads snapshot plus log, and clients resend unacknowledged operations, deduplicated by `(client_id, client_seq)`. Append to the durable log before broadcasting. Cursors are temporary: broadcast only, throttled, never stored.
### Build
- **Draw it from memory in 35 minutes** — Must appear: WebSocket routing by document, single owner with lease and epoch, operation log, revision numbers, transform step with a worked example, snapshots, acknowledgement and resend, cursors on a separate path, permission checks including removal while connected, version history, offline merge, and read-only viewers served separately.
- **Tiny OT editor** — Implement insert and delete of single characters with a transform function in Python. Have three simulated clients make 1,000 random concurrent edits with random delays through one server, and assert that all copies are identical at the end. Break one transform rule for equal positions and see how quickly copies differ.
### Prove
- Q: Why not lock the paragraph being edited?
  A: Locks destroy the feel of real-time writing: others wait, disconnected holders leave locks until timeout, and offline editing is impossible. Lock-based editing is reasonable for spreadsheet-like records or files with no meaningful merge, such as binary designs.
- Q: Two users insert different text at the same position. Which goes first?
  A: Any rule works if everyone applies the same one, such as server order or lower client ID first. The important property is convergence, not fairness. Consecutive characters from one user should stay together, so words are not interleaved.
- Q: 50,000 people open the same document. What changes?
  A: Only editors need the full real-time channel. Serve viewers from the snapshot plus an operation stream copied through several relay servers, batch updates to one per second, hide cursors, and cap simultaneous editors. The owning server then broadcasts to relays only.
### Read
- [Google Drive Blog: What's different about the new Google Docs: Making collaboration fast](https://drive.googleblog.com/2010/09/whats-different-about-new-google-docs.html) — the revision-based protocol, simply
- [Yjs documentation](https://docs.yjs.dev/) — a production CRDT library
- [CRDT.tech](https://crdt.tech/) — papers and implementations list

## Day 69: Mock 3: Design a Ride-Sharing Carpool Service
Goal: Apply the first ten case studies to an unseen problem under a strict 45-minute clock.
Time: 90

### Learn
- **Prompt and timing** — "Design a commuter carpool app: drivers publish tomorrow's route, riders search and reserve seats, both are notified, payment happens after the ride." No notes. Timing: 0-6 scope and numbers, 6-11 API and data, 11-23 design, 23-40 two deep dives, 40-45 failures and summary. If alone, talk aloud to a recorder the entire time.
- **Rubric out of 20** — Give 0-4 for each: requirements and numbers that influence the design; API and data model that serve every query; complete high-level flow; two deep dives with mechanisms, not product names; communication and time control. Write evidence for each score. Compare with your Day 34 and Day 50 mocks, row by row rather than only by total.
- **What to compare with afterwards** — This is not Uber: rides are planned, so there is little live location load. Expected ideas: route stored as a set of map cells for matching start and end within a detour limit; `seat_reservation` through conditional update on seats left; idempotent payment after completion; reminder jobs; cancellation rules; a review model. Reusing Uber's live matching unchanged is the trap.
### Build
- **Run, score and repair** — Do the mock, then score it from the recording, and ask an AI interviewer or friend for a second score. List three gaps, link each to an earlier day, and repeat only your weakest deep dive for ten minutes. Finish by drawing one clean final diagram and writing four trade-offs below it.
### Prove
- Q: How do you find drivers whose route passes near both the rider's start and end?
  A: Store the cells each route crosses with their order: `route_cell(cell, date, ride_id, position)`. Look up rides for cells near the start and near the end, intersect them, keep those where start comes before end, then calculate the exact detour for the few remaining.
- Q: Three riders request the last two seats. How do you stay correct?
  A: Run `UPDATE ride SET seats_left = seats_left - 1 WHERE id = ? AND seats_left > 0` in the same transaction as a unique reservation row. The third gets zero rows and an instant "full" reply. No external lock is needed.
- Q: Which part of this product would you not build first?
  A: Live tracking, dynamic pricing and automatic multi-rider route optimisation. The core value is finding and reserving a planned ride. Naming what you delay, and the signal that would bring it back, shows product judgement.
### Read
- [System Design Primer: How to approach a question](https://github.com/donnemartin/system-design-primer#how-to-approach-a-system-design-interview-question) — compare with your timing
- [Excalidraw](https://excalidraw.com/) — practise with the tool you will use

## Day 70: Design Typeahead (Search Autocomplete)
Goal: Return ten good suggestions within 100 ms of each keystroke and keep them fresh and safe.
Time: 75

### Learn
- **Requirements and numbers** — Top 10 completions for a prefix, by popularity, updated at least hourly. Assume 5B searches/day with about 6 suggestion calls each after client delay: 30B/day, 350k/s average. The entire round trip must feel instant, under 100 ms, so edge caching and in-memory lookups are necessary. Suggestions may be slightly stale; harmful ones must disappear quickly.
- **Trie with precomputed top results** — Walking a trie to a prefix takes a few steps, but gathering all words beneath "a" is slow. So store the best 10 completions at each node, turning a lookup into O(prefix length). Memory grows; limit to prefixes of about 20 characters and drop rare queries. The simpler equivalent is a key-value map `prefix → top 10`, easier to shard and cache.
- **Building pipeline** — Search logs go to a stream; count queries per hour, apply time decay so yesterday counts less, remove personal data and rare queries (a query typed by only a few people may expose someone), filter unsafe terms, compute top 10 per prefix, and publish a new immutable index version. Servers load it beside the old one and switch atomically, with instant rollback.
- **Deep dive: serving 350k/s** — Short prefixes repeat massively, so cache responses at the CDN and in the browser for several minutes. The client waits about 100 ms after typing stops, cancels old requests, and ignores late replies so results for "ne" never overwrite "new". Shard by prefix hash rather than first letter, because "s" receives far more traffic than "x"; replicate everything.
- **Deep dive: trending and personal results** — Hourly rebuilds miss breaking news. Keep a small second layer from a stream job counting the last 10 minutes, and merge both at query time, boosting sudden growth over normal volume. Keep personal history on the device or in a small per-user list and merge last, so the shared response stays cacheable. Allow for typos only when exact prefixes give too few.
### Build
- **Draw it from memory in 35 minutes** — Must appear: traffic arithmetic after debounce, CDN, prefix store and shard key, precomputed top 10, log pipeline with decay, versioned index switch, real-time layer, merge step, privacy threshold, blocklist applied at serving, personal layer, language handling, and fallback to no suggestions without breaking search.
- **Build and time it** — Load a public word-frequency or Wikipedia-title list. Implement a trie with top 10 per node and the same as a dictionary. Compare memory and p99 lookup for one-, three- and eight-letter prefixes, against a trie that collects results on demand. Add a small web page with debounce and request cancellation.
### Prove
- Q: How do you remove an offensive suggestion immediately?
  A: Do not wait for a rebuild. Servers apply a small blocklist, refreshed every few seconds, when responding, and we purge affected CDN prefixes. Store slightly more than 10 per prefix so removing one still leaves a full list. The next build excludes it permanently.
- Q: Why not use `LIKE 'pre%'` in SQL?
  A: An index does make prefix search possible, but ranking needs reading every match then sorting by popularity; short prefixes match millions. It works for a small internal tool. At this traffic, precomputing the top results is far cheaper.
- Q: Bots try to push their brand into suggestions. Defence?
  A: Count distinct users rather than raw searches, limit contribution per account and address, discount new or suspicious clients, and cap how fast a term can rise without review. Also compare against a normal baseline, so artificial spikes are held back.
### Read
- [Elasticsearch: Suggesters](https://www.elastic.co/guide/en/elasticsearch/reference/current/search-suggesters.html) — finite-state completion in practice
- [Facebook: The Life of a Typeahead Query](https://engineering.fb.com/2010/05/17/web/the-life-of-a-typeahead-query/) — latency spent step by step

## Day 71: Design a Web Crawler
Goal: Crawl a billion pages a month politely, without loops, duplicates or losing progress.
Time: 80

### Learn
- **Requirements and numbers** — Assume 1B pages/month: about 400 pages/s, 100 KB each compressed to 25 KB, so 25 TB/month and roughly 80 Mbps in. Each fetch takes about 1 s mostly waiting, so 400-1,000 concurrent requests are needed: a few asynchronous machines, not hundreds. The limit is politeness per site, not your hardware. HTML only is a sensible first scope.
- **Data model** — `url(url_hash, url, host, last_crawled, next_crawl_at, etag, content_hash, status)`, `host(host, robots_txt, robots_fetched_at, crawl_delay, next_allowed_at)`, raw pages in object storage packed in large files. Normalise URLs first: lower-case the host, drop fragments and tracking parameters, resolve relative paths. Without it the same page is crawled dozens of times.
- **Flow** — Frontier chooses a URL, the fetcher resolves DNS (cached) and downloads with size and time limits, the parser extracts text and links, content is stored, new links are normalised, checked against seen URLs, given a priority, and returned to the frontier. Each step is separated by a queue, so slow parsing cannot stop fetching. A worker crash simply returns its leased URL.
- **Deep dive: the frontier** — Two demands conflict: important pages first, but never hammer a site. Use front queues by priority feeding back queues, one per host, and a heap of hosts ordered by `next_allowed_at`. A worker takes the host at the top, fetches one URL, then reinserts it with a delay. Partition by host hash so one machine alone enforces politeness for each site.
- **Deep dive: duplicates and traps** — Billions of seen URLs: a Bloom filter (10 bits per URL gives about 1% false positives, 1.25 GB per billion) quickly answers "definitely new"; confirm the rest in the store. For copied content compare hashes; for near copies use SimHash, whose fingerprints differ in few bits. Traps such as endless calendars: cap depth, URL length and pages per host.
### Build
- **Draw it from memory in 35 minutes** — Must appear: arithmetic, seed list, frontier with priority and host queues, robots.txt cache, DNS cache, async fetchers with limits, parser, normalisation, URL and content deduplication, storage, recrawl scheduling, partitioning by host, trap defence, block on internal IP addresses, and crash recovery.
- **Polite crawler** — With asyncio build a crawler restricted to a small documentation site that allows it, or a local test site you generate with loops and duplicates. Obey robots.txt, one request per second per host, resume after being killed, and use a Bloom filter. Log a table proving the delay was never violated.
### Prove
- Q: How do you decide when to recrawl a page?
  A: Estimate its change rate from history: shorten the interval when content changed, lengthen it when not, weighted by importance. Use conditional requests with ETag or Last-Modified, so unchanged pages cost little. Sitemaps give extra hints, which should be verified.
- Q: What does a Bloom filter false positive cost here?
  A: A new URL is wrongly thought to be seen and skipped. At 1% that may be acceptable for a general crawl; for important URLs, check the real store upon a positive. It never causes a repeated crawl, since false negatives do not happen.
- Q: Many pages need JavaScript to display content. What do you do?
  A: Rendering in a headless browser costs many times more CPU and memory than a fetch. Download HTML first, detect pages with little text, and send only valuable ones to a separate rendering pool with strict time limits and isolation.
### Read
- [Google: Managing crawl budget for large sites](https://developers.google.com/search/docs/crawling-indexing/large-site-managing-crawl-budget) — politeness and priority from a real crawler
- [RFC 9309: Robots Exclusion Protocol](https://datatracker.ietf.org/doc/html/rfc9309) — rules you must follow
- [Scrapy: AutoThrottle](https://docs.scrapy.org/en/latest/topics/autothrottle.html) — per-site delay control in an open-source crawler

## Day 72: Design a Distributed Message Queue
Goal: Design a Kafka-like log from disk layout to consumer groups, and state its delivery guarantees precisely.
Time: 85

### Learn
- **Requirements and numbers** — Producers publish to topics, many independent consumer groups read, messages are kept 7 days, order per key. Assume 1M messages/s × 1 KB = 1 GB/s in; with 3 copies that is 3 GB/s of disk writes and about 1.8 PB for 7 days. Decide between queue behaviour (delete when done) and log behaviour (keep, read by offset); choose the log because of replay.
- **Storage layout** — A topic is split into partitions; each is an append-only series of segment files with a sparse index from offset to file position. Sequential writes and the operating system's page cache make disks fast; batches are compressed and sent unchanged from file to network (zero copy). Expiry deletes entire old segments, so it costs almost nothing. Metadata: `topic`, `partition(leader, replicas, epoch)`.
- **Produce and consume flow** — Producer hashes the key to a partition, batches for a few milliseconds and sends to that partition's leader. Followers copy; the message is committed when all in-sync replicas have it. Consumers pull from their offset, process, then store the new offset. In a group, each partition has one reader, so partitions set the maximum parallelism.
- **Deep dive: replication and lost data** — Acknowledging after the leader alone loses data if it dies. Waiting for all in-sync replicas is safe only with a minimum of 2; otherwise the "all" may be just the leader. A new leader must come from the in-sync set. If none are alive you choose: wait (consistent), or elect an out-of-date replica and lose messages (available). Epoch numbers stop an old leader accepting writes.
- **Deep dive: delivery and rebalancing** — Store offset before processing means at-most-once; after means at-least-once. A producer retry can duplicate, so give producers an ID and sequence number that the broker checks. Exactly-once effects outside the queue still need an idempotent consumer. When a member joins or leaves, partitions move; cooperative rebalancing moves only a few instead of stopping everyone.
### Build
- **Draw it from memory in 35 minutes** — Must appear: storage arithmetic, partitions, segments and index, batching, leader and followers, in-sync set with minimum, controller quorum for metadata, consumer groups and offsets, rebalance, retention, slow-consumer handling, hot partition answer, producer idempotence, and one sentence for each delivery guarantee.
- **Segment log in Python** — Write an append-only log with 1 MB segments, a sparse index, `append`, `read(offset, max)` and expiry by segment. Kill it in the middle of a write and recover by checking a checksum on each record. Measure throughput with fsync per message versus per batch of 500.
### Prove
- Q: Why do consumers pull instead of the broker pushing?
  A: Each consumer reads at its own speed, so a slow one just falls behind rather than being overwhelmed, and it can request efficient large batches or rewind. The downside, empty polling, is solved by long polling until a minimum amount of data arrives.
- Q: You need more partitions on a keyed topic. What breaks?
  A: The hash of a key now maps to another partition, so a key's old and new messages lie in different places and order across the change is lost. Create more partitions than needed initially, or move to a new topic with a controlled switch.
- Q: When would you choose a traditional queue such as SQS or RabbitMQ?
  A: For independent tasks needing individual acknowledgement, delays, priorities (built into RabbitMQ; SQS needs one queue per level), or per-message retry, where order and replay do not matter. In a log, one slow or poisonous message blocks its partition; in a queue other workers continue.
### Read
- [Kafka documentation: Design](https://kafka.apache.org/documentation/#design) — disk, replication and guarantees
- [Martin Kleppmann: Using logs to build a solid data infrastructure](https://www.confluent.io/blog/using-logs-to-build-a-solid-data-infrastructure-or-why-dual-writes-are-a-bad-idea/) — why the log abstraction matters
- [Kafka: a Distributed Messaging System for Log Processing (PDF)](https://notes.stephenholiday.com/Kafka.pdf) — the original paper

## Day 73: Design an Ad Click Aggregator
Goal: Count billions of clicks per ad per minute for live dashboards and exact billing.
Time: 85

### Learn
- **Requirements and numbers** — Record a click, redirect the user, show counts per ad per minute with filters, and bill correctly. Assume 10B clicks/day: 115k/s average, 500k/s peak, about 200 bytes each = 2 TB/day raw. Dashboard may lag a minute; the redirect must take tens of milliseconds; billing must be reproducible later. Two consumers with different needs suggest two paths.
- **API and data model** — `GET /click?imp_id&sig` returns a redirect. Raw event: `(click_id, imp_id, ad_id, user_id, country, event_time)`. Aggregates: `ad_minute(ad_id, minute, country, clicks, uniques)` in a columnar store sorted by `(ad_id, minute)`. Sign the impression ID so invented clicks can be refused. Keep raw events in cheap storage, as the source for any recount.
- **Flow** — Click server validates, appends to Kafka and redirects. A stream job (Flink) deduplicates by `imp_id`, assigns one-minute windows by event time, and writes sums to ClickHouse or Druid. Dashboards query minute rows and roll up to hours or days. The same raw events land in object storage, where an hourly batch recalculates the totals for billing.
- **Deep dive: exactly-once totals** — If the job crashes after writing but before saving progress, replay double counts. Resolution: the checkpoint stores Kafka offsets and window state together; output is an overwrite of `(ad_id, minute, country)` with the full total, not an increment, so replaying gives the same row. Duplicate clicks are dropped using keyed state that expires after a set time.
- **Deep dive: late events and hot ads** — A watermark says "I think I have seen everything up to time T". Close windows at the watermark, accept lateness for some minutes by re-emitting a corrected row, and leave the rest to the batch recount. A Super Bowl ad overloads its partition: split the key into `(ad_id, 0-15)`, pre-aggregate, then sum the parts in a second step.
### Build
- **Draw it from memory in 35 minutes** — Must appear: arithmetic, signed impression, fast redirect, Kafka partition key, stream job with event time and watermark, deduplication state, idempotent output, columnar store, raw archive, batch reconciliation and its difference alert, hot-key split, fraud filter, and what happens if Kafka is briefly unavailable.
- **Count with chaos** — Generate 1M clicks with 5% duplicates and 5% late by up to 3 minutes. Aggregate per minute in Python or Flink, killing the job three times. Compare with exact batch totals from the raw file. Try increments first, then overwriting totals, and show the difference.
### Prove
- Q: The stream total and batch total differ by 0.3%. What do you do?
  A: Billing uses the batch, because it sees all late events and can be rerun. Correct the dashboard rows from it. Alert if the difference exceeds an agreed limit, and break it down by lateness, duplicates and filters to find a real bug.
- Q: Should the redirect wait for Kafka to confirm?
  A: The user should not wait long. Send with a short timeout; on failure write to a local disk buffer that is forwarded later, then redirect. We risk losing a few clicks if that machine dies, which is better than breaking the advertiser's traffic.
- Q: How do you count unique users per ad per day cheaply?
  A: Exact counting needs all user IDs. Store a HyperLogLog sketch per ad and minute, a few kilobytes with roughly 1-2% error; sketches merge, so a day is the union of its minutes. For billing by unique users, calculate exactly in batch.
### Read
- [The Dataflow Model](https://research.google/pubs/the-dataflow-model-a-practical-approach-to-balancing-correctness-latency-and-cost-in-massive-scale-unbounded-out-of-order-data-processing/) — windows, watermarks and triggers
- [Apache Flink: Timely stream processing](https://nightlies.apache.org/flink/flink-docs-stable/docs/concepts/time/) — event time with diagrams
- [Uber: Real-time exactly-once ad event processing](https://www.uber.com/blog/real-time-exactly-once-ad-event-processing/) — a production version of this design

## Day 74: Design Top-K and a Leaderboard
Goal: Serve "top 100 videos this hour" and "my rank among 50 million players", knowing why they need different designs.
Time: 75

### Learn
- **Two problems, not one** — Top-K over a stream: huge number of items, only the heaviest matter, approximate is fine. Leaderboard: each player has a score and wants an exact rank and neighbours. Assume 1M view events/s for the first, and 50M players with 10k score updates/s for the second. Asking which one is meant is your first point scored.
- **Leaderboard with sorted sets** — Redis `ZADD board:{season} score user`, `ZREVRANK` for rank and `ZREVRANGE` for the top; each is O(log n) through a skip list. 50M members × roughly 100 bytes = 5 GB, which fits one node. Durable truth is `score_event(event_id, user_id, delta, ts)` plus `player_score`; Redis is rebuilt from it. Break ties by packing both into one number, score in the high digits and inverted timestamp in the low digits, kept below 2^53 because Redis scores are doubles and lose precision beyond that.
- **Exact top-K by stream** — Partition events by `video_id`, so each worker has exact counts for its own videos, keeps its local top 100 in a heap, and a merger combines the lists. Because each video belongs to one worker, the merged top 100 is exact. If instead events were spread randomly, local lists could miss a globally large item: a classic trap.
- **Deep dive: approximate counts in little memory** — Count-Min Sketch keeps several rows of counters; each item increments one per row by hashing, and its estimate is the minimum. It never underestimates, but collisions overestimate. Pair it with a heap of current leaders. Example: 5 rows × 1M counters × 8 bytes = 40 MB for any number of items. Say clearly that this is not suitable for payouts.
- **Deep dive: sliding windows and sharded ranks** — "Last hour" needs old counts to leave: keep one bucket per minute, add the newest and subtract the 61st. For a leaderboard beyond one node, shard by score range, so rank = players in higher shards + local rank. Sharding by user hash balances writes but needs every shard for a rank. For far-down players show an approximate percentile from a histogram.
### Build
- **Draw it from memory in 35 minutes** — Must appear for both systems: arithmetic, event log, partition key and why, windows with minute buckets, merge step, serving cache; then the score service with server-side validation, durable score table, sorted set, tie rule, neighbours query, season reset, rebuild procedure, and the sharding plan with its trade-off.
- **Sketch versus truth** — Generate 10M events following a skewed (Zipf) distribution over 1M items. Compare exact dictionary counts with a Count-Min Sketch plus heap: memory, and overlap of the top 100. Repeat with a flat distribution and explain in two sentences why accuracy becomes worse.
### Prove
- Q: How do you stop players submitting fake scores?
  A: Never accept a final score from the client. The game server calculates it from actions, or the client submits a replay to verify. Add plausibility limits, a unique match ID so each result counts once, and hold unusual scores for review before publishing.
- Q: Redis lost the last second of updates on failover. Fix?
  A: The score event was first stored durably, so replay events newer than the last applied event ID, setting absolute totals instead of increments. A periodic job also compares samples of the sorted set with the database and repairs differences.
- Q: How would you show the top 100 among a user's friends?
  A: Do not keep a board per user. Fetch the friend list, get their scores in one batch (`ZMSCORE`), sort in the service, and cache briefly. Few hundred friends sort in well under a millisecond; very large lists can be limited.
### Read
- [Redis: Sorted sets](https://redis.io/docs/latest/develop/data-types/sorted-sets/) — leaderboard commands and complexity
- [Count-Min Sketch interactive demo](https://florian.github.io/count-min-sketch/) — see collisions and error happen
- [Redis: Count-min sketch](https://redis.io/docs/latest/develop/data-types/probabilistic/count-min-sketch/) — a practical short version

## Day 75: Design a Payment System
Goal: Design checkout payments where a crash or a retry can never charge twice or lose money unnoticed.
Time: 90

### Learn
- **Requirements and numbers** — Take a card payment through a provider such as Stripe or Adyen, pay sellers, refund, reconcile. Assume 1M payments/day, only 12/s average and perhaps 200/s peak. Scale is not the difficulty; correctness is. Never store raw card numbers: the provider's hosted form returns a token, which keeps most card-security (PCI) rules away from your servers.
- **API and data model** — `POST /payments` with an `Idempotency-Key`. Tables: `payment(payment_id, order_id, amount_minor, currency, status, provider_ref, version)`, `idempotency(key, request_hash, response)` with a unique key, `ledger_entry(entry_id, txn_id, account_id, direction, amount_minor)`, `outbox`. Also allow only one payment per `order_id` that has not failed (a partial unique index), because a page reload may send a new key. Amounts are whole numbers in the smallest unit. Status moves one way: created, processing, succeeded or failed, then refunded.
- **Flow** — Save the payment as `processing` with its provider key, commit, then call the provider using that same key. The result may come from the reply or from a webhook; both go through one conditional state change. On success, write ledger entries and an outbox event in the same transaction. Order and email services react to the event.
- **Deep dive: the unknown result** — A timeout does not mean failure: the customer might have been charged. Never create a second attempt with a new key. Keep `processing`, retry with the same key, or query the provider by reference. A sweeper examines payments stuck for more than a few minutes. Webhooks arrive repeatedly and out of order, so verify the signature, deduplicate by event ID, and refuse backward transitions.
- **Deep dive: ledger and reconciliation** — Double-entry means every transaction has debits equal to credits, and rows are never edited; mistakes get reversing entries. Balances come from entries, so any amount can be explained. Each day compare the provider's settlement file with the ledger: present in both, only ours, only theirs, or different amount. Differences go to a queue for people. This catches the bugs every other safeguard missed.
### Build
- **Draw it from memory in 35 minutes** — Must appear: hosted card form and token, idempotency table, payment state machine, provider call outside the database transaction, webhook handler, sweeper, ledger with a worked example including the fee, outbox, seller payout, refund, reconciliation, second provider option, audit and access control, and what the customer sees while pending.
- **Unreliable provider test** — Build a fake provider that randomly times out after charging, sends webhooks twice, and sends them late or out of order. Implement payment service, ledger and sweeper in FastAPI and Postgres. Run 5,000 payments with random process kills; prove one charge per order and that total debits equal total credits.
### Prove
- Q: The same idempotency key arrives with a different amount. What do you return?
  A: An error, such as 422 or 409. Store a hash of the original request with the key and compare. Silently returning the first result hides a client bug, and processing it would break the guarantee. The client must use a new key for a new payment.
- Q: Why not hold a database transaction open while calling the provider?
  A: The call may take seconds, holding locks and a connection. And a rollback cannot undo a charge that already happened. So commit the intention first, call, then record the result in a second transaction, with a sweeper covering crashes in between.
- Q: How do you handle a partial refund for a seller already paid?
  A: Write new entries: return the customer's amount from the refund account and debit the seller's balance, which may become negative and is recovered from future payouts. Check total refunds never exceed the captured amount by locking the payment row.
### Read
- [Stripe: Designing robust and predictable APIs with idempotency](https://stripe.com/blog/idempotency) — keys and retries
- [Brandur: Implementing Stripe-like idempotency keys in Postgres](https://brandur.org/idempotency-keys) — detailed working design
- [Square: Books, an immutable double-entry accounting database](https://developer.squareup.com/blog/books-an-immutable-double-entry-accounting-database-service/) — ledger design in practice

## Day 76: Design a Digital Wallet and a Stock Exchange
Goal: Contrast moving money across shards safely with matching orders fairly in microseconds.
Time: 90

### Learn
- **Wallet requirements and model** — Transfer between users, view balance and history. Assume 1M transfers/s at peak, far beyond one database, so accounts are sharded by `account_id`. Tables: `account(account_id, balance, version)`, `transfer(transfer_id, from, to, amount, status)`, `entry(account_id, seq, transfer_id, amount)`. Rules: no negative balance, no money created or lost, every balance reproducible from entries.
- **Deep dive: cross-shard transfer** — Two-phase commit is correct, but participants block if the coordinator fails. Saga: step 1 debits the sender with a conditional update and records it; step 2 credits the receiver; steps are idempotent by `transfer_id`. If crediting is impossible, refund. Between steps money sits in an "in transit" account, so totals always match. Debit first: a delay is acceptable, creating money is not.
- **Exchange requirements and order book** — Place and cancel limit orders, match by price then time, publish prices. Per symbol keep bids and asks: price levels sorted, each a first-in-first-out queue, plus a map `order_id → node`. Matching at the best price is O(1), cancelling O(1), adding a new level O(log n). A buy at 101 against a sell at 100 trades at 100, the resting order's price.
- **Deep dive: sequencer and determinism** — One sequencer gives every incoming order a number and appends it to a replicated log. The matching engine is a single thread per symbol, reading this log, in memory, with no locks and no clock or random input. The same log always gives the same trades, so a standby replays it and takes over exactly. Parallelism comes from separating symbols, not from threads.
- **Before and after matching** — A risk check reserves the buyer's cash or the seller's shares before the order reaches the engine, or a trade may be unpayable. Trades are published as events; positions, settlement and market data are built from them outside the fast path. Candlestick charts come from a stream aggregation. Protect the engine with per-client limits and price bands that halt trading.
### Build
- **Draw both from memory in 40 minutes** — Wallet: shard key, transfer states, idempotent steps, transit account, coordinator recovery, reconciliation. Exchange: gateway, risk check, sequencer, replicated log, single-threaded engine per symbol, order book structure, standby replay, market data fan-out. End with two sentences on why one design spreads out while the other refuses to.
- **Matching engine** — In Python implement limit, market and cancel orders with price-time priority and partial fills. Feed 100,000 random orders, save the input log, replay it and verify that the trade list is byte-for-byte identical. Check that the best bid is always below the best ask.
### Prove
- Q: Why is the matching engine single-threaded?
  A: Fairness requires a strict order for each symbol, so threads would spend their time waiting for each other. One thread on in-memory data avoids locks and cache misses, processes very many orders per second, and is deterministic, which makes recovery by replay possible.
- Q: A wallet belongs to a merchant receiving 10,000 payments a second. How do you handle it?
  A: Its row is a hot spot, but credits cannot fail, so they need no immediate balance check. Append entries to several sub-accounts, or batch credits into one update per interval. Before a withdrawal, combine sub-accounts under a lock.
- Q: Where would you accept eventual consistency in a wallet?
  A: In history lists, notifications, analytics and the receiver's displayed balance, which may lag for a moment. Never in the check that a sender has sufficient money: that must read and update the authoritative account row atomically.
### Read
- [Martin Fowler: The LMAX Architecture](https://martinfowler.com/articles/lmax.html) — a single-threaded exchange explained
- [TigerBeetle documentation](https://docs.tigerbeetle.com/) — a database made for double-entry transfers
- [Uber: How LedgerStore supports trillions of indexes](https://www.uber.com/blog/how-ledgerstore-supports-trillions-of-indexes/) — immutable ledger at scale

## Day 77: Design Flash Sale Inventory
Goal: Sell 10,000 phones to 5 million shoppers at noon with no overselling and no collapse.
Time: 80

### Learn
- **Requirements and numbers** — Assume 10,000 units, 5M shoppers, and most clicks within 10 seconds: around 500k requests/s, of which 99.8% must fail. So the real design problem is refusing cheaply and early. Requirements: never oversell, one per customer, quick answer, unpaid units return to stock. Underselling by a few units briefly is acceptable; overselling is not.
- **API and data model** — `POST /sales/{id}/reserve` returns a reservation or "sold out"; `POST /orders/{reservation_id}/pay`. Tables: `sale(sale_id, sku, total, starts_at)`, `reservation(reservation_id, sale_id, user_id, status, expires_at)` with a unique `(sale_id, user_id)`, and `stock(sku, available, reserved, sold)`, whose three values always add up to the total.
- **Flow as a funnel** — CDN serves the page and countdown; the purchase button needs a token issued only at start time. Gateway limits per user and stops bots. Redis decides stock in memory. Only the 10,000 winners go into a queue, and workers create reservations in the database at a speed it can take. Losers get an answer in milliseconds without touching the database.
- **Deep dive: the atomic decrement** — "Read stock, then subtract" in two steps oversells. Use a Lua script in Redis, which runs without interruption: check that the user is not in the buyers set, stock is above zero, then subtract and add the user. The database applies its own conditional update and unique key, so a Redis failover that forgets some sales cannot cause overselling, only later refusals.
- **Deep dive: hot key and returned stock** — All traffic hits one key. A Redis node handles on the order of 100k simple operations/s, so split stock into 10-20 buckets on different nodes. A script runs on one node only, so keep a buyers set beside each bucket, choose the bucket by hashing the user ID, and try the others in a fixed order when it is empty; the database unique key catches any rare double grant; once sold out, gateways remember it locally and stop asking. Unpaid reservations expire by a delayed job that returns the unit exactly once, by moving status `pending → expired` conditionally.
### Build
- **Draw it from memory in 35 minutes** — Must appear: funnel with request numbers at each layer, start-time token, bot limits, Redis script, stock buckets, sold-out flag, queue, database constraint as final guard, reservation expiry, payment, client status polling, reconciliation of Redis with the database, isolation from the normal shop, and a pre-sale checklist.
- **Oversell it, then fix it** — Create 100 units and 20,000 concurrent attempts using Redis and Postgres. Version 1: read then write; record how many were oversold. Version 2: Lua script plus database constraint. Then flush Redis in the middle of the sale and show that the database still prevents selling more than 100.
### Prove
- Q: Why not rely only on the database row?
  A: A conditional update is correct, but all buyers lock the same row, so throughput is perhaps thousands per second and connections run out under 500k/s. Correctness stays in the database; Redis in front removes nearly all hopeless requests.
- Q: Redis said yes but the reservation message was lost. What happens?
  A: A unit appears sold with no order: underselling. Save the grant with user and time in Redis in the same script; a reconciler compares grants with database reservations after a minute and either recreates the message or returns the unit.
- Q: How do you make it fair?
  A: Raw speed favours bots. Collect entries during a short window and draw randomly, or use a queue with a random starting order. Require accounts older than the announcement, limit by payment method and address, and publish the rule, since perceived fairness matters too.
### Read
- [Redis: Scripting with Lua](https://redis.io/docs/latest/develop/programmability/eval-intro/) — atomic execution rules
- [Shopify: Surviving flashes of high-write traffic using scriptable load balancers](https://shopify.engineering/surviving-flashes-of-high-write-traffic-using-scriptable-load-balancers-part-i) — checkout throttling in practice

## Day 78: Design a Metrics and Alerting System
Goal: Design a Datadog-like platform that ingests millions of samples a second and still alerts when things are broken.
Time: 80

### Learn
- **Requirements and numbers** — Assume 100,000 hosts × 100 metrics every 10 s = 1M samples/s and 10M active series. Raw at 16 bytes each is 1.4 TB/day; compressed to about 1.5 bytes it is 130 GB/day. Writes are constant and append-only; queries are bursts of recent data. The alert path must continue when dashboards fail. Losing a few samples is fine.
- **Data model** — A series is a metric name plus labels: `http_requests{service="api",status="500"}`. Store `series(series_id, labels)`, an inverted index `label=value → series_ids`, and chunks `(series_id, start_time, compressed samples)`. A query first intersects label lists to find series, then reads chunks. That is why cardinality (number of distinct label sets), not sample count, normally kills these systems.
- **Pull, push and flow** — Pull (Prometheus) scrapes each target: you know instantly if it is down, but it needs discovery and network access. Push suits short jobs and customer networks. Flow: agent batches locally, gateway authenticates and limits by tenant, Kafka absorbs peaks, ingesters keep about two hours in memory plus a write-ahead log, then write immutable blocks to object storage.
- **Deep dive: compression and downsampling** — Facebook's Gorilla format stores the change of the change of timestamps, usually zero and so one bit, and XORs values with the previous one, giving about 1.4 bytes per sample. Old data is reduced: 10 s for 7 days, 1 minute for 30 days, 1 hour for a year. Keep min, max, sum and count; an average of averages is wrong.
- **Deep dive: trustworthy alerting** — Evaluators run rules on a schedule against recent data, two copies per rule. An alert goes pending, then firing after "for 5 minutes", to avoid flapping. A deduplicator groups 500 failing hosts into one page and applies silences. No data must be handled as its own condition. Monitor the monitor: an always-firing heartbeat to an outside service that pages when it stops.
### Build
- **Draw it from memory in 35 minutes** — Must appear: sample and series arithmetic, agents, gateway with cardinality limits, Kafka, ingesters with replication and log, object storage blocks, label index, query service with splitting and caching, downsampling, rule evaluators, alert deduplication and routing, heartbeat, tenant isolation, and behaviour during a partial outage.
- **Gorilla in miniature** — Implement delta-of-delta timestamps and XOR float encoding in Python for one series. Compress a day of regular 10 s samples: constant, slowly changing and random. Report bytes per sample and explain the differences. Then intentionally add a `user_id` label in Prometheus and graph its memory use.
### Prove
- Q: A team deploys a metric with a request ID label. How do you protect the platform?
  A: Limit active series per tenant and per metric at the gateway, reject new series beyond it while keeping existing ones, and show the team which label is responsible. Without this, index memory grows until ingesters crash and everyone loses monitoring.
- Q: How do you query p99 latency across 1,000 hosts?
  A: Percentiles cannot be averaged. Each host sends histogram buckets; sum the bucket counts over hosts and time, then estimate the percentile from the total. Precision depends on bucket edges. Precompute commonly used ones with recording rules.
- Q: A dashboard asks for a year of 10-second data. What do you do?
  A: Choose resolution by screen width: 1,000 pixels need about 1,000 points, so read the one-hour rollup. Split the range by day, run in parallel, cache closed days, and enforce limits on series and samples per query.
### Read
- [Gorilla: A fast, scalable, in-memory time series database (PDF)](https://www.vldb.org/pvldb/vol8/p1816-teller.pdf) — compression explained with data
- [Prometheus: Storage](https://prometheus.io/docs/prometheus/latest/storage/) — blocks, log and retention
- [Prometheus: Alertmanager](https://prometheus.io/docs/alerting/latest/alertmanager/) — grouping, inhibition, silences

## Day 79: Design a Distributed Job Scheduler
Goal: Run millions of one-off and cron jobs on time, surviving crashes without missing or duplicating work.
Time: 80

### Learn
- **Requirements and numbers** — Submit a job to run now, later or by cron; retry; cancel; see history. Assume 100M runs/day, 1,200/s average, but 100k due exactly at midnight, since people choose round times. Start within a few seconds of schedule. Promise at-least-once execution; say early that exactly-once running is impossible and handlers must be idempotent.
- **API and data model** — `POST /jobs {schedule, payload, timeout, max_retries, idempotency_key}`. Tables: `job(job_id, tenant_id, cron, timezone, next_run_at, status)`, `run(run_id, job_id, scheduled_for, attempt, status, lease_until, worker_id)` with a unique `(job_id, scheduled_for)`. Separate definition from execution, or history and overlap rules become impossible. Index on `(shard, next_run_at)`.
- **Flow** — Schedulers scan their shard for jobs due soon, insert a `run` row and calculate the following `next_run_at` in the same transaction, then send the run to a queue. Workers lease the run, send heartbeats, execute, record the result. A reaper queues another attempt, with back-off, when a lease expires. It also re-sends runs that were created but never picked up, because a scheduler can die between the commit and the send. The queue separates being on time from having workers free.
- **Deep dive: nobody schedules twice, nobody misses** — Several schedulers run for availability; each owns shards by lease. During handover two may briefly own the same shard. The unique key on `(job_id, scheduled_for)` makes the second insert fail harmlessly, so correctness does not depend on the lease. After downtime decide by policy per job: run all missed times, only the latest, or skip.
- **Deep dive: zombie workers and long jobs** — A worker paused for a minute loses its lease, another starts the run, then the first wakes up. Give each attempt an increasing fencing token; result writes and downstream systems reject older ones. Heartbeats at a third of the lease time keep long jobs alive. Long jobs should save checkpoints, so a retry continues instead of starting again.
### Build
- **Draw it from memory in 35 minutes** — Must appear: midnight spike arithmetic, job and run tables, sharded scan, transaction creating the run, queue with priorities, worker leases and heartbeats, fencing, reaper, retry and dead-letter, missed-run policy, overlap policy, tenant fairness, time zones and daylight saving, sandbox for user code, and start-delay as the main metric.
- **Scheduler with failures** — In Python and Postgres run two schedulers and four workers with 1,000 jobs per minute, using `FOR UPDATE SKIP LOCKED`. Randomly kill and pause processes. After ten minutes prove that each scheduled time has exactly one run row, that no run is missing, and list the runs with more than one attempt.
### Prove
- Q: How do you handle 100,000 jobs due at midnight?
  A: Create run rows a few minutes early so the scan is spread out, and let the queue hold the burst while workers scale. Offer a flexible window or add small random offsets for jobs that permit it. Reserve capacity for strict ones.
- Q: A cron job runs every minute but takes three. What should happen?
  A: Make it a setting: skip if the previous run is active, queue one, or allow parallel runs. Skip is the safest default. Enforce it when creating the run by checking for an active one in the same transaction.
- Q: Would you use a timing wheel?
  A: In one process, yes: it makes adding and expiring huge numbers of short timers O(1). It is memory only, so it loses data on a crash. Use the database for durable schedules and load the next few minutes into a wheel for precise firing.
### Read
- [Google SRE Book: Distributed Periodic Scheduling with Cron](https://sre.google/sre-book/distributed-periodic-scheduling/) — missed versus double launches
- [Dropbox: How we designed ATF, an async task framework](https://dropbox.tech/infrastructure/asynchronous-task-scheduling-at-dropbox) — a full design with guarantees
- [PostgreSQL: SELECT and SKIP LOCKED](https://www.postgresql.org/docs/current/sql-select.html#SQL-FOR-UPDATE-SHARE) — the queue primitive

## Day 80: Design an S3-Like Object Store
Goal: Store exabytes with eleven nines of durability at far less than three times the raw cost.
Time: 90

### Learn
- **Requirements and numbers** — Put, get, delete and list objects from bytes to terabytes; immutable versions; read-after-write consistency. Assume 100 PB of data and 1 MB average size: 100 billion objects. At 1 KB of metadata each, that is 100 TB of metadata alone, which itself needs a sharded database. Separate the control of names from the storage of bytes from the first minute.
- **API and data model** — `PUT /bucket/key`, `GET` with byte range, multipart `initiate/upload part/complete`. Tables: `object(bucket_id, key, version_id, size, etag, blob_id, is_delete_marker)` ordered by `(bucket_id, key)` to make prefix listing a range scan; `blob(blob_id, chunk_locations[], scheme)`. "Folders" do not exist; a slash is only a character in the key.
- **Flow** — PUT: authenticate, split into chunks, write to storage nodes in different zones, wait for enough confirmations, then commit the metadata row; only then is the object visible. A failure earlier leaves unused chunks for garbage collection. GET: look up metadata, read chunks in parallel, verify checksums, stream. Consistency depends on the metadata commit, not on the data nodes.
- **Deep dive: erasure coding** — Three copies cost 3× and survive two losses. Reed-Solomon 10+4 splits data into 10 pieces plus 4 parity pieces on 14 machines: 1.4× cost and survives any 4 losses. To survive losing a zone, no zone may hold more than 4 pieces, so 10+4 needs at least four zones; with three, use something like 6+3 at 1.5×. The price: small reads touch several machines and repairing one piece reads ten others. So use replication for hot or tiny objects and erasure coding for the large, cold majority.
- **Deep dive: durability and small files** — Durability is a race: repair must finish before more disks in the same group fail, so spread groups widely and repair in parallel from many machines. Scrub all data regularly, because disks corrupt silently, and compare checksums. Millions of small files waste disk metadata, so append them to large volume files with an index `blob_id → (volume, offset, length)`, compacting after deletes.
### Build
- **Draw it from memory in 35 minutes** — Must appear: metadata arithmetic, API servers, sharded ordered metadata, placement service, storage nodes across zones, volume files, write order with commit point, erasure coding maths, checksums and scrubbing, repair, multipart upload, listing with a token, versioning and delete markers, garbage collection, and lifecycle tiers.
- **Lose four, keep the file** — Use a Python Reed-Solomon library (such as `zfec` or `reedsolo`) to split a file 10+4 into 14 folders acting as disks. Delete any four and restore it, compare the hash, then delete a fifth and see it fail. Corrupt one byte in a piece and detect it by checksum. Compare storage used with three copies.
### Prove
- Q: How is listing by prefix quick with 100 billion objects?
  A: Metadata is sorted by bucket and key and split into ranges, so a prefix is a contiguous scan returning a page and a continuation token. Hot ranges split automatically. With hash partitioning, each list would need to ask every shard.
- Q: Two clients PUT the same key at once. What is stored?
  A: Both blobs are written separately; the metadata commit decides, and the last one wins, or both stay as versions if versioning is on. Data is never mixed because blobs are immutable. Clients needing protection use a conditional PUT on the ETag.
- Q: Durability versus availability: what is the difference here?
  A: Durability is whether the bytes still exist; availability is whether you can read them now. A network failure can make objects unavailable for an hour with nothing lost. Eleven nines of durability alongside three or four nines of availability is normal.
### Read
- [Erasure Coding in Windows Azure Storage](https://www.usenix.org/conference/atc12/technical-sessions/presentation/huang) — cheaper repairs explained
- [Facebook f4: Warm BLOB storage system](https://www.usenix.org/conference/osdi14/technical-sessions/presentation/muralidhar) — replication to erasure coding
- [Amazon S3: Data consistency model](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Welcome.html#ConsistencyModel) — the promises made to users

## Day 81: Mock 4: Design an Online Auction Platform
Goal: Perform an unseen contention-heavy design in 45 minutes, and score higher than in Mock 3.
Time: 90

### Learn
- **Prompt and timing** — "Design an eBay-style auction: list an item, place bids, everyone watching sees the current price live, the highest bidder wins at closing time." No notes. Use 6 minutes for scope, 5 for data and API, 12 for the design, 17 for two deep dives and 5 for failures and summary. Before starting, state which weakness from Mock 3 you are working on.
- **Interruptions to rehearse** — The interviewer, or prewritten cards you turn over at minutes 18 and 30, should ask: "one auction has 500,000 watchers", and "a bid arrives 10 ms before closing on a server whose clock is wrong". Answer within a minute, adapt the drawing, and return to your plan. Practising recovery matters as much as the design.
- **What to compare with afterwards** — `bid(auction_id, seq, bidder_id, amount, ts)` as an append-only log; one owner per auction, or conditional update `WHERE status = 'open' AND current_price < ? AND ends_at > clock_timestamp()` (in PostgreSQL `now()` is frozen at transaction start, so a bid waiting on a lock could slip in late); the database's clock decides; bids rejected quickly; live prices by SSE through relay servers, sending only the latest price; closing by a durable scheduled job that is idempotent; extension for last-second bids; payment as a saga with the second bidder as fallback.
### Build
- **Run, score and compare** — Record the mock, give 0-4 for requirements, data and API, design, depth, and communication, with evidence. Place the scores beside Mocks 1, 2 and 3. If a row has not improved in two mocks, change the practice method for it instead of repeating: for example, write API sections for five prompts at five minutes each.
### Prove
- Q: Two bids of the same amount arrive together. Who wins?
  A: The first accepted by the authoritative store. The conditional update needs a strictly higher amount, plus a minimum step, so the second finds the price already equal and is refused. Server order decides, never client timestamps, which can be wrong or forged.
- Q: How do you close an auction at exactly the correct time?
  A: Closing is a rule, not a job: any bid after `ends_at` by the database clock is refused, even if nothing has run yet. A scheduled job then finalises the winner with a conditional status change, so running late or twice is harmless.
- Q: 500,000 people watch one auction. How do updates reach them?
  A: Publish each accepted price to a channel; about 50 relay servers subscribe, each holding 10,000 SSE connections. Merge updates to at most a few per second, as only the latest price matters. New watchers read the current price first, then the stream.
### Read
- [MDN: Server-sent events](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events) — the simplest live-update mechanism
- [Google SRE Book: Addressing cascading failures](https://sre.google/sre-book/addressing-cascading-failures/) — useful for the failure section

## Day 82: Design Web and Post Search
Goal: Design full-text search over 100 billion documents, from inverted index to ranked results in 200 ms.
Time: 85

### Learn
- **Requirements and numbers** — Keyword search with ranking, filters and snippets; new posts searchable within seconds. Assume 100B documents × 1 KB text = 100 TB, an index about a third of this, and 50k queries/s. With 50 GB per shard that is about 700 shards. Web search and post search differ: the web ranks by quality, posts mainly by recency, and this changes how you shard.
- **Index model** — For every term keep a postings list: sorted document IDs with term frequency and positions, compressed by storing gaps. An AND query intersects lists beginning with the shortest, jumping by skip pointers. Tables: `doc(doc_id, url, title, quality, created_at)` for snippets. Index segments are immutable: new documents create small segments, merged in the background, and deletes are marked.
- **Flow** — Indexing: document event, clean and tokenise, detect language, enrich (link score, spam score), write to the shard, and refresh so it becomes searchable. Query: parse, correct spelling, send to one replica of each shard, each returns its top 100 by a cheap score, merge, rerank a few hundred with a stronger model, fetch snippets, and return with a cursor.
- **Deep dive: split by document or by term** — By document, each shard indexes its own documents: every query goes to all shards, but writes touch one, and AND is local. By term, a query touches few shards, but long lists move over the network and popular terms create hot spots. Practically everyone chooses by document. For posts, split by time first, so most queries finish on the newest shards.
- **Deep dive: ranking and tail latency** — BM25 rewards rare terms and repeated ones with diminishing effect, adjusted for length. Combine it with quality, freshness and clicks in a learned reranker. With 700 shards, the slowest decides: if 1% of replies are slow, almost every query meets one. Use hedged requests, a deadline returning partial results, several replicas, and caching of popular queries.
### Build
- **Draw it from memory in 35 minutes** — Must appear: shard arithmetic, ingestion with tokenising, segments and merges, document sharding with time tiers, replicas, query fan-out and merge, two-stage ranking, spelling, snippets, result cache, deadline and partial results, access filtering for private posts, deletes, index rebuild with alias switch, and quality measurement by NDCG.
- **Search engine in 200 lines** — In Python index 50,000 Wikipedia abstracts or similar: tokenise, build postings, AND queries with intersection, BM25 ranking. Split into four document shards queried in parallel and merge. Check the top 10 equals the single-index result, and find out why global term statistics are needed for that.
### Prove
- Q: Why is page 1,000 of the results expensive?
  A: To return results 10,000 to 10,010, every shard must send its top 10,010 and the merger sorts all of them. Limit depth, or use a cursor with the last score and document ID, so that each shard returns only the next ten.
- Q: How does a post become searchable within seconds?
  A: Write it to a durable log and an in-memory buffer, then create a small searchable segment every second without forcing it to disk. A crash replays the log. More frequent refresh creates more tiny segments, raising merge work and query cost.
- Q: How do you search only posts a user may see?
  A: Index the audience with the document, for example public or author ID, and add a filter with the viewer's allowed authors. For large friend lists use a compact ID set. Check permission again when fetching results, because relationships may have changed since indexing.
### Read
- [Elastic: Practical BM25, the algorithm and its variables](https://www.elastic.co/blog/practical-bm25-part-2-the-bm25-algorithm-and-its-variables) — ranking formula explained term by term
- [The Anatomy of a Large-Scale Hypertextual Web Search Engine](https://research.google/pubs/the-anatomy-of-a-large-scale-hypertextual-web-search-engine/) — the original Google paper
- [The Tail at Scale](https://research.google/pubs/the-tail-at-scale/) — hedging and partial results

## Day 83: Design Food Delivery (DoorDash, Swiggy)
Goal: Coordinate customer, restaurant and courier in one order lifecycle, with live tracking and honest delivery times.
Time: 80

### Learn
- **Requirements and numbers** — Browse restaurants, order, pay, prepare, dispatch, track. Assume 10M orders/day, of which half fall within three meal hours: about 460/s then. 500k couriers sending location every 5 s is 100k/s. Unlike Uber there are three parties, food takes time to prepare, and one courier may carry several orders. That preparation time is the heart of the problem.
- **API and data model** — `order(order_id, customer_id, restaurant_id, courier_id, status, version, promised_at)`, `order_item(order_id, item_id, name, price)` copying name and price at purchase, `order_event(order_id, seq, type, ts)`, `menu_item(restaurant_id, item_id, price, available)`. Copying matters: a price change tomorrow must not alter yesterday's receipt. Courier location lives in memory with expiry.
- **Flow as a state machine** — Placed, paid, accepted, preparing, ready, picked up, delivered; plus cancelled with a reason at each stage. Every change is a conditional update plus an outbox event, on which notification, dispatch and analytics act. Timers cover silence: if a restaurant does not accept in five minutes, call, then cancel and refund. A workflow engine fits this well.
- **Deep dive: when to dispatch** — Sending a courier at once means waiting at the restaurant; sending too late gives cold food. Predict readiness from restaurant, basket, hour and current queue, then dispatch so that arrival ≈ ready time. Assign in batches every few seconds, minimising lateness plus travel, and combine orders only if each still meets its promise. Reassign when a courier declines or is delayed.
- **Deep dive: honest arrival time and tracking** — Delivery time = preparation + courier to restaurant + handover + travel, each a separate model, so mistakes can be located. Show a range based on the 50th to 90th percentile, not one average. Recalculate on events. For the map, push a position every few seconds only to that order's viewers and animate between points, instead of sending more data.
### Build
- **Draw it from memory in 35 minutes** — Must appear: arithmetic, restaurant search from Day 65, menu cache with availability, cart and price check, payment authorise then capture, state machine with timeouts, restaurant tablet connection with offline fallback, dispatch service, prediction service, location stream, tracking push, refunds, support view, and city-level isolation.
- **Dispatch simulation** — Simulate 200 restaurants, 300 couriers and a dinner rush with random preparation times in Python. Compare immediate dispatch, dispatch at predicted readiness, and prediction with batching of two orders. Report courier waiting time, food waiting time and late orders. Then add 30% error to predictions and see what happens.
### Prove
- Q: The restaurant's tablet loses internet. What happens to orders?
  A: Heartbeats stop, so after a minute or so mark it at risk, contact it by phone or SMS, and stop accepting new orders. Existing ones wait for their acceptance timer, then cancel with automatic refund. Do not let customers pay into silence.
- Q: An item runs out after payment. How do you handle it?
  A: The restaurant marks it unavailable, which updates the menu at once. The order becomes "needs change"; offer a replacement or partial refund with a short time limit and a default choice. Authorising first and capturing later makes the adjustment simple.
- Q: Why event history as well as a status column?
  A: Status answers "what now" cheaply; events answer "what happened and when", needed for support, disputes, predictions and refunds. Write both in one transaction. I keep the row as truth and events as log, avoiding full event sourcing complexity.
### Read
- [DoorDash: Next-generation optimization for Dasher dispatch](https://careersatdoordash.com/blog/next-generation-optimization-for-dasher-dispatch-at-doordash/) — matching as optimisation
- [microservices.io: Saga pattern](https://microservices.io/patterns/data/saga.html) — the multi-step order pattern
- [microservices.io: Transactional outbox](https://microservices.io/patterns/data/transactional-outbox.html) — reliable events with state change

## Day 84: Design an Online Judge (LeetCode)
Goal: Run untrusted code from thousands of users safely, fairly and within seconds.
Time: 80

### Learn
- **Requirements and numbers** — View problems, submit code in several languages, get a verdict, join contests with rankings. Assume 5M submissions/day = 60/s average, but contests bring 1,000/s in the final minutes. With 5 CPU-seconds each including compiling, the peak needs 5,000 cores, or a queue. Problem pages are static and cached; execution is the expensive, dangerous part.
- **API and data model** — `POST /submissions` returns 202 with an ID; the client polls or listens for the verdict. Tables: `problem(id, limits, testset_version)`, `submission(id, user_id, problem_id, language, code_key, status, verdict, runtime_ms, memory_kb, testset_version)`, `contest_score(contest_id, user_id, solved, penalty)`. Save the test version, so a verdict can be explained after tests change.
- **Flow** — API stores code and enqueues a job. A runner takes it, prepares a fresh sandbox, compiles once, runs each test with limits, compares output outside the sandbox, stops at the first failure and saves the verdict. Test files are cached on runner disks by version. "Run" with sample tests uses a separate, faster queue from "Submit".
- **Deep dive: sandboxing** — Expect fork bombs, infinite output, network calls, reading test answers and kernel exploits. Layers: no network, non-root user, read-only filesystem with small temporary space, cgroup limits on CPU, memory and process count, seccomp to block system calls, and a time limit. Containers share the kernel, so add gVisor or a Firecracker microVM. Never place expected outputs inside the sandbox.
- **Deep dive: contest peaks and fair timing** — Scale runners before the contest, since it is on the calendar, and use a separate queue so practice traffic cannot delay it. Show queue position. Fair timing: identical machines, one job per physical core, measure CPU time and not wall time, language multipliers, and rerun near-limit results. Rankings use the submission time, not the time judging finished, so queues do not hurt contestants.
### Build
- **Draw it from memory in 35 minutes** — Must appear: core arithmetic, static problem pages, submit API, separate queues for run, submit and contest, runner pool with warm sandboxes, isolation layers, test cache by version, checker outside the sandbox, lease and retry on runner crash, result push, contest ranking with sorted set, plagiarism batch job, and rejudging.
- **Hostile code test** — Build a small judge that runs Python in Docker with no network, memory, process and time limits, read-only root and a non-root user. Submit your own attacks on your own machine: endless loop, fork bomb, 10 GB allocation, endless printing, reading `/etc/passwd`, network request. Each must yield a clean verdict and leave the host healthy.
### Prove
- Q: The runner dies in the middle of a submission. What does the user see?
  A: The lease expires and another runner repeats the job; judging is deterministic, so repeating is safe. The user simply waits longer. After several failed attempts, mark it "system error", alert, and do not count it as a wrong answer.
- Q: How do you reduce sandbox start-up time?
  A: Keep a pool of warm sandboxes per language, weighted by demand, and use each once before destroying it. Snapshots of microVMs already booted with the interpreter loaded restore very quickly. Reusing a sandbox between users is faster still, but unsafe.
- Q: A test case was wrong during a contest. What now?
  A: Publish a new test-set version, and queue all affected submissions for rejudging at low priority, writing new verdict rows instead of overwriting. Freeze the ranking with a notice, recalculate scores from verdicts, then publish. Stored versions make this repeatable.
### Read
- [Firecracker: Lightweight Virtualization for Serverless Applications](https://www.usenix.org/conference/nsdi20/presentation/agache) — isolation with fast start
- [gVisor documentation](https://gvisor.dev/docs/) — a user-space kernel between code and host
- [Docker: Resource constraints](https://docs.docker.com/engine/containers/resource_constraints/) — limits used in the exercise

## Day 85: Design Video Conferencing (Zoom, Google Meet)
Goal: Design low-delay group calls and explain why real-time media does not behave like ordinary web traffic.
Time: 80

### Learn
- **Requirements and numbers** — One-to-one and group calls to 100, screen share, recording. Delay from mouth to ear should stay below about 150-200 ms, or people talk over each other. Assume 10M simultaneous participants, each sending 1.5 Mbps and receiving 3 Mbps: 15 Tbps in and 30 Tbps out. Late data is useless, so losing a packet is better than waiting for it.
- **Mesh, MCU or SFU** — In a mesh everyone sends to everyone: 10 people means 9 uploads each, impossible at home. An MCU server mixes all video into one: cheap for clients, but decoding and encoding is costly and adds delay. An SFU only forwards: upload once, receive others selectively. SFU is the normal answer; mesh is fine for two people; mixing suits recordings and phone callers.
- **Connecting: signalling, STUN and TURN** — Signalling over WebSocket exchanges session descriptions (codecs, addresses); WebRTC does not define it. Home routers hide devices, so STUN reveals the public address and ICE tests possible routes. If all fail, a TURN server relays the media. Tables: `meeting(id, host_id, settings)`, `participant(meeting_id, user_id, sfu_id, joined_at)`; live state is held in memory.
- **Deep dive: poor networks** — Media uses RTP over UDP. A jitter buffer waits some tens of milliseconds to smooth arrival. Lost packets: conceal audio, resend if time allows, or send recovery data. Simulcast: the sender uploads about three qualities and the SFU gives each receiver what fits its bandwidth and tile size. Under pressure protect audio first, then screen text, then faces.
- **Deep dive: large and global meetings** — Place each participant on the nearest SFU and link SFUs over your private network, so a stream crosses an ocean once, not per viewer. For 100 people send video for only the visible 9-16, and audio for the few loudest. If an SFU dies, clients notice in seconds and reconnect elsewhere. For 10,000 viewers, switch to broadcast by HLS with some seconds of delay.
### Build
- **Draw it from memory in 35 minutes** — Must appear: bandwidth arithmetic for mesh and SFU, signalling service, STUN/TURN, SFU pool with region selection, SFU-to-SFU links, simulcast, active speaker, jitter buffer, recording as a hidden participant into object storage, waiting room and tokens, failover, quality metrics, encryption including what the SFU can see, and the webinar path.
- **Call in the browser** — Build a two-person WebRTC call with a small WebSocket signalling server. Watch `chrome://webrtc-internals` for candidate type, round-trip time, loss and bitrate. Add 5% loss and 200 ms delay with a network emulator and note how bitrate and picture respond. Calculate the upload needed for a six-person mesh.
### Prove
- Q: Why UDP rather than TCP?
  A: TCP delivers in order, so one lost packet holds back everything behind it until resent, producing a freeze. In a live call, that old audio is already useless. UDP lets the application skip, conceal or selectively resend, though it must do its own congestion control.
- Q: Is a call through an SFU end-to-end encrypted?
  A: Standard WebRTC encrypts each hop, so the SFU could read media. For true end-to-end encryption, clients also encrypt the frame contents with keys the server never has, leaving headers for forwarding. The cost: no server recording, transcription or mixing.
- Q: One participant has a weak connection. How do you protect the others?
  A: With simulcast or scalable coding, the SFU sends that person a lower layer while others still get high quality; the sender does not reduce for everyone. If their upload is weak, only their own video lowers, and audio keeps priority.
### Read
- [WebRTC for the Curious](https://webrtcforthecurious.com/) — free book on how it works inside
- [MDN: WebRTC connectivity](https://developer.mozilla.org/en-US/docs/Web/API/WebRTC_API/Connectivity) — signalling, ICE, STUN and TURN
- [Discord: How Discord handles two and half million concurrent voice users](https://discord.com/blog/how-discord-handles-two-and-half-million-concurrent-voice-users-using-webrtc) — an SFU in production

## Day 86: Design a Distributed Cache
Goal: Design a Redis/Memcached-like cluster from memory layout to failover, and answer every "what if a node dies?".
Time: 85

### Learn
- **Requirements and numbers** — `get`, `set` with expiry, `delete`; under 1 ms inside the data centre. Assume 10 TB of hot data and 10M operations/s. With 64 GB nodes about 50 GB usable, that is 200 primaries, plus 200 replicas; load is 50k operations/s each, so memory and not CPU sets the size. Data is a copy: losing it is allowed, but losing much at once can sink the database.
- **Inside one node** — A hash table maps key to entry; a doubly linked list gives exact LRU in O(1). Real systems approximate: Redis samples a few keys and evicts the oldest, avoiding pointers in each entry. Expire lazily on access plus random sampling in the background. Allocate memory in size classes (slabs) to prevent fragmentation, at the cost of some wasted space.
- **Partitioning and flow** — Redis Cluster hashes a key to one of 16,384 slots, and slots belong to nodes; moving a node's share means moving slots, not rehashing everything. A smart client holds the slot map and calls the node directly; if wrong, it gets a redirect and updates. A proxy simplifies clients, but adds a hop. Pack related keys together with a hash tag.
- **Deep dive: failure and replication** — Replication is asynchronous, so a promoted replica may miss the last writes; acceptable for a cache, wrong for locks or money. Other nodes agree by majority that a primary is dead, then promote. Without replicas, 1 of 200 nodes failing sends 0.5% of traffic to the database. That sounds small, but here it is 50,000 operations/s, so check the database can take it before deciding to save the memory.
- **Deep dive: hot keys and stampedes** — One celebrity key may exceed a node. Copy it under several names (`key#1..8`) and read one at random, or keep a tiny in-process cache for a second. When a popular key expires, thousands of misses hit the database: allow one loader through a lease while others wait or receive the old value, and add random variation to expiry times.
### Build
- **Draw it from memory in 35 minutes** — Must appear: memory and node arithmetic, client library with slot map, hashing choice, node internals with eviction, replica and election, adding a node live, hot-key handling, stampede protection, invalidation when the database changes, warm-up after restart, metrics (hit rate, evictions, latency), and when a local cache is sufficient.
- **Mini cluster** — Write a Python cache node with O(1) LRU, expiry and a TCP or HTTP interface; run four with a client using hash slots. Add a fifth and move slots while reads continue. Measure what share of keys moved compared with `hash % n`. Then kill a node and graph the hit rate and simulated database load.
### Prove
- Q: The entire cache cluster restarts empty at peak. How do you survive?
  A: The database cannot take full traffic, so limit it: admit misses at a safe rate, coalesce same-key loads, and return degraded or stale answers for the rest. Warm up the hottest keys from a saved list, and restart nodes one at a time normally.
- Q: LRU or LFU?
  A: LRU suits recency and adapts fast, but one large scan flushes useful data. LFU keeps frequently used items, resisting scans, but holds yesterday's favourites unless counts decay. Measure hit rate on a recorded trace; Redis and others offer decaying approximate LFU.
- Q: How do you keep cache and database consistent?
  A: You do not get perfect consistency cheaply. Update the database, then delete the key; publish deletes from the change log so none is missed, and set a TTL as a limit on staleness. For values needing certainty, read the database.
### Read
- [Scaling Memcache at Facebook](https://www.usenix.org/conference/nsdi13/technical-sessions/presentation/nishtala) — leases, regions and warm-up
- [Redis Cluster specification](https://redis.io/docs/latest/operate/oss_and_stack/reference/cluster-spec/) — slots, redirects, elections
- [Redis: Key eviction](https://redis.io/docs/latest/develop/reference/eviction/) — approximate LRU and LFU
