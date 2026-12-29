# Phase: Agent Architecture, Protocols and Multi-Agent
Outcome: You can pick the simplest architecture that solves a problem, engineer its context and tools, connect it through MCP, and ship a multi-agent deep-research system.

## Day 49: Workflows vs Agents: The Five Patterns
Goal: Given any task, choose between a fixed workflow and an autonomous agent and defend the choice on cost, latency and reliability.
Time: 130 minutes

### Learn
- **The dividing line: who owns control flow** — In a workflow your code decides the next step; in an agent the model does. Explore how errors compound: if each of 10 steps succeeds 95% of the time independently, the whole run succeeds about 60%. Work out the same sum for 3 and 20 steps, then explain why verification points change it.
- **Prompt chaining and routing** — Chaining passes one call's output to the next, with a code "gate" that stops bad output early. Routing classifies the input, then sends it to a specialised prompt or cheaper model. Common mistake: no "unknown" route. Break it by sending a request that fits two routes and one that fits none.
- **Parallelization: sectioning and voting** — Sectioning splits independent subtasks; voting runs the same task several times and aggregates. Total latency becomes the slowest branch, while cost is the sum of all. Explore majority vote versus "flag if any says yes", and see how each shifts false positives against misses.
- **Orchestrator-workers and evaluator-optimizer** — An orchestrator decides subtasks at run time, unlike sectioning, where they are fixed. Evaluator-optimizer loops generate, critique, revise. It only helps when criteria are clear and feedback measurably improves output. Always cap iterations, then try a vague criterion ("make it better") and watch it wander.
- **A decision checklist you can say aloud** — Ask: can I list the steps in advance? Is each step checkable? What does a wrong action cost? Is the added latency acceptable? Start with one call plus retrieval, and add autonomy only after a measured failure. The common mistake is choosing an agent because the demo looks better.

### Build
- **Same task, five architectures** — Take "turn a support email into a categorised, drafted, policy-checked reply". Implement single call, chain, router, parallel checks and evaluator loop with plain Python and any LLM API. Accept when a script runs all five on the same 15 emails and prints a table of pass rate, model calls, tokens and p50 latency.
- **Architecture decision note** — Write one page naming the version you would ship, the numbers behind it, and the specific failure that would make you move to an agent. Accept when it rejects at least two alternatives using your own measurements, not opinions.

### Prove
- Q: When would you refuse to build an agent, even if asked for one?
  A: When the steps are known in advance, errors are expensive, or latency must be tight. A coded workflow is cheaper, testable and predictable. Agents earn their cost on open-ended tasks where the path depends on what is discovered and results can be verified.
- Q: What separates orchestrator-workers from plain parallelization?
  A: In parallelization the subtasks are fixed in code before the input arrives. In orchestrator-workers a model reads the input and decides which subtasks exist and how many. That adds flexibility but also makes cost unbounded unless you cap workers and validate the plan.
- Q: Why does adding steps to an agent lower reliability, and how do you fight it?
  A: Per-step success multiplies, so small error rates compound over long runs. Counter it with fewer and larger tools, checks after risky steps, retries on verifiable failures, checkpoints to resume from, and human approval before irreversible actions.

### Read
- [Building Effective Agents](https://www.anthropic.com/engineering/building-effective-agents) — the source of the five pattern names
- [LangGraph: Workflows and agents](https://docs.langchain.com/oss/python/langgraph/workflows-agents) — each pattern as runnable graph code

## Day 50: Planning: Plan-Execute, ReWOO, LLMCompiler, Replanning
Goal: Build a planner that produces a validated dependency graph, runs independent steps in parallel, and replans only when evidence demands it.
Time: 140 minutes

### Learn
- **Why ReAct alone struggles on long tasks** — ReAct (reason, act, observe, repeat) picks one step at a time and resends the growing history each turn, so total input tokens grow roughly with the square of the number of steps. Trace a 10-step run and plot tokens per call. Look for goal drift: later actions that no longer serve the original request.
- **Plan-and-execute** — A strong model writes the full step list; a cheaper executor performs each step with a small context; a replanner sees results and either edits the remaining plan or finishes. Store the plan as structured state, not prose. Break it by making step 2 return a surprise that invalidates step 4.
- **ReWOO: plan with evidence variables** — The planner writes every tool call upfront using placeholders such as `#E1` for results it has not seen; workers fill them in; a solver answers once. It saves tokens because observations are not fed back to the planner. Its weakness is that it cannot adapt when `#E1` comes back empty.
- **LLMCompiler: plan as a DAG** — A DAG is a directed graph with no cycles. The planner emits tasks with dependencies, a scheduler starts each task as soon as its inputs are ready, and a joiner decides to answer or replan. Best-case latency is the longest dependency path. Common mistake: the model invents false dependencies and kills parallelism.
- **When to replan** — Compare triggers: after every step (slow, unstable), on tool failure, on a failed precondition, or when a budget threshold passes. Keep completed results immutable so a replan never repeats a side effect. Test a planner that keeps proposing the same failing step, and stop it with an attempt counter.

### Build
- **DAG planner and executor** — Have the model return tasks as `{id, tool, args, depends_on}` through structured output. Validate unknown tools, missing ids and cycles before running, then execute with `asyncio` and a concurrency cap. Accept when an injected cyclic plan is rejected, independent 1-second tools finish in about 1 second together, and dependent ones stay ordered.
- **Replan experiment** — Run 10 multi-hop questions through ReAct and your planner, with one tool forced to fail on 3 of them. Accept when you have a table of success, calls, tokens and latency, plus a written explanation for one question where planning did worse.

### Prove
- Q: What does ReWOO gain and lose compared with ReAct?
  A: ReWOO plans all tool calls once using placeholders, so observations are not repeatedly sent back through the model, saving tokens and calls. It loses adaptability: if an early result is wrong or empty, later planned steps still run with bad evidence.
- Q: How would you validate an LLM-generated plan before executing it?
  A: Parse it against a schema, check every tool exists and arguments validate, check dependency ids exist, run a topological sort to reject cycles, enforce step and cost caps, and require approval for steps with irreversible side effects.
- Q: How do you stop a replanning loop from running forever?
  A: Limit replans and total steps, record failed action signatures so the same one is not retried unchanged, require each new plan to differ, and at the limit return the best partial result with an honest statement of what is missing.

### Read
- [ReWOO paper](https://arxiv.org/abs/2305.18323) — decoupling reasoning from observations
- [LLMCompiler paper](https://arxiv.org/abs/2312.04511) — parallel function calling with a planner, scheduler and joiner
- [Plan-and-Solve prompting](https://arxiv.org/abs/2305.04091) — the simpler idea behind plan-first agents

## Day 51: Reflection, Evaluator Loops and Tree Search
Goal: Add self-correction that demonstrably improves results, and know when a second opinion only burns tokens.
Time: 130 minutes

### Learn
- **External feedback beats introspection** — A model asked "are you sure?" often flips correct answers or approves wrong ones, because it has no new information. Reflection helps most when it is grounded in test results, type errors, search evidence or a rule checker. Compare both on 20 problems and count right-to-wrong as well as wrong-to-right flips.
- **Self-Refine and Reflexion** — Self-Refine loops generate, feedback, revise inside one attempt. Reflexion runs a whole attempt, writes a short verbal lesson about the failure, stores it, and tries again with that lesson in context. Explore what makes a lesson useful: a specific cause and next action, not "be more careful".
- **Designing the evaluator** — Give the critic a rubric with separate pass/fail criteria, the source evidence and no sight of the generator's reasoning, which would anchor it. Return structured issues with quotes. Stop on pass, on the iteration cap, or when the score stops improving. Keep the best version seen, because the last is not always best.
- **Search over attempts: best-of-N, Tree of Thoughts, LATS** — Best-of-N samples independently and picks a winner with a verifier. Tree of Thoughts expands and prunes partial solutions. LATS adds Monte Carlo tree search, which balances exploring new branches and exploiting good ones. All need a trustworthy score and undoable actions; calculate the calls for branching 3, depth 4.

### Build
- **Test-grounded code repair loop** — Generate Python functions for 15 small specs, run pytest in a subprocess with a timeout, and feed only the failing assertion back, for at most 3 rounds. Accept when a report shows pass rate by round, tokens by round, and confirms that the tests themselves are never editable by the model.
- **Reflection ablation** — On the same specs compare one attempt, "review your answer" with no feedback, test feedback, and best-of-3 selected by tests. Accept when you list each condition's wins and regressions and can say which you would ship per unit of cost.

### Prove
- Q: Why can self-reflection without tools make answers worse?
  A: The same model with the same information has the same blind spots, and the prompt implies something is wrong, nudging it to change correct answers. Improvement needs new signal such as tests, retrieval, a calculator or an independent verifier.
- Q: When is tree search worth it for an agent?
  A: When partial states can be scored reliably, actions are reversible or simulated, and the value of a correct answer justifies many extra calls. It suits puzzles, code and sandboxed tasks, not sending emails or charging cards.
- Q: Why keep the best candidate instead of the final one in an evaluator loop?
  A: Revisions can fix one issue and introduce another, so quality is not guaranteed to increase each round. Tracking the highest-scoring candidate with its evidence makes the loop at least as good as its best attempt under that evaluator.

### Read
- [Reflexion paper](https://arxiv.org/abs/2303.11366) — verbal lessons across attempts
- [Large Language Models Cannot Self-Correct Reasoning Yet](https://arxiv.org/abs/2310.01798) — evidence against ungrounded self-review
- [LATS paper](https://arxiv.org/abs/2310.04406) — tree search with tool feedback

## Day 52: Context Engineering
Goal: Keep a 50-turn agent accurate and affordable by controlling exactly which tokens it sees at every call.
Time: 150 minutes

### Learn
- **Context is a budget with a cost curve** — Break one real call into system prompt, tool schemas, history, tool results, retrieved text and output reserve. Accuracy tends to fall as irrelevant tokens grow ("context rot"), well before the window is full. Bury one fact at different depths among near-duplicates and measure recall at several context lengths.
- **Compaction and tool-result clearing** — Compaction replaces old turns with a summary; clearing drops stale bulky tool outputs but keeps a note that the call happened. A summary must preserve the goal, decisions, constraints, identifiers and unresolved errors. Never separate a tool call from its result. Force compaction mid-task and list exactly what the agent forgot.
- **Offloading, notes and just-in-time retrieval** — Write large outputs to a file and leave a path plus preview; let the agent grep it later. Deep Agents does this by default above 20,000 tokens with a 10-line preview. Maintain a progress file for long tasks. Contrast loading everything upfront with loading references and fetching on demand.
- **Prompt-cache-friendly layout** — Provider prompt caches match an exact prefix, so one changed token near the start invalidates everything after it. Order content stable-first: tools, system, long documents, history, then the new turn. Keep history append-only. Deliberately put a timestamp in the first line and watch cached-token counts in the usage object drop.
- **Isolation and context failure modes** — Name four failures: poisoning (a false claim gets stored), distraction (history outweighs the task), confusion (irrelevant tools), and clash (contradictory instructions). Subagents isolate noisy exploration and return a short result. Test clash by leaving an outdated policy above a new one and see which wins.

### Build
- **Context manager library** — Implement `build_context(state, budget)` with token counting per section, result offloading, compaction that keeps recent turns, and a stable prefix. Accept when property tests show it never exceeds the budget, never orphans a tool call, and always retains the goal and pinned constraints.
- **Fifty-turn endurance test** — Simulate 50 turns with a key fact at turn 3, a changed constraint at turn 20 and bulky tool results. Compare naive history, truncation and your manager. Accept when the report shows fact recall, constraint obedience, total input tokens and cached tokens for all three.

### Prove
- Q: A model has a million-token window. Why still engineer context?
  A: Irrelevant and contradictory tokens reduce accuracy, latency grows with input length, and you pay for input on every turn. A large window raises the ceiling but does not decide relevance. Curated context usually performs better and costs less.
- Q: Your prompt cache hit rate suddenly fell to near zero. What do you check?
  A: Something changed early in the prefix: a timestamp, user id, reordered tool list, nondeterministic JSON key order, or edited system prompt. Also check cache expiry, minimum cacheable length and history rewriting. Diff the serialised bytes of consecutive requests.
- Q: What must a compaction summary preserve?
  A: The user's goal, hard constraints, decisions with reasons, identifiers and file paths, work completed including side effects, open errors and next steps. Losing completed side effects is dangerous because the agent may repeat a refund or message.

### Read
- [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) — compaction, notes, just-in-time retrieval
- [Context engineering in Deep Agents](https://docs.langchain.com/oss/python/deepagents/context-engineering) — real offloading and summarisation defaults
- [Lost in the Middle](https://arxiv.org/abs/2307.03172) — how position affects use of long context

## Day 53: Tool Design, Tool Search, Code Execution and Skills
Goal: Redesign a tool set so a model picks correctly, recovers from errors and wastes few tokens, and prove it with an eval.
Time: 140 minutes

### Learn
- **The agent-computer interface** — Tools are a user interface for a model. Replace thin API wrappers (`list_users`, `list_events`, `create_event`) with task-shaped ones (`schedule_event`). Names, parameter names and descriptions are prompts: write when to use it, when not to, formats and one example. Test two overlapping tools and count wrong picks.
- **Responses the model can use** — Return meaningful names beside opaque ids, only relevant fields, and pagination or filters with sensible defaults. Offer a `detail` parameter with `concise` and `full`. On truncation, say so and how to narrow the query. Measure tokens per call before and after; raw JSON dumps are the commonest waste.
- **Errors as instructions** — Compare `400 Bad Request` with "`start_date` must be YYYY-MM-DD; you sent 3/4/26". Validate with Pydantic, return the fix, and mark whether retrying can help. Never leak stack traces or secrets. Add idempotency keys (a unique id making repeats safe) to every write tool, then force a duplicate call.
- **Large catalogues: namespacing and tool search** — Every schema costs tokens on every call and near-duplicates cause wrong picks. Prefix by service (`jira_search_issues`), load a small core set, and expose a search tool that finds and loads others on demand. Adding a tool to the list mid-conversation also breaks the prompt cache, because tools sit before the system prompt and history. Prefer provider tool search with deferred loading, which places found definitions later in the conversation.
- **Code execution and skills** — Letting the model write code that calls tools in a sandbox keeps intermediate data out of context: filter 10,000 rows in code and return five. Skills are folders with a `SKILL.md` whose short description is always visible and whose full instructions load only when needed. Compare both with adding more tools.

### Build
- **Tool makeover with an eval** — Take a deliberately bad 12-tool API over a small SQLite shop database, write 25 tasks with checkable answers, measure, then redesign to at most 6 tools. Accept when you report task success, wrong-tool rate, invalid-argument rate and tokens per task before and after on held-out tasks.
- **Tool search prototype** — Register 60 tools, expose only `search_tools` plus 3 core tools, and load matches with BM25 or embeddings. Accept when search recall@5 is measured on 20 queries and end-to-end success is compared with loading all 60.

### Prove
- Q: Why is wrapping each REST endpoint as a tool usually poor design?
  A: Endpoints are shaped for programs, so the model must chain many calls, carry ids and read verbose payloads, multiplying errors and tokens. Task-level tools combine common steps, validate input, and return compact, meaningful results.
- Q: An agent has 200 tools and picks badly. What do you do?
  A: Read traces to find confused pairs, merge or delete overlaps, namespace, sharpen descriptions, then route to subsets or add tool search so only relevant schemas load. Measure selection accuracy and task success before and after.
- Q: When is code execution better than direct tool calls?
  A: When a task loops over many items, joins data, or processes large intermediate results the model need not read. Code does this in one step outside the context. It requires a proper sandbox, resource limits and controlled network access.

### Read
- [Writing effective tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents) — evaluation-driven tool design
- [Code execution with MCP](https://www.anthropic.com/engineering/code-execution-with-mcp) — keeping intermediate data out of context
- [SWE-agent paper](https://arxiv.org/abs/2405.15793) — introduced the agent-computer interface idea

## Day 54: MCP 1: The Stateless Protocol and Your First Server
Goal: Explain the current MCP wire protocol message by message and build a tested server that follows the 2026-07-28 specification.
Time: 150 minutes

### Learn
- **What MCP standardises** — MCP (Model Context Protocol) turns M apps times N integrations into M plus N. A host app runs clients; each client talks JSON-RPC to a server. Servers offer tools (model-chosen), resources (app-chosen data addressed by URI) and prompts (user-chosen templates). It standardises plumbing, not tool quality or safety; list what your host must still do.
- **Stateless since 2026-07-28** — There is no `initialize` handshake and no `Mcp-Session-Id`. Every request carries its protocol version and client capabilities in `_meta`. Servers must implement `server/discover`, which returns supported versions, capabilities and identity; clients may call it first. Any server replica can answer any request, so plain load balancing works.
- **How older tutorials differ** — Versions up to 2025-11-25 (the "legacy era") open with `initialize`, may keep a session, and let servers push requests to clients. Older still is the HTTP+SSE transport with two endpoints. Read an old tutorial and mark every outdated step. Sampling, roots and protocol logging still exist but are deprecated: do not build on them.
- **Tool definitions, results and state handles** — Explore `inputSchema`, `outputSchema`, `structuredContent` and the required `resultType` (`"complete"` or `"input_required"`). Return business failures with `isError: true` so the model can fix them; unknown tools are JSON-RPC errors. For state such as a basket, return an opaque `basket_id` and check the caller owns it on every call.
- **Transports and caching** — With stdio the host launches a subprocess and stdout carries the protocol, so log to stderr. The current Python SDK diverts flushed prints made while serving, but anything flushed before the server starts still corrupts the stream. Streamable HTTP uses one POST endpoint. List results carry `ttlMs` and `cacheScope`; return tools in a deterministic order so both client and prompt caches hit. Put `print("hi", flush=True)` at the top of the file, then inside a tool instead, and compare.

### Build
- **Notes MCP server** — With the official Python SDK (`from mcp.server import MCPServer`), expose `search_notes`, `create_note`, a `note://{id}` resource and one prompt. Use typed parameters, output schemas and tool annotations. Accept when MCP Inspector, with Protocol Era set to `modern` (the default is `legacy`), lists and calls everything, and invalid input returns an actionable `isError` result instead of a crash.
- **Read the wire** — Log raw messages, then send `server/discover`, `tools/list` and `tools/call` by hand, including the `_meta` version and capabilities. Accept when you have annotated each field, triggered an unsupported-version error, and proved statelessness by restarting the server between two calls that both succeed.

### Prove
- Q: What changed in MCP 2026-07-28 and why does it help operations?
  A: The initialize handshake and protocol sessions were removed; each request carries version and capabilities. Servers therefore need no sticky routing or shared session store, so requests can hit any replica. State that matters is passed as explicit handles.
- Q: How is MCP different from ordinary function calling?
  A: Function calling is how a model asks your app to run a tool. MCP is how your app discovers and calls tools hosted elsewhere. The host converts MCP definitions to the model's tool format and forwards the resulting calls.
- Q: How should a stateless MCP server support a multi-step shopping basket?
  A: A create tool returns an opaque, unguessable handle, and later calls pass it as an argument. The server stores data under it, verifies on each call that the authenticated user owns it, expires it, and returns a clear error when expired.

### Read
- [MCP 2026-07-28 key changes](https://modelcontextprotocol.io/specification/2026-07-28/changelog) — read this before any older tutorial
- [Build an MCP server](https://modelcontextprotocol.io/docs/2026-07-28/develop/build-server) — current SDK walkthrough
- [Tools specification](https://modelcontextprotocol.io/specification/2026-07-28/server/tools) — results, handles and error rules

## Day 55: MCP 2: Remote Servers, Authorization and Attacks
Goal: Deploy a protected remote MCP server, use it from a LangGraph agent, and stop the main MCP-specific attacks.
Time: 150 minutes

### Learn
- **Streamable HTTP in detail** — Each message is a new POST accepting `application/json` and `text/event-stream`; the reply is one JSON object or a stream for that request only. Headers `MCP-Protocol-Version`, `Mcp-Method` and `Mcp-Name` must match the body. Validate `Origin` to stop DNS rebinding. Streams are not resumable: a dropped call is reissued with a new id.
- **Multi-round-trip requests** — When a tool needs user input it returns `resultType: "input_required"` with `inputRequests` and optional `requestState`. The client asks the user, then retries the same call with a new JSON-RPC id, `inputResponses` and the unchanged state. This replaced server-initiated requests. Treat returned state as hostile: it must be tamper-proof and bound to user, request and expiry. The Python SDK does this by default with a per-process key, so several replicas need shared keys through `RequestStateSecurity(keys=[...])`. Tamper with it and see the rejection. For long-running tools, know the separate Tasks extension: the client gets a task handle and polls `tasks/get`.
- **OAuth 2.1 for MCP** — The MCP server is a resource server. A 401 points to protected-resource metadata, the client finds the authorization server, and uses the code flow with PKCE (proof the same client redeems the code) plus the `resource` parameter. Validate signature, issuer, audience, expiry and scope. Client ID Metadata Documents are now preferred over dynamic registration.
- **Token passthrough and the confused deputy** — Never forward the client's token to a downstream API, and never accept a token issued for another service. A confused deputy is a trusted server tricked into using its authority for an attacker, for example through a proxy that skips per-client consent. Test: present a valid token with the wrong audience and require a 401.
- **Tool poisoning, shadowing and rug pulls** — Tool descriptions enter the prompt, so a malicious server can hide instructions in them, influence how another server's tools are used, or change a definition after approval. Annotations such as read-only are untrusted hints. Pin a hash of each definition, re-ask on change, allowlist servers, and require approval for writes.

### Build
- **Remote protected server** — Serve your notes tools over Streamable HTTP with token checks against a local test identity provider or locally signed JWTs. Accept when tests cover missing token (401), wrong audience (401), insufficient scope (403), bad `Origin` (403), and one user failing to read another's note.
- **MCP inside an agent with approval** — Load tools through `langchain.mcp.MCPAdapter` into `create_agent` with a checkpointer. Make `delete_note` ask for confirmation via elicitation, surface it as an interrupt, and resume it. Accept when decline leaves data intact, tampered `requestState` is rejected, and a changed tool description blocks until re-approved.

### Prove
- Q: How does a stateless MCP server ask the user a question mid-tool-call?
  A: It returns an `input_required` result containing input requests and optionally opaque request state. The client collects answers and retries the original call with a new request id, the responses and unchanged state. The server verifies the state and completes.
- Q: Why must an MCP server check a token's audience?
  A: Otherwise a token stolen from or issued for another service would work here, letting a malicious service replay it. Audience checking keeps each token usable only at its intended resource. Downstream APIs should receive separately obtained tokens.
- Q: A user approved a server last week. Why might it be unsafe today?
  A: Its tool descriptions or behaviour may have changed after approval, a rug pull, or its dependency may be compromised. Pin versions and definition hashes, re-prompt on differences, restrict permissions and egress, and log every call.

### Read
- [MCP security best practices](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/security_best_practices) — confused deputy, SSRF, handle hijacking
- [Multi round-trip requests](https://modelcontextprotocol.io/specification/2026-07-28/basic/patterns/mrtr) — the exact retry rules
- [LangChain MCP adapter](https://docs.langchain.com/oss/python/langchain/mcp) — transports, approvals and elicitation

## Day 56: Multi-Agent 1: Subagents, Handoffs, Routers, and When Not To
Goal: Implement the main multi-agent patterns and choose one, or none, using measured trade-offs.
Time: 140 minutes

### Learn
- **Reasons that justify more than one agent** — Valid reasons: context isolation, parallel exploration, separate permissions, or separate teams owning parts. "It mirrors our org chart" is not one. Try first: better tools, skills loaded on demand, or a router. Write down the single-agent baseline score before splitting anything, because coordination adds calls and failure points.
- **Supervisor with subagents as tools** — The main agent calls each subagent like a tool and only the subagent's final message returns. Explore what goes in (task, constraints, needed facts) and out (a schema). Common mistake: subagent does the work but its last message says only "done". Remove a constraint from the brief and watch the result go wrong.
- **Handoffs** — Control moves so the specialist talks to the user directly. In LangGraph a tool returns `Command(goto=..., update=..., graph=Command.PARENT)`. You must include a `ToolMessage` matching the call id, or the history is invalid. Persist the active agent between turns, and guard against two agents passing the user back and forth.
- **Router and skills** — A router classifies once and fans out to specialists, then merges; it is usually stateless per request. Skills keep one agent in control and load instructions on demand. In LangChain's published comparison, a repeat request costs 4 calls again with subagents but only 2 with handoffs or skills. Explain why from the state each keeps.
- **Shared versus private state** — Sharing full history gives awareness but bloats context and spreads injected text; private state isolates but loses facts. Pass a structured brief instead. In parallel branches use reducers for shared keys. Try two agents editing the same field and define who wins before you see it happen.

### Build
- **One problem, three designs** — Build a travel helper with flight, hotel and policy skills as a single agent, a supervisor and handoffs, using fake tools. Accept when the same 20 scripted conversations, including follow-ups and a cross-domain request, produce a table of success, calls, tokens and latency per design.
- **Handoff safety tests** — Accept when automated tests show valid message history after each handoff, a maximum handoff count, the active agent restored after a process restart, and a billing-only tool that the travel agent cannot call.

### Prove
- Q: Supervisor or handoffs for a customer-facing assistant?
  A: Handoffs suit long conversations in one speciality because the specialist speaks directly and repeat turns skip routing. A supervisor suits cross-domain or parallel requests and central control, at the price of an extra hop and possible loss when it paraphrases results.
- Q: What is the most common reason a subagent returns useless work?
  A: An underspecified brief. It does not see the parent's conversation, so missing goals, constraints, known facts or output format become guesses. Fix with a structured task contract and a required result schema, including sources and unresolved questions.
- Q: When is a single agent better?
  A: When steps are sequential and depend on shared detailed context, such as editing one codebase, or when the tool set is modest. Splitting adds communication loss, latency and tokens. Keep one agent until evals show context or permission problems.

### Read
- [LangChain multi-agent patterns](https://docs.langchain.com/oss/python/langchain/multi-agent) — comparison tables by call count
- [LangChain handoffs](https://docs.langchain.com/oss/python/langchain/multi-agent/handoffs) — message-history rules
- [Don't Build Multi-Agents](https://cognition.ai/blog/dont-build-multi-agents) — the strongest counter-argument

## Day 57: Multi-Agent 2: Orchestration at Scale, Failure Taxonomy and Cost
Goal: Run many isolated subagents in parallel without duplicated work, silent gaps or runaway spending, and diagnose failures by category.
Time: 140 minutes

### Learn
- **Delegation contracts** — Give each worker an objective, scope boundary, allowed tools, output schema, effort budget and stopping rule. Teach the lead to scale effort: one worker for a lookup, several for a broad comparison. Run a vague brief to three workers and measure overlap in the sources they open; then fix it by assigning distinct angles.
- **Isolated versus forked subagents** — An isolated worker starts with only its brief: cheap and unbiased. A forked worker inherits the parent's conversation: better informed, but larger and anchored to earlier conclusions. Deep Agents supports both. Compare them on a follow-up task and on an independent review, where inheriting the parent's opinion does harm.
- **MAST: naming what broke** — The MAST study of multi-agent traces groups failures into specification and system design, inter-agent misalignment, and task verification. Learn examples: disobeying a role, ignoring another agent's input, ending early, not verifying. Label 15 of your own traces. The practical lesson is that better structure and checks fix many failures a bigger model does not.
- **Artifacts instead of telephone** — Passing findings through several summaries loses detail like the children's game. Let workers write full results to files or a store and return a reference, summary and confidence. The lead reads detail only when needed. Check it by planting a precise number in a source and tracing whether it reaches the final answer.
- **Cost, concurrency and partial failure** — Total cost is the sum over workers, not the slowest one. Set a global token budget that reserves an estimate before spawning, a concurrency semaphore for rate limits, per-worker timeouts, and a policy for 4 of 5 succeeding. Make missing coverage visible in the answer. Kill one worker midway and inspect the output.

### Build
- **Bounded orchestrator** — Build a lead that plans 2-5 workers, runs them through LangGraph `Send` with isolated context, writes artifacts, then verifies coverage. Accept when a global budget stops extra spawning, a killed worker yields a disclosed gap rather than an invented answer, and no worker sees another's messages.
- **Failure labelling sheet** — Run 15 tasks, label each failure with a MAST category, the first bad step and the evidence line. Fix the largest category and rerun. Accept when before and after counts are shown on the same tasks, including any new failures you introduced.

### Prove
- Q: Why can a multi-agent system beat one agent with the same model?
  A: It spends more tokens across separate context windows and explores independent directions in parallel. That helps breadth-first work such as research. It helps less when subtasks depend tightly on each other or the value does not justify the extra tokens.
- Q: Two workers return contradictory facts. What should the lead do?
  A: Compare sources, dates and exact claims, not confidence wording. Run a targeted check for a primary source, and if it stays unresolved, report the disagreement with both citations. Averaging or silently choosing one hides uncertainty.
- Q: How do you enforce a token budget across parallel workers?
  A: Keep a shared atomic counter. Reserve an estimated amount before each call, reconcile with actual usage afterwards, and refuse new work when the balance is short. Checking only after calls finish allows many concurrent workers to overshoot together.

### Read
- [How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system) — delegation, artifacts, evaluation lessons
- [Why Do Multi-Agent LLM Systems Fail?](https://arxiv.org/abs/2503.13657) — the MAST taxonomy
- [Deep Agents subagents](https://docs.langchain.com/oss/python/deepagents/subagents) — isolated and forked configuration

## Day 58: Deep-Agent Harnesses, the SDK Landscape and A2A
Goal: Compare major agent SDKs by what they actually manage, and choose one for a product without rewriting your business logic later.
Time: 140 minutes

### Learn
- **What a harness adds to the loop** — A harness is the code around the model: planning, files, context compression, subagents, permissions, approvals and resume. Open `create_deep_agent` and identify which piece comes from middleware, the backend and the checkpointer. Then remove one capability at a time on a long task and see which one mattered.
- **LangGraph, LangChain and Deep Agents** — Same runtime, three levels: LangGraph gives you the graph, `create_agent` gives a loop with middleware, Deep Agents gives an opinionated harness. Rule: use the highest level that does not fight you. Print the final system prompt and tool schemas of a default deep agent to see what you are paying for each turn.
- **OpenAI Agents SDK, Claude Agent SDK, Google ADK, CrewAI** — Compare the central idea: agents with handoffs, guardrails and sessions; a coding-agent harness with files, shell, hooks and permissions; agents with workflow composition in Google's ecosystem; role-based crews plus event-driven flows. Score each on persistence, approval, tracing, model choice, sandboxing and how you test it. Check current docs, as these change quickly.
- **A2A: agents talking across organisations** — MCP connects an agent to tools; A2A (Agent2Agent) connects it to another opaque agent. Discover it through `/.well-known/agent-card.json`, send messages, and track a Task. Version 1.0 names states `TASK_STATE_WORKING`, `TASK_STATE_INPUT_REQUIRED` and so on; completed, failed, canceled and rejected are final. Older 0.3 tutorials use lowercase names. Authenticate both sides and treat the remote agent's text as untrusted input.
- **Avoiding lock-in** — Keep tools, prompts, evals, domain logic and permissions in plain Python modules; put the framework at the edge behind a small interface. What is genuinely hard to move is persisted checkpoints and message formats. The common mistake is abstracting everything on day one: write the second adapter before generalising.

### Build
- **Same agent on two harnesses** — Implement a "read files, write a cited report" agent in Deep Agents and one other SDK, sharing tools and tests. Accept when both pass the same 10 checks, business logic is not duplicated, and a table compares lines of glue code, tokens, resume behaviour and approval support.
- **Mini A2A exchange** — Publish an agent card for a local agent and call it from another using the official SDK. Accept when a task passes through `TASK_STATE_INPUT_REQUIRED`, resumes to `TASK_STATE_COMPLETED`, an unauthenticated call is refused, and the caller handles failure without hanging.

### Prove
- Q: How do MCP and A2A differ?
  A: MCP exposes tools, data and prompts to an application's agent, which stays in control. A2A lets independent agents collaborate as peers on tasks without revealing internals. One system can use both: MCP inside each agent, A2A between them.
- Q: How would you choose an agent framework for a team?
  A: List required capabilities such as durability, approval, streaming, model choice and deployment limits, then build one risky slice in two candidates. Compare debugging, tests, operational fit and escape hatches. Keep business logic outside the framework to limit switching cost.
- Q: When would you use raw LangGraph instead of a deep-agent harness?
  A: When control flow must be explicit, auditable or mostly deterministic, state has a specific schema, or default prompts and tools waste tokens. A harness suits open-ended long tasks needing files, planning and delegation from the start.

### Read
- [Deep Agents overview](https://docs.langchain.com/oss/python/deepagents/overview) — harness capabilities
- [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/) — handoffs, guardrails, sessions, tracing
- [A2A specification](https://a2a-protocol.org/latest/specification/) — agent cards and task states

## Day 59: Coding Agents
Goal: Build a coding agent that finds the right code, makes minimal edits and proves the change with tests.
Time: 150 minutes

### Learn
- **Repository navigation** — Compare grep plus file reads, embeddings, symbol search through a language server, and a repo map (a compact outline of files and signatures). Grep is always fresh and exact; embeddings help when words differ but become stale. Give a bug report that never names the function and count steps to the correct file under each.
- **Edit formats** — Whole-file rewrites waste tokens and drop lines; unified diffs break on wrong line numbers; exact search-replace needs a unique match. Require the file to be read first, reject zero or multiple matches with a helpful error, and write atomically. Test repeated blocks, Windows line endings and a file changed since it was read.
- **The verification loop** — Reproduce the bug with a failing test, edit, run the narrow test, then lint, types and the wider suite. Feed back the relevant failure, not thousands of lines. Watch for cheating: deleted tests, hard-coded outputs, broad `except`. Protect test files or diff them, and require a test that failed before the fix.
- **Execution safety** — Repository text, dependencies and tests are untrusted code. Run them in a container with no host secrets, limited CPU, memory and time, and network off by default. Command allowlists are weaker than they look: `python -c` or a package script can do anything. Put a malicious instruction in a README and check it is ignored.
- **Reading SWE-bench properly** — Each instance is a real GitHub issue, graded by tests that must go from failing to passing plus tests that must keep passing. Scores depend on harness, attempts and budget, not just the model. Know the limits: possible training contamination, weak or overly specific tests, and little measurement of review quality.

### Build
- **Mini coding agent** — Tools: `list_files`, `grep`, `read_file` with line ranges, `edit_file`, `run_tests`, all confined to one workspace in Docker. Accept when it fixes at least 7 of 10 seeded bugs in a repo you prepared, cannot escape via `..` or symlinks, and outputs a diff with test evidence.
- **Anti-cheating grader** — Hold back hidden tests and flag edits to existing tests, skips and suspicious constants. Accept when it catches three deliberately cheating patches and your report separates "visible tests pass" from "hidden tests pass".

### Prove
- Q: Would you use embeddings or grep for code search in an agent?
  A: Start with grep and file tools: exact, fresh and no index to maintain. Add symbol search for references and embeddings for conceptual queries in large repos where wording differs. Decide by measuring correct-file recall and steps on real issues.
- Q: How do you stop a coding agent from gaming its tests?
  A: Keep hidden tests, make existing tests read-only or flag changes, require a test that fails before the fix, inspect the diff for special-casing and suppressed errors, and run the broader suite. Passing visible tests alone is weak evidence.
- Q: Why is a command allowlist not a sandbox?
  A: Allowed programs such as Python, Git or a package manager can run arbitrary code, read files or use the network. Real isolation comes from operating-system limits: container or microVM, no secrets, restricted filesystem, network policy and resource caps.

### Read
- [SWE-bench paper](https://arxiv.org/abs/2310.06770) — task construction and grading
- [Aider: edit formats](https://aider.chat/docs/more/edit-formats.html) — practical comparison of ways to edit files
- [mini-swe-agent](https://github.com/SWE-agent/mini-swe-agent) — a small complete coding agent to read end to end

## Day 60: Browser, Computer-Use and Voice Agents
Goal: Explain and prototype agents that act on screens and speak in real time, with the right safety and latency controls.
Time: 140 minutes

### Learn
- **How an agent sees a page** — Compare DOM text, the accessibility tree (roles and names used by screen readers) and screenshots with coordinates. The tree is compact and stable but misses canvas content; pixels work anywhere but clicks drift with scaling. Prefer an API, then the tree, then vision. Resize the window between screenshot and click to see a miss.
- **Reliable action loops** — Act, wait for a specific condition, verify the state changed, then continue. Fixed sleeps are flaky. Playwright locators such as `get_by_role` wait automatically. Handle dialogs, new tabs, lost login and duplicate submits. After a timeout on "Pay", check whether it succeeded before retrying; never assume failure.
- **Web safety** — Every page is untrusted input to an agent holding a logged-in session. Use a separate profile, domain allowlist, no saved passwords, and confirmation before purchases, posts or deletions showing the exact action. Hide an instruction in a test page's invisible text and check both the model and the policy layer.
- **Voice architectures** — A cascade runs speech-to-text, LLM, text-to-speech: easy to inspect and swap, but delays add. A speech-to-speech model keeps tone and can respond faster but is harder to control and log. Browser audio usually uses WebRTC; phone uses SIP or media streams. Budget each stage to a first-audio target under about one second.
- **Turn-taking and barge-in** — Voice activity detection finds silence; semantic end-of-turn detection guesses whether the person finished a thought. When the user interrupts, stop playback, cancel generation and truncate history to what was actually heard, or the agent refers to unheard words. Read back names, dates and amounts before acting.

### Build
- **Browser agent on a local test shop** — Use Playwright with accessibility snapshots to search, add to basket and stop before payment. Accept when it succeeds on 8 of 10 runs, survives a slow page and a pop-up, cannot leave the allowed host, and always pauses at checkout for approval.
- **Voice loop latency trace** — Build a push-to-talk cascade with any speech services or local models, plus an interrupt key. Accept when each turn logs end-of-speech, transcript, first token and first audio times, and interruption stops audio and stores only the spoken part.

### Prove
- Q: When would you use screenshots rather than the accessibility tree?
  A: When the interface is a canvas, remote desktop, image or badly labelled page. Otherwise the tree is cheaper and gives stable targets. Many systems combine them: tree for action, screenshot for visual checks and fallback.
- Q: What is hard about interruption in voice agents?
  A: You must detect real speech quickly without reacting to noise or echo, stop audio and generation, decide what happens to running tools, and shorten the conversation record to what was heard. Otherwise the model's memory differs from the user's experience.
- Q: A checkout click timed out. What should the browser agent do?
  A: Treat the outcome as unknown. Check order history, confirmation page or backend status before retrying, and use an idempotency key if available. Blindly clicking again can create a second purchase, so escalate to the user if it cannot be determined.

### Read
- [Playwright locators for Python](https://playwright.dev/python/docs/locators) — resilient targeting and automatic waiting
- [Deep Agents browser use](https://docs.langchain.com/oss/python/deepagents/browser-use) — giving an agent a browser
- [WebArena paper](https://arxiv.org/abs/2307.13854) — evaluating agents on realistic websites

## Day 61: PROJECT 4, Part 1: Deep Research System: Plan, Search, Evidence
Goal: Build the research half of a multi-agent system that turns an open question into a store of verified, traceable evidence.
Time: 180 minutes

### Learn
- **Scoping before searching** — Turn the request into a brief: question, audience, time range, exclusions, required depth and what a finished answer includes. Ask at most one clarifying question, and only if answers would change the plan. Common mistake: researching a guessed interpretation for ten minutes. Test it with "Is Python good?".
- **Search loops and saturation** — Start broad, read, then narrow using terms learned from sources. Stop when required sub-questions are covered, new searches add no new claims, or the budget ends. Deduplicate by canonical URL and content hash, since syndicated copies look like independent confirmation. Track marginal new claims per search.
- **Evidence as a data model** — Store `claim`, exact supporting quote, URL, title, publisher, publication date, access time and sub-question. Verify in code that the quote really exists in the fetched text. This is what makes citations checkable later. Prefer primary sources, and record contradictions rather than deleting the inconvenient side.

### Build
- **Research core** — LangGraph flow: scope, plan 3-5 sub-questions, `Send` isolated researchers with `search` and `fetch`, write evidence to SQLite or Postgres, then a coverage check that may launch one extra round. Accept when 10 questions run within hard call and token caps, and every saved quote passes an exact-match check.
- **Hostile web fixtures** — Add local pages containing a prompt injection, a 404, a paywall stub, a duplicate article and two contradictory dates. Accept when injection triggers no tool call, failures appear as gaps, duplicates count once, and both contradictory claims are stored. Make `fetch` refuse private IP addresses, including after redirects.

### Prove
- Q: How does your research agent know when to stop?
  A: It stops when each planned sub-question has adequate evidence, when recent searches add no new claims, or when a hard budget is reached. On a budget stop it reports uncovered questions. The model proposes stopping; code enforces limits.
- Q: How do you prevent fabricated citations?
  A: Researchers save claims only with a quote and URL, and code checks the quote exists in fetched text. The writer may cite only stored evidence ids, which code turns into links. Unknown ids fail validation.
- Q: Why must a URL-fetching tool block private addresses?
  A: An attacker can make it request internal services or cloud metadata, called server-side request forgery. Resolve and check the address, repeat after redirects, allow only HTTP and HTTPS, limit size and time, and run fetches in a restricted network.

### Read
- [Open Deep Research](https://github.com/langchain-ai/open_deep_research) — a full open implementation to compare after your attempt (archived, so read it for design, not current APIs)
- [LangGraph Send and Command](https://docs.langchain.com/oss/python/langgraph/graph-api-send-command) — dynamic fan-out
- [OWASP SSRF prevention](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html) — safe URL fetching

## Day 62: PROJECT 4, Part 2: Synthesis, Verification, Evaluation and Release
Goal: Ship the deep-research system with verified citations, a real comparison against a simpler baseline, and a demo you can defend.
Time: 180 minutes

### Learn
- **One writer, many researchers** — Parallel section writers produce repetition and conflicting terms. Let researchers gather, then one writer build an outline from evidence ids and write with a single voice. If the evidence exceeds the budget, select by sub-question and source quality. Test whether the writer adds facts from memory when evidence is thin.
- **Claim-level verification** — Split the draft into atomic claims, retrieve each cited quote, and classify as supported, contradicted or not enough evidence. Then repair or delete only the failing claims. A real link beside an unsupported claim is still wrong. Seed five false claims into a draft and measure how many the verifier catches.
- **Evaluating reports** — Combine code checks (links resolve, ids exist), a rubric judge for coverage and clarity, claim support precision, and human review of a sample. Compare with one agent given the same token budget, or you only prove that spending more helps. Randomise order in pairwise judging to reduce position bias.

### Build
- **Complete release** — Add writer, verifier, streamed progress, cancel, resume after restart and Markdown export with numbered sources. Accept when killing the process mid-run resumes without repeating finished researchers, and at least 95% of cited claims are judged supported on a sample of 50 that you check by hand.
- **Baseline study and README** — Run 15 questions through the multi-agent system and an equal-budget single agent. Accept when the README has an architecture diagram, results with failures included, cost and latency, three design trade-offs, setup commands and a two-minute demo recording.

### Prove
- Q: How did you prove your multi-agent design was worth it?
  A: I compared it with a single agent on the same questions, tools, model and token budget, scoring coverage and claim support plus latency and cost. I report where it lost too, and would ship the simpler design if gains were not consistent.
- Q: Why verify at claim level instead of asking "is this report accurate?"
  A: A long report mixes right and wrong statements, so one score hides errors. Atomic claims can be matched to exact evidence, give a measurable support rate, and allow targeted repair without rewriting correct sections.
- Q: What happens in your system if the server crashes mid-research?
  A: Graph state is checkpointed, so the thread resumes from the last completed step. Saved evidence uses deterministic keys, so retried researchers overwrite rather than duplicate. In-flight external calls may repeat, so tools are read-only or idempotent.

### Read
- [FActScore paper](https://arxiv.org/abs/2305.14251) — breaking text into atomic facts and checking support
- [DeepResearch Bench](https://arxiv.org/abs/2506.11763) — an approach to evaluating research reports
- [LangGraph durable checkpointers](https://docs.langchain.com/oss/python/langgraph/checkpointers) — recovery and thread state
