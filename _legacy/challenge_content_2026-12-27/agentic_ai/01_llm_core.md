# Phase: LLM Engineering From the Inside
Outcome: You can explain and code what happens between a prompt and a tool call, and you have built an agent with no framework.

## Day 1: Tokens, logits and sampling
Goal: Write your own text generator on top of a real model and explain every number it uses to pick the next token.
Time: 135
### Learn
- **Tokenisation with byte-pair encoding** — BPE starts from bytes and repeatedly merges the most frequent adjacent pair, so common words become one token and rare words become many. Compare `strawberry`, ` strawberry`, a Hindi sentence, JSON and `1234567` in a tokenizer playground. Note why character counting, arithmetic and non-English cost suffer. Break it: cut a prompt mid-token and compare the outputs.
- **The autoregressive loop** — A causal model outputs one row of logits (raw scores, one per vocabulary token) for every position; only the last row picks the next token. That token is appended and the model runs again. Check the shape `[batch, seq, vocab]` yourself. Common mistake: thinking the model plans and then writes a whole sentence at once.
- **Temperature, top-k, top-p and min-p** — Temperature divides logits before softmax: below 1 sharpens, above 1 flattens. Top-k keeps k tokens, top-p keeps the smallest set whose probability reaches p, min-p keeps tokens above a fraction of the best one. Plot the distribution at 0.2, 1.0 and 2.0. Try to make the model loop, then fix it with sampling.
- **Why temperature 0 is not a guarantee** — Greedy decoding always takes the top token, yet hosted APIs can still vary because floating-point sums depend on batch composition and hardware, and Mixture-of-Experts routing can add more variation. Send one prompt 20 times and count distinct answers. Lesson: test behaviour, never exact strings. Many reasoning models also reject custom temperature.
- **Log probabilities and perplexity** — Log-probability is the log of a token's chance; averaging the negatives over a text gives loss, and `exp(loss)` is perplexity, roughly how many tokens the model was choosing between. Score a normal sentence and a shuffled one. Mistake to avoid: treating high token probability as proof that a statement is true.
### Build
- **sampler.py on a small model** — Load a small causal model such as `Qwen2.5-0.5B` or `gpt2` with Transformers, but do not call `generate()`. Implement greedy, temperature, top-k, top-p and min-p on raw logits. Accept when greedy output matches `generate(do_sample=False)` for 50 tokens, and a unit test proves top-p keeps at least one token.
- **Token cost explorer** — A script that takes a text file, prints token count, characters per token and the ten longest token splits, for English, Hindi, code and JSON samples of equal length. Accept when it outputs a table and you have written three sentences explaining which is most expensive and why.
### Prove
- Q: What is the difference between top-k and top-p sampling, and when does it matter?
  A: Top-k always keeps a fixed number of candidates. Top-p keeps however many tokens are needed to reach probability p, so it narrows when the model is confident and widens when it is unsure. With a peaked distribution, top-k can keep junk that top-p removes.
- Q: Why can the same prompt at temperature 0 return different answers from a hosted API?
  A: Greedy decoding is deterministic in theory, but floating-point addition is not associative, so results shift with batch size, kernels and hardware. If two tokens are nearly tied, a tiny difference flips the choice and everything after it diverges.
- Q: Why do LLMs struggle to count letters in a word?
  A: The model receives token IDs, not characters. A word may be one or two tokens, so its spelling is never directly visible; the model must recall it from training. Asking it to spell the word out first, or giving it a code tool, fixes most cases.
### Read
- [Let's build the GPT Tokenizer (Karpathy)](https://www.youtube.com/watch?v=zduSFxRajkE) — build BPE along with the video
- [The Curious Case of Neural Text Degeneration](https://arxiv.org/abs/1904.09751) — the top-p paper; read sections 1-3
- [Defeating Nondeterminism in LLM Inference](https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/) — why temperature 0 varies

## Day 2: Attention from scratch
Goal: Implement masked multi-head attention in PyTorch from memory and explain every tensor shape.
Time: 135
### Learn
- **Query, key and value** — Each token vector is projected by three learned matrices. A query says what this token looks for, a key says what a token offers, a value is what gets passed on. Scores are `Q @ K.T`, softmax makes them weights, and the output is a weighted sum of values. Compute a 3-token example by hand first.
- **Why divide by the square root of d_k** — With unit-variance inputs, a dot product over `d_k` dimensions has variance about `d_k`, so scores grow with size and softmax saturates into a near one-hot vector with tiny gradients. Dividing by `sqrt(d_k)` restores variance near 1. Remove the scaling at `d_k=512` and print the softmax maximum to see the damage.
- **Causal masking** — A decoder must not see future tokens, so set the upper triangle of the score matrix to negative infinity before softmax, which gives exactly zero weight. Mistake: masking after softmax, which leaves rows that no longer sum to 1. Break it: remove the mask, change the last token and see earlier outputs move. When you train a model tomorrow, the same bug will show as suspiciously low training loss.
- **Multi-head attention shapes** — Split `d_model` into `h` heads of size `d_model // h`, attend in parallel, concatenate, then mix with an output projection. Follow `[B,T,C] -> [B,h,T,C/h]` and back. Common bug: calling `view` straight to `[B,h,T,d]` instead of `view` then `transpose`, which silently mixes tokens.
- **The quadratic cost** — Every token compares with every other, so time and score memory grow with T squared; doubling context quadruples that part. Flash-style kernels avoid storing the full matrix but still do the work. Time your code at T = 256, 512, 1024 and 2048 and plot it. Look up how sliding-window attention reduces this.
### Build
- **attention.py with a proof test** — Write `MultiHeadAttention` with only `nn.Linear`, matmul, softmax and masking. Accept when output matches `F.scaled_dot_product_attention(is_causal=True)` within 1e-5 using the same weights, and a test shows that changing token 5 never changes the output at positions 0 to 4.
### Prove
- Q: Why do we need separate query, key and value projections?
  A: They play different roles. Using the same vector for query and key would make the score matrix symmetric, yet relations between words are often one-way. A separate value lets the content passed on differ from the features used for matching.
- Q: What do multiple attention heads give you over one large head?
  A: Each head has its own softmax, so one token can attend strongly to several places for different reasons at once. A single head must average those into one distribution. Total compute is about the same because each head works in a smaller subspace.
- Q: What is the time and memory complexity of self-attention, and what are practical mitigations?
  A: Computing scores is O(T squared times d) in time, and storing them is O(T squared) per head. Mitigations include memory-efficient kernels that avoid materialising scores, sliding-window or sparse attention, and simply sending less context.
### Read
- [Attention Is All You Need](https://arxiv.org/abs/1706.03762) — read sections 3.1 to 3.3 slowly
- [Let's build GPT from scratch (Karpathy)](https://www.youtube.com/watch?v=kCc8FmEXgXY) — watch 0:42 to 1:25 for today
- [The Illustrated Transformer](https://jalammar.github.io/illustrated-transformer/) — best pictures of Q, K and V

## Day 3: Build and train a mini-GPT
Goal: Assemble a modern transformer block, train it on Shakespeare and diagnose training from its loss curve.
Time: 150
### Learn
- **The pre-norm residual block** — Modern blocks do `x = x + attn(norm(x))` then `x = x + mlp(norm(x))`. The residual path gives gradients a direct route, and normalising before each sublayer keeps deep stacks stable. Remove the residual connections in a 6-layer model and compare loss after 500 steps. Attention moves information between tokens; the MLP processes each token alone.
- **RoPE position encoding** — Attention alone ignores order. Rotary embeddings rotate pairs of query and key dimensions by an angle proportional to position, so the dot product depends on relative distance. Apply it to Q and K, never V. Test it: shift all positions by 10 and confirm the attention scores do not change.
- **RMSNorm and SwiGLU** — RMSNorm divides by the root mean square and learns only a scale, dropping LayerNorm's mean subtraction and usually the bias. SwiGLU is a gated MLP, `W2(silu(W1 x) * W3 x)`, with hidden size near 8/3 of `d_model` to keep parameters equal to a 4x MLP. Count parameters for both versions.
- **Cross-entropy and the first loss check** — Targets are inputs shifted left by one. An untrained model should start near `ln(vocab_size)`: about 4.17 for 65 characters. A much higher start means bad initialisation; a much lower one means a bug such as unshifted targets. A missing causal mask shows later, when training loss falls suspiciously fast. Then overfit a single batch to near-zero loss before any real run; if that fails, there is a bug.
- **The training loop that works** — Use AdamW, learning-rate warm-up followed by cosine decay, gradient clipping at 1.0 and separate validation loss. Learn the curves: training down with validation up is overfitting, a spike means the rate is too high, a flat line means a bug. Multiply your learning rate by 30 and watch it diverge.
### Build
- **mini-GPT on tiny Shakespeare** — About 200 lines: RoPE, RMSNorm, SwiGLU, causal attention, weight tying, a training loop and sampling with your Day 1 sampler. Initialise weights with standard deviation 0.02, or weight tying makes the first loss huge. Use a free Colab GPU or a smaller CPU config. Accept when initial loss is within 0.2 of 4.17, validation loss drops below 1.7 on a GPU (below 2.0 for a small CPU model), and generated text has speaker names and line breaks.
### Prove
- Q: Why do modern LLMs use rotary position embeddings instead of learned absolute positions?
  A: RoPE makes attention scores depend on relative distance, adds no parameters and works inside every layer. Learned absolute embeddings have no vector for positions beyond the training length. RoPE still degrades far past training length unless its frequencies are scaled.
- Q: Your model's initial loss is 11 with a vocabulary of 50,000. Is something wrong?
  A: No. A uniform guess has loss ln(50,000), about 10.8, so 11 is healthy. A loss of 30 would suggest badly scaled initial weights; a loss of 3 before any training would suggest a bug such as targets not shifted by one, or a checkpoint already loaded. A missing causal mask does not show at step zero; it shows as training loss falling suspiciously fast.
- Q: What does the MLP do in a transformer block that attention does not?
  A: Attention moves information between positions but is mostly a weighted average. The MLP applies a non-linear transformation to each position independently, holds most of the parameters in a dense model, and is widely thought to store much factual association.
### Read
- [nanoGPT](https://github.com/karpathy/nanoGPT) — read model.py fully after you write yours
- [RoFormer: Rotary Position Embedding](https://arxiv.org/abs/2104.09864) — section 3 has the rotation maths
- [A Recipe for Training Neural Networks](https://karpathy.github.io/2019/04/25/recipe/) — the debugging order to follow for life

## Day 4: KV cache, latency and context windows
Goal: Predict the latency and memory of an LLM request from its input and output token counts.
Time: 130
### Learn
- **The KV cache** — Past tokens never change their keys and values, so store them and compute only the new token's. Without a cache, step t reprocesses t tokens; with one it processes a single token against stored keys. Add `past_kv` to your mini-GPT. Classic bug: restarting RoPE positions at 0 for every cached step.
- **Prefill versus decode** — Prefill processes the whole prompt in parallel and is limited by compute; decode makes one token at a time and is limited mostly by memory bandwidth. So long prompts raise time to first token, while long answers raise total time. Prompt caching lets a provider reuse the KV cache of an identical prompt start and skip that prefill; one changed token near the start loses it. Test 5,000 in/50 out against 50 in/1,000 out and compare.
- **TTFT, TPOT and total latency** — TTFT is time to first token, TPOT is time per output token. Total is roughly `TTFT + TPOT * (output_tokens - 1)`. Record p50 and p95, not averages. An agent making 8 sequential calls pays 8 TTFTs, which is why cutting steps usually beats a faster model.
- **KV cache memory and GQA** — Cache size is `2 * layers * kv_heads * head_dim * tokens * bytes`. Compute it for 32 layers, 32 heads, head size 128, 8,192 tokens at 2 bytes: 4 GiB for one request. Grouped-query attention shares keys and values between query heads; with 8 KV heads this falls to 1 GiB.
- **Mixture of Experts and long context limits** — MoE routes each token to a few expert MLPs, so active compute is far below total parameters, yet all weights still need memory. Separately, a large context window does not mean equal attention: models often miss facts buried in the middle. Hide one fact at 0, 50 and 100 percent depth and measure recall.
### Build
- **Cached generation benchmark** — Add a KV cache to your mini-GPT with a `use_cache` flag. Accept when cached and uncached greedy output are identical for 200 tokens, and a plot shows per-token time roughly flat with the cache but rising without it.
- **Latency probe for a real API** — Stream from a hosted model with reasoning off or at its lowest, at three prompt sizes and two output sizes, 10 runs each. Start every prompt with a random ID, so the provider's prompt cache does not hide the prefill time. Print p50 and p95 TTFT and TPOT. Accept when your formula predicts total time within 20 percent for the median run.
### Prove
- Q: What exactly does a KV cache store and what does it save?
  A: It stores every layer's key and value vectors for past tokens. Generating a token then needs computation only for that token plus attention over stored keys, instead of reprocessing the whole prefix. The cost is memory that grows linearly with context and concurrent requests.
- Q: Users complain that the first word takes four seconds but then text is fast. What do you do?
  A: That is TTFT, so look at queueing and prefill, not decode. Shorten the prompt, put stable content first and enable prompt caching, retrieve fewer chunks, and check for slow steps before the model call such as retrieval. A shorter answer would not help.
- Q: How does grouped-query attention differ from multi-query attention?
  A: Multi-query attention shares one key-value head across all query heads, giving the smallest cache but some quality loss. Grouped-query attention shares one key-value head per group of query heads, keeping most quality while cutting cache memory and bandwidth by the group size.
### Read
- [Transformer Inference Arithmetic](https://kipp.ly/transformer-inference-arithmetic/) — do the calculations with a pencil
- [GQA: Training Generalized Multi-Query Transformers](https://arxiv.org/abs/2305.13245) — short and clear
- [Lost in the Middle](https://arxiv.org/abs/2307.03172) — where long context fails

## Day 5: How models are trained, and choosing one
Goal: Explain how a base model becomes a reasoning assistant, and defend a model choice with your own measurements.
Time: 125
### Learn
- **Pre-training and what a base model is** — Next-token prediction over huge text corpora yields a model that continues documents, not one that answers. Prompt a base model with a question and it may produce more questions. Look at the data pipeline: crawling, deduplication, quality filtering and mixing. Benchmark contamination, test data leaking into training, starts here, so distrust single public scores.
- **Supervised fine-tuning and chat templates** — SFT trains on example conversations, usually with loss only on assistant tokens. Roles are special tokens inserted by a chat template. Print one with `tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)`. Then use the wrong template on an open model and watch quality fall; this is a common real bug.
- **RLHF and DPO** — RLHF trains a reward model on human preference pairs, then optimises the policy with PPO while a KL penalty keeps it near the original. DPO skips the reward model and trains directly on chosen-versus-rejected pairs. Know the failure modes: reward hacking, sycophancy (agreeing with the user) and longer answers that merely look better.
- **Reinforcement learning with verifiable rewards** — For maths and code, correctness can be checked by a program, so the model samples many attempts and reinforces those that pass. GRPO compares each sample with its group's average instead of a learned value network. This produces long internal reasoning. Notice the limit: it works best where success is cheaply checkable.
- **Choosing a model on evidence** — Compare quality on your own task, tool-call reliability, p95 latency, price per successful task, context size, data policy and licence. A cheap model that fails and retries can cost more. Reasoning models help on multi-step problems but add latency; test reasoning effort at low and high on the same cases.
### Build
- **Model bake-off** — Write 20 test cases from a task you care about: 8 extraction, 6 reasoning, 6 tool choice (list three tools in the prompt and ask only for the right tool's name; real tool calling comes on Day 10), each with a checkable answer. Run three models from any providers. Accept when a table shows accuracy, p95 latency, cost per 100 cases and cost per correct answer, plus a one-paragraph decision naming what would change it.
### Prove
- Q: How does DPO differ from RLHF with PPO?
  A: PPO-based RLHF trains a separate reward model, then runs reinforcement learning with fresh samples. DPO derives a classification-style loss directly on preference pairs using a frozen reference model. It is simpler and more stable, but usually offline, so it learns only from the pairs supplied.
- Q: Why did reinforcement learning with verifiable rewards improve reasoning so strongly?
  A: A program checks the answer, so the reward is hard to fool and unlimited in scale. The model can explore many solution paths and reinforce those that work, including backtracking and self-checking. A learned reward model is noisier and easier to exploit.
- Q: When would you not choose a reasoning model?
  A: When the task is simple extraction, classification or routing, when time to first token matters, or at high volume where hidden reasoning tokens dominate cost. I would measure a smaller non-reasoning model on my own cases first and pay for reasoning only where accuracy improves.
### Read
- [Deep Dive into LLMs like ChatGPT (Karpathy)](https://www.youtube.com/watch?v=7xTGNNLPyMI) — the full pipeline; watch at 1.5x
- [Direct Preference Optimization](https://arxiv.org/abs/2305.18290) — sections 1 and 4
- [DeepSeek-R1](https://arxiv.org/abs/2501.12948) — how RL alone produced reasoning behaviour

## Day 6: LLM API mastery
Goal: Build a client wrapper you would trust in production, with streaming, retries and exact cost tracking.
Time: 140
### Learn
- **Stateless messages and roles** — Most chat APIs remember nothing: you resend the full history each call, so an n-turn chat costs input tokens growing roughly with n squared. Learn system or developer, user, assistant and tool roles, and content blocks for text, images and tool calls. Drop an assistant turn from history and see how the reply breaks.
- **Streaming over server-sent events** — SSE sends small events such as message start, content delta, tool-argument delta and message end with usage. Tool arguments arrive as partial JSON strings: accumulate them, then parse only at block end. Kill your network mid-stream and decide what your code does. Mistake: assuming that a 200 status means the stream finished.
- **Stop reasons as control flow** — Every response says why it stopped: natural end, tool call, token limit, refusal or content filter, and on some APIs a pause. Branch on it explicitly. Set the maximum output to 20 tokens while asking for JSON and observe silently truncated output; code that ignores the stop reason ships this bug.
- **Errors, retries and idempotency** — Retry 429, 500, 502, 503, 529 and timeouts with exponential backoff plus random jitter, and honour `Retry-After`. Never retry 400 or 401. Set separate connect and read timeouts. Check whether your SDK already retries (many do, twice), or you will multiply attempts. Side effects need an idempotency key.
- **Usage and cost accounting** — Read token counts from the usage field rather than estimating. Check what each count includes: OpenAI's `input_tokens` already contains cached tokens and `output_tokens` contains reasoning, while Claude's `input_tokens` leaves cached ones out. Split them into uncached input, cache read, cache write and output, so nothing is billed twice, then compute `cost = sum(tokens_i * price_i)` from a dated price table. Compare reasoning effort levels on one hard question.
### Build
- **llm_client.py** — One typed interface, `complete()` and `stream()`, over at least two providers. It returns text, tool calls, normalised stop reason, token usage, cost and latency; retries correctly; and logs one JSON line per call. Accept when tests with a fake HTTP server prove: 429 then success, 400 never retried, truncation reported, and a broken stream raises an error.
### Prove
- Q: Which LLM API errors should be retried, and how?
  A: Retry rate limits, overloads, 5xx and network timeouts with exponential backoff, jitter, a retry cap and an overall deadline, honouring Retry-After. Do not retry invalid requests or authentication errors. If the call triggers a side effect, protect it with an idempotency key.
- Q: Why does a long conversation become expensive so quickly?
  A: Chat APIs are stateless, so each turn resends all previous turns. Total input tokens over n similar turns grow with n squared. Prompt caching lowers the price of the repeated prefix, and trimming or summarising old turns reduces the amount sent.
- Q: Your JSON parser fails on two percent of LLM responses. What do you check first?
  A: The stop reason. If it is the token limit, output was truncated and needs a higher limit or shorter schema. Next check refusals, which contain no JSON. Only then look at formatting problems, which schema-enforced structured output should remove.
### Read
- [Claude: streaming messages](https://platform.claude.com/docs/en/build-with-claude/streaming) — read every event type
- [OpenAI: streaming responses](https://platform.openai.com/docs/guides/streaming-responses) — compare the event model
- [Exponential Backoff and Jitter](https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/) — why jitter matters

## Day 7: Production async Python
Goal: Run hundreds of model calls concurrently without leaks, hangs or rate-limit storms.
Time: 135
### Learn
- **The event loop and blocking calls** — One thread runs many coroutines, switching only at `await`. A synchronous call such as `requests.get` or `time.sleep(2)` freezes everyone. Put one inside an async handler, fire ten requests and measure. Fix I/O with an async library, wrap unavoidable blocking code in `asyncio.to_thread`, and use processes for heavy CPU work.
- **TaskGroup versus gather** — `asyncio.TaskGroup` (Python 3.11+) cancels sibling tasks when one fails and raises an `ExceptionGroup`, handled with `except*`. Plain `gather` leaves the others running after an error, and `return_exceptions=True` can hide failures. Run three tasks where the second raises, and compare what happens to the third in each.
- **Limiting concurrency** — A `Semaphore(n)` caps in-flight calls but not calls per minute; provider limits are per minute in requests and tokens. Use a token bucket for rate and a semaphore for parallelism. Create 5,000 tasks naively, then use a bounded `asyncio.Queue` with 20 workers and compare memory.
- **Timeouts and cancellation** — `async with asyncio.timeout(10)` cancels the inner work by raising `CancelledError`, then surfaces `TimeoutError`. Clean up in `finally`, and never swallow `CancelledError`. Note that bare `except Exception` does not catch it since Python 3.8. Break it: swallow the cancellation and watch shutdown hang. Give a whole agent run one deadline.
- **Pydantic v2 and strict typing** — Validate at the edges: API input, tool arguments, model output. Learn `Field(ge=0)`, `field_validator`, `model_validate_json`, `ConfigDict(extra="forbid")` and discriminated unions for message types. Notice silent coercion of `"5"` to 5 and turn on strict mode. Run `mypy --strict` or pyright on your client from Day 6.
### Build
- **Async batch runner** — `run_batch(items, fn, concurrency, rpm, item_timeout, deadline)` that returns results in input order with a per-item success or error record and resumes from a JSONL file. Accept when tests with a fake slow function prove: never more than `concurrency` running, one failure does not stop others, and Ctrl+C then rerun skips finished items.
### Prove
- Q: When should you use asyncio, threads or processes?
  A: Use asyncio for many concurrent network waits with async libraries. Use threads for blocking I/O libraries you cannot replace. Use processes for CPU-heavy Python, because in the standard build the global interpreter lock lets only one thread run Python bytecode at a time.
- Q: Why prefer TaskGroup over gather?
  A: TaskGroup gives structured concurrency: tasks cannot outlive the block, a failure cancels siblings, and every error is reported in an ExceptionGroup. With gather, one failure is raised while other tasks keep running in the background, wasting money and possibly causing later side effects.
- Q: A semaphore of 10 is set but you still get rate-limited. Why?
  A: A semaphore limits simultaneous calls, not calls per minute. If each takes half a second, ten slots make about 1,200 requests a minute. Add a token bucket for requests and tokens per minute, shared across all processes using the same key.
### Read
- [asyncio: coroutines and tasks](https://docs.python.org/3/library/asyncio-task.html) — read TaskGroup and timeouts
- [Notes on structured concurrency](https://vorpus.org/blog/notes-on-structured-concurrency-or-go-statement-considered-harmful/) — the idea behind TaskGroup
- [Pydantic models](https://docs.pydantic.dev/latest/concepts/models/) — validation, extra fields, strictness

## Day 8: Prompt engineering as engineering
Goal: Change a prompt with evidence, using versioned prompts and regression tests instead of guesswork.
Time: 125
### Learn
- **Anatomy of a working prompt** — Order it as role and goal, context, rules, output format, examples, then input. For long documents, put the documents first and the question last. Explain why a rule exists, because models generalise from reasons. Separate data from instructions with tags such as `<document>`. Delete each section in turn and record which cases fail; a section that never matters should go.
- **Few-shot examples** — Three to five varied examples often teach format and edge cases better than paragraphs. Models copy accidental patterns: if every example is positive, they lean positive. Test it by giving five examples with the same label, then balance them. Include one hard case and one where the right answer is unknown.
- **Reasoning and decomposition** — Asking for steps before an answer helps ordinary models because earlier tokens condition later ones. Reasoning models do this internally, so give goals and constraints rather than scripted steps. In JSON, place `reasoning` before `answer`: reversing them makes the reasoning a justification after the fact. Measure both orders on ten maths cases.
- **Prompts as versioned code** — Keep prompts in files with an ID, version, model name and parameters, rendered from typed variables. Log the version with each call so a bad answer can be traced. Pin model versions, since an upgrade is a prompt change. Common mistake: editing a live prompt string because one user complained.
- **Regression testing prompts** — Build 30 or more cases: typical, edge, adversarial and past failures. Prefer code checks (exact match, schema, contains) and use a judge model only where needed. Run each case several times, because output varies. Change one thing at a time, and keep a held-out set so you do not overfit the prompt.
### Build
- **promptlab** — A small command-line tool: prompts as YAML or Markdown files with versions, cases in JSONL, code graders, and `promptlab compare v1 v2` showing pass rate, cost and every case that changed. Accept when you improve a support-ticket classifier over 40 cases across three versions, and the report shows at least one regression you caught.
### Prove
- Q: How do you know that a prompt change is an improvement?
  A: Run the old and new prompts on the same fixed cases, several times each, and compare pass rates per category, cost and latency. Read the cases that flipped both ways. Then confirm on held-out cases, because repeated tuning overfits the visible set.
- Q: Why should reasoning come before the answer in structured output?
  A: Generation is left to right. If the answer comes first, it is committed without the benefit of intermediate steps, and the reasoning merely justifies it. Putting reasoning first lets those tokens influence the answer. Models with built-in reasoning benefit less.
- Q: What are the risks of few-shot examples?
  A: The model copies unintended patterns such as label balance, length, tone or order. Examples add tokens to every call and can go stale when policy changes. Use a few diverse, balanced examples including edge cases, and test their removal regularly.
### Read
- [Claude prompt engineering overview](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/overview) — work through the linked techniques
- [OpenAI prompt engineering guide](https://platform.openai.com/docs/guides/prompt-engineering) — compare advice between vendors
- [Your AI Product Needs Evals](https://hamel.dev/blog/posts/evals/) — why prompts need tests

## Day 9: Structured output
Goal: Get schema-valid, business-valid data from any model and handle the cases where you cannot.
Time: 125
### Learn
- **JSON Schema for LLMs** — Learn `type`, `enum`, `required`, `additionalProperties: false`, `description`, `$defs` and `anyOf`. Strict modes support only a subset and often require every property to be listed, so express optional as nullable. Names and descriptions act as prompt text. Try a vague field called `data`, then `invoice_total_in_rupees`, and compare accuracy.
- **Constrained decoding** — The schema becomes a grammar; at each step tokens that would break it have their probability set to zero. That guarantees shape, not truth. A forced required field makes the model invent a value. Prove it: extract a phone number from text without one, with and without a nullable field.
- **Three ways to get JSON** — Compare plain prompting (no guarantee), JSON mode (valid JSON, any shape) and schema mode or strict tool calls (matches the schema). A refusal or token-limit stop can still break all three. Run the same 30 inputs through each and record parse failures, schema failures and wrong values separately.
- **Semantic validation with Pydantic** — Shape is not enough: check that line items sum to the total, dates are in order and quoted evidence really appears in the source. Use `model_validator(mode="after")` for cross-field rules. Ask the model for a verbatim quote per field, then test `quote in source` in code to catch inventions cheaply.
- **Repair loops with limits** — On failure, send back the original task, the bad output and the precise validator messages, then retry at most twice. Track repair rate as a metric: a rise means the prompt or schema regressed. After the limit, route to a human or return a typed failure. Never silently default a missing amount to zero.
### Build
- **Invoice extractor** — Extract vendor, dates, currency, line items and total from 25 messy text invoices you create, including missing totals, two currencies and one that is not an invoice. Accept when every output is a valid object or a typed failure, totals are checked in code, missing values are null, and field-level accuracy is reported.
### Prove
- Q: How does constrained decoding guarantee valid JSON, and what does it not guarantee?
  A: The schema is compiled into a grammar, and at each step tokens that would violate it are masked out. This guarantees structure if generation completes. It does not guarantee correct values, and a refusal or token-limit cut-off can still leave no usable object.
- Q: Your extractor invents values for missing fields. How do you fix it?
  A: Make the field nullable, describe when to return null, and include an example with a missing value. Require a verbatim quote as evidence and verify in code that it exists in the source. Then add missing-value cases to the regression set.
- Q: How do you design a repair loop that does not run forever?
  A: Cap attempts at one or two, send specific validation errors rather than just "invalid", and share an overall deadline and cost budget. If it still fails, return a typed failure or human review. Monitor the repair rate, because a rise signals an upstream regression.
### Read
- [JSON Schema: object reference](https://json-schema.org/understanding-json-schema/reference/object) — required and additionalProperties
- [OpenAI structured outputs](https://platform.openai.com/docs/guides/structured-outputs) — note the supported schema subset
- [Efficient Guided Generation for LLMs](https://arxiv.org/abs/2307.09702) — how schemas become token masks

## Day 10: Tool calling
Goal: Design tools a model uses correctly and execute its calls safely, including parallel calls and failures.
Time: 130
### Learn
- **The tool-calling protocol** — You send tool names, descriptions and JSON Schemas. The model returns a structured request with an ID; it never runs anything. Your code executes and sends back a result carrying the same ID, then calls the model again. Omit one result and read the API error. Log the full message list for one round trip.
- **Descriptions decide behaviour** — State what the tool does, when to use it, when not to, argument formats with examples and what it returns. Overlapping tools cause wrong picks. Give the model `search` and `find_items`, measure confusion over 20 questions, then rename and clarify. Prefer enums and few parameters over free-form strings.
- **Parallel calls and ordering** — One response may contain several calls. Run independent reads with a `TaskGroup`, but return one result for every ID, even failures, and follow your provider's rule about grouping them. Writes need ordering or the parallel option disabled. Test "compare weather in five cities" and compare wall-clock time.
- **Controlling tool choice** — Options are usually auto, required or any, a named tool, and none. Forcing a tool gives structured output or a mandatory first lookup, but forcing it on every loop turn means the agent can never finish. Reproduce that infinite loop, then switch back to auto after the first call. Some newer models, such as Claude Opus 5.5 and later, reject forced tools with a 400 error; there, use auto with a clear instruction, or structured output.
- **Errors as information** — Return short, useful failures: `Unknown city 'Bangalor'. Did you mean 'Bangalore'?` lets the model recover, while a 200-line stack trace wastes context and leaks internals. Mark results as errors where the API supports it. Validate arguments with Pydantic before running, and check permissions in code using the real user, never a model-supplied ID.
### Build
- **Typed tool registry** — A `@tool` decorator that turns a Python function with type hints and a docstring into a JSON Schema, validates arguments, applies a timeout, truncates long output and always returns a result. Accept when five tools work on two providers, and tests cover a bad argument, unknown tool name, timeout and two parallel calls where one fails.
### Prove
- Q: Walk me through what happens when a model calls a tool.
  A: I send messages with tool schemas. The model stops with a tool-call request containing a name, arguments and ID. My code validates, authorises and executes it, appends the assistant message and a result with that ID, then calls the model again. The model never executes anything itself.
- Q: The model keeps picking the wrong tool. What do you do?
  A: Read failing traces, then make tools distinct: clearer names, descriptions saying when not to use each, fewer overlapping tools and tighter parameters. Test on labelled questions. With very many tools, load only relevant ones through routing or tool search.
- Q: How should tool failures be returned to the model?
  A: As a normal tool result marked as an error, with a short message explaining what was wrong and how to fix it. Hide stack traces and secrets. Retry transient failures in code first, and stop after a limit so the model does not repeat a hopeless call.
### Read
- [Claude tool use overview](https://platform.claude.com/docs/en/agents-and-tools/tool-use/overview) — the protocol with full messages
- [OpenAI function calling](https://platform.openai.com/docs/guides/function-calling) — compare tool_choice and parallel calls
- [Writing effective tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents) — how descriptions change results

## Day 11: The agent loop with no framework
Goal: Write a reliable agent loop by hand and stop it from running forever, overspending or repeating itself.
Time: 140
### Learn
- **The core loop** — An agent is a model calling tools in a loop: call the model, append its message, run requested tools, append results, repeat until it answers without tool calls. ReAct is this pattern of alternating reasoning and acting. Append the model's message whole and unchanged, including any reasoning blocks: dropping them loses its train of thought or causes an API error. Write it in about 40 lines, then list each thing that could go wrong on each line.
- **Budgets** — Enforce limits on steps, total tokens, money, wall-clock time and calls per tool, all in code. Check before each model call. On reaching the limit, make one final call without tools asking for the best partial answer and what is missing, instead of crashing. Set the limit to 2 and check that the result is still useful.
- **Loop detection** — Hash `(tool_name, canonical_json(arguments))` and count repeats. The same call with the same result is a stall; polling a job may legitimately repeat. On the third repeat, return a message saying the call was already made and must change. Trigger it with a search tool that always returns nothing.
- **State and transcripts** — Keep run state in one serialisable object: messages, budgets, tool counts and status. Save it after every step, so a crash can resume and a bug can be replayed. Kill the process between a tool call and its result, then reload: every pending call must receive a result, or the next request is invalid.
- **Stop conditions and false success** — The model saying "done" is a claim, not proof. Define completion checks in code where possible: tests pass, a file exists, every question has a source. If a check fails, feed the reason back once or twice. Try a task with impossible requirements and make sure the agent reports failure honestly.
### Build
- **agent.py core** — `Agent(model, tools, budgets, checks).run(task)` returning answer, status (`success`, `partial`, `failed`, `budget_exceeded`), cost and the transcript. Use your client and registry; no agent framework. Accept when tests with a scripted fake model prove: normal finish, budget stop, repeated-call detection, tool failure recovery and resume after a simulated crash.
### Prove
- Q: What is an agent, precisely, and how is it different from a workflow?
  A: An agent is a model using tools in a loop where the model decides the next step and when to stop. In a workflow, code fixes the path and models fill in steps. Agents suit open-ended tasks; workflows are cheaper, more predictable and easier to test.
- Q: How do you stop an agent from looping forever?
  A: Use hard limits on steps, tokens, cost and time in code, detect repeated identical calls, and return errors that suggest an alternative. When a limit is reached, make a final tool-free call for a partial answer and report the status honestly.
- Q: How would you test an agent loop without calling a real model?
  A: Inject a fake model that returns a scripted sequence of messages and tool calls. Then assert on tools executed, state, budgets and final status. This makes edge cases such as malformed arguments or repeated calls fast, free and deterministic. Real-model evaluations run separately.
### Read
- [ReAct: Synergizing Reasoning and Acting](https://arxiv.org/abs/2210.03629) — the original pattern
- [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) — when to use agents at all
- [How to Build an Agent](https://ampcode.com/how-to-build-an-agent) — a tiny coding agent, step by step

## Day 12: Project 1 - ship a terminal coding agent
Goal: Ship a tested, documented terminal agent built from scratch that completes real tasks in a repository.
Time: 180
### Learn
- **Repository tools that fit a model** — Provide `list_files`, `search` (ripgrep with line numbers), `read_file` with an offset and limit, `edit_file` by exact string replacement, and `run_command`. Edits should fail if the old text is missing or not unique; that catches stale assumptions. Compare with whole-file rewrites and count the tokens and accidental deletions.
- **Safety boundaries for a local agent** — Resolve every path and confirm that it stays inside the workspace, including symbolic links and `..`. Ask before running commands, use an allow-list, set timeouts and limit output. Test by asking it to read a file outside the folder. Be clear in your README: approval prompts are not a sandbox.
- **System prompt for a working agent** — Tell it how to work: search before reading, read before editing, make small changes, run tests, report honestly. Include the operating system and working directory. Load project rules from a file such as `AGENTS.md`. Remove the "run tests" line and check how often it claims success without checking.
- **Measuring your agent** — Create eight small tasks with a hidden check for each, such as fixing a failing test, adding a flag or renaming a function. Run each once from a clean copy, and repeat any that fail. Record success, steps, tokens, cost and failure category. Read every failed transcript in full; that habit matters more than the score.
### Build
- **forge: terminal coding agent** — Combine your client, registry and loop into an installable command: `forge "fix the failing test"`. Stream output, show each tool call, ask for approval on writes and commands, save transcripts and support `--resume`. Accept when it solves at least five of your eight tasks, blocks path escapes, and stops at its cost limit.
- **Ship it properly** — Publish on GitHub with a README covering an architecture diagram, setup, a short demo recording, results table, known failures and what you would do next. Add at least 8 tests that need no API key, plus CI. Accept when you can install and run it in a new empty folder and fresh virtual environment by following only the README.
### Prove
- Q: Why did you build this without a framework, and what did you learn?
  A: I wanted to see the real mechanics: message ordering, tool-result pairing, budgets, streaming and recovery. I learned that the loop is simple, while tool design, context size, stopping and evaluation decide quality. That helps me judge what a framework actually saves.
- Q: How do you prevent a coding agent from damaging the user's machine?
  A: Use layers: resolve and restrict paths, allow-list commands, require approval for risky actions, apply timeouts and give no secrets. For real isolation, run in a container or virtual machine with limited network access. Prompts alone are not a security control.
- Q: Why use string-replacement edits instead of letting the model rewrite files?
  A: Replacement uses fewer output tokens and leaves the rest of the file untouched. Requiring the old text to match exactly once also detects stale or ambiguous edits. Whole-file rewriting is fine for small files but can silently drop code in large ones.
### Read
- [SWE-agent: Agent-Computer Interfaces](https://arxiv.org/abs/2405.15793) — why tool design changed results
- [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents) — reread the tool appendix
- [Aider: edit formats](https://aider.chat/docs/more/edit-formats.html) — how a real tool handles edits
