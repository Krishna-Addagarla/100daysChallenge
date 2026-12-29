# Phase: Arrays, Hashing and Prefix Tricks
Outcome: You read constraints, predict the required complexity, and solve array problems without nested loops.

## Day 1: Complexity and what Python really costs
Goal: Look at the constraints of a problem and know which time complexity will pass before writing code.
Time: 100 minutes
### Learn
- **Constraints tell you the algorithm** — Python does roughly 10^7 simple steps per second. So n ≤ 20 allows 2^n, n ≤ 200 allows n^3 (up to 500 when the loops shrink, as in interval DP), n ≤ 5,000 allows n^2, n ≤ 10^5 needs n log n or n, and n ≥ 10^9 needs log n or maths. Say this out loud at the start of every problem.
- **Hidden costs in Python** — `x in list`, `list.insert(0, x)`, `list.pop(0)`, slicing and `s += c` in a loop are all O(n). `append`, `pop()`, dict and set lookups are O(1) on average. Time `x in list` against `x in set` for 10^6 items with `timeit` and write down the difference.
- **Amortised and space cost** — A list grows by over-allocating, so one append may copy everything but n appends still cost O(n) in total. Count extra memory too: recursion depth counts as space, the returned output usually does not. Interviewers ask for both numbers every time.
### Pattern
```python
# The single-pass "have I seen what I need?" pattern
def two_sum(nums, target):
    seen = {}                      # value -> index
    for i, x in enumerate(nums):
        if target - x in seen:     # check BEFORE inserting, so x never pairs with itself
            return [seen[target - x], i]
        seen[x] = i
    return []
```
### Solve
- 217 — Compare the sort solution (O(n log n), no set, though Python's sort itself may use O(n) memory) with the set solution (O(n), O(n)). Be able to argue for either.
- 242 — Count letters with an array of 26, then with `Counter`. What changes if the input is Unicode?
- 1 — For each number, which exact other number do you need? Store what you have already passed.
### Prove
- Q: Why is appending to a Python list O(1) when the list sometimes has to be copied?
  A: Capacity grows by a proportional amount, so copies get rarer as the list grows. Total copy work over n appends is O(n), which averages to O(1) per append. This is amortised, not worst-case, cost.
- Q: When does a dictionary lookup stop being O(1)?
  A: When many keys collide, it degrades towards O(n). Hashing a key also costs its length, so a string of length k costs O(k), which matters when keys are long strings or tuples.
### Read
- [Python TimeComplexity wiki](https://wiki.python.org/moin/TimeComplexity) — keep this open for the first week
- [NeetCode roadmap](https://neetcode.io/roadmap) — free video explanations by topic, use only after 30 minutes stuck

## Day 2: In-place array work with a write pointer
Goal: Modify an array in O(1) extra space using read and write positions.
Time: 100 minutes
### Learn
- **Read pointer and write pointer** — `read` scans every item, `write` marks where the next kept item goes. The invariant (a fact that stays true every loop) is: everything before `write` is final. State the invariant aloud first; the code then almost writes itself.
- **Fill from the back** — When merging into an array that has free space at the end, moving from the front overwrites unread data. Going from the back never does, because the write position is always at or after the read position. Draw this for 3 + 3 elements.
- **Rotation by reversal** — Reversing the whole array, then each part, rotates it in O(1) space. Always reduce `k %= n` first. Also note `nums = nums[::-1]` only rebinds your local name, while `nums[:] = ...` changes the caller's list. This bug fails many submissions.
### Pattern
```python
def keep_if(nums, keep):
    write = 0
    for read in range(len(nums)):
        if keep(nums[read]):
            nums[write] = nums[read]
            write += 1
    return write                   # nums[:write] is the answer
```
### Solve
- 26 — Compare with the last KEPT value, not the last read value.
- 88 — Fill from the largest index. Which array can you ignore once the other is finished, and why?
- 189 — Solve with extra space first, then with three reversals.
### Prove
- Q: What is a loop invariant, and what is it in the write-pointer pattern?
  A: A statement true before and after every iteration. Here: `nums[:write]` holds exactly the kept elements from the part already read, in order. It proves correctness when the scan ends.
- Q: Why does `nums = sorted(nums)` fail on an in-place problem?
  A: It creates a new list and points the local variable at it. The caller still holds the original list. Use `nums.sort()` or `nums[:] = sorted(nums)` to change the same object.
### Read
- [Python Tutor](https://pythontutor.com/) — paste your code and watch the pointers move
- [Python data model](https://docs.python.org/3/reference/datamodel.html) — objects, values and mutability

## Day 3: Hash maps as an index
Goal: Turn "find a matching thing" problems into O(n) by designing the right key.
Time: 110 minutes
### Learn
- **Designing the key** — Items belong together when they share a canonical form: the same text for every member of a group. For anagrams this is the sorted word or a tuple of 26 counts. The skill is asking "what is identical for all members and different for everyone else?"
- **What can be a key** — Keys must be hashable, meaning their hash never changes. Tuples, strings and frozensets work, lists and sets do not. Know why: if a key changed after insertion, it would sit in the wrong bucket and never be found again.
- **Start only at the beginning of a run** — In longest consecutive sequence, count upward only from x where x-1 is missing. That one check turns O(n^2) into O(n), but only if you loop over the SET. Looping over the list, every repeated 1 recounts the whole run. Remove the check and time it on 1..5,000.
### Pattern
```python
from collections import defaultdict

def group_by_key(items, key):
    groups = defaultdict(list)
    for item in items:
        groups[key(item)].append(item)
    return list(groups.values())
# anagram key: lambda w: tuple(w.count(c) for c in "abcdefghijklmnopqrstuvwxyz")
```
### Solve
- 383 — One counter is enough. Subtract as you go and stop early.
- 49 — Give the cost of both keys: sorted word is O(k log k), counts tuple is O(k).
- 128 — You may not sort. When is a number the START of a sequence?
### Prove
- Q: How does Python resolve hash collisions?
  A: Open addressing. If a slot is taken, it probes other slots in a sequence derived from the full hash until it finds the key or an empty slot. The table is resized before it gets too full.
- Q: Why is longest consecutive sequence O(n) when it has a while loop inside a for loop?
  A: Loop over the set, not the list. The inner loop runs only from sequence starts, so each distinct number is stepped over once in total. Total work is about 2n. Looping over the list, duplicate starts would repeat whole runs.
### Read
- [collections module](https://docs.python.org/3/library/collections.html) — Counter, defaultdict, deque, OrderedDict
- [Design of Python's dict](https://github.com/python/cpython/blob/main/Objects/dictobject.c) — read only the long comment at the top

## Day 4: Frequency counting, buckets and voting
Goal: Answer "most common" and "top k" questions faster than sorting.
Time: 105 minutes
### Learn
- **Bucket by count** — A frequency can never exceed n, so use the count as an array index: `buckets[count]` holds the values with that count. Reading from the end gives top k in O(n). Compare with sorting (n log n) and a heap (n log k), and know when each one wins.
- **Boyer-Moore voting** — Keep one candidate and a counter. The same value adds one, a different value cancels one. A majority element cannot be fully cancelled. For more than n/3 there can be two winners, so keep two candidates and always verify them in a second pass.
- **Counter in practice** — `most_common(k)`, subtraction, and `&` for intersection save minutes. Know the trap: `Counter` returns 0 for a missing key, but a zero count still stays as a key, so `len(counter)` can lie until you delete it.
### Pattern
```python
from collections import Counter

def top_k(nums, k):
    count = Counter(nums)
    buckets = [[] for _ in range(len(nums) + 1)]
    for value, c in count.items():
        buckets[c].append(value)
    out = []
    for c in range(len(buckets) - 1, 0, -1):
        for value in buckets[c]:
            out.append(value)
            if len(out) == k:
                return out
    return out
```
### Solve
- 169 — First with a dict, then with O(1) space voting.
- 347 — Write the bucket version. What is the largest possible count?
- 229 — Two candidates. Why is the verification pass essential here?
### Prove
- Q: Why does Boyer-Moore voting work?
  A: Pair each majority element with a different element and remove both. The majority has more than half, so it can never run out first. Whatever candidate survives must be the majority, if one exists.
- Q: When is a heap better than buckets for top k?
  A: When k is small, or when you rank a stream by value: a min-heap of size k needs O(k) memory and O(log k) per item. For top k by FREQUENCY both need the full count map first; for a huge stream use approximate counts (count-min sketch) plus a heap.
### Read
- [Boyer-Moore majority vote](https://www.cs.utexas.edu/~moore/best-ideas/mjrty/) — explained by one of its inventors
- [collections.Counter](https://docs.python.org/3/library/collections.html#collections.Counter)

## Day 5: Prefix sums
Goal: Answer any range-sum question in O(1) and count subarrays with a target sum in O(n).
Time: 110 minutes
### Learn
- **Build with a leading zero** — Let `P[0] = 0` and `P[i+1] = P[i] + nums[i]`. Then the sum of `nums[l..r]` is `P[r+1] - P[l]`, with no special case for l = 0. Most off-by-one errors here come from skipping that zero.
- **Prefix sum plus hash map** — A subarray sums to k when `P[j] - P[i] = k`. While scanning, ask how many earlier prefixes equal `P[j] - k`. Start the map with `{0: 1}` so subarrays from index 0 are counted. This idea returns in at least ten later problems.
- **Prefix and suffix without division** — Product except self needs everything to the left times everything to the right. Store the left products in the output, then sweep from the right with one running variable. This gives O(1) extra space and survives zeros.
### Pattern
```python
from collections import defaultdict

def count_subarrays_with_sum(nums, k):
    seen = defaultdict(int)
    seen[0] = 1                    # the empty prefix
    total = answer = 0
    for x in nums:
        total += x
        answer += seen[total - k]  # look up before inserting
        seen[total] += 1
    return answer
```
### Solve
- 303 — Build once, answer each query in O(1).
- 238 — No division allowed. What does each position need from its left and right?
- 560 — Numbers can be negative, so a sliding window fails. Explain why.
### Prove
- Q: Why can't a sliding window solve "subarray sum equals k" with negative numbers?
  A: A window relies on growth raising the sum and shrinking lowering it. With negatives that is false, so you cannot decide which side to move. Prefix sums with a map do not need this property.
- Q: Why start the map with `{0: 1}`?
  A: The prefix before the first element is 0. Without it, a subarray starting at index 0 whose sum is k has nothing to match with and is missed.
### Read
- [USACO Guide: Prefix Sums](https://usaco.guide/silver/prefix-sums)
- [USACO Guide: More on Prefix Sums](https://usaco.guide/silver/more-prefix-sums)

## Day 6: Prefix sums with remainders and in 2D
Goal: Recognise disguised prefix-sum problems and extend them to grids.
Time: 110 minutes
### Learn
- **Remainder as the key** — A subarray sum is divisible by k when both prefixes leave the same remainder. Store remainders, not sums. In Python `-3 % 5` is 2, which is already correct; in Java or C++ it is -3 and you must fix it. Interviewers like this remark.
- **Transform, then sum** — For equal numbers of 0s and 1s, turn every 0 into -1 and look for sum 0. For a longest subarray store the FIRST index of each prefix; for a count store how many. Mixing these two up is the usual mistake.
- **2D inclusion-exclusion** — The rectangle sum is total minus the strip above, minus the strip to the left, plus the corner that was removed twice. Pad with a row and column of zeros. Draw it once by hand, then derive the formula instead of memorising it.
### Pattern
```python
def build_2d(grid):
    rows, cols = len(grid), len(grid[0])
    P = [[0] * (cols + 1) for _ in range(rows + 1)]
    for r in range(rows):
        for c in range(cols):
            P[r+1][c+1] = grid[r][c] + P[r][c+1] + P[r+1][c] - P[r][c]
    return P

def rect_sum(P, r1, c1, r2, c2):   # inclusive corners
    return P[r2+1][c2+1] - P[r1][c2+1] - P[r2+1][c1] + P[r1][c1]
```
### Solve
- 974 — Two prefixes with equal remainder make one valid subarray.
- 525 — You need the longest, so which index for each prefix should you keep?
- 304 — Build the padded table in the constructor and test a query touching row 0.
### Prove
- Q: How do you find the longest subarray with sum k rather than the number of them?
  A: Store the earliest index of each prefix sum and never overwrite it. At index j, look up `total - k`; the length is j minus that index. An earlier start always gives a longer subarray.
- Q: What if the matrix also gets updates between queries?
  A: Updating a prefix table costs O(rows × cols). Use a 2D Fenwick tree: update and query both take O(log rows × log cols). You will build a one-dimensional version on day 90.
### Read
- [USACO Guide: More on Prefix Sums](https://usaco.guide/silver/more-prefix-sums) — see the 2D section

## Day 7: Kadane and difference arrays
Goal: Find the best subarray in one pass and apply many range updates in O(1) each.
Time: 105 minutes
### Learn
- **Kadane as a decision** — At each element choose: extend the previous best run, or start fresh here. `best_here = max(x, best_here + x)`. This is your first dynamic programming state, "best answer ending exactly at i". Start with `nums[0]`, not 0, or an all-negative array gives a wrong answer.
- **Circular version** — A wrapping maximum is the total sum minus the MINIMUM subarray. The trap: if every number is negative, the minimum is the whole array and you would return an empty subarray, so return the normal Kadane result in that case.
- **Difference array** — It is the reverse of a prefix sum. To add v to `[l, r]`, do `diff[l] += v` and `diff[r+1] -= v`; a running sum at the end rebuilds the values. Use it when there are many range updates and one final read.
### Pattern
```python
def apply_ranges(n, updates):      # updates: (l, r, v), inclusive
    diff = [0] * (n + 1)
    for l, r, v in updates:
        diff[l] += v
        diff[r + 1] -= v
    out, running = [], 0
    for i in range(n):
        running += diff[i]
        out.append(running)
    return out
```
### Solve
- 53 — Write it, then change it to also return the start and end index.
- 918 — Maximum of (normal Kadane, total minus minimum). Handle all-negative.
- 1094 — Passengers leave AT the drop-off stop. Is the end inclusive or exclusive?
### Prove
- Q: Why is Kadane correct?
  A: The best subarray ending at i either contains only x or extends the best one ending at i-1. No other option exists, and using a worse previous run could never help. The answer is the maximum over all endings.
- Q: Difference array or segment tree?
  A: Difference array if all updates come first and you read at the end: O(1) per update, O(n) once. If reads and updates are mixed, use a Fenwick or segment tree with O(log n) for both.
### Read
- [cp-algorithms: maximum subarray](https://cp-algorithms.com/others/maximum_average_segment.html)
- [USACO Guide: More on Prefix Sums](https://usaco.guide/silver/more-prefix-sums) — difference arrays

## Day 8: Two pointers from both ends
Goal: Replace a nested loop with two pointers and prove no answer was skipped.
Time: 115 minutes
### Learn
- **Why moving a pointer is safe** — In a sorted array, if `a[l] + a[r]` is too small, then `a[l]` is too small with every remaining partner, because `a[r]` is the largest left. So l can be dropped forever. This elimination argument is what interviewers want, not "it just works".
- **Reducing 3Sum to 2Sum** — Fix one number, run two pointers on the rest: O(n^2). Skip duplicates in two places: for the fixed number, and for l and r after a hit. Stop early when the fixed number is above zero.
- **When to sort first** — Sorting costs n log n and destroys original positions. If the problem asks for indices, use a hash map or sort (value, index) pairs. Decide this before coding.
### Pattern
```python
def pair_with_sum(a, target):      # a is sorted
    l, r = 0, len(a) - 1
    while l < r:
        s = a[l] + a[r]
        if s == target:
            return l, r
        if s < target:
            l += 1                 # a[l] is hopeless with anyone left
        else:
            r -= 1                 # a[r] is hopeless with anyone left
    return None
```
### Solve
- 125 — Use `isalnum()` and move the pointers in place, without building a cleaned copy.
- 167 — State the elimination argument while you code.
- 15 — Get the duplicate skipping right on the first try. Test `[0,0,0,0]`.
### Prove
- Q: Prove two pointers cannot miss the pair in a sorted array.
  A: Suppose the answer is (i, j). One pointer reaches its target first, say l = i while r > j. The sum is then too large, so only r moves, until it reaches j. The other case is symmetric.
- Q: Can 3Sum be solved much faster than O(n^2)?
  A: No known algorithm is faster by a meaningful polynomial factor, and it is widely conjectured that none exists. So O(n^2) after sorting is the expected interview answer.
### Read
- [USACO Guide: Two Pointers](https://usaco.guide/silver/two-pointers)

## Day 9: Two pointers on harder shapes
Goal: Use elimination arguments on area, water and partition problems.
Time: 115 minutes
### Learn
- **Container with most water** — The shorter wall limits the area. Moving the taller wall inward can only shrink the width without raising the limit, so move the shorter one. Say this proof in two sentences.
- **Trapping rain water, three ways** — Water above i is `min(max_left, max_right) - height`. Do it with two arrays (O(n) space), two pointers (O(1) space) and, after day 19, a monotonic stack. With pointers, process the side with the smaller maximum, since its limit is already known.
- **Three-way partition** — Dutch national flag uses low, mid and high. After swapping with `high`, do NOT advance mid, because the value that arrived is unknown. After swapping with `low`, do advance. This partition also powers quicksort with many duplicates.
### Pattern
```python
def dutch_flag(a):                 # values 0, 1, 2
    low, mid, high = 0, 0, len(a) - 1
    while mid <= high:
        if a[mid] == 0:
            a[low], a[mid] = a[mid], a[low]
            low += 1; mid += 1
        elif a[mid] == 2:
            a[mid], a[high] = a[high], a[mid]
            high -= 1              # do not move mid: the new value is unseen
        else:
            mid += 1
```
### Solve
- 11 — Which pointer is safe to discard, and why?
- 75 — One pass with constant space. Write the invariant for all four regions.
- 42 — Solve with prefix maximums first, then compress to two pointers.
### Prove
- Q: In rain water, why can you settle the left cell when left_max < right_max?
  A: The true right maximum for that cell is at least the current right_max, so the minimum is left_max for certain. The water there is left_max minus height, whatever lies between.
- Q: Why does the Dutch flag loop use `mid <= high` and not `<`?
  A: The element at `high` has not been examined yet. With `<`, the last unknown element would be left unclassified.
### Read
- [Princeton Algorithms: Quicksort](https://algs4.cs.princeton.edu/23quicksort/) — 3-way partitioning

## Day 10: Matrices
Goal: Move around a grid in place without index errors.
Time: 105 minutes
### Learn
- **Rotate = transpose + reverse** — Swap `m[r][c]` with `m[c][r]` for c > r only, then reverse each row for a clockwise turn. Looping over all c swaps everything twice and does nothing. Work out the anticlockwise version yourself.
- **Spiral with four walls** — Keep top, bottom, left and right, and shrink a wall after each side. After the first two sides, check again that rows and columns remain, or a single row is printed twice. Test 1×n and n×1.
- **Use the matrix as its own notes** — For set matrix zeroes, the first row and first column can store the flags. Save separately whether they themselves contained a zero, and clear them last. This gives O(1) space.
### Pattern
```python
def spiral(m):
    out = []
    top, bottom, left, right = 0, len(m) - 1, 0, len(m[0]) - 1
    while top <= bottom and left <= right:
        out += m[top][left:right + 1]; top += 1
        for r in range(top, bottom + 1): out.append(m[r][right])
        right -= 1
        if top <= bottom:
            for c in range(right, left - 1, -1): out.append(m[bottom][c])
            bottom -= 1
        if left <= right:
            for r in range(bottom, top - 1, -1): out.append(m[r][left])
            left += 1
    return out
```
### Solve
- 48 — In place. Then write the 90 degrees anticlockwise version too.
- 54 — Write it with walls, then test one row, one column and 1×1.
- 73 — O(m+n) space first, then O(1).
### Prove
- Q: Why is `[[0] * 3] * 3` a bug?
  A: It repeats a reference to the same inner list, so writing one row changes all three. Use `[[0] * 3 for _ in range(3)]`.
- Q: Why might looping over rows first be faster than columns first?
  A: Memory next to each other is loaded together into the CPU cache. Row order reads neighbours; column order jumps. The effect is large in C or NumPy and smaller for Python lists, which hold references.
### Read
- [Python FAQ: multidimensional lists](https://docs.python.org/3/faq/programming.html#how-do-i-create-a-multidimensional-list)

## Day 11: String building and parsing
Goal: Parse messy text cleanly and never build strings in O(n^2).
Time: 100 minutes
### Learn
- **Strings cannot be changed** — Every `s += c` may copy the whole string. Collect pieces in a list and `"".join(parts)`. CPython sometimes optimises `+=`, but never rely on that in an interview.
- **Parsing as phases** — For atoi: skip spaces, read one sign, read digits, clamp. Write the phases as separate small loops sharing one index i, instead of one loop with many flags. Every `s[i]` needs an `i < len(s)` check before it.
- **Edge-case list** — Before running any string problem test: empty, one character, all the same, leading and trailing spaces, sign with no digits, and very long input. Interviewers score you on naming these without being asked.
### Pattern
```python
def runs(s):                       # "aaab" -> [("a", 3), ("b", 1)]
    out, i = [], 0
    while i < len(s):
        j = i
        while j < len(s) and s[j] == s[i]:
            j += 1
        out.append((s[i], j - i))
        i = j                      # jump to the next group
    return out
```
### Solve
- 14 — Compare column by column, stopping at the shortest word.
- 443 — Combine run grouping with a write pointer. Counts can have several digits.
- 8 — Write the phases separately. Test `"+-12"`, `"words 987"` and an overflow.
### Prove
- Q: What is the cost of joining n strings with total length L?
  A: O(L). `join` computes the final size once and copies each piece once. Repeated `+` may recopy everything built so far, giving O(n × L) in the worst case.
- Q: How do you check for 32-bit overflow before it happens?
  A: Before `result = result * 10 + digit`, check whether result is above `(LIMIT - digit) // 10`. Python integers never overflow, but interviewers expect you to respect the stated limit.
### Read
- [Python string methods](https://docs.python.org/3/library/stdtypes.html#string-methods)

## Day 12: Review and mock interview 1
Goal: Solve two unseen problems in 45 minutes while explaining your thinking.
Time: 120 minutes
### Learn
- **The seven interview steps** — Restate the problem, ask about limits and edge cases, give a brute force with its cost, find the wasted work, explain the better plan, code while talking, then test by hand. Give yourself a point for each step you really did.
- **Build an error log** — For every problem you failed or needed help with, write one line: the trigger I missed. For example "count subarrays + negatives = prefix map". Use the notes box on each day. This list is worth more than fifty extra problems.
### Solve
- redo 15 — From a blank file, 15 minutes, no hints.
- redo 128 — Explain the O(n) proof aloud.
- 36 — Unseen, 15 minutes. What is the key for each 3×3 box?
- 41 — Unseen and hard, 30 minutes. The answer is between 1 and n+1, so the array itself can be the hash map.
### Prove
- Q: How should you use the first five minutes of a coding interview?
  A: Restate the task, ask about input size, value range, duplicates, sorting and empty input, then walk through one example. This prevents solving the wrong problem and shows how you work.
- Q: What do you do when you are completely stuck?
  A: Say the brute force and its cost, point at the repeated work, then try tools in order: sort, hash map, two pointers, prefix sums, heap, binary search. Keep speaking so the interviewer can guide you.
### Read
- [Tech Interview Handbook: coding interview techniques](https://www.techinterviewhandbook.org/coding-interview-techniques/)
- [Tech Interview Handbook: scoring rubric](https://www.techinterviewhandbook.org/coding-interview-rubrics/)
