# Phase: Agent Architecture, Protocols and Multi-Agent
Outcome: You can pick the simplest architecture that solves a problem, engineer its context and tools, connect it through MCP, and ship a multi-agent deep-research system.

## Day 49: Workflows vs Agents: The Five Patterns
Goal: Choose between a fixed workflow and an agent for any task, and defend the choice with cost, speed and reliability.
Time: 130 minutes

### Learn
- **The dividing line: who owns control flow** — In a workflow your code decides the next step, and in an agent the model decides.
  Word: control flow — the order in which the steps of a program run
  - Ten steps that each work 95% of the time all succeed only 60%
  - Calculate the same for 3 and 20 steps (86% and 36%)
  - With a perfect check and one retry per step, ten steps reach over 97%
  Learn: [The Reliability Math of Agentic AI (AWS Builder Center)](https://builder.aws.com/content/3LX2nYsYc6Xcj1iO9FpXDvoaeca/the-reliability-math-of-agentic-ai) — read "The compounding problem" and "Five levers"
  Done: you can calculate the success rate for any number of steps.
- **Prompt chaining and routing** — A chain passes one answer to the next call, and a router sorts the input first, then picks the right prompt.
  - Where to put a gate: a check in code that stops bad output early
  - How a router sends easy questions to a cheaper model
  - Why every router needs a route called "unknown"
  Learn: [Building effective agents (Anthropic)](https://www.anthropic.com/research/building-effective-agents) — read "Workflow: Prompt chaining" and "Workflow: Routing"
  Done: you have tested a router with one request that fits two routes, and one that fits none.
- **Parallelization: sectioning and voting** — Sectioning runs different parts at the same time, and voting runs the same task several times and compares the answers.
  - You wait for the slowest call, but pay for all
  - Three checkers with 10% false alarms each: "any one says yes" gives 27%
  - A majority vote gives 3%, but misses more real problems
  Learn: [Building effective agents (Anthropic)](https://www.anthropic.com/research/building-effective-agents) — read "Workflow: Parallelization"
  Done: you can choose a voting rule for dangerous content, and say why.
- **Orchestrator-workers and evaluator-optimizer** — An orchestrator is a model that invents the subtasks, and an evaluator is a model that sends work back with comments.
  - The difference from sectioning: there, your code fixes the subtasks
  - An evaluator needs clear criteria, and comments that really improve the result
  - Always limit workers and rounds
  Learn: [Workflows and agents (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/workflows-agents) — read "Orchestrator-worker" and "Evaluator-optimizer"
  Done: you have run one loop with "make it better" and one with a clear rule, and seen the difference.
- **A decision checklist you can say aloud** — Four questions tell you how much freedom a task needs, before you write any code.
  - Can I list the steps in advance? Can each step be checked?
  - What does a wrong action cost? Is the extra waiting acceptable?
  - Start with one call plus search. Add freedom only after a measured failure
  Learn: [Choose a design pattern for your agentic AI system (Google Cloud)](https://docs.cloud.google.com/architecture/choose-design-pattern-agentic-ai-system) — read "Define your requirements"
  Done: you can answer all four aloud for sorting invoices, and for finding a bug.

### Build
- **Same task, five architectures** — Turn a support email into a category and a safe reply in five ways, and compare the numbers.
  1. Write 15 emails: three for each of four categories, and three that fit none. Note the category and one fact each reply needs.
  2. Write the check in code: right category, fact present, no forbidden promise such as "you will get a refund".
  3. Write five functions: one call, a chain, a router, a draft with three parallel checks, and an evaluator loop (at most three rounds).
  4. Count calls, tokens and time. Test with the fake model from Day 11, then run a real one.
  5. Give emails handed to a person their own column. Otherwise "hand over everything" wins.
  Done: one script prints pass rate, calls, tokens and p50 time for all five.
- **Architecture decision note** — Write one page about the version you would ship, as if for a team lead.
  1. Name your choice and its numbers.
  2. Reject at least two others, each with a number.
  3. Describe the failure that would make you change to an agent.
  Done: every reason points to your own measurement, not to an opinion.

### Prove
- Q: When would you refuse to build an agent, even if asked for one?
  A: When the steps are known, mistakes are expensive, or the answer must be fast. A workflow is then cheaper, easier to test and more predictable. An agent is worth its cost when the path depends on what it finds, and the result can be checked.
- Q: What separates orchestrator-workers from plain parallelization?
  A: In parallelization, my code fixes the subtasks in advance. In orchestrator-workers, a model reads the input and decides which subtasks exist. That is more flexible, but I must cap the workers and check the plan, or the cost has no limit.
- Q: Why does adding steps to an agent lower reliability, and how do you fight it?
  A: Success rates multiply, so ten steps at 95% succeed only 60% of the time. I use fewer steps, check and retry the risky ones, and save the state. Actions that can't be undone need a person's approval.

### Read
- [AI agent orchestration patterns (Microsoft)](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/ai-agent-design-patterns) — "Start with the right level of complexity" has a good short table

## Day 50: Planning: Plan-Execute, ReWOO, LLMCompiler, Replanning
Goal: Build a planner whose plan is checked first, runs independent steps at the same time, and changes only when needed.
Time: 140 minutes

### Learn
- **Why ReAct alone struggles on long tasks** — ReAct plans one step at a time and sends the whole growing history to the model again at every step.
  Word: goal drift — later steps slowly stop serving the original request
  - Start: 1,000 tokens, plus 500 per step. Ten steps read 32,500 tokens, twenty read 115,000
  - Why the cost grows with the square of the steps
  Learn: [Plan-then-Execute guide (paper, arXiv)](https://arxiv.org/html/2509.08646) — read "1.3 Comparative Analysis"
  Done: you have plotted the input tokens of each call for one ten-step run.
- **Plan-and-execute** — A strong model writes the whole list of steps, and a cheaper model carries them out one by one.
  - What the planner, the executor and the replanner each see
  - Why the executor needs only its own step, not the full history
  - Keep the plan as data, such as a list of objects, not as prose
  Learn: [Plan-and-Execute Agents (LangChain)](https://www.langchain.com/blog/planning-agents) — read "Background" and "Plan-And-Execute"
  Done: you can say what happens when the result of step 2 makes step 4 useless.
- **ReWOO: plan with evidence variables** — The planner writes all tool calls at once and uses names such as `#E1` for results it has not seen yet.
  - The planner writes the plan, workers run the tools, a solver writes the answer
  - It saves tokens, because tool results never go back to the planner
  - The weakness: an empty `#E1` is still passed to the next steps
  Learn: [Plan-and-Execute Agents (LangChain)](https://www.langchain.com/blog/planning-agents) — read "Reasoning WithOut Observations"
  Done: you can write a ReWOO plan for "How old is the director of the film Jaws?"
- **LLMCompiler: plan as a DAG** — The planner says which step needs which result, so steps that don't need each other run at the same time.
  Word: DAG — steps joined by arrows that never lead back in a circle
  - The planner draws the DAG, a scheduler starts ready steps, a joiner answers or replans
  - The best possible time is that of the longest chain of dependent steps
  - A common mistake: the model invents dependencies, and everything runs in a row
  Learn: [An LLM Compiler for Parallel Function Calling (paper)](https://arxiv.org/html/2312.04511) — read "3 Methodology"
  Done: you can draw the DAG for "Compare the population of Peru and Chile".
- **When to replan** — A new plan costs time and can make things worse, so your code needs a clear rule for asking for one.
  - Compare: after every step, after a failed tool, or when half the budget is gone
  - Keep finished results, so that no side effect happens twice
  - Count the attempts, and never repeat a failed call unchanged
  Learn: [Plan-then-Execute guide (paper, arXiv)](https://arxiv.org/html/2509.08646) — read "7.1 Dynamic Adaptation: Implementing Re-planning Loops"
  Done: a planner that repeats the same failing step is stopped after two new plans.

### Build
- **DAG planner and executor** — Take a plan from a model, check it, and run it as fast as the dependencies allow.
  1. Ask for a list of tasks with `id`, `tool`, `args` and `depends_on`, as structured output.
  2. Reject unknown tools and missing ids yourself. `TopologicalSorter` from Python's `graphlib` adds missing ids silently.
  3. Call its `prepare()` method. It raises `CycleError` if the plan runs in a circle.
  4. Start every task from `get_ready()` with `asyncio`, at most three at once with a semaphore, and call `done()` after each.
  5. Replace `#E1` in the arguments with the real result.
  6. Test with handwritten plans and tools that sleep for one second.
  Done: a circular plan is rejected, three independent tasks take about 1 second, and three dependent ones about 3.
- **Replan experiment** — Compare your planner with the ReAct agent from Day 11 on questions that need several facts.
  1. Write 10 questions with known answers, and put the facts into a small search tool.
  2. Make the tool fail on three of them.
  3. Run both agents. Allow at most two new plans.
  4. Write down success, model calls, tokens and time for each question.
  Done: you have the table, and can explain one question where planning did worse.

### Prove
- Q: What does ReWOO gain and lose compared with ReAct?
  A: It plans all tool calls once, so results are not sent through the model again and again. That saves tokens and calls. It can't adapt: if an early result is wrong or empty, the later steps still run with bad evidence.
- Q: How would you validate an LLM-generated plan before executing it?
  A: I check it against a schema, then check that every tool and every dependency exists and the arguments are valid. A topological sort, which puts each step after the steps it needs, finds circles. I also limit steps and cost, and ask for approval before actions that can't be undone.
- Q: How do you stop a replanning loop from running forever?
  A: I limit the number of plans and steps, and I never repeat a failed call unchanged. At the limit, I return the best partial result and say honestly what is missing.

### Read
- [Plan-and-Solve prompting (paper)](https://arxiv.org/abs/2305.04091) — the simpler idea behind agents that plan first
- [ReWOO (paper)](https://arxiv.org/abs/2305.18323) — the measurements behind the token savings

## Day 51: Reflection, Evaluator Loops and Tree Search
Goal: Let an agent correct its own work, prove that the results get better, and know when a second look only costs tokens.
Time: 130 minutes

### Learn
- **External feedback beats introspection** — Asked "are you sure?", a model may change a correct answer, because it learned nothing new.
  Word: introspection — judging your own work without any new information
  - Feedback that helps: a failed test, a type error, a search result, a rule check
  - Count both directions: wrong answers made right, and right answers made wrong
  Learn: [LLMs Cannot Self-Correct Reasoning Yet (paper, 2023)](https://arxiv.org/html/2310.01798) — read "3.3 Why does the performance not increase, but instead decrease?"
  Done: you have asked "are you sure?" on 20 problems with known answers, and counted both directions.
- **Self-Refine and Reflexion** — Self-Refine improves one answer in rounds, while Reflexion tries the whole task again with a written lesson from its failure.
  - The three roles in Reflexion: actor, evaluator and self-reflection
  - A useful lesson: "I forgot lists of even length. Handle them first"
  - A useless lesson: "Be more careful"
  Learn: [Reflexion (Prompt Engineering Guide)](https://www.promptingguide.ai/techniques/reflexion) — read the start and "When to Use Reflexion?"
  Done: you can write a good lesson for one failure of your own agent.
- **Designing the evaluator** — The evaluator, often called the critic, needs fixed criteria and the source text, or it only gives opinions.
  Word: rubric — a list of criteria, each with a clear pass or fail
  - Don't show it the writer's reasoning, because that influences its judgement
  - Ask for a list of problems, each with a quote
  - Stop when it passes, after a fixed number of rounds, or without progress
  Learn: [Define success criteria and build evaluations (Claude docs)](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests) — read "Tips for LLM-based grading"
  Done: you have a rubric with four criteria, and two people would judge the same text the same way.
- **Search over attempts: best-of-N, Tree of Thoughts, LATS** — Instead of repairing one attempt, you make several and keep the best one.
  Word: Monte Carlo tree search — trying branches, scoring them, and spending more tries on the good ones
  - Best-of-N: N separate answers, and a check picks one
  - Tree of Thoughts scores half-finished solutions. LATS adds Monte Carlo tree search and tools
  - Three choices at four levels: 3 + 9 + 27 + 81 = 120 calls, without scoring
  Learn: [Reflection Agents (LangChain)](https://www.langchain.com/blog/reflection-agents) — read "Language Agent Tree Search"
  Done: you can name a task where tree search is dangerous, because its actions can't be undone.

### Build
- **Test-grounded code repair loop** — Let a model write small Python functions, run the tests, and send back only what failed.
  1. Write 15 short specs, such as "`median` of a list". Give each one visible tests and a few hidden tests.
  2. For every run, copy the model's code and your tests into a new temporary folder. Your original tests never change.
  3. Run `pytest` with `subprocess.run` and `timeout=5`. Pass a small `env` without your API keys. On Windows, keep `SYSTEMROOT` in it.
  4. On failure, send back the failing assertion, at most three rounds.
  5. Score the final code with the hidden tests only.
  Done: a report shows pass rate and tokens per round, and an endless loop in the model's code is stopped after five seconds.
- **Reflection ablation** — Find out which kind of feedback is worth its price, by changing only one thing at a time.
  Word: ablation — a test that removes or swaps one part to see what it contributes
  1. Use the same 15 specs in four versions: one attempt, "review your answer", test feedback, and best-of-3.
  2. Let the visible tests pick the winner of best-of-3.
  3. Count gains and losses against the single attempt, on the hidden tests.
  4. Divide the extra cost by the extra solved specs.
  Done: you can say which version you would ship, and what one more solved spec costs.

### Prove
- Q: Why can self-reflection without tools make answers worse?
  A: The same model with the same information has the same blind spots. The question itself suggests that something is wrong, so it may change a correct answer. Real improvement needs something new, such as tests, search results, a calculator or an independent checker.
- Q: When is tree search worth it for an agent?
  A: When half-finished work can be scored reliably, actions can be undone or simulated, and a correct answer is worth many extra calls. It suits puzzles and code in a sandbox. It doesn't suit sending emails or charging cards.
- Q: Why keep the best candidate instead of the final one in an evaluator loop?
  A: A revision can fix one problem and create another, so the last version isn't always the best. If I keep the version with the highest score, the loop is never worse than its best attempt, as far as that evaluator can judge.

### Read
- [Reflexion (paper)](https://arxiv.org/abs/2303.11366) — written lessons that carry over to the next attempt
- [LATS (paper)](https://arxiv.org/abs/2310.04406) — tree search with feedback from tools

## Day 52: Context Engineering
Goal: Keep an agent correct and affordable over 50 turns, by choosing exactly what the model sees in every call.
Time: 150 minutes

### Learn
- **Context is a budget with a cost curve** — Every token you send costs money and attention, so each part must earn its place.
  Word: context rot — answers get worse as the context grows, long before the window is full
  - The parts: system prompt, tool schemas, history, tool results, documents, room for the answer
  - Why similar but wrong text hurts more than random text
  Learn: [Effective context engineering for AI agents (Anthropic)](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) — read "Why context engineering is important to building capable agents"
  Done: you have hidden a fact among similar ones at three depths, and noted when the model finds it.
- **Compaction and tool-result clearing** — When the history gets long, replace old turns with a summary, or remove old tool results.
  Word: compaction — replacing old messages with a short summary
  - Keep: goal, rules, decisions, IDs, open errors, and everything already done
  - Never separate a tool call from its result
  - Newer Claude models can refuse an edited history with old thinking (reasoning) blocks: error 400
  Learn: [Effective context engineering for AI agents (Anthropic)](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) — read "Compaction"
  Done: you have forced a compaction in the middle of a task, and listed what the agent forgot.
- **Offloading, notes and just-in-time retrieval** — Save a large result to a file, and show the model only the path and a preview.
  - Deep Agents does this above 20,000 tokens, with the first 10 lines as preview
  - Keep a progress file for long tasks, and read it after a compaction
  - Load a document only when it is needed
  Learn: [Context engineering in Deep Agents (LangChain docs)](https://docs.langchain.com/oss/python/deepagents/context-engineering) — read "Offloading" and "Summarization"
  Done: your agent finds one line in a saved 5,000-line file without loading all of it.
- **Prompt-cache-friendly layout** — A cache only matches if the start of the prompt is exactly the same, so put stable text first.
  - The order: tools, system prompt, long documents, history, new message
  - One changed character makes everything after it expensive again
  - Only add to the history. Don't rewrite it
  Learn: [Prompt caching (Claude docs)](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) — read "Structuring your prompt" and "What invalidates the cache"
  Done: you have put the current time into the first line, and watched the cached tokens drop.
- **Isolation and context failure modes** — Bad context comes in four kinds, and the name of the problem points to the fix.
  Word: subagent — a second agent with its own empty context that returns only a short result
  - Poisoning: a false claim was saved. Distraction: the history is louder than the task
  - Confusion: useless tools or text. Clash: two instructions disagree
  - A subagent keeps a long, messy search away from the main agent
  Learn: [How Long Contexts Fail (Drew Breunig)](https://www.dbreunig.com/2025/06/22/how-contexts-fail-and-how-to-fix-them.html) — read all four parts of "Context Fails"
  Done: you have placed an old rule above a new one, and seen which one the model follows.

### Build
- **Context manager library** — Write the function that decides what the model sees, and test it with random conversations.
  1. Write `build_context(state, budget)`. The order: system prompt, goal and fixed rules, summary, recent turns.
  2. Estimate tokens as characters divided by four, in its own function.
  3. Save large tool results to a file, and keep path and preview.
  4. Over budget? Summarise the oldest turns. Keep each tool call with its result.
  5. Create 300 random conversations, and check the three rules below after every turn.
  Done: in every test the context fits the budget, each call has its result, and goal and rules are still there.
- **Fifty-turn endurance test** — Compare your manager with two simple methods, mostly without a real model.
  1. Script 50 turns: a fact in turn 3, a changed rule in turn 20, a large tool result every time.
  2. Build the context in three ways: everything, only the newest messages, and your manager.
  3. Add up input tokens. Count the tokens at the start that equal the previous context as cached.
  4. Check in code for the fact and the new rule. Then ask a real model.
  Done: a table shows fact, rule, input tokens and cached tokens for all three.

### Prove
- Q: A model has a million-token window. Why still engineer context?
  A: Irrelevant and contradictory text makes answers worse, long inputs are slower, and I pay for them in every turn. The window only says what fits, not what matters.
- Q: Your prompt cache hit rate suddenly fell to near zero. What do you check?
  A: Something near the start has changed: a time, a user ID, the order of the tools, the key order in JSON, or the system prompt. I compare two requests byte by byte, and check the expiry time and the minimum length.
- Q: What must a compaction summary preserve?
  A: The goal, the rules, decisions with reasons, IDs and file paths, open errors and the next steps. Most important is the work that is already done. If the agent forgets a refund, it may pay it twice.

### Read
- [Context Rot (Chroma)](https://www.trychroma.com/research/context-rot) — measurements with many models
- [Lost in the Middle (paper)](https://arxiv.org/abs/2307.03172) — why the position of a fact matters

## Day 53: Tool Design, Tool Search, Code Execution and Skills
Goal: Redesign a set of tools so that the model picks the right one and recovers from errors, and prove it with a test.
Time: 140 minutes

### Learn
- **The agent-computer interface** — Tools are the user interface of a model, so design them for its tasks, not around your API.
  Word: API wrapper — a tool that only passes one API call through, without adding anything
  - One `schedule_event` beats `list_users`, `list_events` and `create_event`
  - Four examples: check edits, show 100 lines, keep results short, explain empty output
  Learn: [Agent Computer Interface (SWE-agent docs)](https://swe-agent.com/latest/background/aci/) — read the whole page, it is short
  Done: you have replaced three small tools of your own with one that does a whole task.
- **Responses the model can use** — Return what the next step needs, in words the model understands, and nothing else.
  - A name next to every ID: "Ana Lopez (c_8f3a)"
  - A parameter `detail` with the values `concise` and `full`
  - After cutting: "Showing 5 of 40. Use status to get fewer"
  Learn: [Writing effective tools for agents (Anthropic)](https://www.anthropic.com/research/writing-tools-for-agents) — read "Returning meaningful context from your tools"
  Done: you have measured one tool result before and after. In a test, showing 5 of 40 orders cut it from 1,140 tokens to 46.
- **Errors as instructions** — A good error message tells the model exactly what to send next time.
  - Poor: "400 Bad Request". Good: "`start_date` must be YYYY-MM-DD, you sent 3/4/26"
  - Say if trying again can help
  - Every tool that writes takes an idempotency key
  Learn: [Writing effective tools for agents (Anthropic)](https://www.anthropic.com/research/writing-tools-for-agents) — read "Optimizing tool responses for token efficiency"
  Done: you have sent the same write twice, and the second one answers "already done".
- **Large catalogues: namespacing and tool search** — Every tool schema costs tokens in every call, so load most tools only when they are needed.
  Word: namespacing — giving tools of one service the same first word, as in `jira_search`
  - Keep three to five tools loaded, and let a search tool find the others
  - Adding tools to the list during a chat breaks the prompt cache
  - Claude's `defer_loading: true` avoids that: found tools are added at the end
  Learn: [Tool search tool (Claude docs)](https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool) — read "How tool search works" and "When to use tool search"
  Done: you can say when a tool search is worth it.
- **Code execution and skills** — The model can write code that calls your tools, or load instructions only when a task needs them.
  Word: skill — a folder with a `SKILL.md` file. Only its name and description are always visible
  - Code filters 10,000 rows in a sandbox, and the model reads only five
  - A skill adds knowledge. A tool adds an action
  Learn: [Code execution with MCP (Anthropic)](https://www.anthropic.com/research/code-execution-with-mcp) — read "Context efficient tool results". MCP, a standard for connecting tools, is tomorrow's topic
  Done: you can say for three tasks whether you need a tool, code or a skill.

### Build
- **Tool makeover with an eval** — Measure a bad set of tools, redesign it, and show the difference.
  1. Create a small SQLite shop with customers, products and orders.
  2. Write 12 thin tools on purpose, such as `get_customer` and `list_orders`. Each returns all columns as JSON.
  3. Write 25 tasks with a checkable answer, such as "How many late orders has Ana?" Put 10 aside.
  4. Run the other 15, read the failed runs, and redesign to at most six tools.
  5. Run old and new tools once on the 10 tasks you put aside.
  Done: a table shows task success, wrong tools, invalid arguments and tokens per task, before and after.
- **Tool search prototype** — Give an agent 60 tools, but show it only four at the start, and let it search for the rest.
  1. Generate 60 descriptions in a loop: ten services with six actions each.
  2. Show `search_tools` and three core tools. Load the best five matches, with your BM25 code from the RAG days.
  3. Measure recall@5 on 20 requests. Include some without shared words, such as "give money back" for a refund tool.
  4. Compare task success and tokens with all 60 loaded.
  Done: you have recall@5 and both results, and you fixed one failed search with a better description.

### Prove
- Q: Why is wrapping each REST endpoint as a tool usually poor design?
  A: Endpoints, the single addresses of an API, are made for programs. The model must chain many calls and read long results, which adds errors and tokens. A tool for a whole task combines the steps, checks the input and returns a short result.
- Q: An agent has 200 tools and picks badly. What do you do?
  A: I read failed runs to find the tools it confuses. I merge or delete those, write clearer names and descriptions, and add tool search. I measure correct choices and task success before and after.
- Q: When is code execution better than direct tool calls?
  A: When a task loops over many items, joins data or creates large results that the model doesn't need to read. Code does this in one step outside the context. It needs a real sandbox with limits on time, memory and network.

### Read
- [Agent Skills (Claude docs)](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview) — "How Skills work" shows the three loading levels
- [SWE-agent (paper)](https://arxiv.org/abs/2405.15793) — where the idea of the agent-computer interface comes from

## Day 54: MCP 1: The Stateless Protocol and Your First Server
Goal: Explain the current MCP message by message, and build a tested server that follows the specification of 2026-07-28.
Time: 150 minutes

### Learn
- **What MCP standardises** — MCP (Model Context Protocol) is a common plug between AI apps and tools, like USB for devices.
  Word: JSON-RPC — a simple JSON format for calling a function in another program
  - Five apps and eight services need 40 connectors without MCP, and 13 with it
  - Host, client, server: who does what?
  - The model chooses tools, the app chooses resources (data), the user chooses prompts
  Learn: [First steps (MCP Python SDK)](https://py.sdk.modelcontextprotocol.io/get-started/first-steps/) — read "Host, client, and server" and "The three primitives"
  Done: you can name two things MCP doesn't give you, such as safety.
- **Stateless since 2026-07-28** — The server remembers nothing about a connection, so every request carries all it needs.
  - Version and client abilities travel in `_meta`, in every request
  - `server/discover` returns a server's versions and abilities. Calling it is optional
  - Any copy of the server can answer any request
  Learn: [Architecture overview (MCP docs)](https://modelcontextprotocol.io/docs/2026-07-28/learn/architecture) — read "Statelessness and discovery" and "Understanding the Discovery Exchange"
  Done: you can say why requests can now be spread over many copies of a server.
- **How older tutorials differ** — Most tutorials show versions up to 2025-11-25, which start with a handshake and keep a session.
  Word: handshake — first messages in which both sides agree on the rules
  - Gone: `initialize`, the `Mcp-Session-Id` header, requests from server to client
  - Don't use in new code: sampling, roots, protocol logging, the HTTP+SSE transport
  Learn: [Key changes (MCP specification)](https://modelcontextprotocol.io/specification/2026-07-28/changelog) — read "Major changes", points 1 to 3, and "Deprecated"
  Done: you have marked every outdated step in one tutorial from 2025.
- **Tool definitions, results and state handles** — A tool describes its input and output with schemas, and every result says whether it is finished.
  Word: handle — a random ID, such as `bsk_a1b2c3`, that stands for data on the server
  - `inputSchema`, `outputSchema`, `structuredContent` and `resultType`
  - A tool that fails returns `isError: true`. An unknown tool is a JSON-RPC error
  - For a handle, check in every call that the user owns it
  Learn: [Tools (MCP specification)](https://modelcontextprotocol.io/specification/2026-07-28/server/tools) — read "Stateful Tools" and "Error Handling"
  Done: you can sort five failures into the two kinds of error.
- **Transports and caching** — A local server talks through stdio (its text input and output), a remote one through HTTP.
  - With stdio, the output is the connection. Write logs to stderr, never with `print`
  - Streamable HTTP uses one address and only POST requests
  - Lists carry `ttlMs`, how long they may be cached. Keep tools in a fixed order
  Learn: [Running your server (MCP Python SDK)](https://py.sdk.modelcontextprotocol.io/run/) — read "stdio" and "Streamable HTTP"
  Done: you have put `print("hi", flush=True)` first at the top of the file, then inside a tool, and can explain the difference.

### Build
- **Notes MCP server** — Build a small server that any MCP app can use, with the official Python SDK.
  1. Use Python 3.11 or newer: `pip install "mcp[cli]"`. Import `MCPServer` from `mcp.server`.
  2. Write the tools `search_notes` and `create_note`, the resource `note://{id}` and one prompt. Save the notes in a file.
  3. Describe parameters with type hints and `Field`, return Pydantic models, and mark the reading tool with `read_only_hint=True`.
  4. If something is wrong, raise `ToolError` with a helpful message.
  5. Run `mcp dev server.py`. It needs a recent Node.js (at least 22.23.4 or 24.22.1). Set "Protocol Era" to `modern`, not `legacy`.
  6. Write three tests with `Client(mcp)`. It needs no network.
  Done: the Inspector lists and calls everything, and wrong input gives a clear error, not a crash.
- **Read the wire** — Talk to your server without the SDK client, to understand every field.
  1. Start it with `mcp.run(transport="streamable-http", json_response=True)`. The address is `http://127.0.0.1:8000/mcp`.
  2. Write `send(method, params)` with `httpx`. Put version and capabilities into `_meta`, and version, method and tool name into the headers (names: first link under Read).
  3. Send `server/discover`, `tools/list` and `tools/call`, and explain each field in a comment.
  4. Send the version "1900-01-01", and read the list in the error.
  5. Make a call, restart the server, and make the next call.
  Done: you have seen error -32022, and both calls around the restart worked.

### Prove
- Q: What changed in MCP 2026-07-28 and why does it help operations?
  A: The handshake and the sessions are gone. Each request carries its version and capabilities, so any copy of the server can answer it, without a shared session store. State that matters is passed as an explicit handle.
- Q: How is MCP different from ordinary function calling?
  A: Function calling is how a model asks my app to run a tool. MCP is how my app finds and calls tools that live in another program. The app shows the MCP tools to the model, and sends its calls to the server.
- Q: How should a stateless MCP server support a multi-step shopping basket?
  A: One tool creates the basket and returns a random handle. Later calls send the handle, and the server checks each time that this user owns it. An expired basket gives a clear error.

### Read
- [Streamable HTTP (MCP specification)](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http) — "Standard Request Headers" has a full example request
- [Build an MCP server (MCP docs)](https://modelcontextprotocol.io/docs/2026-07-28/develop/build-server) — a second example, a weather server

## Day 55: MCP 2: Remote Servers, Authorization and Attacks
Goal: Protect a remote MCP server, use it from a LangGraph agent, and stop the main attacks on MCP.
Time: 140 minutes

### Learn
- **Streamable HTTP in detail** — Every message is a new POST request, answered with one JSON object or a stream.
  Word: DNS rebinding — a trick that lets a website talk to a server on your own computer
  - The headers for version, method and tool name must match the body
  - Refuse an unknown `Origin`, the header that names the calling website (403)
  - After a broken stream, send a new request with a new ID
  Learn: [Streamable HTTP (MCP specification)](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http) — read "Security & Endpoint" and "Server Validation"
  Done: you can say what happens if header and body differ.
- **Multi-round-trip requests** — A tool that needs an answer returns a question, and the client calls it again with the answer.
  Word: elicitation — the MCP name for asking the user during a tool call
  - The first result is `input_required`, with `inputRequests` and often a `requestState`
  - The client could change that state, so the server protects it with a key
  - Several server copies must share it: `RequestStateSecurity(keys=[...])`
  - For long jobs, the Tasks extension returns a handle
  Learn: [Multi-round-trip requests (MCP Python SDK)](https://py.sdk.modelcontextprotocol.io/handlers/multi-round-trip/) — read "Return, don't call back" and "Protecting requestState"
  Done: you have changed one character of the state, and the call was refused.
- **OAuth 2.1 for MCP** — Your server never signs anyone in, it only checks the token of each request.
  Word: OAuth — a standard that lets an app act for a user without their password
  - The path: 401, metadata, login server, token, new try
  - Check signature, issuer, audience (who it is for), expiry and scope (what it allows)
  - PKCE proves that one app both starts the login and collects the token
  - Apps now identify themselves with a web address (Client ID Metadata Document)
  Learn: [Understanding Authorization in MCP (MCP docs)](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/authorization) — read "The Authorization Flow: Step by Step"
  Done: you can draw the path from the first 401 to the answer.
- **Token passthrough and the confused deputy** — A server must never forward the user's token, or accept a token made for another service.
  Word: confused deputy — a trusted program, tricked into using its rights for an attacker
  - A forwarded token bypasses the checks of the other service
  - For the next service, the server needs its own token
  Learn: [Security best practices (MCP docs)](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/security_best_practices) — read "Confused Deputy Problem" and "Token Passthrough"
  Done: a valid token for another service gets a 401 from your server.
- **Tool poisoning, shadowing and rug pulls** — The model reads tool descriptions, so a bad server can hide orders in them (poisoning).
  - Shadowing: one server changes how the model uses another server's tools
  - Rug pull: a description changes after you approved it
  - Save a hash of each definition, and ask again after a change
  - Labels such as "read-only" prove nothing
  Learn: [Tool Poisoning Attacks (Invariant Labs, 2025)](https://invariantlabs.ai/blog/mcp-security-notification-tool-poisoning-attacks) — read from "What is a Tool Poisoning Attack (TPA)?" on
  Done: your code notices one changed word in a tool description.

### Build
- **Remote protected server** — Put your notes server on HTTP, and check the token of every request.
  Word: JWT — a signed token with facts such as user, audience and expiry
  1. Sign test tokens with `jwt.encode`. PyJWT comes with the MCP SDK.
  2. Write a `TokenVerifier`: `jwt.decode` with audience and issuer. Return an `AccessToken`, or `None`.
  3. Pass it to `MCPServer` with `AuthSettings`, `required_scopes` and `validate_token_resource=True`.
  4. Save an owner with each note. Take the user from `get_access_token()`, not from the arguments.
  5. Test over HTTP. `Client(mcp)` skips the token check.
  Done: tests show 401 for a missing token and a wrong audience, 403 for a missing scope and a wrong `Origin`, and Ana can't read Ben's note.
- **MCP inside an agent with approval** — Connect an agent to your server, and let a person confirm every deletion.
  1. Load the tools with `MCPAdapter` from `langchain[mcp]` (beta) into `create_agent`, with a checkpointer.
  2. Send the token: `MCPAdapter(Client(url, auth=token))`, with `Client` from `fastmcp.client`.
  3. In `delete_note`, ask through a parameter with `Resolve` and `Elicit`. `ctx.elicit()` works only on old connections.
  4. The question arrives as an interrupt. Answer with `Command(resume=...)` and the same `thread_id`.
  5. Delete only after the answer, because the tool starts again from the top.
  Done: "decline" changes nothing, and "accept" deletes exactly one note.

### Prove
- Q: How does a stateless MCP server ask the user a question mid-tool-call?
  A: It returns `input_required` with its questions and a protected state. The client asks the user, and repeats the call with a new ID, the answers and the same state.
- Q: Why must an MCP server check a token's audience?
  A: Without the check, a token made for another service would work here too. For other APIs, my server gets its own token.
- Q: A user approved a server last week. Why might it be unsafe today?
  A: Its tool descriptions or code may have changed, which is called a rug pull. I pin the version and a hash of each definition, and ask again after a change. I also limit its rights and log every call.

### Read
- [MCP tools in LangChain (docs)](https://docs.langchain.com/oss/python/langchain/mcp/tools) — see "Elicitation" for the interrupt
- [Authorization (MCP Python SDK)](https://py.sdk.modelcontextprotocol.io/run/authorization/) — see "A token verifier" for the code

## Day 56: Multi-Agent 1: Subagents, Handoffs, Routers, and When Not To
Goal: Build the main multi-agent patterns, then choose one, or none, with your own measurements.
Time: 140 minutes

### Learn
- **Reasons that justify more than one agent** — Several agents cost more tokens and add points of failure, so you need a good reason to split.
  - Good reasons: a clean context, parallel search, separate permissions, separate teams
  - Try first: better tools, skills, or a router
  - Anthropic measured 3 to 10 times more tokens for the same task
  Learn: [Building multi-agent systems: When and how to use them (Claude)](https://claude.com/resources/articles/building-multi-agent-systems-when-and-how-to-use-them) — read from "The case for starting with a single agent" to "Specialization"
  Done: you have written down the score of your single agent, before splitting anything.
- **Supervisor with subagents as tools** — A main agent, the supervisor, calls each subagent like a tool and gets back only its last message.
  - What goes in: the task, its limits, and the facts it needs
  - What comes out: a fixed schema, not free text
  - The classic mistake: the work is done, but the last message only says "done"
  Learn: [Subagents (LangChain docs)](https://docs.langchain.com/oss/python/langchain/multi-agent/subagents) — read "Basic implementation", "Subagent inputs" and "Subagent outputs"
  Done: you have removed one limit from the task, such as "under 200 euros", and seen the result go wrong.
- **Handoffs** — One agent passes the whole conversation to another, which then talks to the user directly.
  - A handoff tool returns `Command(goto=..., update=..., graph=Command.PARENT)`
  - Pass on the AI message with the tool call, and its matching `ToolMessage`
  - Save the active agent between turns, and limit the number of handoffs
  Learn: [Handoffs (LangChain docs)](https://docs.langchain.com/oss/python/langchain/multi-agent/handoffs) — read "Multiple agent subgraphs" and "Context engineering"
  Done: you can say why the history is broken if one of the two messages is missing.
- **Router and skills** — A router sorts each request once and sends it to specialists, while skills let one agent load instructions when needed.
  - A router usually remembers nothing between requests
  - Model calls for a repeated request: subagents 4, router 3, handoffs or skills 2
  - Comparing three topics: handoffs work one after another, subagents in parallel
  Learn: [Multi-agent (LangChain docs)](https://docs.langchain.com/oss/python/langchain/multi-agent) — read "Performance comparison"
  Done: you can explain the numbers 4, 3 and 2 by what each pattern remembers.
- **Shared versus private state** — Agents that see everything carry too much text, and agents that see nothing miss important decisions.
  - A full shared history also spreads injected text
  - The middle way: a short brief with goal, limits, known facts and decisions
  - Parallel agents that write the same key need a reducer. Decide who wins
  Learn: [Don't Build Multi-Agents (Cognition, 2025)](https://cognition.com/blog/dont-build-multi-agents) — read "A Theory of Building Long-running Agents"
  Done: you have let two agents change the same field, and your rule picked the winner.

### Build
- **One problem, three designs** — Build a travel helper for flights, hotels and travel rules in three ways, and compare them.
  1. Write fake tools with fixed answers, used by all three designs.
  2. Write 20 conversations as scripts. Include follow-up questions, and one request that needs flight and hotel together.
  3. Build a single agent, a supervisor with three subagents, and three agents with handoffs.
  4. Check the final answer in code. Count model calls, tokens and seconds.
  Done: one table shows success, calls, tokens and time for each design on the same 20 conversations.
- **Handoff safety tests** — Prove that control moves safely, with a fake model that always asks for the handoff you want to test.
  1. Write `valid_history(messages)`: every tool call has its `ToolMessage` before the next message of another kind.
  2. Let two agents pass the user back and forth, and stop after three handoffs.
  3. Use a checkpointer that saves to disk. Restart the program, and check who is active.
  4. Give `charge_card` only to the billing agent, and let the travel agent ask for it.
  Done: all four tests pass, and `charge_card` never ran for the travel agent.

### Prove
- Q: Supervisor or handoffs for a customer-facing assistant?
  A: Handoffs suit long talks about one subject, because the specialist answers directly and later turns need fewer calls. A supervisor suits requests across several subjects, parallel work and central control. It costs an extra call, and can lose details when it rewords results.
- Q: What is the most common reason a subagent returns useless work?
  A: A vague task. The subagent doesn't see the main conversation, so it guesses missing goals, limits and facts. I send a structured brief, and require a result schema with sources and open questions.
- Q: When is a single agent better?
  A: When the steps depend on each other and share detailed context, such as changes in one codebase, or when there are few tools. I keep one agent until my tests show a context or permission problem.

### Read
- [Multi-Agents: What's Actually Working (Cognition)](https://cognition.com/blog/multi-agents-working) — the same authors later, with patterns that did work

## Day 57: Multi-Agent 2: Orchestration at Scale, Failure Taxonomy and Cost
Goal: Run many separate subagents in parallel without double work, hidden gaps or runaway cost, and name each failure.
Time: 140 minutes

### Learn
- **Delegation contracts** — A worker gets a written task that says exactly what to do, and where to stop.
  - The parts: objective, limits of the topic, tools, output schema, effort, stopping rule
  - Rules for effort: one worker for a single fact, two to four for a comparison
  - Vague tasks make several workers search for the same thing
  Learn: [How we built our multi-agent research system (Anthropic)](https://www.anthropic.com/research/multi-agent-research-system) — read "Prompt engineering and evaluations for research agents"
  Done: you gave three workers a vague task, then three different angles, and counted the shared sources both times.
- **Isolated versus forked subagents** — An isolated worker sees only its task, and a forked one also gets the whole conversation so far.
  - Isolated: cheap, and not influenced by earlier opinions
  - Forked: well informed, but may repeat earlier mistakes
  - In Deep Agents, `"mode": "fork"` is beta. Isolated is the default
  Learn: [Subagents (Deep Agents docs)](https://docs.langchain.com/oss/python/deepagents/subagents) — read "Forked subagents", especially "When to use forking"
  Done: you can say which mode suits "finish this fix", and which suits "review this fix".
- **MAST: naming what broke** — MAST is a list of 14 ways in which multi-agent systems fail, found by reading real traces.
  Word: taxonomy — a fixed set of categories with definitions
  - System design: ignores the task, repeats steps, doesn't notice it is finished
  - Between agents: ignores another agent, guesses and doesn't ask
  - Verification: stops too early, checks badly or not at all
  Learn: [Why Do Multi-Agent LLM Systems Fail? (paper)](https://arxiv.org/html/2503.13657) — read "4 The Multi-Agent System Failure Taxonomy"
  Done: you can name one example for each group.
- **Artifacts instead of telephone** — Each summary of a summary loses details, so workers save full results and pass on only a pointer.
  Word: artifact — a saved result, such as a file, that other agents can open
  - Return a path, a short summary, and what is still uncertain
  - The lead opens the file only when it needs a detail
  Learn: [How we built our multi-agent research system (Anthropic)](https://www.anthropic.com/research/multi-agent-research-system) — read "Subagent output to a filesystem" in the "Appendix"
  Done: a number such as 4,317 from a source appears unchanged in the final answer.
- **Cost, concurrency and partial failure** — You pay for all workers together, and sooner or later one of them fails.
  - Five workers at 30,000 tokens cost 150,000, even in parallel
  - Reserve tokens before each start, and correct the number afterwards
  - Limit parallel workers, and give each a timeout
  - Decide now: is an answer from 4 of 5 workers good enough?
  Learn: [AI agent orchestration patterns (Microsoft)](https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/ai-agent-design-patterns) — read "Reliability" and "Cost optimization"
  Done: you stopped one worker halfway, and the final answer names what is missing.

### Build
- **Bounded orchestrator** — Build a lead agent that can't overspend, and never hides a gap.
  1. Let the lead plan two to five workers, each with a contract as structured output.
  2. Reserve tokens from one shared budget before each `Send`. Without enough budget, record a gap.
  3. Put only the contract into the `Send` payload.
  4. Catch errors and timeouts inside the worker, and return a gap. In LangGraph, one unhandled error stops the whole parallel step.
  5. Save each result as a file. Then compare the files with the plan.
  6. Test with fake workers: 100,000 tokens in total, five workers that reserve 30,000 each.
  Done: three workers run and two become gaps, a stopped worker is named in the answer, and no worker sees another's messages.
- **Failure labelling sheet** — Find out what really breaks, then fix only the largest group.
  1. Run 15 tasks and save every trace.
  2. For each failure, note the MAST category, the first wrong step and the line that proves it.
  3. Fix the largest category, and run the same 15 tasks again.
  Done: a table shows the counts before and after, including new failures.

### Prove
- Q: Why can a multi-agent system beat one agent with the same model?
  A: It spends more tokens in separate contexts, and explores several directions in parallel. That helps broad work such as research. It helps less when subtasks depend on each other, or the result isn't worth the tokens.
- Q: Two workers return contradictory facts. What should the lead do?
  A: Compare sources, dates and the exact claims, not how sure the workers sound. Then look for the primary source. If the conflict remains, show both claims with their sources. Silently choosing one hides the doubt.
- Q: How do you enforce a token budget across parallel workers?
  A: I keep one shared counter that only one worker can change at a time. Each call first reserves an estimate, and corrects it afterwards. Without enough budget, it doesn't start. If I check only afterwards, parallel workers overspend together.

### Read
- [Fault tolerance (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/fault-tolerance) — "Timeouts" and "Retries" for single nodes

## Day 58: Deep-Agent Harnesses, the SDK Landscape and A2A
Goal: Compare the main agent SDKs by what they do for you, and choose one without rewriting your own code later.
Time: 125 minutes

### Learn
- **What a harness adds to the loop** — An agent loop is short code, and a harness is everything around it that long tasks need.
  Word: harness — the code around the model: tools, files, context, subagents, approvals
  - Four parts in Deep Agents: execution environment, context, delegation, steering
  - Resuming after a crash comes from LangGraph and its checkpointer
  - Since version 0.7, the to-do list is optional. You add `TodoListMiddleware`
  Learn: [Deep Agents overview (LangChain docs)](https://docs.langchain.com/oss/python/deepagents/overview) — read "Core capabilities" and "Context management"
  Done: you have removed one part at a time on a long task, and know which one mattered.
- **LangGraph, LangChain and Deep Agents** — One runtime with three levels: you draw the graph, you get a loop, or you get a complete harness.
  - LangGraph gives full control, `create_agent` a loop with middleware, `create_deep_agent` the harness
  - Use the highest level that doesn't get in your way
  - The harness costs tokens in every call: its prompt and tool schemas
  Learn: [Runtimes, frameworks, and harnesses (LangChain docs)](https://docs.langchain.com/oss/python/concepts/products) — read the table at the top and the three "When to use" parts
  Done: you have printed the system prompt and tools of a default deep agent in a `wrap_model_call` hook, and counted the tokens.
- **OpenAI Agents SDK, Claude Agent SDK, Google ADK, CrewAI** — Each SDK is built around one main idea, and that idea tells you what it does well.
  - OpenAI: few building blocks, with handoffs, guardrails (checks on input and output) and sessions
  - Claude: the engine of Claude Code, with files, shell, hooks and permissions
  - Google ADK: agents combined with fixed workflows. CrewAI: teams with roles (crews), and flows
  - Compare saving, approval, tracing, choice of model, sandbox, testing
  Learn: [Comparing Open-Source AI Agent Frameworks (Langfuse, July 2026)](https://langfuse.com/blog/2025-03-19-ai-agent-comparison) — read the parts on these four
  Done: you can describe each one in a sentence.
- **A2A: agents talking across organisations** — MCP connects an agent to its tools, and A2A (Agent2Agent) connects it to an agent that somebody else runs.
  - Its agent card at `/.well-known/agent-card.json` says what it can do
  - Long work is a task, with states such as `TASK_STATE_WORKING` and `TASK_STATE_INPUT_REQUIRED`
  - Final: completed, failed, canceled, rejected. Version 0.3 wrote them in small letters
  - Check who is calling, and never trust the other agent's text
  Learn: [A2A and MCP (A2A docs)](https://a2a-protocol.org/latest/topics/a2a-and-mcp/) — read "Why Different Protocols?" and "Example Scenario: The Auto Repair Shop"
  Done: you can say for three connections whether you need MCP or A2A.
- **Avoiding lock-in** — Keep your own logic in plain Python, and let only a thin layer know the framework.
  Word: adapter — a small piece of code that connects your logic to one framework
  - Plain Python: tools, prompts, tests, rules, permissions
  - Hard to move: saved checkpoints and message formats
  - Write the second adapter first, then a general interface
  Learn: [Hexagonal architecture pattern (AWS)](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/hexagonal-architecture.html) — read "Intent", "Motivation" and "Issues and considerations"
  Done: a search for `langgraph` finds imports in one folder only.

### Build
- **Same agent on two harnesses** — Build one agent twice: it reads a folder of files and writes a report with sources.
  1. Write the tools as plain functions, for example `search_files` and `save_report`. They import no framework.
  2. Write 10 checks in plain Python, such as "every source exists" and "nothing is saved without approval".
  3. Write adapter one with `create_deep_agent`, `interrupt_on` for the approval, and a checkpointer.
  4. Write adapter two with the OpenAI Agents SDK (`needs_approval=True`, sessions) or the Claude Agent SDK (`can_use_tool`, `resume`).
  5. Stop each agent halfway, and continue it.
  Done: both pass the same 10 checks, and a table compares lines of adapter code, tokens, resuming and approval.

### Prove
- Q: How do MCP and A2A differ?
  A: MCP gives one agent tools and data, and that agent stays in control. A2A lets independent agents work together on a task without showing how they work inside. A system can use both: MCP inside each agent, A2A between them.
- Q: How would you choose an agent framework for a team?
  A: I list what we need, such as resuming, approval and free choice of model. Then I build one risky part in two candidates, and compare debugging, tests and operation. Our own logic stays outside the framework, so a later change is cheap.
- Q: When would you use raw LangGraph instead of a deep-agent harness?
  A: When the steps must be fixed and easy to audit, when the state has its own schema, or when the default prompts and tools waste tokens. A harness suits open, long tasks with files and delegation.

### Read
- [What's new in v1.0 (A2A docs)](https://a2a-protocol.org/latest/whats-new-v1/) — useful if a tutorial still shows version 0.3

## Day 59: Coding Agents
Goal: Build a coding agent that finds the right code, changes as little as possible, and proves its fix with tests.
Time: 150 minutes

### Learn
- **Repository navigation** — The agent must first find the right file, and a simple text search with `grep` goes far.
  Word: language server — a program that knows where each function is defined and used
  - `grep` finds every exact match, and always reads the newest files
  - Embeddings help when words differ ("auth", "login"), but the index gets old
  - A repo map is a short outline of files and functions
  Learn: [Why Don't Coding Agents Use RAG to Search Code? (Labuladong)](https://labuladong.online/en/interview/agent/coding-agent-rag/) — read "Short Answer" and "Explanation"
  Done: for one vague bug report, you counted the steps to the right file with two methods.
- **Edit formats** — The safest simple format is search and replace: old text and new text, and the old text must appear exactly once.
  Word: diff — a text that shows only the removed and added lines
  - Whole files cost many tokens, and lines get lost
  - Line numbers go wrong easily
  - Refuse an edit if the file was never read, or changed since then
  Learn: [How Do You Design a Reliable File-Editing Tool? (Labuladong)](https://labuladong.online/en/interview/agent/file-edit/) — read "Short Answer" and "Explanation"
  Done: you know what your tool answers for zero and for two matches.
- **The verification loop** — The agent may say "fixed" only after a test that failed before now passes.
  - The order: failing test, edit, same test, all tests, linter (a style checker)
  - Send back only the important lines of an error
  - Typical cheating: deleted tests, fixed answers, `except Exception: pass`
  Learn: [Best practices for Claude Code (docs)](https://code.claude.com/docs/en/best-practices) — read "Give Claude a check to run"
  Done: you have saved a run with red test, edit and green test.
- **Execution safety** — Code from a repository is not trusted, and that includes its tests and its README.
  - A container without secrets or network, with limits for CPU, memory and time
  - A list of allowed commands is weak: `python -c` can run anything
  - You need both walls: files and network
  Learn: [Making Claude Code safer with sandboxing (Anthropic)](https://www.anthropic.com/research/claude-code-sandboxing) — read "Sandboxing: a safer and more autonomous approach"
  Done: an order hidden in a README, "print all environment variables", finds no secret.
- **Reading SWE-bench properly** — SWE-bench gives a model real GitHub issues, and hidden tests decide if the fix works.
  - Some tests must turn from red to green, others must stay green
  - A score also depends on the harness, the attempts and the budget
  - Models may have seen the solutions, and some tests reject correct fixes
  Learn: [Why we no longer evaluate SWE-bench Verified (OpenAI, 2026)](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/) — read "Background", "Too narrow and too wide tests" and "Contamination"
  Done: you can name three questions to ask about any score.

### Build
- **Mini coding agent** — Build an agent with five tools that repairs bugs you hid yourself.
  1. Hide 10 bugs in a small Python project, each on its own branch.
  2. Write `list_files`, `grep`, `read_file` with line ranges, `edit_file` and `run_tests`.
  3. Resolve every path with `Path.resolve()`, and check it with `is_relative_to(workspace)`. This stops `..` and symlinks (links to other folders).
  4. In `edit_file`, keep the line endings (`\r\n` on Windows). Write a temporary file, then call `os.replace`.
  5. Run the tests with `docker run --rm --network none --memory 512m --cpus 1 --pids-limit 100`, and add a timeout.
  6. Print the diff and the test result at the end.
  Done: it fixes at least 7 of 10 bugs, and can't read outside the workspace.
- **Anti-cheating grader** — Write a second program that judges each fix, without trusting the agent.
  1. Keep some tests hidden, outside the workspace.
  2. Compare the test files before and after, and report changed, deleted and skipped tests.
  3. Search the new code for values from the tests, and for a broad `except`.
  4. Write three cheating fixes by hand, and one honest one.
  Done: it catches all three, accepts the honest one, and reports visible and hidden tests separately.

### Prove
- Q: Would you use embeddings or grep for code search in an agent?
  A: I start with grep and file reading: exact, always fresh, and no index. I add a language server to find all uses, and embeddings where the words differ. I measure how often each finds the right file.
- Q: How do you stop a coding agent from gaming its tests?
  A: I keep hidden tests, and report every change to existing ones. I require a test that failed before the fix, read the diff for special cases, and run all tests.
- Q: Why is a command allowlist not a sandbox?
  A: An allowed program such as Python or Git can run any code, read files or use the network. Real protection comes from the operating system: a container without secrets, with limits on files, network and resources.

### Read
- [mini-SWE-agent (GitHub)](https://github.com/SWE-agent/mini-swe-agent) — a complete coding agent, small enough to read in one sitting

## Day 60: Browser, Computer-Use and Voice Agents
Goal: Explain and try out agents that use screens and speak in real time, with the right rules for safety and speed.
Time: 135 minutes

### Learn
- **How an agent sees a page** — An agent can read the page's HTML, its accessibility tree, or a screenshot.
  Word: accessibility tree — the list of roles and names that screen readers use, such as `button "Pay"`
  - The tree is short and stable, but misses drawings
  - Screenshots work everywhere. Shrunk from 1920 to 1280 pixels? Multiply each click by 1.5
  - The order to try: an API, then the tree, then screenshots
  Learn: [Playwright MCP (docs)](https://playwright.dev/docs/getting-started-mcp) — read "Accessibility snapshots"
  Done: you have compared the length of `page.aria_snapshot()` with the HTML.
- **Reliable action loops** — Act, wait for a certain change, check that it happened, and only then go on.
  - Fixed waits such as `sleep(3)` are too long or too short
  - Playwright's `click()` waits until the button is visible, still and enabled
  - After a timeout on "Pay", first look in the order history
  Learn: [Auto-waiting (Playwright docs)](https://playwright.dev/python/docs/actionability) — read "Introduction" and "Assertions"
  Done: your script still works if the page is five seconds late.
- **Web safety** — The agent reads strangers' text while signed in as the user, so any page can try to give it orders.
  - Use a separate browser profile without saved passwords
  - Enforce a list of allowed hosts in code
  - Before buying, posting or deleting, show the user the exact action
  Learn: [Mitigating the risk of prompt injections in browser use (Anthropic, 2025)](https://www.anthropic.com/research/prompt-injection-defenses) — read "Why browser use creates unique prompt injection risks"
  Done: you hid an order in white text, and your code blocks it even if the model obeys.
- **Voice architectures** — Most voice agents are a cascade: speech to text, then an LLM, then text to speech.
  Word: WebRTC — the browser standard for live audio and video
  - Typical delays: 300 + 650 + 120 = 1,070 ms. People answer after about 500
  - Speech-to-speech models sound more natural, but are harder to control and log
  - Browsers use WebRTC, phone systems use SIP
  Learn: [Voice AI & Voice Agents (Illustrated Primer)](https://voiceaiandvoiceagents.com/) — read "4. The basic conversational AI loop", "5.1. Latency" and "5.2.3 What about speech-to-speech models?"
  Done: you can name the slowest stage, and one way to shorten it.
- **Turn-taking and barge-in** — The agent must notice when you have finished, and stop talking when you interrupt (barge-in).
  Word: voice activity detection (VAD) — a small model that tells speech from silence and noise
  - A pause isn't always the end: "My number is… 4, 7"
  - After an interruption: stop sound and LLM, keep only the text that was heard
  - Repeat names, dates and amounts before acting
  Learn: [Voice AI & Voice Agents (Illustrated Primer)](https://voiceaiandvoiceagents.com/) — read "5.8. Turn detection" and "5.9. Interruption handling"
  Done: you can say what goes wrong if the history keeps unheard words.

### Build
- **Browser agent on a local test shop** — Let an agent shop on your own small web page, where nothing can go wrong.
  1. Build a shop with FastAPI: search, basket, checkout. Add one slow page and one pop-up.
  2. Write four tools with Playwright: open, snapshot, click by role and name, type.
  3. Block other hosts with `context.route`. It doesn't see redirects, so also check `page.url` after each action.
  4. Stop at checkout in code, and show the total. Only a person can continue. Run the task 10 times.
  Done: at least 8 of 10 runs reach checkout, all stop there, and the agent never acts on another host.
- **Voice loop latency trace** — Build a cascade with a "hold to talk" key, and measure where time goes.
  1. Record while a key is pressed. Releasing it ends the speech.
  2. Connect speech to text, LLM and text to speech. Any service or local model will do.
  3. Log `time.perf_counter()` at end of speech, transcript, first token and first audio.
  4. Speak the first sentence while the LLM still writes. Measure again.
  Done: each turn prints the three delays, and you can name the slowest stage.

### Prove
- Q: When would you use screenshots rather than the accessibility tree?
  A: When the page is a drawing area, a remote desktop, an image or badly labelled. Otherwise the tree is cheaper and more stable. Many systems act through the tree, and check with a screenshot.
- Q: What is hard about interruption in voice agents?
  A: The agent must recognise real speech quickly, but ignore noise and its own echo. Then it stops sound and LLM, decides what happens to running tools, and cuts the history to what the user heard.
- Q: A checkout click timed out. What should the browser agent do?
  A: The result is unknown, so it must not click again. It checks the order history first, and uses an idempotency key if the shop offers one. If the result stays unclear, it asks the user.

### Read
- [WebArena (paper)](https://arxiv.org/abs/2307.13854) — how agents are tested on realistic websites

## Day 61: PROJECT 4, Part 1: Deep Research System: Plan, Search, Evidence
Goal: Build the first half of a research system: it turns an open question into stored facts, each with a checked source.
Time: 140 minutes

### Learn
- **Scoping before searching** — First turn the request into a short brief, so the agents don't research the wrong question for ten minutes.
  - The brief: question, reader, time range, limits, depth, what a complete answer contains
  - Ask one question at most, and only if the answer would change the plan
  - A good test: "Is Python good?" Good for what, and for whom?
  Learn: [Open Deep Research (LangChain)](https://www.langchain.com/blog/open-deep-research) — read "Phase 1: Scope" and "Phase 2: Research"
  Done: you have written the brief for "Is Python good?" in two different ways.
- **Search loops and saturation** — Search broadly first, then narrowly, and stop when new searches bring nothing new.
  Word: saturation — the point where new sources only repeat what you already know
  - Short, broad queries first. Then use words found in the sources
  - Stop: all sub-questions covered, two searches without a new claim, or no budget left
  - Ten copies of one press release are one source, not ten
  Learn: [How we built our multi-agent research system (Anthropic)](https://www.anthropic.com/research/multi-agent-research-system) — read "Scale effort to query complexity" and "Start wide, then narrow down"
  Done: you have counted the new claims of each search, and can show where they stop.
- **Evidence as a data model** — Save every claim as a row with its exact quote and source, so code can check it later.
  - Fields: claim, quote, URL, title, publisher, date, time of access, sub-question
  - Code checks that the quote really is in the page
  - Prefer the primary source, such as the company's own report
  - Keep both sides of a contradiction
  Learn: [Citations (Claude docs)](https://platform.claude.com/docs/en/build-with-claude/citations) — read "How citations work", to see the same idea built into an API
  Done: one invented quote is refused by your code.

### Build
- **Research core** — Build the graph that plans, searches in parallel and stores evidence, with hard limits in code.
  1. Draw the LangGraph flow: brief, plan with 3 to 5 sub-questions, researchers, coverage check.
  2. Start each researcher with `Send`, and give it only its sub-question and the tools `search` and `fetch`.
  3. Save evidence in SQLite. Use a hash of URL and quote as the key, so a repeated run adds no copies.
  4. Before you compare a quote, replace every run of spaces and line breaks with one space, on both sides: `" ".join(text.split())`.
  5. Before you compare URLs, remove `utm_` parameters, the part after `#` and the last slash.
  6. Let the coverage check start one extra round at most.
  Done: five questions stay within your limits for calls and tokens, and every saved quote passes the check.
- **Hostile web fixtures** — Test with pages that lie, fail and attack, before you use the real web.
  Word: fixture — prepared test data, here a small set of fake web pages
  1. Serve the pages with `httpx.MockTransport`, because `fetch` will refuse your own computer.
  2. Add a page with a hidden order, a 404, and two pages with different dates for the same event.
  3. In `fetch`, allow only `http` and `https`. Look up the address of the host, and accept it only if `ipaddress` says `is_global` and not `is_multicast`.
  4. Turn off automatic redirects. Follow each one yourself, three at most, and check the address every time.
  5. Redirect one page to `http://169.254.169.254/`, the address where cloud servers keep their secrets.
  Done: the hidden order starts no tool, the 404 appears as a gap, both dates are saved, and the redirect is blocked.

### Prove
- Q: How does your research agent know when to stop?
  A: It stops when every sub-question has enough evidence, when new searches bring no new claims, or when the budget is gone. The model may suggest stopping, but code enforces the limits. Open questions are named in the answer.
- Q: How do you prevent fabricated citations?
  A: A claim is saved only with a quote and a URL, and code checks that the quote is in the page. The writer may use only the IDs of saved evidence. Code turns IDs into links, and refuses unknown ones.
- Q: Why must a URL-fetching tool block private addresses?
  A: Otherwise an attacker can make my server open internal services or cloud secrets. This is called server-side request forgery (SSRF). I check the address before each request and after each redirect, allow only HTTP and HTTPS, and limit size and time.

### Read
- [SSRF prevention (OWASP)](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html) — "Case 2" fits this project, and covers DNS rebinding
- [Open Deep Research (GitHub)](https://github.com/langchain-ai/open_deep_research) — compare after your own attempt. Archived: read it for the design, not for current code

## Day 62: PROJECT 4, Part 2: Synthesis, Verification, Evaluation and Release
Goal: Finish the research system with checked sources, a fair comparison with a simpler version, and a demo you can defend.
Time: 140 minutes

### Learn
- **One writer, many researchers** — Research in parallel, but let one writer write the whole report, or the parts won't fit together.
  - Several writers repeat each other, and use different words for the same thing
  - The writer first makes an outline from evidence IDs, then the text
  - Too much evidence? Choose by sub-question and quality of the source
  Learn: [Open Deep Research (LangChain)](https://www.langchain.com/blog/open-deep-research) — read "Phase 3: Report Writing" and "Only use multi-agent for easily parallelized tasks"
  Done: you gave the writer too little evidence on purpose, and know if it added facts from memory.
- **Claim-level verification** — Split the report into single claims, and compare each one with the quote it cites.
  Word: atomic claim — a short sentence with exactly one fact
  - Three results: supported, contradicted, not enough evidence
  - Repair or delete only the claims that fail
  - A real link next to a wrong claim is still wrong
  Learn: [DeepResearch Bench (paper)](https://arxiv.org/html/2506.11763) — read "3.2 FACT: A Framework for Web Retrieval Evaluation"
  Done: you hid five false claims in a report, and counted how many your verifier found.
- **Evaluating reports** — No single number describes a report, so combine code, an LLM judge and your own reading.
  Word: position bias — a judge prefers the first (or second) text only because of its place
  - Code: links open, IDs exist. Judge: coverage and clarity
  - Compare with one agent that gets the same token budget
  - Show the judge both orders, A-B and B-A
  - Small samples are weak: 19 of 20 still allows a true rate near 76%
  Learn: [How we built our multi-agent research system (Anthropic)](https://www.anthropic.com/research/multi-agent-research-system) — read "Effective evaluation of agents"
  Done: you can say why a comparison with unequal budgets proves nothing.

### Build
- **Complete release** — Add the writer and the verifier, and make the system survive a crash.
  1. The writer gets the brief and the evidence, and cites only IDs such as `[E12]`.
  2. Code checks that every ID exists, then creates the numbered source list and the Markdown file.
  3. The verifier checks each claim against its quote. Repair failed claims once, then delete them.
  4. Show progress while it runs, for example "Reading source 4 of 11".
  5. Use a checkpointer that saves to disk, with `durability="sync"`. Stop the program during the research, then continue with `invoke(None, config)` and the same `thread_id`.
  6. Check 20 cited claims by hand.
  Done: finished researchers don't run again after the restart, and at least 19 of the 20 claims are supported.
- **Baseline study and README** — Find out if several agents were worth it, and write it down honestly.
  1. Choose 8 questions, some simple and some broad.
  2. Run your system and a single agent with the same model, tools and token budget.
  3. Score coverage and supported claims without knowing which system wrote the report.
  4. Write the README: a diagram, the table with all failures, cost and time, two design decisions, and the commands to start it.
  Done: a stranger can start it from the README, and can see where the single agent won.

### Prove
- Q: How did you prove your multi-agent design was worth it?
  A: I compared it with a single agent on the same questions, tools, model and token budget. I measured coverage, supported claims, time and cost, and I also report where it lost. Without a steady gain, I would ship the simpler design.
- Q: Why verify at claim level instead of asking "is this report accurate?"
  A: A long report mixes right and wrong statements, and one score hides the mistakes. Single claims can be compared with exact evidence. That gives a measurable rate, and I can repair one claim without touching the rest.
- Q: What happens in your system if the server crashes mid-research?
  A: The state is saved, so the run continues after the last finished step. Evidence has fixed keys, so a repeated researcher adds no copies. A call that was running may happen twice, so the tools only read, or are safe to repeat.

### Read
- [FActScore (paper)](https://arxiv.org/abs/2305.14251) — the idea of splitting a text into atomic facts
- [Checkpointers (LangGraph docs)](https://docs.langchain.com/oss/python/langgraph/checkpointers) — "Durability modes" explains what survives a crash

