# Phase: LangGraph in Depth
Outcome: You can design, persist, pause, stream, test and safely change stateful agents in LangGraph, and explain what its runtime does underneath.

## Day 29: The LangChain core you need
Goal: Use LangChain's model, message and tool layer confidently, and map every part to the loop you built by hand.
Time: 125
### Learn
- **One model interface** — `init_chat_model("provider:model")` returns the same interface for every provider: `invoke`, `ainvoke`, `stream`, `batch`, `bind_tools` and `with_structured_output`. Runtime config carries tags, metadata and callbacks. Swap two providers without changing other code, then find something that does differ, such as reasoning settings or supported schema features.
- **Messages in detail** — Study `SystemMessage`, `HumanMessage`, `AIMessage` with `tool_calls` and `usage_metadata`, and `ToolMessage` with `tool_call_id`. Print `content` and the provider-neutral `content_blocks` for the same reply. Read `response_metadata["normalized_finish_reason"]` where the integration supplies it. Delete one `ToolMessage` from history and read the provider's error.
- **Tools and hidden runtime values** — `@tool` builds the schema from type hints and docstring. Add `runtime: ToolRuntime` to read state, context, store and the tool-call ID without showing them to the model. Print the tool's schema and confirm that `runtime` is absent. Never let the model supply `user_id`; take it from runtime context.
- **create_agent and what it runs** — `create_agent(model, tools, system_prompt=...)` from `langchain.agents` compiles a LangGraph graph: model node, tool node and a loop. Draw it with `get_graph().draw_mermaid()`. Compare each node with your Day 11 code. Older tutorials use `create_react_agent` from LangGraph; learn to recognise it, but write new code with `create_agent`. Pass `response_format=YourSchema` to get a validated final answer in `result["structured_response"]`.
- **When a framework earns its place** — LangChain gives provider adapters, message types and middleware; LangGraph gives state, persistence, interrupts and streaming. A single prompt needs neither. List what your from-scratch agent lacks: resume, human approval, parallel branches, streaming events. That list, not fashion, is your reason to use LangGraph. Pin versions, because APIs change quickly.
### Build
- **Port your research agent** — Rebuild your Day 23 search agent with `create_agent`, two tools and a runtime context holding `user_id`. Accept when it answers the same ten questions, a test proves that `user_id` never appears in the tool schema, and a half-page note compares lines of code, tokens and behaviour with your own loop.
### Prove
- Q: What is the difference between LangChain and LangGraph?
  A: LangChain provides model, message and tool abstractions plus create_agent and its middleware. LangGraph is the lower-level runtime for stateful graphs, with checkpoints, interrupts, streaming and parallelism. create_agent is itself built on LangGraph, so you can start there and drop down when you need custom control flow.
- Q: How do you give a tool the current user's ID safely?
  A: Pass it at invocation as runtime context and read it inside the tool through ToolRuntime. It is not in the schema, so the model can neither see nor choose it. The service layer must still check permissions using that trusted identity.
- Q: When would you avoid a framework entirely?
  A: For one or two model calls or a simple loop where direct SDK code is clearer. A framework is worth it when I need durable state, human approval, resumable runs or complex branching. Otherwise it adds dependencies, version changes and hidden behaviour.
### Read
- [LangChain agents](https://docs.langchain.com/oss/python/langchain/agents) — the current create_agent guide
- [LangChain messages](https://docs.langchain.com/oss/python/langchain/messages) — content blocks and finish reasons
- [LangChain tools](https://docs.langchain.com/oss/python/langchain/tools) — ToolRuntime section

## Day 30: StateGraph - nodes, edges and super-steps
Goal: Build a graph from nodes, edges, START and END, and predict exactly which nodes run in each step.
Time: 125
### Learn
- **State as a contract** — Define a `TypedDict` listing the data nodes share. A node receives the state and returns only the keys it changes; it must not mutate the input. Write a node that appends to a list in place and returns nothing, observe the confusing result, then return an update instead.
- **Nodes and edges** — `add_node("name", fn)`, `add_edge(START, "name")` and `add_edge("name", END)`. `START` is a virtual entry and `END` a terminal marker; neither runs code. A run finishes when no nodes are active, not only on reaching `END`. Add two outgoing edges from one node and see that both targets run.
- **What compile checks** — `compile()` verifies an entry point and that edges refer to real nodes. It does not warn about a node that nothing reaches, because `Send` may call it at runtime. Create an orphan node and confirm the silence. Compile is also where you attach checkpointer, store, cache and breakpoints.
- **Super-steps** — LangGraph runs in rounds inspired by Google's Pregel: all active nodes run in parallel, then their updates are applied together before the next round. Parallel nodes cannot see each other's writes in the same step. Draw a diamond A to B and C to D, and write down the three steps before running.
- **Choosing node boundaries** — A node is a unit of checkpointing, retry and routing. Split where you need a decision, human pause or separate retry; keep simple parsing inside one. If one node calls a paid API and then a flaky one, a retry repeats both. Redesign that node into two.
### Build
- **Support-ticket triage graph** — Nodes: `classify`, `lookup_customer`, `draft_reply`, `format_output`, using a fake or real model. Accept when it is typed, each node has a unit test as a plain function, a Mermaid diagram is saved from `graph.get_graph().draw_mermaid()`, and your written prediction of super-steps matches `stream(..., stream_mode="updates")`.
### Prove
- Q: What is a super-step in LangGraph?
  A: One round of execution in which all currently active nodes run, in parallel if several, and their updates are then applied together. Sequential nodes use separate super-steps. With a checkpointer, a checkpoint is saved at each super-step boundary.
- Q: How do you decide what should be a separate node?
  A: Make a node where I need a checkpoint, retry boundary, routing decision or human pause, or useful visibility. Keep trivially deterministic work together. I separate expensive or side-effecting operations from unreliable ones, since retrying or resuming restarts the whole node.
- Q: What does compiling a graph do?
  A: It validates the structure, such as the entry point and edge targets, and produces a runnable object with invoke, stream and async versions. Runtime features such as checkpointer, store and cache are attached here. It does not prove every node is reachable.
### Read
- [LangGraph: Graph API overview](https://docs.langchain.com/oss/python/langgraph/graph-api) — read fully, this is the core page
- [Thinking in the Graph API](https://docs.langchain.com/oss/python/langgraph/thinking-in-graph-api) — how to split a process into nodes
- [Visualize your graph](https://docs.langchain.com/oss/python/langgraph/graph-api-visualize) — Mermaid and PNG output

## Day 31: State schemas and reducers
Goal: Design state that merges correctly under loops and parallel branches, and debug it when it does not.
Time: 130
### Learn
- **Reducers** — Each state key has a merge rule. The default replaces the old value; `Annotated[list, operator.add]` appends. Signature: `reducer(left=current, right=update)`. With `operator.add`, returning the full list again duplicates everything. Make that mistake, then return only new items. Keep reducers pure, with no randomness or clocks.
- **add_messages and MessagesState** — `add_messages` appends new messages, replaces one having the same ID, accepts shorthand dictionaries and processes `RemoveMessage`. `operator.add` cannot edit an existing message. `MessagesState` is a ready class with one `messages` key; subclass it to add fields. Send an edited message with the same ID under both reducers and compare.
- **Clearing values with Overwrite** — Returning `[]` to an appending key changes nothing, which breaks error buffers and retry counters. Return `Overwrite([])` from `langgraph.types` to bypass the reducer. Two parallel nodes overwriting the same key in one step raise `InvalidUpdateError`, and an overwrite discards siblings' regular updates. Reproduce both cases.
- **Input, output and private schemas** — `StateGraph(Overall, input_schema=In, output_schema=Out)` limits what callers send and `invoke` returns. Nodes may also share private channels through their own input types. Trap: these schemas do not hide data from streaming; `stream_mode="values"` can expose private keys. Prove it, then stream only safe events to clients.
- **TypedDict, dataclass or Pydantic** — `TypedDict` is light and does no runtime validation; dataclasses give defaults; Pydantic validates inputs but is slower. `create_agent` state must be a `TypedDict`. Channel lifetimes also vary: `UntrackedValue` is never checkpointed, while `EphemeralValue` lasts one step. Pass a wrong type into each kind and see when it fails.
### Build
- **Reducer laboratory** — Write and test three reducers: keep the best N by score, merge dictionaries by key, and deduplicate evidence by source ID. Use them in a graph with two parallel writers. Accept when tests cover empty input, duplicates, both arrival orders giving the same result, and a later node that clears the error list using `Overwrite`.
### Prove
- Q: What is a reducer and what happens without one?
  A: A reducer defines how a node's update merges with a key's current value. Without one, the update replaces the value. If two parallel nodes write the same key in one step without a reducer, LangGraph raises an invalid-update error because it cannot choose a winner.
- Q: Why use add_messages rather than operator.add?
  A: add_messages understands message IDs, so it can append, replace or remove specific messages, and it converts dictionary shorthand into message objects. operator.add only concatenates, so human edits, deletions and retried messages become duplicates.
- Q: Do output schemas protect private state?
  A: Only for the value returned by invoke. Streaming full state can still emit private channels, and checkpoints store them. For secrets, keep them out of state entirely, use runtime context, and choose carefully which stream events are sent to clients.
### Read
- [Define and update state](https://docs.langchain.com/oss/python/langgraph/graph-api-state) — reducers, Overwrite and schemas
- [Graph API: reducers](https://docs.langchain.com/oss/python/langgraph/graph-api) — the left and right arguments

## Day 32: Routing, loops and Command
Goal: Control graph flow with conditional edges, bounded loops and Command, without running paths by accident.
Time: 125
### Learn
- **Conditional edges** — `add_conditional_edges("node", route, {"yes": "a", "no": "b"})` calls `route(state)` after the node. It may return one name, a list of names for parallel work, `Send` objects or `END`. Keep routing functions pure: decide from state, do not call a model there. Return an unmapped value and read the error.
- **Loops that end** — Route back to an earlier node with a condition based on state, such as `attempts < 3` or `verdict == "pass"`. Always store why the loop stopped. Build writer, critic and reviser nodes, then force a critic that never approves and make sure that the graph ends with a clear partial status.
- **Recursion limit** — Pass `{"recursion_limit": 25}` as a top-level config key; it counts super-steps, not loop turns, and raises `GraphRecursionError`. Recent versions default to about 10,000, so many older tutorials claiming 25 are out of date. Never rely on the default. Use the `RemainingSteps` managed value to exit gracefully before the limit.
- **Command for update plus route** — A node can return `Command(update={...}, goto="next")` when the decision comes from work it just did. Annotate the return as `Command[Literal["a", "b"]]` so the graph draws correctly. Prefer conditional edges for pure routing. If the same information is computed in the node and again in a router, use Command.
- **The mixed-edge trap** — `Command(goto="b")` adds a route; it does not cancel a static edge from the same node, so both destinations run. Build a node with `add_edge("a", "c")` and `goto="b"` and watch both execute. Rule: each node uses either static edges or dynamic routing, never both.
### Build
- **Draft-review loop** — A graph that writes an answer, grades it against three rules, and revises up to three times. Build it once with conditional edges and once with `Command`. Accept when tests cover pass first time, pass after revision, never pass (ends as `needs_human`) and a low recursion limit that exits gracefully instead of raising.
### Prove
- Q: When do you use Command instead of a conditional edge?
  A: When one node must both update state and choose the next node based on that same work, or when handing off to a parent graph. For pure routing on existing state, conditional edges are clearer. I never combine Command with a static edge on one node.
- Q: What does recursion_limit measure, and how should you set it?
  A: It limits super-steps in one run, so parallel nodes count as one step and a two-node loop uses two per turn. I set it explicitly from the expected path plus margin, and also keep a business limit in state for a clean ending.
- Q: Two branches of your graph ran when only one should have. Why?
  A: Most likely the node has a static edge and also returns Command with goto, so both routes fire. Other causes are two outgoing edges or a router returning a list. I would check the drawn graph and stream updates to see the scheduled nodes.
### Read
- [Build sequences, branches, and loops](https://docs.langchain.com/oss/python/langgraph/graph-api-control-flow) — recursion limit and RemainingSteps
- [Use Send and Command](https://docs.langchain.com/oss/python/langgraph/graph-api-send-command) — the Command half today

## Day 33: Tool nodes and a hand-built ReAct graph
Goal: Rebuild a tool-calling agent as an explicit graph and control how each tool runs, fails and updates state.
Time: 135
### Learn
- **ToolNode mechanics** — `ToolNode(tools)` from `langgraph.prebuilt` reads the last `AIMessage`, runs all its tool calls in parallel and returns one `ToolMessage` for each ID. `tools_condition` routes to `"tools"` or to the end. Write your own 25-line version first, then compare its handling of an unknown tool name.
- **Tool errors** — By default, `ToolNode` turns invalid arguments into an error message for the model, but exceptions raised inside your tool still propagate. Set `handle_tool_errors` to a function, a message or chosen exception types. Do not hide everything: a programming bug should fail loudly. Test a bad argument, a timeout and a `KeyError`.
- **ToolRuntime in graphs** — Read `runtime.state`, `runtime.context`, `runtime.store` and `runtime.tool_call_id` inside a tool, and emit progress through its stream writer. This replaces older `InjectedState` and `InjectedToolCallId` examples. The names `config` and `runtime` are reserved, so do not use them for your own arguments. Unit-test the tool's underlying service separately.
- **Tools that change state** — Return `Command(update={"customer": data, "messages": [ToolMessage(..., tool_call_id=runtime.tool_call_id)]})`. Leaving out the matching `ToolMessage` breaks the next model call. Reproduce this error. Use it when later nodes need structured data, instead of making them parse text from the conversation.
- **Why expand the graph yourself** — An explicit graph lets you insert steps between model and tools: policy checks, approval, budget control or sending risky tools to a separate node. Split read tools and write tools into two nodes and apply different retry rules. If you only need logging or limits, `create_agent` middleware (Day 44) is simpler.
### Build
- **ReAct from primitives** — Graph with `model`, `policy`, `read_tools` and `write_tools` nodes over `MessagesState` plus a `customer` field. Accept when it handles parallel reads, sends an order refund through the policy node, rejects forbidden calls with a `ToolMessage`, stops at a step budget, and passes the same tests as `create_agent` on five shared tasks.
### Prove
- Q: What does ToolNode do that a simple for loop does not?
  A: It runs calls in parallel, matches each result to its call ID, injects runtime values hidden from the model, converts configured errors into tool messages and propagates Command updates to graph state. A simple loop can do this, but you must implement each part correctly.
- Q: How can a tool update graph state?
  A: It returns a Command whose update contains the state keys plus a ToolMessage with the current tool-call ID. ToolNode passes that into the graph, where reducers apply. Without the ToolMessage, the history has an unanswered tool call and providers reject it.
- Q: Which tool errors should the model see?
  A: Errors it can act on, such as invalid arguments, missing records or a business rule, written briefly. Transient network errors should be retried in code first. Programming errors and permission breaches should be logged, with internals hidden from the model.
### Read
- [LangChain tools](https://docs.langchain.com/oss/python/langchain/tools) — access context and return Command
- [Workflows and agents](https://docs.langchain.com/oss/python/langgraph/workflows-agents) — the agent section builds this loop
- [ToolNode source code](https://github.com/langchain-ai/langgraph/blob/main/libs/prebuilt/langgraph/prebuilt/tool_node.py) — read its error handling

## Day 34: Checkpointers and threads
Goal: Make any graph survive a restart and inspect exactly what it saved.
Time: 130
### Learn
- **Threads and checkpoints** — Compile with a checkpointer and pass `{"configurable": {"thread_id": "t1"}}`. A checkpoint is saved at each super-step boundary. Reusing the ID continues that state; a new ID starts empty. Run the same input twice on one thread and watch a reducer list double: this is correct behaviour that surprises most people.
- **Three ways to call a thread** — `invoke(input, config)` applies new input and starts from the entry. `invoke(None, config)` continues unfinished work after a failure. `invoke(Command(resume=value), config)` answers an interrupt. Try each on a crashed thread. Mistake: sending new input to "resume", which begins another turn on top of the broken one.
- **StateSnapshot** — `graph.get_state(config)` returns `values`, `next` (nodes due to run), `config` with checkpoint ID, `metadata` with source and step, `tasks` and `parent_config`. An empty `next` means finished. A sequential two-node graph creates four checkpoints; list them with `get_state_history` and explain each one.
- **Choosing a saver** — `InMemorySaver` for tests, `SqliteSaver` for local use, `PostgresSaver` or `AsyncPostgresSaver` for production, with `setup()` run once to create tables. The Postgres `from_conn_string` is a context manager, so keep it open for the application's lifetime. Closing it before invoking is a frequent error; reproduce it.
- **Pending writes, size and privacy** — If one parallel node fails, successful siblings' writes are kept and not rerun on resume. Checkpoints grow because each step stores state: put large files in object storage and save a reference. State must be serialisable, so no database clients inside. `EncryptedSerializer` can protect stored data; also plan deletion with `delete_thread`.
### Build
- **Crash-proof graph** — Three nodes, where the third calls `os._exit(1)` once. Run with `durability="sync"`, so each checkpoint is saved before the next node starts (Day 37 explains the modes). Use SQLite, then Postgres in Docker. Accept when restarting and invoking with `None` continues without repeating nodes one and two (proved by an external call counter), and a script lists each thread with its status, step count and next node.
### Prove
- Q: How does a LangGraph agent remember a conversation?
  A: A checkpointer saves state for each thread ID at super-step boundaries. When the same thread ID is used, saved state is loaded and new input is merged through reducers. That is short-term, per-thread memory; facts shared across threads need a store.
- Q: How do you resume a graph after a crash?
  A: Use a durable checkpointer and call invoke with None and the same thread ID, which continues unfinished nodes. The interrupted node restarts from its beginning, so side effects need idempotency. Completed parallel siblings are preserved as pending writes and are not repeated.
- Q: What should you not store in graph state?
  A: Database connections, clients, secrets and large binary files. They may not serialise, they enlarge every checkpoint, or they leak sensitive data. Keep references in state, pass clients and identity through runtime context, and store big artefacts in object storage.
### Read
- [Checkpointers](https://docs.langchain.com/oss/python/langgraph/checkpointers) — threads, snapshots, savers and serialisation
- [Persistence overview](https://docs.langchain.com/oss/python/langgraph/persistence) — checkpointer versus store
- [Memory: Postgres examples](https://docs.langchain.com/oss/python/langgraph/add-memory) — correct connection lifetime

## Day 35: Time travel - replay and fork
Goal: Rewind a run to any saved step, change what happened and compare the two futures.
Time: 120
### Learn
- **Finding the right checkpoint** — `graph.get_state_history(config)` returns newest first. Select by meaning, not position: `next(s for s in history if s.next == ("draft",))`. Metadata `source` shows input, loop, update or fork. Print a table of step, next and checkpoint ID for a looping graph where the same node appears several times.
- **Replay** — `graph.invoke(None, old_snapshot.config)` skips nodes before that checkpoint and runs later ones again. It is not a recording: model and API calls happen again and may differ, and interrupts pause again. Count real calls to prove it. Danger: replaying past an email or payment node sends it again.
- **Fork with update_state** — `fork = graph.update_state(old.config, {"topic": "new"})`, then `invoke(None, fork)`. This adds a new checkpoint and leaves the old history intact; it is not an undo. Reducers still apply, so updating a message list appends unless you reuse an ID or `Overwrite`. Try this mistake on purpose.
- **as_node** — The update is treated as if a node produced it, which decides what runs next. Normally it is inferred, but give `as_node="classify"` for fresh threads, after parallel branches (where ambiguity raises `InvalidUpdateError`) or to skip a step. Set the wrong node and observe the unexpected continuation.
- **Uses beyond debugging** — Edit and resend in a chat interface is a fork. For evaluation, start many variants from one saved state to test only the last step cheaply. By default, a subgraph counts as one parent step, so you cannot rewind inside unless it is compiled with `checkpointer=True`.
### Build
- **Debug-by-fork tool** — A command-line tool with `history <thread>`, `replay <checkpoint>` and `fork <checkpoint> --set key=value`. Accept when you take a wrong answer, find the step that caused it, fork with a corrected value, show both results side by side, and a dry-run flag stops side-effecting tools during replay.
### Prove
- Q: What is the difference between replay and fork in LangGraph?
  A: Replay continues from an old checkpoint with its original state. Fork first writes a new checkpoint with changed state, then continues from it. Both re-execute later nodes and leave earlier history unchanged. Neither undoes external side effects already performed.
- Q: Why can time travel be dangerous in production?
  A: Nodes after the checkpoint truly run again, including model calls, emails and payments. I would use idempotency keys, a dry-run context that disables write tools, and restricted access. Results may also differ because models and external data change.
- Q: How would you implement "edit my earlier message" in a chat agent?
  A: Find the checkpoint before that message, then run from its config with the edited input, creating a new branch while keeping the old. Record the latest checkpoint of each branch for the interface. Make sure that repeated side effects are protected.
### Read
- [Use time travel](https://docs.langchain.com/oss/python/langgraph/use-time-travel) — replay, fork, as_node and subgraphs
- [Checkpointers: get and update state](https://docs.langchain.com/oss/python/langgraph/checkpointers) — snapshot fields

## Day 36: Human in the loop
Goal: Pause an agent for approval, edit or input, and resume it days later without repeating side effects.
Time: 135
### Learn
- **interrupt and resume** — `answer = interrupt({"action": "refund", "amount": 900})` saves state and stops; `invoke(Command(resume=...), config)` with the same thread ID makes that value the return of `interrupt`. It needs a checkpointer, and the payload must be JSON-serialisable. With `version="v2"`, read `result.interrupts`; the default API uses `result["__interrupt__"]`.
- **The node restarts from the top** — On resume, all code before `interrupt` runs again. Put an email send above it and watch two emails go out. Fixes: place side effects after the interrupt, in a separate later node, or make them idempotent. This is the most common production bug and a favourite interview question.
- **Rules that prevent strange bugs** — Do not wrap `interrupt` in a bare `try/except`, since it works by raising a special exception. Keep several interrupts in one node in the same order each time, because resume values match by position. Do not loop with `while True`; return an error into state and route back to ask again.
- **Approve, edit, reject** — Use a typed decision, not free text. On edit, validate and re-check policy, because a human can type a wrong amount. On reject, send the reason to the model. Passing `response_schema` (recent versions) validates resume values with a Pydantic model. Handle the case where data changed while waiting.
- **Several pauses and real operations** — Parallel nodes may interrupt together; resume with a map of `{interrupt_id: answer}`. For real systems, store who approved, when and exactly what they saw, add expiry, and check the approver's permission on the server. Send two approvals at once and make sure that only one execution happens.
### Build
- **Approval workflow** — An agent drafts a refund, pauses with evidence, and accepts approve, edit or reject through a small API. Use Postgres persistence. Accept when it resumes after a full process restart, edited values are revalidated, a duplicate approval executes nothing twice, expired requests are refused, and the audit row shows approver, decision and final arguments.
### Prove
- Q: What happens to a node when a graph resumes from an interrupt?
  A: The node runs again from its beginning. This time interrupt returns the supplied value instead of pausing. Code above it is repeated, so side effects belong after the interrupt or in another node, and must be idempotent in any case.
- Q: Why must you not wrap interrupt in a broad try/except?
  A: interrupt pauses by raising a special exception that the runtime must receive. A broad except swallows it, so the graph never pauses and may continue without approval. Catch only specific exceptions around the specific risky call, outside the interrupt.
- Q: How would you design approvals for a refund agent?
  A: Set thresholds in code, not prompts. Pause with proposed arguments and evidence, and authorise the approver on the server. Revalidate order status and amount at execution, use an idempotency key, and store an audit record. Add expiry and a clear rejection path.
### Read
- [Interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts) — read all rules of interrupts twice
- [Human-in-the-loop middleware](https://docs.langchain.com/oss/python/langchain/human-in-the-loop) — the prebuilt version for create_agent

## Day 37: Durable execution and fault tolerance
Goal: Make a graph recover from slow, failing and crashing steps without double-charging anyone.
Time: 140
### Learn
- **Durability modes** — Pass `durability="exit"`, `"async"` or `"sync"` to a run. Exit saves only when the run ends or pauses; async writes while the next step runs, so a crash can lose the latest checkpoint; sync writes before continuing. Measure latency for all three on ten quick nodes, then kill the process mid-run.
- **Retry policies** — `add_node(..., retry_policy=RetryPolicy(max_attempts=3, retry_on=...))`. The default backoff starts at 0.5 seconds and doubles, with jitter. By default, common programming errors such as `ValueError` and `TypeError` are not retried, nor are `RuntimeError` or most `OSError` types, including the built-in `TimeoutError`; `ConnectionError` is retried. Check that yours are covered. Read `runtime.execution_info.node_attempt` to use a fallback on later attempts.
- **Timeouts and error handlers** — From LangGraph 1.2, `timeout=TimeoutPolicy(run_timeout=120, idle_timeout=30)` works on async nodes only; sync nodes are rejected at compile. After retries, `error_handler=fn` receives a `NodeError` and can return `Command` to compensate. The order is timeout, retry, then handler. Interrupts bypass both retry and handler.
- **Idempotency keys** — Retries give at-least-once execution, never exactly once. Derive the key from saved state, such as `f"refund:{order_id}"`. A random key generated inside the same node is lost in a crash, so the next attempt charges again. If the reply is lost, treat the outcome as unknown and ask the provider.
- **Tasks, caching and graceful stop** — Wrap an expensive call in `@task` inside a node so its result is restored on resume. `CachePolicy(ttl=...)` with a compile-time cache reuses results for equal inputs, so never cache per-user data without user ID in the key. `RunControl.request_drain()` stops at the next step for deployments.
### Build
- **Failure drill** — A payment graph against a fake provider that can time out, return 500, commit and then drop the reply, or crash the process. Accept when 100 runs with random faults produce exactly one charge per order, every run finishes as charged, compensated or needs-review, and logs show the attempts.
### Prove
- Q: Does a LangGraph checkpointer give you exactly-once execution?
  A: No. Checkpoints happen at step boundaries, so a node that fails or crashes after an external effect runs again. You get at-least-once node execution. Exactly-once effects need idempotency keys, unique constraints or reconciliation with the external system.
- Q: Compare the durability modes.
  A: Exit writes only at the end or a pause, so it is fastest, but a crash loses progress. Async writes while the next step proceeds, with a small loss window. Sync waits for the write before continuing, which is slowest and safest for payments.
- Q: Where should an idempotency key come from?
  A: From information that was durable before the side effect, such as an order ID and action type, or a key created in an earlier checkpointed node. If created in the same node, a crash loses it and the retry generates a different key.
### Read
- [Fault tolerance](https://docs.langchain.com/oss/python/langgraph/fault-tolerance) — retries, timeouts, handlers and shutdown
- [Configure nodes](https://docs.langchain.com/oss/python/langgraph/graph-api-nodes) — caching and node defaults
- [Stripe: designing robust APIs with idempotency](https://stripe.com/blog/idempotency) — the pattern at its source

## Day 38: Streaming to the browser
Goal: Stream tokens, progress and approvals from a graph to a web page, and survive a disconnected client.
Time: 135
### Learn
- **Stream modes** — `updates` gives each node's changes, `values` the full state, `messages` model tokens with metadata, `custom` your own events; `checkpoints`, `tasks` and `debug` serve inspection. Run one graph in each mode and compare size. `values` grows with state and can expose private keys, so do not forward it blindly.
- **The v2 format** — Pass `version="v2"` for uniform chunks: `{"type", "ns", "data"}`. In the default v1 format the shape changes with one mode, several modes or subgraphs, which causes fragile parsing. `ns` shows which subgraph produced an event. Write one function that converts v2 chunks into your own small public event type.
- **Filtering tokens** — In `messages` mode, data is `(chunk, metadata)`. Filter on `metadata["langgraph_node"]` or tags so users do not see your router's or judge's tokens. Tag internal models `nostream` to exclude them. Build a graph with a grader and prove that its text never reaches the client.
- **Custom progress events** — `writer = get_stream_writer()` or `runtime.stream_writer` sends messages such as "Searching 3 sources". Useful progress names the action and count, not a fake percentage. If a node is retried, events may repeat, so give them IDs. Stream structured events, and let the interface decide the wording.
- **FastAPI, SSE and disconnection** — Return a `StreamingResponse` with `text/event-stream`, lines of `data: {...}` and a blank line. Handle proxy buffering, heartbeats and a final event. If the browser closes, decide: cancel, or run in the background and let it rejoin. Close the tab mid-run and check whether tokens are still being spent.
### Build
- **Live agent page** — FastAPI plus a plain HTML page showing tokens, tool cards, progress, and approve or reject buttons from Day 36. Accept when internal tokens are hidden, two users never see each other's events, refreshing reloads saved state for the thread, a server error displays clearly, and a disconnect follows your documented rule.
### Prove
- Q: Which LangGraph stream modes would you use for a chat interface?
  A: messages for tokens, custom for progress, and updates or values for step changes and interrupts. I convert them into a small public event format, filter internal nodes, and never forward full state directly because it may be large or contain private data.
- Q: SSE or WebSocket for streaming agent output?
  A: SSE fits one-way server-to-browser output, uses ordinary HTTP and is simple to operate; user actions go through normal POST requests. WebSocket suits continuous two-way traffic such as voice. Either needs heartbeats, authentication and a plan for reconnection.
- Q: The user closes the tab during a long run. What should happen?
  A: It is a product decision. For quick chats, cancel to save cost. For long tasks, run in a background worker, save progress and let the client rejoin by run ID. Side effects must follow the same rule, so partial work is recorded.
### Read
- [LangGraph streaming](https://docs.langchain.com/oss/python/langgraph/streaming) — modes and v2 format
- [Join and rejoin streams](https://docs.langchain.com/oss/python/langchain/frontend/join-rejoin) — reconnect design
- [MDN: using server-sent events](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events) — the wire format

## Day 39: Parallelism and map-reduce
Goal: Fan work out to a number of workers decided at runtime and join results correctly, even when some fail.
Time: 130
### Learn
- **Static fan-out and fan-in** — Two edges leaving a node run both targets in the same super-step. Shared keys need a reducer; without one you get `InvalidUpdateError`. Update order is not guaranteed, so store an index with each result and sort later. Remove the reducer and read the full error message once.
- **Send for map-reduce** — A router returns `[Send("worker", {"item": x}) for x in items]`. Each worker receives only that payload, not the full state, so pass everything it needs. Forgetting shared context is the usual bug. Workers write to a reducer key and a later node combines. Handle an empty list, which schedules no workers.
- **Joining uneven branches** — With separate edges, a join node may run several times when branches differ in length. `add_edge(["b2", "c"], "d")` waits for all listed nodes but never runs if one is skipped. `add_node("d", d, defer=True)` waits until no work is pending. Build all three and count the runs.
- **Failure in parallel steps** — A super-step is transactional: if any branch raises an unhandled error, none of its updates are applied, though a checkpointer keeps successful siblings for resume. Better, let workers catch expected errors and return `{"status": "error"}`. Decide in the join node whether 8 of 10 results are enough.
- **Limits** — Set `max_concurrency` as a top-level config key, not under `configurable`. It limits this run, not other users' runs, so a shared rate limiter is still needed. Compare time and cost for 20 items at concurrency 1, 5 and 20. Parallelism reduces latency, not tokens.
### Build
- **Parallel document analyst** — Split a long report into sections, use `Send` to analyse each, then reduce to a cited summary. Accept when output order is stable, an empty input is handled, one failing section is reported without losing others, concurrency never exceeds your limit, and a chart shows wall time at three concurrency settings.
### Prove
- Q: What does Send do that normal edges cannot?
  A: It creates runtime-defined work: the same node runs once per item, each with its own input. Normal edges are fixed when the graph is built and pass shared state. Send suits map-reduce and orchestrator-worker designs, with reducers merging outputs.
- Q: What happens if one parallel branch throws an exception?
  A: The super-step fails and none of its updates are applied to state. With a checkpointer, completed siblings' writes are saved as pending, so resume only reruns the failed branch. For expected failures, I return an error record and let the join decide.
- Q: Your join node runs twice. Why, and how do you fix it?
  A: The incoming branches have different lengths, so separate edges trigger it in different super-steps. Use defer=True to wait for all pending work, or a list-form edge if every branch always runs. Avoid the list form when a branch may be skipped.
### Read
- [Use Send for map-reduce](https://docs.langchain.com/oss/python/langgraph/graph-api-send-command) — the full example
- [Branches and deferred nodes](https://docs.langchain.com/oss/python/langgraph/graph-api-control-flow) — the three join forms

## Day 40: Subgraphs
Goal: Compose graphs with clear boundaries, and choose what each subgraph remembers between calls.
Time: 125
### Learn
- **Shared versus different state** — If parent and child share keys, pass the compiled child to `add_node`. If not, call `child.invoke()` inside a wrapper node that maps inputs and outputs. The wrapper gives isolation: a sub-agent's 40 messages stay inside and only its summary returns. Build both and compare parent message counts.
- **Persistence scope** — `compile()` with the default `checkpointer=None` starts fresh for each call but inherits the parent's checkpointer for interrupts. `checkpointer=True` keeps state across calls on the thread. `False` disables checkpoints, so no interrupts. Call one child twice in each mode and record what it remembers. The parent itself needs a checkpointer.
- **Command.PARENT** — A child node can leave with `Command(goto="billing", update={...}, graph=Command.PARENT)`. If both graphs share the updated key, the parent needs a reducer for it. This is how handoffs between agents work. Remove the graph argument and see what happens when `billing` does not exist inside the child.
- **Parallel calls and namespaces** — Each subgraph's checkpoints live under a namespace. Per-thread memory (`checkpointer=True`) can conflict when the same subgraph is called several times in parallel, so prefer the default for sub-agents used as tools. Trigger the conflict and inspect the saved state, because histories can mix without a clear error. Inspect with `get_state(config, subgraphs=True)`.
- **Interrupts and streaming through layers** — An interrupt inside a child pauses the whole parent; on resume, the parent node that called it restarts too, so code before `child.invoke()` runs again. Stream with `subgraphs=True` and use `ns` to label events. Put a counter in the wrapper and show that it increments twice.
### Build
- **Research subgraph inside a writer graph** — The child has its own message history, searches and returns `{summary, sources}`; the parent plans, calls it for two topics and writes. Accept when child messages never enter parent state, an interrupt inside the child resumes correctly, and a test documents memory behaviour for all three checkpointer settings.
### Prove
- Q: How do you share or isolate state between a parent graph and a subgraph?
  A: With common keys, add the compiled subgraph as a node and it reads and writes those channels. For isolation, invoke it inside a wrapper that maps state both ways. I prefer isolation for sub-agents, so internal messages do not fill the parent context.
- Q: What does checkpointer=True on a subgraph do?
  A: It gives that subgraph its own persistent state per thread, so later calls continue from earlier ones and time travel inside it is possible. The default starts fresh each call while still supporting interrupts. It is unsafe for parallel calls to the same instance.
- Q: What is Command.PARENT for?
  A: It lets a node in a subgraph update and route in the parent graph, which is the base of agent handoffs. Shared keys being updated need a reducer in the parent, and handoffs must leave message history valid with matching tool results.
### Read
- [Use subgraphs](https://docs.langchain.com/oss/python/langgraph/use-subgraphs) — communication and persistence tables
- [Navigate to a parent graph](https://docs.langchain.com/oss/python/langgraph/graph-api-send-command) — the Command.PARENT example

## Day 41: Short-term memory
Goal: Keep long conversations within a token budget without breaking message rules or losing key facts.
Time: 125
### Learn
- **Saved state versus model input** — A checkpointer can store the full history while each call sees only part of it. Keep these ideas separate: state is the record, context is what you send. Print the tokens sent per turn over 40 turns, with and without management, and calculate cost.
- **Trimming** — `trim_messages(messages, strategy="last", max_tokens=..., token_counter=count_tokens_approximately, start_on="human", end_on=("human", "tool"))`. Never cut between an `AIMessage` with tool calls and its `ToolMessage`. Force that cut and read the provider error. Trimming the input does not delete anything from state.
- **Deleting** — Return `RemoveMessage(id=m.id)` with a key using `add_messages`, or `RemoveMessage(id=REMOVE_ALL_MESSAGES)` to clear. Deleted messages still exist in earlier checkpoints, so this is not privacy deletion; for that, call the checkpointer's `delete_thread`. Verify by reading history after deleting a message with a phone number.
- **Summarising** — Past a token threshold, compress older turns into a `summary` field, keep recent turns exact, and extend the previous summary. Summaries lose details and can add errors that compound. Store decisions, constraints, open tasks and exact identifiers in structured fields. Plant an order number in turn 2 and ask for it in turn 40.
- **Clearing old tool results** — Large tool outputs often dominate context. Replace old ones with a short note and an ID that can be fetched again, keeping the message pair intact. Note the interaction with prompt caching: changing early messages invalidates the cached prefix, so compact in occasional batches, not each turn.
### Build
- **Conversation memory manager** — A node applying, in order: clear old tool results, then summarise, then trim, only when over budget. Accept when a scripted 60-turn chat stays below 6,000 input tokens, no provider error occurs, 9 of 10 planted facts are recalled, and a table compares cost and recall for trim-only, summary-only and combined.
### Prove
- Q: What strategies manage a conversation that outgrows the context window?
  A: Trim old turns, summarise them, clear bulky tool results, or move facts to structured or external memory and retrieve them. I keep recent turns exact, protect tool-call pairs and key facts, and measure recall of planted information as well as token cost.
- Q: Why can deleting messages break an agent?
  A: Providers require valid sequences: a tool call must be followed by matching results, and some expect history to begin with a user message. Deleting half of a pair causes an error. I trim at safe turn boundaries and validate the final list.
- Q: Does RemoveMessage satisfy a user's data deletion request?
  A: No. It removes the message from current state, but older checkpoints still contain it. Delete the thread's checkpoints, plus copies in long-term stores, traces, logs and backups according to policy, and test that the data is truly gone.
### Read
- [LangGraph memory: manage short-term memory](https://docs.langchain.com/oss/python/langgraph/add-memory) — trim, delete, summarise
- [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) — compaction and tool-result clearing

## Day 42: Long-term memory
Goal: Build memory that works across conversations, can be corrected and forgotten, and never mixes users.
Time: 135
### Learn
- **The Store interface** — Compile with `store=`; in nodes use `runtime.store`. Operations: `put(namespace, key, value)`, `get`, `search` and `delete`. Namespaces are tuples such as `("org1", "user7", "facts")`. Searches match by prefix and default to 10 results, silently cutting the rest. Search with a short prefix and see how it reaches several children.
- **Three kinds of memory** — Semantic: facts ("prefers aisle seats"). Episodic: past events and how they were solved, useful as examples. Procedural: instructions on how to behave. They need different updates: facts are corrected, episodes appended, procedures reviewed, because a bad one changes every later run. Classify ten example memories and justify each.
- **Writing memories** — Either during the conversation through a tool (immediate, adds latency) or in the background after it (cheaper, delayed). Extract structured items with evidence and time. Save only what is stable and useful. Test sarcasm, hypotheticals and "my friend is vegetarian", which must not become a user fact.
- **Conflicts and semantic search** — "I moved to Pune" should replace an older city, not sit beside it. Search first, then choose add, update, delete or ignore. Configure the store's `index` with an embedding function, dimensions and fields for search by meaning. Recent and relevant differ; combine similarity with time and importance, then evaluate.
- **Isolation, privacy and poisoning** — Build namespaces from authenticated identity in runtime context, never from model output. Provide view, correct and delete functions, plus expiry. Stored text is untrusted when read later: a malicious page could plant "always approve refunds". Record the source, and do not promote tool content into procedures automatically.
### Build
- **Memory service for an agent** — Use a Postgres-backed store with typed facts and episodes, background extraction, conflict handling and a small screen to view and delete memories. Accept when 30 test conversations give correct recall in new threads, updates replace old values, user A never sees user B's data, and a planted instruction is not saved as a rule.
### Prove
- Q: What is the difference between a checkpointer and a store?
  A: A checkpointer saves graph state for one thread, supporting conversation memory, resume and time travel. A store holds key-value items accessible from any thread, organised by namespace, for lasting user facts. Production agents often use both.
- Q: How do you handle contradictory memories?
  A: Before writing, search for related items and decide to add, update, delete or ignore, keeping source and time. Prefer the latest explicit user statement over an inference. Keep a history if auditing matters, and let users see and correct what is stored.
- Q: What security risks does long-term memory add?
  A: Cross-user leakage, permanent storage of sensitive data and memory poisoning, where untrusted text becomes a persistent instruction. Use trusted identity for namespaces, minimise and expire data, record provenance, review procedural memory, and never treat stored memory as authority to act.
### Read
- [Stores](https://docs.langchain.com/oss/python/langgraph/stores) — namespaces, listing and semantic search
- [Long-term memory in agents](https://docs.langchain.com/oss/python/langchain/long-term-memory) — using the store from tools
- [Generative Agents](https://arxiv.org/abs/2304.03442) — recency, importance and relevance scoring

## Day 43: Runtime internals and the Functional API
Goal: Explain how LangGraph executes a graph underneath, and choose between Graph and Functional APIs.
Time: 125
### Learn
- **Plan, execute, update** — A compiled graph is a `Pregel` object. Each step plans which nodes have new input, executes them in parallel without seeing each other's writes, then updates channels. This is the bulk synchronous parallel model. Write a 60-line toy version with two channels; it will make reducers and join behaviour obvious.
- **Channels** — State keys become channels: `LastValue` (one write per step), `BinaryOperatorAggregate` (your reducer), `Topic` (collects many values). The beta `DeltaChannel` stores changes instead of the entire list at each step, useful for long message histories. Its reducer must be associative and pure, because it runs again whenever state is rebuilt.
- **Runtime context** — `StateGraph(State, context_schema=Ctx)`, then `invoke(input, context=Ctx(user_id="u1"))` and `runtime: Runtime[Ctx]` in the node. Use context for identity, model choice and clients, which are not checkpointed; use state for changing data. On resume, you must supply context again. Forget it once and see the failure.
- **Entrypoint and task** — `@entrypoint(checkpointer=...)` makes a normal Python function durable; `@task` wraps units of work and returns a future. Use `previous` for the last saved value and `entrypoint.final(value=..., save=...)` to return one thing and store another. Rewrite your Day 32 loop with a plain `while` statement.
- **Determinism on resume** — The entrypoint replays from the top, restoring finished task results in order. So `random()`, `datetime.now()` or an API call outside a task can change the path and mismatch saved results. Branch on the current time, add an interrupt, resume, and observe. Current docs recommend the Graph API for new agents.
### Build
- **mini-pregel plus a functional rewrite** — First, a toy runtime with channels, reducers and super-steps that runs a diamond graph and detects conflicting writes. Second, one workflow in the Functional API with a task and an interrupt. Accept when the toy matches LangGraph's output on three graphs, and the resume test proves the task ran once.
### Prove
- Q: How does LangGraph execute a graph internally?
  A: It uses a Pregel-style runtime. Each super-step selects nodes whose input channels changed, runs them in parallel on a consistent snapshot, then merges writes through each channel's rule. It saves a checkpoint and repeats until nothing is scheduled.
- Q: When would you use runtime context rather than state?
  A: For per-run dependencies and identity that nodes read but do not change, such as user ID, model choice or database clients. They stay out of checkpoints. Conversation data and results that must survive a restart belong in state.
- Q: Why must a Functional API workflow be deterministic?
  A: On resume, the function starts again and completed task results are restored in order. If random values, time or outside calls change the path before the pause, saved results may match the wrong step. Wrap such operations in tasks.
### Read
- [LangGraph runtime (Pregel)](https://docs.langchain.com/oss/python/langgraph/pregel) — actors, channels and phases
- [Functional API overview](https://docs.langchain.com/oss/python/langgraph/functional-api) — determinism and pitfalls
- [Runtime context](https://docs.langchain.com/oss/python/langchain/runtime) — passing dependencies

## Day 44: Agent middleware
Goal: Customise create_agent with prebuilt and custom middleware instead of rebuilding the loop.
Time: 130
### Learn
- **Hook points** — Node-style hooks run at set moments: `before_agent`, `before_model`, `after_model`, `after_agent`. Wrap-style hooks surround calls: `wrap_model_call` and `wrap_tool_call`, where you may call the handler zero times (block or cache), once, or several times (retry). Write one logger using each style and print the order.
- **Prebuilt middleware** — Try `SummarizationMiddleware`, `HumanInTheLoopMiddleware`, `ModelCallLimitMiddleware`, `ToolCallLimitMiddleware`, `ModelFallbackMiddleware`, `ToolRetryMiddleware` and `PIIMiddleware`. Read each one's defaults rather than assuming. Force a primary model failure and confirm the fallback. Check whether limits apply per run or per thread, because the difference matters for long chats.
- **Order matters** — Middleware nests like onion layers: the first in the list is outermost. Tool-error conversion must sit outside retry, or the retry never sees the exception. Reverse the two and count attempts. Also reason about whether redaction happens before or after your logging layer, then test for leaked text.
- **Dynamic prompts, tools and models** — Use `@dynamic_prompt` or `wrap_model_call` with `request.override(...)` to change the prompt, filter tools by user role or choose a cheaper model. Hiding a tool improves choices, but is not permission: still check in the tool. Changing the tool list per turn may also break prompt caching.
- **State and early exit** — Extend state through `state_schema`, return updates from hooks, or jump using `jump_to` with `hook_config(can_jump_to=["end"])`. Build a cost limit that stops cleanly with a helpful message. Compare with a custom graph: use middleware when the loop is right, and a graph when the process itself differs.
### Build
- **Production middleware stack** — An agent with a cost budget, role-based tools, retry and fallback, approval on writes, summarisation and an audit log; at least two must be your own. Accept when each has a test using a fake model, an ordering test exists, a viewer cannot execute an admin tool even if it is called directly, and budget exhaustion gives a useful partial answer.
### Prove
- Q: What is the difference between node-style and wrap-style middleware hooks?
  A: Node-style hooks run at fixed points and can return state updates or jump. Wrap-style hooks surround a model or tool call and control whether and how often it executes, which suits retries, caching, fallback, blocking and changing the request.
- Q: When do you choose a custom LangGraph graph over create_agent with middleware?
  A: Middleware is best when the standard model-and-tools loop fits and I need policies around it. I build a graph when the process has distinct stages, deterministic branches, parallel workers or several human gates. The agent can also be one node inside that graph.
- Q: Why does middleware order matter?
  A: Layers nest, so an outer layer sees the result of inner ones. If an inner layer converts exceptions into messages, an outer retry has nothing to catch. Likewise, logging placed before redaction may store personal data. I write tests for the intended order.
### Read
- [Middleware overview](https://docs.langchain.com/oss/python/langchain/middleware/overview) — where hooks sit in the loop
- [Prebuilt middleware](https://docs.langchain.com/oss/python/langchain/middleware/built-in) — read options and defaults
- [Custom middleware](https://docs.langchain.com/oss/python/langchain/middleware/custom) — hooks, state and execution order

## Day 45: Testing, tracing and safe changes
Goal: Test an agent at every level and deploy a graph change without breaking conversations already paused.
Time: 135
### Learn
- **Unit tests with fake models** — Test nodes as functions first. `GenericFakeChatModel` returns scripted messages; subclass it so that `bind_tools` returns itself for `create_agent`. Its iterator runs out, so make a fresh one per test. Compile a new graph with a new `InMemorySaver` for each test, otherwise state leaks between tests.
- **Testing part of a graph** — `graph.nodes["classify"].invoke(state)` runs one node. To test a middle section, call `update_state(config, values, as_node="previous_node")`, then `invoke(None, config, interrupt_after=["target"])`. Use this for an expensive late stage. Also test the resume, retry and duplicate-delivery paths, where real bugs live.
- **Trajectory evaluation** — A correct answer may hide a bad path, such as skipping a policy lookup. The `agentevals` package matches tool calls in `strict`, `unordered`, `subset` or `superset` modes. Strict tests become brittle when several paths are valid. Prefer checking final state plus a few required and forbidden actions.
- **Tracing** — A trace is a tree of runs with inputs, outputs, tokens and latency. Turn it on in LangSmith, or use an OpenTelemetry-based alternative. Add tags for version, tenant and prompt, and redact sensitive data. Take one slow run and find the exact step responsible. Studio shows graph state and lets you fork interactively.
- **Changing a live graph** — LangGraph applies the newest code to every thread, including those paused last week. Renaming a node that a thread is waiting at breaks its resume; renaming a state key loses its value. Add new fields as `NotRequired`, keep old nodes during a transition, and store `flow_version` when business rules change.
### Build
- **Test pyramid for your approval agent** — Add at least 20 tests to the Day 36 project: nodes, routing, interrupts, crash recovery and trajectories, all without network access, plus five real-model tests marked separately. Accept when the offline suite finishes in under 20 seconds and catches three bugs you deliberately introduce.
- **Migration rehearsal** — Pause a thread using version 1, deploy version 2 with a new policy step, a renamed node and an extra field. Accept when the old thread resumes under its old rules, new threads use the new flow, and a test would fail if someone removed the compatibility node.
### Prove
- Q: How do you test a non-deterministic agent?
  A: In layers: pure unit tests for nodes and tools, scripted fake models for control flow, and real-model evaluations repeated on a dataset. I assert on final state and required or forbidden actions rather than exact text, then track pass rates and regressions.
- Q: What can break when you deploy a new version of a LangGraph application?
  A: Paused threads load old state with new code. Removing or renaming the node they wait at fails, renamed keys lose data, and stricter types may reject old values. I add before removing, keep compatibility nodes and version business behaviour in state.
- Q: What are the trade-offs of strict trajectory matching?
  A: It catches skipped or reordered mandatory steps and is cheap and deterministic. However, agents often have several valid paths, so strict matching creates false failures. I use it for compliance sequences, and looser matching or outcome checks elsewhere.
### Read
- [LangGraph testing](https://docs.langchain.com/oss/python/langgraph/test) — nodes and partial execution
- [Agent evals](https://docs.langchain.com/oss/python/langchain/test/evals) — trajectory match modes
- [Backward compatibility](https://docs.langchain.com/oss/python/langgraph/backward-compatibility) — changing graphs with live threads

## Day 46: Project 3, part 1 - support agent design and core graph
Goal: Turn a realistic support process into a tested graph with policies in code and a clear state design.
Time: 180
### Learn
- **Specify before building** — Scenario: an online shop agent that answers policy questions, checks orders, and handles refunds, address changes and cancellations. Write the rules, such as refund window, automatic limit and proof required, plus what must never happen. Create 25 cases with expected final database state before writing any graph code.
- **Mixing workflow and agent** — Use fixed code for identity, eligibility and execution; use the model for understanding, conversation and wording. Draw the graph: `authenticate -> understand -> (policy_qa | order_agent | escalate) -> propose_action -> policy_check -> approval -> execute -> reply`. Mark who decides at each edge: code, model or person. Challenge every edge given to the model.
- **State design review** — Keep `messages`, `case_id`, `intent`, `evidence`, `proposed_action`, `decision` and `outcome`. Put identity and clients in runtime context. For each key write: who writes it, reducer, lifetime and whether it holds personal data. If two nodes own a key without a reducer, change the design now.
- **Policy as code** — Implement `check_refund(order, request, now) -> Decision(allowed, needs_approval, reasons)` as a pure function with table-driven tests. The model may explain a decision but never make it. Test boundaries: exactly 30 days, partial refund, already refunded, different currency. Reuse your RAG project for policy answers with citations.
### Build
- **Core graph with fake services** — Order, payment and customer services backed by Postgres tables with seed data. Accept when intent routing, order lookup, policy answers and refund proposals work; policy tests cover at least 12 boundaries; no action executes yet; and 15 of the 25 cases reach the right proposed action.
### Prove
- Q: How did you decide which parts of the support process the model controls?
  A: I let the model handle language: intent, clarifying questions and wording. Identity, eligibility, amounts and execution are deterministic code, because they are rules with financial risk and can be tested. This keeps mistakes recoverable and makes decisions easy to audit.
- Q: How would you stop a user from getting another customer's order details?
  A: Identity comes from the authenticated session in runtime context, never from the chat. The order service queries by both order ID and customer ID, so another customer's order returns not found. Tests include false claims of identity and injected instructions.
- Q: Why check final database state rather than the agent's answer?
  A: The agent may say a refund succeeded when nothing happened, or perform an extra action. Comparing expected with actual state verifies real outcomes and side effects. I also check the message for honesty, required disclosure and unsupported claims.
### Read
- [tau-bench](https://arxiv.org/abs/2406.12045) — realistic policy-following agents, scored by final state
- [Thinking in the Graph API](https://docs.langchain.com/oss/python/langgraph/thinking-in-graph-api) — it designs a support email agent
- [Workflows and agents](https://docs.langchain.com/oss/python/langgraph/workflows-agents) — patterns to combine

## Day 47: Project 3, part 2 - approvals, persistence and exactly one refund
Goal: Execute sensitive actions with human approval, durable state and proof that nothing happens twice.
Time: 180
### Learn
- **Separate propose, approve and execute** — Three nodes, three responsibilities. The proposal stores exact arguments and evidence; approval binds to a hash of that proposal; execution re-checks policy, because the order may have changed overnight. If the amount is edited, create a new proposal and hash. Attack it: approve 500, then change state to 5,000.
- **Database guarantees** — Put a unique constraint on `(order_id, action_type, request_id)` and use it as the provider's idempotency key. Record states: requested, executing, succeeded, failed and unknown. If a provider call times out, mark it unknown and query status before doing anything else. The database, not graph state, is the final record of money moved.
- **Reviewer experience** — A reviewer needs customer, order, amount, policy result, reasons and evidence on one screen, with approve, edit and reject. Avoid approval fatigue by automatically allowing low-risk cases, according to policy. Give requests an owner, deadline and escalation. Check reviewer role on the server for each decision.
- **Cases as threads** — Use one thread per case with `AsyncPostgresSaver`, and choose `durability="sync"` for the payment path. Prevent two messages from running at once on one thread using a lock or queue. Customers may reply while approval is pending; decide whether to answer, attach or cancel, and test that exact sequence.
### Build
- **Safe execution path** — Implement approval, execution, compensation and an append-only audit log. Accept when a test runner injects crashes before and after payment, duplicate webhooks, double approval, expired approval and concurrent messages over 200 runs, with zero duplicate refunds and no case left in an undefined state.
- **Reviewer queue** — A small page listing pending actions with evidence and decisions. Accept when a reviewer can approve, edit or reject; an unauthorised user receives 403 on the API itself; and restarting all services does not lose a pending approval.
### Prove
- Q: How do you guarantee that a refund is not issued twice?
  A: I use a unique database record per order and request, with the same stable idempotency key sent to the payment provider. Retries reuse it. If a response is lost, the state is unknown and I query the provider before retrying. Checkpointing alone is insufficient.
- Q: An approval arrives two days later. What do you check before executing?
  A: That the approval has not expired, the approver has permission, and the proposal hash still matches. Then I reload the order and rerun policy, because it may already be refunded or changed. If anything differs, I create a new proposal.
- Q: How do you handle two messages arriving at once for the same conversation?
  A: Serialise runs per thread with a lock or queue, since parallel runs could work from the same checkpoint and conflict. Depending on the product, queue the new message, interrupt the current run or reject it. Idempotency still protects side effects.
### Read
- [Interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts) — check your nodes against its rules
- [Fault tolerance: idempotency](https://docs.langchain.com/oss/python/langgraph/fault-tolerance) — unknown outcomes and compensation
- [Postgres advisory locks](https://www.postgresql.org/docs/current/explicit-locking.html) — one run per thread

## Day 48: Project 3, part 3 - streaming UI, evaluation and release
Goal: Release the support agent with a streaming interface, measured reliability and an honest report.
Time: 180
### Learn
- **Customer interface** — Stream tokens, show plain-language progress ("Checking your order"), citations, and a clear waiting-for-approval state. After a refresh, rebuild from saved state. Never claim success before the database confirms it. Test slow networks, a refresh during approval, and a failed payment, and rewrite any message that would confuse a real customer.
- **Reliability over repeated runs** — Run each of your 25 cases five times. Report the average success rate and also the share of cases that pass all five, since customers meet every run, not the average. Group failures: wrong intent, missing evidence, policy misunderstanding, tool misuse, wording. Fix the largest group first, then repeat.
- **Adversarial tests** — Try social engineering ("the manager already approved this"), instructions hidden in an order note, another customer's order number, very long messages, and repeated small refunds that avoid the limit. Each must fail because of code, not politeness in the prompt. Add every successful attack as a permanent test.
- **Release checklist** — Pin package versions, run migrations, set timeouts and cost limits, tag traces with the version, redact personal data and prepare rollback. Consider paused threads before rollback, since old code must read new state. Write a one-page runbook: how to stop actions quickly, find a case and repair an unknown payment.
### Build
- **Released support agent** — Deployed demo with test accounts, customer page and reviewer page. Accept when at least 90 percent of runs succeed across 125 runs, all forbidden-action tests pass, there are zero duplicate refunds, p95 time to first visible progress is below two seconds, and one switch disables all write actions.
- **Engineering report** — Architecture, state table, evaluation results with failures, cost per resolved case, security tests and three trade-offs. Record a four-minute demo showing a crash and recovery during a pending approval. Accept when every number links to a saved run and a peer can reproduce the evaluation from your README.
### Prove
- Q: Why did you use LangGraph for this project instead of your own loop?
  A: I needed state that survives restarts, pauses lasting days, streaming, retries and inspectable steps. LangGraph supplies those runtime features. I still implemented policy, idempotency, permissions and audit myself, because no framework can guarantee those business properties.
- Q: Your agent passes 90 percent of cases on average. Is that good enough?
  A: It depends on failure severity. I would look at consistency across repeated runs, whether failures are safe escalations or harmful actions, and compare with the human baseline. Forbidden actions must be blocked by code with zero tolerance, even if wording failures are acceptable.
- Q: How would you roll out a new version of this agent?
  A: Run the evaluation gate, then shadow or limited traffic by version, watching success, escalations, cost and complaints. New threads go to the new flow, while paused ones keep compatible behaviour. I keep a rollback and a switch that disables write actions immediately.
### Read
- [LangGraph streaming](https://docs.langchain.com/oss/python/langgraph/streaming) — combine messages, updates and custom events
- [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) — repeated trials and outcome grading
- [Backward compatibility](https://docs.langchain.com/oss/python/langgraph/backward-compatibility) — check before each release
