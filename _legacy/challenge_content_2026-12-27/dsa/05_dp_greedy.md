# Phase: Dynamic Programming and Greedy
Outcome: You derive DP from the brute force every time, instead of hoping to remember the answer.

## Day 67: From brute force to DP
Goal: Turn any recursion with repeated work into a table in four fixed steps.
Time: 110 minutes
### Learn
- **The four steps** — (1) Write the recursion as a sentence: "f(i) = best answer for the first i items". (2) Memoise it with `@lru_cache`. (3) Reverse it into a table filled in dependency order. (4) Keep only the rows you need. Do all four on every problem this week, even the easy ones.
- **Two signs of DP** — Overlapping subproblems (the same call happens again) and optimal substructure (the best whole is built from best parts). Print the calls of plain `fib(8)` and count the repeats to see the first sign.
- **State first** — A state is the smallest set of variables that decides the future. Cost = number of states × work per state. You can say this complexity before writing code, and interviewers like hearing it.
### Pattern
```python
from functools import lru_cache

def rob_memo(nums):                           # step 2: recursion + memo
    @lru_cache(None)
    def best(i):                              # best loot from house i onward
        if i >= len(nums):
            return 0
        return max(best(i + 1), nums[i] + best(i + 2))
    return best(0)

def rob(nums):                                # step 4: two variables
    prev2 = prev1 = 0
    for x in nums:
        prev2, prev1 = prev1, max(prev1, prev2 + x)
    return prev1
```
### Solve
- 70 — All four steps, written out.
- 746 — Where can you start and where is the finish?
- 198 — Say the state sentence before coding.
### Prove
- Q: Top-down or bottom-up: how do you choose?
  A: Top-down follows the recursion, computes only needed states and is easier to derive, but uses the call stack. Bottom-up is faster in Python and lets you shrink memory. Derive top-down, then convert if asked.
- Q: What separates DP from divide and conquer?
  A: Divide and conquer splits into independent parts, as in merge sort, so nothing repeats. In DP the parts overlap, and storing their answers is what saves the time.
### Read
- [Algorithms by Jeff Erickson: Dynamic Programming (free chapter)](https://jeffe.cs.illinois.edu/teaching/algorithms/book/03-dynprog.pdf)

## Day 68: One-dimensional DP with conditions
Goal: Handle circles, invalid states and maximum/minimum pairs.
Time: 105 minutes
### Learn
- **Break the circle** — In a ring, the first and last houses cannot both be robbed. Solve twice, without the first and without the last, and take the better. Reducing a new problem to a solved one is a strong interview move.
- **Counting ways** — For decode ways, add the ways from every legal last step: one digit (not "0") and two digits (10 to 26). The empty string counts as 1 way. Test "0", "06", "10" and "2101".
- **Carry two values** — In maximum product subarray a negative number turns the smallest into the largest. So keep both the best and the worst product ending here. Ask for each DP: "what does the next step need from me?"
### Pattern
```python
def num_decodings(s):
    prev2, prev1 = 1, 1 if s[0] != "0" else 0
    for i in range(1, len(s)):
        cur = 0
        if s[i] != "0":
            cur += prev1
        if 10 <= int(s[i-1:i+1]) <= 26:
            cur += prev2
        prev2, prev1 = prev1, cur
    return prev1
```
### Solve
- 213 — Two runs of yesterday's function. Handle one house.
- 91 — Zeros are the entire difficulty.
- 139 — Can the first i letters be split? Try only words that end at i.
### Prove
- Q: What is the complexity of word break?
  A: There are n positions, and at each you test word lengths up to L, with slicing and hashing costing O(L). That gives O(n × L^2), or O(n × L) with a trie. Without memoisation it is exponential.
- Q: How do you check a base case?
  A: Compute the first two or three answers by hand and see whether the formula gives them. For counting problems, "one way to do nothing" is usually 1, not 0.
### Read
- [USACO Guide: Introduction to DP](https://usaco.guide/gold/intro-dp)

## Day 69: Unbounded knapsack
Goal: Know why the order of the loops changes the answer.
Time: 110 minutes
### Learn
- **Combinations or permutations** — Coins outside, amount inside counts combinations: 1+2 and 2+1 are the same. Amount outside, coins inside counts orderings. Run both for coins [1,2] and amount 3 and see 2 versus 3. This is the most asked point of the topic.
- **Impossible values** — For minimum coins fill the table with infinity, not −1 or 0, so `min` works without special cases, and translate only at the end.
- **Why greedy fails** — Coins [1,3,4] for 6: greedy gives 4+1+1, the best is 3+3. Keep this example ready to explain why you need DP.
### Pattern
```python
def coin_change(coins, amount):
    INF = float("inf")
    dp = [0] + [INF] * amount
    for a in range(1, amount + 1):
        for c in coins:
            if c <= a:
                dp[a] = min(dp[a], dp[a - c] + 1)
    return dp[amount] if dp[amount] != INF else -1

def count_combinations(coins, amount):
    dp = [1] + [0] * amount
    for c in coins:                           # coins OUTSIDE: order ignored
        for a in range(c, amount + 1):
            dp[a] += dp[a - c]
    return dp[amount]
```
### Solve
- 322 — DP, then solve it as BFS over amounts.
- 518 — Explain the loop order aloud.
- 279 — Which "coins" are available here?
### Prove
- Q: What is the complexity of coin change, and why is it called pseudo-polynomial?
  A: O(amount × coins). It depends on the VALUE of the amount, not the number of digits. Adding one digit makes the work ten times larger, so it is exponential in the input's length.
- Q: How do you return the coins used, and not only the number?
  A: Store in `choice[a]` the coin that gave the best result. Then walk from the amount to zero, subtracting the chosen coin each time.
### Read
- [USACO Guide: Knapsack DP](https://usaco.guide/gold/knapsack)

## Day 70: 0/1 knapsack
Goal: Use each item once and see knapsack in subset problems.
Time: 115 minutes
### Learn
- **Loop backwards** — In a one-row table, going from high to low reads values from BEFORE this item, so it is used at most once. Going upward reads updated values and reuses the item, which is yesterday's version. Test both on one coin.
- **Algebra first** — Target sum: P − N = target and P + N = total, so P = (total + target) / 2. The problem becomes "count subsets with sum P". If the total plus target is odd or too small, the answer is 0.
- **Same problem, new story** — Partition equal subset, last stone weight and target sum are all "which sums are reachable?" A bitset does it in one line: `bits |= bits << x`. Try it; it is very fast in Python.
### Pattern
```python
def can_partition(nums):
    total = sum(nums)
    if total % 2:
        return False
    target = total // 2
    dp = [True] + [False] * target
    for x in nums:
        for s in range(target, x - 1, -1):    # downward: use x at most once
            dp[s] = dp[s] or dp[s - x]
    return dp[target]
```
### Solve
- 416 — Table, then the bitset version.
- 494 — Do the algebra on paper first.
- 1049 — Split the stones into two piles as evenly as possible.
### Prove
- Q: Why does looping downward stop an item from being used twice?
  A: `dp[s]` reads `dp[s - x]`, a smaller index not yet updated for this item. It still describes the earlier items only. Upward, that cell may already include x.
- Q: What do you do if the capacity is 10^9 but there are only 40 items?
  A: Use meet in the middle. List all 2^20 sums of each half, sort one list, and binary search it for every sum of the other. About a million entries each instead of 2^40.
### Read
- [USACO Guide: Knapsack DP](https://usaco.guide/gold/knapsack)
- [cp-algorithms: Knapsack](https://cp-algorithms.com/dynamic_programming/knapsack.html)

## Day 71: Longest increasing subsequence
Goal: Solve LIS in O(n log n) and explain why it is right.
Time: 115 minutes
### Learn
- **The O(n^2) version** — `dp[i]` = longest increasing run ENDING at i. Look at every earlier smaller value. The word "ending" is essential, because otherwise you cannot know whether you may extend.
- **Smallest tails** — `tails[k]` is the smallest possible last value of an increasing run of length k+1. It is always sorted, so use bisect. The list is NOT an actual subsequence; show this with `[3,4,1]`.
- **Two dimensions** — For Russian dolls sort by width ascending and height DESCENDING for equal widths, then run LIS on heights. Descending stops equal widths from nesting. Forget this and you fail on `[[1,1],[1,2]]`.
### Pattern
```python
from bisect import bisect_left

def lis(nums):
    tails = []
    for x in nums:
        i = bisect_left(tails, x)             # bisect_right if equal values are allowed
        if i == len(tails):
            tails.append(x)
        else:
            tails[i] = x                      # a smaller tail is easier to extend
    return len(tails)
```
### Solve
- 300 — Both versions.
- 673 — Track the length and the number of ways.
- 354 — Hard. The sorting trick.
### Prove
- Q: Why can you replace a tail with a smaller value?
  A: The length stays the same, and a smaller last value can be extended by at least as many future numbers. So nothing is lost and later options may improve.
- Q: How do you recover the actual subsequence in O(n log n)?
  A: Store for each element the index of its predecessor, the tail one position to its left at that moment. Then follow these links back from the last tail.
### Read
- [cp-algorithms: Longest increasing subsequence](https://cp-algorithms.com/dynamic_programming/longest_increasing_subsequence.html)

## Day 72: Grid DP
Goal: Fill a grid table and shrink it to one row.
Time: 100 minutes
### Learn
- **Where do I come from?** — If you move only right and down, `dp[r][c]` depends on the cell above and the cell to the left. Fill row by row. If you could move in all four directions, no order works and you need BFS or Dijkstra.
- **One row is enough** — In `row[c] += row[c-1]`, the old `row[c]` is the value from above. Write down what each variable means before and after the update; this prevents most mistakes.
- **Largest square** — `dp[r][c]` = side of the largest square whose bottom-right corner is here = 1 + min(above, left, diagonal). The smallest of three limits the square. Draw a 3×3 example to convince yourself.
### Pattern
```python
def maximal_square(matrix):
    cols = len(matrix[0])
    row, best = [0] * (cols + 1), 0
    for line in matrix:
        diagonal = 0                          # value up-left before it was overwritten
        for c in range(1, cols + 1):
            above = row[c]
            row[c] = 1 + min(above, row[c-1], diagonal) if line[c-1] == "1" else 0
            diagonal = above
            best = max(best, row[c])
    return best * best
```
### Solve
- 62 — Table, one row, then the formula C(m+n−2, m−1).
- 64 — In place, then with one row.
- 221 — Explain the minimum of three.
### Prove
- Q: When can't grid path problems use DP?
  A: When movement in all directions allows cycles, so no cell can be computed first. Use BFS for equal costs or Dijkstra for different costs.
- Q: How do you return the path of minimum cost?
  A: Keep the full table and walk back from the end to whichever neighbour gave the minimum. Or store the direction for each cell. The one-row version loses this information.
### Read
- [USACO Guide: Paths on Grids](https://usaco.guide/gold/paths-grids)

## Day 73: Longest common subsequence
Goal: Compare two sequences with a two-index state.
Time: 105 minutes
### Learn
- **State on two prefixes** — `dp[i][j]` = answer for the first i letters of A and first j of B. If the last letters match, take the diagonal plus 1. Otherwise drop one letter from either side. Pad with a zero row and column.
- **Read the answer back** — Start at the bottom-right corner; go diagonally on a match, otherwise toward the larger neighbour. This is how `diff` and Git-like tools show changes. Actually print the common sequence once.
- **Related problems** — Deletions to make two strings equal is m + n − 2 × LCS. The shortest string containing both is m + n − LCS. Look for such formulas before inventing a new DP.
### Pattern
```python
def lcs(a, b):
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i-1] == b[j-1]:
                dp[i][j] = dp[i-1][j-1] + 1
            else:
                dp[i][j] = max(dp[i-1][j], dp[i][j-1])
    out, i, j = [], m, n                      # read one answer back
    while i and j:
        if a[i-1] == b[j-1]:
            out.append(a[i-1]); i -= 1; j -= 1
        elif dp[i-1][j] >= dp[i][j-1]: i -= 1
        else: j -= 1
    return "".join(reversed(out))
```
### Solve
- 1143 — Full table, then two rows.
- 583 — Use the formula, then a direct DP.
- 1092 — Hard. Build the string by reading the table back.
### Prove
- Q: How do you find the longest common SUBSTRING instead?
  A: On a match take the diagonal plus 1; otherwise reset to 0, since it must be contiguous. The answer is the largest cell in the table, not the last one.
- Q: Why is it safe to always match when the last letters are equal?
  A: If an optimal answer does not pair them, you can pair these two and drop at most one other pair. The length does not get shorter, so matching is never worse.
### Read
- [Algorithms by Jeff Erickson: Dynamic Programming (free chapter)](https://jeffe.cs.illinois.edu/teaching/algorithms/book/03-dynprog.pdf)

## Day 74: Edit distance and string matching
Goal: Derive edit distance and count matching subsequences.
Time: 120 minutes
### Learn
- **Three operations, three cells** — Delete looks up, insert looks left, replace looks diagonally. Say which cell stands for which action; interviewers ask exactly that. The first row and column hold 0..n, because an empty string needs n insertions.
- **Counting versions** — Distinct subsequences: if the letters match, add "use it" (diagonal) to "skip it" (above). Otherwise only skip. In one row, loop j from right to left, for the same reason as in 0/1 knapsack.
- **Used in the real world** — Spell checking, DNA comparison and fuzzy search. If you only need to know whether the distance is at most k, compute only a band of width 2k+1 around the diagonal: O(n × k).
### Pattern
```python
def edit_distance(a, b):
    row = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        diagonal, row[0] = row[0], i
        for j, cb in enumerate(b, 1):
            above = row[j]
            if ca == cb:
                row[j] = diagonal
            else:
                row[j] = 1 + min(above, row[j-1], diagonal)  # delete, insert, replace
            diagonal = above
    return row[-1]
```
### Solve
- 72 — Table first, then one row.
- 115 — Hard. Count the ways.
- 97 — Interleaving: which prefix of each string was used?
### Prove
- Q: How would you suggest spelling corrections over a million-word dictionary?
  A: Do not compute the distance to every word. Reduce candidates first using n-gram overlap, a BK-tree or a trie with an edit budget, then rank the few left by distance and word frequency.
- Q: In interleaving string, why do you need only two indices and not three?
  A: The position in the third string is always i + j, so it holds no new information. Dropping variables that follow from others is the main way to reduce a state.
### Read
- [Peter Norvig: How to Write a Spelling Corrector](https://norvig.com/spell-correct.html)

## Day 75: Palindrome DP
Goal: Solve palindrome problems by growing from the centre or by interval.
Time: 110 minutes
### Learn
- **Grow from the centre** — A string has 2n − 1 centres: n letters and n − 1 gaps. Growing from each costs O(n^2) time and O(1) space, better than the O(n^2) table. Always test an even-length answer such as "bb".
- **Fill by length** — `dp[i][j]` depends on `dp[i+1][j-1]`, the shorter string inside. So loop over lengths, or let i run backwards. A wrong order silently reads empty cells. This is your first interval DP.
- **Subsequence version** — The longest palindromic subsequence equals the LCS of s and its reverse. Minimum insertions to make a palindrome is n minus that. Know Manacher exists (O(n)), but you are rarely asked to write it.
### Pattern
```python
def longest_palindrome(s):
    best = (0, 0)                             # (length, start)
    def grow(l, r):
        nonlocal best
        while l >= 0 and r < len(s) and s[l] == s[r]:
            l, r = l - 1, r + 1
        best = max(best, (r - l - 1, l + 1))
    for i in range(len(s)):
        grow(i, i)                            # odd length
        grow(i, i + 1)                        # even length
    length, start = best
    return s[start:start + length]
```
### Solve
- 647 — Count one for every growth step.
- 5 — Centre growth. Explain why the length is r − l − 1.
- 516 — Interval DP, then through LCS.
### Prove
- Q: Compare the ways to find the longest palindromic substring.
  A: Brute force O(n^3); table O(n^2) time and space; centre growth O(n^2) time and O(1) space; Manacher O(n) for both. Centre growth is the best to code in an interview.
- Q: Why is the length r − l − 1 after the loop?
  A: The loop stops one step too far on each side, at positions that do not match. The palindrome runs from l+1 to r−1, which holds (r − 1) − (l + 1) + 1 letters.
### Read
- [cp-algorithms: Manacher's algorithm](https://cp-algorithms.com/string/manacher.html)

## Day 76: DP as a state machine
Goal: Draw states and arrows, then turn the picture into code.
Time: 105 minutes
### Learn
- **Draw it first** — States for stock problems: holding a share, just sold, resting. Arrows: buy, sell, wait. Each state's new value is the best of its incoming arrows. The code is then one line per state.
- **Today depends on yesterday** — Compute all new values from the old ones, using a tuple assignment. Updating one by one can let you buy and sell on the same day by accident. Decide whether that is allowed.
- **Start values** — Holding before any purchase is impossible, so it starts at minus infinity, not 0. Starting at 0 means owning a free share, which gives wrong profits.
### Pattern
```python
def max_profit_cooldown(prices):
    hold, sold, rest = float("-inf"), 0, 0
    for p in prices:
        hold, sold, rest = (
            max(hold, rest - p),              # keep, or buy after resting
            hold + p,                         # sell today
            max(rest, sold),                  # do nothing
        )
    return max(sold, rest)
```
### Solve
- 121 — One pass with the lowest price so far. See the link to Kadane.
- 122 — Greedy, then the two-state machine.
- 309 — Draw the three states before coding.
### Prove
- Q: Why does adding every rise solve stock trading with unlimited trades?
  A: Any profit from day i to j equals the sum of daily changes between them. Taking just the positive changes gives at least as much as any set of trades, and it is achievable.
- Q: Where else does state machine DP appear?
  A: Paint house (state = last colour), strings without repeated letters, counting valid sequences, regular expressions and speech decoding with the Viterbi algorithm.
### Read
- [USACO Guide: Introduction to DP](https://usaco.guide/gold/intro-dp)

## Day 77: State machines with a budget
Goal: Add a count of actions to a DP state.
Time: 115 minutes
### Learn
- **One more dimension** — With at most k trades, the state becomes (trades used, holding or not). Choose one rule, such as "a trade counts when buying", and stick to it. Counting on both sides halves your limit.
- **Check the extreme** — If k ≥ n/2 the limit has no effect, so use the unlimited greedy version. Without this a huge k can exhaust memory. Reducing a problem at extreme values shows maturity.
- **Fees** — Subtract the fee once, at buying or at selling, not both. The greedy "add every rise" fails with fees; make an example with two small rises to see why.
### Pattern
```python
def max_profit_k(k, prices):
    if k >= len(prices) // 2:
        return sum(max(0, b - a) for a, b in zip(prices, prices[1:]))
    cash = [0] * (k + 1)                      # best with j trades, no share
    hold = [float("-inf")] * (k + 1)
    for p in prices:
        for j in range(1, k + 1):
            cash[j] = max(cash[j], hold[j] + p)
            hold[j] = max(hold[j], cash[j - 1] - p)   # buying starts trade j
    return cash[k]
```
### Solve
- 714 — Two states with a fee.
- 123 — Four variables: buy1, sell1, buy2, sell2.
- 188 — General k. Say why the extreme case matters.
### Prove
- Q: What is the complexity for k trades, and can memory be reduced?
  A: O(n × k) time. The plain table needs O(n × k) memory, but each day depends only on the previous one, so two arrays of size k + 1 are enough.
- Q: How do you decide that a problem needs one more dimension?
  A: When two situations with the same current state have different futures. If the money and position are equal but the trades left differ, the state is missing that value.
### Read
- [USACO Guide: Introduction to DP](https://usaco.guide/gold/intro-dp)

## Day 78: Interval DP
Goal: Solve problems by asking which action happens LAST.
Time: 125 minutes
### Learn
- **Think backwards** — In burst balloons, choosing the first balloon ties the two sides together. Choosing the LAST one to burst in (l, r) makes both sides independent, because its neighbours are then l and r. This reversal is the central idea.
- **Order of filling** — Loop over the interval length from small to large, then the start, then the split point. O(n^3) in total, so expect n ≤ 500. That limit in a problem statement is a hint.
- **Same skeleton** — Cutting a stick, matrix chain multiplication and merging stones all use `best(l, r) = min over k of best(l, k) + best(k, r) + cost`. Only the cost changes. Add the borders (0 and n) to the list first.
### Pattern
```python
def burst_balloons(nums):
    a = [1] + nums + [1]
    n = len(a)
    dp = [[0] * n for _ in range(n)]          # open interval (l, r)
    for length in range(2, n):
        for l in range(n - length):
            r = l + length
            dp[l][r] = max(dp[l][k] + a[l] * a[k] * a[r] + dp[k][r]
                           for k in range(l + 1, r))     # k bursts LAST
    return dp[0][n - 1]
```
### Solve
- 1547 — Add both ends and sort the cuts.
- 312 — Hard. Explain why "last" works.
- redo 72 — Edit distance, 15 minutes.
### Prove
- Q: Why does choosing the first balloon to burst fail as a DP?
  A: After it bursts, the left and right parts become neighbours, so one side's score depends on what happened on the other. The subproblems are no longer independent, which DP requires.
- Q: How do you recognise interval DP from the statement?
  A: You merge, cut or remove items in a row, the cost depends on the ends of a segment, order matters, and n is only a few hundred.
### Read
- [Algorithms by Jeff Erickson: Dynamic Programming (free chapter)](https://jeffe.cs.illinois.edu/teaching/algorithms/book/03-dynprog.pdf)

## Day 79: DP on trees and DAGs
Goal: Use graph structure as the order for a DP.
Time: 115 minutes
### Learn
- **DFS with memo is a topological DP** — In the longest increasing path in a matrix, moves always go to a larger value, so there are no cycles. Memoised DFS computes each cell once. No visited set is needed; explain why.
- **States for a node** — In binary tree cameras, a node reports 0 (needs cover), 1 (has a camera) or 2 (is covered). Place cameras as late as possible, on parents of leaves. List all combinations of the two children before coding.
- **Answer for every root** — To get a result for each node as root, use two passes: first collect from the children, then push the parent's result down (rerooting). This makes O(n^2) into O(n).
### Pattern
```python
from functools import lru_cache

def longest_increasing_path(m):
    R, C = len(m), len(m[0])
    @lru_cache(None)
    def longest(r, c):
        best = 1
        for nr, nc in ((r+1,c), (r-1,c), (r,c+1), (r,c-1)):
            if 0 <= nr < R and 0 <= nc < C and m[nr][nc] > m[r][c]:
                best = max(best, 1 + longest(nr, nc))
        return best
    return max(longest(r, c) for r in range(R) for c in range(C))
```
### Solve
- 329 — Hard. Memo DFS. Kahn's method by layers is optional.
- 968 — Hard. Three states per node.
- 834 — Hard. Read the rerooting formula below first, then code the two passes.
### Prove
- Q: Why is the longest path easy in a DAG but very hard in a general graph?
  A: A DAG has an order in which each node's answer depends only on finished nodes. With cycles you must remember every visited node, and the problem becomes NP-hard.
- Q: Explain the rerooting formula for sum of distances.
  A: Moving the root from parent to child brings the child's subtree one step nearer and all others one step further. So `ans[child] = ans[parent] - size[child] + (n - size[child])`.
### Read
- [USACO Guide: DP on Trees, Solving for All Roots](https://usaco.guide/gold/all-roots)

## Day 80: Bitmask DP
Goal: Use the bits of one integer as a set inside a DP state.
Time: 120 minutes
### Learn
- **An integer as a set** — Test with `mask >> i & 1`, add with `mask | (1 << i)`, all items is `(1 << n) - 1`. Integers are hashable and small, so they are ideal as memo keys. A limit of n ≤ 20 is the hint.
- **Order may not matter** — For splitting into k equal parts, the mask alone determines the current partial sum, so it need not be in the state. Spotting such redundancy cuts the table greatly.
- **Travelling salesman** — `dp[mask][last]` = cheapest way to visit the set and end at last. O(2^n × n^2) instead of n!. At n = 15 that is about 7 million steps against 1.3 trillion orders.
### Pattern
```python
from collections import deque

def shortest_visit_all(graph):                # BFS over (node, visited set)
    n = len(graph)
    full = (1 << n) - 1
    queue = deque((i, 1 << i, 0) for i in range(n))
    seen = {(i, 1 << i) for i in range(n)}
    while queue:
        node, mask, steps = queue.popleft()
        if mask == full:
            return steps
        for nxt in graph[node]:
            state = (nxt, mask | 1 << nxt)
            if state not in seen:
                seen.add(state)
                queue.append((*state, steps + 1))
```
### Solve
- 698 — Backtracking with pruning, then a bitmask.
- 847 — Hard. Why BFS and not DP over masks alone?
- 1986 — Split the tasks into the fewest sessions.
### Prove
- Q: How do you loop over all subsets of a mask?
  A: `sub = mask; while sub: ...; sub = (sub - 1) & mask`. This skips the empty subset; handle it separately. Over all masks of n bits this totals 3^n steps, since each item is outside the mask, or in the mask and in or out of the subset.
- Q: How do you estimate the memory of a bitmask DP?
  A: Multiply 2^n by the other parts of the state. With n = 20 and one more index of 20 you get 20 million entries, too many for Python dictionaries but fine for a compact array.
### Read
- [USACO Guide: Bitmask DP](https://usaco.guide/gold/dp-bitmasks)

## Day 81: DP with binary search
Goal: Schedule weighted jobs in O(n log n).
Time: 110 minutes
### Learn
- **Greedy stops working** — With equal values, choosing the earliest end is best. With different profits it is not: one long valuable job may beat two small ones. You then need take-or-skip DP. Show the counterexample.
- **Take or skip with a jump** — Sort by end. `dp[i] = max(dp[i-1], profit + dp[p])`, where p is the number of jobs that end at or before this start. Find p with `bisect_right` on the end times.
- **Limit the number of picks** — For "attend at most k events", add k to the state: `dp[i][k]`. Precompute p once for every i rather than for each k.
### Pattern
```python
from bisect import bisect_right

def job_scheduling(start, end, profit):
    jobs = sorted(zip(end, start, profit))
    ends = [e for e, _, _ in jobs]
    dp = [0] * (len(jobs) + 1)                # dp[i]: best using the first i jobs
    for i, (e, s, p) in enumerate(jobs):
        fits = bisect_right(ends, s, 0, i)    # jobs ending at or before s
        dp[i + 1] = max(dp[i], dp[fits] + p)
    return dp[-1]
```
### Solve
- 1235 — Hard, and asked very often.
- 2008 — The same idea with taxi rides.
- 1751 — Hard. At most k events. Mind the inclusive ends.
### Prove
- Q: Why sort by end time and not by start?
  A: So `dp[i]` covers everything that finishes early enough, and the compatible jobs form a prefix. Sorting by start also works if you define the state from the back and search for the next possible start.
- Q: `bisect_left` or `bisect_right` here?
  A: A job may start exactly when another ends, so ends equal to s must be included. `bisect_right` counts them. If touching were forbidden, you would use `bisect_left`.
### Read
- [bisect module](https://docs.python.org/3/library/bisect.html)

## Day 82: Greedy with proof
Goal: Justify a greedy choice instead of guessing.
Time: 105 minutes
### Learn
- **Two proof styles** — Exchange: turn any optimal answer into the greedy one without making it worse. Staying ahead: after each step greedy is at least as good as any other. Give one of them in two sentences for every greedy solution.
- **Reach as a window** — In Jump Game II, all positions reachable in j jumps form one range. When you pass its end, add a jump and take the furthest reach seen. This is BFS by levels without a queue.
- **Reset the start** — In gas station, if you run out at i, no station between start and i can work either, so restart at i+1. If the total gas covers the total cost, one answer must exist.
### Pattern
```python
def min_jumps(nums):
    jumps = level_end = furthest = 0
    for i in range(len(nums) - 1):            # never jump FROM the last cell
        furthest = max(furthest, i + nums[i])
        if i == level_end:
            jumps += 1
            level_end = furthest
    return jumps
```
### Solve
- 55 — Track the furthest reach. Then go backwards from the goal.
- 45 — Say the BFS link aloud.
- 134 — Prove the reset.
### Prove
- Q: Prove the reset step in gas station.
  A: From the start every intermediate station was reached with fuel ≥ 0. Starting there instead means starting with 0, never more. So it also runs out at or before i, and every one of them can be skipped.
- Q: How do you check quickly whether a greedy idea is wrong?
  A: Write a brute force and compare on thousands of small random inputs. The first difference is a small counterexample. In an interview, try 3 to 4 items by hand.
### Read
- [Algorithms by Jeff Erickson: Greedy (free chapter)](https://jeffe.cs.illinois.edu/teaching/algorithms/book/04-greedy.pdf)

## Day 83: Greedy on strings and ranges
Goal: Keep a range of possibilities instead of trying them all.
Time: 105 minutes
### Learn
- **Last position decides** — For partition labels, a piece cannot end before the last occurrence of any of its letters. Extend the end while scanning and cut when you reach it. This is merging intervals in disguise.
- **A range of open counts** — With "*" as "(", ")" or empty, keep the lowest and highest possible number of open brackets. Fail if the highest drops below 0; clamp the lowest at 0. The end is valid if the lowest is 0. This replaces 3^n choices.
- **Start with the forced move** — In hand of straights, the smallest card left has to begin a group. There is no choice. Finding the forced element is often the whole idea in greedy.
### Pattern
```python
def check_valid_string(s):
    low = high = 0                            # range of possible open brackets
    for ch in s:
        low += 1 if ch == "(" else -1
        high += 1 if ch != ")" else -1
        if high < 0:
            return False                      # too many ")" whatever we choose
        low = max(low, 0)
    return low == 0
```
### Solve
- 763 — One pass after recording the last positions.
- 678 — The range idea, then a version with two stacks.
- 846 — Counter plus sorted keys.
### Prove
- Q: Why is every value between low and high reachable?
  A: Each "*" shifts the count by −1, 0 or +1, so the possible counts stay a range without gaps in steps that matter. Tracking just the two ends is therefore enough.
- Q: Why must the smallest remaining card start a group?
  A: A group is consecutive, and no smaller card exists that could come before it. So it cannot be in the middle or at the end. The choice is forced.
### Read
- [Algorithms by Jeff Erickson: Greedy (free chapter)](https://jeffe.cs.illinois.edu/teaching/algorithms/book/04-greedy.pdf)

## Day 84: Hard greedy
Goal: Combine two passes or a heap with a greedy rule.
Time: 115 minutes
### Learn
- **Two directions** — Candy has a rule for the left neighbour and one for the right. Satisfy each in its own pass and take the maximum. Trying both at once leads to messy corrections.
- **Covered range** — In patching array, keep `miss`, the smallest sum you cannot build yet. If the next number is ≤ miss, the range grows by it. Otherwise add `miss` itself, which doubles the range, the best possible choice.
- **Greedy with regret** — Take each item, and if you break the limit, throw out the worst taken so far with a heap. Course schedule III does this with the longest course. The heap lets you change your mind cheaply.
### Pattern
```python
import heapq

def max_courses(courses):                     # (duration, deadline)
    taken, time = [], 0                       # max-heap of durations
    for duration, deadline in sorted(courses, key=lambda c: c[1]):
        time += duration
        heapq.heappush(taken, -duration)
        if time > deadline:
            time += heapq.heappop(taken)      # drop the longest (value is negative)
    return len(taken)
```
### Solve
- 135 — Hard. Two passes. The O(1) space version is optional.
- 330 — Hard. Explain why adding `miss` is best.
- 630 — Hard. Greedy with regret.
### Prove
- Q: Why does dropping the longest course keep the answer optimal?
  A: The number taken stays as large as possible, and removing the longest leaves the least time used. With the same count and less time, every later course is at least as easy to fit.
- Q: Why sort courses by deadline?
  A: If two taken courses are out of deadline order, swapping them keeps both possible. So some optimal plan is in deadline order, and only that order must be considered.
### Read
- [heapq module](https://docs.python.org/3/library/heapq.html)

## Day 85: Pattern-matching DP
Goal: Solve regular expression matching with a clean state.
Time: 125 minutes
### Learn
- **Look at the pair** — In regex, "x*" is one unit. Two choices: use it zero times (skip two pattern characters), or match one letter and stay on the same unit. Handle the star when you see it as the NEXT character.
- **Two kinds of star** — In wildcard matching, "*" stands for any text by itself, so `dp[i][j] = dp[i-1][j] or dp[i][j-1]`. In regex it repeats the previous character. Compare the two tables next to each other.
- **All solutions** — Word Break II needs every sentence. Memoise from index to list of sentences. The output itself may be exponential, so no method is always fast. Say so.
### Pattern
```python
from functools import lru_cache

def is_match(s, p):
    @lru_cache(None)
    def match(i, j):
        if j == len(p):
            return i == len(s)
        first = i < len(s) and p[j] in (s[i], ".")
        if j + 1 < len(p) and p[j + 1] == "*":
            return match(i, j + 2) or (first and match(i + 1, j))
        return first and match(i + 1, j + 1)
    return match(0, 0)
```
### Solve
- 10 — Hard. Memo version. Explain the table aloud; coding it is optional.
- 44 — Hard. DP. The two-pointer greedy is optional.
- 140 — Hard. Return every sentence.
### Prove
- Q: What is the complexity of regex matching with and without memoisation?
  A: With it, O(m × n), since there are m × n states with constant work. Without it, a pattern with many stars, such as `a*a*a*...a*b`, tries exponentially many splits (three stars alone cost about n^3). The same effect causes real outages known as ReDoS.
- Q: How do real regex engines avoid exponential time?
  A: Engines such as RE2 follow all possible states at once (an NFA simulation), so time is linear in the text. Backtracking engines like Python's `re` can blow up on certain patterns.
### Read
- [Russ Cox: Regular Expression Matching Can Be Simple And Fast](https://swtch.com/~rsc/regexp/regexp1.html)

## Day 86: Review and mock interview 5
Goal: Derive an unseen DP from nothing in 30 minutes.
Time: 125 minutes
### Learn
- **DP families on one page** — From memory, write state, transition and order for: linear, knapsack, LIS, grid, two strings, interval, tree, state machine, bitmask. Find the ones where you hesitate, and redo one problem from each.
- **What to say in a DP round** — Brute force recursion, where it repeats, the state in one sentence, the transition, base cases, cost, then code. Do not say "I think it's DP" and stop there. Show the repeated subproblem.
### Solve
- redo 322 — 10 minutes with the state sentence.
- redo 1143 — 15 minutes including reading back the answer.
- 152 — Unseen, 20 minutes. What must you carry besides the maximum?
- 1937 — Unseen, 30 minutes. Get rid of the inner loop with left and right passes.
### Prove
- Q: You have the recursion but the state seems too large. What now?
  A: Look for variables that follow from others, limit values that stop mattering, swap a state with the answer (dp over value instead of weight), or check whether a greedy order removes a choice.
- Q: How do you debug a wrong DP quickly?
  A: Print the table for a very small input and compare it with a brute-force recursion. The first cell that differs shows whether the base case, the transition or the order is wrong.
### Read
- [Tech Interview Handbook: dynamic programming cheatsheet](https://www.techinterviewhandbook.org/algorithms/dynamic-programming/)
