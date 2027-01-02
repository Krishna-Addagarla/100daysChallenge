# Phase: Dynamic Programming and Greedy
Outcome: You derive DP from the brute force every time, instead of hoping to remember the answer.

## Day 67: From brute force to DP
Goal: Turn any recursion with repeated work into a table in four fixed steps.
Time: 100 minutes
### Learn
- **The four steps** — DP (dynamic programming) starts as a slow recursion, and becomes fast in four steps. Use all four this week.
  Word: memo — a store for answers already calculated. `@lru_cache(None)` above a function adds one
  Word: table — a list, often called `dp`, that a loop fills with answers
  - Step 1: write the recursion, with its base cases
  - Step 2: add a memo ("top-down")
  - Step 3: fill a table instead, smallest problems first ("bottom-up")
  - Step 4: keep only the cells that you still need
  Learn: [Introduction to Dynamic Programming (CP-Algorithms)](https://cp-algorithms.com/dynamic_programming/intro-to-dp.html) — read from the top to the end of "Bottom-up Dynamic Programming". The code is C++
  Done: you can point to each step in today's pattern.
- **Two signs of DP** — The plain recursion `fib(n) = fib(n-1) + fib(n-2)` asks the same questions again and again. That is the first sign.
  Word: subproblem — the same question about a smaller input, such as `fib(3)` inside `fib(5)`
  - Overlapping subproblems: the same call comes back in several places
  - Optimal substructure: the best answer is built from best answers of smaller parts
  - Without the first sign, a memo saves nothing
  Learn: [Introduction to Dynamic Programming (AlgoMaster)](https://algomaster.io/learn/dsa/dp-introduction) — read from the top to the end of "Overlapping Subproblems"
  Done: you printed every call of plain `fib(8)`, and counted 67 calls for only 9 different numbers.
- **State first** — Before you code, decide what one answer describes. For the houses, the state is i: the house where you are now.
  Word: state — the smallest set of values that decides everything that can still happen
  Word: recurrence — the rule that builds one answer from smaller ones
  - Write the state as a sentence: "best(i) is the best loot from house i onward"
  - Base cases are the answers you know without the rule
  - Cost = number of states × work per state. Say it before you code
  Learn: [Introduction to 1-D Dynamic Programming (AlgoMaster)](https://algomaster.io/learn/dsa/1d-dp-introduction) — read "The Core Idea"
  Done: you can give the state, recurrence, base case and cost of `rob_memo`.
### Pattern
```python
from functools import lru_cache

def rob_memo(nums):                           # steps 1 and 2: recursion + memo
    @lru_cache(None)
    def best(i):                              # best loot from house i onward
        if i >= len(nums):                    # base case: no house left
            return 0
        return max(best(i + 1), nums[i] + best(i + 2))    # skip house i, or rob it
    return best(0)

def rob_table(nums):                          # step 3: dp[i] is best(i)
    n = len(nums)
    dp = [0] * (n + 2)
    for i in range(n - 1, -1, -1):            # dp[i + 1] and dp[i + 2] must be ready
        dp[i] = max(dp[i + 1], nums[i] + dp[i + 2])
    return dp[0]

def rob(nums):                                # step 4: only two cells
    next1 = next2 = 0                         # dp[i + 1] and dp[i + 2]
    for x in reversed(nums):
        next1, next2 = max(next1, x + next2), next1
    return next1
```
**The idea:** the recurrence never changes, only the place where answers are stored. For `[2, 7, 9, 3, 1]`, the table from house 0 on is 12, 10, 10, 3, 1. Each cell reads two cells to its right, so the loop runs backwards.
### Solve
- 70 — Do all four steps, and write each one out. From which two steps can you reach step n?
  Asks: you climb 1 or 2 stairs at a time. How many ways lead to stair n? n = 3 gives 3.
- 746 — Where can you start, and where is the finish? The finish is not the last stair.
  Asks: pay `cost[i]` on stair i, then climb 1 or 2. Start on stair 0 or 1. What is the cheapest way to the top? `[10, 15, 20]` gives 15.
- 198 — Say the state sentence before you code. Then write today's three functions from memory.
  Asks: rob houses in a row, but never two neighbours. What is the best loot? `[2, 7, 9, 3, 1]` gives 12.
### Prove
- Q: Top-down or bottom-up: how do you choose?
  A: Top-down follows the recursion, so it is easier to find, and it calculates only the states it needs. But it uses the call stack. Bottom-up is usually faster in Python, and can save memory. Start top-down, and convert it if asked.
- Q: What separates DP from divide and conquer?
  A: Divide and conquer splits a problem into independent parts, as in merge sort, so no question comes back. In DP the parts overlap: they ask the same questions. Storing those answers saves the time.
### Read
- [Algorithms by Jeff Erickson: Dynamic Programming (free chapter)](https://jeffe.cs.illinois.edu/teaching/algorithms/book/03-dynprog.pdf) — harder. Read section 3.4, "The Pattern: Smart Recursion"

## Day 68: One-dimensional DP with conditions
Goal: Handle circles, invalid states and maximum/minimum pairs.
Time: 80 minutes
### Learn
- **Break the circle** — If the houses stand in a ring, the first and the last are neighbours. So you cannot rob both.
  - Solve the row without the first house, and the row without the last house
  - Take the better one. Every allowed plan fits in one of the two rows
  - Turning a new problem into a solved one is a strong move in interviews
  Learn: [House Robber II (AlgoMaster)](https://algomaster.io/learn/dsa/house-robber-ii) — read "Understanding the Problem"
  Done: you can solve `[1, 2, 3, 1]` by hand: the two rows give 4 and 3, so the answer is 4.
- **Counting ways** — If A is 1 and Z is 26, then "12" can mean "AB" or "L": 2 ways. To count, look at the last step.
  - The last letter used one digit (not "0"), or two digits from 10 to 26
  - Add the ways of both cases. An impossible case adds 0
  - The empty text has 1 way: do nothing
  Learn: [Decode Ways (AlgoMaster)](https://algomaster.io/learn/dsa/decode-ways) — read "Understanding the Problem", and "Intuition" under "Approach 3: Bottom-Up Dynamic Programming"
  Done: you can find the answers for "0", "06", "10" and "2101" by hand: 0, 0, 1 and 1.
- **Carry two values** — For the largest product of a subarray, a negative number turns the smallest product into the largest. So carry both along.
  - Keep the best and the worst product that end at this position
  - Each new one: the number alone, or times the old best or worst
  - Ask for every DP: what does the next step need from me?
  Learn: [Maximum Product Subarray (AlgoMaster)](https://algomaster.io/learn/dsa/maximum-product-subarray) — read "Intuition" and "Algorithm" under "Approach 2: Dynamic Programming (Track Min and Max)"
  Done: you can follow `[2, -3, -4]` by hand. The pairs (best, worst) are (2, 2), (-3, -6) and (24, -4).
### Pattern
```python
def num_decodings(s):                         # LeetCode 91
    prev2 = 1                                 # ways for the empty text
    prev1 = 1 if s[0] != "0" else 0           # ways for the first digit
    for i in range(1, len(s)):
        cur = 0
        if s[i] != "0":                       # the last letter used one digit
            cur += prev1
        if 10 <= int(s[i-1:i+1]) <= 26:       # the last letter used two digits
            cur += prev2
        prev2, prev1 = prev1, cur
    return prev1
```
**The idea:** this is the staircase from day 67, but some steps are forbidden. Follow "226": one digit gives 1 way, "22" gives 2, and "226" gives 2 + 1 = 3.
### Solve
- 213 — Call the function of day 67 twice. What happens with only one house?
  Asks: rob houses in a ring, never two neighbours. What is the best loot? `[2, 3, 2]` gives 3.
- 139 — State: can the first i letters be split? For each i, try only the words that end there. What is the answer for 0 letters?
  Asks: can you build the text from words of a list? You may use words again. "applepenapple" with "apple" and "pen" gives True.
### Prove
- Q: What is the complexity of word break?
  A: For n letters and words up to length L, you test up to L lengths at each position. Each test copies and hashes up to L letters, so it costs `O(n × L^2)`. A trie brings it down to `O(n × L)`. Without a memo it is exponential: the work can double with each letter.
- Q: How do you check a base case?
  A: Calculate the first two or three answers by hand, and see if the recurrence gives the same. In counting problems, "one way to do nothing" is usually 1, not 0.
### Read
- [Introduction to DP (USACO Guide)](https://usaco.guide/gold/intro-dp) — read "Example - Frog 1": the same problem, first without and then with DP

## Day 69: Unbounded knapsack
Goal: Know why the order of the loops changes the answer.
Time: 80 minutes
### Learn
- **Combinations or permutations** — Coins 1 and 2 make 3. Is 1+2 the same as 2+1? The order of your two loops decides.
  Word: knapsack — a backpack with limited room. You choose which items go in
  Word: unbounded — you may use each item as often as you like
  - Coins outside, amount inside: order is ignored. Coin 1 is finished before coin 2 starts
  - Amount outside, coins inside: every order counts
  - For "fewest coins", both orders of the loops give the same answer
  Learn: [Introduction to Unbounded Knapsack (AlgoMaster)](https://algomaster.io/learn/dsa/unbounded-knapsack-dp-introduction) — read "What Is the Unbounded Knapsack Pattern?" and "The Core Idea"
  Done: you ran both orders for coins `[1, 2]` and amount 3, and got 2 and 3.
- **Impossible values** — With only the coin 2, you cannot make 3. Fill the table with infinity, so that `min` needs no special case.
  - Why -1 as a mark goes wrong: `min` would choose it
  - Only amount 0 starts with 0
  - Change infinity to -1 at the very end
  Learn: [Coin Change (AlgoMaster)](https://algomaster.io/learn/dsa/coin-change) — read "Intuition" and "Algorithm" under "Approach 3: Bottom-Up DP (Optimal)". The page uses `amount + 1` as infinity
  Done: you can write the table for coin 2 and amounts 0 to 3: 0, infinity, 1, infinity.
- **Why greedy fails** — For coins 1, 3, 4 and amount 6, always taking the largest coin gives 4 + 1 + 1, but 3 + 3 is better.
  - The first choice, 4, looks best, but it spoils the rest
  - DP compares all last coins, so it finds 3 + 3
  - Keep this example ready: interviewers ask why you need DP
  Learn: [Coin Change (AlgoMaster)](https://algomaster.io/learn/dsa/coin-change) — read "Understanding the Problem"
  Done: you can explain this example aloud in 30 seconds, without notes.
### Pattern
```python
def coin_change(coins, amount):               # fewest coins
    INF = float("inf")
    dp = [0] + [INF] * amount                 # dp[a]: fewest coins that make a
    for a in range(1, amount + 1):
        for c in coins:                       # c is the last coin
            if c <= a:
                dp[a] = min(dp[a], dp[a - c] + 1)
    return dp[amount] if dp[amount] != INF else -1

def count_combinations(coins, amount):        # number of ways, order ignored
    dp = [1] + [0] * amount                   # amount 0: one way, take nothing
    for c in coins:                           # coins OUTSIDE
        for a in range(c, amount + 1):
            dp[a] += dp[a - c]
    return dp[amount]
```
**The idea:** `dp[a]` looks back by one coin. `dp[a - c]` may already contain the coin c, so you can use it again. For coins 1 and 2, the second table is 1, 1, 1, 1 after coin 1, and 1, 1, 2, 2 after coin 2.
### Solve
- 322 — First DP. Then BFS (day 54): each amount is a node, and each coin is a step. Compare the two.
  Asks: make the amount with as few coins as possible, or return -1. Coins `[1, 2, 5]` and amount 11 give 3.
- 518 — Explain aloud why the coins are in the outer loop. Then swap the loops, and see what you count.
  Asks: in how many ways can coins make the amount, if order does not matter? Coins `[1, 2, 5]` and amount 5 give 4.
### Prove
- Q: What is the complexity of coin change, and why is it called pseudo-polynomial?
  A: `O(amount × number of coins)`. It depends on the value of the amount, not on how many digits it has. One more digit makes the work about ten times larger. So measured by the length of the input, the time is exponential.
- Q: How do you return the coins used, and not only the number?
  A: Store in `choice[a]` the coin that gave the best result for a. Then start at the amount, subtract the chosen coin, and repeat until you reach 0.
### Read
- [Knapsack DP (USACO Guide)](https://usaco.guide/gold/knapsack) — read "Solution - Dice Combinations": here every order counts

## Day 70: 0/1 knapsack
Goal: Use each item once and see knapsack in subset problems.
Time: 110 minutes
### Learn
- **Loop backwards** — Now you may use each item only once: 0 or 1 times. In a table with one row, the direction of the loop decides this.
  - From high to low, you read cells without this item: used at most once
  - From low to high, the cells may already contain it. That is day 69
  Learn: [Introduction to the 0/1 Knapsack Pattern (AlgoMaster)](https://algomaster.io/learn/dsa/01-knapsack-dp-introduction) — read "The Core Idea", up to the end of "Space Optimization: 2D to 1D"
  Done: you tried both directions with one coin of 1 and sums 0 to 3. Downwards reaches 0 and 1, upwards reaches all four.
- **Algebra first** — Target sum: put + or - before each number. Two lines of algebra turn this into a knapsack.
  - P is the sum of the numbers with +, and N of those with -
  - P - N = target and P + N = total, so P = (total + target) / 2
  - Now count the subsets with sum P
  - The answer is 0 if total + target is odd or negative
  Learn: [Target Sum (AlgoMaster)](https://algomaster.io/learn/dsa/target-sum) — read "Intuition" under "Approach 3: Optimal (Subset Sum DP)"
  Done: you can find P for `[1, 1, 1, 1, 1]` and target 3 on paper: (5 + 3) / 2 = 4.
- **Same problem, new story** — Today's three problems hide the same knapsack: you take or skip each number, and watch the sums you can reach.
  - 416 and 1049 ask if a sum is reachable. 494 counts the ways
  - With a bitset (day 57), bit s is 1 if the sum s is reachable
  - `bits |= bits << x` adds the number x. Start with `bits = 1`: sum 0
  Learn: [Introduction to the 0/1 Knapsack Pattern (AlgoMaster)](https://algomaster.io/learn/dsa/01-knapsack-dp-introduction) — read the table under "The Family". Bitsets are not on this page
  Done: you can say which sums `[1, 2]` reaches: 0, 1, 2 and 3, so the bits are `1111`.
### Pattern
```python
def can_partition(nums):                      # two groups with equal sums?
    total = sum(nums)
    if total % 2:
        return False
    target = total // 2
    dp = [True] + [False] * target            # dp[s]: can some numbers make s?
    for x in nums:
        for s in range(target, x - 1, -1):    # downward: use x at most once
            dp[s] = dp[s] or dp[s - x]        # skip x, or take x
    return dp[target]
```
**The idea:** if one group makes half of the total, the other group is the other half. For `[1, 2, 3]`, half is 3. After the number 1 you can reach 0 and 1. After 2, you can reach 0 to 3, so the answer is True.
### Solve
- 416 — First the table. Then the bitset version: how do you test one bit at the end?
  Asks: can you split the numbers into two groups with the same sum? `[1, 5, 11, 5]` gives True.
- 494 — Do the algebra on paper first. Then replace `or` by adding, and start with one way for sum 0.
  Asks: in how many ways can you place + and - to reach the target? `[1, 1, 1, 1, 1]` and target 3 give 5.
- 1049 — Each stone ends up with + or -. So split the stones into two piles that are as equal as possible.
  Asks: smash two stones, and keep the difference. What is the smallest stone at the end? `[2, 7, 4, 1, 8, 1]` gives 1.
### Prove
- Q: Why does looping downward stop an item from being used twice?
  A: `dp[s]` reads `dp[s - x]`, a smaller index. Going down, this cell is not updated for the item yet, so it knows only earlier items. Going up, it may already contain x, and you would add x again.
- Q: What do you do if the capacity is 10^9 but there are only 40 items?
  A: Use "meet in the middle". List all sums of each half: 2^20, about a million each. Sort one list. For every sum of the other list, find the best partner with binary search. That is far less than 2^40 subsets.
### Read
- [Knapsack Problem (CP-Algorithms)](https://cp-algorithms.com/dynamic_programming/knapsack.html) — read "0-1 Knapsack" and "Complete Knapsack", which is the unbounded one

## Day 71: Longest increasing subsequence
Goal: Solve LIS in O(n log n) and explain why it is right.
Time: 80 minutes
### Learn
- **The O(n^2) version** — In `[3, 1, 4, 2, 5]`, one longest increasing subsequence (LIS) is 3, 4, 5. Find it with one answer per position.
  - State: `dp[i]` is the length of the longest one that ends with number i
  - Look at every earlier smaller number, and add 1 to the best of them
  - Without "ends with", you cannot know if the next number fits
  - The answer is the largest cell, not the last one
  Learn: [Longest Increasing Subsequence (AlgoMaster)](https://algomaster.io/learn/dsa/longest-increasing-subsequence) — read "Approach 1: Dynamic Programming", down to the end of "Example Walkthrough"
  Done: you can write `dp` for `[3, 1, 4, 2, 5]`: 1, 1, 2, 2, 3.
- **Smallest tails** — For each length, remember only the smallest possible last number. A small last number is easier to extend.
  Word: tail — the last number of an increasing subsequence
  - `tails[k]` belongs to length k + 1
  - `tails` is always sorted, so `bisect` finds the place for a new number (day 22)
  - The length of `tails` is the answer. Its content is often not a real subsequence
  Learn: [Longest Increasing Subsequence (AlgoMaster)](https://algomaster.io/learn/dsa/longest-increasing-subsequence) — read "Approach 2: Binary Search with Patience Sorting", down to the end of "Example Walkthrough"
  Done: you can show that `[3, 4, 1]` ends with the tails `[1, 4]`, although 4 comes before 1.
- **Two dimensions** — One envelope fits into another if both its width and its height are smaller. How many can you nest?
  - Sort by width, from small to large. Then find the LIS of the heights
  - For equal widths, put the larger height first. Then two of them never nest
  - The sort key is `(width, -height)`
  Learn: [Russian Doll Envelopes (AlgoMaster)](https://algomaster.io/learn/dsa/russian-doll-envelopes) — read "Intuition" under "Approach 2: Sort + LIS with Binary Search (Optimal)"
  Done: you can show that `[[1, 1], [1, 2]]` must give 1, and that the wrong order of heights gives 2.
### Pattern
```python
from bisect import bisect_left

def lis(nums):
    tails = []
    for x in nums:
        i = bisect_left(tails, x)             # first tail >= x
        if i == len(tails):
            tails.append(x)                   # x extends the longest one
        else:
            tails[i] = x                      # a smaller tail is easier to extend
    return len(tails)
```
**The idea:** each number extends the longest subsequence, or makes one tail smaller. For `[3, 1, 4, 2, 5]`, the tails are `[3]`, `[1]`, `[1, 4]`, `[1, 2]` and `[1, 2, 5]`, so the answer is 3. If equal neighbours are allowed, use `bisect_right`.
### Solve
- 300 — Write both versions, and compare them on random lists.
  Asks: how long is the longest subsequence that always goes up? `[10, 9, 2, 5, 3, 7, 101, 18]` gives 4.
- 673 — For each position, store the best length and the number of ways. What changes if you find the same length again?
  Asks: how many longest increasing subsequences are there? `[1, 3, 5, 4, 7]` gives 2.
### Prove
- Q: Why can you replace a tail with a smaller value?
  A: The length stays the same. Every later number that can follow the old tail can also follow the smaller one. So you lose nothing, and more numbers may fit later.
- Q: How do you recover the actual subsequence in O(n log n)?
  A: Store the index of each tail too. When you place a number, save the index of the tail just left of it: that is its predecessor. At the end, start at the last tail, follow these links back, and reverse the result.
### Read
- [Longest increasing subsequence (CP-Algorithms)](https://cp-algorithms.com/dynamic_programming/longest_increasing_subsequence.html) — read "Restoring the subsequence", if the last answer above is not clear

## Day 72: Grid DP
Goal: Fill a grid table and shrink it to one row.
Time: 100 minutes
### Learn
- **Where do I come from?** — If you move only right and down, you enter each cell from above or from the left. Its answer needs only these two.
  - Fill row by row, from left to right. Then both cells are ready
  - The first row and the first column have only one way in
  - With moves in all four directions, no order works. Use BFS or Dijkstra
  Learn: [Introduction to 2D Grid DP (AlgoMaster)](https://algomaster.io/learn/dsa/2d-grid-dp-introduction) — read "What Is 2D Grid DP?" and "The Core Idea"
  Done: you can fill the table of paths for 3 rows and 3 columns: 1 1 1, then 1 2 3, then 1 3 6.
- **One row is enough** — Each row reads only the row above it. So keep one list, and write the new row over the old one.
  - In `row[c] += row[c - 1]`, the old `row[c]` is the value from above
  - `row[c - 1]` is already new, so it is the value from the left
  - Write down what each name means before and after the update
  Learn: [Unique Paths (AlgoMaster)](https://algomaster.io/learn/dsa/unique-paths) — read "Approach 3: Dynamic Programming (Space-Optimized 1D)", down to the end of "Example Walkthrough"
  Done: you can turn `[1, 1, 1]` into `[1, 2, 3]` and then `[1, 3, 6]`, cell by cell.
- **Largest square** — The table can also hold sizes: `dp[r][c]` is the side of the largest square of ones whose bottom-right corner is here.
  - For a cell with 1: one more than the smallest of above, left and diagonal
  - The smallest of the three sets the limit, because all three squares must be full
  - For a cell with 0, the side is 0
  Learn: [Maximal Square (AlgoMaster)](https://algomaster.io/learn/dsa/maximal-square) — read "Intuition" under "Approach 2: Dynamic Programming (2D Table)"
  Done: you drew a 3×3 grid of ones, and your last cell is 3. Then you put a 0 in a corner, and explained the change.
### Pattern
```python
def maximal_square(matrix):                   # cells are "0" or "1"
    cols = len(matrix[0])
    row, best = [0] * (cols + 1), 0           # one extra 0 on the left
    for line in matrix:
        diagonal = 0                          # value up and left
        for c in range(1, cols + 1):
            above = row[c]                    # save it before you overwrite it
            if line[c - 1] == "1":
                row[c] = 1 + min(above, row[c - 1], diagonal)
            else:
                row[c] = 0
            diagonal = above                  # for the next column
            best = max(best, row[c])
    return best * best                        # the area
```
**The idea:** one row holds old and new values at the same time. The only value that gets lost is the one up and left, so save it in `diagonal`. For the rows "11" and "11", the list is `[0, 1, 1]`, then `[0, 1, 2]`. The area is 2 × 2 = 4.
### Solve
- 62 — First the table, then one row. Then the formula: of all m + n - 2 moves, choose which m - 1 go down (`math.comb`).
  Asks: how many ways lead from the top-left to the bottom-right corner, moving only right and down? 3 rows and 7 columns give 28.
- 64 — First write the sums into the grid itself. Then use one separate row. Be careful with the first row and column.
  Asks: same moves, but each cell has a cost. What is the cheapest total? `[[1, 3, 1], [1, 5, 1], [4, 2, 1]]` gives 7.
- 221 — Write the version with the full table first. Explain aloud why you take the smallest of three.
  Asks: how large is the area of the largest square of ones? `["10100", "10111", "11111", "10010"]` gives 4.
### Prove
- Q: When can't grid path problems use DP?
  A: When you can move in all directions. Then ways can form cycles, and no cell can be calculated first. Use BFS if every step costs the same, or Dijkstra if costs differ but are never negative.
- Q: How do you return the path of minimum cost?
  A: Keep the full table. Start at the end, and always go back to the cheaper of the two cells above and left. Then reverse the path. The version with one row cannot do this, because the older rows are gone.
### Read
- [Paths on Grids (USACO Guide)](https://usaco.guide/gold/paths-grids) — read "Solution - Grid Paths": the same table, with blocked cells

## Day 73: Longest common subsequence
Goal: Compare two sequences with a two-index state.
Time: 95 minutes
### Learn
- **State on two prefixes** — The longest common subsequence (LCS) of "sea" and "eat" is "ea". The state needs two numbers: how much of each text you look at.
  - `dp[i][j]`: the answer for i letters of A and j letters of B
  - Last letters equal: take the diagonal cell plus 1
  - Otherwise drop one letter from A or B, and take the better result
  - An extra row and column of zeros stand for the empty text
  Learn: [Introduction to String DP (AlgoMaster)](https://algomaster.io/learn/dsa/string-dp-introduction) — read "The Core Idea", up to the end of "The 2D Table Structure"
  Done: you can fill the table for "sea" and "eat". The last row is 0, 1, 2, 2.
- **Read the answer back** — The last cell gives only the length. To get the letters, walk back from the bottom-right corner.
  - Letters equal: write the letter down, and go diagonally
  - Otherwise go to the larger cell, above or left
  - You collect the letters from the end, so reverse them
  - Tools like `diff` compare two files with the same idea
  Learn: [Shortest Common Supersequence (AlgoMaster)](https://algomaster.io/learn/dsa/shortest-common-supersequence) — read "Intuition" and "Algorithm" under "Approach 2: LCS-Based DP with Traceback"
  Done: you printed one LCS of two words of your own, and checked it by eye.
- **Related problems** — Some problems are the LCS in another story. With lengths m and n, a small formula is enough.
  - Fewest deletions that make two texts equal: m + n - 2 × LCS
  - Shortest text that contains both as subsequences: m + n - LCS
  - Look for such a formula before you invent a new DP
  Learn: [Shortest Common Supersequence (AlgoMaster)](https://algomaster.io/learn/dsa/shortest-common-supersequence) — read "Understanding the Problem". The formula for deletions is not on this page
  Done: for "sea" and "eat" you can find both by hand: 2 deletions, and the text "seat" with 4 letters.
### Pattern
```python
def lcs(a, b):
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i-1] == b[j-1]:              # letter number i is a[i-1]
                dp[i][j] = dp[i-1][j-1] + 1
            else:
                dp[i][j] = max(dp[i-1][j], dp[i][j-1])

    letters, i, j = [], m, n                  # read one answer back
    while i and j:
        if a[i-1] == b[j-1]:
            letters.append(a[i-1])
            i, j = i - 1, j - 1
        elif dp[i-1][j] >= dp[i][j-1]:
            i -= 1
        else:
            j -= 1
    return "".join(reversed(letters))
```
**The idea:** the first half fills the table, and the second half walks back through it. Filling costs `O(m × n)`, and walking back only `O(m + n)`. For "sea" and "eat", the walk drops the t, writes a and e, and stops at s.
### Solve
- 1143 — First the full table, then only two rows. Which rows does a cell read?
  Asks: how long is the longest common subsequence of two texts? "abcde" and "ace" give 3.
- 1092 — Hard. Fill the LCS table and walk back. But now write down every letter: a shared one only once. What is left at the end?
  Asks: find a shortest text that contains both texts as subsequences. "abac" and "cab" give "cabac".
### Prove
- Q: How do you find the longest common SUBSTRING instead?
  A: A substring has no gaps. So `dp[i][j]` is the length of the common part that ends exactly here. Letters equal: diagonal plus 1. Otherwise: 0. The answer is the largest cell of the table, not the last one.
- Q: Why is it safe to always match when the last letters are equal?
  A: Take a best answer that does not pair these two letters. At most one of them has another partner. Drop that pair, and pair the two last letters instead. The answer is not shorter, so matching is never worse.
### Read
- [Paths on Grids (USACO Guide)](https://usaco.guide/gold/paths-grids) — read "Solution - Longest Common Subsequence": why this is a path through a grid

## Day 74: Edit distance and string matching
Goal: Derive edit distance and count matching subsequences.
Time: 95 minutes
### Learn
- **Three operations, three cells** — How many changes turn "sea" into "eat"? Two: delete the s, and insert a t.
  Word: edit distance — the fewest single letters you must delete, insert or replace to turn one text into the other
  - Delete: take the cell above, plus 1
  - Insert: take the cell on the left, plus 1. Replace: the diagonal cell, plus 1
  - Equal letters: take the diagonal cell, free of charge
  - First row and column count 0, 1, 2: one text is empty
  Learn: [Introduction to String DP (AlgoMaster)](https://algomaster.io/learn/dsa/string-dp-introduction) — read "Intuition" and "Step-by-Step Trace" under "Example Walkthrough: Edit Distance (LeetCode 72)"
  Done: you can say which cell stands for which operation, without looking.
- **Counting versions** — The same table can count. In how many ways can you pick the letters of "rabbit" from "rabbbit"? Leave out any one b: 3 ways.
  - Letters equal: add "use it" (diagonal) and "skip it" (above)
  - Otherwise you can only skip it: copy the cell above
  - With one row, go from right to left, as in day 70
  Learn: [Distinct Subsequences (AlgoMaster)](https://algomaster.io/learn/dsa/distinct-subsequences) — read "Intuition" under "Approach 2: Bottom-Up DP (2D Table)", and under "Approach 3: Space-Optimized DP (1D Array)"
  Done: you can say what goes wrong from left to right: one letter is used twice.
- **Used in the real world** — Spell checkers, search boxes and DNA research compare texts this way. Often one question is enough: is the distance at most k?
  Word: band — the cells close to the diagonal of the table
  - Each step away from the diagonal costs one insert or delete
  - So distance k stays inside a band of 2k + 1 cells per row
  - That costs `O(n × k)` instead of `O(n^2)`
  Learn: [Levenshtein Distance Computation (Baeldung)](https://www.baeldung.com/cs/levenshtein-distance-computation) — read "5.2. Upper Boundary and Minimum Distance". Levenshtein distance is another name for edit distance
  Done: for 1,000 letters and k = 2, you can compare the cells: about 5,000 instead of 1,000,000.
### Pattern
```python
def edit_distance(a, b):                      # turn a into b
    row = list(range(len(b) + 1))             # from an empty text: insert all
    for i, ca in enumerate(a, 1):             # i starts at 1
        diagonal, row[0] = row[0], i          # to an empty text: delete all
        for j, cb in enumerate(b, 1):
            above = row[j]
            if ca == cb:
                row[j] = diagonal             # no change needed
            else:                             # delete, insert, replace
                row[j] = 1 + min(above, row[j - 1], diagonal)
            diagonal = above
    return row[-1]
```
**The idea:** this is the row of day 72 again, with the same saved `diagonal`. For "sea" and "eat", the row starts as `[0, 1, 2, 3]` and ends as `[3, 2, 1, 2]`. The last cell is the answer, 2.
### Solve
- 72 — Write the full table first, then one row. Say aloud what each of the three cells means.
  Asks: how few inserts, deletes and replacements turn one word into another? "horse" to "ros" gives 3.
- 115 — Hard. What is the answer if the second text is empty? Start the table with that.
  Asks: how many different choices of letters from s spell t? s = "rabbbit" and t = "rabbit" give 3.
### Prove
- Q: How would you suggest spelling corrections over a million-word dictionary?
  A: Do not compare with every word. First find a few candidates: words that share short letter groups (n-grams), or a walk through a trie that allows at most 2 edits. A BK-tree, which groups words by distance, also works. Then rank them by distance and by how common they are.
- Q: In interleaving string, why do you need only two indices and not three?
  A: There you check if texts A and B can be mixed into C, each in its own order. After i letters of A and j of B, you are always at letter i + j of C. This third number tells you nothing new, so leave it out.
### Read
- [How to Write a Spelling Corrector (Peter Norvig)](https://norvig.com/spell-correct.html) — read "How It Works: Some Python": a small corrector that finds words one or two edits away

## Day 75: Palindrome DP
Goal: Solve palindrome problems by growing from the centre or by interval.
Time: 80 minutes
### Learn
- **Grow from the centre** — A palindrome is the same on both sides of its centre. So start at each centre, and step outwards while both letters match.
  - The centre is a letter ("aba") or a gap between two letters ("bb")
  - So n letters have n + (n - 1) = 2n - 1 centres
  - The cost is `O(n^2)` time, but only `O(1)` extra space
  Learn: [Longest Palindromic Substring (AlgoMaster)](https://algomaster.io/learn/dsa/longest-palindromic-substring) — read "Intuition" and "Algorithm" under "Approach 2: Expand Around Center"
  Done: you can list the 5 centres of "abb", and say from which one "bb" grows.
- **Fill by length** — A table can answer "is this part a palindrome?" for every part. Each cell needs the shorter part inside it.
  Word: interval DP — a DP whose state is a part of the input, from position i to position j
  - Rule: the two outer letters match, and the inside is a palindrome
  - So `dp[i][j]` reads `dp[i+1][j-1]`: fill short parts first
  - Letting i run backwards works too. Forwards, you read empty cells
  Learn: [Longest Palindromic Substring (AlgoMaster)](https://algomaster.io/learn/dsa/longest-palindromic-substring) — read "Intuition" and "Algorithm" under "Approach 3: Dynamic Programming"
  Done: you can name the True cells for "aba": the three single letters, and the whole text.
- **Subsequence version** — Now you may leave letters out. The longest palindromic subsequence of "bbbab" is "bbbb".
  - It is as long as the LCS (day 73) of the text and its reverse
  - Fewest letters to insert for a palindrome: n minus that length
  - For substrings, Manacher's algorithm needs only `O(n)`. Interviews rarely ask you to write it
  Learn: [Longest Palindromic Subsequence (AlgoMaster)](https://algomaster.io/learn/dsa/longest-palindromic-subsequence) — read "Understanding the Problem", and "Intuition" under "Approach 4: Reduction to Longest Common Subsequence". Insertions are not on this page
  Done: for "abca" you can show the length 3, and make a palindrome with 1 insertion.
### Pattern
```python
def longest_palindrome(s):
    best = (0, 0)                             # (length, start)
    def grow(l, r):
        nonlocal best
        while l >= 0 and r < len(s) and s[l] == s[r]:
            l, r = l - 1, r + 1
        best = max(best, (r - l - 1, l + 1))  # compares the lengths first
    for i in range(len(s)):
        grow(i, i)                            # the centre is a letter
        grow(i, i + 1)                        # the centre is a gap
    length, start = best
    return s[start:start + length]
```
**The idea:** the loop stops one step too far on each side, so the palindrome runs from l + 1 to r - 1. For "abb", the gap between the two b stops at l = 0 and r = 3. That gives length 2 and start 1: "bb".
### Solve
- 5 — Grow from every centre. Explain aloud why the length is `r - l - 1`.
  Asks: which substring is the longest palindrome? "babad" gives "bab" or "aba".
- 516 — First interval DP: what if the outer letters match, and what if not? Then reuse your LCS.
  Asks: how long is the longest palindrome you get by leaving letters out? "bbbab" gives 4.
### Prove
- Q: Compare the ways to find the longest palindromic substring.
  A: Brute force takes `O(n^3)` time. A table takes `O(n^2)` time and space. Growing from the centre takes `O(n^2)` time and `O(1)` space, and it is the best one to code in an interview. Manacher's algorithm takes `O(n)` for both, but it is harder to write.
- Q: Why is the length r − l − 1 after the loop?
  A: The loop stops one step too far on each side, where the letters differ or the text ends. So the palindrome runs from l + 1 to r - 1. That is (r - 1) - (l + 1) + 1 = r - l - 1 letters.
### Read
- [Manacher's Algorithm (CP-Algorithms)](https://cp-algorithms.com/string/manacher.html) — harder. Read "Trivial algorithm" and "Manacher's algorithm", if you want to know the `O(n)` way

## Day 76: DP as a state machine
Goal: Draw states and arrows, then turn the picture into code.
Time: 100 minutes
### Learn
- **Draw it first** — You trade a stock, and each day you hold a share or you do not. Draw these situations as circles, and the moves as arrows.
  Word: state machine — a few states, and rules for moving from one to another
  Word: share — a small part of a company, which you can buy and sell
  - Today's states: holding, just sold, resting. The moves: buy, sell, wait
  - New value of a state: the best of its incoming arrows
  - So the code has one line per state
  Learn: [State Machine DP (AlgoMaster)](https://algomaster.io/learn/dsa/state-machine-dp-introduction) — read "What Is State Machine DP?", "The Core Idea" and "Setting Up The States"
  Done: you can draw the three circles and all arrows without looking.
- **Today depends on yesterday** — Calculate all new values from the old ones. If you update them one by one, two moves can happen on the same day.
  - A tuple assignment calculates the whole right side first
  - One by one, `rest` would already see today's sale, and the waiting day is lost
  - Ask which moves the problem allows on one day
  Learn: [Best Time to Buy and Sell Stock with Cooldown (AlgoMaster)](https://algomaster.io/learn/dsa/best-time-to-buy-and-sell-stock-with-cooldown) — read "Intuition" and "Algorithm" under "Approach 3: Space-Optimized State Machine DP"
  Done: you updated one by one for `[1, 2, 3, 0, 2]`, and got 4 instead of 3.
- **Start values** — Before the first day you cannot hold a share. So this state starts at minus infinity, which means "impossible".
  - Starting at 0 would mean: you own a share that cost nothing
  - Minus infinity loses in every `max`, so no wrong plan can win
  - "Resting" starts at 0: no share, no profit
  Learn: [State Machine DP (AlgoMaster)](https://algomaster.io/learn/dsa/state-machine-dp-introduction) — read "Step-by-Step Trace". Its row for day 0 is our result after the first price
  Done: you started `hold` at 0 for `[5, 4]`, and got the wrong profit 5 instead of 0.
### Pattern
```python
def max_profit_cooldown(prices):              # LeetCode 309
    hold, sold, rest = float("-inf"), 0, 0
    for p in prices:
        hold, sold, rest = (
            max(hold, rest - p),              # keep the share, or buy after resting
            hold + p,                         # sell today
            max(rest, sold),                  # do nothing
        )
    return max(sold, rest)
```
**The idea:** each name is the best profit so far if the day ends in this state. For `[1, 2, 3, 0, 2]`, the best plan is: buy at 1, sell at 2, rest, buy at 0, sell at 2. The profit is 1 + 2 = 3.
### Solve
- 121 — Remember the lowest price so far. Then compare: this is Kadane (day 7) on the daily changes.
  Asks: buy once, and sell once later. What is the best profit? `[7, 1, 5, 3, 6, 4]` gives 5.
- 122 — First add up every rise. Then write the machine with two states: holding, or not.
  Asks: trade as often as you like, with at most one share at a time. `[7, 1, 5, 3, 6, 4]` gives 7.
- 309 — Draw the three states and their arrows before you code. From which state may you buy?
  Asks: like 122, but after a sale you must wait one day before you buy. `[1, 2, 3, 0, 2]` gives 3.
### Prove
- Q: Why does adding every rise solve stock trading with unlimited trades?
  A: The profit from day i to day j is the sum of the daily changes between them. Nobody can earn more than all the positive changes together. You can really get that sum: hold a share exactly on the days when the price rises.
- Q: Where else does state machine DP appear?
  A: In painting houses, where the state is the last colour, and in counting texts without repeated neighbours. Matching a search pattern works this way too. So does the Viterbi algorithm, which finds the most likely words in recorded speech.
### Read
- [Best Time to Buy and Sell Stock II (AlgoMaster)](https://algomaster.io/learn/dsa/best-time-to-buy-and-sell-stock-ii) — read "Intuition" under "Approach 4: Greedy (Sum of Positive Differences)", if the first answer above is not clear

## Day 77: State machines with a budget
Goal: Add a count of actions to a DP state.
Time: 95 minutes
### Learn
- **One more dimension** — You may now trade at most k times. So the state needs two things: how many trades you used, and if you hold a share.
  Word: dimension — one value of the state. Each one adds an index to the table
  - Two plans can look the same today, but only one has trades left
  - Choose one rule: a trade counts when you buy
  - If buying and selling both count, k = 2 allows only one trade
  Learn: [State Machine DP (AlgoMaster)](https://algomaster.io/learn/dsa/state-machine-dp-introduction) — read "Why A Third Dimension" and "Recurrence"
  Done: for `[1, 5, 2, 6]` you can find the best profit with one trade (5) and with two (8).
- **Check the extreme** — Each trade needs a day to buy and a later day to sell. So in 6 days, more than 3 trades never help.
  - If k is at least n // 2, the limit has no effect
  - Then add up every rise, as in 122
  - Without this check, a huge k fills the memory
  Learn: [State Machine DP (AlgoMaster)](https://algomaster.io/learn/dsa/state-machine-dp-introduction) — read "Special Case: k Is Large"
  Done: you can say which k is large enough for 7 prices: 3.
- **Fees** — Now each trade costs a fixed fee. Subtract it once per trade, when you buy or when you sell, but not both times.
  - Adding every rise fails: each small trade would pay its own fee
  - Two states are enough: with a share, and without one
  - A trade only helps if its whole rise is larger than the fee
  Learn: [Best Time to Buy and Sell Stock with Transaction Fee (AlgoMaster)](https://algomaster.io/learn/dsa/best-time-to-buy-and-sell-stock-with-transaction-fee) — read "Understanding the Problem", and "Intuition" under "Approach 1: Dynamic Programming with Arrays"
  Done: for `[1, 3, 5]` and fee 2, you can show that two small trades earn 0, and one long trade earns 2.
### Pattern
```python
def max_profit_k(k, prices):                  # LeetCode 188
    if k >= len(prices) // 2:                 # the limit has no effect
        return sum(max(0, b - a) for a, b in zip(prices, prices[1:]))
    cash = [0] * (k + 1)                      # cash[j]: no share, at most j trades
    hold = [float("-inf")] * (k + 1)          # hold[j]: a share, bought in trade j
    for p in prices:
        for j in range(1, k + 1):
            cash[j] = max(cash[j], hold[j] + p)       # sell
            hold[j] = max(hold[j], cash[j-1] - p)     # buy: this starts trade j
    return cash[k]
```
**The idea:** this is the machine with two states, once for each number of trades. Only buying moves from `j - 1` to `j`. Here `cash[j-1]` may already contain a sale from today. That is allowed: selling and buying at the same price changes nothing.
### Solve
- 714 — Take the two states of 122. In which one line do you subtract the fee?
  Asks: trade as often as you like, but each trade costs a fee. `[1, 3, 2, 8, 4, 9]` and fee 2 give 8.
- 188 — Hard. Write the state as a sentence first. Then say aloud why the extreme case matters.
  Asks: what is the best profit with at most k trades? k = 2 and `[3, 2, 6, 5, 0, 3]` give 7.
### Prove
- Q: What is the complexity for k trades, and can memory be reduced?
  A: The time is `O(n × k)` for n days. The plain table also needs `O(n × k)` memory. But each day reads only the day before, so two lists of k + 1 numbers are enough.
- Q: How do you decide that a problem needs one more dimension?
  A: Look for two situations with the same state but a different future. Two traders have the same money and no share, but one has no trades left. Their best results differ, so the number of trades belongs in the state.
### Read
- [Best Time to Buy and Sell Stock with Transaction Fee (AlgoMaster)](https://algomaster.io/learn/dsa/best-time-to-buy-and-sell-stock-with-transaction-fee) — read "Intuition" under "Approach 3: Greedy": a greedy rule that does work with fees

## Day 78: Interval DP
Goal: Solve problems by asking which action happens LAST.
Time: 85 minutes
### Learn
- **Think backwards** — You burst balloons in a row. Each one earns its number times its two current neighbours. Which order earns most? Ask which balloon bursts last.
  - Burst one first, and its neighbours meet. Now left and right depend on each other
  - The last one in a range has fixed neighbours: the borders l and r
  - So the left and right parts are separate problems
  Learn: [Burst Balloons (AlgoMaster)](https://algomaster.io/learn/dsa/burst-balloons) — read "Understanding the Problem", and "Intuition" under "Approach 2: Bottom-Up Interval DP"
  Done: you tried both orders for `[3, 5]` by hand, and got 20 and 18.
- **Order of filling** — A long range needs the answers of all shorter ranges inside it. So the outer loop runs over the length.
  - Loop over the length, then the start l, then the split point k
  - Three loops cost `O(n^3)`
  - So "n is at most 500" in a problem is a hint for interval DP
  Learn: [Burst Balloons (AlgoMaster)](https://algomaster.io/learn/dsa/burst-balloons) — read "Algorithm" and "Example Walkthrough" under "Approach 2: Bottom-Up Interval DP"
  Done: you can say which cells `dp[0][3]` reads for the padded list `[1, 3, 5, 1]`: `dp[0][1]`, `dp[1][3]`, `dp[0][2]` and `dp[2][3]`.
- **Same skeleton** — Many problems use one rule: the best of (l, r) is the best split k of `best(l, k) + best(k, r) + cost`.
  - Stick: add 0 and n to the cuts. Cost: the length of the piece
  - Here k is the first cut, because the two pieces never meet again
  - Joining neighbouring piles and multiplying a chain of matrices work the same way
  Learn: [Minimum Cost to Cut a Stick (AlgoMaster)](https://algomaster.io/learn/dsa/minimum-cost-to-cut-a-stick) — read "Understanding the Problem", and "Intuition" and "Algorithm" under "Approach 3: Bottom-Up DP (Optimal)"
  Done: you can write the rule for the stick, and say where the cost differs from the balloons.
### Pattern
```python
def burst_balloons(nums):                     # LeetCode 312
    a = [1] + nums + [1]                      # borders, which never burst
    n = len(a)
    dp = [[0] * n for _ in range(n)]          # all balloons between l and r
    for length in range(2, n):                # r - l, from small to large
        for l in range(n - length):
            r = l + length
            dp[l][r] = max(dp[l][k] + a[l] * a[k] * a[r] + dp[k][r]
                           for k in range(l + 1, r))     # k bursts LAST
    return dp[0][n - 1]
```
**The idea:** `dp[l][r]` covers the balloons between l and r, without l and r themselves. For `[3, 5]`, the list is `[1, 3, 5, 1]`. If 3 is last, you earn 15 + 3 = 18. If 5 is last, you earn 15 + 5 = 20. So the answer is 20.
### Solve
- 1547 — Hard. Sort the cuts, and add 0 and n. What does one cut between l and r cost?
  Asks: each cut costs the length of the piece you cut. Which order is cheapest? Length 7 and cuts `[1, 3, 4, 5]` give 16.
- redo 72 — Edit distance from day 74: an empty file, 15 minutes, no notes. First say what the three cells mean.
  Asks: how few inserts, deletes and replacements turn one word into another? "horse" to "ros" gives 3.
### Prove
- Q: Why does choosing the first balloon to burst fail as a DP?
  A: After it bursts, its left and right neighbours meet. So the score on one side depends on what is left on the other side. The two subproblems are no longer independent, and then you cannot add up their best answers.
- Q: How do you recognise interval DP from the statement?
  A: You join, cut or remove items in a row, and the order changes the cost. The cost depends on the ends of a range. And n is small, only a few hundred.
### Read
- [Range DP (USACO Guide)](https://usaco.guide/gold/dp-ranges) — read "Tutorial": the signs of an interval DP in a few lines

## Day 79: DP on trees and DAGs
Goal: Use graph structure as the order for a DP.
Time: 110 minutes
### Learn
- **DFS with memo is a topological DP** — In a grid of numbers, you may only step to a larger number. So you never come back, and the steps form a DAG.
  - State: the longest path that starts at this cell
  - With a memo, each cell is calculated once: `O(rows × columns)`
  - You need no visited set: numbers only grow, so there is no cycle
  Learn: [Longest Increasing Path in a Matrix (AlgoMaster)](https://algomaster.io/learn/dsa/longest-increasing-path-in-a-matrix) — read "Intuition" and "Algorithm" under "Approach 2: DFS with Memoization"
  Done: you can explain aloud why the same code fails if equal numbers are allowed.
- **States for a node** — A camera on a tree node watches the node, its parent and its children. Each node reports one of three states to its parent.
  - 0: nobody watches me. 1: I have a camera. 2: a child watches me
  - Place cameras as late as possible: on a leaf's parent, not on the leaf
  - A missing child counts as 2. At the end, check the root
  Learn: [Binary Tree Cameras (AlgoMaster)](https://algomaster.io/learn/dsa/binary-tree-cameras) — read "Understanding the Problem", and "Intuition" and "Algorithm" under "Approach 3: Greedy DFS (Three States)"
  Done: before you code, you wrote the node's state for all 9 pairs of child states.
- **Answer for every root** — For each node, add up its distances to all others. Starting again at each node costs `O(n^2)`. Two passes cost `O(n)`.
  Word: rerooting — moving the root to a neighbour, and repairing the answer instead of calculating it again
  - Pass 1, upwards: collect subtree sizes, and the answer for the first root
  - Pass 2, downwards: get each child's answer from its parent's answer
  Learn: [Introduction to Tree DP (AlgoMaster)](https://algomaster.io/learn/dsa/tree-graph-dp-introduction) — read "Rerooting: Computing An Answer At Every Node" and "The Two-Pass Structure"
  Done: for the chain 0-1-2 you can go from answer 3 at node 0 to 2 at node 1, and 3 at node 2.
### Pattern
```python
from functools import lru_cache

def longest_increasing_path(m):               # LeetCode 329
    R, C = len(m), len(m[0])
    @lru_cache(None)
    def longest(r, c):                        # longest path that starts here
        best = 1
        for nr, nc in ((r+1,c), (r-1,c), (r,c+1), (r,c-1)):
            if 0 <= nr < R and 0 <= nc < C and m[nr][nc] > m[r][c]:
                best = max(best, 1 + longest(nr, nc))
        return best
    return max(longest(r, c) for r in range(R) for c in range(C))
```
**The idea:** the recursion finds the right order by itself: larger numbers are finished first. For `[[1, 2], [4, 3]]`, the cells 4, 3, 2 and 1 get the lengths 1, 2, 3 and 4. On your computer, a path of about 1,000 cells can hit Python's recursion limit.
### Solve
- 329 — Hard. DFS with a memo. Optional: Kahn's method in layers. Which cells come first?
  Asks: how long is the longest path of growing numbers? No diagonal steps. `[[9, 9, 4], [6, 6, 8], [2, 1, 1]]` gives 4.
- 968 — Hard. Three states per node. Use your 9 pairs: when must a node take a camera?
  Asks: how few cameras watch the whole tree? `[0, 0, null, 0, 0]` gives 1.
### Prove
- Q: Why is the longest path easy in a DAG but very hard in a general graph?
  A: In a DAG, some order makes every node depend only on finished nodes. With cycles, you must remember every node you visited, so there are far too many states. That problem is NP-hard: nobody knows a fast method for it.
- Q: Explain the rerooting formula for sum of distances.
  A: Move the root from parent to child. All nodes in the child's subtree come one step nearer, and all others get one step further away. So `ans[child] = ans[parent] - size[child] + (n - size[child])`.
### Read
- [DP on Trees: Solving For All Roots (USACO Guide)](https://usaco.guide/gold/all-roots) — harder. Read "Solution": the same two passes find the farthest node from every node

## Day 80: Bitmask DP
Goal: Use the bits of one integer as a set inside a DP state.
Time: 95 minutes
### Learn
- **An integer as a set** — The number 5 is 101 in bits, so it can mean: items 0 and 2 are in the set (day 49). Now this number is your DP state.
  Word: mask — short for bitmask: the number that stores the set
  - Test item i: `mask >> i & 1`. Add it: `mask | (1 << i)`
  - All n items: `(1 << n) - 1`
  - Integers work as memo keys. The hint in a problem: n is at most 20
  Learn: [Introduction to Bitmask DP (AlgoMaster)](https://algomaster.io/learn/dsa/bitmask-dp-introduction) — read "Bit Manipulation Essentials" and "The Core Idea"
  Done: for mask 5 and n = 3, you can test item 1, add it, and see that 7 is the full set.
- **Order may not matter** — Split numbers into k groups with equal sums. Fill one group after the other, and remember only which numbers you used.
  - The mask already gives the sum of all used numbers
  - Divide it by the sum of one group: the remainder is in the open group
  - So leave it out of the state. Always look for values that follow from others
  Learn: [Introduction to Bitmask DP (AlgoMaster)](https://algomaster.io/learn/dsa/bitmask-dp-introduction) — read "Intuition" under "Example Walkthrough: Partition to K Equal Sum Subsets"
  Done: with group sum 5 and used numbers 4, 1 and 3, you can say how full the open group is: 8 % 5 = 3.
- **Travelling salesman** — Visit every city once, as cheaply as possible. The mask alone is not enough: the next step also depends on where you are.
  - State: `dp[mask][last]`, the cheapest way to visit this set and end at `last`
  - Cost: `O(2^n × n^2)` instead of trying all n! orders
  - For n = 15: about 7 million steps instead of 1.3 trillion orders
  Learn: [Introduction to Bitmask DP (AlgoMaster)](https://algomaster.io/learn/dsa/bitmask-dp-introduction) — read "Why dp[mask] Is Not Enough" and "Recurrence"
  Done: you can write the recurrence, and say why two tours through the same cities are different states.
### Pattern
```python
from collections import deque

def shortest_visit_all(graph):                # LeetCode 847
    n = len(graph)
    full = (1 << n) - 1
    queue = deque((i, 1 << i, 0) for i in range(n))    # start at every node
    seen = {(i, 1 << i) for i in range(n)}
    while queue:
        node, mask, steps = queue.popleft()
        if mask == full:
            return steps
        for nxt in graph[node]:
            state = (nxt, mask | 1 << nxt)    # nxt joins the set
            if state not in seen:
                seen.add(state)
                queue.append((*state, steps + 1))
```
**The idea:** this is the BFS of day 54 over pairs: where you are, and which nodes you have seen. You may visit a node again, and then the mask stays the same. So a table has no simple order to fill, but BFS needs none. For the chain 0-1-2, the path 0, 1, 2 takes 2 steps.
### Solve
- 847 — Hard. Why is the mask alone not enough as a state? And why does BFS find the shortest path here?
  Asks: how few steps visit every node, from any start? You may reuse nodes and edges. `[[1, 2, 3], [0], [0], [0]]` gives 4.
- 1986 — For each mask, store two numbers: the sessions used, and the time in the current session. Which pair is better?
  Asks: finish all tasks in as few work sessions as possible. Each task stays in one session. Tasks `[1, 2, 3]` and session time 3 give 2.
### Prove
- Q: How do you loop over all subsets of a mask?
  A: Start with `sub = mask`. While `sub` is not 0, use it, then set `sub = (sub - 1) & mask`. Handle the empty set separately. Over all masks that is about 3^n steps: each item is outside the mask, only in the mask, or also in the subset.
- Q: How do you estimate the memory of a bitmask DP?
  A: Multiply 2^n by the sizes of the other parts of the state. With n = 20 and a second index up to 20, that is about 21 million cells. This is too much for a Python dictionary, but fine for a compact array, such as one from NumPy.
### Read
- [Bitmask DP (USACO Guide)](https://usaco.guide/gold/dp-bitmasks) — read "Merging Subsets": the loop over all subsets, and why it takes 3^n steps

## Day 81: DP with binary search
Goal: Schedule weighted jobs in O(n log n).
Time: 95 minutes
### Learn
- **Greedy stops working** — To fit in as many jobs as possible, take the one that ends first (day 44). With different profits, this rule fails.
  - 1 to 2 and 3 to 4 pay 10 each, 1 to 5 pays 100
  - The rule takes the two short jobs and earns 20
  - So compare two choices for each job: take it, or skip it
  Learn: [Maximum Profit in Job Scheduling (AlgoMaster)](https://algomaster.io/learn/dsa/maximum-profit-in-job-scheduling) — read "Understanding the Problem"
  Done: you can draw this example from memory, and say why the best profit is 100.
- **Take or skip with a jump** — Sort the jobs by end. If you take a job, jump back to the jobs that end before it starts.
  - State: `dp[i]` is the best profit from the first i jobs
  - Skip: `dp[i-1]`. Take: the profit plus `dp[fits]`
  - `fits` is the number of jobs that end at or before this start
  - `bisect_right` on the end times finds it in `O(log n)`
  Learn: [Maximum Profit in Job Scheduling (AlgoMaster)](https://algomaster.io/learn/dsa/maximum-profit-in-job-scheduling) — read "Intuition" and "Algorithm" under "Approach 3: Bottom-Up DP + Binary Search (Optimal)"
  Done: you can fill `dp` for (start, end, profit) = (1, 3, 50), (2, 4, 10), (3, 5, 40), (3, 6, 70): 0, 50, 50, 90, 120.
- **Limit the number of picks** — You may attend at most k events, each with a value. As on day 77, the budget becomes part of the state.
  - State: `dp[i][j]`, the best value from the first i events with at most j picks
  - Taking an event goes from j - 1 to j
  - Search once per event, not once per j: `O(n log n + n × k)`
  Learn: [1751. Maximum Number of Events That Can Be Attended II (LeetCode Wiki)](https://leetcode.doocs.org/en/lc/1751/) — read "Solution 2: Dynamic Programming + Binary Search". Here touching events clash, so the code uses `bisect_left`
  Done: for (1, 2, 4), (3, 4, 3), (2, 3, 1) you can find the best value with one pick (4) and two picks (7).
### Pattern
```python
from bisect import bisect_right

def job_scheduling(start, end, profit):       # LeetCode 1235
    jobs = sorted(zip(end, start, profit))    # sorted by end
    ends = [e for e, _, _ in jobs]
    dp = [0] * (len(jobs) + 1)                # dp[i]: best from the first i jobs
    for i, (e, s, p) in enumerate(jobs):
        fits = bisect_right(ends, s, 0, i)    # how many jobs end at or before s
        dp[i + 1] = max(dp[i], dp[fits] + p)  # skip it, or take it
    return dp[-1]
```
**The idea:** the jobs that fit before this one are always the first few in the sorted list. So one number, `fits`, describes them all, and `dp[fits]` is their best profit. For the job from 3 to 6, only the first job fits, which gives 70 + 50 = 120.
### Solve
- 1235 — Hard. Say the state sentence first. Which jobs are still possible if you take this one?
  Asks: choose jobs that do not overlap. What is the best total profit? Jobs (1, 3, 50), (2, 4, 10), (3, 5, 40) and (3, 6, 70) give 120.
- 2008 — A ride is a job. What is its profit? Then use today's pattern again.
  Asks: a ride earns the distance plus a tip, and you drive one at a time. Rides `[2, 5, 4]` and `[1, 5, 1]` give 7.
### Prove
- Q: Why sort by end time and not by start?
  A: The jobs that end early enough are then the first ones in the list, so one cell, `dp[fits]`, covers them all. Sorting by start works too. Then `dp[i]` means "from job i onward", and you search for the next possible start.
- Q: `bisect_left` or `bisect_right` here?
  A: `bisect_right`. A job may start exactly when another one ends, so ends equal to this start must count. `bisect_right` includes them. If touching jobs were forbidden, you would use `bisect_left`.
### Read
- [bisect module (Python docs)](https://docs.python.org/3/library/bisect.html) — read the entries for `bisect_left` and `bisect_right`: what each does with equal values, and what `lo` and `hi` mean

## Day 82: Greedy with proof
Goal: Justify a greedy choice instead of guessing.
Time: 80 minutes
### Learn
- **Two proof styles** — A greedy solution needs a reason. Two short arguments cover most interview problems.
  - Exchange: swap a choice of any best answer for the greedy one. Nothing gets worse
  - Staying ahead: after every step, greedy is at least as good as any other plan
  - Say one of them in two sentences for every greedy solution
  Learn: [Introduction to Greedy Algorithms (AlgoMaster)](https://algomaster.io/learn/dsa/greedy-introduction) — read "Proving Greedy Correctness: The Exchange Argument"
  Done: you can name the style of two old proofs: intervals on day 44 (exchange), and filling the parts on day 24 (staying ahead).
- **Reach as a window** — `nums[i]` is the longest jump from cell i. How few jumps reach the end? Look at ranges.
  - At most j jumps reach one range of cells, starting at 0
  - At the end of the range, count a jump
  - The new end is the furthest cell seen so far
  - This is BFS by levels (day 35), without a queue
  Learn: [Jump Game II (AlgoMaster)](https://algomaster.io/learn/dsa/jump-game-ii) — read "Intuition" and "Algorithm" under "Approach 2: BFS / Greedy"
  Done: you can mark the ranges for `[2, 3, 1, 1, 4]`. They end at 0, 2 and 4, so the answer is 2.
- **Reset the start** — You drive in a circle of gas stations. If the tank is empty before you reach the next station, where do you start again?
  - You fail after station i: no station from the start to i works
  - So restart at i + 1, with an empty tank
  - Total gas covers total cost: an answer exists. Otherwise: -1
  Learn: [Gas Station (AlgoMaster)](https://algomaster.io/learn/dsa/gas-station) — read "Intuition" under "Approach 2: Greedy (Single Pass)", with the part "Correctness"
  Done: for gas `[2, 1, 3]` and cost `[1, 3, 2]`, you fail after station 1, and station 2 is the answer.
### Pattern
```python
def min_jumps(nums):                          # LeetCode 45
    jumps = level_end = furthest = 0
    for i in range(len(nums) - 1):            # never jump FROM the last cell
        furthest = max(furthest, i + nums[i])
        if i == level_end:                    # end of this range
            jumps += 1
            level_end = furthest
    return jumps
```
**The idea:** you count a jump only when you must, and then you take the furthest end. For `[2, 3, 1, 1, 4]`, you count at cells 0 and 2. The code needs an end that can be reached, which LeetCode 45 promises.
### Solve
- 55 — Track the furthest reach. When are you stuck? Then solve it again from the back: move the goal to the left.
  Asks: each number is the longest jump from that cell. Can you reach the last cell? `[3, 2, 1, 0, 4]` gives False.
- 134 — One loop, two sums: the total, and the tank since the last restart. Say the proof of the reset aloud.
  Asks: at which station must you start to drive the full circle, or -1? Gas `[1, 2, 3, 4, 5]` and cost `[3, 4, 5, 1, 2]` give 3.
### Prove
- Q: Prove the reset step in gas station.
  A: You reached every station in between with 0 or more gas in the tank. If you start there instead, you start with exactly 0, so never with more. Then you also run out at station i or earlier. So you can skip all of these stations.
- Q: How do you check quickly whether a greedy idea is wrong?
  A: Write a brute force, and compare both on thousands of small random inputs. The first difference is a counterexample: an input that proves the idea wrong. In an interview, try inputs with 3 or 4 items by hand.
### Read
- [Algorithms by Jeff Erickson: Greedy Algorithms (free chapter, PDF)](https://jeffe.cs.illinois.edu/teaching/algorithms/book/04-greedy.pdf) — read only the short part called General Pattern, after the scheduling classes: the exchange proof in three steps

## Day 83: Greedy on strings and ranges
Goal: Keep a range of possibilities instead of trying them all.
Time: 80 minutes
### Learn
- **Last position decides** — Cut a text into as many pieces as possible, so that each letter appears in only one piece. Where may you cut?
  - First pass: store the last position of every letter
  - A piece must reach the last position of each letter in it
  - Scan, and move the end when a letter needs it. Cut at the end
  - This is merging intervals (day 44): one interval per letter
  Learn: [Partition Labels (AlgoMaster)](https://algomaster.io/learn/dsa/partition-labels) — read "Intuition" and "Algorithm" under "Approach 2: Greedy with Last Occurrence Map (Optimal)"
  Done: you can cut "abacdc" by hand into "aba" and "cdc".
- **A range of open counts** — A `*` may be "(", ")" or nothing. Can the brackets match? Do not try every choice: track how many brackets can be open.
  - Keep the lowest and the highest possible count
  - Highest below 0: too many ")", so the answer is False
  - Lowest below 0: set it to 0
  - Valid at the end if the lowest is 0. This replaces `3^n` choices
  Learn: [Valid Parenthesis String (AlgoMaster)](https://algomaster.io/learn/dsa/valid-parenthesis-string) — read "Intuition" and "Algorithm" under "Approach 3: Greedy (Min-Max Range)"
  Done: you can follow "(*)" by hand. The pairs (low, high) are (1, 1), (0, 2) and (0, 1).
- **Start with the forced move** — Split cards into groups of k numbers in a row, such as 3, 4, 5. Which card do you place first?
  - The smallest card left must start a group. You have no choice
  - Then take the next k - 1 numbers. One is missing: False
  - In other greedy problems, also ask: which move is forced?
  Learn: [Hand of Straights, explained (NeetCode)](https://neetcode.io/solutions/hand-of-straights) — read "Intuition" and "Algorithm" under "1. Sorting"
  Done: you can show that `[1, 2, 2, 3, 3, 4]` splits into groups of 3, and `[1, 2, 3, 3, 4, 6]` does not.
### Pattern
```python
def check_valid_string(s):                    # LeetCode 678
    low = high = 0                            # range of possible open brackets
    for ch in s:
        low += 1 if ch == "(" else -1         # "*" counts as ")"
        high += 1 if ch != ")" else -1        # "*" counts as "("
        if high < 0:
            return False                      # too many ")" whatever we choose
        low = max(low, 0)                     # a count below 0 is not allowed
    return low == 0
```
**The idea:** two numbers stand for all choices together. For "(*))", the pairs are (1, 1), (0, 2), (0, 1) and (0, 0), so the answer is True. Here the `*` must be "(".
### Solve
- 763 — One pass stores the last positions. In a second pass, when are you allowed to cut?
  Asks: cut the text into as many pieces as possible, each letter in one piece only. Give the lengths. "abacdc" gives `[3, 3]`.
- 846 — Use a `Counter` and the sorted cards. Which simple check on the length comes first?
  Asks: can you split the cards into groups of k numbers in a row? `[1, 2, 3, 6, 2, 3, 4, 7, 8]` and k = 3 give True.
### Prove
- Q: Why is every value between low and high reachable?
  A: At the start, only 0 is possible. A bracket moves all counts by 1 together. A `*` allows one less, the same, or one more for each count, so no gap can open. Removing the counts below 0 leaves no gap either.
- Q: Why must the smallest remaining card start a group?
  A: Every card must be in some group. In the middle or at the end, it would need a smaller card before it. No smaller card is left, so it can only be the first one.
### Read
- [Introduction to Greedy Algorithms (AlgoMaster)](https://algomaster.io/learn/dsa/greedy-introduction) — read "Common Mistakes and Pitfalls" and "How to Identify Greedy Problems in Interviews": signs for and against greedy

## Day 84: Hard greedy
Goal: Combine two passes or a heap with a greedy rule.
Time: 110 minutes
### Learn
- **Two directions** — Children stand in a row, each with a rating. A child with a higher rating than a neighbour must get more candies than that neighbour.
  - One pass from the left handles the left neighbour
  - One pass from the right handles the right neighbour
  - Take the larger number for each child. One pass alone breaks a rule
  Learn: [Candy (AlgoMaster)](https://algomaster.io/learn/dsa/candy) — read "Intuition" and "Algorithm" under "Approach 2: Two-Pass Greedy"
  Done: for `[1, 3, 2, 1]`, you can write both passes: 1, 2, 1, 1 and 1, 3, 2, 1. The total is 7.
- **Covered range** — With 1 and 2 you can build the sums 1 to 3. Which number do you add to get further?
  Word: miss — the smallest sum you cannot build yet. At the start it is 1
  - Next number at most `miss`: use it, and `miss` grows by it
  - Otherwise add `miss` itself, which doubles it
  - A larger number leaves the gap. A smaller one gains less
  Learn: [330. Patching Array (LeetCode Wiki)](https://leetcode.doocs.org/en/lc/330/) — read "Solution 1: Greedy". It writes x for `miss`
  Done: for `[1, 3]` and sums up to 6, `miss` goes 1, 2, 4, 7, and you add only 2.
- **Greedy with regret** — Each course has a length and a deadline. How many can you finish? Take every course, and drop one if you are late.
  Word: deadline — the last day on which it may end
  - Sort by deadline
  - Late after a course? Drop the longest one taken so far
  - A max-heap finds it in `O(log n)`, so changing your mind is cheap
  Learn: [630. Course Schedule III (LeetCode Wiki)](https://leetcode.doocs.org/en/lc/630/) — read "Solution 1: Greedy + Priority Queue (Max-Heap)"
  Done: you can follow (5, 5), (4, 6), (2, 6) by hand: drop the 5, and finish 2 courses.
### Pattern
```python
import heapq

def max_courses(courses):                     # LeetCode 630: (length, deadline)
    taken, time = [], 0                       # max-heap: lengths with a minus
    for length, deadline in sorted(courses, key=lambda c: c[1]):
        time += length
        heapq.heappush(taken, -length)
        if time > deadline:
            time += heapq.heappop(taken)      # drop the longest (value is negative)
    return len(taken)
```
**The idea:** the number of courses never goes down, and the time used stays as small as possible. In the example, the time is 5, then 9. That is too late, so drop the 5 and go back to 4. Then it is 6, which fits.
### Solve
- 135 — Hard. Start with 1 candy each. In the second pass, when must you keep the number from the first? `O(1)` space is optional.
  Asks: how few candies do you need, if each child gets at least one? Ratings `[1, 0, 2]` give 5.
- 330 — Hard. Loop while `miss` is at most n. Explain aloud why adding `miss` is the best choice.
  Asks: how few numbers must you add to a sorted list, so that you can build every sum from 1 to n? `[1, 5, 10]` and n = 20 give 2.
### Prove
- Q: Why does dropping the longest course keep the answer optimal?
  A: Optimal means: as good as possible. You cannot keep all these courses, so one must go. Dropping the longest keeps the same number as dropping any other, and uses the least time. So every later course fits at least as easily.
- Q: Why sort courses by deadline?
  A: Take a plan that works, with two neighbouring courses in the wrong deadline order. Swap them: both still finish in time. This is an exchange (day 82). So some best plan is in deadline order, and you only need to look at that order.
### Read
- [heapq module (Python docs)](https://docs.python.org/3/library/heapq.html) — read the entries for max-heaps, such as `heappush_max`. They are new in Python 3.14. In older versions, keep the minus sign

## Day 85: Pattern-matching DP
Goal: Solve regular expression matching with a clean state.
Time: 110 minutes
### Learn
- **Look at the pair** — The pattern `a*b` matches "b", "ab" and "aab": the star repeats the letter before it, 0 or more times.
  Word: regular expression (regex) — a search pattern for text. In it, `.` stands for any one letter
  - Read `x*` as one unit
  - Use it zero times: skip two signs of the pattern
  - Or match one letter, and stay at the unit
  - First check if the NEXT sign is a star
  Learn: [Regular Expression Matching (AlgoMaster)](https://algomaster.io/learn/dsa/regular-expression-matching) — read "Intuition" and "Algorithm" under "Approach 1: Recursive Brute Force"
  Done: you can match "aab" with `c*a*b`, and name each choice.
- **Two kinds of star** — In wildcard matching, as in `*.txt`, the star stands for any text by itself. In regex, it needs the letter before it.
  - Here `dp[i][j]` covers i letters of text and j signs of pattern
  - Wildcard star: `dp[i][j-1]` (empty) or `dp[i-1][j]` (one more letter)
  - Regex star: `dp[i][j-2]`, or `dp[i-1][j]` if the letter before the star fits
  Learn: [Wildcard Matching (AlgoMaster)](https://algomaster.io/learn/dsa/wildcard-matching) — read "Intuition" under "Approach 2: Bottom-Up Dynamic Programming"
  Done: you know which of "", "aa" and "ab" match `a*`. Regex: the first two. Wildcard: the last two.
- **All solutions** — Word Break (day 68) asked if a text can be split into words. Now return every sentence.
  - State: index i. Answer: the list of all sentences from i to the end
  - Put each fitting first word before every sentence of the rest
  - The output itself can be exponential, so no method is always fast. Say so
  Learn: [Word Break II (AlgoMaster)](https://algomaster.io/learn/dsa/word-break-ii) — read "Intuition" and "Algorithm" under "Approach 3: Memoized DFS (Optimal)"
  Done: you can list all 5 sentences for "aaaa" with the words "a" and "aa".
### Pattern
```python
from functools import lru_cache

def is_match(s, p):                           # LeetCode 10
    @lru_cache(None)
    def match(i, j):                          # does s from i match p from j?
        if j == len(p):
            return i == len(s)
        first = i < len(s) and p[j] in (s[i], ".")
        if j + 1 < len(p) and p[j + 1] == "*":
            return match(i, j + 2) or (first and match(i + 1, j))
        return first and match(i + 1, j + 1)
    return match(0, 0)
```
**The idea:** the state is two positions, one in the text and one in the pattern. With a star you have two choices, and without one only one. When the pattern is used up, the text must be used up too.
### Solve
- 10 — Hard. Write the memo version yourself. Then explain the table aloud: what is the empty text's row? Coding the table is optional.
  Asks: does the pattern match the whole text? "aab" and `c*a*b` give True, "aa" and `a` give False.
- 140 — Hard. Memoise from index to a list of sentences. What must the list hold at the end of the text?
  Asks: put in spaces, so that every part is a word of the list. Return all sentences. "catsand" with "cat", "cats", "sand", "and" gives 2.
### Prove
- Q: What is the complexity of regex matching with and without memoisation?
  A: With a memo it is `O(m × n)`: one state per pair of positions, with constant work. Without it, a pattern with many stars, such as `a*a*a*a*b`, takes exponential time as the stars grow in number. Slow patterns have stopped real websites. This is called ReDoS: regular expression denial of service.
- Q: How do real regex engines avoid exponential time?
  A: Engines such as Google's RE2 follow all possible pattern positions at once. They read the text only once, so the time is linear in its length. Python's `re` tries one way after the other (backtracking), and some patterns make it extremely slow.
### Read
- [Regular Expression Matching Can Be Simple And Fast (Russ Cox)](https://swtch.com/~rsc/regexp/regexp1.html) — read "Regular Expression Search Algorithms": one way after the other, or all at once. It says NFA for a state machine that can be in several states

## Day 86: Review and mock interview 5
Goal: Derive an unseen DP from nothing in 30 minutes.
Time: 90 minutes
### Learn
- **DP families on one page** — Minutes 0 to 25: write one page from memory, with one line per family. No notes.
  - Columns: state, rule (recurrence), order of filling, one problem number
  - Rows: linear, knapsack, LIS, grid, two strings
  - More rows: interval, tree, state machine, bitmask
  - Mark each family where you hesitate. Redo one problem from each this week
  Learn: [Introduction to Dynamic Programming (AlgoMaster)](https://algomaster.io/learn/dsa/dp-introduction) — after 20 minutes, compare with the table in "The DP Variants of Dynamic Programming". Interval DP has no row there: use day 78
  Done: nine rows are complete, and the weak ones are in your error log.
- **What to say in a DP round** — Minutes 25 to 35: learn this plan for a 20-minute mock. Say it aloud once with 198.
  - First 5 minutes: small example, brute-force recursion, a call that repeats
  - Next 4: state in one sentence, rule, base cases, cost
  - Next 7: code. Last 4: test
  - 1 point each: repeated call, state, rule with base cases, cost, correct code
  Learn: [Introduction to Dynamic Programming (AlgoMaster)](https://algomaster.io/learn/dsa/dp-introduction) — read "The Recipe: Brute Force To DP"
  Done: in minutes 80 to 90, you scored your recording of 152. Pass: 4 or 5. Otherwise repeat it in a week.
### Solve
- redo 322 — Minutes 35 to 45. Empty file, no notes. Say the state sentence first. Which value means "impossible"? Pass: correct at the first submit.
  Asks: how few coins make the amount, or -1? Coins `[1, 2, 5]` and amount 11 give 3.
- redo 1143 — Minutes 45 to 60. Same rules. Fill the table, then also read one answer back. Pass: both parts work.
  Asks: how long is the longest common subsequence of two texts? "abcde" and "ace" give 3.
- 152 — Minutes 60 to 80: the mock, aloud and recorded. Day 68 had the idea, but derive it. What must you carry besides the maximum?
  Asks: what is the largest product of a subarray? `[2, 3, -2, 4]` gives 6.
### Prove
- Q: You have the recursion but the state seems too large. What now?
  A: Drop values that follow from others, and cap values that stop mattering. Or swap a state value with the answer: store the smallest weight for each total value, not the best value for each weight. Or check if sorting removes a choice.
- Q: How do you debug a wrong DP quickly?
  A: Take a very small input, print the table, and compare each cell with a brute-force recursion. The first cell that differs shows where to look: the base case, the rule, or the order of filling.
### Read
- [Maximum Product Subarray, explained (NeetCode)](https://neetcode.io/solutions/maximum-product-subarray) — only after your own try: read "Common Pitfalls"
- [Dynamic programming cheatsheet (Tech Interview Handbook)](https://www.techinterviewhandbook.org/algorithms/dynamic-programming/) — use "Essential questions" and "Recommended practice questions" to pick more problems

