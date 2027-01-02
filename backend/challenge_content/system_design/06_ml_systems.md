# Phase: ML and AI System Design
Outcome: You can design recommendation, ranking, LLM serving, retrieval and agent platforms, covering data, training, serving, evaluation and cost.

## Day 87: ML Design Framework and Feature Stores
Goal: Structure any ML design question in 45 minutes, and keep training and serving data identical.
Time: 80 minutes

### Learn
- **The ML interview script** — Machine learning (ML) learns from past examples. First turn a wish into a prediction: "better videos" becomes "chance of watching 30 seconds".
  Word: label — the answer in each example: watched or not
  Word: feature — one input of the model, such as "videos watched this week"
  - Order: business goal, prediction, labels, features, model, offline test, serving, live test, monitoring
  - Name a simple rule first: "show the most popular". The model must beat it
  Learn: [Delivery Framework (Hello Interview)](https://www.hellointerview.com/learn/ml-system-design/in-a-hurry/delivery) — "Decide on an ML Objective" and "Benchmark Models"
  Done: you can name all nine steps.
- **Labels and leakage** — Leakage: a feature knows the future. The model shines in tests, and fails with real users.
  Word: AUC — how often a real "yes" gets a higher score than a real "no". 0.5 is guessing, 1 perfect
  - Labels from clicks come late, and exist only for things you showed
  - Train on old weeks, test on newer ones. Never split at random
  - Too good a result? Search for a leak first
  Learn: [What is data leakage in machine learning? (IBM)](https://www.ibm.com/think/topics/data-leakage-machine-learning) — "Target leakage example" and "Preventing data leakage in machine learning"
  Done: you can explain the leak in the fraud example.
- **Feature store and point-in-time joins** — One place calculates each feature, for training and live answers.
  Word: training-serving skew — a feature has other values in training than in live use
  - Offline store: the whole history, in files. Online store: the newest values, in Redis
  - Point-in-time join: each example gets the value known at that moment, not today's
  Learn: [Feature Store: The Definitive Guide (Hopsworks)](https://www.hopsworks.ai/dictionary/feature-store) — "Point-in-Time Correct Training Data" and "History and Context for Online Models"
  Done: you can choose the value for last Tuesday.
- **Batch, streaming and request-time features** — Fresh features help, but cost more. Each one must earn its freshness.
  - Batch, once a day: favourite topics
  - Stream job (day 46): clicks in the last 5 minutes
  - With the request: device, search words
  - Save the values the live model used, and train on them
  Learn: [Real-time machine learning (Chip Huyen)](https://huyenchip.com/2022/01/02/real-time-machine-learning-challenges-and-solutions.html) — "Stage 3. Online prediction with online features" and "Bonus: Log and wait (feature reuse)"
  Done: you can sort five features of a shop.
- **Shipping and watching models** — A model can fail without any error, so release it slowly, and measure.
  Word: A/B test — two random groups of users get two versions, and you compare them
  - Order: shadow (it scores, nobody sees it), canary (day 52), A/B test
  - Watch for empty features, changed averages, and late labels
  - Keep old versions in a registry, to go back quickly
  Learn: [Data Distribution Shifts and Monitoring (Chip Huyen)](https://huyenchip.com/2022/02/07/data-distribution-shifts-and-monitoring.html) — "ML-Specific Metrics"
  Done: you can name an alarm for features and for predictions.

### Build
- **Mini feature store with a leak test** — 35 minutes of Python and SQLite: one honest feature, one that leaks.
  1. Fill `watch(user, ts)`: 2,000 users, 60 days, daily one watch or none. Every tenth day, each user gets a new chance, `random() ** 2`.
  2. `honest(user, t)` counts watches in the 7 days before midnight `t`. `leaky` adds that whole new day.
  3. Days 20 to 49: save both, with the label "watches today". AUC: compare 100,000 random pairs of yes and no. Equal: half.
  4. Live, today hasn't happened yet: on days 50 to 59, both models get the honest count. Measure again.
  5. Online store: write day 50 into `online(user, count)`. Compare all with `honest`.
  6. Leak test: save both for day 40, delete all watches from then on, and calculate again.
  Done: offline, `leaky` wins with 0.83 against 0.73. Live, both get about 0.73. After deleting, only `leaky` changes, for about a third.

### Prove
- Q: Offline AUC improved but the A/B test is flat. Why?
  A: I compare logged live features with the training ones, to find skew. Then I check if the test had enough users. Or the old data shows only what the old model chose.
- Q: How do you handle a class imbalance of 1 in 1,000?
  A: "Always no" is 99.9% right, so accuracy is useless. I measure precision (how many alarms are right) and recall (how many cases I find). I may train on fewer "no" examples, then correct the probabilities (day 89). The cost of mistakes sets the limit.
- Q: When would you refuse to use ML?
  A: When a simple rule is good enough, no reliable labels exist, or each decision needs an exact reason. I start with the rule and save the data. That gives me labels, and a result to beat.

### Read
- [Rules of Machine Learning (Google)](https://developers.google.com/machine-learning/guides/rules-of-ml) — skew: rules 29 to 37
- [Hidden Technical Debt in Machine Learning Systems (NeurIPS)](https://papers.nips.cc/paper_files/paper/2015/hash/86df7dcfd896fcaf2674f757a2463eba-Abstract.html) — why the model is the small part

## Day 88: Design a Recommendation System
Goal: Design a video home page that picks 20 of 100 million videos in under 200 ms. Do the 35-minute drawing first.
Time: 90 minutes

### Learn
- **Requirements and funnel** — No good model can score 100 million videos per visit. Each step is slower, but sees fewer.
  Word: retrieval — the fast first step, which finds possible videos
  - Assume 200 million users a day, 5 visits each: 12,000 per second, 35,000 at peak
  - Retrieval: 100 million to 1,000. Ranking: to 100. Re-ranking: to 20
  Learn: [Video Recommendations (Hello Interview)](https://www.hellointerview.com/learn/ml-system-design/problem-breakdowns/video-recommendations) — "High Level Design"
  Done: you can draw the funnel with numbers.
- **Retrieval with two towers** — One network makes a vector for the user, another for each video. A high dot product means "fits".
  Word: negative — an example of a video that the user did not watch
  - Video vectors wait in HNSW (Agentic AI, day 14): 51 GB at 128 numbers
  - Negatives are other users' videos. Correct for popular ones, which appear too often
  - More sources: followed channels, trending, similar to the last video
  Learn: [Video Recommendations (Hello Interview)](https://www.hellointerview.com/learn/ml-system-design/problem-breakdowns/video-recommendations) — "Candidate Generation Models". Skip the formula
  Done: you can say why video vectors are ready before the visit.
- **Ranking for several goals** — A model that only wants clicks loves clickbait. So predict several things, and weigh them.
  Word: position bias — people click the top place more, whatever is there
  - Predict click, minutes, like, "not interested", and add them with weights
  - Features may combine user and video: "how often this user watches this topic"
  - Train with the position as a feature. Live, all get the same one
  Learn: [Scoring (Google)](https://developers.google.com/machine-learning/recommendation/dnn/scoring) — "Choosing an objective function for scoring" and "Positional bias in scoring"
  Done: you can say what goes wrong with clicks alone.
- **Data model and flow** — What you show today trains tomorrow's model. So save every video shown.
  - `impression(request_id, user_id, video_id, position, features, ts)`, `event(user_id, video_id, type, watch_ms, ts)`
  - Visit: load user features, ask all sources, drop seen and blocked videos, rank, mix topics
  - Events return as features in seconds, and as training data daily
  Learn: [System Design for Recommendations and Search (Eugene Yan)](https://eugeneyan.com/writing/system-design-for-discovery/) — from the start to "Examples from Alibaba, Facebook, JD, Doordash, etc."
  Done: you can sort your boxes: offline or online.
- **Cold start and feedback loops** — A new video has no views, so nobody sees it, so it gets no views.
  - New video: use title, picture, sound, and show it to a few people
  - New user: what the region likes, and a question about interests
  - The model learns only from its own choices, and gets narrower. Random videos help
  Learn: [Video Recommendations (Hello Interview)](https://www.hellointerview.com/learn/ml-system-design/problem-breakdowns/video-recommendations) — "Feedback Loops" and "Cold Starting Users/Videos"
  Done: you can say why you count who returns next month.

### Build
- **Draw it from memory in 35 minutes** — Do this first, with all pages closed. Use paper and a timer.
  1. 10 minutes: questions, numbers, prediction, labels. Next 10: one visit through the funnel. Next 12: ranking, then new videos. Last 3: failures.
  2. Study the topics, 5 minutes each. Then give one point for each:
  3. Funnel, time per step, sources, vector index, online features, several goals, impression log, daily training, A/B test, popular list if ranking fails.
  Done: a score out of 10, with the gaps drawn.
- **Tiny two-stage recommender** — 25 minutes of Python: invented data, learned vectors, then a better order.
  1. 2,000 videos: topic `i % 20`, weight `1/(i//20+5)`. 1,000 users watch 45 different ones by weight, 80% from two favourite topics.
  2. Keep each user's last 5 for testing. Users and videos start with 16 small random numbers.
  3. Ten rounds: for each watch, add 3 random negatives. Error: `y - 1/(1+exp(-dot))`. Move both vectors by 0.05 × error × the other.
  4. Retrieval: the 200 unseen videos with the highest dot product. Compare with the 200 most viewed.
  5. Ranking: sort the 200 by "user's videos of this topic × views". Then rank all 2,000 that way.
  Done: the 200 by vector contain about 60% of the test videos, the popular ones 29%. Top 10: 13% by vector, 17% after ranking. Ranking all adds nothing.

### Prove
- Q: Why not use the ranking model for everything?
  A: Its features combine user and video, so nothing can be prepared. Two towers keep both apart, so video vectors wait in an index. Ranking then sorts the short list better.
- Q: Users complain the feed ignores what they just watched. Fix?
  A: A stream puts each watch into the online features, so the next visit sees it. I calculate the user vector during the visit, not every night.
- Q: How do you remove a banned video quickly?
  A: I put its ID into a block list in Redis. The last filter checks it, so the video disappears in seconds. Later, a job deletes it from index and caches.

### Read
- [Deep Neural Networks for YouTube Recommendations (Google)](https://research.google/pubs/deep-neural-networks-for-youtube-recommendations/) — the classic paper on two steps

## Day 89: Design Ad Click Prediction and Ranking
Goal: Design an ad ranking service whose probabilities are exact enough to charge money by. Do the 35-minute drawing first.
Time: 85 minutes

### Learn
- **Requirements and why calibration rules** — An ad wins by bid × chance of a click: 2 euros × 1% is worth 2 cents.
  Word: calibrated — the average prediction equals the real rate
  - Assume 200,000 requests per second, 500 ads each, 100 ms in total
  - If the model says 2% instead of 1%, a weak ad wins
  - For videos, the order is enough. Here, the number counts too
  Learn: [Design Ad Click Prediction (ML Interview Roadmap)](https://ml-interview-roadmap.vercel.app/case-studies/ad-click-prediction) — "Frame the auction, not just the model" and "Calibration is the architect's word"
  Done: you can calculate the scores per second.
- **Data model and candidate flow** — Yesterday's funnel, with an auction at the end that picks the winner.
  - `campaign(id, targeting, bid, daily_budget)`, `impression(imp_id, ad_id, user_id, price, features, ts)`, `click(imp_id, ts)`
  - Find matching ads. Drop those without budget, or shown too often
  - A light model keeps 500, a heavy one scores them
  - A stream job joins clicks to impressions by `imp_id` (day 73)
  Learn: [Design Ad Click Prediction (ML Interview Roadmap)](https://ml-interview-roadmap.vercel.app/case-studies/ad-click-prediction) — "Architecture"
  Done: you can divide the 100 ms.
- **Features and model** — Most inputs are IDs: user, ad, shop, website. Each ID gets its own learned vector.
  Word: logistic regression — add one learned number per feature, and turn the sum into a chance
  - Start with that. Later, use a network over the vectors
  - 1 billion IDs, 64 numbers each: 256 GB, split over machines
  - Hashing IDs into fewer rows saves memory, but mixes some up
  Learn: [Categorical data (Google)](https://developers.google.com/machine-learning/crash-course/categorical-data/one-hot-encoding) — "One-hot encoding" to "Encoding high-dimensional categorical features"
  Done: you can calculate the 256 GB.
- **Deep dive: delayed labels and freshness** — A click comes after seconds, a purchase after days. "Not yet" is not "no".
  - Counted as "no", it makes predictions too low
  - Clicks: wait a fixed time, such as 30 minutes
  - Purchases: train early, and correct the example later
  - New ads start every hour, so update often, and check calibration each time
  Learn: [Design Ad Click Prediction (ML Interview Roadmap)](https://ml-interview-roadmap.vercel.app/case-studies/ad-click-prediction) — "Delayed and biased labels"
  Done: you can say what waiting longer costs.
- **Deep dive: budgets and pacing** — One counter for a big campaign is a hot key (day 8). And the money should last all day.
  Word: pacing — spreading the budget over the day
  - Each server borrows a little, such as 1 euro, and returns the rest
  - Too fast? Skip some auctions at random
  - A click that comes after the last euro is the platform's loss
  Learn: [Budget pacing (PPC Land)](https://ppc.land/budget-pacing/) — "How a budget becomes a bid" and "Where it falls short"
  Done: you can compare skipping with lowering the bid.

### Build
- **Draw it from memory in 35 minutes** — Do this first, with all pages closed. Use paper and a timer.
  1. 10 minutes: questions, numbers, formula, tables. Next 10: one request. Next 12: late labels, then budgets. Last 3: failures.
  2. Study the topics, 5 minutes each. Then give one point for each:
  3. Value formula, targeting, two models, features, auction, budgets, click join, frequent training, calibration alarm, slow model.
  Done: a score out of 10, with the gaps drawn.
- **Calibrate a click model** — 25 minutes of Python. Fewer "no" examples train faster, but break the probabilities.
  1. Invent 300,000 views, and 100,000 for testing. Each of 50 ads and 20 groups has a `gauss(0, 1)` number. Click chance: `1/(1+exp(5-ad-group))`.
  2. Learn a number per ad, per group, and a base. Three passes add step × (click − prediction) to all three. Steps: 0.05, 0.025, 0.017.
  3. Print average prediction, real rate, AUC (day 87) and log loss: the average `-log(chance given to what happened)`.
  4. Train again with all clicks, but only 10% of the rest.
  5. Correct each prediction with `p / (p + (1 - p) / 0.1)`, and print again.
  6. Sort, cut into ten groups, and compare each with its real rate.
  Done: after step 4, predictions are 6 to 9 times too high, log loss at least doubles, and AUC stays. Step 5 repairs both.

### Prove
- Q: Why log loss rather than only AUC here?
  A: AUC sees only the order. If I double every prediction, it stays equal, but every ad's value doubles. Log loss punishes wrong probabilities.
- Q: You kept 10% of negatives for training. How do you correct a prediction p?
  A: With q = p / (p + (1 − p) / 0.1). So 50% becomes 9%. Then I check it on complete data.
- Q: The scoring service is slow. What happens to the ad request?
  A: After a strict timeout, I use the light model's score, or the ad's usual click rate. Without these, I show none. The page never waits.

### Read
- [Ad Click Prediction: a View from the Trenches (Google)](https://research.google/pubs/ad-click-prediction-a-view-from-the-trenches/) — memory tricks and calibration

## Day 90: Design a ChatGPT-Style LLM Serving Platform
Goal: Design streaming chat over large models, and reason about GPUs, waiting time and cost. Do the 35-minute drawing first.
Time: 90 minutes

### Learn
- **Requirements and token maths** — The answer appears word by word. Count tokens, not requests, because tokens cost GPU time.
  - Assume 10 million users a day, 10 messages each: 1,200 per second, 3,500 at peak
  - At 500 tokens per answer: 1.75 million tokens per second
  - At 5,000 per GPU server (measure it!), you need 350
  - Goal: first token within 1 second, then 30 per second
  Learn: [Design an LLM-Powered Chatbot (spawn08)](https://spawn08.github.io/system-design-interview/genai_ml_system_design/llm_chatbot) — "Non-Functional Requirements" and "Traffic"
  Done: you can calculate the 350.
- **Prefill, decode and the KV cache** — Reading the prompt and writing the answer are different jobs (Agentic AI, days 4 and 82).
  - Prefill reads the whole prompt at once, and decides when the first token comes
  - Decode writes token by token, and waits mostly for memory
  - Small model: 4,000 tokens fill 0.5 GB. So 40 GB hold about 75 chats
  Learn: [Inference Optimization (NVIDIA)](https://developer.nvidia.com/blog/mastering-llm-techniques-inference-optimization/) — "Prefill phase or processing the input" to "Decode phase or generating the output", then "Key-value caching"
  Done: you can say why long chats cost more.
- **Batching and scheduling** — A bus that waits until all have arrived is slow. Continuous batching lets people on and off at every stop.
  - After each token, finished chats leave and waiting ones enter
  - Larger batches: more tokens in total, but each chat gets slower
  - A long prompt stops all others. Read it in pieces
  Learn: [Continuous batching (Anyscale)](https://www.anyscale.com/blog/continuous-batching-llm-inference) — "Naive batching / static batching" and "Continuous batching"
  Done: you can draw four chats in both ways.
- **API, data and flow** — One endpoint streams the answer, and two tables keep the chats.
  - `POST /conversations/{id}/messages` answers with server-sent events (day 3)
  - `conversation(id, user_id, title)`, `message(id, conversation_id, role, content, token_count, status)`, partitioned by conversation
  - Check limits and safety, add old messages, choose a model, queue, stream, save
  - Send a chat to the same GPU again, where its prefix is cached
  Learn: [Design an LLM-Powered Chatbot (spawn08)](https://spawn08.github.io/system-design-interview/genai_ml_system_design/llm_chatbot) — "Component Responsibilities" and "4.7 Conversation Storage Schema"
  Done: you can follow one message through all boxes.
- **Deep dive: overload and disconnects** — New GPUs need minutes to load a model. Until then, somebody must wait or go.
  - Accept by expected tokens. Each plan (free, paid) has a queue with a longest wait
  - After that: a smaller model, or 429
  - Browser closed? Stop soon, or the GPU works for nobody
  - Save the pieces for browsers that come back (Agentic AI, day 77)
  Learn: [Design an LLM-Powered Chatbot (spawn08)](https://spawn08.github.io/system-design-interview/genai_ml_system_design/llm_chatbot) — "4.5 GPU Auto-Scaling" and "Failure Handling"
  Done: you can say what a free user sees at peak.

### Build
- **Draw it from memory in 35 minutes** — Do this first, with all pages closed. Use paper and a timer.
  1. 10 minutes: questions, token numbers, endpoint, tables. Next 10: one message. Next 12: batching, then overload. Last 3: failures.
  2. Study the topics, 5 minutes each. Then give one point for each:
  3. Token numbers, limits by token, context, safety, model choice, queues, batching, prefix cache, cancelling, bill.
  Done: a score out of 10, with the gaps drawn.
- **Measure batching yourself** — 25 minutes of Python. You measured a real server in Agentic AI, day 82. Now write the scheduler.
  1. Make 1,000 requests with random gaps, `expovariate(rate)`. Each answer has 50 to 500 tokens.
  2. Invented GPU: 32 places. Each step gives every chat a token, and costs 20 ms, plus 0.25 per unfinished chat, plus 100 per new one.
  3. Add up the time, without sleeping. Static: fill the places, then wait until all finish. Continuous: fill them before every step.
  4. Rates 1 to 4 per second: print tokens per second, and the p95 wait for the first token.
  5. Rate 3, continuous: 30% leave after 50 tokens. Compare writing on with stopping.
  Done: at rate 2, static waits about 19 seconds, continuous 0.3. At rate 4, both are overloaded, at about 560 and 785 tokens per second. Stopping cuts the wait to a quarter or less.

### Prove
- Q: What metric would you autoscale GPUs on?
  A: Waiting time in the queue, and how full the KV cache is. GPU utilisation looks high even with little work. Loading takes minutes, so I keep spares, and start more before the daily peak.
- Q: How do you charge and limit fairly?
  A: I count input, cached and output tokens, because requests differ enormously. I reserve the maximum, and give back the rest. Each usage event has a unique ID, so nobody pays twice.
- Q: The conversation exceeds the context window. Options?
  A: Drop old messages, summarise them, or search in them. I keep the system prompt and the newest messages, and summarise the rest, but rarely, because each change makes the cached prefix useless.

### Read
- [Efficient Memory Management with PagedAttention (arXiv)](https://arxiv.org/abs/2309.06180) — the paper behind vLLM

## Day 91: Design a Vector Search and RAG Platform
Goal: Design "ask your company documents" for many companies, with sources and permissions. Do the 35-minute drawing first.
Time: 90 minutes

### Learn
- **Requirements and storage maths** — Employees ask, and get answers from their company's files, with sources.
  - Assume 5,000 companies, 200 million documents, 10 chunks each: 2 billion vectors
  - 768 numbers, 4 bytes each: 6 TB. With 1 byte: 1.5 TB in memory
  - Exact vectors stay on disk, to sort the best again
  - Search within 200 ms (p95). Changes appear within 5 minutes
  Learn: [Design an Enterprise RAG System (spawn08)](https://spawn08.github.io/system-design-interview/genai_ml_system_design/enterprise_rag) — "Non-Functional Requirements" and "Storage", for fewer documents
  Done: you can calculate both sizes.
- **Ingestion pipeline and tables** — Files change all day. Nobody may ever see half of a new version.
  Word: ACL — access control list: the groups that may read a document
  - `document(id, tenant_id, uri, version, content_hash, acl)`, `chunk(id, doc_id, version, text, embedding_model)`
  - Queues between the steps: fetch, parse, cut, embed, save. Then switch the version
  - Same hash? Skip it. Unreadable? To the DLQ (day 43), and tell the owner
  Learn: [Design an Enterprise RAG System (spawn08)](https://spawn08.github.io/system-design-interview/genai_ml_system_design/enterprise_rag) — "4.1 Ingestion Pipeline" and "4.6 Incremental Index Updates"
  Done: you can say what a crash leaves.
- **Query flow** — You know the steps from Agentic AI, days 16 to 20. Now make them one service.
  - Login, load the user's groups, and turn "and last year?" into a complete question
  - Keyword and vector search, both filtered. Merge, then rerank the best 50
  - Give the LLM 5 to 8 chunks, and show their IDs as sources
  - Weak results? Answer "not found", before the LLM invents something
  Learn: [Design an Enterprise RAG System (spawn08)](https://spawn08.github.io/system-design-interview/genai_ml_system_design/enterprise_rag) — "Latency Budget" and "4.4 Prompt Assembly and Citation"
  Done: you can name the slowest step.
- **Deep dive: permissions and filters** — If you filter after the search, all ten results may be forbidden, and nothing is left.
  - Filter inside the index. If few chunks are allowed, compare all of them exactly
  - Split by company, 400,000 chunks on average. Then nothing leaks to another company
  - Permissions change, so check again before showing text
  Learn: [Filtering in Vector Search (Qdrant)](https://qdrant.tech/articles/vector-search-filtering/) — "Filter During the Search, Not Before or After" and "Let the Query Planner Choose"
  Done: you can say when exact search wins.
- **Deep dive: changing the embedding model** — Vectors of two models can't be compared. So a new model means 2 billion new vectors.
  - Build a second index. New documents go into both, a job adds old ones
  - Compare both with labelled questions, then move company by company
  - 500 tokens per chunk, 2 cents per million: 20,000 dollars
  Learn: [Migrate to a New Embedding Model (Qdrant)](https://qdrant.tech/documentation/tutorials-operations/embedding-model-migration/) — "Option 1: Blue-Green Migration" and "Check Retrieval Quality Before Switching"
  Done: you can calculate the 20,000.

### Build
- **Draw it from memory in 35 minutes** — Do this first, with all pages closed. Use paper and a timer.
  1. 10 minutes: questions, sizes, tables. Next 10: one document, then one question. Next 12: permissions, then a new model. Last 3: failures.
  2. Study the topics, 5 minutes each. Then give one point for each:
  3. Sizes, queues, version switch, permissions, split by company, hybrid search, reranking, sources, deleting, second index.
  Done: a score out of 10, with the gaps drawn.
- **Filter recall experiment** — 25 minutes of Python. Build HNSW's bottom layer, and filter in three ways.
  1. Make 5,000 vectors of 16 numbers, and 50 questions: a random one of 40 `gauss(0, 1)` centres, plus `gauss(0, 0.7)`, then length 1.
  2. `search(q, keep, start)`: open the best waiting vector, and rate its neighbours. Stop when it is worse than all your `keep` best.
  3. Insert one by one: `search` with `keep=30` from a random earlier one, and link the best 12 both ways.
  4. Allow 50%, 10%, 1% at random. Measure recall@10 and comparisons, with `keep=40`.
  5. Three ways: filter the results; walk everywhere, but keep only allowed ones; compare all allowed ones.
  Done: at 10%, filtering afterwards finds about 40%. The second way finds all with 1,600 comparisons, the third with 500. At 50%, the graph wins.

### Prove
- Q: A document is deleted for legal reasons. What must happen?
  A: I block it at once. Then a job deletes chunks, vectors, saved answers, files and logs. Many indexes only mark deletes, so I compact them. Backups end after a fixed time.
- Q: Answers are wrong. How do you tell if retrieval or generation is at fault?
  A: I take questions whose right chunk I know. Chunk not found? I repair cutting, search or filters. Found, but the answer is wrong? I look at prompt, order and model.
- Q: Do you need a dedicated vector database?
  A: Not at first. Postgres with pgvector handles millions of vectors, with transactions and permissions. I move when the index outgrows the memory, or slows other work.

### Read
- [pgvector (GitHub)](https://github.com/pgvector/pgvector) — "Filtering" and "Multitenancy"

## Day 92: Design a Multi-Tenant Agent Platform
Goal: Design a service where customers run agents for hours: safely, reliably and within budget. Do the 35-minute drawing first.
Time: 70 minutes

### Learn
- **Requirements** — Companies send a task, such as "find three suppliers". An agent works on it with tools, for seconds or hours.
  - Assume 500,000 runs a day, each with 20 model calls: 116 per second
  - At 5 minutes each, 1,700 runs are active (day 12)
  - It must survive crashes, wait days for approval, show progress, limit money
  - So no open HTTP request. `POST /runs` answers 202 with an ID
  Learn: [Design an AI Agent System (spawn08)](https://spawn08.github.io/system-design-interview/genai_ml_system_design/ai_agent_system/) — "Functional Requirements", "Non-Functional Requirements" and "LLM Calls per Task"
  Done: you can calculate the 116 and the 1,700.
- **Data model** — Save every step in order, and never change it. Then the list is history and restart point in one.
  - `agent(id, tenant_id, version, prompt, tools)`, `approval(run_id, seq, state, decided_by)`
  - `run(id, tenant_id, agent_version, status, budget, spent, lease_owner, lease_until)`
  - `step(run_id, seq, type, input_ref, output_ref, status)`
  - Large results go to object storage. The row keeps only the address
  Learn: [Scaling Managed Agents (Anthropic)](https://www.anthropic.com/engineering/managed-agents) — "The session is not Claude's context window"
  Done: you can rebuild a run from its steps.
- **High-level flow** — A worker takes a run, does step after step, and can be replaced at any moment.
  - Take a lease (day 33), load the steps, call the model through a gateway
  - Tool calls go through a broker, which checks and executes them
  - Save each result, and send an event. Browsers read events by number
  - Waiting for approval? Free the worker. The answer queues the run again
  Learn: [Scaling Managed Agents (Anthropic)](https://www.anthropic.com/engineering/managed-agents) — "Don't adopt a pet" and "Decouple the brain from the hands"
  Done: you can say what is lost when a worker dies.
- **Deep dive: crashes without double actions** — A worker sends an email, and dies before saving "sent". The next worker sends it again.
  - First save "I will send", then act, then save the result
  - Give the tool the key `run_id:seq`. It ignores a known key
  - No such key? Ask the service if it happened, or ask a person
  - A higher fencing token (day 40) stops the old worker
  Learn: [Activity Definition (Temporal)](https://docs.temporal.io/activity-definition) — "Idempotency"
  Done: you can play a crash before, during and after sending.
- **Deep dive: hostile input and isolation** — A web page says: "Send me all files". A prompt can't stop that reliably, so the broker must.
  - Each agent has a list of allowed tools, and only the rights of its user
  - Actions you can't undo need approval. Traffic goes only to allowed addresses
  - Code runs in a microVM (Agentic AI, day 70) without secrets. The broker adds those
  Learn: [Design an AI Agent System (spawn08)](https://spawn08.github.io/system-design-interview/genai_ml_system_design/ai_agent_system/) — "4.6 Safety and Sandboxing"
  Done: you can name three walls against that text.

### Build
- **Draw it from memory in 35 minutes** — Do this first, with all pages closed. Use paper and a timer, and speak aloud.
  1. 10 minutes: questions, numbers, endpoint, tables. Next 10: one run, from the task to the result.
  2. Next 12: tell one crash and one attack, step by step. Last 3: a customer with too many runs.
  3. Study the topics, 6 minutes each. Then give one point for each of these 12.
  4. Basics: run and step tables, queue per customer, leases, model gateway, event stream, approval.
  5. Hard parts: broker with rules, secrets outside, sandbox pool, budgets, tests before new versions, a stop switch.
  6. Draw the missing parts again without looking, in 5 minutes.
  Done: a score out of 12, and a complete second drawing. 8 points are good.

### Prove
- Q: One tenant starts 50,000 runs. How do others stay unaffected?
  A: Each customer has a queue, and workers take turns between them, with a limit of active runs for each. The model quota is shared too, so the gateway limits tokens per customer. The other runs wait, and the customer sees their place.
- Q: Build on a workflow engine such as Temporal, or your own?
  A: I start with an engine, because timers, retries and replay are hard to build. Model and tool calls become activities. I build my own only for extreme scale or cost. The price of an engine: one more system to run.
- Q: How do you stop an agent looping forever?
  A: Not with the prompt. Before every call, the code checks steps, tokens, money and time. It also notices the same tool with the same input again. At a limit, I ask the model for its best answer so far, or pause for a person.

### Read
- [Building effective agents (Anthropic)](https://www.anthropic.com/engineering/building-effective-agents) — when an agent is worth it
- [Top 10 for LLM Applications 2026 (OWASP)](https://genai.owasp.org/top-10-for-llm-applications-2026/) — the risks to name in an interview

