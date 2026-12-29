# Phase: ML and AI System Design
Outcome: You can design recommendation, ranking, LLM serving, retrieval and agent platforms, covering data, training, serving, evaluation and cost.

## Day 87: ML Design Framework and Feature Stores
Goal: Structure any ML design question in 45 minutes and explain how to keep training and serving data identical.
Time: 80

### Learn
- **The ML interview script** — Order: business goal, ML objective, label, data, features, model, offline evaluation, serving, online test, monitoring. Spend the first 8 minutes turning "improve engagement" into a prediction, such as P(user watches over 30 s). Always state a non-ML baseline first. Common mistake: jumping to a neural network before saying where labels come from.
- **Labels and leakage** — Labels from user actions are delayed, biased towards what was shown, and imbalanced. Leakage is a feature that contains the future, such as "total purchases" computed today for last month's event. Split by time, never randomly, for behaviour data. If offline accuracy looks too good, suspect leakage before celebrating.
- **Feature store and point-in-time joins** — An offline store (warehouse files) holds history for training; an online store (Redis, DynamoDB) holds the latest value for serving in a few milliseconds. For training, join each event with the feature value as of that event's time. One shared definition feeds both sides, which prevents training-serving skew: different values for the same feature.
- **Batch, streaming and request-time features** — Long-term taste can be computed daily; "clicks in the last 5 minutes" needs a stream job; device and query arrive with the request. Fresher features cost more to run and backfill. Justify each by expected gain. Log the exact feature values used at serving time; training on those logs removes most skew.
- **Shipping and watching models** — Go through a registry, shadow traffic (score but do not act), canary, then an A/B test with a primary metric and guardrails such as latency. Afterwards monitor feature null rates and distribution shift, prediction distribution, and delayed label quality. Retrain on schedule or on drift, with automatic checks and one-click rollback.
### Build
- **Mini feature store with a leak test** — Using a public events dataset, compute a 7-day count feature per user. Write a point-in-time correct training set in pandas or DuckDB, load latest values into Redis, and serve a scikit-learn model through FastAPI. Then build a leaky version, compare offline scores, and write a test that detects the leak.
### Prove
- Q: Offline AUC improved but the A/B test is flat. Why?
  A: Possible causes: training-serving skew, offline data only covering items the old model showed, a proxy metric unrelated to the business goal, added latency cancelling gains, or a test too small to detect the effect. Check logged features and power first.
- Q: How do you handle a class imbalance of 1 in 1,000?
  A: Judge with precision-recall rather than accuracy. Downsample negatives or weight the loss, then recalibrate probabilities if you sampled, because outputs are shifted. Choose the threshold from the business cost of a miss versus a false alarm.
- Q: When would you refuse to use ML?
  A: When a simple rule meets the target, there are no reliable labels, mistakes are unacceptable without explanation, or the pattern changes faster than you can retrain. I would launch the heuristic, log data, and revisit once it creates a baseline and labels.
### Read
- [Google: Rules of Machine Learning](https://developers.google.com/machine-learning/guides/rules-of-ml) — 43 practical rules, several about skew
- [Hidden Technical Debt in Machine Learning Systems](https://papers.nips.cc/paper_files/paper/2015/hash/86df7dcfd896fcaf2674f757a2463eba-Abstract.html) — why model code is the small part
- [Feast documentation](https://docs.feast.dev/) — an open-source feature store's concepts

## Day 88: Design a Recommendation System
Goal: Design a video home page that picks 20 items from 100 million in under 200 ms.
Time: 90

### Learn
- **Requirements and funnel** — Assume 100M videos, 200M daily users, 5 page loads each: about 12k requests/s average, 35k peak; p99 200 ms. No model can score 100M items per request, so narrow: retrieval 100M to about 1,000, ranking 1,000 to 100, re-ranking to 20. Each stage is slower per item but sees fewer items.
- **Retrieval with two towers** — One network embeds the user, another the item; the score is their dot product. Item vectors are precomputed into an approximate nearest-neighbour index, so a lookup takes milliseconds. Train with the other items in the batch as negatives, and correct for popular items being sampled more. Merge several sources: two-tower, followed channels, trending, similar to last watched.
- **Ranking for several goals** — A heavier model predicts P(click), expected watch time, P(like) and P(not interested) from user, item and cross features. Combine them with tuned weights; optimising clicks alone rewards clickbait. Shared layers with one head per goal save compute. Position bias: top slots get clicks anyway, so train with position as input and fix it to a constant when serving.
- **Data model and flow** — Tables: `impressions(request_id, user_id, video_id, position, features, ts)`, `events(user_id, video_id, type, watch_ms, ts)`; a vector index of videos; online features keyed by `user_id` and `video_id`. Flow: page call, fetch user features, parallel retrieval, filter seen and blocked, batch rank, re-rank for diversity, log impressions, and stream events into features and training data.
- **Cold start and feedback loops** — New videos have no history: use content features (title, image, audio embeddings) and reserve a small exploration share so they gain impressions. New users get popular-by-region items plus onboarding choices. Because the model trains on what it showed, it narrows over time; exploration traffic and diversity rules counter this. Say what you would measure long term, such as retention.
### Build
- **Draw it from memory in 35 minutes** — Must appear: numbers, funnel with counts and latency budget per stage, retrieval sources, vector index, online feature store, ranking heads, re-ranking rules, impression log, streaming and daily training paths, model registry, A/B layer, cold-start path, and the fallback to a cached popular list when ranking fails.
- **Tiny two-stage recommender** — On MovieLens, train matrix factorisation or a small two-tower model, index items with FAISS, retrieve 200, and rank with gradient boosting. Report recall@200 for retrieval and NDCG@10 for the full list against a most-popular baseline. Split by time, not at random.
### Prove
- Q: Why not use the ranking model for everything?
  A: Its cross features depend on both user and item, so nothing can be precomputed: 100M scores per request is impossible. Two towers separate user and item, so item vectors are indexed ahead of time, giving up accuracy for speed; ranking recovers accuracy on a short list.
- Q: Users complain the feed ignores what they just watched. Fix?
  A: Stream events into short-term features, for example the last 50 watches, so the next request sees them within seconds. Compute the user embedding at request time from that recent history instead of nightly. Item vectors can still update less often.
- Q: How do you remove a banned video quickly?
  A: Do not wait for an index rebuild. Publish a block event to an in-memory or Redis deny set checked at the final filter, so it disappears in seconds. Then delete it from the index and caches asynchronously.
### Read
- [Deep Neural Networks for YouTube Recommendations](https://research.google/pubs/deep-neural-networks-for-youtube-recommendations/) — the classic two-stage paper
- [Google: Recommendation Systems course](https://developers.google.com/machine-learning/recommendation) — free, clear on retrieval and ranking
- [Eugene Yan: System Design for Recommendations and Search](https://eugeneyan.com/writing/system-design-for-discovery/) — how many companies structure it

## Day 89: Design Ad Click Prediction and Ranking
Goal: Design an ad ranking service whose probabilities are accurate enough to charge money by.
Time: 85

### Learn
- **Requirements and why calibration rules** — Assume 200k ad requests/s, 500 candidates each after targeting, 100 ms total. Rank by expected value: bid × P(click), often plus quality. If the model says 2% for an ad that really gets 1%, that ad wins slots it should lose and earns half of what was expected. Budgets and per-view bids built on the number are wrong too. So calibration (predicted average equals actual average) matters as much as ordering, unlike in most ranking.
- **Data model and candidate flow** — Keys: `campaign(id, advertiser_id, targeting, bid, daily_budget)`, `impression(imp_id, ad_id, user_id, price, features, ts)`, `click(imp_id, ts)`. Flow: targeting index returns matching ads, budget and frequency-cap filter, light model cuts to about 500, heavy model scores, auction picks, impression logged. Join click to impression by `imp_id` in a stream job.
- **Features and model** — Inputs are mostly huge categories (user, ad, advertiser, site), turned into embeddings; hashing limits table size at the cost of collisions. Start with logistic regression on crossed features, then a wide-and-deep or DLRM-style network. Embedding tables dominate memory, so they are sharded across machines, while the dense network part is small.
- **Deep dive: delayed labels and freshness** — A click can arrive minutes later and a purchase days later. Treating "not yet" as "no" biases predictions down. Resolution: wait a fixed window for clicks; for purchases, train soon on early labels and model the delay or correct when the positive arrives. New ads change hourly, so train incrementally and publish models often, with calibration checks before release.
- **Deep dive: budgets and pacing** — A central budget counter at 200k/s is a hot key, and exact checks add latency. Give each server a small budget lease and sync spend every few seconds, accepting slight overspend that the platform absorbs. Pacing spreads spend over the day by skipping some auctions with a probability, adjusted by a feedback loop comparing actual with planned spend.
### Build
- **Draw it from memory in 35 minutes** — Must appear: value formula, targeting index, light and heavy ranking stages, feature store, auction, budget leases and pacing, frequency caps, impression-click join with waiting window, incremental training, calibration monitor, shadow and A/B path, and fallback behaviour when the scorer times out. Mark the latency budget on each hop.
- **Calibrate a click model** — Train logistic regression and gradient boosting on a sample of a public click dataset. Downsample negatives to 10%, see how predicted rates rise, then correct them. Plot a reliability curve and report log loss before and after. Explain in writing why AUC did not change while log loss did.
### Prove
- Q: Why log loss rather than only AUC here?
  A: AUC measures ordering only, so multiplying every prediction by two leaves it unchanged while every expected value, and any per-view bid built on it, doubles. Log loss punishes wrong probabilities. I track normalised log loss plus the predicted-to-actual click ratio, overall and by segment.
- Q: You kept 10% of negatives for training. How do you correct a prediction p?
  A: Use q = p / (p + (1 − p) / w) with w = 0.1, the negative sampling rate. This undoes the higher base rate. Check on unsampled recent data that average prediction equals the actual click rate.
- Q: The scoring service is slow. What happens to the ad request?
  A: Enforce a strict timeout. Fall back to the light model's score or a cached historical rate per ad, score fewer candidates, and if necessary show no ad. Never block the page: the content matters more than one impression.
### Read
- [Ad Click Prediction: a View from the Trenches](https://research.google/pubs/ad-click-prediction-a-view-from-the-trenches/) — Google on sparsity and calibration
- [DLRM: Deep Learning Recommendation Model (paper)](https://arxiv.org/abs/1906.00091) — embeddings plus dense layers
- [Google ML Crash Course: Logistic regression](https://developers.google.com/machine-learning/crash-course/logistic-regression) — log loss and probabilities refresher

## Day 90: Design a ChatGPT-Style LLM Serving Platform
Goal: Design streaming chat over large models and reason about GPU capacity, latency and cost.
Time: 90

### Learn
- **Requirements and token maths** — Assume 10M daily users × 10 messages = 100M/day, about 1,200/s average and 3,500/s peak. With 500 output tokens each, peak is 1.75M tokens/s. Targets: first token under 1 s, then 30+ tokens/s per user. Divide peak by measured tokens/s per GPU node to size the fleet; state that figure as a benchmark you must run.
- **Prefill, decode and the KV cache** — Prefill reads the whole prompt in parallel and is compute-heavy; it sets time to first token. Decode produces one token at a time and is limited by memory bandwidth. Attention keys and values for each past token stay in GPU memory (the KV cache), so memory, not arithmetic, usually caps concurrent users. Long contexts are expensive for this reason.
- **Batching and scheduling** — Continuous batching adds and removes requests at every token step instead of waiting for a batch to finish. Paged KV memory reduces waste. A long prefill can stall everyone's decoding: split it into chunks or run prefill and decode on separate GPU pools. Trade-off: larger batches raise throughput but slow each user's stream.
- **API, data and flow** — `POST /conversations/{id}/messages` streams server-sent events. Tables: `conversation(id, user_id, title)`, `message(id, conversation_id, parent_id, role, content, token_count, status)`; partition by conversation. Flow: gateway auth and token quota, safety check, build context, model router, GPU queue, stream back, save final message. Route turns of one chat to the same replica to reuse cached prefixes.
- **Deep dive: overload and disconnects** — GPUs cannot scale in seconds, so admit by estimated tokens, not requests. Keep per-tier queues with a maximum wait, then shed or route to a smaller model. If a client disconnects, cancel generation or you burn GPUs for nobody. To support resuming, write chunks to a short-lived stream keyed by message ID and replay from the last offset.
### Build
- **Draw it from memory in 35 minutes** — Must appear: token arithmetic, gateway with token-based limits, conversation store, context builder, safety before and after, model router, per-tier queues, continuous batching, KV and prefix cache, streaming path, cancellation, usage metering, GPU autoscaling signal, multi-region note, and the degraded mode. Mark where time to first token is spent.
- **Measure batching yourself** — Run a small open model with vLLM (a free cloud notebook GPU is enough) or a CPU server such as llama.cpp. Send 1, 4, 16 and 32 concurrent requests. Plot total tokens/s, time to first token and time per output token. Mark where latency becomes unacceptable; that is your real capacity.
### Prove
- Q: What metric would you autoscale GPUs on?
  A: Not GPU utilisation, which reads high even at low load. Use queue wait time, KV cache usage and pending prompt tokens. Since loading weights takes minutes, keep warm spares and scale on a forecast for daily peaks.
- Q: How do you charge and limit fairly?
  A: Requests differ by thousands of times in cost, so meter input, cached and output tokens. Reserve prompt tokens plus maximum output at admission, then refund the unused part. Write usage events with a unique request ID, so billing can remove duplicates.
- Q: The conversation exceeds the context window. Options?
  A: Drop the oldest turns, summarise them, or retrieve relevant past turns. I keep the system prompt and recent turns intact and summarise the rest in batches. Changing early text on every turn breaks prefix caching, so compact rarely, not each message.
### Read
- [Efficient Memory Management for LLM Serving with PagedAttention](https://arxiv.org/abs/2309.06180) — the vLLM paper
- [vLLM documentation](https://docs.vllm.ai/en/latest/) — batching, prefix caching, metrics
- [Anyscale: How continuous batching enables 23x throughput](https://www.anyscale.com/blog/continuous-batching-llm-inference) — clear pictures of the idea

## Day 91: Design a Vector Search and RAG Platform
Goal: Design a multi-tenant "ask your company documents" service that cites sources and respects permissions.
Time: 90

### Learn
- **Requirements and storage maths** — Assume 5,000 tenants, 200M documents, 10 chunks each = 2B vectors. At 768 dimensions × 4 bytes that is about 6 TB before index overhead, too much for plain RAM. Quantising to 1 byte per dimension cuts it to about 1.5 TB; keep full vectors on disk for re-scoring. Targets: search p95 200 ms, updates searchable within 5 minutes.
- **Ingestion pipeline and tables** — `document(id, tenant_id, source_uri, version, content_hash, acl)`, `chunk(id, doc_id, version, text, position, embedding_model)`. Steps on queues: fetch, parse, chunk, embed in batches, upsert, then flip the active version so readers never see half a document. Use the content hash to skip unchanged files. Send unparseable files to a dead-letter queue with a visible status.
- **Query flow** — Authenticate, load the user's groups, rewrite the query using chat history, run keyword (BM25) and vector search in parallel with tenant and access filters, merge with reciprocal rank fusion, rerank the top 50 with a cross-encoder, send the best 5-8 chunks to the LLM, and return an answer with chunk IDs as citations. If scores are weak, say "not found".
- **Deep dive: permissions and filters** — Filtering after search can leave zero results and leak counts; filter inside the index. HNSW graphs lose recall with very selective filters because permitted nodes become disconnected, so fall back to brute force when few chunks match. Partition by tenant so a missed filter cannot cross customers. Re-check access against the source of truth before showing text.
- **Deep dive: changing the embedding model** — Vectors from different models cannot be compared, so there is no in-place upgrade. Build a second index beside the first, dual-write new documents, backfill, compare recall on a labelled question set, shift traffic by tenant, then delete the old one. Budget for the double storage and the embedding bill, and store the model name on every chunk.
### Build
- **Draw it from memory in 35 minutes** — Must appear: storage arithmetic, ingestion queues with dead-letter path, version flip, access-control propagation, tenant partitioning (small tenants shared, large ones dedicated), hybrid retrieval, fusion, reranker, prompt with citations, semantic cache with tenant in the key, evaluation loop, deletion path, and the re-embedding plan. Add a latency budget per step.
- **Filter recall experiment** — Put 100k random or real embeddings in pgvector or FAISS. Compute exact neighbours, then measure recall@10 and latency for HNSW with no filter, a 50% filter, and a 0.1% filter, applied before and after search. Write down at which selectivity you would switch to exact search.
### Prove
- Q: A document is deleted for legal reasons. What must happen?
  A: Mark it blocked immediately so queries exclude it, then delete chunks, vectors, cached answers, raw files and derived logs, tracked by a job that records completion. Vector indexes often only mark deletions, so schedule compaction. Backups expire on a documented schedule.
- Q: Answers are wrong. How do you tell if retrieval or generation is at fault?
  A: Use a labelled set of questions with their correct chunks. If the correct chunk is not in the retrieved set, retrieval failed: check chunking, hybrid search, filters. If it was present but the answer is wrong, it is generation: check the prompt, ordering and model.
- Q: Do you need a dedicated vector database?
  A: Not at first. Postgres with pgvector handles millions of vectors and gives transactions, joins and access filters in one place. Move when memory, index build time, or query load hurts other workloads, or when billions of vectors require sharding and disk-based indexes.
### Read
- [HNSW: Efficient and robust approximate nearest neighbor search](https://arxiv.org/abs/1603.09320) — the graph index paper
- [Anthropic: Contextual Retrieval](https://www.anthropic.com/news/contextual-retrieval) — hybrid search and reranking results
- [pgvector README](https://github.com/pgvector/pgvector) — filtering, HNSW and IVFFlat trade-offs

## Day 92: Design a Multi-Tenant Agent Platform
Goal: Design a service where customers run long-lived tool-using agents safely, reliably and within budget.
Time: 90

### Learn
- **Requirements** — Assume 2,000 tenants and 500k runs/day, lasting from 10 seconds to 2 hours, averaging 20 model calls each: 10M calls/day, about 115/s average. Needs: survive worker crashes, pause days for human approval, stream progress, isolate code execution, and cap spending. Non-goal: training models. Long duration rules out holding one HTTP request open.
- **Data model** — `agent(id, tenant_id, version, prompt, tools)`, `run(id, agent_version, status, budget, spent, lease_owner, lease_expires)`, `step(run_id, seq, type, input_ref, output_ref, status)`, `approval(run_id, step_seq, state, decided_by)`. Steps are append-only, forming both the audit log and the recovery point. Large outputs go to object storage, with only references in the row.
- **High-level flow** — API creates a run and enqueues it. A worker takes a lease, loads steps, calls the model through a gateway, executes tools through a broker, saves each result, and repeats. Progress events go to a stream that clients read by offset, so reconnecting loses nothing. Waiting for approval releases the worker; the approval event enqueues the run again.
- **Deep dive: crashes without double actions** — A worker may die after sending an email but before saving. Replaying would send two. Resolution: save the intent first, pass an idempotency key of `run_id:seq` to the tool, and save the result. If a tool lacks idempotency, query whether it happened, or ask a human. Leases with increasing fencing numbers stop a paused old worker from writing.
- **Deep dive: hostile input and isolation** — Any web page or email an agent reads may carry instructions. Prompts alone cannot stop that, so enforce it in the broker: per-agent tool allowlist, the end user's own scoped credentials, approval for irreversible actions, and outbound network allowlists. Run code in per-run microVMs with no secrets inside; the broker adds credentials outside the sandbox.
### Build
- **Draw it from memory in 35 minutes** — Must appear: run and step tables, queue with per-tenant fairness, leases, model gateway with fallback and metering, tool broker with policy, credential vault, sandbox pool, approval path, event stream, token and time budgets, trace store, evaluation on version change, and a kill switch per tenant and tool. Narrate one crash and one injection attempt.
- **Crash-proof run loop** — In Python with Postgres, write a worker that runs a scripted 5-step agent with a fake email tool. Kill the process at random points 50 times and restart it. Prove that each run finishes and exactly one email per step exists, by checking the tool's idempotency table.
### Prove
- Q: One tenant starts 50,000 runs. How do others stay unaffected?
  A: Keep a queue or virtual queue per tenant and schedule round-robin by weight, with a concurrency cap per tenant. Model-provider token quota is shared too, so the gateway enforces tenant token budgets. Excess runs wait, with their queue position visible.
- Q: Build on a workflow engine such as Temporal, or your own?
  A: Durable timers, retries and replay are hard to get right, so I would use an engine first, with model and tool calls as activities. Reasons to build: extreme scale, tight cost, or needing step history in your own schema. The cost is operating another system.
- Q: How do you stop an agent looping forever?
  A: Enforce outside the model: maximum steps, tokens, money and wall time per run, checked before every call. Also detect the same tool with the same arguments repeating. On a limit, ask for a final answer with what it has, or pause for a human.
### Read
- [Anthropic: Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) — when agents are worth the complexity
- [Temporal: How Temporal works](https://docs.temporal.io/temporal) — durable execution explained
- [OWASP Top 10 for LLM Applications](https://genai.owasp.org/top-10-for-llm-applications-2026/) — threats to cover in the interview
