# Phase: Advanced Tools
Outcome: You can handle bits, number theory, range queries, string matching and data-structure design.

## Day 87: Bit manipulation
Goal: Use XOR and masks with understanding, also in Python.
Time: 120 minutes
### Learn
- **XOR facts** — `a ^ a = 0`, `a ^ 0 = a`, and the order does not matter. So XOR of everything leaves the value that appears an odd number of times. The missing number uses the same idea with the indices.
- **Lowest set bit** — `x & (x - 1)` clears it, and `x & -x` isolates it. The first counts the ones in a number; the second drives the Fenwick tree on day 90. Work out both with 12 = 1100 on paper.
- **Python has no fixed width** — Integers never overflow and negatives act as if they had endless leading ones. To imitate 32 bits, mask with `0xFFFFFFFF`, and convert back if the sign bit is set. Without the mask, addition by XOR and carry never ends for negatives.
### Pattern
```python
def add_without_plus(a, b):
    MASK, SIGN = 0xFFFFFFFF, 0x80000000
    while b & MASK:
        a, b = a ^ b, (a & b) << 1            # sum without carry, then the carry
    a &= MASK
    return a if a < SIGN else a - (1 << 32)
```
### Solve
- 136 — One line, but explain why it works.
- 338 — `bits[i] = bits[i >> 1] + (i & 1)`. It is a DP.
- 371 — Take care of negatives in Python.
- 191 — `n & (n - 1)` clears the lowest set bit. How many times does the loop run?
- 268 — XOR all values with all indexes. Then solve it with the sum formula and compare.
### Prove
- Q: How do you find TWO numbers that appear once while all others appear twice?
  A: XOR everything to get a ^ b. Pick any set bit of it, where a and b differ. Split all numbers by that bit and XOR each group on its own; each gives one answer.
- Q: How do you check whether a number is a power of two?
  A: `n > 0 and n & (n - 1) == 0`. A power of two has exactly one set bit, and clearing it leaves zero. The check n > 0 excludes zero.
### Read
- [cp-algorithms: Bit manipulation](https://cp-algorithms.com/algebra/bit-manipulation.html)

## Day 88: More bits
Goal: Work with each bit position separately.
Time: 95 minutes
### Learn
- **Count per position** — When others appear three times, add up each bit position modulo 3; what remains is the answer. This generalises to any repeat count. In Python fix the sign for bit 31.
- **Range AND** — The AND of all numbers from left to right is their common binary prefix, because each lower bit is 0 somewhere in the range. Shift both until they are equal, then shift back.
- **Reversing with a cache** — Build the reversed number bit by bit. If it is called very often, reverse one byte at a time using a table of 256 results. Interviewers ask for this follow-up.
### Pattern
```python
def single_number_thrice(nums):
    result = 0
    for bit in range(32):
        ones = sum(x >> bit & 1 for x in nums)
        if ones % 3:
            result |= 1 << bit
    return result if result < 1 << 31 else result - (1 << 32)
```
### Solve
- 190 — Loop, then the byte table idea.
- 137 — Count per position.
- 201 — Common prefix.
- 260 — Two unique numbers, using yesterday's question.
### Prove
- Q: Why is each lower bit 0 in a range AND once the numbers differ above it?
  A: If a higher bit changes between left and right, the range passes a number of the form ...1000, where all lower bits are 0. AND with that number clears them.
- Q: How do bitsets speed up algorithms?
  A: One operation works on 64 items at a time. Reachability, subset sums and set intersections become up to 64 times faster. Python's big integers can be used as bitsets directly.
### Read
- [cp-algorithms: Bit manipulation](https://cp-algorithms.com/algebra/bit-manipulation.html)

## Day 89: Maths for interviews
Goal: Handle primes, powers and digits without slow loops.
Time: 100 minutes
### Learn
- **Sieve** — To mark primes up to n, cross out multiples of p starting at p × p, for p up to √n. Cost is O(n log log n). Smaller multiples were crossed out already by smaller primes. Use slices of a `bytearray` in Python for speed.
- **GCD and modular powers** — `gcd(a, b) = gcd(b, a % b)`, O(log). `pow(a, b, m)` uses fast powers. Under a prime modulus, dividing means multiplying by `pow(x, m - 2, m)`. Needed when a problem says "modulo 10^9 + 7".
- **Digits as positions** — In multiplying strings, digit i times digit j lands at positions i+j and i+j+1. Collect first, then carry. This is how large numbers are multiplied by hand.
### Pattern
```python
def primes_below(n):
    if n < 3:
        return []
    is_prime = bytearray([1]) * n
    is_prime[0] = is_prime[1] = 0
    for p in range(2, int(n ** 0.5) + 1):
        if is_prime[p]:
            is_prime[p*p::p] = bytes(len(range(p * p, n, p)))
    return [i for i in range(n) if is_prime[i]]
```
### Solve
- 202 — Cycle detection from day 28.
- 204 — Write the sieve and test n = 5,000,000.
- 43 — No int conversion of the whole strings.
### Prove
- Q: How do you pick k random items from a stream of unknown length?
  A: Reservoir sampling. Keep the first k. For item number i, keep it with probability k/i, replacing a random kept one. At the end each item has an equal chance of k/n.
- Q: Why is the answer often asked modulo 10^9 + 7?
  A: It keeps numbers small enough for 64-bit products, and because it is prime every non-zero value has an inverse, so division is possible through modular powers.
### Read
- [cp-algorithms: Sieve of Eratosthenes](https://cp-algorithms.com/algebra/sieve-of-eratosthenes.html)
- [cp-algorithms: Modular inverse](https://cp-algorithms.com/algebra/module-inverse.html)

## Day 90: Fenwick and segment trees
Goal: Handle updates and range queries in O(log n).
Time: 125 minutes
### Learn
- **Fenwick tree** — Position i stores the sum of the last `i & -i` elements. Update moves up by adding `i & -i`; query moves down by subtracting it. Ten lines, indices from 1. It handles sums and counts, but not general minimums.
- **Segment tree** — Each node stores the answer for a range, built from two halves. It works for any operation that combines, such as sum, min or gcd. Lazy propagation allows range updates. More code, more power.
- **Counting smaller values** — Go from right to left, ask how many smaller values were seen, then add this one. Values may be large, so replace them by their rank first (coordinate compression). Merge sort is the other solution.
### Pattern
```python
class Fenwick:
    def __init__(self, n):
        self.tree = [0] * (n + 1)
    def add(self, i, delta):                  # i starts at 0
        i += 1
        while i < len(self.tree):
            self.tree[i] += delta
            i += i & -i
    def prefix(self, i):                      # sum of the first i items
        total = 0
        while i > 0:
            total += self.tree[i]
            i -= i & -i
        return total

def count_smaller(nums):
    rank = {v: i for i, v in enumerate(sorted(set(nums)))}
    tree, out = Fenwick(len(rank)), []
    for x in reversed(nums):
        out.append(tree.prefix(rank[x]))
        tree.add(rank[x], 1)
    return out[::-1]
```
### Solve
- 307 — Fenwick, then a segment tree.
- 315 — Hard. Fenwick with ranks. Keep merge sort for 493.
- 493 — Hard. Merge sort: count the pairs before merging, with a different comparison.
### Prove
- Q: Prefix array, Fenwick tree or segment tree: how do you choose?
  A: No updates: prefix array, O(1) per query. Point updates with sums: Fenwick, short and fast. Minimum, maximum, range updates or custom merges: segment tree.
- Q: Why can't a plain Fenwick tree answer range minimum queries?
  A: A range sum is one prefix minus another. Minimum has no inverse, so you cannot remove the front part. It works only for prefixes, or when values only decrease.
### Read
- [cp-algorithms: Fenwick tree](https://cp-algorithms.com/data_structures/fenwick.html)
- [cp-algorithms: Segment tree](https://cp-algorithms.com/data_structures/segment_tree.html)

## Day 91: String matching
Goal: Find a pattern in linear time and explain KMP.
Time: 115 minutes
### Learn
- **The prefix function** — `pi[i]` = length of the longest proper prefix that is also a suffix of `p[:i+1]`. On a mismatch, fall back to `pi[k-1]` rather than starting over. The text pointer never moves back, so it is O(n + m).
- **Rolling hash** — Treat a window as a number in some base modulo a large prime. Sliding means subtract the first, multiply, add the new one: O(1). Equal hashes may be a coincidence, so compare the text. Good for many patterns of one length.
- **Hidden uses** — A string repeats when `n % (n - pi[-1]) == 0` and `pi[-1] > 0`. The shortest palindrome uses the prefix function of `s + "#" + reversed(s)`. Know these two tricks.
### Pattern
```python
def find(text, pattern):
    pi, k = [0] * len(pattern), 0
    for i in range(1, len(pattern)):
        while k and pattern[i] != pattern[k]:
            k = pi[k - 1]
        k += pattern[i] == pattern[k]
        pi[i] = k
    k = 0
    for i, ch in enumerate(text):
        while k and ch != pattern[k]:
            k = pi[k - 1]
        k += ch == pattern[k]
        if k == len(pattern):
            return i - k + 1
    return -1
```
### Solve
- 28 — KMP from memory, then a rolling hash.
- 459 — Use the prefix function.
- 187 — Set of windows, then a rolling hash with 2 bits per letter.
- 214 — Hard. The prefix function on a combined string.
### Prove
- Q: Why does KMP never move backwards in the text?
  A: The prefix function already knows which part of the pattern matches the text just read. On a mismatch, only the pattern position changes, so each text character is read once.
- Q: When is a rolling hash preferable to KMP?
  A: When you search for many patterns of the same length, compare substrings of one text often, or look for repeated substrings with binary search on the length. The price is possible collisions.
### Read
- [cp-algorithms: Prefix function and KMP](https://cp-algorithms.com/string/prefix-function.html)
- [cp-algorithms: String hashing](https://cp-algorithms.com/string/string-hashing.html)

## Day 92: Designing data structures
Goal: Combine simple structures to meet strict time limits.
Time: 120 minutes
### Learn
- **List plus map** — A list gives random access and a map gives positions. To delete in O(1), swap the item with the last one, update the map, then pop. The order of these steps matters when the item is already last.
- **LFU cache** — Keep a map from key to (value, count) and a map from count to an OrderedDict of keys, plus `min_count`. When a new key arrives, min_count becomes 1. When the last key at min_count moves up, raise it by one.
- **Heap plus clock** — For Twitter, take the latest tweet of each followed user and merge with a heap, as on day 42. Compare with preparing each feed at write time. This is the news feed question from System Design.
### Pattern
```python
import random

class RandomizedSet:
    def __init__(self):
        self.items, self.pos = [], {}
    def insert(self, x):
        if x in self.pos: return False
        self.pos[x] = len(self.items)
        self.items.append(x)
        return True
    def remove(self, x):
        if x not in self.pos: return False
        i, last = self.pos[x], self.items[-1]
        self.items[i], self.pos[last] = last, i   # move the last into the gap
        self.items.pop()
        del self.pos[x]                           # delete AFTER updating last
        return True
    def getRandom(self):
        return random.choice(self.items)
```
### Solve
- 380 — Test removing the only item.
- 355 — Merge with a heap.
- 460 — Hard. LFU with every operation O(1).
### Prove
- Q: How would RandomizedSet change if duplicates were allowed?
  A: Map each value to a SET of its positions. On removal, take any position, move the last item there and update both sets. All operations stay O(1) on average.
- Q: How do you approach a design-class question?
  A: List the operations with their required cost, find which structure gives each, see what they must share, then define how to keep them in step. Write the invariants down before the methods.
### Read
- [LFU cache paper](https://arxiv.org/abs/2110.11602) — an O(1) algorithm, short and readable

## Day 93: Randomness and ordered data
Goal: Pick by weight and keep data sorted while it changes.
Time: 110 minutes
### Learn
- **Weighted choice** — Build prefix sums, take a random number up to the total, and binary search. Setup O(n), pick O(log n). Check with 100,000 picks that the shares match the weights.
- **Sorted containers** — Python has no built-in balanced tree. `bisect.insort` takes O(n) for shifting but is fast up to around 10^5. LeetCode has `sortedcontainers.SortedList`; explain how you would replace it if it were not allowed.
- **Heaps with old entries** — In stock price, a correction makes a heap entry wrong. Keep the true price in a map and drop wrong entries at the top when reading. This lazy method also appeared in Dijkstra.
### Pattern
```python
import random
from bisect import bisect_left
from itertools import accumulate

class WeightedPicker:
    def __init__(self, weights):
        self.prefix = list(accumulate(weights))
    def pick(self):
        target = random.randint(1, self.prefix[-1])
        return bisect_left(self.prefix, target)
```
### Solve
- 528 — Get the boundaries exactly right.
- 729 — Check only the two neighbours in sorted order.
- 2034 — Two heaps with lazy deletion.
### Prove
- Q: Why `bisect_left` with a random number from 1 to total?
  A: Index i must win for exactly w[i] values: those from prefix[i−1]+1 to prefix[i]. `bisect_left` returns the first prefix ≥ target, which matches this range exactly.
- Q: How do you shuffle a list fairly?
  A: Fisher-Yates: for i from the end, swap with a random j in 0..i, including i. This gives all n! orders equal chance. Swapping with any random index each time is biased.
### Read
- [random module](https://docs.python.org/3/library/random.html)

# Phase: Interview Conversion
Outcome: You solve two unseen problems in 45 minutes, calmly and out loud.

## Day 94: Meta-style round
Goal: Solve two medium problems in 35 minutes with clean code.
Time: 120 minutes
### Learn
- **The style** — Commonly reported format: two problems in one session, often without running the code. Speed and correctness on known patterns count. Plan about 15 minutes each and test by hand. Always check the current format with your recruiter.
- **Checking without running** — Walk through one normal and one edge example line by line and write the variable values down. Practise in a plain text editor, not in an IDE, starting today.
### Solve
- 1249 — 15 minutes. A stack of positions.
- 680 — 10 minutes. What changes after the first mismatch?
- 636 — 20 minutes. Exclusive time with a stack of running functions.
- 1762 — Premium: scan from the right and keep the tallest. Skip it if you have no access.
### Prove
- Q: The interviewer says "let's move on" though you have not finished. What do you do?
  A: Say in two sentences what is left and how you would do it, then move on at once. The second problem carries equal weight, and arguing costs time.
- Q: How do you test code without running it?
  A: Pick a small input that touches each branch. Track the variables in a small table beside the code, line by line, without skipping. Then check empty, single and boundary inputs.
### Read
- [Tech Interview Handbook: coding interview preparation](https://www.techinterviewhandbook.org/coding-interview-prep/)

## Day 95: Google-style round
Goal: Handle one open problem that grows through follow-ups.
Time: 125 minutes
### Learn
- **The style** — Often one less familiar problem followed by harder versions. Reasoning, choice of data structure and complexity matter more than knowing the exact problem. Ask questions early. Formats change, so confirm with your recruiter.
- **Prepare for follow-ups** — For any solution ask yourself: what if data streams in, does not fit in memory, is updated, or has a hundred times more queries? Answer these four for three problems you have solved.
### Solve
- 2402 — Hard, 35 minutes. Two heaps: free rooms and busy rooms.
- 1146 — 25 minutes. Store only the changes, then binary search.
- 1423 — 15 minutes. What do the cards you leave behind look like?
### Prove
- Q: Snapshot array: why not copy the full array for each snapshot?
  A: It costs O(n) time and memory per snapshot even with one change. Storing (snapshot id, value) per index costs memory only for actual changes, and a read is a binary search.
- Q: How do you show strength when you do not know the answer?
  A: Solve a smaller version, say what makes the full one harder, compare at least two ideas with their costs, and use hints straight away. Visible reasoning counts.
### Read
- [Google Careers: interview tips](https://www.google.com/about/careers/applications/interview-tips/)

## Day 96: Amazon-style round
Goal: Solve practical problems and tie them to real systems.
Time: 120 minutes
### Learn
- **The style** — Coding problems often come with a product story, and part of the interview is questions about their Leadership Principles. First find the core of the story: is it top k, a graph, or intervals? Restate it in one sentence.
- **Code that others can maintain** — Expect questions on names, small functions, invalid input and tests. After solving, spend three minutes improving names and pulling out a helper, and say why.
### Solve
- 1268 — Sort + bisect, then a trie. Discuss both for a real shop.
- 909 — BFS. The numbering of the board is the actual trap.
- 1492 — 10 minutes, then improve to O(√n).
- 2055 — 20 minutes. Prefix sums with the nearest candle on each side.
### Prove
- Q: Search suggestions for millions of products: what changes?
  A: Precompute the top results per prefix and store them in the trie or a cache, update them in batches by popularity, and split by prefix. This is the typeahead case in System Design.
- Q: How do you handle an unclear problem story?
  A: Repeat it in your own words with an example input and output, and state each assumption: sizes, duplicates, ordering. Get agreement before you code.
### Read
- [Amazon Leadership Principles](https://www.amazon.jobs/content/en/our-workplace/leadership-principles)

## Day 97: Full mock coding interview 1
Goal: Complete a realistic session and score it honestly.
Time: 120 minutes
### Learn
- **Setup** — 45 minutes, camera or phone recording, plain editor, no pauses. Ask a friend to play the interviewer, or an AI assistant told to give only hints and then grade you. Speak all the time.
- **Score yourself** — From 1 to 4 on four points: understanding the problem, algorithm and complexity, code quality, testing and communication. Write one concrete change for tomorrow. A score of 3 or more everywhere is the target.
### Solve
- 2013 — 25 minutes. Count points; which diagonal corner is enough?
- 1405 — 20 minutes. Greedy with a heap.
- redo 673 — The counting version from day 71, 20 minutes.
### Prove
- Q: How should you use hints from the interviewer?
  A: Take them as directions. Repeat the hint in your own words, say what it changes in your plan, and act on it. Ignoring one hurts more than having needed it.
- Q: Your solution has a bug with three minutes left. What is the best action?
  A: Say which input fails and why, fix it if it is one line, and otherwise describe the exact repair. Showing that you found and understood it earns much of the credit.
### Read
- [Tech Interview Handbook: scoring rubric](https://www.techinterviewhandbook.org/coding-interview-rubrics/)

## Day 98: Repair your weak areas
Goal: Turn your two weakest patterns into reliable ones.
Time: 130 minutes
### Learn
- **Use your data** — Read the notes in this portal and your error log. Count the errors per pattern. Take the two highest. Then for each: rewrite the template from memory, redo one old problem and solve one new one.
- **Speed on easy parts** — Time yourself writing the building blocks: BFS, binary search boundary, union-find, trie, heap with tuples, LRU list. Each should take under four minutes. Slow basics are the usual reason for unfinished rounds.
### Solve
- redo 76 — Under 15 minutes.
- redo 295 — Under 10 minutes.
- redo 1235 — Under 20 minutes.
- redo 212 — Under 25 minutes.
### Prove
- Q: How do you keep these skills after the 100 days?
  A: Two or three problems a day, mixed at random, not by topic, since choosing the pattern is the skill tested. Repeat failed ones after 3, 10 and 30 days.
- Q: Which matters more now, new problems or repeating old ones?
  A: Repeating the ones you failed, until you solve them cleanly without help. Add a few unseen ones to practise recognition. A new problem that you only read the solution to teaches very little.
### Read
- [NeetCode practice list](https://neetcode.io/practice) — filter for anything you have not solved

## Day 99: Full interview loop
Goal: Do two coding rounds in one sitting, like a real on-site.
Time: 150 minutes
### Learn
- **Energy counts** — On-sites have four to six rounds. Do two 45-minute rounds with a 10-minute break, then answer two behavioural questions while tired. Notice when your communication gets worse; it is usually before your coding does.
- **Between the rounds** — Forget the last round. Water, a few slow breaths, and read your seven steps from day 12. One weak round does not decide a loop, but carrying it into the next one can.
### Solve
- redo 1438 — Speed test from day 21: 15 minutes.
- redo 1192 — Speed test from day 65: 25 minutes.
- redo 2115 — Speed test from day 56: 15 minutes.
- redo 1293 — Speed test from day 60: 20 minutes.
### Prove
- Q: What do interviewers write in their feedback?
  A: Evidence: how you clarified, whether the approach was right and how much help you needed, the state of the code, how you tested, and how you communicated. Then a hire or no-hire recommendation.
- Q: How many hints are acceptable?
  A: There is no fixed number. A small hint used well rarely matters. Needing the main idea handed to you usually lowers the score. What counts is how much of the solution was yours.
### Read
- [Tech Interview Handbook: scoring rubric](https://www.techinterviewhandbook.org/coding-interview-rubrics/)

## Day 100: Final test and next steps
Goal: Prove that you are ready and plan the weeks until your interviews.
Time: 130 minutes
### Learn
- **The readiness test** — Four unseen mediums from the LeetCode list, picked at random, in 100 minutes. Solving three without hints is a sound sign to start interviewing. Two or fewer means two more weeks on the patterns that failed.
- **A weekly plan** — Until the interviews: five days with two mixed problems, one mock with a person, one rest day. In the last three days only repeat, sleep well and do nothing new. Start with companies you care less about, for practice.
### Solve
- 853 — Unseen, 20 minutes. Sort by position; who catches up with whom?
- 2300 — Unseen, 15 minutes.
- 1024 — Unseen, 25 minutes. Which earlier pattern is this?
- 1048 — Unseen, 25 minutes.
### Prove
- Q: How do you explain a problem you have clearly seen before?
  A: Be honest and tell the interviewer you know it. They may give another one or continue; both are fine. Pretending to discover it is usually obvious and costs trust.
- Q: What is the most common reason that well-prepared people fail?
  A: Coding before the plan is agreed. They solve a slightly different problem or miss an edge case, then run out of time. Five minutes of clarifying and planning prevents most of it.
### Read
- [Tech Interview Handbook](https://www.techinterviewhandbook.org/software-engineering-interview-guide/)
