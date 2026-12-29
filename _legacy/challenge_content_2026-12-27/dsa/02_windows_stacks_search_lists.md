# Phase: Windows, Stacks, Binary Search and Linked Lists
Outcome: You recognise the seven most common interview patterns from the wording alone.

## Day 13: Fixed-size sliding window
Goal: Update a window in O(1) instead of recomputing it.
Time: 100 minutes
### Learn
- **Add one, remove one** — A window of size k changes by two elements per step, so keep running state (sum, counts) and update it. This turns O(n × k) into O(n). The element leaving is at index `right - k`.
- **Tracking matches** — For permutation checks, comparing two arrays of 26 per step is O(26n) and is fine. The faster way counts how many letters currently have the right count and updates it only when a letter crosses the required number.
- **Spotting it** — Words like "contiguous", "substring", "subarray of size k" and "every window" point here. If elements may be skipped, it is a subsequence problem and a window will not work.
### Pattern
```python
from collections import Counter

def find_anagrams(s, p):
    need, have, out = Counter(p), Counter(), []
    for right, ch in enumerate(s):
        have[ch] += 1
        if right >= len(p):
            left_ch = s[right - len(p)]
            have[left_ch] -= 1
            if have[left_ch] == 0:
                del have[left_ch]
        if have == need:
            out.append(right - len(p) + 1)
    return out
```
### Solve
- 643 — Warm-up. Compare sums and divide only once at the end.
- 567 — A permutation is just a window with the same counts.
- 438 — Same idea, returning every start. Then write the "matches" counter version.
### Prove
- Q: Why is comparing two Counters inside the loop still linear?
  A: There are at most 26 different letters, so each comparison is a constant. Total cost is O(26n), which is O(n). With an unlimited alphabet you would use the matches counter instead.
- Q: Substring, subarray and subsequence: what is the difference?
  A: A substring or subarray is contiguous. A subsequence keeps order but may skip items. A string has O(n^2) substrings and 2^n subsequences, which points to very different methods.
### Read
- [USACO Guide: Sliding Window](https://usaco.guide/gold/sliding-window)

## Day 14: Variable-size sliding window
Goal: Grow and shrink a window to find the longest or shortest valid one.
Time: 115 minutes
### Learn
- **Longest versus shortest** — Longest: expand right, and while the window is INVALID shrink left, then record. Shortest: expand right, and while the window is VALID record, then shrink left. Write both templates from memory; mixing them up is the main error.
- **Why nested loops are still O(n)** — Left only moves forward and can move at most n times in total. So the work is at most 2n steps. Be ready to explain this, since a `while` inside a `for` looks like n^2.
- **The replacement window** — In longest repeating character replacement, a window is valid when `length - max_count <= k`. You need not lower max_count when shrinking, because only a larger max_count can beat the best answer. Work through why.
### Pattern
```python
def longest_unique(s):
    last, left, best = {}, 0, 0
    for right, ch in enumerate(s):
        if ch in last and last[ch] >= left:   # repeat INSIDE the window
            left = last[ch] + 1
        last[ch] = right
        best = max(best, right - left + 1)
    return best
```
### Solve
- 3 — Do it with a set and while loop, then with last positions. Test `"abba"`.
- 209 — Shortest template. Why does it need positive numbers?
- 424 — What makes a window valid? Express it with one count.
### Prove
- Q: What property must a problem have for a sliding window to work?
  A: Validity must be monotonic: if a window is valid, every smaller window inside it is too (or the reverse). Then moving left never needs to be undone. Negative numbers usually break this for sums.
- Q: In "abba", why is the check `last[ch] >= left` needed?
  A: At the last "a", its earlier position 0 is already outside the window that starts at 2. Without the check, left would jump backwards to 1 and count an invalid window.
### Read
- [USACO Guide: Two Pointers](https://usaco.guide/silver/two-pointers)

## Day 15: Hard sliding windows
Goal: Write minimum window substring without bugs in 20 minutes.
Time: 120 minutes
### Learn
- **Need, have and missing** — Keep `need` counts and one integer `missing`: how many characters are still required. Lower it only when a character was truly needed (`need > 0`). A negative count means a surplus. One integer replaces comparing whole maps.
- **Shrink to the tightest window** — When `missing == 0`, move left past surplus characters (negative counts), record, then give up one needed character and continue. Store the best start and length, and slice once at the end rather than on every improvement.
- **At most K of something** — Fruit into baskets is "longest window with at most 2 distinct". Max consecutive ones is "at most k zeros". Learn to translate the story into this sentence; the code is then the same.
### Pattern
```python
from collections import Counter

def min_window(s, t):
    need, missing = Counter(t), len(t)
    left, best = 0, (float("inf"), 0)
    for right, ch in enumerate(s):
        if need[ch] > 0:
            missing -= 1
        need[ch] -= 1
        while missing == 0:
            best = min(best, (right - left + 1, left))
            need[s[left]] += 1
            if need[s[left]] > 0:
                missing += 1
            left += 1
    size, start = best
    return "" if size == float("inf") else s[start:start + size]
```
### Solve
- 1004 — Translate first: longest window with at most k zeros.
- 904 — Translate first: at most 2 distinct values.
- 76 — The classic hard one. Write it three times this week.
### Prove
- Q: Why use one `missing` integer instead of comparing maps?
  A: Comparing maps costs the size of the alphabet at every step. The integer changes only when a needed character enters or leaves, so validity is checked in O(1).
- Q: What is the complexity of minimum window substring?
  A: O(|s| + |t|) time, since each pointer crosses s once and t is counted once. Space is O(size of the alphabet) for the counts.
### Read
- [NeetCode practice list](https://neetcode.io/practice) — sliding window section

## Day 16: Counting windows with "at most"
Goal: Count subarrays with EXACTLY k of something.
Time: 100 minutes
### Learn
- **Exactly = atMost(k) − atMost(k−1)** — "Exactly k distinct" is not monotonic, so one window cannot count it. "At most k" is monotonic. Subtracting two easy counts gives the hard one. This trick turns several Hard problems into Medium.
- **Counting by right end** — When `[left..right]` is valid under "at most", every start from left to right works too, so add `right - left + 1`. Check this by hand on `[1,2,1]` with k = 2.
- **The alternative** — For "exactly k odd numbers", mapping odd to 1 and even to 0 makes it "subarray sum equals k", solved with a prefix map. Knowing two ways lets you answer the follow-up "can you do it differently?"
### Pattern
```python
from collections import defaultdict

def at_most_k_distinct(nums, k):
    count, left, total = defaultdict(int), 0, 0
    for right, x in enumerate(nums):
        count[x] += 1
        while len(count) > k:
            count[nums[left]] -= 1
            if count[nums[left]] == 0:
                del count[nums[left]]
            left += 1
        total += right - left + 1
    return total
# exactly k = at_most_k_distinct(nums, k) - at_most_k_distinct(nums, k - 1)
```
### Solve
- 1248 — Solve twice: at-most subtraction, and prefix map.
- 992 — Exactly k distinct. Reuse your at-most function.
- redo 76 — Blank file, 20 minutes.
### Prove
- Q: Why can't one window count subarrays with exactly k distinct values?
  A: For a fixed right end the valid starts form a range, not everything from left onward. One pointer cannot hold both ends of that range. Two at-most counts give both ends.
- Q: Why add `right - left + 1` each step?
  A: It counts valid subarrays that END at right. Each subarray has exactly one right end, so summing over right counts each one exactly once.
### Read
- [USACO Guide: Sliding Window](https://usaco.guide/gold/sliding-window)

## Day 17: Stacks
Goal: Use a stack when the most recent unfinished thing must be handled first.
Time: 95 minutes
### Learn
- **Last opened, first closed** — A stack stores work that is waiting for a partner. Brackets, nested calls and undo all follow this. In Python a list is the stack: `append` and `pop`. Check for an empty stack before every pop and again at the end.
- **Carry extra state in each entry** — Min stack stores the minimum so far beside each value, so popping restores the older minimum automatically. The idea "store what you need to undo" comes back in backtracking.
- **Evaluating postfix** — Numbers are pushed; an operator pops two. The first popped is the RIGHT operand. For division truncating toward zero use `int(a / b)`, because `//` rounds down: `-7 // 2` is -4, not -3.
### Pattern
```python
def is_valid(s):
    pairs, stack = {")": "(", "]": "[", "}": "{"}, []
    for ch in s:
        if ch in pairs:
            if not stack or stack.pop() != pairs[ch]:
                return False
        else:
            stack.append(ch)
    return not stack               # leftovers mean something was never closed
```
### Solve
- 20 — Test `"]"`, `"["` and `"([)]"`.
- 155 — All operations O(1). Then do it with one stack storing differences.
- 150 — Mind operand order and truncation.
### Prove
- Q: How would you build a queue from two stacks, and what does it cost?
  A: Push to an inbox. To pop, move everything to an outbox only when the outbox is empty. Each item moves once, so every operation is O(1) amortised.
- Q: Why is a list good as a stack but bad as a queue?
  A: The end of a list is O(1). `pop(0)` shifts every element, O(n). Use `collections.deque`, which is O(1) at both ends.
### Read
- [Python tutorial: lists as stacks and queues](https://docs.python.org/3/tutorial/datastructures.html#using-lists-as-stacks)

## Day 18: Stacks for nested structure
Goal: Parse nested input and arithmetic with operator priority.
Time: 115 minutes
### Learn
- **Save context, then restore** — For `3[a2[c]]`, on `[` push the string and number built so far and start clean; on `]` pop and combine. This is exactly what function calls do. After day 31, solve it with recursion as well and compare.
- **Operator priority** — For + and −, push the signed number. For × and ÷, combine immediately with the top of the stack. The answer is the sum of the stack. Process an operator when the NEXT one appears, so add a dummy operator at the end.
- **Splitting as a tool** — For Unix paths, `split("/")` yields empty strings and dots that you simply skip. Cleaning the input first often removes most of the branching.
### Pattern
```python
def decode(s):
    stack, cur, num = [], "", 0
    for ch in s:
        if ch.isdigit():
            num = num * 10 + int(ch)          # numbers can be longer than one digit
        elif ch == "[":
            stack.append((cur, num)); cur, num = "", 0
        elif ch == "]":
            prev, times = stack.pop()
            cur = prev + cur * times
        else:
            cur += ch
    return cur
```
### Solve
- 71 — Split, then use a stack. Test `"/../"` and `"/a//b/./c/"`.
- 394 — Test `"10[a]"` and nested groups.
- 227 — No `eval`. When do you apply the previous operator?
### Prove
- Q: How would you extend the calculator to support parentheses?
  A: On "(" push the current state, or recurse on the inner part. On ")" finish the inner value and hand it back as one number. The recursive version shares a single index over the string.
- Q: What is the relation between recursion and a stack?
  A: Each call pushes a frame with its local variables and return point. Any recursion can be rewritten with an explicit stack, which avoids Python's default recursion limit of 1000.
### Read
- [Crafting Interpreters: Parsing Expressions](https://craftinginterpreters.com/parsing-expressions.html) — how real languages do this

## Day 19: Monotonic stack
Goal: Find the next greater or smaller element for every position in O(n).
Time: 105 minutes
### Learn
- **What the stack holds** — It holds indices still waiting for their answer, in sorted order of value. When a bigger value arrives, it is the answer for everything smaller on the stack, so pop those and record. Then push the new index.
- **Choosing the direction** — Next GREATER needs a decreasing stack. Next SMALLER needs an increasing stack. Previous greater is what remains on top just before you push. One pass can give both sides. Make a table of the four cases in your notes.
- **Store indices, not values** — An index gives you the value and the distance; a value alone gives no distance. Decide between `<` and `<=` by asking how equal values should behave.
### Pattern
```python
def next_greater(nums):
    ans, stack = [-1] * len(nums), []         # stack of indices, values decreasing
    for i, x in enumerate(nums):
        while stack and nums[stack[-1]] < x:
            ans[stack.pop()] = x
        stack.append(i)
    return ans
```
### Solve
- 496 — Build the next-greater map for the larger array first.
- 739 — Record distances between indices.
- 901 — Online version: each stack entry carries the span it has absorbed.
### Prove
- Q: Why is a monotonic stack O(n)?
  A: Each index is pushed once and popped at most once. The inner while loop therefore runs at most n times over the whole scan, so the total is about 2n operations.
- Q: How do you handle a circular array for next greater element?
  A: Loop over `2n` positions with `i % n`, and push only during the first pass. The second pass gives elements near the end access to values at the start.
### Read
- [cp-algorithms: minimum stack and queue](https://cp-algorithms.com/data_structures/stack_queue_modification.html)

## Day 20: Monotonic stack for areas and contributions
Goal: Solve largest rectangle and count each element's contribution.
Time: 120 minutes
### Learn
- **Largest rectangle** — Each bar is the height of some rectangle that stretches until a shorter bar on each side. Pop when a shorter bar arrives: the popped bar's right limit is i, its left limit is the new stack top. A dummy bar of height 0 at the end flushes the stack.
- **From 1D to 2D** — Maximal rectangle treats every matrix row as the ground of a histogram: heights grow on "1" and reset on "0". Run the histogram algorithm once per row for O(rows × cols).
- **Contribution technique** — Instead of listing all subarrays, ask in how many of them element i is the minimum: (distance to the left smaller) × (distance to the right smaller). Use strict on one side and non-strict on the other, or equal values get counted twice.
### Pattern
```python
def largest_rectangle(heights):
    stack, best = [-1], 0                     # -1 is a wall on the left
    for i, h in enumerate(heights + [0]):     # 0 flushes everything
        while stack[-1] != -1 and heights[stack[-1]] >= h:
            height = heights[stack.pop()]
            best = max(best, height * (i - stack[-1] - 1))
        stack.append(i)
    return best
```
### Solve
- 84 — Draw the stack at each step for `[2,1,5,6,2,3]`.
- 85 — Reuse today's histogram function (84) once per row.
- 907 — Contribution technique. How do you avoid double counting equal values?
### Prove
- Q: When bar j is popped at i, why is the width `i - stack[-1] - 1`?
  A: Bar i is the first bar on the right that is not taller, and the new stack top is the first shorter bar on the left. Everything strictly between is at least as tall as j. With equal bars the earlier one gets too small a width, but the last equal bar gets the full one.
- Q: How does the contribution technique avoid O(n^2)?
  A: It swaps the order of counting. Rather than finding the minimum of each of n^2 subarrays, it counts for each of n elements the subarrays it controls, using boundaries found in O(n).
### Read
- [cp-algorithms: largest zero submatrix](https://cp-algorithms.com/dynamic_programming/zero_matrix.html)

## Day 21: Monotonic deque
Goal: Get the maximum or minimum of every window in O(n).
Time: 115 minutes
### Learn
- **Drop hopeless elements** — If a newer value is larger than an older one, the older can never be the maximum again: it is smaller and leaves sooner. So pop smaller values from the back. The front is always the maximum. Remove the front when its index leaves the window.
- **Two deques together** — For "longest subarray where max − min ≤ limit", keep one decreasing and one increasing deque in a variable window. Shrink left while the difference is too large.
- **Deque on prefix sums** — Shortest subarray with sum at least K and negative numbers allowed needs an increasing deque of prefix sums. Pop the front when it already gives a valid answer; pop the back when a newer, smaller prefix makes it useless.
### Pattern
```python
from collections import deque

def window_max(nums, k):
    dq, out = deque(), []                     # indices, values decreasing
    for i, x in enumerate(nums):
        while dq and nums[dq[-1]] <= x:
            dq.pop()
        dq.append(i)
        if dq[0] <= i - k:
            dq.popleft()
        if i >= k - 1:
            out.append(nums[dq[0]])
    return out
```
### Solve
- 239 — Brute force first, then the deque. Come back for the heap version after day 41.
- 1438 — Two deques and one variable window.
- 862 — Hard. Why can a front prefix be thrown away after it is used once?
### Prove
- Q: Sliding window maximum: heap or deque?
  A: A heap with lazy deletion takes O(n log n) and is simpler to explain. The deque takes O(n), because each index enters and leaves once. Offer the heap first, then improve.
- Q: Why must the deque hold indices?
  A: You need to know when the front leaves the window. A value alone cannot tell you its position, and duplicates would be ambiguous.
### Read
- [cp-algorithms: minimum in a sliding window](https://cp-algorithms.com/data_structures/stack_queue_modification.html)

## Day 22: Binary search done right
Goal: Write one boundary template that never loops forever and never misses by one.
Time: 100 minutes
### Learn
- **Search for a boundary** — Think of a list of False, False, True, True and find the first True. "First index with value ≥ target" is this question. With `lo, hi = 0, n`, `while lo < hi`, and `hi = mid` or `lo = mid + 1`, the loop always ends with lo == hi on the boundary.
- **Why loops hang** — If you write `lo = mid` with a mid that rounds down, two elements left means mid == lo and nothing changes. Either use `mid + 1` or round up. Trace the two-element case by hand every time.
- **bisect in Python** — `bisect_left` gives the first position ≥ x and `bisect_right` the first > x. The count of x is the difference. `key=` works since Python 3.10. Be able to write both by hand as well.
### Pattern
```python
def first_true(lo, hi, ok):
    """Smallest x in [lo, hi) with ok(x) True; returns hi if there is none."""
    while lo < hi:
        mid = (lo + hi) // 2
        if ok(mid):
            hi = mid                          # mid may be the answer, keep it
        else:
            lo = mid + 1                      # mid is not the answer, drop it
    return lo
```
### Solve
- 704 — Use the boundary template, then check the found position.
- 35 — This is exactly `bisect_left`.
- 34 — Two boundary searches: first ≥ target and first > target.
### Prove
- Q: What does binary search really need, a sorted array?
  A: It needs a yes/no condition that switches only once over the search range. A sorted array is one example. This is why it also works on answers, rotated arrays and peaks.
- Q: Why do some languages use `lo + (hi - lo) / 2`?
  A: `lo + hi` can overflow a 32-bit integer. Python integers do not overflow, so it is not needed here, but mentioning it shows you know the issue.
### Read
- [bisect module](https://docs.python.org/3/library/bisect.html)
- [USACO Guide: Binary Search](https://usaco.guide/silver/binary-search)

## Day 23: Binary search on rotated and peaked arrays
Goal: Decide which half to discard when the array is not fully sorted.
Time: 105 minutes
### Learn
- **One half is always sorted** — Cut a rotated array anywhere and at least one side is in order. Compare `nums[lo]` with `nums[mid]` to find it, check whether the target lies inside that sorted range, and otherwise go to the other side.
- **Compare with the right end** — For the minimum, compare `nums[mid]` with `nums[hi]`: if larger, the minimum is to the right. Comparing with `nums[lo]` fails when the array is not rotated. Try it to see the bug.
- **Climb the slope** — For a peak, if `nums[mid] < nums[mid + 1]` a peak must exist to the right, because the values rise and the edge counts as minus infinity. No sorting is needed at all. With duplicates in a rotated array the worst case becomes O(n).
### Pattern
```python
def search_rotated(nums, target):
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if nums[mid] == target:
            return mid
        if nums[lo] <= nums[mid]:             # left half is sorted
            if nums[lo] <= target < nums[mid]:
                hi = mid - 1
            else:
                lo = mid + 1
        else:                                 # right half is sorted
            if nums[mid] < target <= nums[hi]:
                lo = mid + 1
            else:
                hi = mid - 1
    return -1
```
### Solve
- 153 — Compare with the right end. Test an array that is not rotated.
- 33 — Find the sorted half first, then test the range.
- 162 — Give the argument that a peak must exist on the side you keep.
### Prove
- Q: Why does search in a rotated array with duplicates degrade to O(n)?
  A: When `nums[lo] == nums[mid] == nums[hi]`, you cannot tell which half is sorted. All you can do is move both ends by one, so an array of nearly all equal values takes linear time.
- Q: Why does find-peak work without a sorted array?
  A: Moving toward the higher neighbour always leaves a peak on that side: the values either keep rising to the edge, which counts as a peak, or turn down somewhere. The condition is about slope, not order.
### Read
- [USACO Guide: Binary Search](https://usaco.guide/silver/binary-search)

## Day 24: Binary search on the answer
Goal: Spot "minimise the maximum" problems and solve them by guessing the answer.
Time: 115 minutes
### Learn
- **Turn finding into checking** — If speed 7 works, then speed 8 works too. So the answers form No, No, Yes, Yes, and you binary search the first Yes. You only write `can_do(x)`, usually an easy greedy loop.
- **Setting the range** — The low end is the smallest value that could possibly work (for ship capacity, the heaviest item). The high end is a value that surely works (the total). A wrong low end is the most common bug, because the greedy check then breaks.
- **Trigger phrases** — "Minimum speed", "smallest capacity", "split into k parts and minimise the largest", "maximise the minimum distance". Total cost is O(n log range), so a range of 10^9 costs only about 30 checks.
### Pattern
```python
def min_capacity(weights, days):
    def can_ship(cap):
        used, load = 1, 0
        for w in weights:
            if load + w > cap:
                used += 1; load = 0
            load += w
        return used <= days
    lo, hi = max(weights), sum(weights)
    while lo < hi:
        mid = (lo + hi) // 2
        if can_ship(mid): hi = mid
        else: lo = mid + 1
    return lo
```
### Solve
- 875 — Use `-(-p // k)` or `(p + k - 1) // k` for ceiling division.
- 1011 — What is the smallest capacity that can carry every single item?
- 410 — The same code as 1011. Notice that and say it.
### Prove
- Q: How do you justify binary searching on the answer?
  A: Show monotonicity: if capacity c works, any larger capacity works with the same plan. So feasibility switches from False to True exactly once, and that switch point is the answer.
- Q: Why is the greedy check correct for splitting into parts?
  A: Filling each part as much as possible never uses more parts than another valid plan, since stopping early only pushes more work to later parts. So it yields the minimum number of parts for that limit.
### Read
- [USACO Guide: Binary Search on the Answer](https://usaco.guide/silver/binary-search)

## Day 25: Binary search, the hard ones
Goal: Explain the median of two sorted arrays clearly.
Time: 120 minutes
### Learn
- **Partition, do not merge** — The median splits all numbers into two halves of equal size. Choose i items from A, which forces j = half − i from B. The cut is right when `A[i-1] <= B[j]` and `B[j-1] <= A[i]`. Binary search i on the shorter array for O(log min(m, n)).
- **Infinity guards** — Use minus and plus infinity for values outside the arrays, so a cut at the very start or end needs no special case. This removes most of the failing tests.
- **2D as 1D** — If each row starts after the previous one ends, treat the matrix as one list with `r, c = divmod(mid, cols)`. If only rows and columns are sorted, start at the top-right corner instead: each comparison removes a row or a column.
### Pattern
```python
def median_sorted(a, b):
    if len(a) > len(b): a, b = b, a
    total, half = len(a) + len(b), (len(a) + len(b) + 1) // 2
    lo, hi = 0, len(a)
    while True:
        i = (lo + hi) // 2; j = half - i
        a_left  = a[i-1] if i > 0 else float("-inf")
        a_right = a[i]   if i < len(a) else float("inf")
        b_left  = b[j-1] if j > 0 else float("-inf")
        b_right = b[j]   if j < len(b) else float("inf")
        if a_left <= b_right and b_left <= a_right:
            if total % 2: return max(a_left, b_left)
            return (max(a_left, b_left) + min(a_right, b_right)) / 2
        if a_left > b_right: hi = i - 1
        else: lo = i + 1
```
### Solve
- 74 — One binary search over rows × cols positions.
- 981 — Timestamps arrive in order, so each key's list is already sorted.
- 4 — First write the O(m+n) merge, then the partition version.
### Prove
- Q: Why binary search on the shorter array in the median problem?
  A: It keeps j = half − i inside valid bounds and gives the better cost, O(log min(m, n)). Searching the longer array could make j negative.
- Q: How do you search a matrix where only rows and columns are sorted?
  A: Start at the top-right. If the value is too large, the whole column below is too, so move left. If too small, the row to the left is too, so move down. That is O(rows + cols).
### Read
- [bisect recipes](https://docs.python.org/3/library/bisect.html#searching-sorted-lists)

## Day 26: Linked lists
Goal: Rewire pointers safely and reverse a list without thinking.
Time: 95 minutes
### Learn
- **Save before you cut** — Reversal needs three names: prev, cur, next. Save `cur.next` first, or you lose the rest of the list. Draw boxes and arrows for three nodes and practise until you can write it in one minute.
- **Dummy head** — Create a fake node before the real head whenever the head may change or be deleted. Return `dummy.next`. This removes the special case for the first node in merge, delete and partition problems.
- **Fast and slow** — Fast moves two steps, slow moves one. If there is a cycle they must meet, because the gap shrinks by one each step. Without a cycle, fast reaches the end while slow is in the middle.
### Pattern
```python
def reverse(head):
    prev, cur = None, head
    while cur:
        nxt = cur.next                        # 1 save
        cur.next = prev                       # 2 flip
        prev, cur = cur, nxt                  # 3 advance
    return prev
```
### Solve
- 206 — Iterative now; add the recursive one after day 31. Which one uses O(n) stack space?
- 21 — Dummy head, and attach the leftover list in one step.
- 141 — Check `fast and fast.next` in the right order.
### Prove
- Q: Why must fast and slow meet inside a cycle?
  A: Once both are inside, the distance from fast to slow drops by exactly one per step. It therefore reaches zero and cannot jump over.
- Q: When is a linked list better than an array in practice?
  A: When you insert or remove at a position you already hold a reference to, as in an LRU cache. Otherwise arrays usually win, because their memory is contiguous and friendly to the CPU cache.
### Read
- [VisuAlgo: Linked List](https://visualgo.net/en/list)

## Day 27: Linked list combinations
Goal: Build bigger operations from find-middle, reverse and merge.
Time: 105 minutes
### Learn
- **Compose small helpers** — Reorder list = find the middle, reverse the second half, weave the two. Write the helpers as separate functions. Interviewers prefer three clean functions to one long loop.
- **Cut the list** — After finding the middle, set `slow.next = None`. If you forget, the reversed half still points into the first half and you create a cycle and an endless loop. Print at most 20 nodes while debugging.
- **Gap of n** — To remove the nth from the end in one pass, move fast n steps ahead, then move both until fast is at the last node. Start slow at the dummy so that you stop just BEFORE the node to delete.
### Pattern
```python
def middle(head):                 # first middle for even length
    slow, fast = head, head.next
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
    return slow

def split(head):
    mid = middle(head)
    second, mid.next = mid.next, None         # cut, or you get a cycle
    return head, second
```
### Solve
- 19 — One pass with a dummy. Test removing the head itself.
- 2 — Loop while either list OR the carry remains.
- 143 — Three helpers. Verify with both even and odd lengths.
### Prove
- Q: How do you check whether a linked list is a palindrome in O(1) space?
  A: Find the middle, reverse the second half, compare the halves node by node, then reverse it back to restore the input. O(n) time. Mention the restore step, since callers may not expect changes.
- Q: Why is a dummy node worth using?
  A: It guarantees that every real node has a predecessor, so inserting or deleting the head uses the same code as any other node. Fewer branches means fewer bugs.
### Read
- [VisuAlgo: Linked List](https://visualgo.net/en/list)

## Day 28: Cycles and copying
Goal: Find where a cycle starts and copy a structure that points anywhere.
Time: 110 minutes
### Learn
- **Floyd phase two** — After the meeting, restart one pointer at the head and move both one step at a time. They meet at the cycle entrance. Derive it: slow walked a+b, fast walked 2(a+b), the difference is whole loops, so a equals the rest of the loop.
- **An array can be a linked list** — In find the duplicate number, treat `i -> nums[i]` as a next pointer. A repeated value means two arrows into the same node, which is a cycle entrance. That gives O(1) space without changing the array.
- **Copy with a map** — For random pointers, keep `old -> new` in a dict and do two passes. The O(1) version weaves each copy right after its original. The same map idea copies graphs on day 55.
### Pattern
```python
def cycle_start(head):
    slow = fast = head
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
        if slow is fast:
            slow = head
            while slow is not fast:
                slow, fast = slow.next, fast.next
            return slow
    return None
```
### Solve
- 142 — Be able to derive why the two pointers meet at the entrance.
- 287 — No changes to the array, O(1) space. Also solve it by binary search on the value.
- 138 — Map version first, then weaving.
### Prove
- Q: Prove that phase two finds the cycle entrance.
  A: Let a be the distance to the entrance, b from the entrance to the meeting point, c the loop length. 2(a+b) − (a+b) = kc, so a = kc − b. Walking a steps from the meeting point lands on the entrance.
- Q: Why use `is` rather than `==` for nodes?
  A: You are asking whether they are the same object, not whether their values match. Two different nodes can hold equal values, and `==` may be overridden.
### Read
- [cp-algorithms: tortoise and hare](https://cp-algorithms.com/others/tortoise_and_hare.html)

## Day 29: LRU cache and partial reversal
Goal: Build an LRU cache from scratch, the most asked design-coding question.
Time: 120 minutes
### Learn
- **Two structures, one job each** — The dict finds a node in O(1). The doubly linked list keeps the usage order and removes a node in O(1). Neither can do both. Fake head and tail nodes remove every None check.
- **Store the key in the node** — When you evict the oldest node, you must also delete its dict entry, so the node must know its own key. Forgetting this is the classic bug. Then write the `OrderedDict` version with `move_to_end` in ten lines.
- **Reversing a part** — For positions m to n, stop at the node before m, then repeatedly move the next node to the front of the section. For groups of k, check first that k nodes really remain.
### Pattern
```python
class Node:
    __slots__ = ("key", "val", "prev", "next")
    def __init__(self, key=0, val=0):
        self.key, self.val, self.prev, self.next = key, val, None, None

class LRUCache:
    def __init__(self, capacity):
        self.cap, self.map = capacity, {}
        self.head, self.tail = Node(), Node() # head side = oldest
        self.head.next, self.tail.prev = self.tail, self.head
    def _remove(self, n):
        n.prev.next, n.next.prev = n.next, n.prev
    def _add(self, n):
        p = self.tail.prev
        p.next = self.tail.prev = n
        n.prev, n.next = p, self.tail
    def get(self, key):
        if key not in self.map: return -1
        n = self.map[key]; self._remove(n); self._add(n)
        return n.val
    def put(self, key, val):
        if key in self.map: self._remove(self.map[key])
        n = self.map[key] = Node(key, val); self._add(n)
        if len(self.map) > self.cap:
            old = self.head.next
            self._remove(old); del self.map[old.key]
```
### Solve
- 146 — Write it from memory in under 20 minutes. Repeat tomorrow.
- 92 — Dummy head, one pass.
- 25 — Hard. Reuse your reverse helper and count k nodes first.
### Prove
- Q: How would you make this LRU cache thread-safe?
  A: The simplest way is one lock around get and put, since even get changes the order. To reduce waiting, split keys into several shards by hash, each with its own lock and list, accepting approximate LRU overall.
- Q: LRU or LFU: when is each better?
  A: LRU suits recent-use patterns and adapts quickly, but one large scan can flush it. LFU keeps items that are popular over time, but old favourites can stay too long unless counts decay.
### Read
- [functools.lru_cache](https://docs.python.org/3/library/functools.html#functools.lru_cache)
- [OrderedDict recipes](https://docs.python.org/3/library/collections.html#ordereddict-examples-and-recipes)

## Day 30: Review and mock interview 2
Goal: Name the pattern within two minutes of reading a problem.
Time: 120 minutes
### Learn
- **Pattern triggers** — Write a one-page table from memory: phrase to pattern. "Contiguous + longest" is a window, "next greater" is a monotonic stack, "minimise the maximum" is binary search on the answer, "k-th" is a heap or quickselect. Compare it with your notes.
- **Talk while coding** — Record yourself on your phone during one problem. Listen for silences longer than 20 seconds and for code written before the plan was explained. Fix one habit per mock.
### Solve
- redo 84 — 20 minutes, explaining the width formula.
- redo 33 — 15 minutes, no bugs on two-element arrays.
- 402 — Unseen, 20 minutes. Which digit do you want to remove first?
- 658 — Unseen, 20 minutes. Can you binary search the START of the window?
### Prove
- Q: How do you decide between a sliding window and prefix sums plus a map?
  A: Use a window if growing always moves the measure one way, as with positive numbers or distinct counts. Use prefix sums with a map when values can be negative or you need an exact sum.
- Q: You finished with ten minutes left. What do you do?
  A: Walk through a small example by hand, test empty and single inputs, state time and space, then offer one improvement or trade-off. Do not sit in silence or start a rewrite.
### Read
- [Tech Interview Handbook: coding interview techniques](https://www.techinterviewhandbook.org/coding-interview-techniques/)
