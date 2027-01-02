# Phase: LLM Engineering From the Inside
Outcome: You can explain and code what happens between a prompt and a tool call, and you have built an agent with no framework.

## Day 1: Tokens, logits and sampling
Goal: Write your own text generator on top of a real model and explain every number it uses to pick the next token.
Time: 135
### Learn
- **Tokenisation with byte-pair encoding** — A language model reads numbers, not letters. Tokenisation cuts text into small pieces and gives each piece a number. For example, `playing` might become `play` + `ing`.
  Word: LLM — large language model: a program trained on huge amounts of text to predict what comes next
  Word: token — one piece of text: a whole word, part of a word, or a symbol
  Word: byte-pair encoding (BPE) — the method that decides where to cut: keep joining the two pieces that appear together most often
  - How BPE builds tokens, step by step, from single letters
  - Why a rare word, Hindi text or JSON needs more tokens than common English, and so costs more
  - Why a model finds it hard to count the letters in `strawberry`
  Learn: [Byte-Pair Encoding tokenization (Hugging Face course)](https://huggingface.co/learn/llm-course/chapter6/5) — watch the short video and read "Training algorithm". Skip the code today
  Done: you can do the first two joins for the text `low low lower` on paper, and explain why JSON uses many tokens.
- **The autoregressive loop** — The model writes one token at a time. It picks the next token, adds it to the text, reads everything again, and picks the next one.
  Word: autoregressive — each output becomes part of the next input
  Word: logits — the raw scores the model gives to every token it knows. Higher means a better fit
  Word: vocabulary — the full list of tokens a model knows, 50,257 for GPT-2
  - The loop: text in, one score per known token out, pick one, add it, repeat
  - Why a 200-token answer means running the model about 200 times
  - What the shape `[batch, seq, vocab]` means, and why only the last row chooses the next token
  Learn: [Transformers, the tech behind LLMs (3Blue1Brown, video)](https://www.youtube.com/watch?v=wjZofJX0v4M) — watch all of it. It also shows the scores and softmax you need for the next topic
  Done: you can explain to a friend, using "The sky is", how a model writes a sentence without planning it first.
- **Temperature, top-k, top-p and min-p** — The model gives scores. These settings decide how a token is chosen from them: always the best one, or sometimes a less likely one.
  Word: softmax — a function that turns scores into chances that add up to 100%
  Word: sampling — choosing at random, where a token with a higher chance is picked more often
  - Temperature: below 1 makes the choice safer, above 1 makes it more varied
  - Top-k keeps the k best tokens. Top-p keeps the best tokens until their chances add up to p
  - Min-p keeps tokens whose chance is at least a set share of the best one's
  - Which to use: a low temperature for facts and code, a higher one for ideas
  Learn: [How to generate text (Hugging Face)](https://huggingface.co/blog/how-to-generate) — read "Greedy Search", "Sampling", "Top-K" and "Top-p". It doesn't cover min-p: the line above is all you need
  Done: with chances of 66%, 24% and 10%, you can say which tokens stay with top-k = 2 and with top-p = 0.9 (the first two, both times).
- **Why temperature 0 is not a guarantee** — Temperature 0 means "always take the best token", so you would expect the same answer every time. Online models can still give different answers.
  Word: deterministic — the same input always gives exactly the same output
  Word: batch — several requests that the server works on together
  - Why computers get slightly different sums when they add in another order: compare `(0.1 + 0.2) + 0.3` with `0.1 + (0.2 + 0.3)` in Python
  - Why the other requests in your batch can change your result
  - What it means for tests: check that the JSON is valid or the number is right, never the exact text
  Learn: [Defeating Nondeterminism in LLM Inference](https://thinkingmachines.ai/blog/defeating-nondeterminism-in-llm-inference/) — read the introduction and "The original sin". The rest is advanced, so skip it
  Done: you can explain why a test that compares exact text may pass on Monday and fail on Tuesday.
- **Log probabilities and perplexity** — These numbers say how surprised the model was by a text. You use them to compare models and to notice when a model is unsure.
  Word: log probability — the logarithm of a token's chance: 0 when the model is certain, more negative when it is less likely
  Word: perplexity — roughly, between how many equally likely tokens the model was choosing. Lower is better
  - Why we add logs instead of multiplying hundreds of small chances
  - How to get perplexity: average the negative logs, then take `exp` of it. Chances of 50%, 25% and 12.5% give 4
  - Why a high chance doesn't mean the sentence is true
  Learn: [Perplexity (Hugging Face docs)](https://huggingface.co/docs/transformers/perplexity) — read the introduction and the formula. Skip the long-text part
  Done: you can calculate the perplexity of those three chances in Python and get 4.
### Build
- **sampler.py on a small model** — Write your own text generator. The model gives the scores, and your code does the choosing.
  1. Run `pip install torch transformers` and load `gpt2` with `AutoModelForCausalLM` and `AutoTokenizer`.
  2. Get the scores for the next token with `model(ids).logits[0, -1]`.
  3. Greedy first: take the best score with `argmax`, add the token, and repeat 50 times.
  4. Add temperature: divide the scores, apply `torch.softmax`, and choose with `torch.multinomial`.
  5. Add top-k, top-p and min-p. Give every removed token the score `-inf`.
  6. Compare the text at temperature 0.2, 1.0 and 2.0.
  Done: your greedy text matches `model.generate(ids, do_sample=False, max_new_tokens=50)`, and a test shows that top-p always keeps at least one token.
- **Token cost explorer** — Write a small script that shows how many tokens different texts need, so you can predict what a prompt will cost.
  1. Prepare four texts of about 1,000 characters: English, Hindi, Python code and JSON.
  2. Turn each into tokens with the tokeniser from the first exercise.
  3. Print one table row per text: characters, tokens, and characters per token.
  4. Print the ten words of each text that were cut into the most tokens.
  Done: the script prints the table, and you have written three sentences: which text costs the most, why, and how to make a prompt cheaper.
### Prove
- Q: What is the difference between top-k and top-p sampling, and when does it matter?
  A: Top-k always keeps the same number of tokens. Top-p keeps as many as it needs to reach a total chance p. When the model is sure, top-p may keep only one token, while top-k still keeps poor ones. When the model is unsure, top-p keeps many.
- Q: Why can the same prompt at temperature 0 return different answers from a hosted API?
  A: Computers round numbers, and the rounding depends on how requests are grouped and on the hardware. If two tokens are almost equal, a tiny difference changes which one wins. Everything after that token is then different.
- Q: Why do LLMs struggle to count letters in a word?
  A: The model sees token numbers, not letters. A word may be only one or two tokens, so its spelling isn't visible. Asking it to spell the word out first, or giving it a code tool, fixes most cases.
### Read
- [Let's build the GPT Tokenizer (Karpathy, video)](https://www.youtube.com/watch?v=zduSFxRajkE) — long and detailed. Watch it when you want to write BPE yourself
- [The Curious Case of Neural Text Degeneration](https://arxiv.org/abs/1904.09751) — the research paper that introduced top-p

## Day 2: Attention from scratch
Goal: Write masked multi-head attention in PyTorch from memory, and explain the shape of every block of numbers in it.
Time: 135
### Learn
- **Query, key and value** — Attention lets each token take information from other tokens. In "The cat slept because it was tired", `it` can look at `cat`.
  Word: vector — a list of numbers. Each token is one vector
  Word: matrix — a table of numbers. A vector times a matrix gives a new vector
  Word: dot product — multiply two vectors position by position and add it up. Higher means a better match
  - Three learned matrices turn each token into a query (what do I need?), a key (what do I offer?) and a value (what do I pass on?)
  - The steps: query times key gives a score, softmax turns scores into weights, and the output is the weighted sum of the values
  - The same for all tokens at once: `softmax(Q @ K.T) @ V`, where `@` multiplies matrices
  Learn: [The Illustrated Transformer (Jay Alammar)](https://jalammar.github.io/illustrated-transformer/) — read "Self-Attention at a High Level", "Self-Attention in Detail" and "Matrix Calculation of Self-Attention"
  Done: you can work out one output by hand. Scores 2, 1 and 0 give weights of 67%, 24% and 9%. With values 10, 20 and 30, the output is about 14.2.
- **Why divide by the square root of d_k** — `d_k` is the length of a key vector. Before softmax, every score is divided by its square root. Without this, one token takes nearly all the attention and the model learns badly.
  Word: gradient — the signal that tells the model, during training, how to change each of its numbers
  Word: variance — how far numbers spread around their average
  - Why scores grow: a longer vector means more products to add up. With 512 random numbers, a typical score is about 23 away from zero, which is the square root of 512
  - What softmax does with such scores: one weight goes to almost 100%, the rest to almost 0%. The gradients then become tiny
  - Why the division helps: it brings the variance of the scores back to about 1 for any length
  Learn: [Let's build GPT (Andrej Karpathy, video)](https://www.youtube.com/watch?v=kCc8FmEb1nY) — watch 1:16:56 to 1:19:11, the chapter on "scaled" self-attention
  Done: you have tried it in Python with `d_k` = 512 and 8 random keys, many times. The biggest weight is about 96% on average without the division, and about 36% with it.
- **Causal masking** — When a model writes, the later tokens don't exist yet. So in attention, a token must not look at the tokens after it. A mask hides them.
  Word: causal mask — a triangle-shaped pattern that blocks every later position
  - The right way: set the scores of later tokens to minus infinity before softmax. Their weight becomes exactly 0
  - The common mistake: set the weights to 0 after softmax and stop there. The rows no longer add up to 1
  - How to test it: change the last token. The outputs of all earlier tokens must stay the same
  - Why it matters tomorrow: without the mask, the model sees the answer while it trains, so its error looks far too low
  Learn: [Understanding and Coding Self-Attention (Sebastian Raschka)](https://magazine.sebastianraschka.com/p/understanding-and-coding-self-attention) — read only the section "Causal Self-Attention". You don't need the paid part at the end
  Done: with scores 1, 2 and 3 in every row, you can write the masked weights: 100% in row one, 27% and 73% in row two, 9%, 24% and 67% in row three.
- **Multi-head attention shapes** — One attention calculation is called a head. Models run several heads side by side, so a token can look for several things at once.
  Word: tensor — a block of numbers with any number of dimensions
  Word: shape — the size of a tensor in each dimension, such as `[2, 10, 512]`
  - The letters: `B` texts, `T` tokens, `C` numbers per token (also called `d_model`), `h` heads. If `C` = 512 and `h` = 8, each head gets a slice of 64
  - Splitting: `x.view(B, T, h, C // h).transpose(1, 2)` gives `[B, h, T, C // h]`
  - The silent bug: `x.view(B, h, T, C // h)` gives the same shape without an error, but mixes different tokens
  - Joining: transpose back, reshape to `[B, T, C]`, and mix the heads with one last matrix
  Learn: [The Illustrated Transformer (Jay Alammar)](https://jalammar.github.io/illustrated-transformer/) — read "The Beast With Many Heads" for the idea. The shapes are in the points above
  Done: you can write the shape after every step for an input of `[2, 10, 512]` with 8 heads. The scores have the shape `[2, 8, 10, 10]`.
- **The quadratic cost** — Every token is compared with every other token. So 1,000 tokens need 1 million scores, and 2,000 tokens need 4 million.
  Word: quadratic — growing with the square: double the input gives four times the cost
  - Where the `T` by `T` table of scores comes from, and why each head needs its own
  - What Flash Attention changes: it never stores the whole table, so it needs far less memory. The work stays quadratic
  - What sliding-window attention changes: each token looks only at the nearest tokens, for example the last 1,000. The cost then grows in step with the length
  Learn: [Optimizing LLMs for Speed and Memory (Hugging Face)](https://huggingface.co/docs/transformers/llm_tutorial_optimization) — read the start of "2. Flash Attention" and stop at the code. It doesn't cover sliding windows: the point above is enough
  Done: you have timed your own code from today's exercise at 256, 512, 1,024 and 2,048 tokens and drawn a plot. At the larger sizes, each doubling should take roughly four times as long.
### Build
- **attention.py with a proof test** — Write the attention layer yourself, then prove with two tests that it is right. Interviewers often ask for exactly this code.
  1. In `attention.py`, write a class `MultiHeadAttention(nn.Module)`. Give it four `nn.Linear(C, C)` layers, for Q, K, V and the output. Each one is a learned matrix.
  2. In `forward(x)`, make Q, K and V, and split each into heads with `view` and then `transpose(1, 2)`.
  3. Calculate the scores with `q @ k.transpose(-2, -1) / math.sqrt(C // h)`.
  4. Mark the later positions with `torch.triu(torch.ones(T, T), diagonal=1).bool()`, and set them to `-inf` with `masked_fill`. Then apply softmax and multiply by V.
  5. Join the heads and apply the output layer.
  6. Test 1: give the same Q, K and V to `F.scaled_dot_product_attention(q, k, v, is_causal=True)`, join the heads in the same way, and compare. `F` is `torch.nn.functional`.
  7. Test 2: change token 5 of the input, run again, and compare the outputs at positions 0 to 4.
  Done: with the same weights, your output and PyTorch's differ by less than 0.00001 (`1e-5`), and changing token 5 never changes the output at positions 0 to 4. You used only `nn.Linear`, matrix multiplication, softmax and masking.
### Prove
- Q: Why do we need separate query, key and value projections?
  A: They have different jobs. If query and key were the same vector, token A would score token B exactly as B scores A, but relations between words often go one way. A separate value lets a token pass on something different from what it was matched on.
- Q: What do multiple attention heads give you over one large head?
  A: Each head has its own softmax, so one token can look strongly at several places for different reasons at the same time. A single head must squeeze all of that into one set of weights. The total work is about the same, because each head handles a smaller slice of the vector.
- Q: What is the time and memory complexity of self-attention, and what are practical mitigations?
  A: With T tokens and vectors of length d, the time grows with T squared times d, and storing the scores takes T squared numbers per head. Flash Attention avoids storing the table. Sliding-window or sparse attention compares each token with fewer others. The simplest fix is to send less text.
### Read
- [Attention in transformers, step-by-step (3Blue1Brown, video)](https://www.youtube.com/watch?v=eMlx5fFNoYc) — the same ideas as animations. It continues the video from day 1, so watch it first if you prefer pictures
- [Tensors (PyTorch tutorial)](https://docs.pytorch.org/tutorials/beginner/basics/tensorqs_tutorial.html) — read this before the exercise if you have never used PyTorch
- [Attention Is All You Need](https://arxiv.org/abs/1706.03762) — the original research paper. Read sections 3.1 to 3.3 slowly, after the rest of the day

## Day 3: Build and train a mini-GPT
Goal: Put together a modern transformer block, train it on Shakespeare, and tell from the loss curve whether training is healthy.
Time: 150
### Learn
- **The pre-norm residual block** — A GPT is a stack of identical blocks. In each block, attention first collects information from other tokens. Then a small network, the MLP, works on each token alone.
  Word: MLP — multi-layer perceptron: a small neural network of two or three matrices with a non-linear function in between
  Word: normalisation — rescaling a vector so that its numbers stay in a healthy range
  Word: residual connection — adding a step's input to its output, so the step only has to learn a change
  - The two lines of a block: `x = x + attn(norm(x))`, then `x = x + mlp(norm(x))`
  - What "pre-norm" means: normalise before each step, not after. This keeps deep stacks stable
  - Why `x +` matters: it gives the gradient a direct road back to the first block
  Learn: [Let's build GPT (Andrej Karpathy, video)](https://www.youtube.com/watch?v=kCc8FmEb1nY) — watch 1:24:25 to 1:37:49: the feedforward layers (his name for the MLP), residual connections and layernorm
  Done: you can draw the block from memory. After today's exercise, you have removed the `x +` parts from a 6-layer model and compared the loss after 500 steps.
- **RoPE position encoding** — Attention alone doesn't know word order: "dog bites man" and "man bites dog" contain the same tokens. RoPE adds the order by turning each query and key by an angle that depends on its position.
  Word: RoPE — rotary position embedding
  - How it works: cut the vector into pairs of numbers and turn each pair like a clock hand. The token at position 10 turns ten times as far as the one at position 1
  - Why the score then depends only on the distance between two tokens, not on where they stand in the text
  - Why it is applied to Q and K but never to V: position should decide who looks at whom, not change what is passed on
  Learn: [Rotary Positional Embeddings (Efficient NLP, video)](https://www.youtube.com/watch?v=o29P0Kpobz0) — watch the first ten minutes. You can skip the experiments at the end
  Done: you have moved all positions up by 10 in your code, and the attention scores stayed the same.
- **RMSNorm and SwiGLU** — RMSNorm is a simpler way to normalise. SwiGLU is a better MLP, in which one half decides how much of the other half gets through.
  Word: RMS — root mean square: square the numbers, take their average, then the square root. For 3 and 4 it is 3.54
  Word: gate — numbers you multiply with others, to let them through or hold them back
  - RMSNorm divides by the RMS and multiplies by a learned scale. The older LayerNorm also subtracts the average
  - SwiGLU is `W2(silu(W1 x) * W3 x)`: three matrices, and `silu`, a smooth function that pushes negative numbers towards zero
  - Why its inner size is about 8/3 of `d_model`, not 4 times: with three matrices, this keeps the number of parameters (learned numbers) the same
  Learn: [The Transformer Block (Dive into Deep Learning)](https://d2l.ai/chapter_transformers/transformer-block.html) — read "RMSNorm" (11.1.2.4) and "The Feed-Forward Network: From GELU to SwiGLU" (11.1.3). Look only at the PyTorch code
  Done: you can count both versions for `d_model` = 384. The old one has 2 × 384 × 1,536 and SwiGLU has 3 × 384 × 1,024. Both give 1,179,648.
- **Cross-entropy and the first loss check** — The loss is one number that says how wrong the model is. You can calculate what it should be before training, and this finds many bugs early.
  Word: cross-entropy — the loss for language models: the average of the negative log of the chance given to the correct next token
  Word: overfitting — learning the training text by heart instead of learning general rules
  - The target is the same text moved one place to the left. For `hello`, the input is `hell` and the target is `ello`
  - An untrained model only guesses, so it should start near `ln(vocabulary size)`. For 65 characters that is 4.17
  - Much higher means bad starting weights. Much lower means a bug, such as a target that was not moved
  - A missing causal mask shows only later, when the training loss falls suspiciously fast
  Learn: [Neural Networks Part 3 (Stanford CS231n notes)](https://cs231n.github.io/neural-networks-3/) — read "Before learning: sanity checks Tips/Tricks". It makes the same two checks for an image model
  Done: you have trained on one single batch until the loss was near zero. If that fails, look for a bug first.
- **The training loop that works** — Training repeats four steps: predict, measure the loss, calculate the gradients, and change the weights a little. A few standard settings keep this stable.
  Word: learning rate — how big each change is
  Word: AdamW — the usual optimiser, the method that changes the weights
  Word: validation loss — the loss on text that the model never trained on
  - Warm-up and cosine decay: the learning rate rises from almost zero at the start, then slowly falls along a curve
  - Gradient clipping at 1.0: gradients that are too large are scaled down, so one bad batch can't ruin the model
  - Reading the curve: training loss down but validation loss up is overfitting. A sudden jump often means the learning rate is too high. A flat line usually means a bug
  Learn: [Interpreting loss curves (Google Machine Learning Crash Course)](https://developers.google.com/machine-learning/crash-course/overfitting/interpreting-loss-curves) — do the four short exercises. The settings above are not on that page
  Done: you have multiplied your learning rate by 30, watched the loss blow up, and can recognise that curve.
### Build
- **mini-GPT on tiny Shakespeare** — Build a small GPT in about 200 lines and teach it to write in the style of Shakespeare. It is the same design as a large model, only much smaller.
  1. Download [input.txt](https://raw.githubusercontent.com/karpathy/char-rnn/master/data/tinyshakespeare/input.txt), about 1.1 million characters. Give each of its 65 different characters a number. Keep the last 10% for validation.
  2. Write the block: your attention from day 2, plus RoPE, RMSNorm and SwiGLU.
  3. Stack the blocks. Use one matrix both to turn token numbers into vectors at the start and to produce the scores at the end (this is called weight tying). Fill the weights with `nn.init.normal_(w, std=0.02)`, or the first loss will be huge.
  4. Check the first loss, then overfit one batch.
  5. Write the training loop: `torch.optim.AdamW`, warm-up, cosine decay, `torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)`, and the validation loss every 250 steps.
  6. Train. With a free Google Colab GPU, try 6 layers, 6 heads, `d_model` 384 and 256 characters of context. On a laptop without a GPU, try 4 layers, 4 heads, 128 and 64, for at least 2,000 steps.
  7. Write new text with your sampler from day 1.
  Done: the first loss is within 0.2 of 4.17. The validation loss goes below 1.7 on a GPU, or below 2.0 for the small laptop model. The generated text has speaker names and line breaks.
### Prove
- Q: Why do modern LLMs use rotary position embeddings instead of learned absolute positions?
  A: With RoPE, the attention score depends on the distance between two tokens. It adds no learned numbers and works inside every layer. Learned absolute positions have no vector for a position beyond the training length. RoPE also gets worse far beyond that length, unless its angles are rescaled.
- Q: Your model's initial loss is 11 with a vocabulary of 50,000. Is something wrong?
  A: No. Pure guessing gives ln(50,000), which is about 10.8, so 11 is healthy. A loss of 30 would point to bad starting weights. A loss of 3 before any training would point to a bug, such as targets that were not moved by one, or a trained model loaded by accident. A missing causal mask doesn't show at the start, only later, when the training loss falls too fast.
- Q: What does the MLP do in a transformer block that attention does not?
  A: Attention moves information between tokens, but it is mostly a weighted average. The MLP changes each token on its own with a non-linear function. In a normal (dense) model it holds most of the parameters, and many researchers think it stores much of the factual knowledge.
### Read
- [nanoGPT (Andrej Karpathy)](https://github.com/karpathy/nanoGPT) — a small, clean GPT. Read `model.py` after you have written yours
- [A Recipe for Training Neural Networks (Andrej Karpathy)](https://karpathy.github.io/2019/04/25/recipe/) — the order in which to look for bugs. Come back to it whenever a model doesn't learn
- [RoFormer: Rotary Position Embedding](https://arxiv.org/abs/2104.09864) — the RoPE research paper. Section 3 has the maths

## Day 4: KV cache, latency and context windows
Goal: Predict how long an LLM request takes and how much memory it needs from its number of input and output tokens.
Time: 130
### Learn
- **The KV cache** — To write token 101, the model needs the keys and values of the first 100 tokens. They never change, so it stores them and calculates only the new ones.
  Word: KV cache — the stored keys and values of all earlier tokens, for every layer
  - Why old keys and values never change: the causal mask means that an earlier token never sees a later one
  - Without a cache, writing token 101 means processing all 100 earlier tokens again. With it, the model processes only the newest token and compares it with the stored keys
  - The price: the cache takes memory, and it grows with every token
  - A classic bug: starting the RoPE positions at 0 again for every new token. The new token needs its real position
  Learn: [Understanding and Coding the KV Cache in LLMs from Scratch (Sebastian Raschka)](https://magazine.sebastianraschka.com/p/coding-the-kv-cache-in-llms) — read from "What Is a KV Cache?" to "2. Forward pass with use_cache flag"
  Done: you can work out how many tokens the model processes for a prompt of 100 tokens and an answer of 20: 2,190 without a cache, 119 with one.
- **Prefill versus decode** — A request has two phases. In prefill, the model reads the whole prompt at once. In decode, it writes the answer one token at a time.
  Word: prompt caching — the provider keeps the KV cache of the start of your prompt and reuses it when you send the same start again
  - Prefill is limited by computing speed, because all prompt tokens are processed together. Decode is limited mostly by how fast numbers can be read from memory
  - So a long prompt makes you wait longer for the first word, and a long answer makes the whole reply slower
  - Why you put the fixed text first: prompt caching works only up to the first token that changed. One change near the start loses nearly everything
  Learn: [Prefill and Decode for Concurrent Requests (Hugging Face blog)](https://huggingface.co/blog/tngtech/llm-performance-prefill-decode-concurrent-requests) — read "The Two Stages of Token Generation: Prefill and Decode"
  Done: you can say which request starts later and which one ends later: 5,000 tokens in and 50 out, or 50 in and 1,000 out. Today's second exercise lets you check it.
- **TTFT, TPOT and total latency** — Latency means waiting time. Two numbers describe it for an LLM: how long until the first token, and how long for each token after that.
  Word: TTFT — time to first token
  Word: TPOT — time per output token, also called inter-token latency
  Word: p95 — the time within which 95 of 100 requests finish. p50 is the middle one
  - The formula: total = TTFT + TPOT × (output tokens − 1)
  - Why you record p50 and p95, not the average: an average hides the slow requests that users complain about
  - Why agents feel slow: 8 calls, one after the other, wait for 8 first tokens. Fewer steps usually help more than a faster model
  Learn: [Metrics (NVIDIA NIM benchmarking docs)](https://docs.nvidia.com/nim/benchmarking/llm/metrics) — read "Time to First Token", "End-to-End Request Latency" and "Inter-token Latency"
  Done: you can calculate the total for a TTFT of 0.4 seconds, a TPOT of 0.02 seconds and 300 output tokens: 6.38 seconds.
- **KV cache memory and GQA** — The cache can need more memory than you expect, and every user needs their own. This often decides how many users one GPU can serve.
  Word: GQA — grouped-query attention: a group of query heads shares one key head and one value head
  Word: GiB — 1,024 × 1,024 × 1,024 bytes, a little more than a gigabyte
  - The formula: 2 × layers × key-value heads × head size × tokens × bytes per number. The 2 is for keys and values
  - An example: 32 layers, 32 heads, head size 128, 8,192 tokens and 2 bytes per number need 4 GiB for one request
  - With GQA and only 8 key-value heads, the same request needs 1 GiB
  - Multi-query attention goes furthest: all query heads share one key-value head. It has the smallest cache, but loses some quality
  Learn: [Mastering LLM Techniques: Inference Optimization (NVIDIA)](https://developer.nvidia.com/blog/mastering-llm-techniques-inference-optimization/) — read "LLM memory requirement", "Multi-query attention" and "Grouped-query attention"
  Done: you can calculate the 4 GiB and the 1 GiB in Python, and say what 50 users at the same time would need.
- **Mixture of Experts and long context limits** — Two facts for comparing models. Some models use only a small part of themselves for each token. And models don't read every part of a long text equally well.
  Word: Mixture of Experts (MoE) — a design with many MLPs, called experts, where a small router sends each token to only a few of them
  Word: context window — the largest number of tokens a model can handle in one request
  - Why MoE is fast but still needs a lot of memory: Mixtral 8x7B computes like a model with 12 billion parameters, but all 47 billion must be in memory
  - "Lost in the middle": facts in the middle of a long text are missed more often than facts at the start or the end
  Learn: [Mixture of Experts Explained (Hugging Face)](https://huggingface.co/blog/moe) — read "What is a Mixture of Experts (MoE)?". For long texts, the paper "Lost in the Middle" is under Read
  Done: you have hidden one fact at the start, the middle and the end of a long text, asked for it several times, and noted how often it was found.
### Build
- **Cached generation benchmark** — Add a KV cache to your mini-GPT and measure what it saves. Explaining this plot is a good interview story.
  1. Add a `use_cache` option to your attention class. Store K and V after you split them into heads, and add the new ones with `torch.cat([old, new], dim=2)`.
  2. In the first step, send the whole prompt. After that, send only the newest token. It needs no mask, because nothing comes after it.
  3. Give RoPE the right position: the number of tokens already in the cache.
  4. Write 200 tokens by always taking the best one, once with the cache and once without. Don't cut the text to the training length, or the two runs will differ.
  5. Measure each token with `time.perf_counter()` and plot both lines with `matplotlib`.
  Done: the 200 tokens are identical with and without the cache. In the plot, the time per token stays roughly flat with the cache and rises without it.
- **Latency probe for a real API** — An API lets your program send a prompt over the internet and get the answer back. Measure a real model this way, and check whether your formula from today predicts the time.
  1. Choose a provider and create an API key, following its quickstart page. Keep the key in an environment variable, never in your code.
  2. Turn reasoning (hidden thinking before the answer) off, or set it to the lowest level the model allows. For Claude that is `output_config={"effort": "low"}`. For OpenAI, set `reasoning={"effort": ...}`: the allowed values depend on the model.
  3. Write a function that streams the answer, which means it arrives in small pieces. Note the time of sending, of the first piece of text and of the last one, and read the number of output tokens from `usage`.
  4. Test three prompt sizes and two answer sizes, 10 times each. Start every prompt with a new random ID (`uuid.uuid4()`), so that prompt caching can't hide the prefill time.
  5. Print the p50 and p95 of TTFT and TPOT, for example with `numpy.percentile`.
  6. Calculate the total time with the formula and compare it with the real one.
  Done: the script prints the table, and the formula is within 20% of the real total time for the middle (median) run.
### Prove
- Q: What exactly does a KV cache store and what does it save?
  A: It stores the key and value vectors of all earlier tokens, for every layer. To write a new token, the model then calculates only that token and compares it with the stored keys, instead of processing the whole text again. The price is memory, which grows with the length of the text and the number of users.
- Q: Users complain that the first word takes four seconds but then text is fast. What do you do?
  A: This is a TTFT problem, so I look at waiting in the queue and at prefill, not at decode. I shorten the prompt, put the fixed text first and turn on prompt caching, and send fewer documents. I also check for slow steps before the model call, such as a search. A shorter answer would not help.
- Q: How does grouped-query attention differ from multi-query attention?
  A: In multi-query attention, all query heads share one key-value head. That gives the smallest cache but loses some quality. In grouped-query attention, each group of query heads shares one. It keeps most of the quality and makes the cache smaller by the size of the group.
### Read
- [Transformer Inference Arithmetic](https://kipp.ly/p/transformer-inference-arithmetic) — more memory and speed calculations. Do them with a pencil
- [Lost in the Middle](https://arxiv.org/abs/2307.03172) — the research paper that measured where models miss facts in long texts
- [GQA: Training Generalized Multi-Query Transformers](https://arxiv.org/abs/2305.13245) — the research paper on grouped-query attention, short and clear

## Day 5: How models are trained, and choosing one
Goal: Explain how a model that only continues text becomes a reasoning assistant, and defend a choice of model with your own measurements.
Time: 125
### Learn
- **Pre-training and what a base model is** — Pre-training means predicting the next token over a huge amount of text. The result is a base model. It continues text, but it doesn't really answer questions.
  Word: base model — a model straight after pre-training, before it has learned to chat
  Word: benchmark — a public test that is used to compare models
  Word: contamination — test questions that were already in the training text
  - Where the text comes from: collect web pages (crawling), remove copies, remove poor pages, and mix the sources
  - Why a base model may answer a question with more questions: on web pages, questions often stand in lists
  - Why you shouldn't trust one public score: with contamination, the model may already have seen the answers
  Learn: [Deep Dive into LLMs like ChatGPT (Andrej Karpathy, video)](https://www.youtube.com/watch?v=7xTGNNLPyMI) — watch 1:00 to 7:47 for the data, and 42:52 to 59:23 for a base model in action
  Done: you have given `gpt2`, a base model, the text "What is the capital of France?" and can explain why it writes on instead of answering.
- **Supervised fine-tuning and chat templates** — Supervised fine-tuning (SFT) trains the base model on example conversations, so it learns to answer. A chat template turns each conversation into one text, with special tokens that mark who is speaking.
  Word: fine-tuning — more training of a finished model, on a smaller and more specific set of examples
  Word: chat template — the exact text format a chat model was trained with, for example `<|im_start|>user`
  - Why the loss is usually counted only on the assistant's tokens: the model should learn to write answers, not the user's questions
  - How to see a template: `tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)`
  - What `add_generation_prompt` does: it adds the tokens that say "now the assistant speaks"
  - A common real bug: using another model's template. There is no error, the answers just get worse
  Learn: [Chat templates (Hugging Face docs)](https://huggingface.co/docs/transformers/chat_templating) — read from the start to the end of "add_generation_prompt"
  Done: you have printed the template of `HuggingFaceTB/SmolLM2-135M-Instruct`, and compared its answers with the right template and a wrong one.
- **RLHF and DPO** — After SFT, the model can answer, but some answers are better than others. So people compare two answers and choose one. RLHF and DPO are two ways to learn from these choices.
  Word: RLHF — reinforcement learning from human feedback
  Word: DPO — direct preference optimisation
  Word: reward model — a model trained to score an answer the way people would
  - RLHF: train a reward model, then let the LLM write answers and push it towards high scores. The usual method is called PPO. A penalty (the KL penalty) keeps the LLM close to where it started
  - DPO: no separate reward model. It trains directly on the pairs, making the chosen answer more likely and the rejected one less likely
  - What goes wrong: reward hacking (tricks that score well), sycophancy (agreeing with the user), and long answers that only look better
  Learn: [How LLMs Learn to Be Helpful (ByteByteGo)](https://blog.bytebytego.com/p/how-llms-learn-to-be-helpful-rlhf) — read the sections "Preferences", "RLHF", "DPO" and "Reward Hacking"
  Done: you can explain both methods to a friend in four sentences, and give one example of reward hacking.
- **Reinforcement learning with verifiable rewards** — In maths and code, a program can check the answer. So the model tries each problem many times, and training strengthens the way of thinking in the tries that pass.
  Word: reinforcement learning — learning by trying and getting a reward
  Word: GRPO — group relative policy optimisation: it compares each try with the average of its group
  - A small example: 2 of 8 tries are right, so the average reward is 0.25. A right try is 0.75 above it, a wrong one 0.25 below
  - How this differs from PPO, which needs a second network to estimate how good a try is
  - What came out of it: long thinking before the answer, with the model noticing and fixing its own mistakes
  - The limit: it works best where success is cheap to check. No program can check good advice
  Learn: [Understanding the DeepSeek R1 Paper (Hugging Face course)](https://huggingface.co/learn/llm-course/chapter12/3) — read "The Breakthrough 'Aha' Moment" and "The Algorithm: Group Relative Policy Optimization (GRPO)". Skip the pseudocode
  Done: you can name two tasks where a program can check the answer and two where it can't.
- **Choosing a model on evidence** — Don't choose the model with the best public score. Test a few models on your own task, and compare what one correct answer costs.
  Word: licence — the rules for how you may use a model you download
  - What to compare: quality on your task, p95 latency, price per solved task, context window, what happens to your data, and the licence. For agents, also how reliably it calls tools (functions in your code)
  - Why a cheap model can cost more: at $1.00 per 100 tasks with 50 solved, a solved task costs 2 cents. At $1.50 with 90 solved, it costs 1.7 cents
  - Reasoning models are better at problems with many steps, but slower. Test low and high reasoning effort on the same cases
  Learn: [How to Choose the Right LLM for Your Projects (freeCodeCamp)](https://www.freecodecamp.org/news/choose-the-right-llm-for-your-projects-benchmarking-guide/) — read "Why Public Benchmarks Aren't Enough", "Step 1" and "Common Pitfalls to Avoid"
  Done: you can name the three things that matter most for your own project, in order, and say why.
### Build
- **Model bake-off** — Test three models on the same 20 questions and choose one with numbers. This is a common task at work, and a good story for interviews.
  1. Choose a task you care about. Write 20 test cases in a file `cases.jsonl`, one JSON object per line, each with an input and the correct answer.
  2. Make 8 of them extraction (find a date or an amount in a text), 6 reasoning, and 6 tool choice.
  3. For tool choice, describe three tools in the prompt and ask only for the name of the right one. Real tool calling comes on day 10.
  4. Write a small check in code for each kind: the same text after `.strip().lower()`, or the same number.
  5. Run three models from any providers on all 20 cases. Save each answer, its time and its input and output tokens.
  6. Calculate the cost: tokens × price per million tokens ÷ 1,000,000, with input and output counted separately. Use the prices on each provider's website.
  Done: a table shows accuracy, p95 latency, cost per 100 cases and cost per correct answer for each model. Under it is one paragraph with your decision and what would change it.
### Prove
- Q: How does DPO differ from RLHF with PPO?
  A: RLHF with PPO first trains a separate reward model. Then the LLM writes new answers, and PPO pushes it towards high scores. DPO skips the reward model and trains directly on pairs of a chosen and a rejected answer, compared with a frozen copy of the model. It is simpler and more stable, but it usually learns only from the pairs you give it.
- Q: Why did reinforcement learning with verifiable rewards improve reasoning so strongly?
  A: A program checks the answer, so the reward is hard to fool and you can have as much of it as you want. The model can try many ways to solve a problem, and training strengthens the ones that work, such as checking itself and going back. A learned reward model makes more mistakes and is easier to trick.
- Q: When would you not choose a reasoning model?
  A: For simple extraction, sorting into classes or routing, when the first word must come quickly, or when there are so many requests that the hidden thinking tokens become most of the cost. I would test a smaller model without reasoning on my own cases first, and pay for reasoning only where it gives more correct answers.
### Read
- [Deep Dive into LLMs like ChatGPT (Andrej Karpathy, video)](https://www.youtube.com/watch?v=7xTGNNLPyMI) — the whole video takes 3.5 hours and covers everything from today. Watch it in parts, for example at the weekend
- [Direct Preference Optimization](https://arxiv.org/abs/2305.18290) — the DPO research paper. Sections 1 and 4 are enough
- [DeepSeek-R1](https://arxiv.org/abs/2501.12948) — the research paper that showed how reinforcement learning alone can produce reasoning

## Day 6: LLM API mastery
Goal: Build an API client you would trust in production, with streaming, retries and exact cost tracking.
Time: 140
### Learn
- **Stateless messages and roles** — Most chat APIs remember nothing between two calls. So you send the whole conversation again each time, as a list of messages. Each message has a role that says who wrote it.
  Word: stateless — the server keeps nothing from your last call
  Word: role — `system` or `developer` for your rules, `user` for the person, `assistant` for the model. Some APIs add `tool` for results of your functions
  - Content blocks: one message can hold several parts, such as text, an image and a tool call
  - Why long chats get expensive: if every turn adds 100 tokens, 10 turns send 5,500 input tokens in total, but 20 turns send 21,000
  - Some APIs can store the conversation for you. You still pay for all its tokens on every call
  Learn: [Using the Messages API (Claude docs)](https://platform.claude.com/docs/en/build-with-claude/working-with-messages) — read "Basic request and response" and "Multiple conversational turns", with Python selected
  Done: you have removed one assistant message from the list, asked a follow-up question, and can explain why the reply went wrong.
- **Streaming over server-sent events** — With streaming, the answer arrives in small pieces while the model is still writing. The user sees the first words quickly, even if the full answer takes a minute.
  Word: server-sent events (SSE) — a simple format in which a server sends many small messages over one open connection
  Word: delta — the new piece in one event, for example the next few letters
  - The order of events: message start, many deltas, then a message end with the token counts
  - The arguments of a tool call arrive as pieces of unfinished JSON. Collect them, and read the JSON only when the block has ended
  - A common mistake: status 200 only means that the answer has started. It can still break off, so check that the end event came
  Learn: [Streaming messages (Claude docs)](https://platform.claude.com/docs/en/build-with-claude/streaming) — read "Event types" and "Content block delta types"
  Done: you have switched off your Wi-Fi in the middle of a stream, and decided what your code does with the half answer.
- **Stop reasons as control flow** — Every reply says why the model stopped. Check this before you use the text, because an answer that was cut off can look fine.
  Word: stop reason — the field that says why the model stopped writing
  - The main cases: it finished, it wants a tool, it reached the token limit, or it refused. Claude calls them `end_turn`, `tool_use`, `max_tokens` and `refusal`
  - OpenAI's Responses API uses other names: look at `status` and `incomplete_details`
  - Claude also has `pause_turn`, which means: send this reply back, so that I can continue
  - Why you write one branch of code for each case, and an error for a case you don't know
  Learn: [Stop reasons and fallback (Claude docs)](https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons) — read "Quick reference", "max_tokens" and "Always check stop_reason"
  Done: you have asked for JSON with a limit of 20 output tokens, got an empty or broken answer, and your code reports it instead of using it.
- **Errors, retries and idempotency** — API calls fail sometimes. Some errors go away if you try again, others never will. A good client knows the difference and waits before it retries.
  Word: exponential backoff — waiting longer after every failure, for example 1, 2, 4 and 8 seconds
  Word: jitter — a random part in the waiting time, so that many programs don't all retry at the same moment
  Word: idempotency key — a unique ID you send with an action, so that a repeated request doesn't do it twice
  - Retry 429 (too many requests), 500, 502, 503, 529 (overloaded) and timeouts. If the reply has a `Retry-After` header, wait that long
  - Never retry 400 (bad request) or 401 (wrong key). The same request will fail again
  - Set two time limits: one for connecting, one for waiting for data
  - The OpenAI and Claude libraries already retry twice. With your own 3 tries around them, that makes up to 9
  Learn: [Timeouts, retries, and backoff with jitter (Amazon)](https://builder.aws.com/content/3EumjoZascWd1oZiEgL8ORlv3qE/timeouts-retries-and-backoff-with-jitter) — read all of it. It is the classic text on this topic
  Done: for each number above, you can say "retry" or "don't retry", and why.
- **Usage and cost accounting** — Every reply has a `usage` field with exact token counts. Use these numbers for the cost, never your own estimate.
  Word: cache read — input tokens taken from the prompt cache, at a much lower price
  Word: cache write — input tokens saved to the cache. They have their own price too
  - OpenAI's `input_tokens` includes the cached tokens, and its `output_tokens` includes the hidden reasoning. Claude's `input_tokens` leaves the cached ones out
  - So split them into four groups: normal input, cache read, cache write and output. Then nothing is counted twice
  - Cost = tokens × price for each group, added up. Keep the prices in a table with a date, because they change
  - Reasoning costs money too: ask one hard question at low and at high effort, and compare
  Learn: [Prompt caching (Claude docs)](https://platform.claude.com/docs/en/build-with-claude/prompt-caching) — read "How prompt caching works" and "Tracking cache performance"
  Done: you can calculate the cost of 2,000 normal input, 10,000 cache read and 500 output tokens at $4, $0.20 and $20 per million: 2 cents.
### Build
- **llm_client.py** — Write one small client that works the same way for two providers. You will use it for the rest of this track, so make it solid.
  1. Create a dataclass `LLMResult` with the text, tool calls, stop reason, token counts, cost and latency. Give every field a type.
  2. Write `complete(messages)` for the first provider with its official library, then for the second one. Both return an `LLMResult`. Create the clients with `max_retries=0`, because you write the retries yourself.
  3. Translate the stop reasons of both providers into your own names, such as `done`, `tool_call`, `cut_off` and `refused`.
  4. Add retries: at most 4 tries, waiting `random.uniform(0, min(30, 2 ** attempt))` seconds, or as long as `Retry-After` says.
  5. Write `stream(messages)`. It hands out pieces of text and raises your own `StreamBroken` error if the end event never comes.
  6. Write one JSON line per call to a log file: time, model, tokens, cost, latency and stop reason. Never log the API key.
  7. Test without the real API: `pip install pytest pytest-httpserver` gives you a fake server. Pass its address to the client as `base_url`.
  Done: the tests prove four things. A 429 followed by a good reply works. A 400 is never retried. A cut-off answer is reported. A broken stream raises an error.
### Prove
- Q: Which LLM API errors should be retried, and how?
  A: Retry rate limits (429), overload, other 5xx errors and network timeouts. Wait longer after each failure, add a random part, respect `Retry-After`, and stop after a few tries or when the total time is up. Don't retry bad requests or wrong keys. If the call also does something, such as sending an email, protect it with an idempotency key.
- Q: Why does a long conversation become expensive so quickly?
  A: Chat APIs are stateless, so every turn sends all earlier turns again. The total input grows roughly with the square of the number of turns. Prompt caching makes the repeated part cheaper. Cutting or summarising old turns makes you send less.
- Q: Your JSON parser fails on two percent of LLM responses. What do you check first?
  A: The stop reason. If the model reached the token limit, the JSON was cut off, so I raise the limit or ask for less. Then I check for refusals, which contain no JSON. Only after that do I look at formatting, which structured output (the API forces the answer to match a format) should solve.
### Read
- [Streaming API responses (OpenAI docs)](https://developers.openai.com/api/docs/guides/streaming-responses) — compare its events with Claude's
- [Exponential Backoff and Jitter (AWS)](https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/) — short, with graphs that show why the random part matters so much
- [Claude API errors (Claude docs)](https://platform.claude.com/docs/en/api/errors) — the full list of error codes, and what the library retries for you

## Day 7: Production async Python
Goal: Run hundreds of model calls at the same time, without hanging, losing work or breaking rate limits.
Time: 135
### Learn
- **The event loop and blocking calls** — A model call is mostly waiting. Async Python uses that time: while one call waits for its answer, others can start. All of this happens in one thread, like one waiter who serves ten tables.
  Word: event loop — the part of Python that decides which waiting function runs next
  Word: coroutine — a function written with `async def`. It can pause at `await`, and only there
  Word: blocking call — a call that holds the thread until it is finished, such as `time.sleep(2)` or `requests.get`
  - Why one blocking call freezes all the others, even if they have nothing to do with it
  - For waiting: use an async library, such as `httpx.AsyncClient`. If there is none, wrap the call in `await asyncio.to_thread(...)`
  - For heavy calculation: use separate processes, because one Python process normally runs one thread's code at a time
  Learn: [How asyncio works (Python docs)](https://docs.python.org/3/howto/asyncio.html) — read "The event loop" and "Blocking the event loop"
  Done: you have run ten coroutines that each wait 0.2 seconds. With `asyncio.sleep` they take 0.2 seconds together, with `time.sleep` 2 seconds.
- **TaskGroup versus gather** — Both run many coroutines at the same time. The difference shows when one of them fails.
  Word: task — a coroutine that the event loop has started to run in the background
  Word: `ExceptionGroup` — one error that contains several errors. You catch it with `except*`
  - `asyncio.gather` gives you the first error, but the other tasks keep running, and keep costing money
  - `asyncio.TaskGroup` (Python 3.11 or newer) cancels the others, waits until they have stopped, then raises an `ExceptionGroup`
  - `gather(..., return_exceptions=True)` puts errors in the result list. If you forget to check, you use an error as if it were an answer
  Learn: [Structured Concurrency in Python (Design Gurus)](https://www.designgurus.io/blog/asyncio-taskgroup-vs-gather) — read from "What asyncio.gather does when one task fails" to "ExceptionGroup and except*"
  Done: you have run three tasks in which the second fails, and can say what happens to the third one in each version.
- **Limiting concurrency** — If you start 5,000 calls at once, the provider refuses most of them. You need two limits: how many run at the same time, and how many start per minute.
  Word: semaphore — a counter that lets only a fixed number of tasks in. The next one waits until another leaves
  Word: token bucket — a counter that refills at a steady speed. Every call takes one out, and waits if it is empty
  Word: queue — a waiting line: one side puts work in, workers take it out
  - Why a semaphore of 10 is not enough: if each call takes half a second, that is 1,200 calls per minute
  - Providers limit both requests and LLM tokens per minute
  - 5,000 waiting tasks need about 7 MB. An `asyncio.Queue(maxsize=100)` with 20 workers needs less than 0.1 MB
  Learn: [Rate Limiters (asyncio for AI Applications)](https://abdulsaleh.github.io/asyncio-for-ai/rate-limiters.html) — read "Challenge" and "Step 2", try it, then read its solution. It remembers the times of recent calls, which does the same job
  Done: you can explain which limit a semaphore gives, and which one it doesn't.
- **Timeouts and cancellation** — A call that never ends must not block your program for ever. A timeout stops it from outside. Your code then gets a chance to clean up.
  Word: cancellation — asking a task to stop. Python raises `CancelledError` at the `await` where the task is waiting
  Word: deadline — a fixed point in time by which everything must be finished
  - `async with asyncio.timeout(10):` cancels the work inside after 10 seconds, and you get a `TimeoutError`
  - Put the clean-up in `finally`, because it runs in every case
  - Never catch `CancelledError` and carry on: the task then can't be stopped. `except Exception` is safe, because it doesn't catch it (since Python 3.8)
  - Give a whole agent run one deadline, not only each single call
  Learn: [Coroutines and tasks (Python docs)](https://docs.python.org/3/library/asyncio-task.html) — read "Timeouts" and "Task cancellation"
  Done: you have run the `poll()` example from "Suppressing cancellation", and can explain why it never ends.
- **Pydantic v2 and strict typing** — Data from outside can be wrong: a user's input, a model's answer, the arguments of a tool. Pydantic checks it against a class that you write, and raises a clear error if it doesn't fit.
  Word: type hint — a note in the code that says which type is expected, such as `age: int`
  Word: discriminated union — several possible classes, where one field, such as `type`, says which one it is
  - `Field(ge=0)` allows only 0 or more. `field_validator` runs your own check
  - `model_validate_json(text)` reads and checks JSON in one step
  - Two quiet surprises: `"5"` becomes 5, and unknown fields are ignored. `ConfigDict(strict=True, extra="forbid")` turns both into errors
  - mypy finds wrong types without running the code: `pip install mypy`, then `mypy --strict llm_client.py`
  Learn: [Models (Pydantic docs)](https://pydantic.dev/docs/validation/latest/concepts/models/) — read "Basic model usage", "Data conversion" and "Extra data"
  Done: you have a class that refuses `{"n": "5"}`, `{"n": -1}` and an unknown field, each with its own error.
### Build
- **Async batch runner** — Write `run_batch`, a function that sends many inputs to a model safely. You will use it for every test with many cases later in this track.
  1. Start with `async def run_batch(items, fn, concurrency, rpm, item_timeout, deadline)`. Here `fn` is the async function to call for each item, and `rpm` means requests per minute.
  2. Put all items with their index in an `asyncio.Queue`. Start `concurrency` workers in a `TaskGroup`. Each worker takes an item until the queue is empty.
  3. Before each call, wait for your rate limiter. Around each call, use `asyncio.timeout(item_timeout)`.
  4. Catch `Exception` for each item and save a record: index, success or error, and the value. Return the records in the order of the input.
  5. Write each record at once to a JSONL file (a text file with one JSON object per line). At the start, read this file and skip the items that are finished.
  6. Put `asyncio.timeout(deadline)` around everything. Items that didn't run get the error "deadline".
  7. Test with a fake `fn` that only sleeps, counts how many copies run at once, and fails for one item.
  Done: the tests prove three things. Never more than `concurrency` calls run at once. One failure doesn't stop the others. After Ctrl+C, a second run skips the finished items.
### Prove
- Q: When should you use asyncio, threads or processes?
  A: Asyncio is for many calls that wait for the network, if there is an async library. Threads are for blocking libraries that I can't replace. Processes are for heavy calculation in Python. The reason is the global interpreter lock (GIL): in standard Python, only one thread runs Python code at a time, so threads don't make calculation faster.
- Q: Why prefer TaskGroup over gather?
  A: With a TaskGroup, no task can live longer than the block that started it. If one fails, the others are cancelled, and all errors are reported together in an `ExceptionGroup`. With `gather`, I get the first error while the other tasks keep running in the background. They cost money and may still change something later.
- Q: A semaphore of 10 is set but you still get rate-limited. Why?
  A: A semaphore limits how many calls run at the same time, not how many start per minute. If each call takes half a second, 10 places make about 1,200 calls a minute. I add a token bucket for requests and for tokens per minute. All programs that use the same API key must share it.
### Read
- [Notes on structured concurrency (Nathaniel J. Smith)](https://vorpus.org/blog/notes-on-structured-concurrency-or-go-statement-considered-harmful/) — the idea behind TaskGroup. Long, but easy to read
- [Queues (Python docs)](https://docs.python.org/3/library/asyncio-queue.html) — the example at the end shows workers that share one queue
- [Unions (Pydantic docs)](https://pydantic.dev/docs/validation/latest/concepts/unions/) — read "Discriminated unions" when you need several message types

## Day 8: Prompt engineering as engineering
Goal: Change a prompt with evidence: keep versions of it, test every change, and stop guessing.
Time: 125
### Learn
- **Anatomy of a working prompt** — Think of the model as a clever new colleague who knows nothing about your company. A good prompt tells it everything such a person would need, in a clear order.
  Word: tag — a pair of markers around a piece of text, such as `<document>` and `</document>`, that shows where it starts and ends
  - A useful order: role and goal, background, rules, output format, examples, then the input
  - With long documents, put them at the top and the question at the end
  - Give the reason for a rule. "Keep it under 50 words, because it is read on a phone" also helps in cases that you didn't mention
  - Put text from users or documents in tags, so that the model can tell it from your instructions
  Learn: [Prompting best practices (Claude docs)](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices) — read "Be clear and direct", "Add context to improve performance", "Structure prompts with XML tags" and "Long context prompting"
  Done: you have deleted one section of a prompt at a time and noted which answers get worse. A section that changes nothing can go.
- **Few-shot examples** — Instead of describing what you want, show it. Three to five pairs of input and right answer often teach a format better than a long explanation.
  Word: few-shot — a prompt that contains a few solved examples. With no examples it is called zero-shot
  - Models also copy patterns that you didn't intend. If all your examples are "positive", the model says "positive" too often
  - So mix the labels, the lengths and the order
  - Include one hard case, and one where the right answer is "unknown"
  - Examples cost tokens on every call, so check now and then if you still need them
  Learn: [Prompt engineering (OpenAI docs)](https://developers.openai.com/api/docs/guides/prompt-engineering) — read "Few-shot learning"
  Done: you have tested five examples with the same label against five mixed ones, on the same ten inputs, and counted the difference.
- **Reasoning and decomposition** — A model writes one token after another, and each new token depends on the ones before. If it writes the steps first, the answer can build on them.
  Word: chain of thought — the steps that a model writes down before its answer
  Word: decomposition — splitting one big task into smaller ones, for example first find the facts, then write the summary
  - For a model without built-in reasoning, "think step by step" often helps with maths and logic
  - Reasoning models already do this by themselves. Give them the goal and the limits, not a list of steps
  - In JSON, put the field `reasoning` before `answer`. The other way round, the answer is fixed first, and the reasoning only defends it
  Learn: [Chain-of-Thought Prompting (Prompt Engineering Guide)](https://www.promptingguide.ai/techniques/cot) — read "Chain-of-Thought (CoT) Prompting" and "Zero-shot COT Prompting"
  Done: you have tried both orders on ten maths questions with a small model, and counted the right answers.
- **Prompts as versioned code** — A prompt changes what your program does, just as code does. So treat it like code: keep it in a file, give it a version, and test it before you use it.
  - Save the ID, version, model name and settings together with the text
  - Fill in the changing parts through named variables with types, not by gluing strings together
  - Write the version into the log of every call. Then you can find out which prompt gave a bad answer
  - Use an exact model name. A new model is also a change, and needs the same tests
  - A common mistake: editing the live prompt because one user complained. That can break ten other cases
  Learn: [How should I version and manage prompts? (Hamel Husain)](https://hamel.dev/blog/posts/evals-faq/how-should-i-version-and-manage-prompts.html) — read all of it, it is short
  Done: you can name the four things you save next to a prompt, and say why each one matters.
- **Regression testing prompts** — A change can fix one case and break another. You only see this if you run the same set of cases before and after every change.
  Word: regression — something that worked before and is broken after a change
  Word: grader — the part that decides if an answer is right. It can be code, or another model (a judge model)
  Word: held-out set — cases that you put aside and only use at the end
  - Collect 30 or more cases: normal ones, rare ones, ones that try to trick the model, and old failures
  - Prefer graders in code, such as "is exactly equal" or "contains this word". Use a judge model only where code can't decide
  - Run each case several times, because answers vary
  - Change one thing at a time. Without a held-out set, you may only fit the prompt to your own cases
  Learn: [Your AI Product Needs Evals (Hamel Husain)](https://hamel.dev/blog/posts/evals/) — read "Level 1: Unit Tests" with its three steps
  Done: you can explain why 38 of 40 on the visible cases doesn't prove that the prompt is good.
### Build
- **promptlab** — A small command-line tool that compares two versions of a prompt. The test task is sorting support tickets into groups such as billing, delivery, technical and other.
  1. Save each prompt as a file, for example `prompts/ticket_v1.md`. Put the ID, version, model and settings at the top, and the text below.
  2. Write 40 cases in a JSONL file. Each line has an input, the right label and a kind: normal, rare, trick or old failure. Mark 10 of them as held-out.
  3. Write the grader. It checks that the answer is exactly the right label.
  4. Run all cases with `run_batch` from Day 7, three times each. Save every answer with the prompt version and the cost.
  5. Write the command `python promptlab.py compare v1 v2` with Python's `argparse`. It prints the pass rate, the cost, and every case whose result changed.
  6. Write version 2, then version 3. Change only one thing each time, and compare before you go on.
  Done: version 3 passes more of the 40 cases than version 1, and the report shows at least one regression that you caught on the way.
### Prove
- Q: How do you know that a prompt change is an improvement?
  A: I run the old and the new prompt on the same fixed cases, several times each. Then I compare the pass rate for each kind of case, the cost and the latency. I read every case that changed, in both directions. At the end I check the held-out cases, because after many changes a prompt can fit only the cases I have seen.
- Q: Why should reasoning come before the answer in structured output?
  A: The model writes from left to right. If the answer comes first, it is fixed before any step is written, and the reasoning only defends it. If the reasoning comes first, the answer can use it. For models with built-in reasoning the difference is smaller, because they think before they write.
- Q: What are the risks of few-shot examples?
  A: The model may copy patterns that I didn't intend, such as the most common label, the length, the tone or the order. The examples also cost tokens on every call, and they become wrong when the rules change. So I use a few mixed examples, include rare cases, and test now and then whether I can remove them.
### Read
- [Reasoning models (OpenAI docs)](https://developers.openai.com/api/docs/guides/reasoning) — read "Advice on prompting"
- [Prompt Engineering (Lilian Weng)](https://lilianweng.github.io/posts/2023-03-15-prompt-engineering/) — read "Few-shot" to see how the choice and order of examples change results. It is harder than the other pages
- [Define success criteria and build evaluations (Claude docs)](https://platform.claude.com/docs/en/test-and-evaluate/develop-tests) — read "Grade your evaluations" for code graders and judge models

## Day 9: Structured output
Goal: Get data from a model that has the right shape and the right content, and handle the cases where you can't.
Time: 125
### Learn
- **JSON Schema for LLMs** — Your code needs fixed fields, such as a name and a price, not a friendly paragraph. A schema describes these fields. You send it to the model with the prompt.
  Word: schema — a description, written in JSON, of the fields and types that a JSON object has
  Word: nullable — allowed to be `null`, which means "there is no value"
  - The keywords to know: `type`, `required`, `description`, `enum` (one value from a fixed list), `anyOf` (one of several forms) and `$defs` (named parts you can use again)
  - `"additionalProperties": false` forbids fields that you didn't list
  - Many APIs have a strict mode that knows only part of JSON Schema. OpenAI's wants every field listed as required. For a value that may be missing, use `"type": ["string", "null"]`
  - The model reads names and descriptions. `invoice_total_in_rupees` works better than `data`
  Learn: [Creating your first schema (JSON Schema)](https://json-schema.org/learn/getting-started-step-by-step) — read from "Create a schema definition" to "Define optional properties"
  Done: you can write the schema for a person with a name, an age and an optional phone number, without looking.
- **Constrained decoding** — How can an API promise correct JSON? At each step the model gives every token a probability. The server sets it to zero for each token that would break the schema, so the model can't choose it.
  Word: grammar — a set of rules that says what may come next. The server builds it from your schema
  - Example: after `{"age":` only a number can follow, so all letters are blocked
  - This guarantees the shape, not the truth. `{"age": 200}` fits the schema too
  - If a field is required and can't be null, the model has to write something. So it invents a value
  Learn: [A Guide to Structured Outputs (Aidan Cooper)](https://www.aidancooper.co.uk/constrained-decoding/) — read "What Is Structured Generation?", "What Is Constrained Decoding and How Does It Work?" and "Remember: the model does not know the constraints in advance"
  Done: you have asked for the phone number in a text that has none, with and without a nullable field, and seen the invented number.
- **Three ways to get JSON** — You can ask nicely, switch on a JSON mode, or send a schema. Each one promises more than the one before.
  - Only a prompt ("answer in JSON"): no promise. You may get extra text around the JSON
  - JSON mode, which OpenAI offers: correct JSON, but with any fields. Claude has no such mode
  - Schema mode, or a tool with `strict: true`: the JSON also matches your schema
  - All three can still fail: the model refuses, or the answer is cut off at the token limit. So check the stop reason first
  - Count three kinds of errors separately: not JSON, wrong shape, wrong value. Each needs another fix
  Learn: [Structured model outputs (OpenAI docs)](https://developers.openai.com/api/docs/guides/structured-outputs) — read "JSON mode", then "Supported schemas"
  Done: you have sent the same 30 inputs through all three ways, and have a small table with the three kinds of errors.
- **Semantic validation with Pydantic** — A perfect shape can hold nonsense: a total that doesn't match, or an end date before the start date. Your own code has to check the meaning.
  Word: semantic — about the meaning, not the form
  - `@model_validator(mode="after")` runs when all fields are read, so it can compare them with each other
  - Check that the line items add up to the total. Allow a small difference such as 0.01, because `0.1 + 0.2` is not exactly 0.3 in Python
  - Check that dates are in the right order
  - A cheap test for inventions: ask for the exact words from the source for each field, then check `quote in source` in code
  Learn: [Validators (Pydantic docs)](https://pydantic.dev/docs/validation/latest/concepts/validators/) — read "Model validators", mainly the "After" example
  Done: your class refuses an invoice with items of 450 and 300 and a total of 850, and the error message says why.
- **Repair loops with limits** — If the check fails, tell the model exactly what is wrong and let it try again. Often the second answer is right. But stop after two tries.
  Word: repair rate — the share of answers that needed a second try
  - Send three things: the task, the bad answer, and the exact error text from Pydantic
  - "The items add up to 750, but the total is 850" helps. "Invalid" doesn't
  - Watch the repair rate. If it rises, a change to the prompt, schema or model made something worse
  - After the last try, give the case to a person or return a clear failure. Never write 0 for a missing amount
  Learn: [Validation and Reasking (Instructor docs)](https://python.useinstructor.com/concepts/reask_validation/) — read "Code-based Validation Example" and "Using Reasking Logic to Correct Outputs"
  Done: you can say what your program does after the second failed repair.
### Build
- **Invoice extractor** — Read messy invoice texts and turn them into clean data. This is one of the most common jobs for LLMs in companies.
  1. Write 25 short invoice texts yourself. Include some without a total, one with two currencies, and one that is not an invoice. Save the right answers next to them.
  2. Write a Pydantic class `Invoice` with vendor, dates, currency, line items and total. Everything that can be missing gets a type such as `float | None`.
  3. Write a second class `ExtractionFailure` with a reason, such as `not_an_invoice` or `could_not_repair`.
  4. Send the text with your schema. `Invoice.model_json_schema()` creates it for you. Then read the answer with `Invoice.model_validate_json(text)`.
  5. Add a `model_validator` that compares the line items with the total, and a check that each quote is in the text.
  6. Add the repair loop: at most two more tries, then return an `ExtractionFailure`.
  7. Compare with your right answers, field by field. Print how many vendors, dates, currencies and totals are correct.
  Done: every result is a valid `Invoice` or an `ExtractionFailure`. Totals are checked in code. Missing values are `null`, never invented. You have a percentage for each field.
### Prove
- Q: How does constrained decoding guarantee valid JSON, and what does it not guarantee?
  A: The server turns the schema into a grammar. At each step it blocks every token that would break the rules, so a finished answer has the right shape. It doesn't guarantee that the values are true. And if the model refuses or reaches the token limit, there may be no usable object at all.
- Q: Your extractor invents values for missing fields. How do you fix it?
  A: I make the field nullable and write in its description when to return null. I add an example with a missing value. I also ask for the exact words from the source, and check in code that they are really there. Then I add such cases to my regression tests.
- Q: How do you design a repair loop that does not run forever?
  A: I allow one or two more tries, and one deadline and one cost limit for everything together. Each try gets the exact error message, not just "invalid". If it still fails, I return a clear failure or give it to a person. I also watch the repair rate, because a rise shows that something got worse.
### Read
- [Structured outputs (Claude docs)](https://platform.claude.com/docs/en/build-with-claude/structured-outputs) — read "Basic usage" and "Considerations", and compare with OpenAI
- [JSON Schema: object](https://json-schema.org/understanding-json-schema/reference/object) — the exact rules for "Required Properties" and "Additional Properties"
- [Efficient Guided Generation for LLMs (paper)](https://arxiv.org/abs/2307.09702) — how a schema becomes a list of allowed tokens. Hard to read, so the first pages are enough

## Day 10: Tool calling
Goal: Give a model tools that it uses correctly, and run its calls safely, even when several come at once or one fails.
Time: 130
### Learn
- **The tool-calling protocol** — A tool is a function in your own code that the model may ask for, such as `get_weather(city)`. The model never runs anything. It only writes a request, like a guest who orders food. Your code is the kitchen.
  Word: protocol — a fixed order of messages that both sides follow
  - You send the tool's name, a description and a JSON Schema for its arguments
  - The model answers with a request: the tool name, the arguments and an ID
  - Your code runs the function, and sends the result back with the same ID. Then you call the model again
  - A common mistake: leaving out one result. The API then refuses your next request
  Learn: [How tool use works (Claude docs)](https://platform.claude.com/docs/en/agents-and-tools/tool-use/how-tool-use-works) — read "The tool-use contract" and "The agentic loop (client tools)"
  Done: you have printed the full list of messages for one weather question, and can say who wrote each message.
- **Descriptions decide behaviour** — The model can't see your code. It chooses a tool only by its name, its description and its parameters. So a tool with a poor description is used wrongly, or not at all.
  - A good description says what the tool does, when to use it, when not to, what each argument looks like, and what comes back
  - Two tools that sound alike cause wrong choices, for example `search` and `find_items`. Rename them, or make one tool out of two
  - Use few parameters. Prefer a fixed list of values (`enum`) to free text
  - Give an example of the format: "date as 2026-03-31"
  Learn: [Writing effective tools for agents (Anthropic)](https://www.anthropic.com/research/writing-tools-for-agents) — read "Choosing the right tools for agents" and "Prompt-engineering your tool descriptions"
  Done: you have asked 20 questions with two unclear tools and counted the wrong choices, then improved the descriptions and counted again.
- **Parallel calls and ordering** — One reply can contain several tool calls. If you ask for the weather in five cities, the model can ask for all five at once.
  Word: side effect — a change that a function makes in the world, such as sending an email or writing a file
  - Calls that only read can run at the same time, for example in a `TaskGroup`. Catch errors inside each task, or one failure cancels the others
  - Calls with side effects often need an order, so run them one by one
  - Send one result for every ID, also for failed calls. Claude wants all results together in one user message
  - To get one call at a time: `disable_parallel_tool_use` inside `tool_choice` (Claude) or `parallel_tool_calls=False` (OpenAI)
  Learn: [Parallel tool use (Claude docs)](https://platform.claude.com/docs/en/agents-and-tools/tool-use/parallel-tool-use) — read "Execution semantics" and "Disable parallel tool use"
  Done: you have measured the time for five cities, once one after another and once in parallel.
- **Controlling tool choice** — Normally the model decides by itself whether to use a tool. The parameter `tool_choice` lets you change that.
  - `auto`: the model decides. `none`: no tools now. `required` (OpenAI) or `any` (Claude): it must use some tool. You can also name one tool
  - Forcing helps if the first step must always be a lookup
  - The trap: if you force a tool in every turn of a loop, the model can never give a final answer. Force it once, then go back to `auto`
  - Claude Opus 5.5 and 5.6, Sonnet 5.5 and 5.6 and some others refuse a forced tool with error 400. Use `auto` with a clear instruction, or structured output
  Learn: [Function calling (OpenAI docs)](https://developers.openai.com/api/docs/guides/function-calling) — read "Tool choice" and "Parallel function calling"
  Done: you have built the endless loop on purpose, with a limit of five turns, and fixed it with `auto`.
- **Errors as information** — A tool will fail sometimes. If the model gets a useful message, it can correct itself. If it gets nothing, it guesses.
  Word: stack trace — the long list of code lines that Python prints after an error
  - Good: "Unknown city 'Bangalor'. Did you mean 'Bangalore'?" Bad: a stack trace of 200 lines, which costs tokens and shows secrets of your system
  - Mark the result as an error if the API can do that. Claude has `is_error: true`
  - Check the arguments with Pydantic before you run anything
  - Check in code what the user may do. Take the user's ID from your login, never from the model's arguments
  Learn: [Handle tool calls (Claude docs)](https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls) — read "Handling errors with is_error"
  Done: you have sent a wrong city name, and the model corrected it with the help of your message.
### Build
- **Typed tool registry** — A small library that turns a normal Python function into a tool. Your agent from tomorrow on will use it.
  1. Write a decorator `@tool`. It reads the function's name, its docstring (the text under the first line) and its type hints with `inspect.signature`.
  2. Build a Pydantic class from the arguments with `pydantic.create_model`. Its `model_json_schema()` gives you the schema.
  3. Write one small function per provider that puts name, description and schema into the right form. Claude calls the schema `input_schema`, OpenAI calls it `parameters`.
  4. Write `async def run(name, args)`. It checks the arguments, runs the function with a time limit, and cuts very long output.
  5. Make sure that `run` always returns a result and never raises an error. An unknown tool name also gets a result, with the list of existing tools.
  6. Write five tools, for example weather (invented data), calculator, current time, a search in a small list, and a note that is saved to a file.
  7. Run all calls of one reply together, and return the results with the right IDs.
  Done: all five tools work with both providers. Tests cover a wrong argument, an unknown tool name, a time limit, and two parallel calls of which one fails.
### Prove
- Q: Walk me through what happens when a model calls a tool.
  A: I send the messages together with the tool schemas. The model stops with a request that contains a tool name, arguments and an ID. My code checks the arguments and the user's rights, and runs the function. Then I add the model's message and a result with the same ID, and call the model again. The model itself never runs anything.
- Q: The model keeps picking the wrong tool. What do you do?
  A: First I read the failed runs. Then I make the tools easier to tell apart: clearer names, descriptions that say when not to use them, fewer tools that do similar things, and stricter parameters. I test this on questions for which I know the right tool. If there are very many tools, I load only those that fit the question.
- Q: How should tool failures be returned to the model?
  A: As a normal tool result that is marked as an error, with a short message about what was wrong and how to fix it. I leave out stack traces and secrets. If the failure may pass, such as a network error, my code retries first. After a fixed number of failures I stop, so the model doesn't repeat a hopeless call.
### Read
- [Define tools (Claude docs)](https://platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools) — read "Best practices for tool definitions", with a good and a poor example
- [Function calling (OpenAI docs)](https://developers.openai.com/api/docs/guides/function-calling) — read "The tool calling flow" and compare it with Claude's
- [Troubleshooting tool use (Claude docs)](https://platform.claude.com/docs/en/agents-and-tools/tool-use/troubleshooting-tool-use) — useful when a tool doesn't work as you expect

## Day 11: The agent loop with no framework
Goal: Write a reliable agent loop by hand, and stop it from running forever, spending too much or repeating itself.
Time: 140
### Learn
- **The core loop** — An agent is a model that uses tools in a loop. You call the model, run the tools it asks for, and send the results back. This repeats until the model answers without asking for a tool.
  Word: agent — a program in which the model decides the next step and when to stop
  Word: ReAct — the name of this pattern, from "reasoning" and "acting": think, act, look at the result, think again
  - The order of messages: the task, the model's reply with its tool calls, one result for each call, then the next model call
  - Add the model's reply to the list whole and unchanged, including any reasoning blocks. If you drop them, the API may refuse the next request, or the model forgets its plan
  - The loop is only about 40 lines. The hard part is everything that can go wrong in it
  Learn: [Tutorial: Build a tool-using agent (Claude docs)](https://platform.claude.com/docs/en/agents-and-tools/tool-use/build-a-tool-using-agent) — read "Ring 2: The agentic loop", with the Python tab open
  Done: you can write the loop on paper, and name one thing that could go wrong at each of its steps.
- **Budgets** — A model that is lost will not stop by itself, and every turn costs money. So your code sets the limits, not the prompt.
  Word: budget — a fixed limit for one run, such as 20 steps or 0.50 dollars
  - Limit five things: steps, tokens, money, total time, and the number of calls per tool
  - Check the limits before each model call, not after it
  - At the limit, don't crash. Make one last call without tools: "Give your best answer so far, and say what is missing"
  - Why the last call has no tools: with tools, the model would just go on working
  Learn: [How the agent loop works (Claude Code docs)](https://code.claude.com/docs/en/agent-sdk/agent-loop) — read "Turns and budget" and "Handle the result". It shows how a finished product does this
  Done: you have set the limit to 2 steps, and the answer is still useful and says what is missing.
- **Loop detection** — A confused agent often makes the same call again and again, for example the same search that finds nothing. Your code can notice this long before the budget is used up.
  Word: hash — a short fingerprint of some data. The same data always gives the same fingerprint
  - How to compare calls: make a hash of the tool name plus `json.dumps(args, sort_keys=True)`. Sorting the keys makes `{"a": 1, "b": 2}` and `{"b": 2, "a": 1}` equal
  - At the third identical call, don't run it. Return a message: "You already made this exact call twice. Try something else"
  - The exception: asking "is the job finished?" several times is normal, so allow more repeats for such tools
  Learn: [Detect Loops (Pydantic AI docs)](https://pydantic.dev/docs/ai/harness/detect-loops/) — read "What counts as a loop" and "Polling and retries"
  Done: with a search tool that always returns nothing, the third identical call is blocked and the agent changes its plan.
- **State and transcripts** — Keep everything about a run in one object that you can save to a file: messages, used budget, tool counts and status. Then you can continue after a crash, and replay a run to find a bug.
  Word: state — everything the program must remember in order to go on
  Word: transcript — the full list of messages of one run
  - Save after every step, for example as a JSON file
  - The dangerous moment: the program dies after the model asked for a tool, but before the result was saved
  - After loading, every open call still needs a result, or the API refuses the request. Add one that says "interrupted, unknown if it ran"
  - Don't simply run the call again if it has side effects, such as sending an email
  Learn: [Unify execution state and business state (12-Factor Agents)](https://github.com/humanlayer/12-factor-agents/blob/main/content/factor-05-unify-execution-state.md) — read all of it, it is one page
  Done: you have stopped the program between a call and its result, loaded the file, and the run finished.
- **Stop conditions and false success** — "Done!" from a model is a claim, not a proof. Agents often report success for work that they never checked.
  Word: false success — the agent says that it succeeded, but it didn't
  - Check in code where you can: the tests pass, the file exists, every answer names a source
  - If a check fails, send the reason back to the model and let it go on, but only once or twice
  - After that, end with the status `failed`. An honest failure is more useful than a wrong success
  Learn: [Effective harnesses for long-running agents (Anthropic)](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents) — read "Testing" and "Agent failure modes and solutions"
  Done: you have given the agent a task that can't be solved, and it ends with `failed`, not with `success`.
### Build
- **agent.py core** — Your own small agent, without a framework. Tomorrow it becomes a real product, so the tests matter as much as the loop.
  1. Write a dataclass `RunState` with messages, steps, tokens, cost, a count for each repeated call, and a status. Add `save(path)` and `load(path)` with JSON.
  2. Write `Agent(model, tools, budgets, checks)` with the method `run(task)`. Use your model client from Day 6 and yesterday's tool registry.
  3. Build the loop: check the budgets, call the model, save, run the tools, save again.
  4. Add the final call without tools for the moment when a budget is used up.
  5. Add loop detection, and the checks that run before the status becomes `success`.
  6. Return the answer, the cost, the transcript and one status: `success`, `failed`, `partial` (a budget ran out, but there is a useful part) or `budget_exceeded` (it ran out, and there is nothing useful).
  7. Write a fake model for the tests: a class that returns prepared replies from a list, one per call. It is free, fast and always the same.
  Done: with the fake model, five tests pass: a normal finish, a stop at the budget, a repeated call that is detected, a tool that fails and is handled, and a run that continues after a simulated crash.
### Prove
- Q: What is an agent, precisely, and how is it different from a workflow?
  A: An agent is a model that uses tools in a loop, and the model decides what to do next and when to stop. In a workflow, my code fixes the steps, and models only do the work inside them. Agents fit open tasks where I can't list the steps in advance. Workflows are cheaper, easier to test and more predictable, so I choose them when the steps are known.
- Q: How do you stop an agent from looping forever?
  A: I set hard limits in code for steps, tokens, money and time. I also detect repeated identical calls, and return a message that tells the model to try something else. When a limit is reached, I make one last call without tools to get the best partial answer. The status then says honestly that the budget was used up.
- Q: How would you test an agent loop without calling a real model?
  A: I replace the model with a fake one that returns a prepared list of replies and tool calls. Then I check which tools ran, what is in the state, and which status came out. This makes rare cases easy to test, such as wrong arguments or a repeated call, and the tests are fast and free. How good the real model's answers are is a separate test.
### Read
- [Building effective agents (Anthropic)](https://www.anthropic.com/engineering/building-effective-agents) — read "What are agents?" and "When (and when not) to use agents"
- [How to Build an Agent (Amp)](https://ampcode.com/how-to-build-an-agent) — a small coding agent, step by step. The code is in the language Go, but the ideas are the same
- [ReAct: Synergizing Reasoning and Acting (paper)](https://arxiv.org/abs/2210.03629) — where the pattern comes from. The first two pages are enough

## Day 12: Project 1 - ship a terminal coding agent
Goal: Publish a tested terminal agent that you built from scratch, and that solves real tasks in a code folder.
Time: 140
### Learn
- **Repository tools that fit a model** — A coding agent needs five tools: list files, search, read a file, edit a file, and run a command. Each one should return little text, because the model pays for everything it reads.
  Word: repository — a project folder whose history is saved with Git
  - `search`: use ripgrep (`rg -n "word"`), a fast search program that also prints line numbers. Install it with `winget install BurntSushi.ripgrep.MSVC`
  - `read_file`: with a start line and a maximum number of lines, so a huge file doesn't fill the context
  - `edit_file`: the model gives the old text and the new text. Return an error if the old text is missing or appears more than once
  - Why not write the whole file again? It costs more tokens, and the model may lose lines without noticing
  Learn: [Text editor tool (Claude docs)](https://platform.claude.com/docs/en/agents-and-tools/tool-use/text-editor-tool) — read "Text editor tool commands" and "Handle errors"
  Done: you have made the same small change in a file of 200 lines in both ways, and compared the output tokens.
- **Safety boundaries for a local agent** — Your agent can change files and run commands on your own computer. A wrong command can delete your work. So you build several walls, and don't trust the prompt alone.
  Word: allow-list — a list of what is permitted. Everything else is refused
  Word: sandbox — a closed area in which a program can't reach the rest of the computer
  - Check every path: `(root / path).resolve().is_relative_to(root)`. `resolve()` removes `..` and follows links, so tricks such as `../secret.txt` fail. Resolve `root` once too
  - Run only programs on your allow-list, such as `python` and `git`. Ask the user before each write and each command, set a time limit, and cut long output
  - Asking for approval is not a sandbox: an approved command can still do anything. Say so in your README
  Learn: [Making Claude Code safer with sandboxing (Anthropic)](https://www.anthropic.com/engineering/claude-code-sandboxing) — read "Sandboxing: a safer and more autonomous approach"
  Done: you have asked the agent to read a file outside its folder, and your code refused.
- **System prompt for a working agent** — The system prompt tells the agent how a careful programmer works. Keep it short and exact.
  Word: `AGENTS.md` — a file in a repository with rules for coding agents, such as the command that runs the tests
  - The habits to ask for: search before you read, read before you edit, make small changes, run the tests, report honestly
  - The facts to include: the operating system, the current folder, and the text of `AGENTS.md` if there is one
  - Vague advice ("write good code") doesn't help. A long list of special cases doesn't either
  Learn: [Effective context engineering for AI agents (Anthropic)](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents) — read "The anatomy of effective context"
  Done: you have removed the line "run the tests", repeated three tasks, and counted how often the agent claims success without checking.
- **Measuring your agent** — One good demo proves little. You need a small set of tasks, and a check in code that says whether each one is solved.
  - Eight tasks are enough to start: fix a failing test, add an option to a command, rename a function in all files
  - Each task has a check that the agent doesn't see, such as a hidden test
  - Start every run from a fresh copy of the folder, or one run changes the next
  - Write down success, steps, tokens, cost and the kind of failure
  - Read the transcript of every failed run. It shows whether the agent, a tool or your check was wrong
  Learn: [Demystifying evals for AI agents (Anthropic)](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents) — read "Collect tasks for the initial eval dataset"
  Done: you have a table with eight rows, and one sentence about the reason for each failure.
### Build
- **forge: terminal coding agent** — This is the first project for your portfolio. You type `forge "fix the failing test"`, and it does the work while you watch.
  1. Make a folder with a `pyproject.toml`. The entry `forge = "forge.cli:main"` under `[project.scripts]` creates the command. Install it with `pip install -e .`
  2. Connect your model client from Day 6, the tool registry from Day 10 and the loop from Day 11.
  3. Add the five repository tools with the path check.
  4. Show the text while it arrives, and print one line for each tool call.
  5. Ask "Allow? y/n" before every write and every command.
  6. Save the state after every step, and add `--resume` to continue a run.
  7. Run your eight tasks once each from a fresh copy. Repeat the ones that fail.
  Done: it solves at least five of your eight tasks, refuses paths outside its folder, and stops at its cost limit.
- **Ship it properly** — A project that nobody can install doesn't count in an application. Make it work for a stranger.
  1. Write a README: what it does, how to install it, a short example, the results table, and what doesn't work yet.
  2. Write at least 4 tests that need no API key. Use the fake model from Day 11.
  3. Check that no key is in the code or in the Git history. Put `.env` into `.gitignore` before the first commit.
  4. Publish it on GitHub.
  5. Make a new empty folder and a new virtual environment (`python -m venv venv`), and follow only your README.
  Done: you could install and run it in the new folder without any step that is missing from the README.
### Prove
- Q: Why did you build this without a framework, and what did you learn?
  A: I wanted to see how it really works: the order of messages, one result for every tool call, budgets, streaming and continuing after a crash. I learned that the loop itself is simple. What decides the quality is the design of the tools, the size of the context, when to stop, and how you measure. Now I can judge what a framework saves me and what it hides.
- Q: How do you prevent a coding agent from damaging the user's machine?
  A: I use several layers. Every path is resolved and must stay inside the project folder, commands come from an allow-list, and risky actions need approval. Commands have a time limit, and the agent gets no secrets. For real isolation I run it in a container or a virtual machine, which are closed boxes on the computer, with little network access, because a prompt is not a security control.
- Q: Why use string-replacement edits instead of letting the model rewrite files?
  A: A replacement needs fewer output tokens and leaves the rest of the file untouched. The old text must appear exactly once, so an edit based on an outdated copy of the file fails with a clear error. Writing the whole file again is fine for small files. In large ones, the model may lose code without anyone noticing.
### Read
- [AGENTS.md](https://agents.md) — read "How to use AGENTS.md?" for what belongs in the file
- [Edit formats (Aider)](https://aider.chat/docs/more/edit-formats.html) — how a well-known tool lets different models edit files
- [Agent tools (SWE-agent docs)](https://swe-agent.com/latest/background/aci/) — how researchers designed tools for a coding agent, on one page

