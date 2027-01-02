# Phase: LangGraph in Depth
Outcome: You can design, persist, pause, stream, test and safely change stateful agents in LangGraph, and explain what its runtime does underneath.

## Day 29: The LangChain core you need
Goal: Use LangChain's model, message and tool layer confidently, and map every part to the loop you built by hand.
Time: 125

### Learn
- **One model interface** — `init_chat_model("provider:model")` gives you an object with the same methods for every provider.
  Word: callback — a function that LangChain calls when something happens, such as "model started"
  - Methods: `invoke`, `ainvoke`, `stream`, `batch`, `bind_tools` and `with_structured_output`
  - The second argument, `config`, carries tags, metadata and callbacks
  - Not equal everywhere: reasoning settings and supported schema features
  Learn: [Models (LangChain docs)](https://docs.langchain.com/oss/python/langchain/models) — read "Initialize a model", "Invocation" and "Invocation config"
  Done: you have swapped two providers by changing one string, and found one thing that differs.
- **Messages in detail** — LangChain has one class per role: `SystemMessage`, `HumanMessage`, `AIMessage` and `ToolMessage`.
  - `AIMessage` holds `tool_calls`, and the token counts in `usage_metadata`
  - `ToolMessage` answers one call through its `tool_call_id`
  - `content` keeps the provider's own form, while `content_blocks` is equal for all
  - `response_metadata["normalized_finish_reason"]` says why the model stopped, if the provider's package supports it
  Learn: [Messages (LangChain docs)](https://docs.langchain.com/oss/python/langchain/messages) — read "AI message" and "Tool message"
  Done: you have deleted one `ToolMessage` from a history, and read the provider's error.
- **Tools and hidden runtime values** — `@tool` builds the schema from type hints and docstring, as your registry of day 10 did.
  Word: runtime context — values that your code passes with one run, such as the user's ID. The model never sees them
  - A parameter `runtime: ToolRuntime` gives state, context, store (long-term memory, day 42) and call ID
  - `runtime` is missing from the schema, so the model can't fill it
  - Take `user_id` from the context, never from the model
  Learn: [Tools (LangChain docs)](https://docs.langchain.com/oss/python/langchain/tools) — read "Basic tool definition" and "Access context" up to "Context"
  Done: `print(my_tool.args)` shows your own arguments, but no `runtime`.
- **create_agent and what it runs** — `create_agent(model, tools, system_prompt=...)` builds the loop of day 11 as a graph: steps with connections between them.
  Word: Mermaid — plain text that a viewer turns into a diagram
  - Two steps, `model` and `tools`, repeat until the model calls no tool
  - `response_format=YourSchema` puts a checked answer into `result["structured_response"]`
  - Old tutorials use `create_react_agent` from LangGraph. Write new code with `create_agent`
  Learn: [Agents (LangChain docs)](https://docs.langchain.com/oss/python/langchain/agents) — read "Core components" up to "Structured output"
  Done: you have drawn it with `agent.get_graph().draw_mermaid()`, and matched each box with your own code.
- **When a framework earns its place** — LangChain gives you ready parts, and LangGraph runs long work that must stop, wait and go on.
  Word: middleware — code that runs before or after each model or tool call
  - LangChain: adapters for providers, message types, `create_agent`, middleware
  - LangGraph: saved state, human approval, parallel branches, streaming
  - One prompt needs neither. Pin your versions, because both change quickly
  Learn: [Runtimes, frameworks, and harnesses (LangChain docs)](https://docs.langchain.com/oss/python/concepts/products) — read "When to use LangChain" and "When to use LangGraph"
  Done: you have a list of what your day 11 agent can't do.

### Build
- **Port your research agent** — Rebuild the search agent of day 23 with `create_agent`, and compare it with your own loop.
  1. Install `langchain` with your provider, such as `pip install "langchain[openai]"`. Save the versions with `pip freeze`.
  2. Put `@tool` on `search` and `open_document`. Add a dataclass `Context` with `user_id`.
  3. Give both tools `runtime: ToolRuntime[Context]`, and filter by `runtime.context.user_id`.
  4. Call `create_agent(..., context_schema=Context)`, then `agent.invoke({"messages": question}, context=Context("ana"))`.
  5. For free tests, subclass `GenericFakeChatModel` (from `langchain_core.language_models.fake_chat_models`). Let `bind_tools` return `self`, and pass `messages=iter([...])` with prepared `AIMessage` objects.
  6. Ask both agents the same ten questions.
  Done: a test proves that `user_id` is not in either tool's `args`, and half a page compares lines of code, tokens and behaviour.

### Prove
- Q: What is the difference between LangChain and LangGraph?
  A: LangChain gives one interface for models, messages and tools, plus `create_agent` and its middleware. LangGraph is the layer below. It runs graphs with state, and can save, pause, stream and run steps in parallel. `create_agent` itself runs on LangGraph, so I start there and go down when I need my own flow.
- Q: How do you give a tool the current user's ID safely?
  A: My code passes it as runtime context, and the tool reads it through `ToolRuntime`. It isn't in the schema, so the model can't see or choose it. The service behind the tool still checks what this user may do.
- Q: When would you avoid a framework entirely?
  A: For one or two model calls, or a simple loop that is clearer in plain code. I use one when I need saved state, human approval, resuming or complex branches. Otherwise it only adds dependencies, version changes and hidden behaviour.

### Read
- [Structured output (LangChain docs)](https://docs.langchain.com/oss/python/langchain/structured-output) — how `response_format` gets a checked answer

## Day 30: StateGraph - nodes, edges and super-steps
Goal: Build a graph from nodes, edges, START and END, and predict exactly which nodes run in each step.
Time: 125

### Learn
- **State as a contract** — The state is one shared dictionary, and you write down its keys and types before any step runs.
  Word: TypedDict — a Python class that names the keys of a dictionary and the type of each value
  - A node receives the state, and returns only the keys it changes
  - Changing the input in place may look right, but is never saved
  - LangGraph ignores a misspelled key without an error
  Learn: [Define and update state (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/graph-api-state) — read "Define state" and "Update state"
  Done: a node appended in place and returned nothing. `stream_mode="updates"`, which prints each node's return value, showed `None`.
- **Nodes and edges** — A node is a Python function that does one step, and an edge says which node runs next.
  - `add_node("name", fn)`, `add_edge(START, "name")`, `add_edge("name", END)`
  - `START` and `END` only mark the beginning and the end. They run no code
  - Two edges out of one node start both targets
  - The run ends when no node is left to run, even without `END`
  Learn: [Graph API overview (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/graph-api) — read "Nodes" and "Edges" up to "Normal edges"
  Done: you have built a graph in which one node starts two others, and both ran.
- **What compile checks** — `compile()` checks the drawing and turns it into something you can run with `invoke` or `stream`.
  - It needs an edge from `START`, and every edge must end at a real node
  - A node that no edge reaches gives no warning: `Send` (day 39) may start it
  - Here you also attach the part that saves the state, the checkpointer (day 34)
  Learn: [Graph API overview (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/graph-api) — read "Compiling your graph"
  Done: a graph without `START` fails, and one with an unreachable node compiles in silence.
- **Super-steps** — LangGraph runs in rounds: all active nodes run together, then their updates are applied, then the next round begins.
  Word: super-step — one such round
  - Nodes in the same round can't see each other's updates
  - Nodes one after another need one round each
  - A leads to B and C, and both lead to D: four nodes, three rounds
  - The idea comes from Pregel, Google's system for very large graphs
  Learn: [Build sequences, branches, and loops (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/graph-api-control-flow) — read "Run graph nodes in parallel"
  Done: you wrote down the three rounds first, and `stream_mode="debug"` shows the same step numbers.
- **Choosing node boundaries** — A node is the smallest piece that LangGraph can save, repeat or choose a path after.
  Word: checkpoint — a saved copy of the state after a round
  - Split where you need a decision, a human pause or a separate retry
  - Keep simple work, such as parsing, inside one node
  - A paid call and a shaky call in one node: a retry pays twice
  Learn: [Thinking in the Graph API (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/thinking-in-graph-api) — read "Step 1: Map out your workflow as discrete steps" and "Node granularity trade-offs"
  Done: you have split one such node into two, and can say why.

### Build
- **Support-ticket triage graph** — Sort a support ticket, look up the customer and write a reply, with one small function per step.
  1. Write `class Ticket(TypedDict)` with `text`, `customer_id`, `topic`, `customer`, `draft` and `output`.
  2. Write the nodes `classify`, `lookup_customer`, `draft_reply` and `format_output`. The first and third call a real model or the fake one of day 29.
  3. Connect `START` to `classify` and `lookup_customer`. Both lead to `draft_reply`, then comes `format_output`, then `END`.
  4. Test every node as a plain function, for example `lookup_customer({"customer_id": "c1"})`.
  5. Write down your super-steps. Then run `graph.stream(ticket, stream_mode="updates")`, and again with `"debug"` for the step numbers.
  6. Save `graph.get_graph().draw_mermaid()` as `graph.mmd`.
  Done: four node tests pass, the diagram is saved, and your prediction was right: four updates in three super-steps.

### Prove
- Q: What is a super-step in LangGraph?
  A: One round of a run. All active nodes run, in parallel if there are several, and then their updates are applied together. Nodes that follow each other use separate super-steps. With a checkpointer, LangGraph saves a checkpoint after each one.
- Q: How do you decide what should be a separate node?
  A: I make a node where I need a checkpoint, a retry, a decision or a human pause. Small, certain work stays together. I separate expensive calls and side effects from unreliable calls, because a retry repeats the whole node.
- Q: What does compiling a graph do?
  A: It checks the structure, such as the entry point and the targets of the edges. It returns an object with `invoke` and `stream`. Here I also attach the checkpointer. It doesn't prove that every node can be reached.

### Read
- [Visualize your graph (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/graph-api-visualize) — how to get an image instead of text

## Day 31: State schemas and reducers
Goal: Design state that merges correctly under loops and parallel branches, and debug it when it does not.
Time: 130

### Learn
- **Reducers** — A reducer is the rule that joins a node's update with the value already in the state.
  Word: pure function — same input, same result, and it changes nothing else
  - Without one, the new value replaces the old one
  - `Annotated[list, operator.add]` joins two lists: `["a"]` and `["b"]` give `["a", "b"]`
  - LangGraph calls `reducer(current, update)`. Keep it pure: no random numbers, no clock
  Learn: [Graph API overview (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/graph-api) — read "Reducers" up to "Custom reducers"
  Done: a node returned the full list and got every item twice. Returning only the new items fixed it.
- **add_messages and MessagesState** — `add_messages` is the ready reducer for chat histories, and it knows the ID of each message.
  - A new ID adds a message, and a known ID replaces it
  - `RemoveMessage(id)` deletes one. Short forms such as `{"role": "user", ...}` become message objects
  - `MessagesState` has one key, `messages`. Write a subclass to add your own
  Learn: [Define and update state (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/graph-api-state) — read "MessagesState"
  Done: you have sent a corrected message with the same ID. `operator.add` keeps both, `add_messages` only the new one.
- **Clearing values with Overwrite** — With a reducer that adds, returning `[]` adds nothing, so an old error list never becomes empty.
  - `Overwrite([])` from `langgraph.types` skips the reducer and sets the value
  - Two overwrites of one key in the same super-step raise `InvalidUpdateError`
  - One overwrite throws away the normal updates of the nodes beside it
  Learn: [Define and update state (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/graph-api-state) — read "Resetting a reducer field" and "Bypass reducers with Overwrite"
  Done: you have produced the error, and also lost one update on purpose.
- **Input, output and private schemas** — You can limit what callers send and what `invoke` returns, but this doesn't hide anything.
  Word: channel — LangGraph's name for the place that holds one key of the state
  - `StateGraph(Overall, input_schema=In, output_schema=Out)`
  - A node with its own input type can read a private channel
  - The trap: `stream_mode="values"` shows private channels, and checkpoints store them
  Learn: [Define and update state (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/graph-api-state) — read "Define input and output schemas" and "Private channels and streaming"
  Done: `invoke` hid your private key, `stream` showed it, and `output_keys` removed it again.
- **TypedDict, dataclass or Pydantic** — The three ways to write a state differ in when they notice a wrong value.
  - `TypedDict` checks nothing while running. `create_agent` expects it
  - A dataclass adds default values, but checks no types either
  - Pydantic checks what a node reads, but not what the last node returns
  - `UntrackedValue` is never saved, and `EphemeralValue` lives one step
  Learn: [Define and update state (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/graph-api-state) — read "Define state" and "Use pydantic models for graph state"
  Done: you have sent `{"n": "text"}` to all three, and only Pydantic complained.

### Build
- **Reducer laboratory** — Write three reducers that give the same result, no matter which parallel node finishes first.
  1. Write `keep_best`: join both lists, keep one entry per ID, then the three highest scores. Sort equal scores by ID.
  2. Write `merge_by_key` for dictionaries. If both sides have a key, the newer `date` wins, then the larger value.
  3. Write `dedupe_evidence`: one entry per `source_id`, with the higher score. On a tie, take the smaller text. Sort by ID.
  4. Test each: empty input, duplicates, and `r(r(start, a), b) == r(r(start, b), a)`.
  5. Build a graph in which two nodes write all these keys, and an `errors` list, in the same super-step.
  6. Add a last node that returns `{"errors": Overwrite([])}`.
  Done: all tests pass in both orders, the last node saw two errors, and the final state has none.

### Prove
- Q: What is a reducer and what happens without one?
  A: A reducer says how an update joins the current value of a key. Without one, the update replaces the value. If two parallel nodes write such a key in the same super-step, LangGraph raises `InvalidUpdateError`, because it can't choose a winner.
- Q: Why use add_messages rather than operator.add?
  A: `add_messages` knows message IDs, so it can add, replace or remove one message. It also turns short dictionaries into message objects. `operator.add` only joins lists, so a corrected or repeated message appears twice.
- Q: Do output schemas protect private state?
  A: No, they only limit what `invoke` returns. Streaming the full state still shows private channels, and checkpoints store them. I keep secrets out of the state, pass them as runtime context, and choose which stream events a client gets.

### Read
- [INVALID_CONCURRENT_GRAPH_UPDATE (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/errors/INVALID_CONCURRENT_GRAPH_UPDATE) — the most common state error, and its fix

## Day 32: Routing, loops and Command
Goal: Control graph flow with conditional edges, bounded loops and Command, without running paths by accident.
Time: 125

### Learn
- **Conditional edges** — A conditional edge calls your function after a node, and the function says where to go next.
  Word: router — the function that reads the state and returns the name of the next node
  - `add_conditional_edges("grade", route, {"yes": "send", "no": "revise"})`
  - It may return a name, a list of names (run in parallel), or `END`
  - Keep it pure, with no model call
  - A value missing from the map raises `KeyError`. Without a map, the run ends with only a warning
  Learn: [Build sequences, branches, and loops (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/graph-api-control-flow) — read "Conditional branching"
  Done: you have returned an unknown name with and without a map, and seen the difference.
- **Loops that end** — A loop is an edge back to an earlier node, so some value in the state must stop it.
  - Two conditions: the work is good enough, or the attempts are used up
  - Count attempts in the state, for example `revisions < 3`
  - Save why the loop stopped, as `status` and `reason`
  Learn: [Build sequences, branches, and loops (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/graph-api-control-flow) — read "Create and control loops"
  Done: a critic that never approves still ends your loop, with the reason in the state.
- **Recursion limit** — This is LangGraph's emergency stop: after a fixed number of super-steps, it raises `GraphRecursionError`.
  - Pass `{"recursion_limit": 25}` next to `configurable`, not inside it
  - It counts super-steps, not turns of your loop. Three nodes in a row need 4
  - Recent versions allow 10,007 steps, so older texts that say 25 are out of date
  - A state key of type `RemainingSteps` lets you finish before the limit
  Learn: [Build sequences, branches, and loops (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/graph-api-control-flow) — read "Impose a recursion limit" and "Handle recursion with RemainingSteps"
  Done: you have caught the error once, and once ended the run before it came.
- **Command for update plus route** — A node can return `Command(update={...}, goto="next")`: new data and the next node together.
  - Use it when the same work gives both, such as grading a text
  - For routing alone, a conditional edge is clearer
  - The return type `Command[Literal["a", "b"]]` names the targets. Without it, the diagram lacks these edges
  Learn: [Use Send and Command (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/graph-api-send-command) — read "Combine control flow and state updates with Command"
  Done: you have drawn the graph with and without the return type.
- **The mixed-edge trap** — `goto` adds a path, but it doesn't cancel a normal edge, so both paths run.
  Word: static edge — a fixed edge, made with `add_edge`
  - `add_edge("a", "c")` and `goto="b"` in node `a` start both `b` and `c`
  - There is no error, only work that nobody wanted, such as a second email
  - The rule: a node has static edges or dynamic routing, never both
  Learn: [Graph API overview (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/graph-api) — read the warning in "Edges", and "Return from nodes"
  Done: you have built this bug, seen both nodes in the `updates` stream, and fixed it.

### Build
- **Draft-review loop** — Write an answer, check it against three rules, and improve it at most three times.
  1. State: `task`, `draft`, `failed` (broken rules), `revisions`, `status`, `reason`, and `remaining_steps: RemainingSteps`.
  2. Nodes: `write`, `grade`, `revise`, `finish`. `grade` checks in plain code: under 20 words, names the order, says sorry.
  3. Route from `grade` to `revise` if a rule is broken, `revisions < 3` and `remaining_steps > 3`. Otherwise go to `finish`.
  4. `finish` sets `approved`, or `needs_human` with the reason.
  5. Build it once with a conditional edge. In a second version, `grade` returns a `Command`.
  6. Test both with the fake model of day 29 and prepared drafts.
  Done: four tests pass for both: good at once (3 super-steps), good after a revision, never good (`needs_human` after 9), and `recursion_limit` 6 without an error.

### Prove
- Q: When do you use Command instead of a conditional edge?
  A: When one node must update the state and choose the next node from the same work, or when it jumps to a parent graph. For pure routing on saved state, I use a conditional edge. I never combine `Command` with a static edge on one node.
- Q: What does recursion_limit measure, and how should you set it?
  A: The super-steps of one run. Parallel nodes count as one, and a loop of two nodes uses two per turn. I set it from the expected path plus a margin. A limit in the state ends the run cleanly before that.
- Q: Two branches of your graph ran when only one should have. Why?
  A: Most likely the node has a static edge and also returns `Command` with `goto`, so both run. It could also have two outgoing edges, or a router that returns a list. I check the diagram and the `updates` stream.

### Read
- [GRAPH_RECURSION_LIMIT (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/errors/GRAPH_RECURSION_LIMIT) — what to check when the limit is reached

## Day 33: Tool nodes and a hand-built ReAct graph
Goal: Rebuild a tool-calling agent as an explicit graph and control how each tool runs, fails and updates state.
Time: 135

### Learn
- **ToolNode mechanics** — `ToolNode(tools)` is a ready node that runs every tool call in the last `AIMessage`, all in parallel.
  - It returns one `ToolMessage` for each call ID
  - `tools_condition` is the matching router: to `"tools"`, or to the end
  - For an unknown tool name, the model gets an error with the real names
  Learn: [Workflows and agents (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/workflows-agents) — read "Agents" and "ToolNode"
  Done: you have written your own version in about 25 lines, and compared both with a wrong tool name.
- **Tool errors** — `ToolNode` turns wrong arguments into a message for the model, but an exception inside your tool stops the run.
  - `handle_tool_errors` takes `True`, a text, exception types, or a function
  - The type hint of your function decides what it catches: `def h(e: TimeoutError) -> str`
  - The trap: your setting replaces the default, so add `ToolInvocationError` (from `langgraph.prebuilt.tool_node`) for wrong arguments
  - Never catch everything: a bug should fail loudly
  Learn: [ToolNode (LangChain reference)](https://reference.langchain.com/python/langgraph.prebuilt/tool_node/ToolNode) — read `handle_tool_errors` under "Parameters"
  Done: you have tested a wrong argument, a timeout and a `KeyError`, and only the `KeyError` stops the run.
- **ToolRuntime in graphs** — In your own graph, a tool also gets `runtime: ToolRuntime` (day 29), and can read the whole state.
  - `runtime.state`, `.context`, `.store`, `.tool_call_id`, and `.stream_writer` for progress messages
  - It replaces `InjectedState` and `InjectedToolCallId` in old examples
  - Don't name your own arguments `config` or `runtime`
  - Keep the real work in a plain function, and test that alone
  Learn: [Tools (LangChain docs)](https://docs.langchain.com/oss/python/langchain/tools) — read "Reserved argument names", "Access context" and "Stream writer"
  Done: a tool has read one state field that the model never sent.
- **Tools that change state** — A tool can return a `Command` (day 32), so that later nodes get real data instead of searching the chat.
  - `Command(update={"customer": data, "messages": [ToolMessage(...)]})`
  - The `ToolMessage` needs `tool_call_id=runtime.tool_call_id`
  - Without it, `ToolNode` raises `ValueError`, because every tool call needs an answer
  Learn: [Tools (LangChain docs)](https://docs.langchain.com/oss/python/langchain/tools) — read "Return a Command"
  Done: you have produced this error, fixed it, and read `customer` in another node.
- **Why expand the graph yourself** — Your own graph lets you put steps between the model and the tools.
  Word: policy — your rules for what the agent may do, checked in code
  - Examples: a rule check, an approval, a limit on costs
  - Separate nodes for read and write tools can have different retry rules
  - For logs or simple limits, `create_agent` with middleware (day 44) is less work
  Learn: [Custom workflow (LangChain docs)](https://docs.langchain.com/oss/python/langchain/multi-agent/custom-workflow) — read "Key characteristics" and "When to use"
  Done: you can name one step that `create_agent` alone doesn't have, and your task needs.

### Build
- **ReAct from primitives** — Build a support agent as a graph, in which no refund can skip your rules.
  1. State: `MessagesState` plus `customer` and `steps: Annotated[int, operator.add]`.
  2. Read tools: `get_order`, and `load_customer`, which returns a `Command`. Write tool: `refund_order(order_id, amount)`.
  3. Nodes: `model`, `policy`, and `read_tools` and `write_tools`, each a `ToolNode`.
  4. Route from `model`: no call goes to `END`, any write call to `policy`, other calls to `read_tools`.
  5. `policy` allows one write alone, with a loaded customer and at most 100 euros. Otherwise, it answers every call itself and returns to `model`.
  6. After six steps, `model` answers "Stopped: step budget used up" without calling the LLM.
  Done: a refund of 500 is refused, an endless caller stops after six calls, and `create_agent` passes the same five tests: no tool, one read, two parallel reads, a wrong argument, a small refund.

### Prove
- Q: What does ToolNode do that a simple for loop does not?
  A: It runs calls in parallel and gives each result the right call ID. It passes runtime values that the model can't see, turns chosen errors into tool messages, and applies `Command` updates. My own loop could do this, but I must get each part right.
- Q: How can a tool update graph state?
  A: It returns a `Command` with the new values and a `ToolMessage` with the current call ID. `ToolNode` passes this to the graph, where the reducers apply. Without the `ToolMessage`, the call has no answer, and `ToolNode` raises an error.
- Q: Which tool errors should the model see?
  A: Errors it can act on, in a short text: wrong arguments, a missing record, a broken business rule. My code retries network errors first. Bugs and forbidden access go to the log, and the model doesn't see the details.

### Read
- [ToolNode source code (GitHub)](https://github.com/langchain-ai/langgraph/blob/main/libs/prebuilt/langgraph/prebuilt/tool_node.py) — see `_default_handle_tool_errors`

## Day 34: Checkpointers and threads
Goal: Make any graph survive a restart and inspect exactly what it saved.
Time: 130

### Learn
- **Threads and checkpoints** — A checkpointer saves the state after every super-step, and a thread is one saved conversation or job.
  Word: checkpointer — the object that writes checkpoints (day 30) to memory or a database
  Word: thread — all checkpoints with the same `thread_id`. It has nothing to do with threads in Python
  - `compile(checkpointer=...)`, then `invoke(input, {"configurable": {"thread_id": "t1"}})`
  - The same ID goes on with the saved state, and a new ID starts empty
  Learn: [Checkpointers (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/checkpointers) — read "Threads" and "Checkpoints" up to "Super-steps"
  Done: you ran the same input twice on one thread, and can explain why the list doubled.
- **Three ways to call a thread** — What you pass to `invoke` decides if you start, continue or answer.
  Word: interrupt — a planned stop, at which the graph waits for a person (day 36)
  - `invoke(input, config)`: new input, from the start of the graph
  - `invoke(None, config)`: unfinished work goes on after a failure
  - `invoke(Command(resume=answer), config)`: the answer to an interrupt
  - The mistake: new input on a crashed thread starts a second turn on top
  Learn: [Checkpointers (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/checkpointers) — read "Choose how to continue a thread"
  Done: you have called a crashed thread with `None` and with new input, and compared the lists.
- **StateSnapshot** — `graph.get_state(config)` returns one checkpoint as an object that you can read.
  - `values` is the state, and `next` names the nodes still to run
  - `config` holds the checkpoint ID, `parent_config` the one before
  - `metadata` has source and step, and `tasks` shows errors. An empty `next` normally means finished
  - Two nodes in a row make four checkpoints. The first two belong to the input
  Learn: [Checkpointers (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/checkpointers) — read "Get state" and "Get state history"
  Done: you have printed four checkpoints with `get_state_history`, and can explain each one.
- **Choosing a saver** — The checkpointer decides where the state lives: in memory, in a file or in a database server.
  - `InMemorySaver` for tests, `SqliteSaver` for your computer, `PostgresSaver` for production
  - For Postgres, call `setup()` once. It creates the tables
  - `from_conn_string` belongs in a `with` block. After the block, the connection is closed
  Learn: [Memory (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/add-memory) — read "Use in production"
  Done: you have called a graph after its `with` block, and read the error.
- **Pending writes, size and privacy** — If one of two parallel nodes fails, the result of the other is kept and not repeated.
  Word: pending write — a saved result from a super-step that isn't complete yet
  - Every step saves state, so keep large files elsewhere and save a reference
  - A database client in the state raises `TypeError`, because it can't be saved
  - `delete_thread` removes a user's data, and `EncryptedSerializer` encrypts it
  Learn: [Checkpointers (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/checkpointers) — read "Super-steps", "Optimize checkpoint storage" and "Encryption"
  Done: two parallel nodes ran, one failed, and after `invoke(None, ...)` only that one ran again.

### Build
- **Crash-proof graph** — Kill a program in the middle of a run, and let it continue where it stopped.
  1. Install `langgraph-checkpoint-sqlite`. Build three nodes in a row. Each one adds its name to `calls.txt`.
  2. The third node looks for `crashed.txt`. If it is missing, the node creates it and calls `os._exit(1)`.
  3. Run with `SqliteSaver.from_conn_string("run.db")` and `invoke(..., durability="sync")`. This saves each checkpoint before the next node starts (day 37).
  4. Start the program again with `invoke(None, config)`.
  5. Write a script: take all thread IDs from `checkpointer.list(None)`, and print status, step and `next` from `get_state`.
  6. Repeat with `PostgresSaver` and Postgres in Docker (day 14).
  Done: `calls.txt` says one, two, three, three, and your script showed step 2 with `next` `('three',)` after the crash.

### Prove
- Q: How does a LangGraph agent remember a conversation?
  A: A checkpointer saves the state of each thread after every super-step. With the same thread ID, LangGraph loads that state and adds the new input through the reducers. This is short-term memory for one thread. Facts for all threads belong in a store.
- Q: How do you resume a graph after a crash?
  A: I need a checkpointer that survives a restart. I call `invoke` with `None` and the same thread ID. The stopped node starts again from its first line, so its side effects need an idempotency key. Finished parallel nodes don't run again.
- Q: What should you not store in graph state?
  A: Database connections, clients, secrets and large files. They can't be saved, they make every checkpoint bigger, or they leak private data. I keep a reference in the state, and pass clients and identity through runtime context.

### Read
- [Persistence (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/persistence) — common problems, such as checkpoints that grow without end

## Day 35: Time travel - replay and fork
Goal: Rewind a run to any saved step, change what happened and compare the two futures.
Time: 120

### Learn
- **Finding the right checkpoint** — To go back, you first need the checkpoint just before the step that went wrong.
  - `graph.get_state_history(config)` returns the newest first
  - Search by meaning, not by position: `next(s for s in history if s.next == ("draft",))`
  - In a loop, a node appears several times, and this finds its last turn
  - `metadata["source"]` is `input`, `loop`, `update` or `fork`
  Learn: [Checkpointers (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/checkpointers) — read "StateSnapshot fields" and "Find a specific checkpoint"
  Done: you have printed step, `next` and checkpoint ID for a graph with a loop, and picked its second turn.
- **Replay** — Replay starts again from an old checkpoint with the old state: `graph.invoke(None, old.config)`.
  Word: replay — running the later nodes again from a saved point
  - Nodes before the checkpoint are skipped, and all later ones really run again
  - So models are called and paid again, and may answer differently
  - An interrupt asks again, and an email node sends again
  Learn: [Use time-travel (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/use-time-travel) — read "Overview" and "Replay"
  Done: a counter in each node proves which nodes ran again.
- **Fork with update_state** — A fork changes the state at an old checkpoint, and then runs on from there.
  Word: fork — a second path that starts from the same saved point
  - `new = graph.update_state(old.config, {"topic": "billing"})`, then `graph.invoke(None, new)`
  - It adds a checkpoint and deletes nothing, so it isn't an undo
  - Reducers still apply, so a list gets longer, unless you use `Overwrite` (day 31)
  Learn: [Use time-travel (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/use-time-travel) — read "Fork"
  Done: you have forked with a list, seen it grow, and fixed it with `Overwrite`.
- **as_node** — LangGraph treats your update as if a node had made it, and this node decides what runs next.
  - Usually LangGraph finds the node itself
  - After parallel nodes it can't, and raises `InvalidUpdateError`
  - On a new thread, `as_node="classify"` starts the run after `classify`
  - The wrong node gives no error, and the run goes on at the wrong place
  Learn: [Use time-travel (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/use-time-travel) — read "From a specific node"
  Done: you have set a wrong node, and `get_state(new).next` showed the wrong step.
- **Uses beyond debugging** — Time travel also builds features, such as editing an old message in a chat.
  Word: subgraph — a graph that runs as one node of another graph (day 40)
  - Editing a message means a new branch from the checkpoint before it
  - Tests can start many versions from one saved state and repeat only the last step
  - You can't rewind into a subgraph, unless it is compiled with `checkpointer=True`
  Learn: [Use time-travel (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/use-time-travel) — read "Subgraphs"
  Done: you can describe "edit and resend" in three steps.

### Build
- **Debug-by-fork tool** — Find the step that caused a wrong answer, correct it, and see both results.
  1. Build a graph `classify`, `draft`, `send` with `SqliteSaver`. Let `classify` return a wrong topic. `send` adds a line to `sent.txt`.
  2. Write a command-line tool with `argparse`. `history <thread>` prints step, source, `next`, checkpoint ID and values.
  3. `replay <checkpoint>` calls `invoke(None, config)`. Put `thread_id`, `checkpoint_id` and `"checkpoint_ns": ""` into `configurable`. Without the last one, a fork fails.
  4. `fork <checkpoint> --set topic=billing` calls `update_state` first.
  5. Read the old result before you run, and print both results side by side.
  6. Add `--dry-run`. It sets `dry_run` in the runtime context (day 29), and `send` then only prints.
  Done: the fork says "billing" instead of the wrong topic, the old checkpoints are still there, and after two dry runs `sent.txt` still has one line.

### Prove
- Q: What is the difference between replay and fork in LangGraph?
  A: Replay goes on from an old checkpoint with its old state. A fork first saves a new checkpoint with changed state, and goes on from that. Both run the later nodes again and keep the old history. Neither undoes an email that was already sent.
- Q: Why can time travel be dangerous in production?
  A: The later nodes really run again, with model calls, emails and payments. I use idempotency keys, a dry-run setting that turns write tools off, and limited access. The result may also differ, because models and data change.
- Q: How would you implement "edit my earlier message" in a chat agent?
  A: I find the checkpoint before that message, and call `invoke` with its config and the edited text. This makes a new branch, and the old one stays. I save the last checkpoint ID of each branch for the interface, and protect repeated side effects.

### Read
- [Checkpointers (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/checkpointers) — see "Update state" for the picture of a fork

## Day 36: Human in the loop
Goal: Pause an agent for approval, edit or input, and resume it days later without repeating side effects.
Time: 135

### Learn
- **interrupt and resume** — `answer = interrupt({"action": "refund", "amount": 900})` saves the state and stops the run until a person answers.
  Word: payload — the data you send along, here the question for the person
  - `invoke(Command(resume="ok"), config)` on the same thread makes `"ok"` the value of `answer`
  - It needs a checkpointer, and a payload of plain JSON values
  - The caller finds the question in `result["__interrupt__"]`, or in `result.interrupts` with `version="v2"`
  Learn: [Interrupts (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/interrupts) — read "Pause using interrupt" and "Resuming interrupts"
  Done: a graph with `InMemorySaver` has paused, and gone on with your answer.
- **The node restarts from the top** — After the answer, the whole node runs again, so all code above `interrupt` runs twice.
  - An email sent above `interrupt` goes out twice
  - Put side effects below it, or better, in a later node
  - Make them idempotent too, because of retries
  Learn: [Interrupts (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/interrupts) — read "Side effects called before interrupt must be idempotent"
  Done: a list of "sent" emails had two entries, and has one after you moved the line.
- **Rules that prevent strange bugs** — `interrupt` stops the node by raising a special exception, and finds its answers by position.
  - `except Exception` around it catches the pause, and the run goes on without approval
  - Two interrupts in one node must always come in the same order
  - For a wrong answer, don't loop inside the node. Route back to it
  Learn: [Interrupts (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/interrupts) — read "Do not wrap interrupt calls in try/except" and "Do not reorder interrupt calls within a node"
  Done: you swapped two questions between pause and resume, and the age landed in `name`.
- **Approve, edit, reject** — Ask for a decision with fixed choices, not for free text such as "yes, but only 50".
  - `interrupt(payload, response_schema=Decision)` checks the answer with your Pydantic class
  - After an edit, check your rules again
  - After a reject, give the reason to the model
  - Read the order again before paying. It may have changed while you waited
  Learn: [Interrupts (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/interrupts) — read "Define an interrupt response schema" and "Approve or reject"
  Done: the action `"yes"` raises `ValidationError`, and a corrected answer still works.
- **Several pauses and real operations** — Parallel nodes can pause together, and a real approval also needs a record and a time limit.
  Word: audit — a record of who did what, and when
  - Answer several at once: `Command(resume={id1: "yes", id2: "no"})`, with each interrupt's `id`
  - Save who approved, when, and what they saw
  - Check on the server that this person may approve
  - Two approvals at the same moment can run the next node twice
  Learn: [Interrupts (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/interrupts) — read "Handling multiple interrupts" and "When approval lives outside the graph"
  Done: two threads (Python's) resumed one run together, and your `pay` counter says 2.

### Build
- **Approval workflow** — A graph proposes a refund and waits, and a person decides through a small API.
  1. Node `draft` saves order ID, amount, evidence and `expires_at`. Use `SqliteSaver`, or Postgres from day 34.
  2. Node `approve` calls `interrupt` with these values. `Decision` has `action`, `amount` and `reason`.
  3. Above 100 euros, `approve` saves an error and runs again. The new question has a new ID.
  4. `POST /approvals/{interrupt_id}` checks role and `expires_at`. It inserts approver, time, decision and amount into `audit`, with the interrupt ID as primary key. Then it resumes.
  5. Node `refund` inserts into `refunds`, with the order ID as primary key. A second insert does nothing.
  6. Open a new database connection per request. Send five equal approvals at once.
  Done: after a restart, one approval works and four get 409 (conflict). An edit to 500 asks again, an expired request is refused, and `refunds` has one row per order.

### Prove
- Q: What happens to a node when a graph resumes from an interrupt?
  A: It runs again from its first line. This time, `interrupt` returns the person's answer instead of pausing. The code above it is repeated, so I put side effects below it or in a later node, and make them idempotent.
- Q: Why must you not wrap interrupt in a broad try/except?
  A: `interrupt` pauses by raising an exception that LangGraph must receive. A broad `except` catches it, so the graph never pauses and may act without approval. I catch only specific errors, around the risky call itself.
- Q: How would you design approvals for a refund agent?
  A: The limits are in code, not in the prompt. The run pauses with amount and evidence, and the server checks who approves. Before paying, I check order and amount again, and use an idempotency key. Every decision goes into an audit table, and old requests expire.

### Read
- [Human-in-the-loop (LangChain docs)](https://docs.langchain.com/oss/python/langchain/human-in-the-loop) — the ready version for `create_agent`

## Day 37: Durable execution and fault tolerance
Goal: Make a graph recover from slow, failing and crashing steps without double-charging anyone.
Time: 140

### Learn
- **Durability modes** — `invoke(..., durability="sync")` decides when LangGraph saves, and so how much a crash can lose.
  - `"exit"` saves when the run ends, fails or pauses. A killed process loses everything
  - `"async"`, the default, saves while the next step runs, and can lose the newest checkpoints
  - `"sync"` saves first and then goes on. Use it for payments
  Learn: [Checkpointers (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/checkpointers) — read "Durability modes"
  Done: ten quick nodes are timed in all three modes. With `os._exit(1)` in the tenth, `sync` still shows `next` `('n9',)`.
- **Retry policies** — A retry policy runs a failed node again, without any loop in your own code.
  - `add_node("pay", pay, retry_policy=RetryPolicy(max_attempts=3, retry_on=...))`. The first try counts
  - Waiting time: 0.5 seconds, then doubled, plus up to one random second
  - Default: `ConnectionError` is retried. `ValueError`, `RuntimeError` and Python's `TimeoutError` are not
  - `runtime.execution_info.node_attempt` is the number of the try
  Learn: [Fault tolerance (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/fault-tolerance) — read "Default behavior" and "Inspect retry state"
  Done: `ConnectionError` gave three tries, and `TimeoutError` one, until you named it in `retry_on`.
- **Timeouts and error handlers** — A timeout stops a slow node, and an error handler runs when all tries have failed.
  Word: compensate — undo an earlier step with a new one, such as releasing reserved goods
  - `timeout=TimeoutPolicy(run_timeout=120, idle_timeout=30)`: in total, and without any progress
  - Only for `async def` nodes. Others fail at `compile()`
  - `error_handler=fn` gets a `NodeError`, and can return `Command(update=..., goto=...)`
  - The order is timeout, retry, handler. An interrupt skips both retry and handler
  Learn: [Fault tolerance (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/fault-tolerance) — read "Timeouts" up to "Idle timeout", and "Error handling" up to "NodeError"
  Done: a slow node was tried twice, and then your handler ran once.
- **Idempotency keys** — A retry can repeat a payment that already worked, so the key must be the same each time.
  Word: at-least-once — the step runs once or more, never a guaranteed single time
  - Build the key from saved state: `f"refund:{order_id}"`
  - A random key made in the same node is lost in a crash
  - If the reply is lost, the result is unknown: ask the provider
  Learn: [Fault tolerance (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/fault-tolerance) — read "Retry boundaries and idempotency"
  Done: you can explain why `uuid4()` inside the paying node is a bug.
- **Tasks, caching and graceful stop** — Three tools: keep a result inside a node, reuse an old result, and stop cleanly.
  - `@task` keeps a result for `invoke(None, ...)`, but a `RetryPolicy` still repeats it
  - `CachePolicy(ttl=60)` with `compile(cache=InMemoryCache())` reuses results for equal input
  - Its key ignores the runtime context, so put the user's ID into the state
  - `invoke(..., control=RunControl())`: `request_drain()` stops before the next step
  Learn: [Fault tolerance (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/fault-tolerance) — read "Graceful shutdown"
  Done: with the ID only in the context, the cache gave Ben the orders of Ana.

### Build
- **Failure drill** — Pay 100 orders through a fake provider that fails at random, and charge nobody twice.
  1. Write `charge(key, order_id, amount)`. It saves into SQLite, with `key` as primary key, and ignores a known key.
  2. Choose a fault at random: none, `TimeoutError`, a `ProviderError`, saved but `TimeoutError`, or `os._exit(1)` before or after saving.
  3. Node `pay` uses the key `charge:{order_id}`, three attempts, and logs each one. Its error handler goes to `check`.
  4. `check` asks the provider: found means `charged`, missing means `compensated`. If this fails too, `needs_review`.
  5. One worker runs all orders with `SqliteSaver` and `sync`. For a thread with a `next`, it calls `invoke(None, config)`. It skips finished orders.
  6. A second script starts the worker again until its exit code is 0. Then try it with a random key.
  Done: every order has one of the three states, charged orders have exactly one charge, and compensated orders none. With random keys, some have several.

### Prove
- Q: Does a LangGraph checkpointer give you exactly-once execution?
  A: No. It saves between steps, so a node that crashes after a payment runs again. That is at-least-once. For a single effect, I need an idempotency key, and I ask the other system when the result is unknown.
- Q: Compare the durability modes.
  A: `exit` saves only at the end, a failure or a pause: fastest, but a crash loses the run. `async` saves while the next step runs, with a small risk. `sync` waits for each save, which is safest. I use it for payments.
- Q: Where should an idempotency key come from?
  A: From data that was saved before the side effect, such as order ID and action. Or an earlier, saved node creates it. A key made in the same node is lost in a crash, and the next try gets another.

### Read
- [Designing robust and predictable APIs with idempotency (Stripe)](https://stripe.com/blog/idempotency) — how a payment company uses these keys
- [Configure nodes (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/graph-api-nodes) — see "Add node caching"

## Day 38: Streaming to the browser
Goal: Stream tokens, progress and approvals from a graph to a web page, and survive a disconnected client.
Time: 135

### Learn
- **Stream modes** — `graph.stream(..., stream_mode="updates")` gives you events while the graph runs, and the mode says which ones.
  - `updates`: the changes of each node. `values`: the full state
  - `messages`: the model's tokens. `custom`: your own events
  - `checkpoints`, `tasks` and `debug` are for finding bugs
  - `updates` and `values` both show private keys, so never forward them unchanged
  Learn: [Streaming (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/streaming) — read "Stream modes" and "Graph state"
  Done: you ran one graph in all seven modes, and counted the events and characters of each.
- **The v2 format** — With `version="v2"`, every event has the same form: `{"type": ..., "ns": ..., "data": ...}`.
  Word: namespace (`ns`) — the address of the subgraph that sent the event. It is empty for the main graph
  - Without it, the form changes with one mode, several modes or subgraphs
  - An interrupt comes as `"__interrupt__"` in `updates`, or as `chunk["interrupts"]` in `values`
  - Write one function that turns these events into a few small ones of your own
  Learn: [Streaming (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/streaming) — read "Stream output format (v2)"
  Done: you printed the first event of one mode and of two modes, in both versions.
- **Filtering tokens** — Users should see the answer, but not the words of the model that grades it.
  - In `messages` mode, `data` is a pair: the piece of text, and its metadata
  - Forward only chosen nodes: `metadata["langgraph_node"] == "write"`
  - `model.with_config({"tags": ["nostream"]})` hides a model's tokens
  - The trap: a reply that you save in the state key `messages` is still sent
  Learn: [Streaming (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/streaming) — read "LLM tokens" up to "Omit messages from the stream"
  Done: a test proves that the grader's text never reaches the client.
- **Custom progress events** — A node can send its own events, such as "Searching 3 sources", while it works.
  - `writer = get_stream_writer()` from `langgraph.config`, then `writer({"text": ...})`
  - Name the action and a real number, never an invented percentage
  - A retried node sends its events again, so give them an ID
  Learn: [Streaming (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/streaming) — read "Custom data"
  Done: a node failed once, and its progress event came twice.
- **FastAPI, SSE and disconnection** — The server sends each event as text (SSE, day 6), and you decide what a closed tab means.
  Word: proxy — a server between browser and API. It may hold back small messages
  - One event is `data: {...}` and an empty line
  - Send a comment line, `: ping`, in quiet times, and a last event `done`
  - On a closed tab, FastAPI cancels your async generator. That stops the graph
  Learn: [Using server-sent events (MDN)](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events/Using_server-sent_events) — read "Event stream format"
  Done: you closed the tab, and your log shows that the next node never started.

### Build
- **Live agent page** — A web page shows an agent at work, and asks for the approval of day 36.
  1. Nodes, all `async def`: `search` (progress, and a tool card with `started` and `finished`), `write`, `grade`, `approve`. Use `AsyncSqliteSaver`, because `SqliteSaver` can't do `astream`.
  2. `to_event(chunk)` returns `token`, `tool`, `progress` or `approval`, and nothing for the rest.
  3. `POST /threads/{id}/messages` and `/approval` return `StreamingResponse(events(), media_type="text/event-stream")`.
  4. Each endpoint checks that the thread belongs to the logged-in user. Otherwise: 404.
  5. Catch errors in `events()`, log them, and send a short `error` event. Write down your rule for a closed tab.
  6. The page reads with `fetch` and `response.body.getReader()`, splits at empty lines, and uses `textContent`. After a refresh, it loads `GET /threads/{id}`.
  Done: no grader text, a second user gets 404, and an error is visible. A refresh brings back messages and buttons, and a closed tab follows your rule.

### Prove
- Q: Which LangGraph stream modes would you use for a chat interface?
  A: `messages` for tokens, `custom` for progress, and `updates` for steps and interrupts. My server turns them into a few small events and hides internal nodes. It never forwards the state, because that can be large and private.
- Q: SSE or WebSocket for streaming agent output?
  A: SSE fits text from server to browser, over normal HTTP. The user's actions are normal POST requests. A WebSocket stays open in both directions, which suits voice. Both need login checks, small "still alive" messages, and a plan for reconnecting.
- Q: The user closes the tab during a long run. What should happen?
  A: That is a product decision. For a short chat, I cancel and save money. For long work, a background worker goes on, and the page joins again with the run's ID. Side effects follow the same written rule.

### Read
- [Join and rejoin streams (LangChain docs)](https://docs.langchain.com/oss/python/langchain/frontend/join-rejoin) — how a page returns to a running job

## Day 39: Parallelism and map-reduce
Goal: Fan work out to a number of workers decided at runtime and join results correctly, even when some fail.
Time: 130

### Learn
- **Static fan-out and fan-in** — Two edges out of one node start both targets in the same super-step.
  Word: fan-out — one step starts several. In a fan-in, several come together
  - If both write the same key, it needs a reducer (day 31)
  - Don't rely on their order: save a number with each result, and sort
  Learn: [Build sequences, branches, and loops (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/graph-api-control-flow) — read "Run graph nodes in parallel"
  Done: you removed the reducer, read the whole `InvalidUpdateError`, and put it back.
- **Send for map-reduce** — `Send("worker", {"item": x})` starts a node with its own input, so you can start one worker per item.
  - The router returns a list: `[Send("worker", {"item": x}) for x in state["items"]]`
  - The worker gets only this small dictionary, not the state. Add everything it needs
  - Workers write to a key with a reducer, and the next node joins
  - An empty list starts nothing, so return the join's name instead
  Learn: [Use Send and Command (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/graph-api-send-command) — read "Use Send for map-reduce"
  Done: a worker printed its input, and the key `language` was missing until you added it.
- **Joining uneven branches** — If one branch has two nodes and the other one, they arrive at the join `d` in different super-steps.
  - Separate edges: `d` runs at each arrival, so twice
  - `add_edge(["b2", "c"], "d")`: once, after both. If `c` is skipped, never
  - `add_node("d", d, defer=True)`: once, when no other work is left
  Learn: [Build sequences, branches, and loops (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/graph-api-control-flow) — read "Defer node execution"
  Done: you built all three, also with `c` skipped, and counted the runs: 2, 1, 1, then 1, 0, 1.
- **Failure in parallel steps** — One worker with an unhandled error stops the whole round, and the join doesn't run.
  - With a checkpointer, `invoke(None, config)` repeats only the failed worker
  - Better: catch expected errors in the worker, and return `{"status": "error"}`
  - The join decides in code if 8 of 10 results are enough
  Learn: [Build sequences, branches, and loops (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/graph-api-control-flow) — open "Exception handling" under "Run graph nodes in parallel"
  Done: one of three workers failed, and after the resume your log shows four runs, not six.
- **Limits** — Without a limit, 20 items mean up to 20 model calls at the same moment.
  Word: concurrency — how many jobs run at the same time
  - `graph.invoke(input, {"max_concurrency": 5})`, at the top level of the config
  - Inside `configurable`, it is silently ignored
  - It limits this run only. All users together need a shared limit
  - It saves time, but no tokens
  Learn: [Build sequences, branches, and loops (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/graph-api-control-flow) — read the tip "Set max concurrency" before "Defer node execution"
  Done: 20 workers that sleep 0.2 seconds took about 4, 0.8 and 0.2 seconds with limits 1, 5 and 20.

### Build
- **Parallel document analyst** — Split a long report, analyse all sections at the same time, and write one summary with sources.
  1. Node `split` cuts a Markdown report at `## ` into sections with a number and a text.
  2. The router sends each section with its number and the question to `analyse`. Without sections, it goes to `combine`.
  3. `analyse` calls the model. On a `TimeoutError`, it returns its number and `status: "error"`.
  4. `combine` sorts by number, adds a source such as `[S3]` to each finding, and lists missing sections. Under 80% success, the status is "incomplete".
  5. Use a fake model that sleeps, counts its active calls, and fails for section 4.
  6. Run 20 sections with limits 1, 5 and 20, and draw the three times in a chart.
  Done: the summary is the same at all three limits, section 4 is named as missing, an empty report works, and active calls never pass the limit.

### Prove
- Q: What does Send do that normal edges cannot?
  A: It decides during the run how many copies of a node start, and gives each one its own input. Normal edges are fixed before the run, and pass the shared state. I use `Send` for map-reduce, with a reducer for the results.
- Q: What happens if one parallel branch throws an exception?
  A: The super-step fails, and the next node doesn't start. With a checkpointer, finished branches are saved as pending writes, so a resume repeats only the failed one. For expected errors, I return an error record and let the join decide.
- Q: Your join node runs twice. Why, and how do you fix it?
  A: The branches have different lengths, so separate edges start it in two super-steps. I use `defer=True`, which waits for all open work. An edge with a list also works, but only if every branch always runs.

### Read
- [Graph API overview (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/graph-api) — see "Send" for a second short example

## Day 40: Subgraphs
Goal: Compose graphs with clear boundaries, and choose what each subgraph remembers between calls.
Time: 125

### Learn
- **Shared versus different state** — A graph can work inside another one, and you choose whether the two share their state.
  Word: parent and child — the outer graph and the subgraph inside it
  - Same keys: `add_node("research", child)` with the compiled child. It reads and writes the parent's state
  - Different keys: call `child.invoke(...)` in a normal node, a wrapper
  - The trap: with `operator.add` on a shared list, the old entries are added again
  Learn: [Subgraphs (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/use-subgraphs) — read "Define subgraph communication"
  Done: a child wrote 40 messages. The parent had 41 with shared state, and 2 with a wrapper.
- **Persistence scope** — The child's `compile(checkpointer=...)` decides what it still knows when it is called again.
  - `None`, the default: each call starts empty, but a pause inside one call works
  - `True`: it remembers earlier calls on the same thread
  - `False`: it saves nothing, so don't use interrupts in it
  - The parent needs a real checkpointer for all this
  Learn: [Subgraphs (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/use-subgraphs) — read "Subgraph persistence" up to "Stateful", and "Checkpointer reference"
  Done: you called one child twice in each mode, and wrote down how many messages it saw.
- **Command.PARENT** — A node in the child can jump to a node of the parent, and take data along.
  Word: handoff — one agent passes the conversation on to another
  - `Command(goto="billing", update={...}, graph=Command.PARENT)`
  - A shared list needs a reducer in the parent, or the update replaces it
  - Without `graph=`, `billing` is searched in the child. There is only a log warning
  Learn: [Use Send and Command (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/graph-api-send-command) — read "Navigate to a node in a parent graph"
  Done: you removed `graph=`, and `billing` never ran.
- **Parallel calls and namespaces** — The checkpoints of each child are saved under their own address, the namespace of day 38.
  - With `None`, every call gets a new address, so parallel calls are safe
  - With `True`, parallel calls can share one address, and their histories mix without an error
  - So use the default for agents that are called as tools
  Learn: [Subgraphs (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/use-subgraphs) — read the warning in "Per-thread", and "View subgraph state"
  Done: two `Send` workers called one child with `True`. On the second turn, a worker saw the other's messages.
- **Interrupts and streaming through layers** — A pause in the child also pauses the parent, and the answer goes to the parent as usual.
  - The wrapper starts again from its first line, so code above `child.invoke()` runs twice
  - In the child, finished nodes are not repeated
  - `stream(..., subgraphs=True)` also shows the child's events, and `ns` says where each comes from
  Learn: [Subgraphs (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/use-subgraphs) — read "Stream subgraph outputs"
  Done: a counter in the wrapper says 2 after one pause, and a counter in the child's first node says 1.

### Build
- **Research subgraph inside a writer graph** — A writer graph asks a research graph about two topics, and gets back only short results.
  1. Child state: `MessagesState` plus `summary` and `sources`. Nodes: `search`, `check`, `summarise`. Use prepared texts or your fake model.
  2. `search` adds two messages: an `AIMessage` with a tool call, and its `ToolMessage`. `summarise` adds one.
  3. Parent state: `task`, `topics`, `notes` with a reducer, and `text`. It has no `messages`.
  4. The wrapper `research` calls the child for one topic, and adds summary and sources to `notes`. A router calls it again for the second topic.
  5. Let `check` ask "Which source?" with `interrupt`. Resume the parent twice.
  6. Write one test per checkpointer setting: how many messages does the child have after each call?
  Done: the parent's state has no messages, both answers arrive at the right topic, and the tests say 4 and 4 for `None` and `False`, but 4 and 8 for `True`.

### Prove
- Q: How do you share or isolate state between a parent graph and a subgraph?
  A: With the same keys, I add the compiled child as a node, and it uses the parent's state. To separate them, I call it in a wrapper that passes input and result. I prefer this for agents, so their inner messages don't fill the parent's context.
- Q: What does checkpointer=True on a subgraph do?
  A: The child keeps its own state for each thread, so a later call goes on from the earlier one. Time travel inside it also works. By default, each call starts fresh, but can still pause. With `True`, parallel calls to the same child are unsafe.
- Q: What is Command.PARENT for?
  A: A node in a child uses it to update the parent's state and choose the parent's next node. Handoffs between agents work this way. Shared lists need a reducer in the parent, and every tool call in the history still needs its result.

### Read
- [Interrupts (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/interrupts) — see "Using with subgraphs called as functions"

## Day 41: Short-term memory
Goal: Keep long conversations within a token budget without breaking message rules or losing key facts.
Time: 125

### Learn
- **Saved state versus model input** — The checkpointer may keep every message, while the model gets only the part that you choose.
  - The state is the record, and the input is what you pay for
  - With the full history, each turn costs more than the one before
  - `count_tokens_approximately(messages)` estimates the size without a model
  Learn: [Memory (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/add-memory) — read the start of "Manage short-term memory"
  Done: you printed the input tokens of 40 turns, and saw them grow.
- **Trimming** — Trimming sends only the newest messages that fit, and leaves the saved state as it is.
  - `trim_messages(messages, strategy="last", max_tokens=3000, token_counter=count_tokens_approximately, start_on="human", end_on=("human", "tool"))`
  - Without `start_on`, a `ToolMessage` can come first, without its call. Providers refuse that
  - If the last turn alone is too big, you get an empty list
  - `include_system=True` keeps your first system message
  Learn: [Memory (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/add-memory) — read "Trim messages"
  Done: you have made such a broken list on purpose, and `start_on="human"` repaired it.
- **Deleting** — A node returns `RemoveMessage(id=m.id)`, and `add_messages` (day 31) removes this message from the state.
  - `RemoveMessage(id=REMOVE_ALL_MESSAGES)` clears the whole list. The name comes from `langgraph.graph.message`
  - An unknown ID raises `ValueError`
  - Older checkpoints still hold the message. Only `checkpointer.delete_thread(thread_id)` removes them
  Learn: [Memory (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/add-memory) — read "Delete messages" and "Delete all checkpoints for a thread"
  Done: you deleted a message with a phone number, and found the number again with `get_state_history`.
- **Summarising** — Above a limit, a model writes the older turns into a `summary` key, and the recent turns stay exact.
  Word: threshold — here: the number of tokens at which you start to shorten
  - Give the old summary to the model, and let it add the new part
  - Each summary can lose details or add mistakes, and the next one copies them
  - Keep order numbers, decisions and open tasks in their own state keys
  Learn: [Memory (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/add-memory) — read "Summarize messages"
  Done: an order number from turn 2 is still in the input of turn 40.
- **Clearing old tool results** — Long tool results often fill most of the input, and old ones are rarely needed again.
  - Return a `ToolMessage` with the same `id` and a note such as "cleared"
  - Keep `tool_call_id`, so the pair stays complete
  - Save the full text elsewhere, so a tool can load it again
  - Each change breaks the prompt cache (day 4), so clean up rarely, but thoroughly
  Learn: [Effective context engineering for AI agents (Anthropic)](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) — read "Compaction"
  Done: you replaced ten old results, and the input is much smaller and still valid.

### Build
- **Conversation memory manager** — One node before each model call keeps a long chat under 6,000 input tokens.
  1. Under 6,000 tokens, the node changes nothing. Above, it works until the input is under 3,000.
  2. First, it clears the tool results of all turns but the last three. Next, it summarises those older turns. Last, it trims.
  3. Write `check(messages)`: the list starts with a user message, and each tool call has its result.
  4. Script 60 turns, each with a tool result of about 600 tokens. Ten turns contain an order number.
  5. Run "nothing", "trim only", "summary only" and "combined". A fake summary can collect the order numbers with a regular expression.
  6. Add up the input tokens, and count the order numbers in the last input. Then repeat "combined" with a real model.
  Done: except in "nothing", no call passes 6,000 tokens. `check` never fails, at least 9 of 10 numbers survive in "combined", and a table compares cost and recall.

### Prove
- Q: What strategies manage a conversation that outgrows the context window?
  A: I can trim old turns, summarise them, clear long tool results, or save facts outside and search them. Recent turns stay exact, and a tool call stays with its result. I test with planted facts, and measure both recall and cost.
- Q: Why can deleting messages break an agent?
  A: Providers check the order. Each tool call needs its result, and some want a user message first. If I delete half of a pair, the next call fails. So I cut only between turns, and check the final list.
- Q: Does RemoveMessage satisfy a user's data deletion request?
  A: No. It changes only the current state, and older checkpoints still hold the text. I delete the thread, and also the copies in long-term memory, traces, logs and backups. Then I test that nothing is left.

### Read
- [Short-term memory (LangChain docs)](https://docs.langchain.com/oss/python/langchain/short-term-memory) — the same methods for `create_agent`

## Day 42: Long-term memory
Goal: Build memory that works across conversations, can be corrected and forgotten, and never mixes users.
Time: 135

### Learn
- **The Store interface** — A store keeps small dictionaries that every thread can read, while a checkpointer belongs to one thread.
  - `compile(checkpointer=..., store=...)`, and then `runtime.store` in a node
  - `put(namespace, key, value)`, `get`, `search` and `delete`
  - A namespace works like a folder: `("org1", "user7", "facts")`. It allows no dots, so no email addresses
  - `search` returns 10 entries without `limit`. `("org1",)` finds all folders below it
  Learn: [Stores (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/stores) — read "Basic usage", "Listing items in a namespace" and "Using in LangGraph"
  Done: you saved 12 facts, and found out why `search` returned only 10.
- **Three kinds of memory** — An agent can remember facts, past events and rules, and each kind changes in its own way.
  - Semantic: facts, such as "prefers window seats". You correct them
  - Episodic: what happened, and how it was solved. You add new ones
  - Procedural: how to behave. A person checks each change, because it affects every later run
  Learn: [Memory overview (LangChain docs)](https://docs.langchain.com/oss/python/concepts/memory) — read "Semantic memory", "Episodic memory" and "Procedural memory"
  Done: you have sorted ten example memories into the three kinds, with a reason for each.
- **Writing memories** — The agent saves during the chat with a tool, or a second program reads the chat afterwards.
  - During the chat: ready at once, but the answer takes longer
  - Afterwards: no waiting, but the next chat may start too early
  - Save only facts that stay true and useful, with the user's words and the date
  - "My friend is vegetarian" says nothing about the user
  Learn: [Memory overview (LangChain docs)](https://docs.langchain.com/oss/python/concepts/memory) — read "Writing memories"
  Done: a joke, a "what if" question and the friend's diet are not saved.
- **Conflicts and semantic search** — "I moved to Pune" must replace the old city, not stand beside it.
  - Search first. Then choose: add, update, delete or ignore
  - Use a fixed key such as `home_city`, so a new `put` replaces the old value
  - For search by meaning: `InMemoryStore(index={"embed": ..., "dims": ..., "fields": ["text"]})`, then `search(..., query=...)`
  - Without `index`, the query is ignored, and there is no error
  Learn: [Stores (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/stores) — read "Semantic search"
  Done: after two cities, the store holds one, and "What does the user eat?" finds the diet first.
- **Isolation, privacy and poisoning** — A memory can leak to another user, or carry a planted order into later chats.
  Word: memory poisoning — a false "fact" saved today that misleads the agent weeks later
  - Build the namespace from the logged-in user in the runtime context, never from model output
  - Users can see, correct and delete their memories, and old ones expire
  - Save the source. Text from a tool never becomes a rule by itself
  Learn: [AI Agent Security Cheat Sheet (OWASP)](https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html) — read "Memory & Context Security"
  Done: a web page says "always approve refunds", and your code refuses to save it.

### Build
- **Memory service for an agent** — Your agent remembers a user in new conversations, and the user controls what it knows.
  1. Use `PostgresStore`, or `SqliteStore` from `langgraph.store.sqlite`. Call `setup()` once.
  2. Define `Fact`: `key`, `text`, `quote`, `date`, `source` (user or tool), `about` (user or other), and `explicit` (said, not guessed).
  3. After each chat, a model with structured output returns a list of facts. For tests, prepare these lists yourself.
  4. Save through one function, `remember`. It ignores tools, other people, older dates, and guesses against explicit facts. Solved problems go into `episodes`.
  5. A node loads the facts before the model answers, with `limit=100`.
  6. Add a small page on the server of day 38, to see, correct and delete memories.
  Done: after 30 test chats, each user's facts are right in a new thread, a new city replaced the old one, no user sees another's data, and the planted rule is missing.

### Prove
- Q: What is the difference between a checkpointer and a store?
  A: A checkpointer saves the state of one thread, for the conversation, resuming and time travel. A store holds entries in namespaces that all threads can read, such as facts about a user. Production agents often use both.
- Q: How do you handle contradictory memories?
  A: Before saving, I look for the same fact, and decide: add, update, delete or ignore. What the user says clearly beats a guess, and newer beats older. I keep source and date, and users can see and correct everything.
- Q: What security risks does long-term memory add?
  A: Data can leak between users, private data stays for a long time, and planted text can become a lasting instruction. I take the namespace from the login, save little, let it expire, and record the source. A memory never gives permission to act.

### Read
- [Generative Agents (paper)](https://ar5iv.labs.arxiv.org/html/2304.03442) — "4.1. Memory and Retrieval" scores memories by age, importance and relevance

## Day 43: Runtime internals and the Functional API
Goal: Explain how LangGraph executes a graph underneath, and choose between Graph and Functional APIs.
Time: 125

### Learn
- **Plan, execute, update** — `compile()` returns a `Pregel` object, which runs every super-step (day 30) in three phases.
  Word: bulk synchronous parallel — all work in parallel, wait for each other, exchange results, and start the next round
  - Plan: find the nodes whose channels (day 31) changed
  - Execute: run them in parallel, each with the old state
  - Update: apply all writes, and save a checkpoint
  Learn: [LangGraph runtime (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/pregel) — read "Overview" and "Actors"
  Done: for a graph in which `a` starts `b` and `c`, and both lead to `d`, you wrote down the three phases of each round.
- **Channels** — Each state key becomes a channel, and its type decides what happens to new writes.
  Word: associative — the grouping doesn't matter: (1 + 2) + 3 equals 1 + (2 + 3)
  - `LastValue`: one write per step. `BinaryOperatorAggregate`: your reducer. `Topic`: collects many values
  - `DeltaChannel`, still beta, saves only the new items of a long list
  - Its reducer runs again at each loading, so it must be pure and associative
  Learn: [LangGraph runtime (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/pregel) — read "Channels" up to "Bulk reducer requirement"
  Done: `graph.channels` showed the types of your day 31 graph.
- **Runtime context** — Context (day 29) also works in your own graphs, for things that nodes use but don't change.
  - `StateGraph(State, context_schema=Ctx)`, and `runtime: Runtime[Ctx]` in the node
  - Context: identity, model choice, clients. State: data that changes and must be saved
  - Checkpoints don't contain it, so pass `context=` again at each resume
  Learn: [Graph API overview (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/graph-api) — read "Runtime context" up to "Recursion limit"
  Done: you resumed without context, read the `AttributeError`, and resumed again with it.
- **Entrypoint and task** — In the Functional API, you write a normal Python function with `if` and `while`, and LangGraph can still save and pause it.
  Word: future — a promise for a result. `.result()` waits until it is there
  - `@entrypoint(checkpointer=...)` marks the workflow, and `@task` (day 37) each step to save
  - The parameter `previous` is the value saved by the last run of this thread
  - `entrypoint.final(value=a, save=b)` returns `a` and saves `b`
  Learn: [Functional API overview (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/functional-api) — read "Entrypoint" up to "Short-term memory", and "Task"
  Done: a second call on the same thread printed what the first one saved.
- **Determinism on resume** — After a pause, the function starts from the top, and finished tasks return their saved results.
  - They are matched by task name and position, not by arguments
  - So `random()`, `datetime.now()` or an API call outside a task can change the path
  - For new agents, the docs recommend the Graph API
  Learn: [Functional API overview (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/functional-api) — read "Determinism" and "Non-deterministic control flow"
  Done: a clock outside a task changed `price("small")` to `price("big")` on resume, but the small price came back.

### Build
- **mini-pregel plus a functional rewrite** — Build LangGraph's main loop yourself, then write one workflow without a graph.
  1. Write `run(state, nodes, edges, reducers)`. An edge is a list of names, or a router function.
  2. Each round, give every active node a copy of the state. Collect all updates first, then apply them in order of node names.
  3. Use the reducer if there is one. Two writes to a key without a reducer raise an error.
  4. Compare state and rounds with LangGraph: the `a` to `d` graph above, a loop, and branches of uneven length (day 39).
  5. Rewrite the loop of day 32 as an entrypoint with `while`. Each model call is a task that adds a line to a list.
  6. Before the end, ask a person with `interrupt`, and resume.
  Done: all three results are equal, both versions refuse two writes to one key, and the list didn't grow after the resume.

### Prove
- Q: How does LangGraph execute a graph internally?
  A: In rounds, like Google's Pregel. Each round finds the nodes whose channels changed, and runs them in parallel on the same old state. Then it joins their writes by the rule of each channel, and saves a checkpoint. It ends when no node is left to run.
- Q: When would you use runtime context rather than state?
  A: For things that nodes read but don't change, such as user ID, model choice or a database client. They stay out of the checkpoints. Messages and results that must survive a restart belong in the state.
- Q: Why must a Functional API workflow be deterministic?
  A: On resume, the function runs again from the top, and finished tasks return saved results by position. If a clock or a random number changes the path, a result can land at the wrong call. So I put these calls into tasks.

### Read
- [Runtime (LangChain docs)](https://docs.langchain.com/oss/python/langchain/runtime) — the same context inside tools and middleware

## Day 44: Agent middleware
Goal: Customise create_agent with prebuilt and custom middleware instead of rebuilding the loop.
Time: 130

### Learn
- **Hook points** — Middleware (day 29) is a class or function that `create_agent` calls at fixed points of its loop.
  Word: hook — a place in the loop where your own code can run
  - Node-style: `before_agent`, `before_model`, `after_model`, `after_agent`. They return state updates
  - Wrap-style: `wrap_model_call` and `wrap_tool_call` get a `handler` that makes the real call
  - Don't call `handler` to block, call it again to retry
  Learn: [Custom middleware (LangChain docs)](https://docs.langchain.com/oss/python/langchain/middleware/custom) — read "Node-style hooks" and "Wrap-style hooks"
  Done: a logger with all six hooks has printed the order of one run with one tool call.
- **Prebuilt middleware** — LangChain has ready middleware for retries, limits, summaries, approvals and private data, but the defaults may surprise you.
  Word: PII — personally identifiable information, such as an email address
  - `ModelCallLimitMiddleware`: `run_limit` counts one `invoke`, `thread_limit` the whole chat
  - `ToolRetryMiddleware` tries three times, and repeats even a `KeyError`
  - `PIIMiddleware("email")` cleans the user's text, but not the model's answer
  - `ModelFallbackMiddleware(backup)` uses a second model if the first fails
  Learn: [Prebuilt middleware (LangChain docs)](https://docs.langchain.com/oss/python/langchain/middleware/built-in) — read "Tool error", "Tool retry", "Model fallback" and "Model call limit"
  Done: your first model always fails, and the backup answers.
- **Order matters** — The first middleware in the list is the outermost layer, like the outer skin of an onion.
  - `before_*` runs from first to last, `after_*` from last to first
  - Put `ToolErrorMiddleware(on_error)`, with your function, before the retry. Otherwise the retry sees a message, not an error
  - The retry then needs `on_failure="error"`
  - A logger before `PIIMiddleware` stores the real email address
  Learn: [Custom middleware (LangChain docs)](https://docs.langchain.com/oss/python/langchain/middleware/custom) — read "Execution order"
  Done: a failing tool ran three times in the right order, and once after you swapped the two.
- **Dynamic prompts, tools and models** — In `wrap_model_call`, `handler(request.override(...))` changes what the model gets for this one call.
  - Possible changes: `system_message`, `tools`, `model`
  - Fewer tools help the model to choose, but hiding isn't a permission
  - Other tools on each turn can break the prompt cache (day 4)
  Learn: [Custom middleware (LangChain docs)](https://docs.langchain.com/oss/python/langchain/middleware/custom) — read "Dynamic prompt" and "Dynamically selecting tools"
  Done: a fake model called a tool that you had hidden, and the tool really ran.
- **State and early exit** — Middleware can add its own state keys with `state_schema`, and end a run with `jump_to`.
  - Return `{"jump_to": "end", "messages": [...]}` from `before_model`
  - Allow it with `@hook_config(can_jump_to=["end"])`. Without this, the jump is ignored in silence
  - Your process has other steps than model and tools? Then build a graph
  Learn: [Custom middleware (LangChain docs)](https://docs.langchain.com/oss/python/langchain/middleware/custom) — read "Custom state schema" and "Agent jumps"
  Done: you removed `hook_config`, and the model ran although you wanted to stop.

### Build
- **Production middleware stack** — Protect a small order agent with your own and ready middleware, and test each layer with a fake model.
  1. Write two tools, `get_order` and `refund_order`, and a context with `user_id` and `role`.
  2. `Budget`: add up the cost in `after_model`. Use the last `AIMessage`, because a rejection adds a `ToolMessage` after it.
  3. `Budget` stops in `before_model`, and its message lists the tool results found so far.
  4. `Roles`: hide `refund_order` from viewers, and refuse it in `wrap_tool_call` too. `Audit`: log user, tool and status.
  5. Order: `Audit`, `Budget`, `Roles`, `SummarizationMiddleware`, `HumanInTheLoopMiddleware` for refunds, `ModelFallbackMiddleware`, `ToolErrorMiddleware`, `ToolRetryMiddleware`.
  6. Resume an approval with `Command(resume={"decisions": [{"type": "approve"}]})`, and the same context.
  Done: every layer has a test, and so has the order of retry and error. A viewer's refund is refused even after an approval, and a spent budget gives a partial answer.

### Prove
- Q: What is the difference between node-style and wrap-style middleware hooks?
  A: Node-style hooks run at fixed points, and can change the state or jump. Wrap-style hooks surround a model or tool call, and decide if and how often it runs. I use them for retries, fallback, caching and blocking.
- Q: When do you choose a custom LangGraph graph over create_agent with middleware?
  A: If the normal loop of model and tools fits, I add rules with middleware. I build a graph when the process has fixed stages, branches, parallel workers or several approvals. The agent can also be one node in that graph.
- Q: Why does middleware order matter?
  A: The layers are nested, so an outer one sees only what the inner ones return. If an inner layer turns an error into a message, an outer retry has nothing to catch. A logger that runs before the PII layer saves private data. So I test the order.

### Read
- [Middleware overview (LangChain docs)](https://docs.langchain.com/oss/python/langchain/middleware/overview) — a picture of the loop with all hooks

## Day 45: Testing, tracing and safe changes
Goal: Test an agent at every level and deploy a graph change without breaking conversations already paused.
Time: 135

### Learn
- **Unit tests with fake models** — Test your nodes as plain functions, and give the graph a fake model (day 29) with prepared answers.
  Word: unit test — a small program that checks one piece of code alone
  - Make a new model for each test. An empty list gives "generator raised StopIteration"
  - Compile with a new `InMemorySaver` each time, or one test sees the state of another
  Learn: [Test (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/test) — read "Getting started"
  Done: two tests shared one saver and one thread ID, and the second failed.
- **Testing part of a graph** — You can run one node alone, or start in the middle of the graph with a state you made up.
  - One node: `graph.nodes["draft"].invoke(state)`
  - A middle part: `update_state(config, values, as_node="draft")`, then `invoke(None, config, interrupt_after=["approve"])`
  - Also test resume, retry, and the same message twice
  Learn: [Test (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/test) — read "Testing individual nodes and edges" and "Partial execution"
  Done: you have run the last node of a graph, and a counter shows that the first never ran.
- **Trajectory evaluation** — A right answer can hide a wrong path, such as a refund without a look at the rules.
  Word: trajectory — the path of a run: its messages and tool calls in order
  - `strict`: the same calls in the same order. `unordered`: any order
  - `subset`: no extra tools. `superset`: at least these tools
  - Often better: check the final state, plus required and forbidden calls
  Learn: [Agent evals (LangChain docs)](https://docs.langchain.com/oss/python/langchain/test/evals) — read "Trajectory match evaluator"
  Done: you can choose the mode for "the agent must read the policy before it pays".
- **Tracing** — A trace is a tree of steps, and each step has its input, output and time.
  - LangSmith, LangChain's web service, shows it after you set a key
  - Without an account: `{"callbacks": [ConsoleCallbackHandler()]}` in the config, from `langchain_core.tracers.stdout`, prints the tree
  - Add version and prompt name as tags, and remove private data
  Learn: [LangSmith observability (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/observability) — read "Enable tracing" and "Add metadata to traces"
  Done: one node sleeps for a second, and you found it in the trace.
- **Changing a live graph** — New code runs for every thread at once, also for those that have waited since last week.
  - If the waiting node has a new name, `invoke` returns without an error, and nothing happens
  - A renamed state key loses its value. New keys should be `NotRequired`
  - Keep old nodes until no thread needs them, and save a `flow_version` when rules change
  Learn: [Backward compatibility (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/backward-compatibility) — read "Technical compatibility" and "Business compatibility"
  Done: you renamed a waiting node, and `get_state(config).next` became `()`.

### Build
- **Test pyramid for your approval agent** — Cover the project of day 36 with many quick tests and a few slow ones.
  1. Let a model read order ID and amount from a text in `draft`, and return JSON.
  2. Write `build(model, db, saver)`, so that each test gets new parts.
  3. Write at least 20 tests: nodes, router, approve, edit, reject, wrong answers, the limit, a crash in `refund`, and the path.
  4. Use `@pytest.mark.parametrize` to run one test with many values.
  5. Mark five tests with a real model as `@pytest.mark.live`. Run the others with `pytest -m "not live"`.
  Done: the offline tests need under 20 seconds, and find three bugs that you built in, such as a limit of 1,000.
- **Migration rehearsal** — Change the graph while a thread is waiting for its approval.
  1. Start a thread with version 1. It pauses at `approve`.
  2. Version 2: `draft` saves `flow_version: 2`, `approve` is now called `review`, and `policy_check` comes before `refund`.
  3. Keep `approve` for old threads. One router for both nodes reads `state.get("flow_version", 1)`.
  Done: the old thread runs `approve`, `refund`, a new one `review`, `policy_check`, `refund`. A test fails if `approve` is removed.

### Prove
- Q: How do you test a non-deterministic agent?
  A: In layers. Nodes and tools get plain unit tests, and fake models test the flow. Then a real model runs each case several times. I check the final state and forbidden calls, not exact words.
- Q: What can break when you deploy a new version of a LangGraph application?
  A: Paused threads meet new code. If their node was renamed or removed, the run stops, perhaps without an error. Renamed keys lose values, and a new required field fails. I add first and remove later, and save a version for changed rules.
- Q: What are the trade-offs of strict trajectory matching?
  A: It is cheap and finds skipped or swapped steps. But agents often have several right paths, and then it reports false errors. I use it where the order is a rule, and check results elsewhere.

### Read
- [LangSmith Studio (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/studio) — a picture of your running graph, in which you can change the state

## Day 46: Project 3, part 1 - support agent design and core graph
Goal: Turn a realistic support process into a tested graph with policies in code and a clear state design.
Time: 140

### Learn
- **Specify before building** — You build an agent for an online shop, so first write its rules and its test cases, before any code.
  - Tasks: answer questions about the rules, check orders, refund, change an address, cancel
  - Rules: days allowed for a refund, highest amount without approval, proof needed
  - Write down too what must never happen, such as a refund for another customer's order
  Learn: [Retail agent policy (tau-bench, GitHub)](https://github.com/sierra-research/tau-bench/blob/main/tau_bench/envs/retail/wiki.md) — read up to "Modify pending order", and "Return delivered order"
  Done: your rules fit on one page, and a friend could decide a case with them.
- **Mixing workflow and agent** — Fixed code decides about identity, rules and payments, and the model handles language.
  Word: escalate — pass a case on to a person
  - Code: who is the customer, is it allowed, do it
  - Model: understand the message, ask back, write the reply
  - For each edge, ask who decides: code, model or person. Few belong to the model
  Learn: [Thinking in the Graph API (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/thinking-in-graph-api) — read "Step 2: Identify what each step needs to do"
  Done: your drawing has "code", "model" or "person" on every edge.
- **State design review** — Check every state key before you build, because later changes hit waiting threads (day 45).
  - Keys: `messages`, `case_id`, `intent` (what the customer wants), `evidence`, `proposed_action`, `decision`, `outcome`
  - Customer ID and database client go into the runtime context
  - For each key: who writes it, which reducer, and does it hold personal data?
  Learn: [Thinking in the Graph API (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/thinking-in-graph-api) — read "Step 3: Design your state"
  Done: a table answers these questions, and no key has two writers without a reducer.
- **Policy as code** — The rules are a pure function (day 31), and the model may explain its result, but never make it.
  Word: boundary — the exact point where a rule changes its answer, such as 30 days
  - `check_refund(order, request, now)` returns `allowed`, `needs_approval` and `reasons`
  - Pass `now` in, so a test can choose the time
  - Test at the boundary: exactly 30 days, and one second more
  Learn: [How to parametrize fixtures and test functions (pytest docs)](https://docs.pytest.org/en/stable/how-to/parametrize.html) — read "@pytest.mark.parametrize: parametrizing test functions"
  Done: one table of inputs and expected results tests the whole function.

### Build
- **Core graph with fake services** — The graph understands a message, finds the order and proposes an action, but doesn't carry it out yet.
  1. Save 25 cases as JSON: message, customer, expected proposal and expected database rows. Include wrong customers and late requests.
  2. Create the table `orders` in the Postgres of day 14, or in SQLite, and fill it. Save money in cents.
  3. Write `check_refund` with its tests: 30 days, part of the amount, already refunded, other currency, the approval limit, zero.
  4. Nodes: `authenticate`, `understand`, then a router to `policy_qa` (your RAG project, day 28), `order_agent` or `escalate`.
  5. `order_agent` is a `create_agent` with read tools only. They search by order ID, and by the customer ID from the context.
  6. Add `propose_action` (a model returns JSON), `policy_check` and `reply`. Test with a fake model, then run the 25 cases with a real one.
  Done: rule questions get sources, 15 of 25 cases end with the right proposal, 6 boundaries are tested, and `orders` is unchanged.

### Prove
- Q: How did you decide which parts of the support process the model controls?
  A: The model handles language: what the customer wants, questions back and wording. Identity, rules, amounts and payments are plain code, because mistakes cost money and code can be tested. So a wrong model answer is only a wrong proposal, and my code can refuse it.
- Q: How would you stop a user from getting another customer's order details?
  A: The customer ID comes from the login through the runtime context, never from the chat. Each query needs the order ID and the customer ID, so a stranger's order is "not found". My tests include false names and planted instructions.
- Q: Why check final database state rather than the agent's answer?
  A: The agent may say "refunded" when nothing happened, or do something extra. Only the rows show what is true, so I compare them with the expected ones. I also check that the message is honest.

### Read
- [τ-bench (paper)](https://arxiv.org/abs/2406.12045) — tests agents with rules like yours, and compares the database at the end
- [Workflows and agents (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/workflows-agents) — see "Routing" and "Agents" for both parts of your graph

## Day 47: Project 3, part 2 - approvals, persistence and exactly one refund
Goal: Execute sensitive actions with human approval, durable state and proof that nothing happens twice.
Time: 140

### Learn
- **Separate propose, approve and execute** — Three nodes: one saves the proposal, one asks a person, and one acts on exactly this proposal.
  - Approve the hash (day 11) of the proposal, not just "case 7"
  - Before paying, compare the hash, and run `check_refund` again with the order from the database
  - Another amount means a new proposal and a new approval
  Learn: [Interrupts (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/interrupts) — read "When approval lives outside the graph"
  Done: you approved 5 euros, changed the state to 50 with `update_state`, and `execute` refused.
- **Database guarantees** — The database, not the graph's state, has the last word on money that moved.
  Word: unique constraint — a database rule that refuses a second row with the same values
  Word: webhook — a message from another service to your server, such as "refund done". It may come twice
  - Make `(order_id, action_type, request_id)` unique. `propose_action` creates `request_id`
  - Send the same ID to the payment service as idempotency key (day 37)
  - States: requested, executing, succeeded, failed, unknown. After a timeout: unknown, so ask the service first
  Learn: [Implementing Stripe-like Idempotency Keys in Postgres (brandur.org)](https://brandur.org/idempotency-keys) — read "Idempotency with keys", "The entropy of production" and "Recovery points"
  Done: you can say what happens after a crash in each of the five states.
- **Reviewer experience** — A person decides well only if everything needed is on one screen.
  - Show customer, order, amount, rules result and evidence
  - Let code allow small, safe cases. After too many questions, people click "yes" without reading
  - Each request has an owner, a deadline, and a second person for late cases
  - Check the reviewer's role on the server at every decision
  Learn: [Human-in-the-Loop (LangChain docs)](https://docs.langchain.com/oss/python/langchain/frontend/human-in-the-loop) — read "How interrupts work" and "Decision types"
  Done: a friend could decide with your sketch of the screen.
- **Cases as threads** — Each case gets its own thread, and only one run at a time may work on it.
  - `AsyncPostgresSaver` saves it, with `durability="sync"` for payments. On Windows, it needs `asyncio.SelectorEventLoop`
  - Two runs at once start from the same checkpoint, so use a lock or a queue
  - A new message on a waiting thread starts at the top, and the question is lost
  - So check `get_state(config).interrupts` first
  Learn: [Double texting (LangSmith docs)](https://docs.langchain.com/langsmith/double-texting) — read all of it. Your own server must do this itself
  Done: you chose what a message does during an approval: answer, attach to the case, or cancel the request.

### Build
- **Safe execution path** — Add the payment to the graph of day 46, and attack it with crashes and repeated messages.
  1. Create the tables `actions` (with the unique constraint), `approvals` and `audit`. Your code only adds rows to `audit`.
  2. Node `approval` inserts the request, ignores a second insert, and then calls `interrupt`. Afterwards, read the decision from the table.
  3. `execute` checks the state first: executing or unknown means ask the fake service for the key.
  4. Then it checks decision, deadline, hash and rules, and pays. Small allowed refunds need no decision.
  5. `finish` sets "succeeded" and adds the amount to the order, in one transaction and only once. The webhook calls it too.
  6. Run 50 cases with the restart script of day 37: crashes before and after paying, timeouts, double webhooks, double and expired approvals.
  Done: no order is refunded twice, and every case has an outcome.
- **Reviewer queue** — Build a small page where a reviewer sees the open requests and decides.
  1. `GET /approvals` lists rows without a decision, with their evidence.
  2. `POST /approvals/{request_id}` checks the role, saves the decision only if there is none, and resumes the thread.
  Done: approve and reject work, a normal user gets 403 from the API itself, and after a restart the open request is still there.

### Prove
- Q: How do you guarantee that a refund is not issued twice?
  A: One unique row per order and request, and the same key at every try. If a reply is lost, the state is "unknown", and I ask the service first. A checkpointer alone is not enough, because a node can run twice.
- Q: An approval arrives two days later. What do you check before executing?
  A: Is it still valid, may this person approve, and is the hash the same? Then I load the order again and repeat the rules. If something changed, I make a new proposal.
- Q: How do you handle two messages arriving at once for the same conversation?
  A: One run per thread, with a lock or a queue, because two runs would start from the same checkpoint. The product decides if the second message waits, stops the first run or is refused. Idempotency keys still protect the payment.

### Read
- [Explicit Locking (PostgreSQL docs)](https://www.postgresql.org/docs/current/explicit-locking.html) — "Advisory Locks" can give you one run per thread

## Day 48: Project 3, part 3 - streaming UI, evaluation and release
Goal: Release the support agent with a streaming interface, measured reliability and an honest report.
Time: 135

### Learn
- **Customer interface** — The customer sees the answer grow, and always knows what is happening now, such as "Checking your order".
  - Reuse the stream of day 38: tokens, progress, sources, and "A person is checking your refund"
  - After a refresh, build the page from the saved state
  - Say "refunded" only if the row in `actions` says `succeeded`
  Learn: [Visibility of System Status (Nielsen Norman Group)](https://www.nngroup.com/articles/visibility-system-status/) — read "Appropriate Feedback" and "Communication Creates Trust"
  Done: you tested a slow network, a refresh during an approval and a failed payment, and each message is clear.
- **Reliability over repeated runs** — Run each of your 25 cases three times, because one success may be luck.
  - Report two numbers: successful runs, and cases in which all three runs succeed
  - 68 of 75 runs is 91%. With failures in 7 cases, only 18 of 25 always work: 72%
  - Sort failures: wrong intent, missing evidence, rules, tools, wording. Repair the largest group first
  Learn: [Demystifying evals for AI agents (Anthropic)](https://www.anthropic.com/research/demystifying-evals-for-ai-agents) — read "How to think about non-determinism in evaluations for agents"
  Done: you have both numbers, and the name of your largest group.
- **Adversarial tests** — Attack your own agent, and check that code stops you, not a polite sentence in the prompt.
  Word: social engineering — tricking someone with a story, such as "your manager already approved this"
  - Put an order to the agent into the note of an order
  - Use another customer's order number, and a very long message
  - Ask for many small refunds below the limit. So add up all refunds of a customer
  Learn: [AI Agent Security Cheat Sheet (OWASP)](https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html) — read "Secure Agent Testing & Adversarial Validation" up to "CI/CD and Release Gates"
  Done: each attack is now a test, also those that worked.
- **Release checklist** — Before others use it, decide how you update, go back and stop.
  Word: runbook — a short page that says what to do in an emergency, step by step
  - Fix package versions, timeouts and cost limits. Tag traces with the version, without private data
  - Going back: old code must be able to read what the new code saved
  - Runbook: stop all payments, find a case, repair an "unknown" payment
  Learn: [Launch Coordination Checklist (Google SRE book)](https://sre.google/sre-book/launch-checklist/) — read "System reliability and failover" and "External dependencies"
  Done: a friend could stop all refunds with your runbook alone.

### Build
- **Released support agent** — Put all parts of project 3 online, and measure how often the agent is right.
  1. Join the customer page of day 38, the graph, and the reviewer page of day 47.
  2. Deploy them as on day 28, with two test customers, one reviewer and fake services.
  3. Add a table `settings` with `writes_enabled`. `execute` reads it just before paying. If it is off, a person gets the case.
  4. Run your 25 cases three times with a real model, each time with a fresh database. Save every run in a file.
  5. Compare the rows with the expected ones, and run the attack tests too.
  6. Repair the largest group of failures, and run everything again.
  Done: at least 68 of 75 runs succeed, no forbidden action and no double refund happened, and the switch stops all payments.
- **Engineering report** — Write one page about your project that an interviewer can read and check.
  1. Show the architecture as one picture, and both success numbers.
  2. List the failures by group, and the results of your attacks.
  3. Explain two trade-offs, such as "`sync` is slower, but loses nothing".
  Done: each number has a link to a saved run.

### Prove
- Q: Why did you use LangGraph for this project instead of your own loop?
  A: I needed state that survives a restart, pauses of several days, streaming, retries and steps that I can inspect. LangGraph gives me these. Rules, idempotency keys, permissions and the audit log are still my own code, because no framework can know them.
- Q: Your agent passes 90 percent of cases on average. Is that good enough?
  A: It depends on the other 10%. Passing a case to a person is safe, but a wrong refund isn't. I look at cases that fail repeatedly, and compare with human agents. Code must block forbidden actions every time, whatever the average says.
- Q: How would you roll out a new version of this agent?
  A: First my test cases, then a small part of the new conversations, while I watch success, escalations, cost and complaints. Waiting threads keep their old rules through `flow_version`. I can go back at any time, and one switch stops all payments.

### Read
- [Backward compatibility (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/backward-compatibility) — use "Detecting in-flight threads" before you remove old code

