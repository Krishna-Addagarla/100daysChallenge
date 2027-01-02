# Phase: Advanced Tools
Outcome: You can handle bits, number theory, range queries, string matching and data-structure design.

## Day 87: Bit manipulation
Goal: Use XOR and masks with understanding, also in Python.
Time: 100 minutes
### Learn
- **XOR facts** — XOR, written `^`, compares two numbers bit by bit (day 47). Equal numbers cancel each other, so pairs disappear.
  - `a ^ a` is 0, and `a ^ 0` is a
  - The order does not matter: `4 ^ 7 ^ 4` is 7
  - So XOR of everything leaves the value that appears an odd number of times
  - Missing number: XOR all positions and all values. The missing one has no partner
  Learn: [Missing Number (AlgoMaster)](https://algomaster.io/learn/dsa/missing-number) — read "Intuition" under "Approach 3: XOR (Bit Manipulation)"
  Done: for `[3, 0, 1]`, you can find the missing 2 on paper, with the numbers 0 to 3.
- **Lowest set bit** — This is the 1 that stands furthest to the right. In 12, which is 1100, it is worth 4.
  Word: set bit — a bit that is 1
  - `x & (x - 1)` removes it: 1100 & 1011 is 1000
  - Repeat this until x is 0, and you have counted the ones
  - `x & -x` keeps only this bit: 4. You need it on day 90
  Learn: [Bit Manipulation Crash Course (AlgoMaster)](https://algomaster.io/learn/dsa/bit-manipulation-introduction) — read "Removing the Rightmost Set Bit" and "Isolating the Rightmost Set Bit"
  Done: you can do both with 10, which is 1010, on paper: 8 and 2.
- **Python has no fixed width** — Other languages often use 32 bits. Python numbers have no limit, and negative ones act as if endless ones stood on the left.
  Word: sign bit — the highest of the 32 bits. If it is 1, the number is negative
  Word: 0xFFFFFFFF — 32 ones. `0x` marks base 16, where each F is 1111
  - `x & 0xFFFFFFFF` keeps the last 32 bits
  - If the sign bit is 1, subtract 2^32 to get the negative number back
  - Without the mask, the loop below never ends for -1 and 1
  Learn: [371. Sum of Two Integers (LeetCode Wiki)](https://leetcode.doocs.org/en/lc/371/) — read "Solution 1" with the Python code
  Done: you can say why `-1 & 0xFFFFFFFF` is 4294967295.
### Pattern
```python
def add_without_plus(a, b):                   # LeetCode 371
    MASK, SIGN = 0xFFFFFFFF, 0x80000000       # 32 ones, and only the sign bit
    while b & MASK:
        a, b = a ^ b, (a & b) << 1            # sum without carry, then the carry
    a &= MASK
    return a if a < SIGN else a - (1 << 32)
```
**The idea:** as on paper, a carry is the 1 that moves to the next column. XOR adds without it. `&` finds the columns with two ones, and `<< 1` moves them left. For 5 and 3, the pair (a, b) becomes (6, 2), (4, 4), (0, 8), (8, 0).
### Solve
- 136 — One line is enough. Explain aloud why it works.
  Asks: every number appears twice, except one. Which one? `[4, 1, 2, 1, 2]` gives 4.
- 338 — This is a small DP. i and `i >> 1` have the same bits, except for the last one.
  Asks: how many ones does each number from 0 to n have? n = 5 gives `[0, 1, 1, 2, 1, 2]`.
- 191 — Remove the lowest set bit again and again. How many times does the loop run?
  Asks: how many ones does n have in binary? 11 is 1011, so it gives 3.
- 268 — XOR all values with all indexes, and also with n. Then use the sum of 0 to n, and compare.
  Asks: a list has n different numbers from 0 to n. Which one is missing? `[3, 0, 1]` gives 2.
### Prove
- Q: How do you find TWO numbers that appear once while all others appear twice?
  A: XOR everything: this gives a ^ b. Pick any set bit of it. There, a and b differ. Split all numbers into two groups by this bit, and XOR each group. Pairs stay together and cancel, so each group leaves one answer.
- Q: How do you check whether a number is a power of two?
  A: `n > 0 and n & (n - 1) == 0`. A power of two has exactly one set bit. Removing it leaves zero. The check `n > 0` is needed, because 0 would pass the second test.
### Read
- [Bit manipulation (CP-Algorithms)](https://cp-algorithms.com/algebra/bit-manipulation.html) — read "Set/flip/clear a bit" and "Additional tricks". The code is C++

## Day 88: More bits
Goal: Work with each bit position separately.
Time: 100 minutes
### Learn
- **Count per position** — All numbers appear three times, except one. Look at one bit position at a time, and count the ones there.
  - Each triple adds 0 or 3, so `count % 3` is the bit you want
  - It also works if the others appear k times: use `% k`
  - In Python, a result with sign bit 1 needs 2^32 subtracted (day 87)
  Learn: [Single Number II (AlgoMaster)](https://algomaster.io/learn/dsa/single-number-ii) — read "Intuition" and "Example Walkthrough" under "Approach 2: Bitwise Counting (Bit-by-Bit)"
  Done: for `[2, 2, 3, 2]`, you can count the ones per position, 1 and 4 from the right, and get 3.
- **Range AND** — `&` of all numbers from left to right keeps only the first bits that both ends share.
  - 101, 110 and 111 (5 to 7) share the first 1. The result is 100: 4
  - Every bit after the shared part is 0 in some number of the range
  - Shift both ends right until they are equal, count the shifts, and shift back
  Learn: [Bitwise AND of Numbers Range (AlgoMaster)](https://algomaster.io/learn/dsa/bitwise-and-of-numbers-range) — read "Approach 2: Bit Shift (Common Prefix)"
  Done: you can find the result for 12 to 15 on paper: 12, after two shifts.
- **Reversing with a cache** — Turn the 32 bits of a number around: the last bit becomes the first one.
  Word: byte — 8 bits. There are 256 different bytes
  - The simple way: move the last bit into the result, 32 times
  - Called millions of times? Store the reverse of all 256 bytes in a table
  - Then a call needs 4 lookups. Interviewers like this follow-up question
  - The bytes also change places: the last one becomes the first
  Learn: [Reverse Bits (AlgoMaster)](https://algomaster.io/learn/dsa/reverse-bits) — read "Intuition" and "Algorithm" under "Approach 2: Byte-Level Lookup Table"
  Done: you can say what the table stores for 1: 10000000, which is 128.
### Pattern
```python
def single_number_thrice(nums):               # LeetCode 137
    result = 0
    for bit in range(32):
        ones = sum(x >> bit & 1 for x in nums)    # numbers with a 1 here
        if ones % 3:
            result |= 1 << bit                # the single number has a 1 here
    return result if result < 1 << 31 else result - (1 << 32)
```
**The idea:** the single number is built one bit at a time. `|=` sets a bit in the result. For `[5, 5, 5, -2]`, the counts from the right are 3, 1, 4, and then 1 up to bit 31. So only the last bit is 0, which is how -2 looks. This takes 32 × n steps and `O(1)` space.
### Solve
- 190 — First use a loop of 32 steps. Then build the byte table, and compare both on random numbers.
  Asks: reverse the 32 bits of a number. 2 has its 1 in the second place from the right, so the result is 2^30 = 1073741824.
- 137 — Write today's pattern from memory. Which line handles negative numbers?
  Asks: every number appears three times, except one. Which one? `[2, 2, 3, 2]` gives 3.
- 260 — Use the first Prove question of day 87. Which bit splits the numbers into two groups?
  Asks: two numbers appear once, all others twice. Find both. `[1, 2, 1, 3, 2, 5]` gives 3 and 5.
### Prove
- Q: Why is each lower bit 0 in a range AND once the numbers differ above it?
  A: Take the highest bit where the two ends differ. It changes from 0 to 1 inside the range. So the range contains a number with this 1 and only zeros after it, such as 1000. AND with that number clears all lower bits.
- Q: How do bitsets speed up algorithms?
  A: A computer handles 64 bits in one operation, so it works on 64 items at once. Reachability, subset sums and set intersections can become up to 64 times faster. In Python, a big integer can be the bitset, as on day 57.
### Read
- [Bit manipulation (CP-Algorithms)](https://cp-algorithms.com/algebra/bit-manipulation.html) — read "Count set bits upto": how to count the ones of all numbers from 1 to n quickly

## Day 89: Maths for interviews
Goal: Handle primes, powers and digits without slow loops.
Time: 100 minutes
### Learn
- **Sieve** — Find all primes below n by crossing out the multiples of each prime: for 2, cross out 4, 6, 8 and so on.
  Word: prime — a number above 1 that only 1 and itself divide, such as 7
  - For a prime p, start at p × p. Smaller multiples are already gone
  - Stop when p × p reaches n
  - Cost: `O(n log log n)`, which is almost `O(n)`
  Learn: [Count Primes (AlgoMaster)](https://algomaster.io/learn/dsa/count-primes) — read "Intuition" and "Example Walkthrough" under "Approach 2: Sieve of Eratosthenes"
  Done: you can find the 10 primes below 30 on paper, using only 2, 3 and 5.
- **GCD and modular powers** — The GCD of 48 and 18 is 6. Powers with huge exponents take few steps.
  Word: GCD — greatest common divisor: the largest number that divides both
  Word: modulo m — keep only the remainder after dividing by m
  - `gcd(a, b)` is `gcd(b, a % b)`, until b is 0: `O(log n)`
  - `pow(a, b, m)` is a^b modulo m, in `O(log b)` steps
  - Dividing by x modulo a prime m: multiply by `pow(x, m - 2, m)`
  Learn: [Binary Exponentiation (CP-Algorithms)](https://cp-algorithms.com/algebra/binary-exp.html) — read "Algorithm", up to the result for 3^13. The rest is under Read
  Done: you can check 10 / 5 modulo 7: `pow(5, 5, 7)` is 3, and 10 × 3 leaves 2.
- **Digits as positions** — Multiply two long numbers as on paper, but collect all products first and carry later.
  - Count positions from the left, starting at 0
  - Digit i times digit j belongs to positions i + j and i + j + 1
  - Add each product at i + j + 1. Then carry from right to left
  Learn: [Multiply Strings (AlgoMaster)](https://algomaster.io/learn/dsa/multiply-strings) — read "Intuition" and "Example Walkthrough" under "Approach 2: Direct Position Multiplication (Optimal)"
  Done: for 12 × 34, you can write the cells 0, 3, 10, 8 and carry to 0408.
### Pattern
```python
def primes_below(n):
    if n < 3:
        return []
    is_prime = bytearray([1]) * n             # one byte per number, all 1
    is_prime[0] = is_prime[1] = 0
    for p in range(2, int(n ** 0.5) + 1):
        if is_prime[p]:                       # cross out p*p, p*p + p, ...
            is_prime[p*p::p] = bytes(len(range(p * p, n, p)))
    return [i for i in range(n) if is_prime[i]]
```
**The idea:** every number that is not prime has a prime factor up to its square root. So a few small primes cross out everything. A `bytearray` is a compact list of small numbers. The slice writes all zeros at once, which is much faster than a Python loop.
### Solve
- 202 — The chain of numbers ends at 1 or runs in a circle. Use the two pointers of day 26, without a set.
  Asks: replace a number by the sum of its squared digits, again and again. Does it reach 1? 19 does, 2 does not.
- 204 — Write the sieve, and time it with n = 5,000,000. It took us 0.3 seconds.
  Asks: how many primes are smaller than n? n = 10 gives 4: 2, 3, 5 and 7.
- 43 — Do not turn the whole strings into integers. Convert digit by digit. What is the longest possible result?
  Asks: multiply two numbers given as strings, and return a string. "12" and "34" give "408".
### Prove
- Q: How do you pick k random items from a stream of unknown length?
  A: With reservoir sampling. Keep the first k items. Take item number i with probability k/i, and let it replace a random kept one. After n items, each one is kept with the same chance, k/n.
- Q: Why is the answer often asked modulo 10^9 + 7?
  A: It keeps numbers small: the product of two remainders still fits into 64 bits. And it is prime, so every remainder except 0 has an inverse: a number that undoes the multiplication. So you can also divide.
### Read
- [Euclidean algorithm (CP-Algorithms)](https://cp-algorithms.com/algebra/euclid-algorithm.html) — read "Algorithm": why the remainder keeps the GCD
- [Modular Multiplicative Inverse (CP-Algorithms)](https://cp-algorithms.com/algebra/module-inverse.html) — read "Finding the Modular Inverse using Binary Exponentiation": where m - 2 comes from

## Day 90: Fenwick and segment trees
Goal: Handle updates and range queries in O(log n).
Time: 95 minutes
### Learn
- **Fenwick tree** — A list where each position stores the sum of a few items. A change and a sum both take `O(log n)`.
  - Cell i, counted from 1, covers the last `i & -i` items up to i (day 87)
  - Sum of the first i items: add cell i, take `i & -i` off i, repeat until 0
  - Change item i: update cell i, add `i & -i` to i, repeat until the end
  Learn: [Fenwick Tree (AlgoMaster)](https://algomaster.io/learn/dsa/fenwick-tree) — read "1. How a Fenwick Tree Stores Sums", "4. Prefix Sum Queries" and "6. Point Updates"
  Done: you can say which positions give the sum of the first 7 items: 7, 6 and 4.
- **Segment tree** — A binary tree where each node stores the answer for one range. Its two children cover the two halves.
  Word: query — a question, such as "what is the sum from 2 to 6?"
  - It works for sum, minimum, maximum and GCD, because two halves can be combined
  - A query has three cases: a node is outside, fully inside, or partly inside
  - "Lazy propagation" changes whole ranges: a change waits until somebody asks
  Learn: [Segment Tree (AlgoMaster)](https://algomaster.io/learn/dsa/segment-tree) — read "1. The Idea Behind a Segment Tree" and "5. Answering Range Queries"
  Done: you can draw the tree for `[3, 1, 4, 8]`, and mark the nodes you read for positions 1 to 3.
- **Counting smaller values** — For each number, how many smaller ones come after it? Go from right to left, and store how often you saw each value.
  Word: rank — the place of a value in sorted order
  - Ask for the count of smaller values, and then add this one
  - Values can be huge, so use their ranks: -7, 90, 500 become 0, 1, 2
  - This trick is called coordinate compression
  - Merge sort solves it too, as on day 31
  Learn: [Fenwick Tree (AlgoMaster)](https://algomaster.io/learn/dsa/fenwick-tree) — read "11. Counting Smaller Elements"
  Done: for `[5, 2, 6, 1]`, you can find 2, 1, 1, 0 by hand, from the right.
### Pattern
```python
class Fenwick:
    def __init__(self, n):
        self.tree = [0] * (n + 1)             # cell 0 stays unused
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

def count_smaller(nums):                      # LeetCode 315
    rank = {v: i for i, v in enumerate(sorted(set(nums)))}
    tree, out = Fenwick(len(rank)), []
    for x in reversed(nums):
        out.append(tree.prefix(rank[x]))      # smaller values seen so far
        tree.add(rank[x], 1)
    return out[::-1]
```
**The idea:** in `count_smaller`, the items are counts: item r says how often you saw the value with rank r. So `prefix(r)` counts all values with a smaller rank. For `[3, 1, 4, 1]`, the cells after building are 3, 4, 4, 9. The sum of the first three is 4 + 4 = 8.
### Solve
- 307 — Use a Fenwick tree first, then a segment tree. The problem sets a new value, but `add` needs the difference.
  Asks: change single numbers, and answer questions for the sum of a range. `[1, 3, 5]`: the sum of all is 9. Set index 1 to 2: it is 8.
- 493 — Hard. Use merge sort. Count the pairs before you merge, in a separate loop. Why can't one loop do both?
  Asks: how many pairs i < j have `nums[i] > 2 * nums[j]`? `[1, 3, 2, 3, 1]` gives 2.
### Prove
- Q: Prefix array, Fenwick tree or segment tree: how do you choose?
  A: No changes: a prefix array, with `O(1)` per query. Single changes and sums: a Fenwick tree, because it is short and fast. Minimum, maximum or changes to whole ranges: a segment tree.
- Q: Why can't a plain Fenwick tree answer range minimum queries?
  A: A range sum is one prefix minus another. You cannot subtract a minimum: if the smallest value is in the front part, you don't know the minimum of the rest. So it works only for ranges that start at the beginning, and only if values never grow.
### Read
- [Segment Tree (CP-Algorithms)](https://cp-algorithms.com/data_structures/segment_tree.html) — read "Range updates (Lazy Propagation)". The code is C++

## Day 91: String matching
Goal: Find a pattern in linear time and explain KMP.
Time: 90 minutes
### Learn
- **The prefix function** — KMP finds a pattern in a text. After a mismatch, it keeps the part that still fits.
  Word: KMP — for its inventors Knuth, Morris and Pratt
  - `pi[i]`: how long is the longest beginning of `p[:i+1]` that is also its end?
  - The whole part does not count. "abac" gives 0, 0, 1, 0
  - Mismatch after k letters? Continue with `k = pi[k - 1]`
  - You never go back in the text, so it is `O(text + pattern)`
  Learn: [KMP Algorithm (AlgoMaster)](https://algomaster.io/learn/dsa/kmp-algorithm) — read "2. Finding the Next Possible Match" to "4. The Search". It calls `pi` the LPS array
  Done: you can write `pi` for "aabaab" on paper: 0, 1, 0, 1, 2, 3.
- **Rolling hash** — Turn each window of the text into a number. In "2718", the window 271 becomes 718: remove the 2, multiply by 10, add 8.
  - Each slide takes `O(1)`, for any window length
  - For letters, use base 256, and keep only the remainder modulo a large prime
  - Equal numbers can be a collision, so compare the text too
  - Good for many patterns of the same length
  Learn: [Rabin-Karp Algorithm (AlgoMaster)](https://algomaster.io/learn/dsa/rabin-karp-algorithm) — read from "2. A Rolling Hash with Digits" to "4. Keeping the Numbers Small", and "6. Hash Collisions and Spurious Hits"
  Done: you can slide from 718 to 182 in "27182" with one subtraction, one multiplication and one addition.
- **Hidden uses** — The prefix function also solves problems that do not look like a search. Learn two tricks.
  - Let k be the last value of `pi`, and n the length
  - If k > 0 and `n % (n - k)` is 0, a part repeats: "abab" has k = 2
  - In s + "#" + reversed s, k is the length of the longest palindrome at the start
  Learn: [Shortest Palindrome (AlgoMaster)](https://algomaster.io/learn/dsa/shortest-palindrome) — read "Intuition" under "Approach 2: KMP-Based (Optimal)". The first trick is under Read below
  Done: you can use the first trick on "aba" (k is 1) and say why nothing repeats.
### Pattern
```python
def find(text, pattern):                      # LeetCode 28
    pi, k = [0] * len(pattern), 0
    for i in range(1, len(pattern)):          # match the pattern with itself
        while k and pattern[i] != pattern[k]:
            k = pi[k - 1]
        k += pattern[i] == pattern[k]         # True counts as 1
        pi[i] = k
    k = 0                                     # how many letters match now
    for i, ch in enumerate(text):
        while k and ch != pattern[k]:
            k = pi[k - 1]                     # keep the part that still fits
        k += ch == pattern[k]
        if k == len(pattern):
            return i - k + 1
    return -1
```
**The idea:** both loops do the same. Look for "abac" in "ababac". After "aba", k is 3, but the next letter is b, not c. `pi[2]` is 1, so the last "a" still fits. Now b matches, and k is 2. Two letters later, the match at index 2 is complete.
### Solve
- 28 — Write KMP from memory. Then solve it again with a rolling hash.
  Asks: where does the first string contain the second one for the first time? "sadbutsad" and "sad" give 0. Return -1 if it is not there.
- 459 — Use the first trick. Why must k be larger than 0?
  Asks: is the string made of a shorter part, repeated? "abab" gives True, "aba" gives False.
- 187 — First put all windows into a set. Then use numbers: with four letters, each needs only 2 bits.
  Asks: which parts of 10 letters appear more than once in a string of A, C, G and T?
### Prove
- Q: Why does KMP never move backwards in the text?
  A: The prefix function already knows which part of the pattern matches the letters just read. On a mismatch, only the position in the pattern changes. So each letter of the text is read once.
- Q: When is a rolling hash preferable to KMP?
  A: When you search for many patterns of the same length, or often compare parts of one text. Another case: the longest repeated part, with binary search on its length. The price is possible collisions, so you must check equal hashes.
### Read
- [KMP Algorithm (AlgoMaster)](https://algomaster.io/learn/dsa/kmp-algorithm) — read "10. Other Uses of the LPS Array": the trick for repeated parts
- [String Hashing (CP-Algorithms)](https://cp-algorithms.com/string/string-hashing.html) — read "Improve no-collision probability". The code is C++

## Day 92: Designing data structures
Goal: Combine simple structures to meet strict time limits.
Time: 120 minutes
### Learn
- **List plus map** — You want to add, remove and pick a random item, all in `O(1)`. A list and a dictionary do it together.
  - The list gives a random item, and the dictionary gives the position of each item
  - To remove: put the last item into the gap, update its position, then pop
  - If the item is already the last one, the order of these steps matters
  Learn: [Insert Delete GetRandom O(1) (AlgoMaster)](https://algomaster.io/learn/dsa/insert-delete-getrandom-o1) — read "Intuition" and "Algorithm" under "Approach 2: Array + Hash Map (Optimal)"
  Done: you can remove 7 from `[7, 8, 9]` on paper: the list is `[9, 8]`, and 9 has position 0.
- **LFU cache** — A full LFU cache evicts the key with the fewest uses. If several keys tie, the least recently used goes (day 29).
  Word: LFU — least frequently used
  - One dictionary: key to (value, count)
  - Another one: count to an `OrderedDict` of keys, the oldest first
  - Keep `min_count`, the smallest count. A new key sets it to 1
  - When the last key with that count is used, `min_count` grows by 1
  Learn: [LFU Cache (AlgoMaster)](https://algomaster.io/learn/dsa/lfu-cache) — read "Intuition" under "Approach 3: Optimal - HashMap + Frequency Buckets with Doubly Linked Lists"
  Done: with room for 2, put 1, put 2, get 1, put 3: you can say why key 2 goes.
- **Heap plus clock** — A Twitter feed shows the 10 newest tweets of the people you follow. Each person's tweets are already sorted by time.
  - Give each tweet a number from a counter: this is the clock
  - Max-heap: the newest tweet of each person. Pop one, push that person's next (day 42)
  - Or prepare all feeds when somebody posts: System Design, day 59
  Learn: [Design Twitter (AlgoMaster)](https://algomaster.io/learn/dsa/design-twitter) — read "Intuition" and "Algorithm" under "Approach 2: Heap-Based Merge (Optimal)"
  Done: you can say why the heap never holds more than one tweet per person.
### Pattern
```python
import random

class RandomizedSet:                          # LeetCode 380
    def __init__(self):
        self.items, self.pos = [], {}
    def insert(self, x):
        if x in self.pos:
            return False
        self.pos[x] = len(self.items)
        self.items.append(x)
        return True
    def remove(self, x):
        if x not in self.pos:
            return False
        i, last = self.pos[x], self.items[-1]
        self.items[i], self.pos[last] = last, i   # move the last into the gap
        self.items.pop()
        del self.pos[x]                           # delete AFTER updating last
        return True
    def getRandom(self):
        return random.choice(self.items)
```
**The idea:** removing from the middle of a list is slow, because all later items move. Removing the last item is fast, and the order does not matter here. If you delete x from the dictionary first and x is the last item, the update puts it back. Then the set thinks that x is still there.
### Solve
- 380 — Write it from memory. Test what happens when you remove the only item, and then insert it again.
  Asks: build a set where insert, remove and a random pick take `O(1)` on average.
- 355 — Store tweets per user, and merge them with a heap. Users also see their own tweets.
  Asks: build a small Twitter: post, follow, unfollow, and get the 10 newest tweets of yourself and the people you follow.
- 460 — Hard. Use two dictionaries and `min_count`. Write one helper for "this key was used", and call it from `get` and `put`.
  Asks: build a cache that evicts the least used key. `get` and `put` must take `O(1)` on average.
### Prove
- Q: How would RandomizedSet change if duplicates were allowed?
  A: The dictionary gives a set of positions for each value. To remove a value, take any of its positions, move the last item there, and update both sets. Everything still takes `O(1)` on average.
- Q: How do you approach a design-class question?
  A: List the operations and the cost each may have. Find a structure for each one, and what they must share. Then write down the invariants: what must stay true between the structures after every call. Only then write the methods.
### Read
- [LFU cache paper (arXiv)](https://arxiv.org/abs/2110.11602) — open the PDF, and read section 5: the same idea, with linked lists for the counts too

## Day 93: Randomness and ordered data
Goal: Pick by weight and keep data sorted while it changes.
Time: 110 minutes
### Learn
- **Weighted choice** — Pick an index at random, but an item with weight 3 must come three times as often as one with weight 1.
  - Weights 1 and 3 have the prefix sums 1 and 4
  - Index 0 owns the number 1, and index 1 owns 2 to 4
  - Take a random number from 1 to 4. Binary search finds its owner
  - Building takes `O(n)`, one pick `O(log n)`
  Learn: [Random Pick with Weight (AlgoMaster)](https://algomaster.io/learn/dsa/random-pick-with-weight) — read "Intuition" and "Algorithm" under "Approach 2: Prefix Sum + Binary Search"
  Done: 100,000 picks with the weights 1 and 3 give index 1 in about 75% of the cases.
- **Sorted containers** — Python has no built-in structure that stays sorted while you add and remove. You have two options.
  - `bisect.insort(a, x)` puts x into a sorted list, in `O(n)`
  - That is fast up to about 10^5 items: 100,000 inserts took us a second
  - `SortedList` from the package `sortedcontainers` takes about `O(log n)`. LeetCode offers it
  - Not allowed? Say how to build it: many short sorted lists
  Learn: [Implementation Details (Sorted Containers)](https://grantjenks.com/docs/sortedcontainers/implementation.html) — read the first four paragraphs, up to how an element is found
  Done: you can explain why many short lists are faster than one long list.
- **Heaps with old entries** — A heap gives the highest price quickly. But what if an old price is corrected? The wrong entry is somewhere inside the heap.
  - Keep the true price of each time in a dictionary
  - Push the corrected price as a new entry
  - Before you use the top, pop it while the dictionary disagrees: lazy deletion (day 61)
  Learn: [Stock Price Fluctuation (AlgoMaster)](https://algomaster.io/learn/dsa/stock-price-fluctuation) — read "Intuition" and "Algorithm" under "Approach 2: Heap with Lazy Deletion"
  Done: time 1 costs 10, time 2 costs 5, then time 1 is corrected to 3. You can follow how the maximum becomes 5.
### Pattern
```python
import random
from bisect import bisect_left
from itertools import accumulate

class WeightedPicker:                         # LeetCode 528
    def __init__(self, weights):
        self.prefix = list(accumulate(weights))       # running totals
    def pick(self):
        target = random.randint(1, self.prefix[-1])   # both ends included
        return bisect_left(self.prefix, target)       # first prefix >= target
```
**The idea:** the weights cut the numbers from 1 to the total into pieces, and each index owns a piece as long as its weight. For `[1, 3, 2]` the prefix sums are 1, 4, 6. The targets 1 to 6 give the indexes 0, 1, 1, 1, 2, 2.
### Solve
- 528 — Write the pattern from memory. Check every target for `[1, 3, 2]` by hand: the borders are the hard part.
  Asks: return an index at random, with a chance that fits its weight. For `[1, 3]`, index 1 comes in 75% of the cases.
- 729 — Keep the bookings sorted by start. A new one can only clash with its two neighbours. Why?
  Asks: accept a booking if it overlaps no earlier one. After 10 to 20, 15 to 25 is refused, and 20 to 30 is fine.
- 2034 — Use a dictionary, the latest time, and two heaps with lazy deletion: one for the maximum, one for the minimum.
  Asks: prices arrive with a time, and may correct earlier ones. Return the latest, the highest and the lowest price.
### Prove
- Q: Why `bisect_left` with a random number from 1 to total?
  A: Index i must win for exactly `w[i]` numbers: from `prefix[i-1] + 1` to `prefix[i]`. `bisect_left` returns the first prefix that is at least the target. So `prefix[i]` itself still belongs to i, as it should.
- Q: How do you shuffle a list fairly?
  A: With Fisher-Yates. Go from the last index i down to 1, and swap item i with item j, a random index from 0 to i, including i. All n! orders are equally likely. If j always comes from the whole list, some orders come more often.
### Read
- [random module (Python docs)](https://docs.python.org/3/library/random.html) — read "Functions for sequences": `choice`, `choices` with weights, `shuffle` and `sample`

# Phase: Interview Conversion
Outcome: You solve two unseen problems in 45 minutes, calmly and out loud.

## Day 94: Meta-style round
Goal: Solve two medium problems in 35 minutes with clean code.
Time: 100 minutes
### Learn
- **The style** — Minutes 0 to 15: learn today's format: two problems in 35 minutes, in a plain editor.
  Word: recruiter — the person at the company who organises your interviews
  - Meta's blog (October 2022): two problems in the first interview, 35 minutes of coding
  - Candidates also report a newer round with an AI assistant: ask your recruiter
  - Your round: 1249, then 636, minutes 40 to 75, aloud, no break
  - Minutes 75 to 100: submit, score, then the Prove questions
  Learn: [Guide to Meta Interviews (interviewing.io)](https://interviewing.io/guides/hiring-process/meta-facebook) — read "Coding interview"
  Done: you have a score. Per problem, 1 point each: plan and cost first, in time, edge case traced, first submit correct. Pass: 6 of 8.
- **Checking without running** — Minutes 15 to 30: find mistakes with your eyes, in case you can't run the code.
  Word: trace — follow the code line by line, and write down the value of every variable
  - From today, use a plain text editor, without automatic completion
  - One normal and one edge example should together reach every branch
  - Make a table: one column per variable, one row per turn of the loop
  Learn: [Coding interview cheatsheet (Tech Interview Handbook)](https://www.techinterviewhandbook.org/coding-interview-cheatsheet/) — read "5. After coding, check your code and add test cases"
  Done: you traced your code for 680 with "racxecar" and with "a" before you ran it.
### Solve
- 1249 — Minutes 40 to 55. Three minutes for the plan, nine for the code, three for the trace. Which brackets are wrong, and when are you sure?
  Asks: remove as few brackets as possible, so that the rest match. "a)b(c)(" gives "ab(c)". If several answers work, return any.
- 680 — Minutes 30 to 40, before the round: your warm-up. Type it, trace it, and only then run it. What changes after the first mismatch?
  Asks: can the text be a palindrome if you remove at most one letter? "racxecar" gives True, "abcda" gives False.
- 636 — Minutes 55 to 75. Who is running between two log lines? "End at 5" means that time unit 5 is still used.
  Asks: how long does each function run itself, without the ones it calls? Function 0 runs from 0 to 5 and calls 1 from 2 to 3: `[4, 2]`.
### Prove
- Q: The interviewer says "let's move on" though you have not finished. What do you do?
  A: Say in two sentences what is left and how you would do it. Then move on at once. Arguing costs time, and a second problem that you never start shows the interviewer nothing.
- Q: How do you test code without running it?
  A: Pick a small input that reaches every branch. Write the variables in a small table beside the code, line by line, and skip nothing. Then check an empty input, one item, and the values at the limits.
### Read
- [Preparing for your software engineering interview at Meta (Meta Careers)](https://www.metacareers.com/blog/preparing-for-your-software-engineering-interview-at-meta/) — Meta's own description of every round, updated in 2022
- [Coding interviews (Tech Interview Handbook)](https://www.techinterviewhandbook.org/coding-interview-prep/) — what to prepare, in order
- [Minimum Remove to Make Valid Parentheses, explained (NeetCode)](https://neetcode.io/solutions/minimum-remove-to-make-valid-parentheses) — only after your own try: read "Common Pitfalls"
- [Exclusive Time of Functions, explained (AlgoMaster)](https://algomaster.io/learn/dsa/exclusive-time-of-functions) — only after your own try

## Day 95: Google-style round
Goal: Handle one open problem that grows through follow-ups.
Time: 125 minutes
### Learn
- **The style** — Minutes 0 to 15: practise open questions, where your thinking counts too.
  Word: follow-up — a harder version of the problem you have just solved
  - Google's page (2 January 2027): questions are often open on purpose. Ask, and expect follow-ups
  - The same page: no Google Search and no AI during interviews
  - Say your assumptions aloud: "The list fits in memory"
  - Formats change: ask your recruiter
  Learn: [Interviewing at Google (Google Careers)](https://www.google.com/about/careers/applications/interview-tips/) — read "Showcase your strategic thinking" and "Listen carefully and clarify as needed"
  Done: at minute 110, you scored yourself. Per problem, 1 point each: two questions first, two ideas with costs, correct in time, follow-up answered. Pass: 9 of 12.
- **Prepare for follow-ups** — Minutes 15 to 35: after any solution, ask yourself four questions.
  - New data keeps arriving? Keep little, such as a heap of size k (day 41)
  - Too large for memory? Sort parts, save them, then merge them (day 42)
  - Data is corrected? Repair the answer: Fenwick tree (day 90), lazy deletion (day 93)
  - A hundred times more questions? Calculate once, then look up: prefix sums (day 5)
  Learn: [Data too large to fit into memory (Indiana University)](https://homes.luddy.indiana.edu/yye/c343-2019/datatoobig.php) — read the steps of "External mergesort algorithm"
  Done: you answered all four questions aloud, in one sentence each, for 347, 560 and 56.
### Solve
- 2402 — Minutes 35 to 70, aloud and recorded. Ask two questions first. Last five minutes, the follow-up: what if there are 100,000 rooms, not 100?
  Asks: each meeting takes the free room with the lowest number, or waits. Which room gets the most? 2 rooms, `[[0, 5], [1, 3], [2, 6]]` give 1.
- 1146 — Minutes 70 to 95. One call changes one value. What is the least you must store? Follow-up: how do you free the memory of old versions?
  Asks: build an array with `set`, `snap` (saves a version) and `get(index, version)`. Set 5, snap, set 6: version 0 still gives 5.
- 1423 — Minutes 95 to 110. Trying left or right at each step is too slow. Why? Follow-up: what does your solution cost for k = 100,000?
  Asks: take k cards, each time from the left or the right end. What is the largest sum? `[5, 1, 1, 8]` and k = 2 give 13.
### Prove
- Q: Snapshot array: why not copy the full array for each snapshot?
  A: A copy costs `O(n)` time and memory for every snapshot, even if only one value changed. It is enough to store (version, value) pairs for each index, and only for real changes. Reading is then a binary search for the right version.
- Q: How do you show strength when you do not know the answer?
  A: Solve a smaller version, and say what makes the full one harder. Compare at least two ideas with their costs. If you get a hint, use it at once. The interviewer can only judge the thinking that they hear.
### Read
- [Guide to Google Interviews (interviewing.io)](https://interviewing.io/guides/hiring-process/google) — what former interviewers report. Read "Coding"
- [Meeting Rooms III, explained (NeetCode)](https://neetcode.io/solutions/meeting-rooms-iii) — only after your own try: read "Common Pitfalls"
- [Snapshot Array, explained (AlgoMaster)](https://algomaster.io/learn/dsa/snapshot-array) — only after your own try

## Day 96: Amazon-style round
Goal: Solve practical problems and tie them to real systems.
Time: 110 minutes
### Learn
- **The style** — Minutes 0 to 15: see what Amazon tells candidates for SDE II, engineers with some experience.
  Word: Leadership Principles — Amazon's list of working rules, such as "Customer Obsession"
  - Its page (2 January 2027): four interviews of 55 minutes, real code, no pseudocode
  - Each interviewer typically asks two or three questions about past work
  - A problem has a story? Name its core: top k, graph or intervals?
  - Formats change: ask your recruiter
  Learn: [SDE II Interview Prep (Amazon)](https://atoz.amazon/en-us/jobs/hiring-process/interview-prep/software-development-engineer-ii) — read "Interview loop", "Coding" and "Behavioral interview"
  Done: at minute 95, you scored yourself. Per problem, 1 point each: core in one sentence, correct in time, edge cases handled, clean names. Pass: 9 of 12.
- **Code that others can maintain** — Minutes 15 to 25: Amazon's page names robust and well-tested code as a main criterion.
  Word: helper function — a small function that does one step, and whose name says which
  - After each problem today: three minutes for better names and one helper. Say why
  - What does your code do with an empty or a wrong input?
  - Which three tests would you write first?
  Learn: [Extract Method (Refactoring.Guru)](https://refactoring.guru/extract-method) — read "Why Refactor" and "How to Refactor". Refactoring means improving code without changing what it does
  Done: one of today's solutions has a helper that you can test alone.
### Solve
- 1268 — Minutes 25 to 55. Solve it twice: first with the products in a sorted list, then with a tree of letters (day 46). Which one suits a real shop?
  Asks: after each typed letter, show up to three matching products in alphabetical order. "tea", "ten", "toy" and the word "to": first all three, then "toy".
- 909 — Minutes 55 to 80. First write one function: square number in, row and column out. Test it alone. Then ask: what is one move?
  Asks: how few dice rolls take you from square 1 to the last one, or -1? Snakes and ladders move you. An empty 3×3 board gives 2.
- 1492 — Minutes 80 to 95. Ten minutes for the simple loop, then improve it to `O(√n)`. √n is the square root: 10 for 100.
  Asks: what is the k-th smallest factor of n, or -1? 10 has the factors 1, 2, 5 and 10, so k = 3 gives 5.
### Prove
- Q: Search suggestions for millions of products: what changes?
  A: Calculate the best results for each prefix in advance, and keep them in the trie or in a cache. Update them in batches, by popularity. Split the data over several machines by prefix. System Design, day 70, covers this case.
- Q: How do you handle an unclear problem story?
  A: Repeat it in your own words, with an example input and output. Say each assumption: sizes, repeated values, order. Code only after the interviewer agrees.
### Read
- [Leadership Principles (Amazon)](https://atoz.amazon/en-us/discover/leadership-principles) — pick two, and find one story from your work or studies for each. System Design, day 95, goes further
- [Snakes and Ladders, explained (NeetCode)](https://neetcode.io/solutions/snakes-and-ladders) — only after your own try: read "Common Pitfalls"

## Day 97: Full mock coding interview 1
Goal: Complete a realistic session and score it honestly.
Time: 100 minutes
### Learn
- **Setup** — Minutes 0 to 10: prepare a mock of 45 minutes, with 2013 and 1405. You can do it alone.
  - Start a recording, a plain editor and one timer. No pause, no notes
  - Speak all the time, also alone: what you see, plan and type
  - Optional: a friend or AI assistant gives short hints when asked, never code, and grades you
  - Don't open the Prove answers or any solution before minute 55
  Learn: [How to Run Mock Coding Interviews by Yourself (DEV Community)](https://dev.to/alex_hunter_44f4c9ed6671e/how-to-run-mock-coding-interviews-by-yourself-with-leetcode-3a42) — read "Step-by-Step: Designing a Solo Mock Interview Session". Ignore the tool it advertises
  Done: the recording is running, and your timer shows 45 minutes.
- **Score yourself** — Minutes 75 to 95: submit both solutions, listen to the start and end of each, and give four scores.
  Word: rubric — a table that says what earns which score
  - Four scores: understanding, algorithm with cost, code quality, testing and talking
  - 4: strong, alone. 3: alone, with small gaps. 2: needed help. 1: missing
  - For each score, write one thing that you said or did
  Learn: [Coding interview rubrics (Tech Interview Handbook)](https://www.techinterviewhandbook.org/coding-interview-rubrics/) — read "Detailed explanation of each evaluated criteria". Its four points differ a little
  Done: you have four scores, and one exact change for tomorrow. Target: 3 or more everywhere.
### Solve
- 2013 — Minutes 10 to 35. The same point can come twice, and then it counts twice. Say what trying all groups of three points would cost.
  Asks: store points. For a new point, count the upright squares it makes with three stored ones. Stored (0, 0), (0, 2), (2, 0): (2, 2) gives 1.
- 1405 — Minutes 35 to 55. Try a = 1, b = 0, c = 6 by hand. What do you want to do at each step, and what stops you?
  Asks: build the longest text with at most a, b and c copies of these letters, and never three equal ones together. 1, 0, 6 give "ccacc".
- redo 673 — Minutes 55 to 75, from day 71. Empty file, no notes. First say what you store for each position. Not done? One line in your error log.
  Asks: how many longest increasing subsequences are there? `[1, 4, 3, 5]` gives 2.
### Prove
- Q: How should you use hints from the interviewer?
  A: Take them as directions. Repeat the hint in your own words, say what it changes in your plan, and act on it. Ignoring a hint hurts more than needing one.
- Q: Your solution has a bug with three minutes left. What is the best action?
  A: Say which input fails, and why. Fix it if it is one line. Otherwise describe the exact repair. If you find and understand your own bug, the interviewer can still give you credit for it.
### Read
- [Detect Squares, explained (NeetCode)](https://neetcode.io/solutions/detect-squares) — only after the mock: read "Common Pitfalls"
- [Longest Happy String, explained (NeetCode)](https://neetcode.io/solutions/longest-happy-string) — only after the mock: read "Common Pitfalls"

## Day 98: Repair your weak areas
Goal: Refresh your weakest pattern. The full mock in the Agentic AI track is today's main work.
Time: 45 minutes
### Learn
- **Use your data** — Minutes 0 to 10: your own mistakes show best what to repeat.
  - Read your error log (day 12), your notes, and your scores from days 94 to 97
  - Count the errors for each pattern, and take the highest number
  - Write the code of that pattern from memory. Then compare it with the portal day
  Learn: [How to Review LeetCode Mistakes (DEV Community)](https://dev.to/alex_hunter_44f4c9ed6671e/how-to-review-leetcode-mistakes-after-solving-problems-a-system-for-real-learning-3pa6) — read "Strategy 2: Tag problems by pattern and mistake type". You can ignore the tool it advertises
  Done: you can name your weakest pattern, and you wrote its code without notes.
- **Speed on easy parts** — Minutes 10 to 18: slow basics often cause unfinished rounds, so write one against the clock.
  - Choose the slowest: BFS, binary search for a border, union-find, trie, heap with tuples
  - Or the LRU list of day 29: only the functions that add and remove a node
  - Limit: four minutes, from an empty file. Then try again
  Learn: [Algorithm templates (AlgoMonster)](https://algo.monster/templates) — compare yours. Its trie has no end marker (day 46), and its union-find has no size (day 58)
  Done: the second try is correct and took less than four minutes.
### Solve
- redo 76 — Minutes 18 to 33. Empty file, no notes. Before you code, say when a window is valid. Pass: correct at the first submit, in under 15 minutes.
  Asks: what is the shortest part of the first text with all letters of the second? "xaybba" and "ab" give "ba".
- redo 295 — Minutes 33 to 43. Same rules, in under 10 minutes. Which heap holds which half? Test an even count, and equal numbers.
  Asks: numbers arrive one by one. What is the median so far? 5 and 1 give 3.0. After another 3, it is 3.
### Prove
- Q: How do you keep these skills after the 100 days?
  A: Two or three problems a day, mixed at random and not sorted by topic, because choosing the pattern is the skill that is tested. Repeat a failed problem after 7 days, and again after 30.
- Q: Which matters more now, new problems or repeating old ones?
  A: Repeating the ones you failed, until you solve them cleanly without help. Add a few unseen ones, to practise choosing the pattern. A new problem teaches very little if you only read its solution.
### Read
- [Grind 75 (Tech Interview Handbook)](https://www.techinterviewhandbook.org/grind75/) — tick what you have solved. What is left is your list for mixed practice
- [Learn to study using interleaving (The Learning Scientists)](https://www.learningscientists.org/blog/2016/8/11-1) — why mixed practice feels harder, and works better

## Day 99: Speed tests on full-loop day
Goal: Warm up with two timed repeats. Your coding round is inside the System Design track's full loop on Day 99.
Time: 40 minutes
### Learn
- **Energy counts** — Minutes 0 to 4: plan your energy, because several interviews in a row are tiring, and a loop is waiting today.
  Word: loop — all interviews of the main stage, also called the on-site, even by video
  - interviewing.io reports 4 to 6 rounds at Google. Your recruiter knows your number
  - When you get tired, listen for shorter answers and silence. Talking often suffers before coding
  - Keep this warm-up at 40 minutes, so you start the loop fresh
  Learn: [Guide to Google Interviews (interviewing.io)](https://interviewing.io/guides/hiring-process/google) — read "Step 3: Onsite"
  Done: after the loop, you wrote down the round and the minute where your talking got worse.
- **Between the rounds** — Minutes 4 to 8: prepare a short routine. One weak round often doesn't decide a loop, unless you carry it into the next one.
  - Stand up, drink water, take a few slow breaths
  - Read your seven steps from day 12
  - Write one line about the last round, then forget it. The next interviewer starts fresh
  - Don't apologise for an earlier round
  Learn: [How to Recover from a Bombed Round Mid-Loop (techinterview.org)](https://www.techinterview.org/post/3233474685/recover-from-bombed-interview-round/) — read "Between-Round Reset"
  Done: your routine is on one card, and you used it in every break of today's loop.
### Solve
- redo 1438 — Minutes 8 to 23, speed test from day 21. Empty file, aloud. 2 minutes plan, 9 code, 4 trace. Pass: correct at the first submit.
  Asks: how long is the longest subarray where no two numbers differ by more than the limit? `[5, 9, 8, 6, 1]` and limit 3 give 3.
- redo 2115 — Minutes 23 to 38, speed test from day 56. Same rules. Say first what a node is, and what an edge is.
  Asks: which recipes can you cook? You have bread and cheese. Toast needs bread, and a sandwich needs toast and cheese: you can cook both.
### Prove
- Q: What do interviewers write in their feedback?
  A: Evidence: what you asked, whether your approach was right, how much help you needed, how the code looked, how you tested, and how you talked. Then a recommendation: hire or no hire.
- Q: How many hints are acceptable?
  A: There is no fixed number. A small hint that you use well rarely matters. If somebody must give you the main idea, the score usually drops. What counts is how much of the solution was yours.
### Read
- [Coding interview rubrics (Tech Interview Handbook)](https://www.techinterviewhandbook.org/coding-interview-rubrics/) — use it to score the coding round of your loop

## Day 100: Final test and next steps
Goal: Prove that you are ready and plan the weeks until your interviews.
Time: 115 minutes
### Learn
- **The readiness test** — Minutes 0 to 5: read the rules, then solve four unseen mediums in 85 minutes.
  - Plain editor, aloud, one timer per problem. No hints, no notes, no AI
  - Name the pattern within two minutes. You may correct it later
  - Pass: accepted in time, with at most one failed submit
  - Minutes 90 to 95: count, and write one line for each fail
  Learn: [How Much Coding Interview Practice Is Enough? (Design Gurus)](https://www.designgurus.io/blog/how-much-coding-interview-practice-is-enough) — read "A readiness test you can run today", with five problems
  Done: you have a number. Our rule of thumb: with 3 or 4, start interviewing. Otherwise, practise the failed patterns for two weeks.
- **A weekly plan** — Minutes 95 to 105: put the weeks until your interviews into your calendar.
  - Five days with two mixed problems, one day with a mock, one day of rest
  - Do the mock with a person if you can, otherwise alone as on day 97
  - Last three days: only repeat, sleep well, learn nothing new
  - Start with companies that you care less about, for practice
  Learn: [How Much Coding Interview Practice Is Enough? (Design Gurus)](https://www.designgurus.io/blog/how-much-coding-interview-practice-is-enough) — read "What to do in the final week"
  Done: your calendar shows the next two weeks, with the date of the next mock.
### Solve
- 853 — Minutes 5 to 25, unseen. No hint today. Make your own example with three cars before you code.
  Asks: a car that catches a slower one stays behind it, as one fleet. How many fleets arrive? Target 10, positions `[0, 4, 8]`, speeds `[5, 1, 1]` give 2.
- 2300 — Minutes 25 to 40, unseen. Say the cost of the simplest solution first. Is it fast enough for the limits on the page?
  Asks: for each spell, how many potions give a product of at least `success`? Spells `[2, 5]`, potions `[1, 3, 4]` and success 8 give `[1, 2]`.
- 1024 — Minutes 40 to 65, unseen. Which earlier pattern is this? Test an input with a gap.
  Asks: how few clips cover the time from 0 to T, or -1? `[[0, 4], [3, 6], [2, 7]]` and T = 7 give 2.
- 1048 — Minutes 65 to 90, unseen. Say what one step of a chain is, and what it costs to check it.
  Asks: each word is the one before plus one letter, anywhere. How long is the longest chain? `["a", "ba", "bca", "xy"]` gives 3.
### Prove
- Q: How do you explain a problem you have clearly seen before?
  A: Be honest, and tell the interviewer that you know it. They may give you another one or continue, and both are fine. Pretending to discover the solution is usually obvious, and it costs trust.
- Q: What is the most common reason that well-prepared people fail?
  A: From experience: they code before the plan is agreed. They solve a slightly different problem or miss an edge case, and then run out of time. Five minutes of questions and planning prevents most of it.
### Read
- [Software engineering interviews (Tech Interview Handbook)](https://www.techinterviewhandbook.org/software-engineering-interview-guide/) — the whole way, from the application to the offer
- [Car Fleet, explained (NeetCode)](https://neetcode.io/solutions/car-fleet) — only after the test: read "Common Pitfalls"
- [Longest String Chain, explained (NeetCode)](https://neetcode.io/solutions/longest-string-chain) — only after the test: read "Common Pitfalls"

