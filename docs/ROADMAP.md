# Roadmap

Written by `backend/tools/make_roadmap.py` from `roadmap.json`, `videos.json` and the lessons in
`backend/challenge_content/`.
Change those, then run the script again. Don't edit this file by hand.

The pictures are in `docs/images/`, as `.svg` (sharp at every size) and as `.png` (easy to share or print).

**How to read them**

- A box is one topic, with its days.
- An arrow goes from a topic to the next one that builds on it.
- A filled box with a thick border is a project. A dashed box is a mock interview.
- You don't have to choose a path: follow the day numbers, and every topic comes at the right time.

## All three tracks, week by week

![All three tracks over 20 weeks](images/roadmap-overview.svg)

One week is 5 study days, then one practice day. You study all three tracks every day.

| Week | Days | Agentic AI Engineer | DSA with Python | System Design |
|---|---|---|---|---|
| 1 | 1-5 | Tokens and sampling; Attention and a mini-GPT; KV cache, choosing a model | Big-O and Python costs; Arrays in place; Hash maps; Prefix sums and Kadane | Life of a request; Estimation; HTTP and APIs; Servers and threads |
| 2 | 6-10 | LLM APIs and async code; Prompts and JSON output; Tool calling | Prefix sums and Kadane; Two pointers; Matrices and strings | Load balancing; Caching and CDN; Rate limits |
| 3 | 11-15 | The agent loop; Project 1: a terminal coding agent; Embeddings and indexes; Parsing and chunking | Matrices and strings; Review and mock interview 1; Sliding window | Timeouts and latency; Interview framework; Case study: a URL shortener; Storage engines |
| 4 | 16-20 | Hybrid search, reranking; Query routing; Measuring RAG | Sliding window; Stacks; Monotonic stack, deque | Indexes, transactions; Data models, NoSQL |
| 5 | 21-25 | Context and access; Graph RAG and agentic RAG; Tables, images, SQL; Project 2: a production RAG service | Monotonic stack, deque; Binary search; Search on the answer | Replication; Partitioning; Dynamo and Cassandra |
| 6 | 26-30 | Project 2: a production RAG service; LangChain basics; Graphs, state and routing | Linked lists; LRU cache; Review and mock interview 2 | PostgreSQL at scale; Search, maps, time series |
| 7 | 31-35 | Graphs, state and routing; Tools and ReAct; Checkpoints, time travel | Recursion and sorting; Trees: DFS and BFS | Three case studies; Review and mock interview 1; Consistency and clocks |
| 8 | 36-40 | Approvals and recovery; Streaming, parallel runs | Search trees, tree DP | Consistency and clocks; Gossip and Raft; Locks and leases |
| 9 | 41-45 | Memory; Runtime, middleware; Testing and tracing | Heaps; Intervals, sweep line | Sagas and outbox; Queues; Kafka |
| 10 | 46-50 | Project 3: a support agent with refunds; Workflow patterns; Planning and reflection | Tries; Review and mock interview 3; Backtracking | Streams and batch; Classic papers; Services and CQRS; Review and mock interview 2 |
| 11 | 51-55 | Planning and reflection; Context engineering; Tool design; MCP | Backtracking; Graphs: DFS and BFS | Containers; Deploy and monitor; Security; Regions, cost, chaos |
| 12 | 56-60 | Multi-agent systems; Deep agents, SDKs, A2A; Coding, browser, voice agents | Topological sort; Union-find; Searching states | Regions, cost, chaos; Low-level design; Feeds |
| 13 | 61-65 | Project 4: a deep research system; Evals and LLM judges; Agent evals, statistics | Dijkstra; Spanning trees; All-pairs paths; Bridges, Euler paths | Chat and alerts; Video; Maps and places |
| 14 | 66-70 | Agent evals, statistics; Tracing and dashboards; Prompt injection; Guardrails, sandboxes | Review and mock interview 4; From brute force to DP; One-row DP; Knapsack and LIS | Tickets; Files and documents; Mock 3: carpool; Typeahead, crawler |
| 15 | 71-75 | Reliability and cost; Attack your own projects; Project 5: an evaluation platform | Knapsack and LIS; Grid DP; String DP | Typeahead, crawler; Queues and counting; Money and stock |
| 16 | 76-80 | Project 5: an evaluation platform; Serving agents; Tenants, queues, workers; CI/CD and scaling | State machines; Intervals, trees, bitmasks | Money and stock; Metrics, jobs, storage |
| 17 | 81-85 | CI/CD and scaling; Serving open models; LoRA, DPO, distillation; Capstone: your own agent platform | DP with binary search; Greedy with proof; Pattern matching | Mock 4: auctions; Web search; Delivery, online judge; Video calls, cache |
| 18 | 86-90 | Capstone: your own agent platform | Review and mock interview 5; Bits and maths; Range queries | Video calls, cache; ML design framework; Ranking and ads; LLM serving |
| 19 | 91-95 | AI design rounds; Theory and ML basics | String matching; Designing data structures; Company-style rounds | RAG and agent platforms; Trade-off drills; Your own stories |
| 20 | 96-100 | Coding round; Resume and full mock; Repair, then apply | Company-style rounds; Full mock, then repair; Speed tests, final test | Mocks 5 and 6; Repair and full loop |

## Agentic AI Engineer

From how an LLM picks a token to shipping multi-agent systems.

![Agentic AI Engineer roadmap](images/roadmap-agentic-ai.svg)

| Part | Days | Builds on | After it |
|---|---|---|---|
| 1. LLM Engineering From the Inside | 1-12 | nothing, start here | You can explain and code what happens between a prompt and a tool call, and you have built an agent with no framework. |
| 2. Retrieval and Production RAG | 13-28 | LLM APIs, prompts and JSON output | You can build, measure and operate a retrieval system that cites its sources, respects permissions and improves by evidence. |
| 3. LangGraph in Depth | 29-48 | tool calling and the agent loop | You can design, persist, pause, stream, test and safely change stateful agents in LangGraph, and explain what its runtime does underneath. |
| 4. Agent Architecture, Protocols and Multi-Agent | 49-62 | the agent loop, RAG and LangGraph | You can pick the simplest architecture that solves a problem, engineer its context and tools, connect it through MCP, and ship a multi-agent deep-research system. |
| 5. Evaluation, Safety and Reliability | 63-76 | your projects 1 to 4 | You can prove an agent works with sound statistics, trace why it fails, defend it against attacks, and keep it running cheaply when dependencies break. |
| 6. Production Platform, Open Models and Fine-Tuning | 77-90 | agents, evals and safety | You can run agents as a secure multi-tenant service, serve and fine-tune open models with evidence, and ship a capstone platform that survives a design review. |
| 7. Interview Conversion | 91-100 | everything before | You can design AI systems aloud, code core components from memory, defend your projects under pressure, and follow a data-driven application plan. |

**Three full video courses.** They are extra, and not part of the 6 hours a day.

| Use it to | Course | Made in | Length | Helps | Why |
|---|---|---|---|---|---|
| Start | [Transformers and Large Language Models, autumn 2026 (Stanford Online)](https://www.youtube.com/playlist?list=PLakGfbKCei80) | 2026 | 9 lectures, 15.7 hours | From day 1 | How language models work and how they are trained. Lecture 6 is about AI agents, lecture 7 about evaluation. |
| Practise | [Complete Agentic AI Course (Krish Naik)](https://www.youtube.com/watch?v=rV3HJ4LEZ7k) | 2026 | 1 video, 11.2 hours | From day 13 | You build along in code: LangChain, LangGraph, RAG, deep agents, guardrails and evals. Use the chapters to jump to today's topic. |
| Go deeper | [AI Agents, CMU 11-768, autumn 2026 (Graham Neubig)](https://www.youtube.com/playlist?list=PLSN0qpDfUvTM) | 2026 | 22+ lectures | From day 49 | A university course only about agents: tools, context, memory, coding agents, safety and monitoring. Hard for a beginner. |

## DSA with Python

Every data structure and pattern, one problem set a day.

![DSA with Python roadmap](images/roadmap-dsa.svg)

| Part | Days | Builds on | After it |
|---|---|---|---|
| 1. Arrays, Hashing and Prefix Tricks | 1-12 | nothing, start here | You read constraints, predict the required complexity, and solve array problems without nested loops. |
| 2. Windows, Stacks, Binary Search and Linked Lists | 13-30 | two pointers and hash maps | You recognise the seven most common interview patterns from the wording alone. |
| 3. Recursion, Trees, Heaps and Tries | 31-48 | stacks and linked lists | You trust recursion, and can say in one sentence what every tree function returns. |
| 4. Backtracking and Graphs | 49-66 | recursion, trees and heaps | You model messy stories as graphs and pick BFS, DFS, Dijkstra, topological sort or union-find for a reason. |
| 5. Dynamic Programming and Greedy | 67-86 | recursion and backtracking | You derive DP from the brute force every time, instead of hoping to remember the answer. |
| 6. Advanced Tools | 87-93 | binary search, heaps and tries | You can handle bits, number theory, range queries, string matching and data-structure design. |
| 7. Interview Conversion | 94-100 | everything before | You solve two unseen problems in 45 minutes, calmly and out loud. |

**Three full video courses.** They are extra, and not part of the 6 hours a day.

| Use it to | Course | Made in | Length | Helps | Why |
|---|---|---|---|---|---|
| Start | [Data Structures and Algorithms in Python with Visualizations (freeCodeCamp.org)](https://www.youtube.com/watch?v=ybe6EGe_wjo) | 2026 | 1 video, 2.4 hours | From day 1 | Short and easy, with moving pictures and Python code: arrays, linked lists, hash tables, trees, heaps, graphs and recursion. |
| Practise | [Blind 75 Solutions (NeetCode)](https://www.youtube.com/playlist?list=PLot-Xpze53ldVwtstag2TL4HQhAnC8ATf) | 2020 to 2021 | 75 videos, 16.5 hours | Every day | One video for each of 75 well-known interview problems. They are older, but the same problems are still practised. Try each one yourself first. |
| Go deeper | [Introduction to Algorithms, MIT 6.006 (MIT OpenCourseWare)](https://www.youtube.com/playlist?list=PLUl4u3cNGP63EdVPNLG3ToM6LaEUuStEY) | 2020 | 32 videos, 35.3 hours | From day 31 | A real university course. It proves why the algorithms are right, and that does not change with the years. Hard for a beginner. |

## System Design

From a single request to planet-scale systems.

![System Design roadmap](images/roadmap-system-design.svg)

| Part | Days | Builds on | After it |
|---|---|---|---|
| 1. Foundations | 1-14 | nothing, start here | You can trace a request end to end, size a system on paper, choose protocols, caches and limits with reasons, and run a structured 45-minute design interview. |
| 2. Data at Scale | 15-34 | estimation, caching and APIs | You can choose, model, index, replicate and partition a datastore from its access patterns, explain its internals, and design storage systems yourself. |
| 3. Distributed Systems | 35-50 | replication and partitioning | You can reason about consistency, ordering, consensus and messaging under failure, and choose the cheapest guarantee that keeps a product correct. |
| 4. Operating Real Systems | 51-58 | load balancing and replication | You can explain how a design is deployed, observed, secured, kept alive across regions and paid for, and you can write clean object-oriented and thread-safe code in a design round. |
| 5. Case Studies | 59-86 | all the parts above | You can design 26 classic systems from a blank page in 35-45 minutes, and hold your ground on the two deep dives each one is famous for. |
| 6. ML and AI System Design | 87-92 | caching, queues and storage | You can design recommendation, ranking, LLM serving, retrieval and agent platforms, covering data, training, serving, evaluation and cost. |
| 7. Interview Conversion | 93-100 | everything before | You can perform under time pressure: drive an unseen design, defend trade-offs, tell strong behavioural stories, and know your remaining weak spots. |

**Three full video courses.** They are extra, and not part of the 6 hours a day.

| Use it to | Course | Made in | Length | Helps | Why |
|---|---|---|---|---|---|
| Start | [System Design Course: APIs, Databases, Caching, CDNs and Load Balancing (freeCodeCamp.org)](https://www.youtube.com/watch?v=C842vFY5kRo) | 2026 | 1 video, 2 hours | From day 1 | The basics in one calm video: from a single server to databases, scaling, load balancing, API design and security. |
| Practise | [System Design Walkthroughs (Hello Interview)](https://www.youtube.com/playlist?list=PL5q3E8eRUieWtYLmRU3z94-vGRcwKr9tM) | 2023 to 2025 | 17 videos, 16.4 hours | From day 14 | Former Meta engineers design complete systems, such as Uber, WhatsApp and YouTube. Draw your own design first. |
| Go deeper | [System Design for AI Agents: Build a Multi-Agent PR Reviewer (freeCodeCamp.org)](https://www.youtube.com/watch?v=iqRcGCah0Kw) | 2026 | 1 video, 3 hours | From day 87 | The design of a real AI agent system with LangGraph: queues, approvals, checks and costs. Newer interviews ask about this. |
