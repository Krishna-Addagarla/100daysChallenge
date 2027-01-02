# Phase: Case Studies
Outcome: You can design 26 classic systems from a blank page in 35-45 minutes, and hold your ground on the two deep dives each one is famous for.

## Day 59: Design a News Feed (Twitter/X, Facebook)
Goal: Design a home timeline that loads in 200 ms, even when one author has 100 million followers. Do the 35-minute drawing first, then the topics.
Time: 85 minutes

### Learn
- **Requirements and numbers** — Users post, follow others, and read their home timeline: the newest posts of everybody they follow.
  - Assume 200 million users a day, each with 10 reads and 0.5 posts
  - Average per second: 23,000 reads and 1,200 posts. Peak: three times that
  - 20 reads per post, so prepare timelines when somebody posts
  - Posts may appear 5 seconds late, but authors see their own at once
  Learn: [FB News Feed (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/fb-news-feed) — "Functional Requirements" and "Non-Functional Requirements"
  Done: you can calculate both rates without looking.
- **API and data model** — Two endpoints, two tables and one cache carry the whole design.
  Word: sorted set — a Redis list that stays sorted by a score, here the time
  - `POST /posts` and `GET /feed?cursor=`. Page numbers would shift (day 4)
  - Store `follow` twice: by follower and by author
  - Cache per user: a sorted set of the newest 800 post IDs, no texts
  - At 8 bytes per ID: 1.3 TB for all, plus what Redis itself needs
  Learn: [FB News Feed (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/fb-news-feed) — "API or System Interface" and "2. Users should be able to friend/follow people."
  Done: you can say which question needs which copy of `follow`.
- **Flow** — Follow one new post into the timelines, then one reader who opens the app.
  Word: fan-out on write — copying a new post ID into the timeline of every follower
  - Write: save the post, send an event, and workers fill the timelines
  - Read: get the IDs, then fetch posts and authors in one batch each
  - Drop deleted and blocked posts while reading, so a delete stays cheap
  Learn: [Design A News Feed System (ByteByteGo)](https://bytebytego.com/courses/system-design-interview/design-a-news-feed-system) — "Fanout service" and "Newsfeed retrieval deep dive"
  Done: you can draw both paths with at most five boxes each.
- **Deep dive: celebrity fan-out** — One post by a star with 100 million followers means 100 million writes.
  - With 200 followers on average, all posts together need 240,000 writes per second
  - So one star's post equals 7 minutes of that work
  - Above 100,000 followers: don't copy. Readers fetch these posts and merge them
  - Skip people who have been away for weeks. Rebuild their timeline later
  Learn: [FB News Feed (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/fb-news-feed) — "2) How do we handle users with a large number of followers?"
  Done: you can say what happens if the limit of 100,000 is too low or too high.
- **Deep dive: ranked feed** — "Best first" instead of "newest first" adds a step: a model gives each post a score.
  - Collect about 1,000 posts, score them, then mix authors and types
  - Give the model 100 ms. If it is late, show the newest first
  - Save the ranked list for this visit, so scrolling repeats nothing
  Learn: [News Feed ranking (Engineering at Meta)](https://engineering.fb.com/2021/01/26/core-infra/news-feed-ranking/) — "Approximating the ideal ranking function in a scalable ranking system". Skip the formulas
  Done: you can say why Meta runs the cheapest model first.

### Build
- **Draw it from memory in 35 minutes** — Do this before the topics, with all pages closed. Use paper and a timer, and speak aloud.
  1. Minutes 0 to 10: features, reads and posts per second, endpoints, tables.
  2. Minutes 10 to 20: draw the way of a post and of a read. 20 to 32: the star, then ranking. 32 to 35: failures.
  3. Now study the topics, 6 minutes each. Then give one point for each of these 12.
  4. Basics: both rates, two follow copies, cursor, queue with workers, cache with IDs only, batch fetch.
  5. Hard parts: star rule, merge while reading, deletes and blocks, lost timeline, ranking with a time limit, late workers.
  6. Draw the missing parts again without looking, in 10 minutes.
  Done: a score out of 12, and a second drawing with everything. 8 points are good.

### Prove
- Q: A user follows someone new. How does their feed change?
  A: I save the follow. A background job then merges the author's recent post IDs into the cached timeline. For a star I do nothing, because those posts are fetched at each read. After an unfollow, I filter while reading and clean up later.
- Q: The Redis node holding a user's timeline is lost. What happens?
  A: Nothing is lost for good. A replica takes over, or we rebuild the timeline from the recent posts of the people followed. I limit rebuilds per second and use request coalescing (day 8), to protect the database.
- Q: How do you make sure authors see their own post at once?
  A: I add the ID to the author's own timeline before I answer, without waiting for the workers. The app can also show the post immediately. I read it from the leader, because a follower may lag behind (day 21).

### Read
- [TAO: Facebook's Distributed Data Store for the Social Graph (USENIX)](https://www.usenix.org/conference/atc13/technical-sessions/presentation/bronson) — how Facebook stores who knows whom

## Day 60: Design Instagram
Goal: Design photo upload, processing and delivery, so that uploads never block and images load fast worldwide. Do the 35-minute drawing first.
Time: 80 minutes

### Learn
- **Requirements and numbers** — Users upload photos, and look at profiles and a feed. The files are the problem, not the rows.
  - Assume 100 million photos a day: 2 MB each, plus 0.5 MB for smaller copies
  - Storage: 250 TB a day, about 91 PB a year
  - 100 views per photo: 116,000 images per second. At 100 KB each, 93 Gbit/s
  - If the CDN answers 95%, still 5,800 per second reach storage
  Learn: [Design Instagram (AlgoMaster)](https://algomaster.io/learn/system-design-interviews/design-instagram) — "2. Capacity Estimation". It counts videos too, so its storage is larger
  Done: you can calculate storage and views per second on paper.
- **API and data model** — The file goes to object storage (day 9). The database keeps only facts about it.
  - `POST /uploads` returns a media ID and a presigned URL. `POST /posts` uses the ID
  - `media(media_id, owner_id, status)` and `post(post_id, author_id, media_ids, created_at)`
  - Shard posts by author, so one shard answers a whole profile page
  - `like(post_id, user_id)` is unique: a double tap counts once
  Learn: [Design Instagram (AlgoMaster)](https://algomaster.io/learn/system-design-interviews/design-instagram) — "4.1 Relational Database for Structured Data" and "7.1 Scalability". It shards posts by `post_id`
  Done: you can defend your shard key against theirs.
- **Flow** — The phone sends the photo straight to storage. Workers do the slow part afterwards.
  - Storage reports the new file, and a queue takes the job
  - The worker checks type and size, removes the GPS position, and makes 4 sizes
  - After a safety check the status becomes `READY`. Only then others see the post
  - A file never changes, so the CDN may keep it for a year
  Learn: [Design Instagram (AlgoMaster)](https://algomaster.io/learn/system-design-interviews/design-instagram) — "6.1 Photo/Video Upload"
  Done: you can name the first moment when a stranger may see the photo.
- **Deep dive: like counts on a viral post** — 10,000 likes per second on one post means 10,000 changes of one number: a hot row (day 18).
  - Save each like as its own row, and send an event
  - A stream job (day 46) adds them up: one update per second instead of 10,000
  - The total may be a second late. "Did I like it?" must be exact
  Learn: [Design a Distributed Counter (Gabriel Anhaia)](https://dev.to/gabrielanhaia/design-a-distributed-counter-views-likes-and-the-hot-key-you-forgot-bg3) — "The naive answer" and "Sharded counters, done right", another way out
  Done: you can compare one update per second with 32 split counters.
- **Deep dive: upload reliability and cost** — Phones lose the network, and old photos cost money for ever.
  - Multipart upload: send only the failed parts again
  - The app makes an idempotency key, so a retry doesn't create a second post
  - A storage rule deletes unfinished uploads after a day
  - Move old originals to cheaper, slower storage
  Learn: [Managing the lifecycle of objects (AWS)](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lifecycle-mgmt.html) — the two types of actions, and "Managing the complete lifecycle of objects"
  Done: you can write two such rules.

### Build
- **Draw it from memory in 35 minutes** — Do this first, with all pages closed. Use paper and a timer.
  1. 10 minutes: features, storage, views, endpoints, tables. Next 10: upload and view. Next 12: likes, then bad networks. Last 3: failures.
  2. Study the topics, 4 minutes each. Then give one point for each of these 10.
  3. Storage and bandwidth, presigned upload, queue and status, sizes, CDN.
  4. Shard key with reason, adding up likes, feed from day 59, deleting everywhere, cheap storage.
  Done: a score out of 10, and the missing parts drawn in.
- **Working upload pipeline** — 20 minutes in Python. A folder plays the storage, and an SQLite table is the queue.
  1. Write `upload(key)`: save 1 MB as `key-original`. Add the row `(key, 'PENDING')` with `INSERT OR IGNORE`. The key is unique.
  2. Write `work()`: for each `PENDING` row, save three smaller files with `data[::2]`, `data[::4]` and `data[::8]`. Then set `READY`.
  3. Upload the same key twice. Let the worker stop with `sys.exit()` after its first file.
  4. Start it again without the crash, and print rows and files.
  Done: one row, `READY`, with four files. After the crash it was still `PENDING`, so nobody saw half a post.

### Prove
- Q: Why shard posts by author and not by post ID?
  A: A profile page shows one author's posts by time, so one shard can answer it. With the post ID, the load is spread better, but every profile asks all shards. A cache takes the reads of popular authors.
- Q: A user deletes a photo. Why might others still see it, and what do you do?
  A: CDN servers and phones still hold copies. I mark it as deleted in the database, so new pages leave it out. Then I purge the CDN and delete the files.
- Q: How do private accounts work with a public CDN?
  A: My app checks whether the viewer follows the account, then gives out a signed URL that ends after some minutes. The CDN checks the signature. A leaked link works until then, and I accept that.

### Read
- [Finding a Needle in Haystack (USENIX)](https://www.usenix.org/conference/osdi10/finding-needle-haystack-facebooks-photo-storage) — why Facebook built its own photo storage

## Day 61: Design WhatsApp
Goal: Design one-to-one and group chats that deliver in order, survive offline phones and keep several devices in step. Do the 35-minute drawing first.
Time: 90 minutes

### Learn
- **Requirements and numbers** — Chats for 2 to 1,000 people, marks for "delivered" and "read", and messages that wait for offline phones.
  - Assume 500 million users a day with 40 messages each: 230,000 per second
  - 200 million phones connected, 200,000 per server: 1,000 servers
  - An accepted message is never lost. Order counts only inside one chat
  Learn: [Design WhatsApp (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/whatsapp) — "Functional Requirements" and "Non-Functional Requirements"
  Done: you can calculate messages per second and the number of servers.
- **Protocol and data model** — The phone holds one WebSocket (day 3) to a gateway, a server that only keeps connections.
  Word: seq — a number that counts the messages of one chat: 1, 2, 3
  - The phone sends `(client_msg_id, chat_id, body)`. Each side confirms with an ack
  - `message(chat_id, seq, sender_id, client_msg_id, body)`: partition key `chat_id`, sorted by `seq`
  - `inbox(device_id, chat_id, seq)` lists what a device still needs
  - Redis knows which gateway holds which device
  Learn: [Design WhatsApp (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/whatsapp) — "API or System Interface"
  Done: you can say why the inbox counts devices, not users.
- **Flow** — First save, then confirm, then deliver. Follow one message from phone to phone.
  - The chat service gives it a `seq` and saves it. The sender sees one tick
  - It finds the receiver's gateway and sends the message there
  - The receiver's ack empties the inbox entry: two ticks
  - Not connected? A push notification wakes the phone, which asks for all newer messages
  Learn: [Design WhatsApp (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/whatsapp) — "3) Users should be able to receive messages sent while they are not online (up to 30 days)."
  Done: you can say what each tick promises.
- **Deep dive: ordering and duplicates** — Phone clocks are often wrong, so the server decides the order of the messages.
  - One place per chat gives out the next `seq`
  - No ack? The phone repeats the same `client_msg_id`. A unique constraint stops the copy
  - After 7 comes 9? The phone asks for 8
  Learn: [Design WhatsApp (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/whatsapp) — "4) What happens if Redis fails to deliver a message?" and "5) How do we handle out-of-order messages?". It orders by server time instead
  Done: you can compare `seq` with server time.
- **Deep dive: gateway failure and groups** — One gateway dies, and 200,000 phones want to reconnect at once.
  - They wait a random time (day 3), then continue after their last `seq`
  - Groups: save the text once, and only a small inbox entry per device
  - End-to-end encryption: only the phones can read, so the server can't search
  Learn: [Design WhatsApp (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/whatsapp) — "3) What happens if the WebSocket connection fails?"
  Done: you can explain why a dead connection is noticed after 15 seconds at most.

### Build
- **Draw it from memory in 35 minutes** — Do this first, with all pages closed. Use paper and a timer.
  1. 10 minutes: features, messages, connections, commands, tables. Next 10: one message, receiver online, then offline. Next 12: order, then a dead gateway. Last 3: failures.
  2. Study the topics, 5 minutes each. Then give one point for each of these 10.
  3. Connections, gateways, device map, `seq`, save before ack, inbox, push notification, groups, random reconnecting, photos in object storage.
  Done: a score out of 10, and the missing parts drawn in.
- **Chat with lossy network** — 20 minutes of plain Python: a simulated network loses 20% of everything, and you repair it.
  1. Write `store(client_msg_id, text)`. A new ID gets a row with the next `seq`. A known ID gets its old `seq`.
  2. The sender repeats each of 1,000 messages until neither message nor ack is lost.
  3. Push each new row to the receiver once. Lose 20%. Another 20% wait in a list, and arrive when it holds five.
  4. The receiver remembers its last `seq`. It ignores older ones, and after a jump reads the missing rows. At the end it reads the rest.
  5. Remove the check for known IDs. Then put it back, and show every push without checking `seq`.
  Done: all 1,000 arrive once, in order. Without the first check, you store about 1,250 rows. Without the second, about 200 messages are missing, and the order is wrong.

### Prove
- Q: Why not send presence changes to all contacts?
  A: Phones go online and offline all the time, so telling all contacts costs more than the messages. I tell only people who have this chat open, and wait some seconds before "offline".
- Q: Two people send at the same moment. What do participants see?
  A: The server gives them two different `seq` numbers, so everybody sees the same order. The sender's phone may move its own message after the ack.
- Q: How would a new linked device get history?
  A: Without end-to-end encryption, it reads the chat backwards by `seq`. With it, the server can't help. So the old phone encrypts the history for the new device and uploads it.

### Read
- [How Discord Stores Trillions of Messages (Discord)](https://discord.com/blog/how-discord-stores-trillions-of-messages) — partition keys and hot channels in a real chat

## Day 62: Design a Notification System
Goal: Design a service that sends push, SMS and email reliably, without spamming users or delaying urgent messages. Do the 35-minute drawing first.
Time: 75 minutes

### Learn
- **Requirements and numbers** — Many teams of one company call your service: "tell user 7 that the parcel has arrived".
  Word: campaign — one advert sent to millions of people
  - Assume 500 million notifications a day: 5,800 per second
  - One campaign: 50 million within an hour, so 14,000 per second more
  - At 100 ms per call, a campaign keeps 1,400 calls open (day 12)
  - Login codes go out within seconds. Doubles annoy, a lost alert is worse
  Learn: [Design a Scalable Notification Service (AlgoMaster)](https://blog.algomaster.io/p/design-a-scalable-notification-service) — "1. Requirements Gathering" and "2. Scale Estimation"
  Done: you can calculate the three numbers.
- **API and data model** — Teams say what happened, not how to send it. So all rules live in one place.
  - `POST /notifications` with `idempotency_key`, `user_id`, `template_id`, `params`, `category`
  - `preference(user_id, category, channel, enabled)` and `device(user_id, token, last_seen)`
  - `delivery(notification_id, channel, attempt, status)`: one row per channel and try
  Learn: [Design a Scalable Notification Service (AlgoMaster)](https://blog.algomaster.io/p/design-a-scalable-notification-service) — "Step 1" and "Step 3". There the caller chooses the channels
  Done: you can name one advantage of each: caller chooses, or service chooses.
- **Flow** — Check, save, choose, queue, send. Each step may fail without losing the message.
  Word: provider — the company that really delivers, such as Apple (APNs) or Google (FCM) for push
  - The API drops copies by their key, saves the request, and answers
  - A router checks preferences, quiet hours and limits, and fills in the template
  - It puts one job per channel into that channel's queue
  - Workers call the provider. Webhooks report later: delivered, bounced, opened
  Learn: [Design a Scalable Notification Service (AlgoMaster)](https://blog.algomaster.io/p/design-a-scalable-notification-service) — "Step 5" to "Step 9"
  Done: you can draw the way of an order confirmation.
- **Deep dive: priority isolation** — A login code waits behind 50 million adverts. At 14,000 per second, that is one hour.
  - Give urgent messages and adverts separate queues and separate workers
  - Only marking a message "urgent" fails if all workers are busy
  - Separate limits at the provider too
  - Feed a campaign into the queue slowly, so you can stop it halfway
  - Codes get an end time. Nobody needs them after 5 minutes
  Learn: [Priority Queue pattern (Microsoft)](https://learn.microsoft.com/en-us/azure/architecture/patterns/priority-queue) — "Multiple queues": compare one and several consumer pools
  Done: you can say why two queues with shared workers are not enough.
- **Deep dive: retries, duplicates and provider failure** — The provider doesn't answer in time. Was the message sent? You can't know.
  - Try again with backoff. Use the provider's idempotency key, if it has one
  - So a phone may show a message twice. Exactly once is impossible here
  - A circuit breaker per provider, and a second SMS provider
  - "Unknown device"? Delete this token
  Learn: [Set the lifespan of a message (Firebase)](https://firebase.google.com/docs/cloud-messaging/customize-messages/setting-message-lifespan) — "Lifetime of a message"
  Done: you can explain "accepted", "delivered" and `collapse_key`.

### Build
- **Draw it from memory in 35 minutes** — Do this first, with all pages closed. Use paper and a timer, and speak aloud.
  1. 10 minutes: questions, three numbers, endpoint, tables. Next 10: the way of one order confirmation.
  2. Next 12: a campaign meets a login code, then a provider fails. Last 3: what you would measure.
  3. Study the topics, 5 minutes each. Then give one point for each of these 12.
  4. Idempotency key, preferences, templates, queue per channel, urgent apart from adverts, second provider.
  5. DLQ (day 43), webhooks, deleting old tokens, daily limit, quiet hours by time zone, stopping a campaign.
  6. Draw the missing parts again without looking, in 10 minutes.
  Done: a score out of 12, and a complete second drawing. 8 points are good.

### Prove
- Q: How do you limit a user to three marketing messages a day across channels?
  A: The router adds one to a Redis counter for this user and day, in one atomic step, before it queues anything. Above three, the message is dropped or goes into a summary. One counter for all channels means that two workers can't both send. Login codes skip it.
- Q: The preference changed after the message was queued. Which wins?
  A: The new one. A campaign can wait in the queue for an hour, so for adverts I check again just before sending. That costs one read from the cache, and nobody gets an advert after unsubscribing.
- Q: How do you send at 9 am local time to users worldwide?
  A: I store each user's time zone by name, such as `Europe/Paris`, and make one job per zone. A time zone library finds the right moment, because summer time changes the offset. I spread each job over some minutes.

### Read
- [Timeouts, retries, and backoff with jitter (AWS)](https://builder.aws.com/content/3EumjoZascWd1oZiEgL8ORlv3qE/timeouts-retries-and-backoff-with-jitter) — when a retry is safe

## Day 63: Design YouTube or Netflix
Goal: Design video upload, transcoding and adaptive streaming, and explain where the money goes. Do the 35-minute drawing first.
Time: 85 minutes

### Learn
- **Requirements and numbers** — Users upload videos, and watch them on any device and any network.
  Word: bitrate — how many bits one second of video needs, such as 5 Mbit
  - Assume 100 million viewers a day, 1 hour each, at 5 Mbit/s
  - On average 4.2 million watch at once: 21 Tbit/s. That decides the design
  - 500 hours arrive per minute. So 30,000 encoders are busy, for one rendition
  Learn: [Design YouTube (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/youtube) — "Functional Requirements" to "Non-Functional Requirements", then "Background: Video Streaming"
  Done: you can calculate the 21 Tbit/s on paper.
- **API and data model** — The database holds facts. The video itself lies in object storage, in thousands of small files.
  Word: segment — a few seconds of video as one file
  Word: rendition — one version of the video, such as 720p at 3 Mbit/s
  Word: manifest — a text file that lists all renditions and segments
  - `POST /videos` starts an upload in parts. `GET /videos/{id}/manifest` starts watching
  - `video(video_id, owner_id, status)`, `rendition(video_id, height, bitrate)`
  - Views are events (day 60), never `UPDATE` on one row
  Learn: [How video works (HowVideo.works)](https://howvideo.works/) — "HLS" and "Manifest Files"
  Done: you can list the requests from "play" to the first picture.
- **Transcoding pipeline** — Transcoding turns the original into all renditions. Cut it into pieces, so many machines work at once.
  - A graph of tasks: check, cut, encode, preview pictures, copyright check, publish
  - 1 hour in pieces of 10 seconds, 5 renditions: 1,800 small tasks
  - A failed task repeats only its own piece. So cheap spot machines (day 56) fit
  Learn: [Design YouTube (ByteByteGo)](https://bytebytego.com/courses/system-design-interview/design-youtube) — "Directed acyclic graph (DAG) model" and "Preprocessor"
  Done: you can draw the graph, and mark what runs at the same time.
- **Deep dive: adaptive bitrate** — The train enters a tunnel, and the picture gets worse, but it doesn't stop.
  - The player knows its download speed and its buffer, the seconds loaded ahead. So it chooses the next rendition
  - Servers only hand out files
  - Short segments adapt faster, but mean more requests and larger files
  Learn: [How video works (HowVideo.works)](https://howvideo.works/) — "Adaptive Bitrate Streaming"
  Done: you can say who decides the quality, and from which two facts.
- **Deep dive: CDN strategy and popularity** — A few videos get most of the views, and millions get almost none.
  - Popular: copy them to the edges at night, before anybody asks
  - Rare: fetch on demand, through an origin shield (day 9)
  - Popular videos deserve slower, better encoding: 30% smaller files save 30% traffic
  Learn: [How Netflix Works With ISPs (Netflix)](https://about.netflix.com/en/news/how-netflix-works-with-isps-around-the-globe-to-deliver-a-great-viewing-experience) — "How Does Open Connect Work?", from 2016
  Done: you can say why Netflix can copy in advance, and YouTube only partly.

### Build
- **Draw it from memory in 35 minutes** — Do this first, with all pages closed. Use paper and a timer.
  1. 10 minutes: questions, traffic, endpoints, tables. Next 10: upload, then watching. Next 12: transcoding, then the CDN. Last 3: failures.
  2. Study the topics, 5 minutes each. Then give one point for each of these 10.
  3. Traffic, upload in parts, task graph, repeating a piece, renditions, manifest, CDN with shield, player rule, views as events, signed URLs.
  Done: a score out of 10, and the missing parts drawn in.
- **Make your own stream** — 20 minutes: watch a real stream adapt, then write the player's rule in Python.
  1. Open the [hls.js demo](https://hlsjs.video-dev.org/demo/) in Chrome. Press F12, and choose "Slow 4G" under Network. Reload, play, and read the quality under "Quality-levels".
  2. Write `play(seg)` for 180 seconds of video. Bitrates: 1, 3 and 5. The network gives 8 Mbit/s, but 1.5 from second 60 to 120.
  3. Each download takes `rate * seg / speed` seconds and empties the buffer. Then add `seg`. Above 20 seconds, wait.
  4. Rule: start with 1. Then take the highest bitrate below 80% of the last speed.
  5. Add up the seconds with an empty buffer, after the start. Compare with "always 5", and segments of 2 and 6 seconds.
  Done: the rule never stops, at 3.5 to 3.6 Mbit/s on average. "Always 5" stops for 24 to 31 seconds. Short segments need 90 requests instead of 30.

### Prove
- Q: How does live streaming differ?
  A: Nothing can be prepared. I encode while it happens, and publish each segment when it is finished. Everybody wants the same newest segment, so the CDN must join equal requests. Shorter segments mean less delay.
- Q: How do you count views accurately at this scale?
  A: Players send events with a session ID to Kafka. A stream job drops doubles and bots, checks the rule, such as 30 seconds watched, and adds up. A nightly batch job corrects the number.
- Q: Playback starts slowly for some users. What do you check?
  A: I split the start into manifest, permission and first segments, and compare regions, providers and devices. Typical causes are CDN misses, a far CDN server, and a first segment in too high quality.

### Read
- [Open Connect Overview (Netflix, PDF)](https://openconnect.netflix.com/Open-Connect-Overview.pdf) — how the servers are filled at quiet times

## Day 64: Design Uber
Goal: Design driver tracking and matching, so that one driver never gets two rides and matching takes seconds. Do the 35-minute drawing first.
Time: 90 minutes

### Learn
- **Requirements and numbers** — Drivers report where they are, riders ask for a ride, and the system brings the two together.
  - Assume 2 million drivers online who report every 4 seconds: 500,000 writes per second
  - Assume 25 million rides a day: only 290 per second
  - A position is worthless after seconds, but a ride must never be lost
  Learn: [Design Uber (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/uber) — "Functional Requirements" and "Non-Functional Requirements"
  Done: you can say why one database for both is a bad idea.
- **API and data model** — Two kinds of data need two kinds of storage: one safe, one very fast.
  - `POST /rides` and `POST /rides/{id}/accept`. Positions and offers use one open connection
  - Database with transactions: `ride(ride_id, rider_id, driver_id, status, version, price)`
  - In memory: `driver(driver_id, status, cell, lat, lng)`, forgotten after 15 silent seconds
  - Old positions go through a log to cheap storage
  Learn: [Design Uber (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/uber) — "Defining the Core Entities" and "API or System Interface"
  Done: you can name the storage for each field, with a reason.
- **Flow** — From "request a ride" to two phones that show the same trip.
  - Positions are kept by map cell, such as an H3 hexagon (day 29)
  - A request looks in its own cell, then in the ring around it
  - For 20 free drivers, calculate the travel time by road
  - Offer the ride to the first one. After a yes, both phones get updates
  Learn: [Design Uber (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/uber) — "3) Upon request, riders should be matched with a driver who is nearby and available"
  Done: you can say why only 20 drivers get the exact calculation.
- **Deep dive: no double assignment** — Two riders want the same driver in the same moment. Only one may get them.
  - Lease in memory (day 33): one atomic step from `available` to `offered`, for 10 seconds
  - No answer in time? The lease ends, and the next driver is asked
  - Memory can forget, so a unique index in the database allows one active ride
  Learn: [Design Uber (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/uber) — "3) How do we prevent multiple ride requests from being sent to the same driver simultaneously?"
  Done: you can say what happens if the lease is lost and the driver accepts two rides.
- **Deep dive: better matching and surge** — The nearest driver for one rider can mean a long way for the next.
  Word: surge — a higher price while more people want rides than there are drivers
  - Collect the requests of two seconds, and choose the pairs together
  - Surge: a stream job counts requests and free drivers per cell, over some minutes
  - The price that the rider saw stays fixed
  Learn: [Matching (Uber)](https://www.uber.com/us/en/marketplace/matching/) — "How batched matching works"
  Done: you can draw two riders and two drivers for whom "nearest first" is worse.

### Build
- **Draw it from memory in 35 minutes** — Do this first, with all pages closed. Use paper and a timer.
  1. 10 minutes: questions, two rates, endpoints, tables. Next 10: one ride from request to trip. Next 12: double assignment, then matching. Last 3: failures.
  2. Study the topics, 5 minutes each. Then give one point for each of these 10.
  3. Both rates, positions in memory, map cells with neighbours, travel time, lease, unique index, ride states, fixed price, split by cell, lost network.
  Done: a score out of 10, and the missing parts drawn in.
- **Matching simulator** — 20 minutes of plain Python: a city of 20 × 20 km with random points.
  1. Make 500 riders and 5,000 drivers. Each rider in turn gets the nearest free driver. Print the average distance.
  2. Now as a group: for every two riders, swap their drivers if the sum gets shorter. Repeat until nothing changes.
  3. Do both again with 600 drivers.
  4. Run 500 requests in 50 threads. Each walks through its drivers, nearest first: check if free, sleep 1 ms, take.
  5. Count drivers with two rides. Then put check and take under one lock, without the sleep.
  Done: the group saves 1% with 5,000 drivers, and about 15% with 600. Without the lock, some drivers have two rides.

### Prove
- Q: Why not store driver locations in PostGIS?
  A: 500,000 changes per second would rewrite the index all the time, fill the log, and keep vacuum busy (day 17), for values that are old after seconds. Memory with an end time fits. If a server dies, all drivers report again within 4 seconds.
- Q: What if a city-centre cell has 5,000 drivers?
  A: I use smaller cells there, and split the load by cell, not by city. A search starts with the rider's own cell, adds rings until it has enough, and keeps 20 for the slow travel-time step.
- Q: The driver's app crashes mid-trip. What happens?
  A: The trip lives on the server, so nothing is lost. The app asks for the ride again, and sends saved positions. After a long silence, support gets an alert.

### Read
- [Aggregation (H3 docs)](https://h3geo.org/docs/highlights/aggregation/) — why hexagons suit maps of demand

## Day 65: Design Yelp (Proximity Service)
Goal: Design "restaurants near me" over 200 million places, and justify the index that you choose. Do the 35-minute drawing first.
Time: 75 minutes

### Learn
- **Requirements and numbers** — Users search for places nearby by category, look at details, and write reviews.
  - Assume 200 million places, and 100 million users a day with 5 searches each
  - That is 5,800 searches per second. At a peak of 3.5 times, 20,000
  - Places change rarely: perhaps a few per second. Uber (day 64) was the opposite
  Learn: [Design Yelp (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/yelp) — "Functional Requirements" and "Non-Functional Requirements". The rest needs a paid account
  Done: you can name two differences to Uber, and what each changes.
- **API and data model** — One search, one page per place, and one small index that answers "what is near?".
  - `GET /search?lat=&lng=&radius=&category=&cursor=`
  - `place(id, name, lat, lng, cell, category, rating_sum, rating_count)`
  - `review(place_id, user_id, stars, text)`: one review per user and place, by a unique constraint
  - Index: 50 bytes per place, so 10 GB. That fits into memory
  Learn: [Proximity Service (Neel Mishra)](https://neelmishra.github.io/blog/hld/real-world/proximity-service.html) — "Requirements" to "API Design". One estimate there is wrong: find it
  Done: you have found it: 500 million users with 5 searches make 29,000 per second, not 5,000.
- **Flow** — First find candidates with the index, then measure, filter and sort them.
  - Take cells as large as the radius. Read yours and the 8 around it (day 29)
  - Remove what is too far away, closed, or in the wrong category
  - Sort by a mix of distance and rating, then fetch the details of 20
  - Cache IDs by cell and category. Nobody shares an entry for an exact position
  Learn: [Proximity Service (Neel Mishra)](https://neelmishra.github.io/blog/hld/real-world/proximity-service.html) — "The Two-Step Search Algorithm" and "Cache Key Design"
  Done: you can say why the distance is calculated after the cache.
- **Deep dive: geohash, quadtree or S2/H3** — You know all of them from day 29. Now choose one, and defend it.
  - Geohash: works in any database. But always ask 9 cells
  - Quadtree: adapts to crowded cities. But it lives in memory, and you must build it
  - S2 and H3: more even cells. But you need a library
  Learn: [Proximity Search (Hello Interview)](https://www.hellointerview.com/learn/system-design/deep-dives/proximity-search) — "Which Should You Use?"
  Done: you can defend your choice for places, and another one for taxis.
- **Deep dive: ratings and ranking** — One review with 5 stars should not beat 900 reviews with 4.8 on average.
  Word: Bayesian average — add some imaginary average reviews to each place
  - With 20 extra reviews of 3.7: one 5-star review gives 3.76, the 900 give 4.78
  - Add a review and change sum and count in one transaction
  - In crowded cells, keep a sorted list ready, instead of fetching 3,000 cafés
  Learn: [Bayesian averages (Algolia)](https://www.algolia.com/doc/guides/managing-results/must-do/custom-ranking/how-to/bayesian-average) — "Bayesian averages" and "How to calculate the Bayesian average"
  Done: you can calculate the 3.76.

### Build
- **Draw it from memory in 35 minutes** — Do this first, with all pages closed. Use paper and a timer.
  1. 10 minutes: questions, searches, index size, endpoint, tables. Next 10: one search. Next 12: the index, then ranking. Last 3: failures.
  2. Study the topics, 4 minutes each. Then give one point for each of these 10.
  3. Index size, copies, 9 cells, exact distance, too few results, filters, cache key, adding a review, fair rating, index updates.
  Done: a score out of 10, and the missing parts drawn in.
- **Index comparison** — 15 minutes: three indexes in SQLite, which Python already has.
  1. Choose 100 cities between latitude 48 and 49, at any longitude. Spread 300,000 places around them with `random.gauss(city, 0.05)`.
  2. Save `place(id, lat, lng, cell)`. The cell is your `encode` from day 29, with 5 letters. Add indexes on `(lat, lng)` and `cell`.
  3. Add `CREATE VIRTUAL TABLE box USING rtree(id, lat1, lat2, lng1, lng2)`, and fill it.
  4. Find all places within 2 km of a city (0.018 degrees up, 0.028 sideways): by latitude, by 9 cells, by box. Count rows.
  5. Repeat 5 degrees further east. Then search the city with one cell only.
  Done: about 8,000 to 12,000, 2,000 and 350 rows, for the same 250 to 300 places. In the empty area, latitude still reads as many. One cell alone misses many.

### Prove
- Q: Why is a composite index on (lat, lng) poor?
  A: With a range on latitude, the index can't narrow the longitude. So it reads a thin strip around the whole world. A cell code turns two numbers into one, and keeps most neighbours together.
- Q: Few results in a rural area. How do you respond?
  A: I search again with larger cells, until I have enough or reach a maximum radius. Three rounds at most, so it stays fast. I tell the user that the area is larger now.
- Q: How do you show places currently open?
  A: I store the weekly opening hours with the place's time zone, and check them during the search. An "open" mark in the cache would soon be wrong. Holidays get their own table, which wins over the weekly hours.

### Read
- [Redis geospatial](https://redis.io/docs/latest/develop/data-types/geospatial/) — the same search with two commands

## Day 66: Design Ticketmaster
Goal: Sell 50,000 seats to a million waiting people, without selling one twice or crashing. Do the 35-minute drawing first.
Time: 85 minutes

### Learn
- **Requirements and numbers** — Fans open an event, hold two seats for some minutes, and pay.
  - Assume 1 million people, who refresh every 10 seconds: 100,000 requests per second
  - 50,000 seats at 2 per buyer: only 25,000 purchases
  - A seat is never sold twice: here, being correct beats being available
  - The event page may be seconds old
  Learn: [Ticketmaster (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/ticketmaster) — "Functional Requirements" and "Non-Functional Requirements"
  Done: you can say why the 100,000 requests must never reach the booking database.
- **API and data model** — First hold the seats, then order. So you need two endpoints.
  - `POST /holds` with `event_id` and `seat_ids`. `POST /orders` with `hold_id` and an idempotency key
  - `seat(event_id, seat_id, price, status, hold_id, hold_expires_at)`
  - `hold(hold_id, user_id, expires_at)`, and `order` with a unique `hold_id`
  - Partition by event: buyers fight only inside one event
  Learn: [Ticketmaster (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/ticketmaster) — "Defining the Core Entities" and "API or System Interface"
  Done: you can explain which double click each unique value stops.
- **Flow** — Follow one fan from the event page to the ticket in the mailbox.
  Word: admission token — a signed note that says "this person may buy now"
  - The event page comes from the CDN. Then the fan waits for an admission token
  - Seat map, hold for 8 minutes, pay, confirm
  - The map may be old. Only the hold decides
  - The ticket email goes through an outbox (day 27)
  Learn: [Ticketmaster (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/ticketmaster) — "3) Users should be able to book tickets to events"
  Done: you can draw it with six boxes.
- **Deep dive: holds without double booking** — Two fans click the same seat. One short transaction decides who wins.
  - Lock the chosen seats in ID order, with `FOR UPDATE` (day 18)
  - Hold them only if free, or if the old hold ran out
  - Fewer rows than wanted? Roll back everything
  - A lock in Redis may vanish when its server fails, so the database checks again
  Learn: [Ticketmaster (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/ticketmaster) — "Great Solution: Implicit Status with Status and Expiration Time" and "Great Solution: Distributed Lock with TTL"
  Done: you can say why no clean-up job is needed.
- **Deep dive: the waiting room** — Let in only as many people as the checkout can serve. The others queue.
  - 5,000 people inside for 5 minutes each: let in 1,000 per minute (day 12)
  - Everybody before the start gets a random place. Later ones join behind
  - The booking service refuses calls without a token, so bots can't skip the queue
  Learn: [Ticketmaster (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/ticketmaster) — "Great Solution: Virtual Waiting Queue for Extremely Popular Events"
  Done: you can calculate the 25 minutes until 25,000 buyers were inside.

### Build
- **Draw it from memory in 35 minutes** — Do this first, with all pages closed. Use paper and a timer.
  1. 10 minutes: questions, two numbers, endpoints, tables. Next 10: one purchase. Next 12: the hold, then the waiting room. Last 3: failures.
  2. Study the topics, 5 minutes each. Then give one point for each of these 10.
  3. CDN page, waiting room, token check, seat states, hold transaction, expiry, payment key, late payment, outbox, bot limits.
  Done: a score out of 10, and the missing parts drawn in.
- **Race 2,000 buyers** — 25 minutes with Python and SQLite, as on day 18, but now with holds.
  1. Make 100 rows `seat(id, status, user, until)` and a table `sale(seat, user)`. Each of 2,000 buyers, on 20 threads, wants two random seats.
  2. Wrong: count free seats, sleep 1 ms, set `user` and `until`, 0.2 seconds ahead. 5 ms later, half pay: set `sold`, and save two sales.
  3. Right: after `BEGIN IMMEDIATE`, one `UPDATE` demands `status = 'free' AND until < now`. Not two rows? Roll back. Paying now checks user and time.
  4. Count seats with two sales. Send 2,000 more buyers.
  5. Without a database: one `threading.Lock` per seat. Take two, 1 ms apart, and wait 1 second at most. Then sort the IDs first.
  Done: wrong sells about 5 to 20 seats twice, right none. The second wave buys more. Unsorted, some buyers block each other until the timeout. Sorted, none.

### Prove
- Q: Payment succeeds one second after the hold expired. What now?
  A: Before I charge the card, I set the hold to `paying`, which can't run out for some minutes. If a payment still comes late, I confirm it if the seats are free. If not, I pay the money back automatically.
- Q: Pessimistic or optimistic locking here?
  A: For chosen seats, one `UPDATE` with a condition is enough, and losers hear "no" at once. For "best available", all buyers want the same rows. There, `FOR UPDATE SKIP LOCKED` gives each different seats.
- Q: The database for a hot event is the bottleneck. Options?
  A: First I let in fewer people per minute. Then I answer seat maps from a cache, give the event its own database, and split it by section. 50,000 seats are few writes.

### Read
- [Building Waiting Room (Cloudflare)](https://blog.cloudflare.com/building-waiting-room-on-workers-and-durable-objects/) — how a real waiting room counts people worldwide

## Day 67: Design Dropbox
Goal: Design file sync that uploads only what changed, and never silently loses an edit. Do the 35-minute drawing first.
Time: 85 minutes

### Learn
- **Requirements and numbers** — A folder looks the same on all devices. You can share it, and get old versions back.
  - Assume 100 million users a day with 10 changes each: 12,000 per second
  - With 4 MB each: 46 GB per second. So not through your own servers
  - Files up to 50 GB, slow networks, and devices that were offline
  - Seconds of delay are fine, a lost edit isn't
  Learn: [Dropbox (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/dropbox) — "Functional Requirements" and "Non-Functional Requirements"
  Done: you can calculate both rates on paper.
- **Blocks and data model** — Cut each file into blocks of 4 MB. The name of a block is the hash of its content.
  Word: journal — a numbered list of all changes in one shared folder
  - `block(hash, storage_key)`: the same content is stored once, and never changes
  - `file_version(file_id, version, block_hashes, device_id)`: a file is a list of hashes
  - `journal(folder_id, seq, file_id, version)`: each device remembers its last `seq`
  Learn: [Streaming File Synchronization (Dropbox)](https://dropbox.tech/infrastructure/streaming-file-synchronization) — "Dropbox File Format" and "The Server File Journal (SFJ)"
  Done: you can say what a rename changes: one row, no block.
- **Flow** — The device asks which blocks are missing, sends only those, and then saves the new version.
  - Commit 1: "my file is now `h1, h2, h3`". Answer: "`h2` is missing"
  - Upload `h2` straight to storage. Commit 2 adds version and journal row together
  - Lock the folder's row before taking `seq`. Otherwise 8 may appear before 7
  - Other devices hold a long poll (day 3), then read the journal
  Learn: [Streaming File Synchronization (Dropbox)](https://dropbox.tech/infrastructure/streaming-file-synchronization) — "Dropbox Desktop Client Protocol"
  Done: you can say why a device would lose 7 if 8 came first.
- **Deep dive: conflicts** — Two people edit the same file offline. Both started from version 5, and both come back.
  - Every commit names its base version. This is optimistic locking (day 18)
  - The first becomes version 6. The second still says "based on 5", and is refused
  - Its device saves the edit next to the file, as a conflicted copy
  - Last-write-wins destroys work, so a person decides
  Learn: [What's a conflicted copy? (Dropbox Help)](https://help.dropbox.com/organize/conflicted-copy) — the first two sections
  Done: you can name both files in the folder afterwards.
- **Deep dive: chunking and deduplication** — Insert one byte at the start of a file, and every block of fixed size changes.
  Word: content-defined chunking — cut where the data shows a certain pattern, not every 4 MB
  - Now only the block around the change is new. It costs more CPU
  - One copy for all users saves space, but shows others that a file exists
  - Safer: share blocks only inside one account
  Learn: [Content Defined Chunking (restic)](https://restic.net/blog/2015-09-12/restic-foundation1-cdc/) — "Strategies" and "Content Defined Chunking"
  Done: you can draw four blocks before and after the insert, both ways.

### Build
- **Draw it from memory in 35 minutes** — Do this first, with all pages closed. Use paper and a timer.
  1. 10 minutes: questions, two rates, endpoints, tables. Next 10: one edit, from laptop to phone. Next 12: conflicts, then chunking. Last 3: failures.
  2. Study the topics, 5 minutes each. Then give one point for each of these 10.
  3. Folder watcher, hashes, missing blocks, direct upload, commit transaction, journal, long poll, conflicted copy, shared folders with rights, deleting old blocks.
  Done: a score out of 10, and the missing parts drawn in.
- **Mini sync client** — 25 minutes of plain Python. Dictionaries play the server and the two devices.
  1. Write `commit(path, base, hashes)`. It answers "conflict", the missing hashes, or adds a version and a journal row.
  2. Write `push` with 4 MB blocks and SHA-256, and `pull`, which reads the journal after the last `seq`.
  3. Push `os.urandom(100 * 2**20)`. Stop after 10 blocks, then push again. Then change one byte.
  4. Change the file on both devices before syncing. Save the refused one as a copy.
  5. Insert a byte at the start, and push. Then cut after each match of `rb"\x00\x00[\x00-\x03]"` instead.
  Done: 10 blocks, then 15, then 1. No edit is lost. The insert costs 26 blocks with fixed size, and 1 with the pattern.

### Prove
- Q: When can you delete a block?
  A: When no saved version uses it. Counters can become wrong, so a job lists all used blocks and deletes the others, if they are some days old. If a device hears "I have this block", I renew its age, because the commit comes later.
- Q: Why separate metadata from blocks?
  A: Metadata is small and needs transactions. Blocks are large, never change, and need cheap storage. So devices send blocks straight to storage, and moving a file changes one row.
- Q: A device was offline for a month. How does it catch up?
  A: It sends its last `seq` and gets the changes page by page. It loads only the newest versions. If the journal no longer goes back that far, it gets a full list and compares hashes.

### Read
- [Rewriting the heart of our sync engine (Dropbox)](https://dropbox.tech/infrastructure/rewriting-the-heart-of-our-sync-engine) — why correct sync is so hard

## Day 68: Design Google Docs
Goal: Explain how several people type in one paragraph, and all end up with the same text. Do the 35-minute drawing first.
Time: 90 minutes

### Learn
- **Requirements and numbers** — Several people edit one document, see each other's cursors, and can restore old versions.
  - Assume 5 million documents open at once, with 2 editors each: 10 million connections
  - At 200,000 per server (day 61): 50 servers
  - One in five types, 2 edits per second: 4 million in all, 0.8 per document
  - So one server can own a whole document
  Learn: [Real-time collaboration (Gabriel Anhaia)](https://dev.to/gabrielanhaia/design-a-real-time-collaboration-backend-ot-vs-crdt-step-by-step-2clo) — "The interview-grade definition"
  Done: you can calculate the 0.8 per document.
- **Data model and connection** — Don't save the text after each key. Save the edits, and sometimes the whole text.
  - `op(doc_id, revision, client_id, client_seq, payload)`: a log that only grows
  - `snapshot(doc_id, revision, storage_key)`, made every few hundred edits
  - Opening means: newest snapshot, plus all later edits
  - Edits travel by WebSocket (day 3) to the one server that owns the document
  Learn: [Real-time collaboration (Gabriel Anhaia)](https://dev.to/gabrielanhaia/design-a-real-time-collaboration-backend-ot-vs-crdt-step-by-step-2clo) — "Persistence: ops log + snapshots"
  Done: you can say why version history now costs almost nothing.
- **Deep dive: operational transformation** — The text is "abc". A inserts X at position 0, while B deletes position 2, the "c".
  Word: operational transformation (OT) — move the position of an edit, so that it still fits after other edits
  - Unchanged, B's edit would delete "b" in "Xabc". So OT moves it to position 3
  - The server numbers all edits, and transforms each against everything newer
  - A client has one unconfirmed message at most, and transforms incoming edits against it
  Learn: [Making collaboration fast (Google Drive Blog)](https://drive.googleblog.com/2010/09/whats-different-about-new-google-docs.html) — follow the example with Luiz and John
  Done: you can play the "abc" example on paper, with both orders.
- **Deep dive: CRDT alternative** — A CRDT (day 22) needs no server that decides. Each letter has its own ID, not a position.
  - An insert says "after letter 17", so the order of arrival doesn't matter
  - Good: long offline work, and devices without a server
  - Price: more data per letter, and deleted letters leave a mark
  - Say: OT for an online product with a server, CRDT for offline first
  Learn: [Real-time collaboration (Gabriel Anhaia)](https://dev.to/gabrielanhaia/design-a-real-time-collaboration-backend-ot-vs-crdt-step-by-step-2clo) — "Choosing: three questions"
  Done: you can choose for a notes app used on planes.
- **Ownership, failure and presence** — Each open document belongs to one server. It may die at any moment.
  - A lease (day 33) names the owner. A higher number shuts out the old one (day 40)
  - Save each edit before you send it to others
  - After a crash, clients repeat unconfirmed edits. `(client_id, client_seq)` stops copies
  - Cursors are sent a few times per second, but never saved
  Learn: [Real-time collaboration (Gabriel Anhaia)](https://dev.to/gabrielanhaia/design-a-real-time-collaboration-backend-ot-vs-crdt-step-by-step-2clo) — "Server architecture: what you actually deploy"
  Done: you can list the steps of the new owner.

### Build
- **Draw it from memory in 35 minutes** — Do this first, with all pages closed. Use paper and a timer.
  1. 10 minutes: questions, connections, edits, tables. Next 10: one edit, to all screens. Next 12: OT with "abc", then a dead server. Last 3: failures.
  2. Study the topics, 5 minutes each. Then give one point for each of these 10.
  3. Routing by document, lease, edit log, revisions, OT example, snapshots, repeating, cursors apart, removed rights, offline work.
  Done: a score out of 10, and the missing parts drawn in.
- **Tiny OT editor** — 30 minutes of plain Python: one server, three clients, and single letters.
  1. An edit is `(kind, position, letter, client)`. Write `transform(a, b)`: if `b` inserted before `a`, move `a` one right. Deleted? One left.
  2. Same position: an insert comes before a delete, and the lower client's insert first. Of two deletes, the second does nothing.
  3. Server: transform an edit against all newer revisions, save it, and send it to everybody.
  4. Client: type only when nothing is unconfirmed. Transform your edit and each incoming one against each other.
  5. Loop: at random, a client types, the server reads one message, or a client reads one. Keep each queue in order.
  6. After 1,000 edits and empty queues, compare the texts. Then move both inserts right at the same position.
  Done: all four texts are always equal. With the broken rule, most runs end differently.

### Prove
- Q: Why not lock the paragraph being edited?
  A: Others would have to wait, a lost connection leaves the lock until its timeout, and offline work is impossible. Locks fit where merging makes no sense, such as image files.
- Q: Two users insert different text at the same position. Which goes first?
  A: Any rule works if everybody uses the same one, such as the lower client ID first. Letters of one person should stay together, so two words don't mix.
- Q: 50,000 people open the same document. What changes?
  A: Almost all only read. They get the snapshot and then the edits, once per second, through relay servers. I hide their cursors and limit the editors. So the owner sends only to editors and relays.

### Read
- [Conflict resolution (Google Drive Blog)](https://drive.googleblog.com/2010/09/whats-different-about-new-google-docs_22.html) — the post before, with more examples of OT

## Day 69: Mock 3: Design a Ride-Sharing Carpool Service
Goal: Use the ideas of the case studies, days 59 to 68, on a new problem, with a strict clock of 45 minutes.
Time: 90 minutes

### Learn
- **Prompt and timing** — Read this 5 minutes before the mock. Don't open the third topic or the questions below yet.
  - The task: "Design a carpool app for commuters. Drivers publish tomorrow's route. Riders search and reserve seats. Both get messages. Payment comes after the ride."
  - Minutes 0 to 6: questions and numbers. 6 to 11: API and tables
  - 11 to 23: the whole design. 23 to 40: two deep dives
  - 40 to 45: failures, and a summary in three sentences
  Learn: [System Design Primer (GitHub)](https://github.com/donnemartin/system-design-primer#how-to-approach-a-system-design-interview-question) — "How to approach a system design interview question"
  Done: you can say the five parts and their minutes without looking.
- **Rubric out of 20** — You judge yourself as an interviewer would: 0 to 4 points for each of five parts, with a proof.
  Word: rubric — a list of what earns points
  - Numbers that change the design. API and tables that answer every question
  - A complete way through the system. Two deep dives that explain how, not product names
  - Clear speaking, on time
  - For each score, write down one sentence that you really said
  Learn: [Introduction (Hello Interview)](https://www.hellointerview.com/learn/system-design/in-a-hurry/introduction) — "Assessment", with its four parts
  Done: you can say what separates 2 points from 4 in a deep dive.
- **What to compare with afterwards** — Open this only after the mock. The trap: this is not Uber (day 64), because the rides are planned.
  - 1 million rides and 5 million searches a day: only 12 and 58 per second
  - 30 cells of 1 km per route: 30 million rows, 1.5 GB a day
  - So one database is enough. No live positions, no matching in seconds
  - Expected: cells of a route, safe seat counter, idempotent payment, reminders, cancelling
  Learn: [Carpooling System (techinterview.org)](https://www.techinterview.org/post/3233472750/lld-carpooling-system/) — "Route Matching" and "Detour Calculation". You don't need its Redis
  Done: you have marked every box in your drawing that only Uber needs.

### Build
- **Run, score and repair** — A practice interview of 45 minutes, recorded as on day 34. Then 30 minutes of honest work on your gaps.
  1. Paper, a timer and a recorder. Close everything else. Read the task aloud, and keep to the minutes above.
  2. Talk all the time, even alone. Stop at 45 minutes, even if something is missing.
  3. Score yourself in 10 minutes, with the recording. Then give your notes to a friend or an AI chat, for a second score.
  4. Compare with your scores of days 34 and 50, which had ten parts. Look at the weak parts, not only at the totals.
  5. Write down three gaps, and the day that repairs each. Repeat only the weakest deep dive, aloud, for 10 minutes.
  6. Draw one clean diagram, and write four trade-offs below it: "X gives me A but costs me B".
  Done: you have two scores, three gaps with day numbers, one clean diagram and four trade-offs. 14 of 20 is good.

### Prove
- Q: How do you find drivers whose route passes near both the rider's start and end?
  A: For each ride I save the cells that its route crosses, with their order: `route_cell(cell, date, ride_id, position)`. I look up rides near the start and near the end, and keep those in both lists, with the start first. Only for these few I calculate the exact detour.
- Q: Three riders request the last two seats. How do you stay correct?
  A: One transaction adds a reservation, unique per ride and rider, and runs `UPDATE ride SET seats_left = seats_left - 1 WHERE id = ? AND seats_left > 0`. The third rider changes zero rows, so I roll back and answer "full". No other lock is needed.
- Q: Which part of this product would you not build first?
  A: Live tracking, changing prices, and the best route for several riders. The heart is to find and reserve a planned ride. I say what I leave out, and what would bring it back: for example, many riders who can't find their driver.

### Read
- [Excalidraw](https://excalidraw.com/) — a free drawing board in the browser. Use it for the clean diagram

## Day 70: Design Typeahead (Search Autocomplete)
Goal: Show ten good suggestions within 100 ms after each key, and keep them fresh and safe. Do the 35-minute drawing first.
Time: 75 minutes

### Learn
- **Requirements and numbers** — You type "wea", and the search box offers "weather today" and nine more.
  Word: prefix — the letters typed so far
  - Assume 5 billion searches a day, with 6 requests each: 350,000 per second
  - 100 ms per answer: it must lie ready in memory
  - An hour old is fine. Something harmful must disappear in seconds
  Learn: [Search Autocomplete (AlgoMaster)](https://algomaster.io/learn/system-design-interviews/design-search-autocomplete-system) — "1. Clarifying Requirements". It counts fewer searches
  Done: you can calculate the 350,000 on paper.
- **Trie with precomputed top results** — A trie is a tree of letters: the way w, e, a leads to all words with "wea".
  - Reaching the node is fast. Collecting millions of words below "s" is slow
  - So each node keeps its ten best words ready
  - The simple version: a key-value map from each prefix to ten words
  - Save memory: 20 letters at most, and no rare searches
  Learn: [Search Autocomplete (AlgoMaster)](https://algomaster.io/learn/system-design-interviews/design-search-autocomplete-system) — "Precomputing the Top Five at Every Node" and "The Cost of Precomputed Lists"
  Done: you can draw the trie for cat, car and cart, with the best two at each node.
- **Building pipeline** — A job builds the lists every hour. The servers only read them, and never change them.
  Word: time decay — older searches count less, for example half after a week
  - Count searches per hour, with time decay
  - Remove what only a few people typed: it may be an address
  - Remove unsafe words, then save the result as a new version
  - Load it beside the old one, then switch in one step
  Learn: [Search Autocomplete (AlgoMaster)](https://algomaster.io/learn/system-design-interviews/design-search-autocomplete-system) — "5.2 Keeping Suggestions Fresh", without "Trending Queries"
  Done: you can list the five steps in order.
- **Deep dive: serving 350k/s** — The best request is the one that never reaches your servers.
  Word: debounce — wait until the typing stops for 100 ms, then ask once
  - Browser and CDN keep answers for some minutes, because short prefixes repeat
  - A late answer for "ne" must not replace the one for "new"
  - Shard by hash of the prefix. By letter, "s" gets far more than "x"
  Learn: [Search Autocomplete (AlgoMaster)](https://algomaster.io/learn/system-design-interviews/design-search-autocomplete-system) — "5.3 Handling the Request Volume". It prefers ranges: compare the reasons
  Done: you can defend hash or range.
- **Deep dive: trending and personal results** — An earthquake happens now, but the hourly list doesn't know it yet.
  - A stream job (day 46) counts the last 10 minutes, and finds sudden growth
  - Each server merges this small list with the normal one
  - Your own searches stay on the device, so the CDN can still share answers
  - Correct typing mistakes only if results are few
  Learn: [Search Autocomplete (AlgoMaster)](https://algomaster.io/learn/system-design-interviews/design-search-autocomplete-system) — "Trending Queries"
  Done: you can say where each of the three lists is merged.

### Build
- **Draw it from memory in 35 minutes** — Do this first, with all pages closed. Use paper and a timer.
  1. 10 minutes: questions, requests, endpoint, prefix map. Next 10: one key press, then the hourly build. Next 12: the load, then trends. Last 3: failures.
  2. Study the topics, 4 minutes each. Then give one point for each of these 10.
  3. Debounce, CDN, ten best ready, shard key, decay, version switch, trends, rare searches, blocklist, search works without suggestions.
  Done: a score out of 10, and the missing parts drawn in.
- **Build and time it** — 20 minutes of Python, with the words from Python's own source code as searches.
  1. Count words of 3 to 20 letters in all `Path(os.__file__).parent.glob("*.py")`, in lower case. Sort by count.
  2. Build a trie. Add the words from most to least frequent, so each node simply keeps the first ten.
  3. Fill a dictionary from each prefix to its ten words.
  4. Write `collect(prefix)`, which walks everything below the node and sorts. Compare all three for `s`, `con` and `continue`, with `perf_counter_ns`. Measure memory with `tracemalloc`.
  5. In an HTML page, fake answers with `setTimeout` and a random delay. Show that a late one wins. Then compare with the current text.
  Done: collecting takes about 2 ms for `s`, but microseconds for `continue`. The others always stay below 2 microseconds. The dictionary needs less memory than the trie.

### Prove
- Q: How do you remove an offensive suggestion immediately?
  A: The servers check a blocklist, a list of forbidden words, before each answer, and reload it often. I also purge the CDN. I keep 15 words per prefix, so ten are left. The next build removes it for good.
- Q: Why not use `LIKE 'pre%'` in SQL?
  A: An index finds the prefix, but the database must read all matches and sort them by count. For "s" that means millions. For a small tool it is fine.
- Q: Bots try to push their brand into suggestions. Defence?
  A: I count different users, not searches, and trust new accounts less. A word that grows too fast waits for a check by a person.

### Read
- [The Life of a Typeahead Query (Meta)](https://engineering.fb.com/2010/05/17/web/the-life-of-a-typeahead-query/) — one key press, step by step

## Day 71: Design a Web Crawler
Goal: Download a billion pages a month politely, without loops, without duplicates, and without losing progress. Do the 35-minute drawing first.
Time: 80 minutes

### Learn
- **Requirements and numbers** — A crawler starts with some addresses, downloads the pages, and follows their links to new ones.
  - Assume 1 billion pages a month: 390 per second
  - 100 KB each, 25 KB compressed: 25 TB a month, and only 77 Mbit/s
  - 1 second per download: 400 open at once (day 12). Few machines are enough
  - The real limit: one request per second for each site
  Learn: [Web Crawler (Neel Mishra)](https://neelmishra.github.io/blog/hld/real-world/web-crawler.html) — "Requirements"
  Done: you can say why more machines don't make one site faster.
- **Data model** — One page has many addresses. Without cleaning them, you download the same page again and again.
  Word: normalise (an address) — write all versions of one address the same way
  - Small letters for the host, no `#part`, no tracking such as `utm_source`
  - `url(url_hash, url, host, next_crawl_at, etag, content_hash, status)`
  - `host(host, robots_txt, crawl_delay, next_allowed_at)`
  - The pages go to object storage, many together in one large file
  Learn: [Web Crawler (Neel Mishra)](https://neelmishra.github.io/blog/hld/real-world/web-crawler.html) — "URL Deduplication" and "URL Database"
  Done: you can normalise three versions of one address.
- **Flow** — Choose an address, download, read, save, and put the new links back. Then again.
  Word: frontier — the list of addresses that still wait
  - Cache DNS and `robots.txt`, where a site says what is allowed
  - Limit size and time of each download
  - Put a queue between download and reading, so slow reading stops nothing
  - A crashed worker's address comes back after its lease (day 33)
  Learn: [Web Crawler (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/web-crawler) — "Data Flow" and "1) How can we ensure we are fault tolerant and don't lose progress?"
  Done: you can draw the circle with six boxes.
- **Deep dive: the frontier** — Two wishes fight: important pages first, but never two requests to one site at once.
  - Front queues sort by importance. Back queues: one for each host
  - A heap sorts the hosts by `next_allowed_at`
  - A worker takes the top host, loads one address, and puts the host back
  - Shard by host, so that one machine alone watches the delay
  Learn: [Web Crawler (Neel Mishra)](https://neelmishra.github.io/blog/hld/real-world/web-crawler.html) — "URL Frontier Design"
  Done: you can play three hosts and two workers on paper.
- **Deep dive: duplicates and traps** — A calendar has a link "next month", for ever. Your crawler would never leave it.
  Word: SimHash — a fingerprint of a text. Similar texts get similar fingerprints
  - Bloom filter (day 28): 1.25 GB per billion addresses, at 1% false positives
  - Same text: compare hashes. Almost the same: SimHash
  - Against traps: limit depth, address length and pages per host
  Learn: [Web Crawler (Neel Mishra)](https://neelmishra.github.io/blog/hld/real-world/web-crawler.html) — "Content Deduplication (SimHash)" and "Handling Spider Traps"
  Done: you can name one trap that each limit stops.

### Build
- **Draw it from memory in 35 minutes** — Do this first, with all pages closed. Use paper and a timer.
  1. 10 minutes: questions, numbers, tables. Next 10: the circle of one page. Next 12: the frontier, then duplicates. Last 3: failures.
  2. Study the topics, 4 minutes each. Then give one point for each of these 10.
  3. Robots and DNS caches, two kinds of queues, delay, normalising, Bloom filter, content hash, traps, next visit, sharding by host, no internal addresses.
  Done: a score out of 10, and the missing parts drawn in.
- **Polite crawler** — 25 minutes of Python, against your own endless little web, not strangers.
  1. With `http.server`, start three ports. Page `/5` links to `/6`, `/6?utm_source=x` and `/private/5`. `robots.txt` forbids `/private`.
  2. Save normalised addresses in SQLite: `url(url, host, depth, done)`, starting at `/0`, at most 10 deep. Ask `urllib.robotparser` and your Bloom filter first.
  3. Three `asyncio` workers share a heap of `(next_time, host)`. Download with `asyncio.to_thread(urlopen, url)`, and log host and time.
  4. Stop with `os._exit(1)` after 15 pages. At the next start, fill filter and heap from the tables. Each host waits one second first.
  5. Print the smallest gap per host. Then start fresh, without removing `?utm_source=x`.
  Done: 33 addresses, no gap below 1 second, even around the crash. One page may load twice. Without normalising: 63.

### Prove
- Q: How do you decide when to recrawl a page?
  A: If it changed since my last visit, I come back sooner. If not, later. Important pages get shorter times. I send the ETag (day 9), so an unchanged page costs almost nothing. Sitemaps, lists made by the site, help too.
- Q: What does a Bloom filter false positive cost here?
  A: I skip a new page, because I think I know it. At 1% that is fine for most pages. For important ones, I check the real table as well. It never causes a second download.
- Q: Many pages need JavaScript to display content. What do you do?
  A: Running a real browser costs many times more than a download. I load the HTML first. Only valuable pages with almost no text go to a separate group of browsers, with strict time limits.

### Read
- [Crawl budget (Google)](https://developers.google.com/search/docs/crawling-indexing/large-site-managing-crawl-budget) — how Google limits its own crawler
- [RFC 9309: Robots Exclusion Protocol](https://datatracker.ietf.org/doc/html/rfc9309) — the rules of `robots.txt`

## Day 72: Design a Distributed Message Queue
Goal: Design a log like Kafka, from files to consumer groups, and say exactly what it guarantees. Do the 35-minute drawing first.
Time: 85 minutes

### Learn
- **Requirements and numbers** — Many programs write messages, and others read them. Now you build what days 44 and 45 used.
  - Assume 1 million messages of 1 KB per second: 1 GB per second
  - With 3 copies: 3 GB per second, and 1.8 PB in 7 days
  - At 40 TB of disk per broker: 46 brokers
  - Keep messages after reading, so others can read them again
  Learn: [Kafka Design (Apache Kafka)](https://kafka.apache.org/44/design/design/) — "Motivation" and "Push vs. pull"
  Done: you can calculate the 46 brokers.
- **Storage layout** — A partition is a row of files. New messages go to the end of the last one.
  Word: sparse index — a list with the position of only some messages, such as every 100th
  - A file (segment) is full? Start a new one, named after its first offset
  - To read: nearest entry in the index, then a short walk
  - Writing at the end is fast
  - After 7 days, delete whole files
  Learn: [Kafka storage internals (Strimzi)](https://strimzi.io/blog/2021/12/17/kafka-segment-retention/) — "The topic partition structure on the disk" and "How does indexing work within a partition?"
  Done: you can find offset 3,210 in files that start at 0, 2,082 and 3,123.
- **Produce and consume flow** — Follow one message from the producer, through brokers, to a consumer.
  - The hash of the key chooses the partition. The producer collects a batch
  - Leader saves, followers copy. All in the ISR have it: committed (day 44)
  - Consumers read from their offset, then save the new one
  - 100 partitions: at most 100 readers per group
  Learn: [Inside the Kafka Broker (Confluent)](https://developer.confluent.io/courses/architecture/broker/) — "The Produce Request" and "The Fetch Request"
  Done: you can draw both ways, and mark the ack.
- **Deep dive: replication and lost data** — The leader says "saved", and dies. Is the message still there?
  - Ack from the leader alone: it may be lost
  - Ack from all in the ISR: safe only with a minimum of 2
  - All of the ISR dead? Wait, or take an old copy and lose messages
  - A higher number shuts out the old leader (day 40)
  Learn: [Kafka Design (Apache Kafka)](https://kafka.apache.org/44/design/design/) — "Unclean leader election: What if they all die?" and "Availability and Durability Guarantees"
  Done: you can choose for payments and for page views.
- **Deep dive: delivery and rebalancing** — One question decides: when does the consumer save its offset?
  - Before the work: at most once. After it: at least once
  - The broker finds repeated messages by producer ID and sequence number
  - Outside the queue, make the consumer idempotent (day 42)
  - A consumer joins or dies: move only a few partitions (day 45)
  Learn: [Kafka Design (Apache Kafka)](https://kafka.apache.org/44/design/design/) — "Message Delivery Semantics"
  Done: you can explain each of the three guarantees in one sentence.

### Build
- **Draw it from memory in 35 minutes** — Do this first, with all pages closed. Use paper and a timer.
  1. 10 minutes: questions, numbers, commands. Next 10: files, then one message. Next 12: a dead leader, then a dead consumer. Last 3: failures.
  2. Study the topics, 5 minutes each. Then give one point for each of these 10.
  3. Storage size, segments with index, batches, leader and ISR, minimum of 2, Raft for metadata, groups, deleting, slow consumers, hot partition.
  Done: a score out of 10, and the missing parts drawn in.
- **Segment log in Python** — 25 minutes of plain Python: one partition, as real files on your own disk.
  1. A record is its length, its `zlib.crc32`, and the text. `append(messages)` writes a batch, then calls `os.fsync` once.
  2. Above 1 MB, start a new file, named after its first offset. Remember the position of every 100th message.
  3. Write `read(offset, max)`, which uses these positions, and `expire(keep)`, which deletes the oldest files.
  4. At the start, cut the last file at the first broken record. Test: 5,000 messages of 1,000 bytes, half a message, then `os._exit(1)`.
  5. Measure 1,000 messages with one `fsync` each, and 20,000 in batches of 500.
  Done: all 5,000 messages are back, and the next gets offset 5,000. Batches are at least 20 times faster.

### Prove
- Q: Why do consumers pull instead of the broker pushing?
  A: Each reads at its own speed, so a slow one only falls behind. It can take large batches, or go back. To avoid empty answers, the broker waits for enough data, or a time limit.
- Q: You need more partitions on a keyed topic. What breaks?
  A: The hash now leads to other partitions. So messages of one key lie in different places, and their order is lost. I plan more partitions from the start, or switch to a new topic.
- Q: When would you choose a traditional queue such as SQS or RabbitMQ?
  A: For single tasks with their own ack, delay or retry, where order doesn't matter. In a log, one bad message blocks its partition. In a queue, other workers go on.

### Read
- [Using logs to build a solid data infrastructure (Confluent)](https://www.confluent.io/blog/using-logs-to-build-a-solid-data-infrastructure-or-why-dual-writes-are-a-bad-idea/) — why logs are so useful

## Day 73: Design an Ad Click Aggregator
Goal: Count billions of clicks per advert and minute, for live charts and exact bills. Do the 35-minute drawing first.
Time: 85 minutes

### Learn
- **Requirements and numbers** — Somebody clicks an advert and lands in a shop, which sees clicks per minute and pays for each.
  - Assume 10 billion clicks a day: 116,000 per second, at peak 500,000
  - At 200 bytes each: 2 TB a day
  - The redirect is instant. Charts may be a minute late
  - Bills must be exact and repeatable
  Learn: [Ad Click Aggregator (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/ad-click-aggregator) — "Functional Requirements" and "Non-Functional Requirements".
  Done: you can say why charts and bills need different paths.
- **API and data model** — One endpoint takes the click, and one table holds the finished counts.
  Word: impression — one advert shown once to one person, with its own ID
  - `GET /click?imp_id&sig` answers with a redirect. The signature (day 50) stops invented IDs
  - Raw event: `(imp_id, ad_id, user_id, country, event_time)`
  - `ad_minute(ad_id, minute, country, clicks)` in a columnar database (day 30)
  Learn: [Ad Click Aggregator (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/ad-click-aggregator) — "Great Solution: Generate a Unique impression ID"
  Done: you can say which cheat the signature stops, and which the ID.
- **Flow** — One stream of clicks feeds two paths: a fast one for charts, an exact one for bills.
  - Check the signature, save to Kafka (key: `ad_id`), redirect
  - A stream job drops doubles, and counts per minute by event time (day 46)
  - Raw clicks also go to object storage. An hourly batch recounts them for bills
  Learn: [Ad Click Aggregator (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/ad-click-aggregator) — "Great Solution: Real-time Analytics With Stream Processing"; "Reconciliation"
  Done: you can draw both paths.
- **Deep dive: exactly-once totals** — The job writes its counts, and crashes before saving its position. So it counts the same clicks again.
  - A checkpoint holds the Kafka offsets and the counters together
  - Never write "plus 50". Write "the total is 350", so repeating changes nothing
  - Remember seen IDs, but only for some hours
  Learn: [Fault Tolerance (Apache Flink)](https://nightlies.apache.org/flink/flink-docs-stable/docs/learn-flink/fault_tolerance/) — "Exactly Once Guarantees" and "Exactly Once End-to-end"
  Done: you can play one crash in both ways.
- **Deep dive: late events and hot ads** — Some clicks arrive minutes late, and one famous advert gets most of them.
  - Send a minute's row when the watermark passes (day 46)
  - Late click? Send a corrected row. Very late ones count only in the batch
  - Hot advert: split its key into 16 parts, count each, then add up
  Learn: [Ad Click Aggregator (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/ad-click-aggregator) — "Hot Shards"
  Done: you can say why 16 parts need a second sum.

### Build
- **Draw it from memory in 35 minutes** — Do this first, with all pages closed. Use paper and a timer.
  1. 10 minutes: questions, numbers, endpoint, table. Next 10: one click on both paths. Next 12: a crash, then a hot advert. Last 3: failures.
  2. Study the topics, 5 minutes each. Then give one point for each of these 10.
  3. Signature, fast redirect, Kafka key, event time, dropping doubles, overwriting totals, raw archive, batch comparison, split key, Kafka down.
  Done: a score out of 10, and the missing parts drawn in.
- **Count with chaos** — 20 minutes of plain Python: 1 million clicks, and a job that crashes three times.
  1. Make clicks `(arrival, id, ad, minute)`: one hour, 100 adverts. 5% arrive up to 3 minutes late, 5% come twice. Sort by arrival.
  2. Exact answer: count each ID once.
  3. The job takes 10,000 clicks, skips known IDs, and adds the new counts to the dictionary `results`.
  4. Every 50,000 clicks, save position, known IDs and running totals. Crash after 240,000, 540,000 and 890,000. Go back to the checkpoint, but keep `results`.
  5. Now overwrite `results` with the running totals instead. Then also remove the check for known IDs.
  Done: adding counts about 11% too many. Overwriting is exact in every row. Without the ID check, it is 5% too many.

### Prove
- Q: The stream total and batch total differ by 0.3%. What do you do?
  A: The bill uses the batch, because it sees all late clicks. I correct the chart from it. I split the difference into late clicks, doubles and filters, to find bugs. Above an agreed limit, I get an alert.
- Q: Should the redirect wait for Kafka to confirm?
  A: Only very briefly. If Kafka is silent, I save the click on the local disk, redirect, and send it later. If that machine dies, we lose a few clicks. That is better than an unreachable shop.
- Q: How do you count unique users per ad per day cheaply?
  A: I keep a HyperLogLog (day 28) per advert and minute: at most 12 KB, about 1% error. 1,440 minutes merge into one day, without counting anybody twice. For bills, the batch counts exactly.

### Read
- [Real-Time Exactly-Once Ad Event Processing (Uber)](https://www.uber.com/blog/real-time-exactly-once-ad-event-processing/) — this design in a real company

## Day 74: Design Top-K and a Leaderboard
Goal: Serve "the top 100 videos of this hour" and "my rank among 50 million players", and say why they need different designs. Do the 35-minute drawing first.
Time: 75 minutes

### Learn
- **Two problems, not one** — "Top videos" needs only the biggest of very many items. A leaderboard needs the exact rank of every player.
  Word: top-K — the K biggest items, such as the 100 most viewed videos
  - Videos: assume 1 million views per second. Small errors are fine
  - Players: assume 50 million, with 10,000 new scores per second. Ranks must be exact
  - First ask which one is meant
  Learn: [YouTube Top K (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/top-k) — "Functional Requirements" and "Non-Functional Requirements"
  Done: you can name one requirement that only the leaderboard has.
- **Leaderboard with sorted sets** — A Redis sorted set (day 59) keeps 50 million players in order, and finds a rank quickly.
  - `ZADD` sets a score, `ZREVRANK` gives the rank, `ZREVRANGE` the top or the neighbours
  - Assume 100 bytes per player: 5 GB, so one server is enough
  - Save each result in a database first, to rebuild Redis
  - Equal scores? `score × 10,000,000 − season_second` puts the earlier first (up to 115 days)
  Learn: [Real-time Gaming Leaderboard (ByteByteGo)](https://bytebytego.com/courses/system-design-interview/real-time-gaming-leaderboard) — "Redis solution"
  Done: you can find the two players above and below rank 361.
- **Exact top-K by stream** — Ten workers share the views. Each keeps its own top 100, and one merger combines the lists.
  - Partition by `video_id`: all views of one video reach one worker
  - So its counts are exact, and so is the merged list
  - With random partitions, a video that is second everywhere can be missed
  Learn: [YouTube Top K (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/top-k) — "Sharding Ingestion" and "Batching Ingestion"
  Done: you can show the trap with three workers and top 1.
- **Deep dive: approximate counts in little memory** — One exact counter per video needs gigabytes. A count-min sketch (day 28) stays small.
  - 5 rows × 1 million counters × 8 bytes: 40 MB, however many videos come
  - Keep a list of the best 100 estimates beside it
  - It never counts too low, but often too high. So never pay people by it
  Learn: [YouTube Top K (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/top-k) — "5) Can we make use of approximations to improve performance?"
  Done: you can say why the sketch needs the list.
- **Deep dive: sliding windows and sharded ranks** — Two favourite follow-up questions: "the last 60 minutes", and "500 million players".
  - Keep one counter per minute. Each minute, add the newest and subtract the 61st
  - Shard by score range: rank = players in higher shards + rank inside yours
  - Shard by player ID: writes spread well, but a rank asks every shard
  Learn: [Real-time Gaming Leaderboard (ByteByteGo)](https://bytebytego.com/courses/system-design-interview/real-time-gaming-leaderboard) — "Scaling Redis"
  Done: you can calculate one rank over three score ranges.

### Build
- **Draw it from memory in 35 minutes** — Do this first, with all pages closed. Use paper and a timer.
  1. 5 minutes: questions and numbers for both. Next 15: top videos, with the last hour. Next 12: the leaderboard. Last 3: failures.
  2. Study the topics, 5 minutes each. Then give one point for each of these 10.
  3. Partition key, local lists, merger, minute counters, cache. Checked scores, database first, sorted set, equal scores, sharding by score.
  Done: a score out of 10, and the missing parts drawn in.
- **Sketch versus truth** — 15 minutes of Python. Find out when a sketch gets the top 100 right.
  1. Take `positions` and the count-min sketch from day 28, now with 5 rows of 5,000 counters.
  2. Make 1 million views of 100,000 videos. Video number i gets weight 1/i, as on day 28.
  3. Count with the sketch and a `Counter`. Save new estimates in `top`. Above 1,000 entries, keep the best 100.
  4. Compare your top 100 with the true one, and the memory.
  5. Repeat with equal weights for all videos.
  Done: with 1/i, about 99 of 100 are right. With equal weights, nearly none: the errors are bigger than the differences.

### Prove
- Q: How do you stop players submitting fake scores?
  A: The app never sends a score. The game server calculates it from the moves. Each match has an ID, so a result counts once. Somebody checks impossible scores first.
- Q: Redis lost the last second of updates on failover. Fix?
  A: The database saved each result first. So I take the results since shortly before the crash, and set those totals again. Setting twice does no harm, but adding twice does.
- Q: How would you show the top 100 among a user's friends?
  A: I don't keep a list per user. I load the friends' IDs, get all scores with one `ZMSCORE` call, and sort them. A few hundred numbers take well under a millisecond.

### Read
- [Redis sorted sets (Redis)](https://redis.io/docs/latest/develop/data-types/sorted-sets/) — "Updating the score: leaderboards"

## Day 75: Design a Payment System
Goal: Design a checkout where no crash or retry charges twice, or loses money unnoticed. Do the 35-minute drawing first.
Time: 90 minutes

### Learn
- **Requirements and numbers** — A shop platform takes card payments through a provider such as Stripe, and pays its sellers.
  - Assume 1 million payments a day: 12 per second, at peak 200
  - Speed is easy. Being correct is hard
  - Never store card numbers. The provider's form takes them, and returns a token
  Learn: [Payment System (Pragmatic Engineer)](https://newsletter.pragmaticengineer.com/p/designing-a-payment-system) — "Step 1", then "Hosted payment page"
  Done: you can say why one database is enough here.
- **API and data model** — One endpoint and a few tables carry the design. Two unique keys protect it.
  - `POST /payments` with an `Idempotency-Key` (day 4)
  - `payment(payment_id, order_id, amount_cents, currency, status, provider_ref)`
  - One open or paid payment per `order_id`: a page reload may bring a new key
  - Whole cents only. Status only moves forward
  Learn: [Payment System (Pragmatic Engineer)](https://newsletter.pragmaticengineer.com/p/designing-a-payment-system) — "APIs for payment service" and "The data model for payment service"
  Done: you can list all states up to `refunded`.
- **Flow** — First save what you are about to do, then call the provider, then save the result.
  - Save `processing` and commit. Then call, with your payment ID as key
  - The result comes as an answer or a webhook. Both run the same code
  - Success: status, ledger and outbox (day 42) change in one transaction
  Learn: [Payment System (Pragmatic Engineer)](https://newsletter.pragmaticengineer.com/p/designing-a-payment-system) — "Pay-in flow" and "PSP integration" (PSP means provider)
  Done: you can draw one payment with six boxes.
- **Deep dive: the unknown result** — The provider doesn't answer in time. Has the customer paid or not?
  Word: sweeper — a job that regularly looks for stuck rows
  - Never repeat with a new key: that can charge twice
  - The sweeper asks the provider, or repeats with the same key
  - Webhooks come twice and unordered. Check signature, event ID and status
  Learn: [Designing robust APIs with idempotency (Stripe)](https://stripe.com/blog/idempotency) — "Planning for failure" and "Making liberal use of idempotency"
  Done: you can say what repairs a crash after the call.
- **Deep dive: ledger and reconciliation** — The ledger is the book of all money movements. Each has two sides with equal sums.
  Word: reconciliation — comparing your records with the provider's, line by line
  - 100 euros paid: debit "provider" 100, credit "seller" 97, credit "our fee" 3
  - Never change a row. Correct a mistake with a reverse entry
  - Each night, compare with the provider's file
  Learn: [Books, an accounting database (Square)](https://developer.squareup.com/blog/books-an-immutable-double-entry-accounting-database-service/) — "Double Entry Accounting Primitive" and "Immutability"
  Done: you can write the rows for a refund of 100 euros.

### Build
- **Draw it from memory in 35 minutes** — Do this first, with all pages closed. Use paper and a timer.
  1. 10 minutes: questions, endpoint, tables, states. Next 10: one payment. Next 12: a timeout, then the ledger. Last 3: failures.
  2. Study the topics, 5 minutes each. Then give one point for each of these 10.
  3. Card form, idempotency key, states, call outside the transaction, webhook, sweeper, ledger, outbox, refund, reconciliation.
  Done: a score out of 10, and the missing parts drawn in.
- **Unreliable provider test** — 25 minutes with Python and SQLite: 5,000 payments, and a provider that often goes silent.
  1. `charge(key, amount)` is the provider. It charges each new key once, queues two webhooks, and often (10%) times out.
  2. `pay(order)`: save as `processing`, commit, charge, `succeed(order)`. Before and after the charge, crash in 2% of cases.
  3. `succeed`, in one transaction: change `processing` to `succeeded`. If a row changed, write a debit and a credit.
  4. Shuffle the webhooks and lose half. A sweeper repeats stuck payments with the same key.
  5. Break it: the sweeper uses new keys. Or `succeed` ignores the old status.
  Done: 5,000 charges. Debits, credits and the provider's total are equal. New keys charge about 170 customers twice. Ignoring the status nearly doubles the ledger. Debits still equal credits, so only reconciliation finds it.

### Prove
- Q: The same idempotency key arrives with a different amount. What do you return?
  A: An error, 422 (day 4). I save a hash of the first request with the key, and compare. Returning the old result would hide a bug.
- Q: Why not hold a database transaction open while calling the provider?
  A: The call can take seconds, and would hold locks. And a rollback can't undo a charge. So I commit, call, and save the result in a second transaction. The sweeper repairs crashes.
- Q: How do you handle a partial refund for a seller already paid?
  A: I write new entries: money back to the customer, and a debit for the seller. Their balance may go below zero until the next payout. I lock the payment row, so that refunds never exceed the payment.

### Read
- [Stripe-like Idempotency Keys in Postgres (Brandur)](https://brandur.org/idempotency-keys) — the server side, with code

## Day 76: Design a Digital Wallet and a Stock Exchange
Goal: Move money safely between servers, and match orders fairly on one thread. Do the 40-minute drawing first.
Time: 90 minutes

### Learn
- **Wallet requirements and model** — People send money to each other. One database can't do it all.
  - Assume 1 million transfers, so 2 million account changes per second
  - At 10,000 changes per server: 200 servers, split by `account_id`
  - `account(account_id, balance)`, `transfer(transfer_id, from, to, amount, status)`, `entry(account_id, transfer_id, amount)`
  - No balance below zero. Entries explain every balance
  Learn: [Debit/Credit (TigerBeetle)](https://docs.tigerbeetle.com/concepts/debit-credit/) — from the start to "Immutability is Essential"
  Done: you can write both entries of one transfer.
- **Deep dive: cross-shard transfer** — Sender and receiver are on different servers, so no single transaction covers both. Use a saga (day 41).
  - Step 1: take the money, if there is enough. Step 2: give it
  - `transfer_id` makes repeating safe. If step 2 is impossible, refund
  - In between, an account "on its way" holds it. Totals always fit
  - Take first: late money is fine, invented money is not
  Learn: [First Temporal application (Temporal)](https://learn.temporal.io/getting_started/python/first_program_in_python/) — "Application overview" and "Workflow Definition"
  Done: you can say where the money is between the steps.
- **Exchange requirements and order book** — People offer to buy or sell shares. The best price goes first, then the earliest.
  Word: limit order — "buy 5, but pay 101 at most". A market order takes any price
  - Two sides, buy and sell. Each price has a queue
  - A map from order ID to place makes cancelling fast
  - Buy at 101 meets a waiting sell at 100: the price is 100
  Learn: [Exchange Matching Engine (Coinbase)](https://docs.cdp.coinbase.com/exchange/concepts/matching-engine) — first lines, "Price Improvement" and "Order Lifecycle"
  Done: you can play three orders on paper.
- **Deep dive: sequencer and determinism** — The same orders in the same sequence must always give the same trades.
  Word: sequencer — the one place that numbers all incoming orders
  - First save the numbered orders in a replicated log
  - One thread per share, all in memory: no locks, clock or random numbers
  - A second server reads the same log, and can take over
  Learn: [The LMAX Architecture (Martin Fowler)](https://martinfowler.com/articles/lmax.html) — "Keeping it all in memory"
  Done: you can say why a clock would break this.
- **Before and after matching** — The engine only matches. Everything slow happens before or after.
  - Before: set the buyer's money or the seller's shares aside
  - After: send trades as events, for balances and charts
  - Limit each client, and pause trading if the price jumps
  Learn: [Create a new order (Coinbase)](https://docs.cdp.coinbase.com/api-reference/exchange-api/rest-api/orders/create-new-order) — "Holds"
  Done: you can follow one order to the chart.

### Build
- **Draw both from memory in 40 minutes** — Do this first, with all pages closed. Use paper and a timer.
  1. 20 minutes wallet: numbers, tables, one transfer, a crash. 20 minutes exchange: order book, one order, a dead engine.
  2. Study the topics, 5 minutes each. Then give one point for each of these 10.
  3. Split by account, safe debit, repeatable steps, money on its way, daily comparison. Risk check, sequencer, log, single thread, second server.
  4. Write down why only the wallet spreads out.
  Done: a score out of 10, and the missing parts drawn in.
- **Matching engine** — 25 minutes of plain Python: you write the heart of an exchange.
  1. Log 100,000 entries: 70% limit orders (price 90 to 110, 1 to 10 shares), 10% market orders, 20% cancels of earlier orders (ignore finished ones).
  2. Keep two dictionaries, buy and sell, from price to a `deque` of waiting orders.
  3. Match each new order with the best price, oldest first. The rest of a limit order waits. The rest of a market order is dropped.
  4. After each entry, check that the best buy price is below the best sell price.
  5. Run the log twice and compare. Then shuffle every ten neighbours, and run again.
  Done: about 65,000 trades, and both runs are equal. After shuffling, the trades differ.

### Prove
- Q: Why is the matching engine single-threaded?
  A: Fair means one strict sequence per share, so several threads would mostly wait. One thread in memory needs no locks. It gives the same result each time, so a second server can copy it.
- Q: A wallet belongs to a merchant receiving 10,000 payments a second. How do you handle it?
  A: One row would be hot (day 18). Incoming money needs no balance check, so I spread it over 100 sub-accounts, with 100 payments per second each. Before a payout, I lock and add them up.
- Q: Where would you accept eventual consistency in a wallet?
  A: For history, reports, and the balance that the receiver sees. Never for "does the sender have enough?". That check and the debit are one atomic step on the real row.

### Read
- [How to Build an Exchange (Jane Street)](https://www.janestreet.com/tech-talks/building-an-exchange/) — a talk with full text

## Day 77: Design Flash Sale Inventory
Goal: Sell 10,000 phones to 5 million people at noon, without a crash or one sale too many. Do the 35-minute drawing first.
Time: 80 minutes

### Learn
- **Requirements and numbers** — The sale opens at noon, and everybody clicks at once. Almost all must hear "sold out".
  - Assume 5 million people click within 10 seconds: 500,000 requests per second
  - 10,000 phones: 99.8% get nothing. So say no early and cheaply
  - One phone per person. Unpaid phones go back on sale
  - Briefly selling too few is fine. Too many is not
  Learn: [Flash Sale Design (Ajit Singh)](https://singhajit.com/flash-sale-system-design/) — "Capacity Estimation"
  Done: you can calculate the 500,000 and the 99.8%.
- **API and data model** — First reserve, then pay, as on day 66. But here all phones are equal.
  - `POST /sales/{id}/reserve`, then `POST /orders/{reservation_id}/pay`
  - `stock(sku, available, reserved, sold)`: the three always add up to 10,000
  - `reservation(id, sale_id, user_id, status, expires_at)`, with a unique `(sale_id, user_id)`
  Learn: [Flash Sale Design (Ajit Singh)](https://singhajit.com/flash-sale-system-design/) — "API Surface" and "Preventing Duplicate Orders With Idempotency"
  Done: you can move one phone through the three stock numbers.
- **Flow as a funnel** — Each layer stops most of the requests, so the database sees only winners.
  - The CDN serves the page with the countdown
  - The gateway limits each user, and demands a token that exists only from noon
  - Redis decides in memory. Losers get their answer here
  - 10,000 winners go into a queue. Workers save them at a calm speed
  Learn: [Flash Sale Design (Ajit Singh)](https://singhajit.com/flash-sale-system-design/) — "What a Flash Sale System Actually Has To Do" and "The Async Order Pipeline"
  Done: you can write a number of requests beside each layer.
- **Deep dive: the atomic decrement** — "Read the stock, then subtract one" is two steps. Two buyers can read the same last phone.
  - A Lua script in Redis runs without interruption (day 32)
  - It checks that stock is left and the user is new. Then it changes both
  - The database checks again, because Redis can forget
  Learn: [Flash Sale Design (Ajit Singh)](https://singhajit.com/flash-sale-system-design/) — "Pattern 3: Redis Atomic DECR With a Lua Script"
  Done: you can write the script in plain words.
- **Deep dive: hot key and returned stock** — All 500,000 requests want the same key. One Redis server manages about 100,000 (day 32).
  - Split the stock into 10 to 20 parts on different servers, chosen by user ID
  - Part empty? Try the next one. All empty? Gateways remember "sold out"
  - Unpaid after 10 minutes: change `pending` to `expired` once, and return the phone
  Learn: [Flash Sale Design (Ajit Singh)](https://singhajit.com/flash-sale-system-design/) — "Failure Modes and Their Fixes"
  Done: you can say why no phone comes back twice.

### Build
- **Draw it from memory in 35 minutes** — Do this first, with all pages closed. Use paper and a timer.
  1. 10 minutes: questions, two numbers, endpoints, tables. Next 10: the funnel. Next 12: the last phone, then the hot key. Last 3: failures.
  2. Study the topics, 5 minutes each. Then give one point for each of these 10.
  3. CDN page, start token, bot limits, atomic script, split stock, "sold out" in gateways, queue, database check, expiry, comparing both stores.
  Done: a score out of 10, and the missing parts drawn in.
- **Oversell it, then fix it** — 15 minutes of plain Python. A dictionary plays Redis, SQLite is the database.
  1. 100 phones, and 20,000 attempts on 50 threads: 10,000 users who click twice, in random order.
  2. Wrong: read the stock. Above zero? Sleep 1 ms, write back one less, and count a sale.
  3. Right: one `threading.Lock` around check and change, with a set of buyers. Winners go into a list, your queue.
  4. Save the list in SQLite, each in one transaction: `UPDATE ... WHERE available > 0`, then insert the unique user.
  5. Now let "Redis" forget: after 60 winners, set the stock to 100 again, and empty the buyers.
  Done: wrong sells thousands of phones, right exactly 100. After step 5, 160 people win, but the database saves only 100.

### Prove
- Q: Why not rely only on the database row?
  A: It would be correct, but everybody waits for the same row. That allows some thousand changes per second, not 500,000. So the database keeps the truth, and Redis stops hopeless requests first.
- Q: Redis said yes but the reservation message was lost. What happens?
  A: One phone looks sold, but isn't. So the same script also saves who won, and when. Every minute, a job compares them with the database. It sends the message again, or returns the phone.
- Q: How do you make it fair?
  A: The fastest are bots. So I collect entries for some minutes, and draw the winners. Only older accounts may enter, with one phone per card and address. I publish the rules.

### Read
- [Scripting with Lua (Redis)](https://redis.io/docs/latest/develop/programmability/eval-intro/) — what "atomic" means for a script

## Day 78: Design a Metrics and Alerting System
Goal: Take in a million samples per second, and still alert when things are broken. Do the 35-minute drawing first.
Time: 80 minutes

### Learn
- **Requirements and numbers** — Every server reports numbers such as "CPU 71%". People look at charts, and get alerts.
  Word: sample — one value with its time
  - Assume 100,000 servers, 100 metrics each, every 10 seconds: 1 million samples per second
  - Raw, at 16 bytes: 1.4 TB a day. Compressed to 1.5 bytes: 130 GB
  - Losing a few samples is fine. Losing alerts is not
  Learn: [Metrics Monitoring (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/metrics-monitoring) — "Functional Requirements" and "Non-Functional Requirements" (the free part)
  Done: you can calculate the three numbers.
- **Data model** — A name plus its labels (day 53) is one series, such as `http_requests{service="api", status="500"}`.
  - `series(series_id, labels)`, and blocks of samples: `(series_id, start_time, samples)`
  - For each label value, a list of series IDs (inverted index, day 27)
  - Too many series kill such systems, not too many samples
  Learn: [Data model (Prometheus)](https://prometheus.io/docs/concepts/data_model/) — "Metric names and labels" and "Samples"
  Done: you can find the series above with two lists.
- **Pull, push and flow** — Either the system asks each server (pull), or each server sends (push).
  - Pull notices a dead server at once. Push suits short jobs
  - Push: agent, gateway with limits per customer, Kafka, storage servers
  - These keep two hours in memory and a log, then write blocks to object storage
  Learn: [Designing a Metrics Monitoring System (Daniel Kim)](https://dkim1116.github.io/2026/03/28/metricsMonitoringDesign.html) — "Ingestion Layer" to "Storage Layer"
  Done: you can draw the way of one sample.
- **Deep dive: compression and downsampling** — Neighbouring samples are nearly equal, so store only changes (day 30). Summarise old data.
  Word: downsampling — replacing many samples by one summary
  - Every 10 seconds exactly? Then a time costs one bit
  - Keep 10-second data 7 days, 1-minute data 30 days, 1-hour data a year
  - Keep minimum, maximum, sum and count. Never average averages
  Learn: [Compactor (Thanos)](https://thanos.io/tip/components/compact.md/) — "TL;DR on how thanos downsampling works"
  Done: you can say why each summary has four numbers.
- **Deep dive: trustworthy alerting** — 500 servers fail, and you want one message. And who notices if the alerting itself is dead?
  - Two servers check each rule. A third drops doubles and groups the rest
  - "For 5 minutes" avoids alarms that jump on and off
  - "No data" is an alarm of its own
  - A test alert always fires, to an outside service. Silence there wakes you
  Learn: [Practical Alerting (Google SRE)](https://sre.google/sre-book/practical-alerting/) — "Alerting"
  Done: you can follow an alert from rule to phone call.

### Build
- **Draw it from memory in 35 minutes** — Do this first, with all pages closed. Use paper and a timer.
  1. 10 minutes: questions, numbers, data model. Next 10: one sample, then one chart. Next 12: old data, then an alert. Last 3: failures.
  2. Study the topics, 5 minutes each. Then give one point for each of these 10.
  3. Agent, limits per customer, Kafka, memory plus log, object storage, label index, downsampling, two rule servers, grouping, watching the watcher.
  Done: a score out of 10, and the missing parts drawn in.
- **Gorilla in miniature** — 20 minutes of plain Python: count the bits that Gorilla (day 30) needs for one day of samples.
  1. Make 8,640 samples, one every 10 seconds: always 42, whole numbers where 20% change by 1, and random decimals.
  2. Time: 1 bit if the gap equals the last gap, else 16.
  3. Value: turn it into 64 bits with `struct`, and XOR it with the last one. Zero costs 1 bit.
  4. Otherwise: 13 bits plus the length from the first to the last 1-bit.
  5. Make a dictionary with 10,000 series names, then with 100 user IDs for each. Compare memory with `tracemalloc`.
  Done: about 0.25, 0.6 and 8.3 bytes per sample, instead of 16. The dictionary grows from about 1.4 to 150 MB.

### Prove
- Q: A team deploys a metric with a request ID label. How do you protect the platform?
  A: The gateway has a limit of series per customer and per metric. Above it, new series are refused, and old ones go on. The team sees the guilty label. Otherwise memory fills up, and everybody loses monitoring.
- Q: How do you query p99 latency across 1,000 hosts?
  A: I can't average percentiles. Each server sends a histogram (day 12). I add up the counts of all servers, and estimate p99 from the sum. Narrow groups make it more exact.
- Q: A dashboard asks for a year of 10-second data. What do you do?
  A: That is 3 million points per series, but a screen is about 1,000 points wide. So I read the 1-hour data: 8,760 points. I ask for the months in parallel, cache finished ones, and limit the series per question.

### Read
- [Alertmanager (Prometheus)](https://prometheus.io/docs/alerting/latest/alertmanager/) — grouping and silences in a real tool

## Day 79: Design a Distributed Job Scheduler
Goal: Run millions of planned jobs on time, without losing one in a crash or doing its work twice. Do the 35-minute drawing first.
Time: 65 minutes

### Learn
- **Requirements and numbers** — Teams hand in jobs: run now, tomorrow at 9, or every night. Your system starts them, and repeats failed ones.
  Word: cron — a short rule for repeated times, such as `0 0 * * *`: every day at midnight
  - Assume 100 million runs a day: 1,200 per second
  - At 10 seconds each, 12,000 run at once (day 12)
  - At midnight, 100,000 are due in the same second
  - Promise "at least once". So jobs must be idempotent (day 4)
  Learn: [Design a Distributed Job Scheduler (AlgoMaster)](https://blog.algomaster.io/p/design-a-distributed-job-scheduler) — "1. Requirements Gathering"
  Done: you can say why nobody can promise "exactly once".
- **API and data model** — Keep the plan and its runs apart: one row says "every night", and each night adds a run.
  - `POST /jobs` with `schedule`, `payload`, `timeout`, `max_retries`, `idempotency_key`
  - `job(job_id, tenant_id, cron, timezone, next_run_at, shard, status)`, with an index on `(shard, next_run_at)`
  - `run(run_id, job_id, scheduled_for, attempt, status, lease_until, worker_id)`, unique on `(job_id, scheduled_for)`
  Learn: [Design a Distributed Job Scheduler (AlgoMaster)](https://blog.algomaster.io/p/design-a-distributed-job-scheduler) — "2. Job Store" and "3. System API Design"
  Done: you can say which table answers "did it run last night?".
- **Flow** — Schedulers decide that it is time, and workers do the job. A queue stands between them.
  Word: reaper — a program that looks for runs whose worker has gone silent
  - Scheduler: add the run and move `next_run_at` in one transaction. Then queue it
  - A worker takes a lease (day 33), sends heartbeats, and saves the result
  - Lease over, or never picked up? The reaper queues the run again
  Learn: [Design a Distributed Job Scheduler (AlgoMaster)](https://blog.algomaster.io/p/design-a-distributed-job-scheduler) — "3. Scheduling Service" to "5. Execution Service"
  Done: you can name what repairs a crash between the commit and the queue.
- **Deep dive: nobody schedules twice, nobody misses** — Several schedulers share the jobs, each with its own shards. For a moment, two may hold the same shard.
  - Both add a run for 00:00. The unique key refuses the second
  - So a wrong lease costs time, but never makes a double run
  - After an outage, each job's rule decides: run all missed times, the last, or none
  Learn: [Distributed Periodic Scheduling with Cron (Google SRE)](https://sre.google/sre-book/distributed-periodic-scheduling/) — "Cron Jobs and Idempotency" and "Resolving partial failures"
  Done: you can choose the rule for a payroll, and for a clean-up every 5 minutes.
- **Deep dive: zombie workers and long jobs** — A worker freezes for a minute and loses its lease. Another one starts the run. Then the first wakes up.
  - Each attempt gets a higher fencing token (day 40). Old ones can't save
  - Heartbeat three times per lease, so one lost message does no harm
  - Long jobs save their progress, and the next attempt continues there
  Learn: [How we designed Dropbox ATF (Dropbox)](https://dropbox.tech/infrastructure/asynchronous-task-scheduling-at-dropbox) — "System guarantees" and "Achieving guarantees"
  Done: you can compare fencing with Dropbox's way: the worker stops itself.

### Build
- **Draw it from memory in 35 minutes** — Do this before the topics, with all pages closed. Use paper and a timer, and speak aloud.
  1. 10 minutes: questions, three numbers, endpoint, two tables. Next 10: one nightly job, from the plan to the result.
  2. Next 12: two schedulers with one shard, then a frozen worker. Last 3: midnight.
  3. Study the topics, 5 minutes each. Then give one point for each of these 12.
  4. Basics: job and run apart, split scan, run in a transaction, queue, lease with heartbeat, retries and DLQ (day 43).
  5. Hard parts: unique run, reaper, fencing, rule for missed runs, time zones, start delay as the main metric.
  6. Draw the missing parts again without looking, in 5 minutes.
  Done: a score out of 12, and a complete second drawing. 8 points are good.

### Prove
- Q: How do you handle 100,000 jobs due at midnight?
  A: I add the run rows some minutes early, and the queue holds the crowd while more workers start. Jobs that allow it get a random delay of some minutes. Strict ones have reserved workers.
- Q: A cron job runs every minute but takes three. What should happen?
  A: The owner chooses: skip, let one wait, or run several at once. I take "skip" if nothing is said, because it can't pile up. The check for an active run is in the transaction that adds the new one.
- Q: Would you use a timing wheel?
  A: It is a ring of slots, one per second, like a clock. Adding a timer is `O(1)`, but a crash loses all of them. So the database keeps the plan, and each scheduler loads only the next minutes into its wheel.

### Read
- [SELECT (PostgreSQL)](https://www.postgresql.org/docs/current/sql-select.html#SQL-FOR-UPDATE-SHARE) — "The Locking Clause": how `SKIP LOCKED` gives each scheduler other rows

## Day 80: Design an S3-Like Object Store
Goal: Store huge amounts of files, lose practically none, and pay far less than for three copies. Do the 35-minute drawing first.
Time: 90 minutes

### Learn
- **Requirements and numbers** — Programs save files (objects) under a name, and read, list or delete them.
  Word: durability — the chance that your data still exists after a year
  - Assume 100 PB, 1 MB per object: 100 billion objects
  - At 1 KB of metadata (day 9) each: 100 TB for names alone
  - "Eleven nines" of durability: lose one of them per year
  Learn: [S3-Like Object Storage (Phuong Dinh)](https://phuongdinh1411.github.io/cses-analyses/system_design/design-s3-object-storage) — "1. Requirements" and "2. High-Level Architecture"
  Done: you can calculate the 100 TB.
- **API and data model** — There are no folders. `photos/cat.jpg` is one long name, and the slash is only a letter in it.
  - `PUT`, `GET`, `DELETE /bucket/key`, multipart upload (day 9)
  - DELETE adds a row, the delete marker. Older versions stay
  - `object(bucket_id, key, version_id, size, etag, blob_id, is_delete_marker)`, sorted by bucket and key
  - `blob(blob_id, piece_locations)`. Bytes never change
  Learn: [S3-Like Object Storage (Phuong Dinh)](https://phuongdinh1411.github.io/cses-analyses/system_design/design-s3-object-storage) — "3. Metadata Service"
  Done: you can list everything under `photos/` with one range scan.
- **Flow** — First save the bytes, then the name, which makes the object visible.
  - PUT: save pieces in several zones, then commit the metadata row
  - A crash before the commit leaves only waste for a clean-up job
  - GET: read the row, fetch pieces together, compare checksums (day 31)
  Learn: [S3-Like Object Storage (Phuong Dinh)](https://phuongdinh1411.github.io/cses-analyses/system_design/design-s3-object-storage) — "7. Read/Write Path"
  Done: you can say why a reader never sees half an object.
- **Deep dive: erasure coding** — Instead of copies, save extra pieces. Lost ones can be calculated again.
  Word: parity piece — an extra piece, calculated from the data
  - 3 copies: 300 PB for 100 PB. They survive 2 losses
  - 6 data + 3 parity pieces: 150 PB. They survive any 3
  - Three per zone: one zone may fail
  - Repairing one piece reads six. So small, hot objects get copies
  Learn: [S3-Like Object Storage (Phuong Dinh)](https://phuongdinh1411.github.io/cses-analyses/system_design/design-s3-object-storage) — "6. Durability"
  Done: you can say why 10 data + 4 parity pieces need four zones.
- **Deep dive: durability and small files** — Disks fail all the time. Repair must be faster than failure.
  Word: scrubbing — regularly checking all checksums, to find silent damage
  - Spread pieces: many machines repair together
  - Pack small objects into 1 GB files, with an index of positions
  Learn: [S3-Like Object Storage (Phuong Dinh)](https://phuongdinh1411.github.io/cses-analyses/system_design/design-s3-object-storage) — "5. Storage Engine" and "Background Integrity: Anti-Entropy and Scrubbing"
  Done: you can say how a deleted small object frees space.

### Build
- **Draw it from memory in 35 minutes** — Do this first, with all pages closed. Use paper and a timer.
  1. 10 minutes: questions, numbers, tables. Next 10: PUT, GET. Next 12: erasure coding, then repair. Last 3: failures.
  2. Study the topics, 5 minutes each. Then give one point for each:
  3. Sharded metadata, bytes before name, zones, erasure coding, checksums, repair, packed files, listing, versions, clean-up.
  Done: a score out of 10, and the missing parts drawn in.
- **Lose four, keep the file** — 25 minutes of Python. 14 folders play disks. Reed-Solomon's idea: any ten points give back the whole curve.

  ```
  import math
  P = 2**86243 - 1

  def make(x, ten):     # piece x, from ten {number: value}
      total = 0
      for i, value in ten.items():
          rest = [j for j in ten if j != i]
          bottom = math.prod(i-j for j in rest)
          total += value * math.prod(x-j for j in rest) * pow(bottom, -1, P)
      return total % P
  ```

  1. Cut 100,000 random bytes into pieces 0 to 9, as numbers (`int.from_bytes`). `make` 10 to 13.
  2. Save each in its own folder (`to_bytes(10781, "big")`). Note every SHA-256.
  3. `read()`: take ten good pieces, `make` what is missing of 0 to 9, and join.
  4. Delete four random folders and read. Change one byte in a fifth piece. Read with and without checking hashes.
  Done: after four losses, the exact file, from 151 KB instead of 300. The fifth: an error, or unchecked, wrong bytes.

### Prove
- Q: How is listing by prefix quick with 100 billion objects?
  A: The metadata is sorted by bucket and key, so names with one prefix lie together. I return one page, and a token for the next. Hashed keys would need all shards.
- Q: Two clients PUT the same key at once. What is stored?
  A: Both save their bytes separately, so nothing mixes. The later metadata commit wins, or both stay as versions. With `If-Match` and an ETag, the second gets an error.
- Q: Durability versus availability: what is the difference here?
  A: Durability: the bytes still exist. Availability: I can read them now. A network failure can stop reading for an hour, but nothing is lost.

### Read
- [Building and operating S3 (Andy Warfield, Amazon)](https://www.allthingsdistributed.com/2023/07/building-and-operating-a-pretty-big-storage-system.html) — "Replication: data placement and durability"

## Day 81: Mock 4: Design an Online Auction Platform
Goal: Solve a new problem in 45 minutes, in which everybody fights for the same row, and beat your score of Mock 3 (day 69).
Time: 90 minutes

### Learn
- **Prompt and timing** — Read this 5 minutes before the mock. Don't open the third topic or the questions below yet.
  - The task: "Design an auction site like eBay. People offer items and place bids. Everybody watching sees the current price live. At closing time, the highest bid wins."
  - Minutes 0 to 6: questions and numbers. 6 to 11: tables and API
  - 11 to 23: the whole design. 23 to 40: two deep dives
  - 40 to 45: failures, and a summary in three sentences
  Learn: [System Design Primer (GitHub)](https://github.com/donnemartin/system-design-primer#how-to-approach-a-system-design-interview-question) — "How to approach a system design interview question"
  Done: you can say which weakness from Mock 3 you work on today.
- **Interruptions to rehearse** — Real interviewers interrupt you. Practise it: answer, change the drawing, and go back to your plan.
  - Card for minute 18: "One auction has 500,000 watchers"
  - Card for minute 30: "A bid arrives 10 ms before the end, on a server whose clock is wrong"
  - Say first what breaks, with a number. Then repair it, in one minute
  - Write both cards now, but don't solve them yet
  Learn: [Follow-Up Questions (Mohammad Wasi, DEV)](https://dev.to/numb_code_07/the-follow-up-questions-that-decide-system-design-interviews-and-how-to-pre-empt-them-32n3) — "Family 2: The Outage" and "Family 3: The Hostile Data Point"
  Done: you have two cards, and an alarm for both minutes.
- **What to compare with afterwards** — Open this only after the mock. The heart is one row with the price, which all bidders want to change.
  - Lock the auction row (day 18). Then check status, price and the database's clock
  - Each bid is a new row: `bid(auction_id, seq, bidder_id, amount, created_at)`
  - Bids in the last two minutes extend the end
  - Live prices: SSE (day 3). Payment: a saga (day 41)
  Learn: [Auction Bidding Backend (Encore)](https://encore.dev/articles/marketplace-auction-bidding-backend) — "How do you serialise concurrent bids?" and "How do you stop sniping and close on time?"
  Done: you have marked every one of these points that your drawing lacks.

### Build
- **Run, score and compare** — A practice interview of 45 minutes, recorded as on day 69. Then 30 minutes for the score and one repair.
  1. Paper, a timer and a recorder. Close everything else. Read the task aloud, and keep to the minutes above.
  2. Turn over the cards at minutes 18 and 30. Answer each within a minute.
  3. Stop at 45 minutes. Give 0 to 4 points each: numbers, tables and API, design, deep dives, speaking. Write one proof per score.
  4. Put the scores beside Mock 3. For Mocks 1 and 2, compare only the weak areas.
  5. No progress in an area for two mocks? Change how you practise. For example, write only the API for five tasks, 5 minutes each.
  6. Repeat the worse of your two card answers aloud, until it fits into one minute.
  Done: a score out of 20, better than in Mock 3, and one new way to practise. 15 points are good.

### Prove
- Q: Two bids of the same amount arrive together. Who wins?
  A: The one that gets the row lock first. Each bid must beat the price by a minimum step, so the second is refused. The time on the bidder's phone never counts, because it can be wrong or forged.
- Q: How do you close an auction at exactly the correct time?
  A: Closing is a rule, not a job. I lock the row, then read the database's clock. After `ends_at`, each bid is refused, even if no job has run. The job only names the winner, so it may run late or twice.
- Q: 500,000 people watch one auction. How do updates reach them?
  A: 50 relay servers hold 10,000 SSE connections each, and subscribe to the price. They send at most four updates per second, always the newest price. That is 2 million messages per second. New watchers read the current price first.

### Read
- [Using server-sent events (MDN)](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events) — the browser side and the format of SSE
- [Date/Time Functions (PostgreSQL)](https://www.postgresql.org/docs/current/functions-datetime.html) — "Current Date/Time": why `now()` is too early after waiting for a lock, and `clock_timestamp()` isn't
- [Addressing Cascading Failures (Google SRE)](https://sre.google/sre-book/addressing-cascading-failures/) — helps with the last five minutes

## Day 82: Design Web and Post Search
Goal: Search the text of 100 billion documents, and show the best ten in 200 ms. Do the 35-minute drawing first.
Time: 85 minutes

### Learn
- **Requirements and numbers** — People type words and get the best ten web pages, or the newest posts.
  - Assume 100 billion documents of 1 KB: 100 TB. Index: a third, 33 TB
  - At 50 GB per shard: about 700 shards
  - 50,000 queries per second, each on all shards: 35 million small searches
  - New posts must be found within seconds
  Learn: [FB Post Search (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/fb-post-search) — "Non-Functional Requirements" and "Scale estimations"
  Done: you can calculate the 700 and the 35 million.
- **Index model** — Each shard holds an inverted index (day 27): for every word, a sorted list of document IDs.
  - Store gaps, which are smaller: 42, 100, 666 becomes 42, 58, 566
  - Two words: start with the shorter list, and jump through the longer
  - Segments never change. Deletes are only marked, and disappear at the next merge
  Learn: [Elasticsearch from the Bottom Up (Elastic)](https://www.elastic.co/blog/found-elasticsearch-from-the-bottom-up) — "Building Indexes" and "Index Segments"
  Done: you can say why an update means "delete and add again".
- **Flow** — Two paths meet in the shard: new documents come in, and questions go out.
  Word: snippet — the few lines of text below a result
  - In: event, clean the text, log, memory, and each second a new segment
  - Out: correct the spelling, ask one replica per shard, merge the top lists
  - Only for the final ten, load title and snippet
  Learn: [Elasticsearch from the Top Down (Elastic)](https://www.elastic.co/blog/found-elasticsearch-top-down) — "Search Requests" to "… Then Fetch"
  Done: you can draw both paths with five boxes each.
- **Deep dive: split by document or by term** — Either each shard knows all words of some documents, or all documents of some words.
  - By document: each query asks every shard, but each write needs only one
  - By term: few shards per query, but long lists travel through the network
  - Nearly everybody splits by document. Posts: first by time, newest shards first
  Learn: [Design of a Distributed Search (Educative)](https://www.educative.io/courses/grokking-the-system-design-interview/design-of-a-distributed-search) — "Distributed indexing and searching"
  Done: you can follow "red shoes" through both versions.
- **Deep dive: ranking and tail latency** — A cheap score chooses candidates, and a better model sorts them. Then the slowest shard decides the waiting time.
  - Each shard sends its best 100 by BM25. The model adds quality, freshness, clicks
  - 1% slow answers on 700 shards: 99.9% of queries meet one
  - So hedge (day 12), and after 150 ms answer without the missing shards
  Learn: [The Tail at Scale, a summary (Adrian Colyer)](https://blog.acolyer.org/2015/01/15/the-tail-at-scale/) — "Hedged requests" to "good enough"
  Done: you can calculate the 99.9%.

### Build
- **Draw it from memory in 35 minutes** — Do this first, with all pages closed. Use paper and a timer.
  1. 10 minutes: questions, numbers, index. Next 10: a new post, then a query. Next 12: splitting, then ranking. Last 3: failures.
  2. Study the topics, 5 minutes each. Then give one point for each:
  3. Shard count, segments, split by document, time, replicas, merging, two-step ranking, deadline, result cache, private posts.
  Done: a score out of 10, and the gaps drawn in.
- **Search engine in 200 lines** — 25 minutes. Split your `search.py` of day 27 into four shards, and watch the ranking go wrong.
  1. Put index and `find` into a class `Index(documents)`. Sort by rounded score, then by document number.
  2. Make one index of everything, and four with every fourth document. Merge the four top tens.
  3. Make 200 queries: two random words from at least 30 documents each, with ten or more results.
  4. Count how often the merged top ten equals that of the single index.
  5. Now first add up N, n and the total length over all shards. Give these to `find`, and count again.
  Done: at first, only about 20 to 35 lists are equal, because each shard judges rare words alone. With common numbers, all 200.

### Prove
- Q: Why is page 1,000 of the results expensive?
  A: Every shard must send its best 10,000, so 700 shards send 7 million entries for ten results. I limit the depth. Or I use a cursor with the last score and ID, so each shard sends only its next ten.
- Q: How does a post become searchable within seconds?
  A: I save it in a log and in memory. Each second, the memory becomes a small searchable segment, without waiting for the disk. After a crash, I replay the log. More segments mean more merging.
- Q: How do you search only posts a user may see?
  A: I index the audience with each post: public, or the author's ID. The query adds a filter with the friends' IDs. Before I show the ten, I check again, because friendships change.

### Read
- [Query Then Fetch (Elastic)](https://www.elastic.co/blog/understanding-query-then-fetch-vs-dfs-query-then-fetch) — your exercise, in Elasticsearch

## Day 83: Design Food Delivery (DoorDash, Swiggy)
Goal: Lead customer, restaurant and courier through one order, with warm food and honest times. Do the 35-minute drawing first.
Time: 80 minutes

### Learn
- **Requirements and numbers** — Customers order, restaurants cook, couriers bring. Unlike Uber (day 64), the food needs time.
  - Assume 10 million orders a day, half of them in 3 hours: 460 per second
  - 500,000 couriers send their place every 5 seconds: 100,000 messages per second
  - Nobody knows exactly when the food is ready. That is the hard part
  Learn: [Food Delivery App (techinterview.org)](https://www.techinterview.org/post/3233460523/system-design-food-delivery/) — "Three-Sided Marketplace" and "Functional Requirements"
  Done: you can calculate both rates.
- **API and data model** — One order row says what is true now. An event list says how it came to that.
  - `order(order_id, customer_id, restaurant_id, courier_id, status, version, promised_at)`
  - `order_item(order_id, item_id, name, price)`: copies, so tomorrow's price never changes yesterday's receipt
  - `order_event(order_id, seq, type, created_at)`
  - Courier positions stay in memory, with a TTL
  Learn: [Food Delivery App (techinterview.org)](https://www.techinterview.org/post/3233460523/system-design-food-delivery/) — "Menu Management"
  Done: you can say why name and price are copied.
- **Flow as a state machine** — An order moves through fixed states: paid, accepted, cooking, ready, picked up, delivered, or cancelled.
  - Each step: `UPDATE ... WHERE status = ?`, plus an outbox event (day 27)
  - Messages, courier search and reports react to the events
  - Silence needs a timer. Not accepted in 5 minutes? Call, then cancel and refund
  Learn: [Food Delivery App (techinterview.org)](https://www.techinterview.org/post/3233460523/system-design-food-delivery/) — "Order State Machine"
  Done: you can draw the states, and one timer beside each.
- **Deep dive: when to dispatch** — Sent too early, the courier waits. Sent too late, the food gets cold.
  Word: dispatch — choosing a courier and sending them
  - Predict when the food is ready, from restaurant, order, hour and queue
  - Every few seconds, assign all open orders together, not one by one
  - Two orders in one trip, if both arrive on time. Courier refuses? Assign again
  Learn: [DoorDash Dispatch (ByteByteGo)](https://blog.bytebytego.com/p/doordash-dispatch-building-a-lightning) — "What Does a Dispatch System Actually Do"
  Done: you can say why the nearest courier can be the wrong one.
- **Deep dive: honest arrival time and tracking** — "35 to 45 minutes" is more honest than "38 minutes", because nobody knows exactly.
  - Add four parts: cooking, way to the restaurant, handing over, way to you
  - Predict each alone, so you find which one is wrong
  - Show the 50th to the 90th percentile (day 12)
  - Map: a position every few seconds. The app moves the dot smoothly
  Learn: [Food Prep Time Prediction (CloudKitchens, now on the Atoms blog)](https://techblog.atoms.co/p/food-prep-time-prediction) — "Problem Description" and "Quantile prediction"
  Done: you can say when you calculate the time again.

### Build
- **Draw it from memory in 35 minutes** — Do this first, with all pages closed. Use paper and a timer.
  1. 10 minutes: questions, numbers, tables. Next 10: one order, state by state. Next 12: dispatch, then arrival time. Last 3: failures.
  2. Study the topics, 5 minutes each. Then give one point for each:
  3. States, timers, outbox, menu cache, copied prices, reserved payment, offline tablet, dispatch, prediction, live map.
  Done: a score out of 10, and the gaps drawn in.
- **Dispatch simulation** — 20 minutes of plain Python: one busy evening, with three ways to send couriers.
  1. 200 restaurants and 300 couriers in 10 by 10 km, at 0.4 km per minute. 2,500 orders in 120 minutes, each within 2 km.
  2. Cooking takes 10 to 30 minutes. Choose the courier who arrives first. They wait, deliver, and stay there.
  3. Way 1: send at once. Way 2: send 2 minutes before the food is ready.
  4. Way 3: like 2, but pair orders of one restaurant that are ready within 5 minutes.
  5. Print the average waiting of couriers and food, the driving, and orders above 45 minutes. Then make predictions up to 30% wrong.
  Done: couriers wait 9 minutes, then 0.4. With pairs, they drive less, but food waits 1 minute. Wrong predictions: both wait about 1.5 minutes, and with pairs 1% is late.

### Prove
- Q: The restaurant's tablet loses internet. What happens to orders?
  A: Its heartbeats stop. After a minute I call the restaurant, and take no new orders. Waiting orders run into their timer, and are cancelled with a refund. Nobody should pay into silence.
- Q: An item runs out after payment. How do you handle it?
  A: The restaurant marks it, and the menu changes at once. The customer chooses within minutes: another dish, or less to pay. I only reserve the money at first, and take it later, so changes are easy.
- Q: Why event history as well as a status column?
  A: The status answers "what now?". The events answer "what happened, and when?", for support, refunds and predictions. I write both in one transaction. The row is the truth, the events are the log.

### Read
- [Pattern: Saga (microservices.io)](https://microservices.io/patterns/data/saga.html) — "Example: Orchestration-based saga": one program leads all steps of an order

## Day 84: Design an Online Judge (LeetCode)
Goal: Run the code of thousands of strangers safely, fairly and within seconds. Do the 35-minute drawing first.
Time: 65 minutes

### Learn
- **Requirements and numbers** — Users read a problem, send code, and get an answer such as "wrong at test 7". Contests have a ranking.
  - Assume 5 million submissions a day: 60 per second
  - The last minutes of a contest: 1,000 per second
  - At 5 CPU seconds each: 5,000 cores, or a queue
  - Problem pages come from the CDN. Only running code is expensive, and dangerous
  Learn: [LeetCode (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/leetcode) — "Functional Requirements" and "Non-Functional Requirements"
  Done: you can calculate the 5,000 cores.
- **API and data model** — Judging takes seconds, so the API answers at once with an ID, and the app asks again.
  Word: verdict — the result: accepted, wrong answer, too slow, and so on
  - `POST /submissions` returns 202. Then `GET /submissions/{id}` each second
  - `submission(id, user_id, problem_id, language, code_key, submitted_at)`
  - `verdict(submission_id, testset_version, result, cpu_ms, memory_kb)`
  - `problem(id, limits, testset_version)`: tests can change later
  Learn: [LeetCode (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/leetcode) — "API or System Interface"
  Done: you can say why the test version is saved.
- **Flow** — The API only saves the code and queues a job. Runners do the work, one submission at a time.
  Word: sandbox — a closed room for a program, which can't touch anything outside
  - New sandbox, compile once, run the tests, stop at the first failure
  - Compare the output outside the sandbox
  - "Run" with example tests has its own, faster queue than "Submit"
  Learn: [LeetCode (Hello Interview)](https://www.hellointerview.com/learn/system-design/problem-breakdowns/leetcode) — "Great Solution: Horizontal Scaling w/ Queue"
  Done: you can follow one submission through six boxes.
- **Deep dive: sandboxing** — Strangers will try everything: endless processes, full disks, stolen test answers, attacks on the kernel (day 51).
  - No network, no admin rights, read-only files, few allowed system calls
  - Limits for CPU, memory, processes, output and time
  - Containers share one kernel. gVisor or a small virtual machine (Firecracker) adds a wall
  - Expected answers never enter the sandbox
  Learn: [Firecracker vs gVisor (Fly.io)](https://fly.io/learn/firecracker-vs-gvisor/) — "What Is the Difference Between Firecracker and gVisor?" and "When Are Containers Enough?"
  Done: you can name the layer that stops each of the four attacks.
- **Deep dive: contest peaks and fair timing** — The same code must get the same verdict, at a quiet hour or in a full contest.
  - Contests are in the calendar: start runners before, with a queue of their own
  - Measure CPU time, not waiting time. Same machines, one job per core
  - Slower languages get more time. Repeat results close to the limit
  - The ranking counts when you submitted, not when judging ended
  Learn: [Judging topics (DOMjudge)](https://www.domjudge.org/docs/manual/main/judging.html) — "Flow of a submission" to "Judging consistency"
  Done: you can say why a long queue harms nobody's rank.

### Build
- **Draw it from memory in 35 minutes** — Do this before the topics, with all pages closed. Use paper and a timer, and speak aloud.
  1. 10 minutes: questions, numbers, endpoints, tables. Next 10: one submission, from the click to the verdict.
  2. Next 12: an attack on the sandbox, then the end of a contest. Last 3: a dead runner.
  3. Study the topics, 5 minutes each. Then give one point for each of these 12.
  4. Basics: cores, pages from the CDN, 202 with ID, queue, runner pool, lease with retry (day 33).
  5. Hard parts: separate queues, sandbox layers, test cache by version, compare outside, ranking as sorted set (day 74), judging again.
  6. Draw the missing parts again without looking, in 5 minutes.
  Done: a score out of 12, and a complete second drawing. 8 points are good.

### Prove
- Q: The runner dies in the middle of a submission. What does the user see?
  A: Only a longer wait. The lease runs out, and another runner repeats the job. That is safe, because judging changes nothing outside. After three failures I show "system error", raise an alarm, and don't count it as wrong.
- Q: How do you reduce sandbox start-up time?
  A: I keep sandboxes ready for each language, more for popular ones. Each is used once, then destroyed. Small virtual machines can also start from a saved memory image. Sharing one between users would be faster, but unsafe.
- Q: A test case was wrong during a contest. What now?
  A: I freeze the ranking and tell everybody. I publish a new test version, and judge the affected submissions again. New verdicts are new rows, so nothing is overwritten. Then I calculate the ranking again and publish it.

### Read
- [What is gVisor? (gVisor)](https://gvisor.dev/docs/) — how a second kernel stands between code and machine
- [Firecracker (USENIX)](https://www.usenix.org/conference/nsdi20/presentation/agache) — small virtual machines that start fast

## Day 85: Design Video Conferencing (Zoom, Google Meet)
Goal: Design group calls with almost no delay, and say why live video is not ordinary web traffic. Do the 35-minute drawing first.
Time: 80 minutes

### Learn
- **Requirements and numbers** — Calls for 2 to 100 people. Above 150 ms of delay, they interrupt each other.
  - Assume 10 million people in calls. Each sends 1.5 and receives 3 Mbit/s
  - For the servers: 15 Tbit/s in, 30 Tbit/s out
  - Late data is useless. Better lose it than wait
  Learn: [Large Group Calls (Stream)](https://getstream.io/blog/low-latency-group-calls/) — "What Keeps a WebRTC Call Low-Latency in the First Place?"
  Done: you can calculate the 15 and the 30.
- **Mesh, MCU or SFU** — Three ways: everybody sends to everybody, a server mixes, or a server only forwards.
  - Mesh: 10 people means 9 uploads each. Fine for two people
  - MCU server: mixes all into one video. Expensive
  - SFU (Selective Forwarding Unit): upload once, receive what you need. The normal answer
  Learn: [WebRTC Topologies (Fora Soft)](https://www.forasoft.com/learn/video-streaming/articles-streaming/sfu-mcu-mesh-topologies) — "Mesh", "MCU" and "SFU", the first part of each
  Done: you can calculate the upload for 10 people: 13.5 or 1.5 Mbit/s.
- **Connecting: signalling, STUN and TURN** — WebRTC sends live video between browsers. First, they must find each other.
  Word: signalling — exchanging addresses and video formats before the call
  - You build it yourself, for example with a WebSocket
  - Routers hide devices. A STUN server tells you your public address
  - No direct way? A TURN server passes everything on
  - `participant(meeting_id, user_id, sfu_id, joined_at)` lives in memory
  Learn: [What, Why and How (WebRTC for the Curious)](https://webrtcforthecurious.com/docs/01-what-why-and-how/) — "Signaling" and "Connecting and NAT Traversal with STUN/TURN"
  Done: you can say which of the three servers carries video.
- **Deep dive: poor networks** — Packets get lost, or arrive at uneven times. The call must go on.
  Word: jitter buffer — holds sound back some milliseconds, to play it evenly
  - Lost: send again if there is time, send spare data, or hide the gap
  - Simulcast: upload three qualities. The SFU chooses one per receiver
  - Protect the voice first, then the shared screen, then faces
  Learn: [Real-time Networking (WebRTC for the Curious)](https://webrtcforthecurious.com/docs/05-real-time-networking/) — "Solving Packet Loss" and "Solving Jitter"
  Done: you can name three answers to a lost packet.
- **Deep dive: large and global meetings** — Everybody joins the nearest SFU, and the SFUs send each other the video.
  - Each video crosses the ocean once, not once per viewer
  - 100 people: send only visible videos, and the loudest voices
  - SFU dead? Apps join another within seconds
  - 10,000 viewers: HLS (day 63), some seconds late
  Learn: [Distributed mesh network (LiveKit)](https://livekit.com/blog/scaling-webrtc-with-distributed-mesh) — "Relaying media" to "Fault tolerance"
  Done: you can draw a call between Delhi and New York.

### Build
- **Draw it from memory in 35 minutes** — Do this first, with all pages closed. Use paper and a timer.
  1. 10 minutes: questions, numbers, mesh or SFU. Next 10: joining a call. Next 12: a bad network, then 100 people. Last 3: failures.
  2. Study the topics, 5 minutes each. Then give one point for each:
  3. Signalling, STUN and TURN, SFU, regions, linked SFUs, simulcast, loudest speaker, recording as a hidden guest, encryption, large audience.
  Done: a score out of 10, and the gaps drawn in.
- **Call in the browser** — 20 minutes: a video call between two Chrome windows, and then a bad network.

  ```
  <button onclick="call()">Call</button> <video id="you" autoplay muted></video>
  <script>
  let ws=new WebSocket("ws://localhost:8765"), pc=new RTCPeerConnection()
  let send=m=>ws.send(JSON.stringify(m))
  let call=async()=>{ await pc.setLocalDescription(); send(pc.localDescription) }
  pc.onicecandidate=e=>e.candidate && send({ice:e.candidate})
  pc.ontrack=e=>you.srcObject=e.streams[0]
  navigator.mediaDevices.getUserMedia({audio:true,video:true})
    .then(s=>s.getTracks().forEach(t=>pc.addTrack(t,s)))
  ws.onmessage=async e=>{
    let m=JSON.parse(e.data)
    if(m.ice) return pc.addIceCandidate(m.ice)
    await pc.setRemoteDescription(m)
    if(m.type=="offer") call()
  }
  </script>
  ```

  1. Save as `call.html`, and run `py -m http.server`. Write the signalling server (`pip install websockets`): it passes messages to the other window.
  2. Open it twice, allow both cameras, then click Call once. Read `chrome://webrtc-internals`: candidate type, round trip time, freezes.
  3. In one window, choose a [throttling profile](https://developer.chrome.com/docs/devtools/settings/throttling) with 200 ms and 5% packet loss. Reload both, call again.
  Done: `host`, 1 ms, no freezes. Then 400 ms, and some freezes.

### Prove
- Q: Why UDP rather than TCP?
  A: TCP delivers in order, so one lost packet stops everything behind it, and the picture freezes. With UDP, the app decides: skip it, hide it, or ask again. But it must slow down by itself when the network is full.
- Q: Is a call through an SFU end-to-end encrypted?
  A: Not by itself. WebRTC encrypts each way to the SFU, so the SFU could watch. For end-to-end encryption, the apps also use keys that the server never gets. Then it can't record or mix.
- Q: One participant has a weak connection. How do you protect the others?
  A: With simulcast, the SFU sends this person the small version, and all others the good one. If their upload is weak, only their own picture gets worse.

### Read
- [2.5 million voice users (Discord)](https://discord.com/blog/how-discord-handles-two-and-half-million-concurrent-voice-users-using-webrtc) — "Backend Architecture": SFUs in real life

## Day 86: Design a Distributed Cache
Goal: Design a cluster like Redis, and answer every "what if a node dies?". Do the 35-minute drawing first.
Time: 85 minutes

### Learn
- **Requirements and numbers** — Apps read and write values by key, in under 1 ms. Each value is only a copy from the database.
  - Assume 10 TB of hot data and 10 million operations per second
  - Nodes with 64 GB, 50 usable: 200 nodes, and 200 replicas
  - Each does 50,000 operations per second. So memory decides, not the CPU
  - Losing many copies at once can kill the database
  Learn: [Design a Distributed Cache (spawn08)](https://spawn08.github.io/system-design-interview/software_system_design/distributed_cache) — "Step 2: Back-of-Envelope Estimation"
  Done: you can calculate the 200 and the 50,000.
- **Inside one node** — A hash table finds the entry. Something must decide what leaves when memory is full (LRU, day 7).
  - Exact LRU: a linked list, newest use first. `O(1)`, but extra memory
  - Redis compares a few random keys, and removes the oldest
  - Expired keys go when somebody asks, and by random checks
  Learn: [Key eviction (Redis)](https://redis.io/docs/latest/develop/reference/eviction/) — "Approximated LRU algorithm"
  Done: you can say what Redis saves, and what it gives up.
- **Partitioning and flow** — The client itself knows which node holds which key, and asks it directly.
  Word: hash slot — one of 16,384 groups of keys. Each node owns some
  - Slot: `CRC16(key) % 16384`. A new node takes over some slots
  - Wrong node? It answers `MOVED` with the right address
  - `{user1}:cart` and `{user1}:name` share a slot, because only `{...}` is hashed
  Learn: [Redis cluster specification (Redis)](https://redis.io/docs/latest/operate/oss_and_stack/reference/cluster-spec/) — "Key distribution model", "Hash tags" and "MOVED Redirection"
  Done: you can follow a request with an old slot table.
- **Deep dive: failure and replication** — A node dies. The others notice it, and its replica takes over.
  - A majority of leaders must agree that it is dead
  - The last writes can be lost. Fine for a cache, wrong for money
  - Without replicas: 0.5% of the traffic, 50,000 per second, hits your database
  Learn: [Scale with Redis Cluster (Redis)](https://redis.io/docs/latest/operate/oss_and_stack/management/scaling/) — "Redis Cluster master-replica model" and "Redis Cluster consistency guarantees"
  Done: you can say when you need no replicas.
- **Deep dive: hot keys and stampedes** — Two dangers from day 8: everybody wants one key, or it runs out for everybody.
  - Hot key: save copies as `key#1` to `key#8`, and read a random one
  - Or keep it briefly inside each app
  - Stampede: one request loads, and the others get the old value
  - Add some random time to each TTL
  Learn: [Design a Distributed Cache (spawn08)](https://spawn08.github.io/system-design-interview/software_system_design/distributed_cache) — "4.10 Cache Stampede, Thundering Herd & Hot Keys"
  Done: you can match each cure with its danger.

### Build
- **Draw it from memory in 35 minutes** — Do this first, with all pages closed. Use paper and a timer.
  1. 10 minutes: questions, numbers, commands. Next 10: one `get`, then one node inside. Next 12: a dead node, then a hot key. Last 3: failures.
  2. Study the topics, 5 minutes each. Then give one point for each:
  3. Node count, slots, LRU, TTL, replica, adding nodes, hot key, stampede, deleting after changes, hit rate.
  Done: a score out of 10, and the gaps drawn in.
- **Mini cluster** — 25 minutes of Python: real processes, which you add and kill.
  1. `node.py`: a class with `get`, `set(key, value, ttl)` and `keys(slot)`. LRU, at most 2,000 entries (day 7). Serve it with `SimpleXMLRPCServer` (`allow_none=True`) on 127.0.0.1.
  2. Client: four nodes, `slot = zlib.crc32(key) % 1000`, and a table from slot to node. After a miss, count a database read, and `set`.
  3. Send 8,000 reads for 10,000 keys, weights 1/i (day 7). Print the hit rate per 1,000.
  4. Start a fifth node. For every fifth slot, copy the keys, then change the table. Meanwhile, a thread reads.
  5. Kill one node. After one error, read its keys from the database. 2,000 reads later, give away its slots.
  Done: the hit rate climbs to 80%. About a fifth of the keys move (`crc32 % n`: 80%). Dead node: about 63%, and nearly twice the database reads. Then 80% again.

### Prove
- Q: The entire cache cluster restarts empty at peak. How do you survive?
  A: I let through only as many misses as the database can take, and load each key once. Others get a simpler page. I fill the hottest keys from a saved list.
- Q: LRU or LFU?
  A: LRU adapts fast, but one large scan pushes out the useful keys. LFU keeps what is used often, but must slowly forget old favourites. I replay real requests through both, and compare.
- Q: How do you keep cache and database consistent?
  A: Never perfectly. I change the database, then delete the key. CDC (day 42) repeats forgotten deletes, and a TTL limits how long an old value lives. For exact values, I read the database.

### Read
- [Scaling Memcache at Facebook (USENIX)](https://www.usenix.org/conference/nsdi13/technical-sessions/presentation/nishtala) — how leases stop stampedes

