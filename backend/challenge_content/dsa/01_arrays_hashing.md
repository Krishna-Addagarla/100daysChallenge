# Phase: Arrays, Hashing and Prefix Tricks
Outcome: You read constraints, predict the required complexity, and solve array problems without nested loops.

## Day 1: Complexity and what Python really costs
Goal: Look at the constraints of a problem and know which time complexity will pass before writing code.
Time: 100 minutes
### Learn
- **What Big-O means** — Big-O says how much more work your code does when the input gets bigger. For example, one loop over a list of 10 items takes 10 steps, and over 1,000 items it takes 1,000 steps.
  Word: n — the size of the input, such as the number of items in a list
  Word: O(n) — said "oh of n": the work grows at the same speed as the input
  - What each of these looks like in code: `O(1)`, `O(log n)`, `O(n)`, `O(n log n)`, `O(n^2)`, `O(2^n)`
  - Why a loop inside a loop is `O(n^2)`
  - Why trying every selection of n items is `O(2^n)`: each item is taken or left out, so 3 items give 2 × 2 × 2 = 8 selections
  - Why we drop fixed numbers and smaller parts: `2n + 5` is written `O(n)`
  Learn: [Big-O Notation, for coding interviews (NeetCode, video)](https://www.youtube.com/watch?v=BgLTDT03QtU) — watch from the start and stop after `O(2^n)`
  Done: you can look at a function with one loop, and one with a loop inside a loop, and say the Big-O of each and why.
- **Constraints tell you the algorithm** — Every LeetCode problem says how big the input can get. That number tells you which solutions are fast enough before you write any code.
  Word: constraints — the limits at the bottom of a problem, such as `1 <= nums.length <= 10^5`, which means up to 100,000 items
  - The rule of thumb: Python does about 10 million simple steps per second
  - How to test an idea: put the biggest n into it and count the steps. A loop inside a loop with n = 100,000 is 10,000,000,000 steps, so it is too slow
  - What usually passes: n up to 20 allows `O(2^n)`, up to 5,000 allows `O(n^2)`, up to 100,000 needs `O(n log n)` or `O(n)`
  Learn: [Time Complexity (USACO Guide)](https://usaco.guide/bronze/time-comp) — read "Common Complexities and Constraints". Its limits are for C++, which is faster, so expect less from Python
  Done: for a problem with n up to 100,000, you can say why two nested loops fail and name two speeds that pass.
- **Hidden costs in Python** — Some short Python expressions secretly run a whole loop. Used inside your own loop, they turn `O(n)` into `O(n^2)`.
  Word: set — a collection that finds a value at once instead of checking items one by one
  Word: deque — a list that is fast at both ends: `from collections import deque`
  - Why `x in my_list` is slow and `x in my_set` is fast
  - Why `insert(0, x)` and `pop(0)` are slow, and why `append(x)` and `pop()` are fast
  - Why a slice such as `nums[1:]` costs time: it copies the items
  - Why building a string with `s += c` in a loop can be slow, and how `"".join(parts)` avoids it
  Learn: [Performance of Python Types (Bradfield)](https://bradfieldcs.com/algos/analysis/performance-of-python-types/) — read the parts on lists and dictionaries. A set works like a dictionary here
  Done: you can explain why `for x in a: if x in b` is slow when `b` is a list, and fix it with one line.
- **Amortised and space cost** — Interviewers ask for two numbers: how much time your code takes and how much extra memory it needs. "Amortised" is a word about time that you need for Python lists.
  Word: amortised — the average cost per action over many actions, even if one of them is slow now and then
  Word: space — the extra memory your code uses, not counting the input
  - What Python does when a list runs out of room, and why `append` is still `O(1)` on average
  - Extra space of common choices: a few variables are `O(1)`, a set that may hold every item is `O(n)`
  - Why a function that calls itself n levels deep uses `O(n)` space
  Learn: [Dynamic Array Amortized Analysis (Interview Cake)](https://www.interviewcake.com/concept/java/dynamic-array-amortized-analysis) — short page. "Dynamic array" is the general name for what Python calls a list
  Done: you can explain with an everyday example why `append` is `O(1)` on average, and give the time and space of finding duplicates with a set.
### Pattern
```python
# The single-pass "have I seen what I need?" pattern
def two_sum(nums, target):
    seen = {}                      # value -> index
    for i, x in enumerate(nums):
        if target - x in seen:     # check first, so x can't pair with itself
            return [seen[target - x], i]
        seen[x] = i
    return []
```
**The idea:** don't compare every pair. Remember the numbers you have passed, and for each new number ask whether its partner was already there.

With `nums = [3, 8, 5, 4]` and `target = 9`:

| x | Partner needed | Already seen? | What happens |
|---|---|---|---|
| 3 | 6 | No | Remember 3 |
| 8 | 1 | No | Remember 8 |
| 5 | 4 | No | Remember 5 |
| 4 | 5 | Yes, at index 2 | Return `[2, 3]` |
### Solve
- 217 — Solve it twice. First sort the list, so equal numbers end up next to each other. Then use a set: if the number is already in it, you found a duplicate. Compare the time and space of both.
  Asks: does any number appear more than once? `[1, 2, 3, 1]` gives True, `[1, 2, 3]` gives False.
- 242 — Count how often each letter appears in both words and compare the counts. Do it with a dictionary first, then with `Counter` from `collections`.
  Asks: do two words use exactly the same letters, the same number of times? "listen" and "silent" give True.
- 1 — For each number, only one other number can complete the pair: `target - x`. Write today's pattern from memory.
  Asks: find the positions of the two numbers that add up to the target. `[2, 7, 11, 15]` with target 9 gives `[0, 1]`.
### Prove
- Q: Why is appending to a Python list O(1) when the list sometimes has to be copied?
  A: Copies are rare, and they get rarer as the list grows, because each new space is bigger than the last. Adding n items costs O(n) in total, so the average is O(1) per append. That average is called amortised cost. A single append can still be slow.
- Q: When does a dictionary lookup stop being O(1)?
  A: When many keys land in the same place (a "collision"), Python has to check them one by one, which moves towards O(n). This is rare. Also, Python must read the whole key to calculate its place, so a string key of length k costs O(k).
### Read
- [Time complexity of built-in types (Python docs)](https://docs.python.org/3/builtins/time-complexity.html) — the official table with the cost of every list, dictionary, set and string action. Keep it open this week
- [NeetCode roadmap](https://neetcode.io/roadmap) — free video explanations by topic. Use one only after 30 minutes stuck
- [Big-O: How Code Slows as Data Grows](https://nedbatchelder.com/text/bigo) — a friendly article, if you prefer reading to video

## Day 2: In-place array work with a write pointer
Goal: Change a list without building a second one, by keeping a read position and a write position. The extra space stays O(1).
Time: 100 minutes
### Learn
- **Read pointer and write pointer** — Some problems ask you to remove items from a list without making a second list. Use two positions in the same list: one reads every item, the other marks where the next kept item goes.
  Word: pointer — here, a variable that holds a position (index) in a list
  Word: in place — changing the list you were given, with only `O(1)` extra space
  Word: invariant — a fact that stays true on every turn of a loop
  - Why `read` moves on every turn, but `write` only after an item is kept
  - The invariant: `nums[:write]` is always the answer so far. Say it aloud before you code
  - Why you never overwrite an item you still need: `write` is never ahead of `read`
  - What you return: the number of kept items, which is the final value of `write`
  Learn: [Remove Element, Leetcode 27 (NeetCode, video)](https://www.youtube.com/watch?v=Pcd1ii9P9ZI) — watch "Drawing Explanation". It is an easier problem of the same kind
  Done: you can remove the zeros from `[0, 1, 0, 3, 12]` on paper, noting `read` and `write` at every step, and end with `write = 3`.
- **Fill from the back** — To merge two sorted lists when the first one has free places at its end, write the largest numbers first, from the back. Starting at the front would overwrite numbers you have not used yet.
  Word: merge — join two sorted lists into one sorted list
  - What goes wrong from the front: with `[2, 5, 9, 0, 0, 0]` and `[1, 3, 4]`, writing the 1 first destroys the 2
  - The three positions you need: the last real number of list 1, the last number of list 2, and the last free place
  - What happens at each step: compare the two numbers you point at and write the bigger one at the back
  - Why this is safe: the place you write to is always free, or its number has already been moved
  Learn: [Merge Sorted Array, Leetcode 88 (NeetCode, video)](https://www.youtube.com/watch?v=P1Ic85RarKY) — watch "Drawing explanation" and stop before "Coding solution", because you solve this problem today
  Done: you can draw all six steps for the two lists above and reach `[1, 2, 3, 4, 5, 9]`.
- **Rotation by reversal** — Rotating a list by k moves its last k items to the front: `[1, 2, 3, 4, 5]` rotated by 2 is `[4, 5, 1, 2, 3]`. Three reversals do this in `O(1)` extra space.
  Word: caller — the code that called your function. On LeetCode, that is the tester
  - The three reversals: the whole list, then the first k items, then the rest. Here: `[5, 4, 3, 2, 1]`, `[4, 5, 3, 2, 1]`, `[4, 5, 1, 2, 3]`
  - Why you start with `k %= n`: `%` gives the rest of a division, and rotating 5 items by 7 is like rotating by 2
  - How to reverse in place: swap the two outer items, then move both positions inwards
  - A trap: `nums = nums[::-1]` makes a new list that only your function sees. `nums[:] = nums[::-1]` changes the caller's list
  Learn: [Rotate Array, Leetcode 189 (NeetCode, video)](https://www.youtube.com/watch?v=BHr381Guz3Y) — watch "Drawing Explanation". For the trap, see the article under Read
  Done: you can rotate `[1, 2, 3, 4, 5]` by 3 on paper with three reversals and get `[3, 4, 5, 1, 2]`.
### Pattern
```python
# Keep only some items, in place. `keep` is a function that answers True or False.
def keep_if(nums, keep):
    write = 0                      # where the next kept item goes
    for read in range(len(nums)):
        if keep(nums[read]):
            nums[write] = nums[read]
            write += 1             # move on only after keeping something
    return write                   # nums[:write] is the answer
```
**The idea:** `read` looks at everything. `write` only moves when something is worth keeping, so the kept items collect at the front.

With `nums = [3, 2, 2, 3, 4]`, keeping everything except 3. You would call it with `keep_if(nums, lambda x: x != 3)`, where `lambda` is a short way to write a small function:

| read | Number | Keep it? | write afterwards | List afterwards |
|---|---|---|---|---|
| 0 | 3 | No | 0 | `[3, 2, 2, 3, 4]` |
| 1 | 2 | Yes | 1 | `[2, 2, 2, 3, 4]` |
| 2 | 2 | Yes | 2 | `[2, 2, 2, 3, 4]` |
| 3 | 3 | No | 2 | `[2, 2, 2, 3, 4]` |
| 4 | 4 | Yes | 3 | `[2, 2, 4, 3, 4]` |

It returns 3, so the answer is the first three items: `[2, 2, 4]`. What stands after them doesn't matter.
### Solve
- 26 — The first number is always kept, so `write` can start at 1. Compare each later number with the last number you KEPT, not with the last one you read. This habit also works in harder versions of the problem.
  Asks: a sorted list has repeated numbers. Move one of each to the front, in order, and return how many there are. `[1, 1, 2, 5, 5]` gives 3, and the list now starts with 1, 2, 5.
- 88 — Write from the back, largest number first. Then ask yourself: when one of the two lists is finished, for which one is there nothing left to do, and why?
  Asks: merge a sorted list into another sorted list that has free places at its end. `[1, 4, 0, 0]` with 2 real numbers, and `[2, 3]`, gives `[1, 2, 3, 4]`.
- 189 — First solve it with a second list: the item at position `i` goes to position `(i + k) % n`. Then solve it again with three reversals and no second list.
  Asks: move every item k places to the right. Items that fall off the end come back at the front. `[10, 20, 30, 40]` with k = 1 gives `[40, 10, 20, 30]`.
### Prove
- Q: What is a loop invariant, and what is it in the write-pointer pattern?
  A: It is a statement that is true before and after every turn of the loop. Here it says: `nums[:write]` holds exactly the items to keep from the part already read, in their original order. When the loop ends, everything has been read, so `nums[:write]` is the complete answer. That is how the invariant proves that the code is right.
- Q: Why does `nums = sorted(nums)` fail on an in-place problem?
  A: `sorted` creates a new list, and the assignment only makes your own variable point at it. The caller still holds the old, unsorted list. Use `nums.sort()` or `nums[:] = sorted(nums)`, because both change the list that the caller has.
### Read
- [Python Tutor](https://pythontutor.com/) — paste your code and watch the positions move, one line at a time
- [Facts and myths about Python names and values](https://nedbatchelder.com/text/names) — read "Assignment" to see why `nums = ...` does not change the caller's list

## Day 3: Hash maps as an index
Goal: Turn "find what matches" problems into O(n) by choosing the right dictionary key.
Time: 110 minutes
### Learn
- **Designing the key** — To group things that belong together, give each one a label that is the same for the whole group and different for everyone else. Use that label as the dictionary key. "eat" and "tea" both become "aet" when you sort their letters.
  Word: hash map — the general name for what Python calls a dictionary: it finds a value at once from its key
  Word: anagrams — words made of exactly the same letters, such as "eat" and "tea"
  Word: tuple — a list that cannot be changed, written with round brackets: `(1, 0, 2)`
  - The question to ask: what is identical for all members and different for everyone else?
  - Key 1 for anagrams: the sorted letters, `"".join(sorted(word))`. For k letters this costs `O(k log k)`
  - Key 2: a tuple of 26 counts, one for each letter from a to z. This costs `O(k)`
  Learn: [Group Anagrams, Leetcode 49 (NeetCode, video)](https://www.youtube.com/watch?v=vzdNOK2oB2E) — watch "Drawing solution" and stop before "Coding solution"
  Done: you can invent a key for two new groups: numbers with the same digits (112 and 211), and words of the same length.
- **What can be a key** — Python calculates a number from the key, called its hash, and the hash decides where the entry is stored. So a key must never change. If it did, Python would look in the wrong place and never find the entry again.
  Word: hash — a number that Python calculates from a value. Equal values always get the same number
  Word: hashable — allowed as a dictionary key, because its hash never changes
  - What works: numbers, strings, tuples of these, and `frozenset`, which is a set that cannot be changed
  - What doesn't: lists, sets and dictionaries. Python stops with an error that says "unhashable type"
  - How to use a list as a key: turn it into a tuple first, with `tuple(my_list)`
  - Why `(1, [2])` still fails: there is a list inside the tuple
  Learn: [Why must dictionary keys be immutable? (Python docs)](https://docs.python.org/3/faq/design.html#why-must-dictionary-keys-be-immutable) — read the first two paragraphs. "Immutable" means that it cannot be changed
  Done: you can say which of these work as a key, and why: `"ab"`, `(1, 2)`, `[1, 2]`, `{1, 2}`, `(1, [2])`. Then try each one in Python.
- **Start only at the beginning of a run** — A run is a row of numbers that follow each other, such as 3, 4, 5. To find the longest run in an unsorted list, put the numbers in a set and count upwards, but only from numbers that start a run.
  - When `x` starts a run: when `x - 1` is not in the set
  - Why this is `O(n)` even with a loop inside a loop: each number is counted in one run only
  - A trap: loop over the set, not over the list. If the list holds the number 1 many times, every repeated 1 counts the whole run again
  - Try it: remove the start check and time both versions on the numbers 1 to 5,000. That is 5,000 counting steps against 12,502,500
  Learn: [Longest Consecutive Sequence, Leetcode 128 (NeetCode, video)](https://www.youtube.com/watch?v=P6RZZMu_maU) — watch "Conceptual optimal solution" and stop before the coding part
  Done: for `[4, 1, 3, 1, 2, 9]` you can name the two starts (1 and 9), the longest run (1 to 4), and the reason the second 1 costs nothing.
### Pattern
```python
from collections import defaultdict

# Put items with the same key into the same group. `key` is a function.
def group_by_key(items, key):
    groups = defaultdict(list)     # a new key starts with an empty list
    for item in items:
        groups[key(item)].append(item)
    return list(groups.values())

# Two keys for anagrams:
#   lambda w: "".join(sorted(w))
#   lambda w: tuple(w.count(c) for c in "abcdefghijklmnopqrstuvwxyz")
```
**The idea:** you never compare two words with each other. Each word calculates its own key, and the key sends it to the right group. A `defaultdict(list)` is a dictionary that creates an empty list by itself when it meets a new key.

With `["eat", "tan", "tea", "nat"]` and the sorted letters as the key:

| Word | Its key | Groups afterwards |
|---|---|---|
| eat | `"aet"` | aet: eat |
| tan | `"ant"` | aet: eat; ant: tan |
| tea | `"aet"` | aet: eat, tea; ant: tan |
| nat | `"ant"` | aet: eat, tea; ant: tan, nat |

The result is `[["eat", "tea"], ["tan", "nat"]]`.
### Solve
- 383 — One dictionary of counts is enough. Count the letters of the magazine, then take one away for each letter of the note. Stop as soon as a letter runs out.
  Asks: can you write the note with letters cut out of the magazine, using each letter once? Note "aab" and magazine "baa" give True. Note "aa" and magazine "ab" give False.
- 49 — Use today's pattern with a key for anagrams. Write both keys, and say what each one costs for a word of k letters.
  Asks: put the words that are anagrams of each other into groups, in any order. `["tea", "cat", "eat"]` gives `[["tea", "eat"], ["cat"]]`.
- 128 — You may not sort. Put the numbers in a set, and first answer this question: when is a number the START of a run?
  Asks: how long is the longest row of numbers that follow each other, wherever they stand in the list? `[10, 4, 11, 3, 5]` gives 3, because of 3, 4, 5.
### Prove
- Q: How does Python resolve hash collisions?
  A: A collision means that the place for a key is already taken by another key. Python then tries other places in an order that it calculates from the full hash, until it finds the key or an empty place. This method is called open addressing. Python also moves everything to a bigger table before the table gets too full, so the search stays short.
- Q: Why is longest consecutive sequence O(n) when it has a while loop inside a for loop?
  A: The inner loop runs only from numbers that start a run, so each different number is counted once in total. Together with one check per number, that is about 2n steps. This is true only if you loop over the set. With the list, every repeated start would count the whole run again.
### Read
- [Time complexity of built-in types (Python docs)](https://docs.python.org/3/builtins/time-complexity.html) — the cost of every list, dictionary and set operation. Keep it open while you practise
- [The collections module (Python docs)](https://docs.python.org/3/library/collections.html) — look at `defaultdict` and `Counter` now, `deque` later

## Day 4: Frequency counting, buckets and voting
Goal: Answer "most common" and "top k" questions faster than by sorting.
Time: 105 minutes
### Learn
- **Bucket by count** — To find the k most common values, first count every value. Then put values with the same count into the same list, called a bucket. Reading the buckets from the highest count down gives the most common values first, without sorting.
  Word: frequency — how many times a value appears
  Word: top k — the k best items, such as the 2 most common values
  Word: heap — a structure that always gives you its smallest item quickly. You learn it on day 41
  - Why `n + 1` buckets are enough: no value can appear more than n times
  - What `buckets[3]` holds: all values that appear exactly 3 times
  - The three ways to do it: sorting by count is `O(n log n)` but shortest to write, a heap is `O(n log k)` and good for a small k, buckets are `O(n)`
  Learn: [Top K Frequent Elements, Leetcode 347 (NeetCode, video)](https://www.youtube.com/watch?v=YPTqKIgVk-k) — watch "Drawing Explanation" and stop before the coding part
  Done: you can draw the buckets for `[4, 4, 4, 4, 8, 8, 2]` and read the top 2 from them: 4 and 8.
- **Boyer-Moore voting** — This finds the value that fills more than half of a list, with only two variables: a candidate and a counter. Every other value cancels one vote. A real majority has too many votes to be cancelled.
  Word: majority element — a value in more than half of the places, such as 4 in `[4, 7, 4]`
  Word: candidate — the value that could still be the winner
  - The rules: the same value adds 1 to the counter, another value takes 1 away. When the counter is 0, the next value becomes the candidate
  - Why you must go through the list again and count the candidate: `[1, 2, 3]` has no majority, but the method still ends with 3
  - For "more than a third", at most two values can win. So keep two candidates and count both again at the end
  Learn: [Majority Element, Leetcode 169 (NeetCode, video)](https://www.youtube.com/watch?v=7pnhv842keE) — watch "Explain Follow-up". For two candidates, see the first link under Read
  Done: you can write down the candidate and the counter for each step of `[2, 2, 1, 1, 2]`. The counter goes 1, 2, 1, 0, 1.
- **Counter in practice** — `Counter` is a dictionary made for counting, from Python's `collections`. `Counter("banana")` counts all letters in one line: a 3 times, n 2 times, b once.
  - `most_common(2)` gives the two highest counts with their values
  - `a - b` takes counts away and drops everything that is 0 or less
  - `a & b` keeps what both have in common, with the smaller count
  - A missing key gives 0 instead of an error: `Counter("ab")["z"]` is 0
  - A trap: if you lower a count to 0 yourself, the key stays inside, so `len(counter)` still counts it. Remove it with `del counter[key]`. You need this from day 13 on
  Learn: [Counter (Python Module of the Week)](https://pymotw.com/3/collections/counter.html) — read "Accessing Counts" and "Arithmetic"
  Done: you can predict `Counter("aab") - Counter("ab")` and `Counter("aab") & Counter("abb")`, and Python agrees.
### Pattern
```python
from collections import Counter

def top_k(nums, k):
    count = Counter(nums)                         # value -> how often
    buckets = [[] for _ in range(len(nums) + 1)]  # buckets[c]: values seen c times
    for value, c in count.items():
        buckets[c].append(value)
    out = []
    for c in range(len(buckets) - 1, 0, -1):      # from the highest count down to 1
        for value in buckets[c]:
            out.append(value)
            if len(out) == k:
                return out
    return out
```
**The idea:** use the count as a position in a list. Then the most common values are waiting at the end, and nothing has to be sorted.

With `nums = [5, 5, 5, 7, 7, 9]` and `k = 2`, the counts are 5: 3 times, 7: 2 times, 9: once. There are 7 buckets, numbered 0 to 6:

| Bucket | Holds | What happens |
|---|---|---|
| 6, 5, 4 | nothing | Skip them |
| 3 | 5 | Take 5 |
| 2 | 7 | Take 7. Now we have 2 values, so return `[5, 7]` |
| 1 | 9 | Never reached |
### Solve
- 169 — Solve it first with a dictionary of counts. Then solve it with voting, which needs only `O(1)` space.
  Asks: which value fills more than half of the list? There always is one. `[4, 7, 4]` gives 4.
- 347 — Write the bucket version. Before you start, answer this: what is the largest count that is possible?
  Asks: which k values appear most often, in any order? `[8, 8, 6, 6, 6, 1]` with k = 2 gives `[6, 8]`.
- 229 — Keep two candidates with two counters. First check whether the number is already a candidate, and only then whether a counter is 0. Why must you count both candidates again at the end?
  Asks: which values appear in more than a third of the places? `[1, 1, 2, 2, 3]` gives `[1, 2]`. The answer can also be empty.
### Prove
- Q: Why does Boyer-Moore voting work?
  A: Imagine that you pair each majority value with one different value and remove both. The majority has more than half of the places, so the others run out first and some majority values are left over. If there is a majority, the candidate at the end must be it. If you are not sure that there is one, count the candidate again.
- Q: When is a heap better than buckets for top k?
  A: When k is small and the numbers arrive one after another (a "stream"), and you want the k largest VALUES. A heap that holds only the best k needs O(k) memory and O(log k) time per number. For the most FREQUENT values, both ways first need the count of every value. If a stream has too many different values to count, use approximate counts (a "count-min sketch") together with a heap.
### Read
- [Majority Element II, explained (NeetCode)](https://neetcode.io/solutions/majority-element-ii) — read "4. Boyer-Moore Voting Algorithm" for two candidates. It is problem 229, so try it alone first
- [Majority Voting Algorithm (Gregable)](https://gregable.com/2013/10/majority-vote-algorithm-find-majority.html) — why voting works, in words
- [Counter (Python docs)](https://docs.python.org/3/library/collections.html#collections.Counter) — the complete list of what it can do

## Day 5: Prefix sums
Goal: Answer any "sum from here to there" question in O(1), and count the parts of a list that have a given sum in O(n).
Time: 110 minutes
### Learn
- **Build with a leading zero** — A prefix sum is a running total from the start of the list. Store all running totals once, and the sum of any part is then one subtraction.
  Word: prefix — the first part of a list, from the start up to some position
  Word: subarray — a part of a list without gaps, such as `[4, 5]` in `[3, 4, 5, 6]`
  - How to build it: `P[0] = 0`, then `P[i + 1] = P[i] + nums[i]`. For `[3, 1, 4]` you get `[0, 3, 4, 8]`
  - The sum from position l to r, both included: `P[r + 1] - P[l]`
  - Why the zero at the front helps: a part that starts at position 0 needs no special case. Most mistakes come from leaving it out
  - The cost: `O(n)` once, then `O(1)` for each question
  Learn: [Introduction to Prefix Sums (USACO Guide)](https://usaco.guide/silver/prefix-sums) — read "Explanation" and "Implementation". It counts positions from 1, so its formula looks different. The sign Σ means "the sum of"
  Done: for `[3, 1, 4, 1, 5]` you can write `P` and use it to get the sum from position 1 to 3: 6.
- **Prefix sum plus hash map** — To count the subarrays with sum k, go through the list with a running total. A subarray that ends here has sum k if an earlier total was exactly k smaller. A dictionary remembers how often each total appeared.
  Word: sliding window — a subarray whose two ends move along the list. You learn it on day 13
  - The idea as a formula: `total now - earlier total = k`, so look up `total - k`
  - Why the dictionary starts as `{0: 1}`: before the first number the total is 0. Without this, you miss subarrays that start at position 0
  - Why you look up first and store afterwards: otherwise, with k = 0, a total would match itself
  - Remember this one. It comes back tomorrow and in many later problems
  Learn: [Subarray Sum Equals K, Leetcode 560 (NeetCode, video)](https://www.youtube.com/watch?v=fFVZt-6sgyo) — watch "Drawing Explanation" and stop before the coding part
  Done: for `[3, -1, 1, 2]` and k = 3 you can fill in the running totals and the dictionary by hand, and count 3 subarrays.
- **Prefix and suffix without division** — For each position, you want the product of all the other numbers. That is the product of everything on its left times the product of everything on its right. Go over the list once from each side, and you have both.
  Word: product — the result of a multiplication
  Word: suffix — the last part of a list, from some position to the end
  - First from the left: store the product of everything before each position. `[2, 3, 4]` gives `[1, 2, 6]`
  - Then from the right: one variable holds the product of everything after the position. Multiply it in, and you get `[12, 8, 6]`
  - Why the extra space is `O(1)`: the answer list is not counted. Say this aloud in an interview
  - Why you don't divide the total product by each number: a 0 in the list would break it
  Learn: [Product of Array Except Self, Leetcode 238 (NeetCode, video)](https://www.youtube.com/watch?v=bNvIQI2wAjk) — watch "Drawing Explanation" and stop before the coding part
  Done: you can do both steps on paper for `[2, 0, 4]` and get `[0, 8, 0]`.
### Pattern
```python
from collections import defaultdict

# How many subarrays have the sum k?
def count_subarrays_with_sum(nums, k):
    seen = defaultdict(int)        # running total -> how often we had it
    seen[0] = 1                    # the empty prefix: the total before any number
    total = answer = 0
    for x in nums:
        total += x
        answer += seen[total - k]  # look up before storing
        seen[total] += 1
    return answer
```
**The idea:** every subarray is the difference between two running totals. So for each new total, ask how many earlier totals were exactly k smaller. A `defaultdict(int)` is a dictionary that gives 0 for a key it has not seen.

With `nums = [1, 2, -1, 1]` and `k = 2`:

| x | total | Look for total - 2 | Found | answer |
|---|---|---|---|---|
| 1 | 1 | -1 | 0 times | 0 |
| 2 | 3 | 1 | once | 1 |
| -1 | 2 | 0 | once (the start) | 2 |
| 1 | 3 | 1 | once | 3 |

The three subarrays are `[2]`, `[1, 2, -1]` and `[2, -1, 1]`.
### Solve
- 303 — Build the list of running totals once, in `__init__`, which runs when the object is created. Then each question is one subtraction.
  Asks: you get a list and then many questions of the form "what is the sum from position l to r?". For `[4, 2, 7]`, positions 1 to 2 give 9.
- 238 — You may not divide. What does each position need to know about its left side, and what about its right side?
  Asks: replace every number by the product of all the others. `[1, 2, 5]` gives `[10, 5, 2]`.
- 560 — Write today's pattern from memory. The numbers can be negative, so a sliding window fails here. Explain aloud why.
  Asks: how many subarrays have the sum k? `[2, 1, 1]` with k = 2 gives 2: the first number alone, and the last two together.
### Prove
- Q: Why can't a sliding window solve "subarray sum equals k" with negative numbers?
  A: A window works only if making it longer raises the sum and making it shorter lowers it. With negative numbers, both can go either way. So when the sum is wrong, you cannot tell which end to move. Running totals with a dictionary do not need this rule.
- Q: Why start the map with `{0: 1}`?
  A: Before the first number, the running total is 0, and that counts as one earlier total. Take `[2]` with k = 2: the total is 2, and we look for 2 - 2 = 0. Without the starting entry we would find nothing and miss this subarray. The same happens to every subarray that begins at position 0.
### Read
- [Subarray Sum Equals K, explained (NeetCode)](https://neetcode.io/solutions/subarray-sum-equals-k) — read "Common Pitfalls" after you have solved problem 560
- [Range Sum Query, Leetcode 303 (NeetCodeIO, video)](https://www.youtube.com/watch?v=2pndAmo_sMA) — running totals once more, if the text above was too mathematical

## Day 6: Prefix sums with remainders and in 2D
Goal: Recognise problems that hide a prefix sum, and use the same idea on a grid of rows and columns.
Time: 110 minutes
### Learn
- **Remainder as the key** — Some problems ask for subarrays whose sum can be divided by k. You don't need the running totals themselves, only what is left after dividing them by k. If two totals leave the same rest, the part between them can be divided by k.
  Word: remainder — the rest of a division: 17 divided by 5 leaves 2. In Python: `17 % 5`
  - Why it works: 17 and 7 both leave 2 when divided by 5, and 17 - 7 = 10, which 5 divides
  - What to store: how often each `total % k` appeared, starting with `{0: 1}` as on day 5
  - Negative totals: in Python `-3 % 5` is 2, which is correct here. In Java or C++ it is -3, so you must add k. Interviewers like this remark
  Learn: [Continuous Subarray Sum, Leetcode 523 (NeetCode, video)](https://www.youtube.com/watch?v=OKcrLfR-8mE) — watch "Intuition" and "Drawing Explanation". It stores a position for each remainder. Today's 974 needs a count instead
  Done: for `[3, 2, 5]` and k = 5 you can write the remainders 3, 0, 0 and explain why there are 3 valid subarrays.
- **Transform, then sum** — Some problems become sum problems after one small change. To find a part of a list with as many 0s as 1s, turn every 0 into -1. Such a part then has the sum 0, because each 1 cancels one -1.
  - Why two equal running totals matter: the part between them has the sum 0
  - For the LONGEST subarray, store the first position of each total and never replace it. An earlier start makes a longer part
  - For HOW MANY subarrays, store how often each total appeared. Mixing up these two is the usual mistake
  - Why you start with `{0: -1}` when you store positions: the total is 0 just before position 0
  Learn: [Contiguous Array, Leetcode 525 (NeetCodeIO, video)](https://www.youtube.com/watch?v=agB1LyObUNE) — watch "Drawing Explanation". Counting "ones minus zeros" is the same as turning each 0 into -1
  Done: for `[0, 1, 1, 0, 1, 1, 1, 0]` you can write the running totals and find that the longest part with as many 0s as 1s has 4 numbers.
- **2D inclusion-exclusion** — Prefix sums also work on a grid. Each cell of a second table stores the sum of the whole rectangle from the top left corner to that cell. The sum of any rectangle then takes only four lookups.
  Word: 2D — two-dimensional: with rows and columns, stored as a list of lists
  Word: inclusion-exclusion — if you subtract two parts that overlap, the overlap is gone twice, so add it back once
  - The formula in words: the big rectangle, minus the strip above, minus the strip on the left, plus the corner that was removed twice
  - Why the table gets an extra row and column of zeros: rectangles at the edge need no special case
  - Draw it once by hand and build the formula from the drawing. Don't learn it by heart
  Learn: [Range Sum Query 2D, Leetcode 304 (NeetCode, video)](https://www.youtube.com/watch?v=KE8MQuwE2yA) — watch "Drawing Explanation" and stop before the coding part
  Done: for `[[1, 2], [3, 4]]` you can fill in the table with its zeros, and use four of its cells to get the sum of the right column, which is 6.
### Pattern
```python
# P[r][c] = the sum of all cells above row r and left of column c
def build_2d(grid):
    rows, cols = len(grid), len(grid[0])
    P = [[0] * (cols + 1) for _ in range(rows + 1)]   # extra row and column of zeros
    for r in range(rows):
        for c in range(cols):
            P[r+1][c+1] = grid[r][c] + P[r][c+1] + P[r+1][c] - P[r][c]
    return P

# Sum of the rectangle from (r1, c1) to (r2, c2), both corners included
def rect_sum(P, r1, c1, r2, c2):
    return P[r2+1][c2+1] - P[r1][c2+1] - P[r2+1][c1] + P[r1][c1]
```
**The idea:** both functions use the same picture. Take the big rectangle, handle the strip above and the strip on the left, and correct the corner that was handled twice.

With `grid = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]`, the table P is:

| P | c = 0 | c = 1 | c = 2 | c = 3 |
|---|---|---|---|---|
| r = 0 | 0 | 0 | 0 | 0 |
| r = 1 | 0 | 1 | 3 | 6 |
| r = 2 | 0 | 5 | 12 | 21 |
| r = 3 | 0 | 12 | 27 | 45 |

For example, 12 is the sum of the square 1, 2, 4, 5 in the top left corner.

Now add up the square 5, 6, 8, 9 with `rect_sum(P, 1, 1, 2, 2)`:
- the whole grid is 45
- minus the strip above (1, 2, 3), which is 6
- minus the strip on the left (1, 4, 7), which is 12
- plus the corner 1, because both strips contained it

45 - 6 - 12 + 1 = 28, and 5 + 6 + 8 + 9 = 28 as well.
### Solve
- 974 — Keep a count for each remainder. Every earlier total with the same remainder as the current one gives one valid subarray.
  Asks: how many subarrays have a sum that k divides? `[4, 2, 6]` with k = 6 gives 3: `[4, 2]`, `[6]` and the whole list.
- 525 — Turn each 0 into -1. You want the longest subarray, so which position should you keep for each total: the first or the last?
  Asks: how long is the longest part with as many 0s as 1s? `[1, 0, 1]` gives 2.
- 304 — Build the table with its extra zeros once, in `__init__`. Test a question that touches row 0, because that is where mistakes show.
  Asks: you get a grid and then many questions: "what is the sum of this rectangle?". In `[[1, 2], [3, 4]]`, the bottom row gives 7.
### Prove
- Q: How do you find the longest subarray with sum k rather than the number of them?
  A: Store the first position where each running total appears, and never overwrite it. At position j, look up `total - k`. If it is there, the length is j minus the stored position. The earliest start always gives the longest subarray, so later positions of the same total are useless.
- Q: What if the matrix also gets updates between queries?
  A: A matrix is a grid of numbers. One changed cell can force you to recalculate the whole prefix table, which costs O(rows × cols). A 2D Fenwick tree is better: it is a structure that stores partial sums, and both a change and a question take only O(log rows × log cols). You will build the one-dimensional version on day 90.
### Read
- [More on Prefix Sums (USACO Guide)](https://usaco.guide/silver/more-prefix-sums) — read "2D Prefix Sums". You can click through each step of the formula
- [Contiguous Array, explained (NeetCode)](https://neetcode.io/solutions/contiguous-array) — read "Common Pitfalls" after you have solved problem 525

## Day 7: Kadane and difference arrays
Goal: Find the subarray with the biggest sum in one pass, and add numbers to many ranges of a list with O(1) work for each.
Time: 105 minutes
### Learn
- **Kadane as a decision** — Kadane's algorithm finds the subarray with the biggest sum in one pass, which means going through the list once. At each number you make one choice: add it to the subarray you are building, or start a new one here.
  Word: dynamic programming — solving a big problem by reusing the answers of smaller ones. This is your first small example
  - The choice in one line: `best_here = max(x, best_here + x)`
  - What `best_here` means: the best sum of a subarray that ends exactly at this number
  - When starting new is better: when the old one has a negative sum
  - Why you also keep `best`: the best subarray may end earlier
  - A trap: start both with `nums[0]`, not with 0. For `[-3, -1, -2]` the answer is -1
  Learn: [Maximum Subarray, Leetcode 53 (NeetCode, video)](https://www.youtube.com/watch?v=5WZl3MMT0Eg) — watch until the end of "Linear solution". Dropping a negative sum is the same as starting new
  Done: you can write `best_here` for every number of `[2, -5, 4, -1, 3]` (it is 2, -3, 4, 3, 6) and read off the answer, 6.
- **Circular version** — In a circular list, the first number comes again after the last one. So the best part may go over the end and continue at the front. Such a part leaves out a middle piece, and you want that piece to have the smallest sum.
  - Case 1, it does not go over the end: this is normal Kadane
  - Case 2, it does: the total of all numbers minus the smallest subarray sum. For `[5, -3, 5]` that is 7 - (-3) = 10
  - How to find the smallest sum: the same code with `min` instead of `max`
  - A trap: if all numbers are negative, the smallest piece is the whole list. Case 2 would then take nothing, which is not allowed, so return the result of case 1
  Learn: [Maximum Sum Circular Subarray, Leetcode 918 (NeetCodeIO, video)](https://www.youtube.com/watch?v=fxT9KjakYPM) — watch "Circular Explanation" and stop before the coding part
  Done: you can calculate both cases for `[4, -7, 3]` and get 7, and say what goes wrong for `[-2, -1, -3]`.
- **Difference array** — You must add numbers to many ranges of a list. Instead of changing every item, write down only where each change starts and where it stops. One running total at the end gives you all the values.
  - To add v from l to r, both included: `diff[l] += v` and `diff[r + 1] -= v`
  - Why `r + 1`: the change must still count at r, and stop after it
  - Why `diff` has `n + 1` places: `r + 1` can be one past the end
  - Why it works: it is a prefix sum backwards. The running total of `diff` rebuilds the values
  - When to use it: many changes first, one reading at the end. Each change is `O(1)`, the final pass is `O(n)`
  Learn: [Difference Array Technique (DEV Community)](https://dev.to/thetenthman/difference-array-technique-4n5a) — read from "The Problem" to the end of "Solution 2: The Difference Array"
  Done: starting from five zeros, you can add 2 to positions 1 to 3 and 4 to positions 2 to 4 with `diff` alone, and get `[0, 2, 6, 6, 4]`.
### Pattern
```python
# Start with n zeros. Each update (l, r, v) adds v to positions l to r, both included.
def apply_ranges(n, updates):
    diff = [0] * (n + 1)           # one extra place for r + 1
    for l, r, v in updates:
        diff[l] += v               # the change starts here
        diff[r + 1] -= v           # and stops just after r
    out, running = [], 0
    for i in range(n):
        running += diff[i]
        out.append(running)
    return out
```
**The idea:** think of people getting on and off a train. You note only who gets on and who gets off at each station. Adding this up from the start tells you how many people are on the train at any point.

With `n = 5` and the updates `(0, 2, 10)` and `(1, 4, 5)`:

| Position | 0 | 1 | 2 | 3 | 4 | extra |
|---|---|---|---|---|---|---|
| diff after update 1 | 10 | 0 | 0 | -10 | 0 | 0 |
| diff after update 2 | 10 | 5 | 0 | -10 | 0 | -5 |
| running total | 10 | 15 | 15 | 5 | 5 | not used |

The result is `[10, 15, 15, 5, 5]`.
### Solve
- 53 — Write Kadane with `best_here` and `best`. Then change it so that it also returns the start and end position. When do you have to remember a new start?
  Asks: what is the biggest sum of a subarray with at least one number? `[1, -3, 4, 2]` gives 6.
- 918 — The answer is the bigger of two numbers: normal Kadane, and the total minus the smallest subarray sum. Handle the list with only negative numbers separately.
  Asks: the same as problem 53, but the list is circular. `[6, -8, 1]` gives 7: the last number and then the first.
- 1094 — Use a difference array over the stops. Passengers leave AT their last stop. So does the end of a trip still count, or not? That decides where you write the minus.
  Asks: each trip is `[passengers, from, to]`. Is there always enough room in the car? `[[3, 0, 4], [2, 4, 6]]` with 3 seats gives True, because the first group leaves before the second gets in.
### Prove
- Q: Why is Kadane correct?
  A: The best subarray that ends at a certain number is either that number alone, or that number added to the best subarray that ends just before it. There is no third option, and a worse earlier subarray could never help. Every subarray ends somewhere, so the biggest of all these values is the answer.
- Q: Difference array or segment tree?
  A: Use a difference array when all updates come first and you read the values once at the end: O(1) per update and O(n) for the reading. If updates and questions are mixed, you would have to redo that O(n) pass each time. Then use a Fenwick tree or a segment tree, two structures from day 90 that do both in O(log n).
### Read
- [More on Prefix Sums (USACO Guide)](https://usaco.guide/silver/more-prefix-sums) — read "Difference Arrays", with harder practice problems
- [Maximum subarray (cp-algorithms)](https://cp-algorithms.com/others/maximum_average_segment.html) — read "Algorithm 2" for a proof of Kadane, and for code that finds the start and end. The code is in C++

## Day 8: Two pointers from both ends
Goal: Replace a loop inside a loop with two pointers, and prove that you did not skip the answer.
Time: 115 minutes
### Learn
- **Why moving a pointer is safe** — In a sorted list, put one pointer at each end and add the two numbers. If the sum is too small, move the left pointer. If it is too big, move the right one. Each move drops one number for good, so one pass is enough.
  - The reason when the sum is too small: the left number is too small even with the biggest partner left, so it is too small with all others
  - The reason when the sum is too big: the right number is too big even with the smallest partner left
  - The cost: every step drops a number, so there are at most n steps: `O(n)` instead of `O(n^2)`
  - What interviewers want to hear: this reason, not "it just works"
  Learn: [Two Sum II, Leetcode 167 (NeetCode, video)](https://www.youtube.com/watch?v=cQ1Oz4ckceM) — watch until the end of "Two pointer / optimal" and stop before the coding part
  Done: for `[1, 3, 4, 6, 9]` and target 9, you can say at each step which number you drop and why. You drop 9, then 1, and find 3 + 6.
- **Reducing 3Sum to 2Sum** — To find three numbers with the sum 0, sort the list, fix one number, and look for the other two with two pointers. A new problem becomes one that you already know.
  Word: triple — a group of three numbers
  - The cost: one `O(n)` pass for each fixed number gives `O(n^2)`. Sorting costs less than that
  - Where to skip repeated numbers, part 1: when the fixed number equals the one before it
  - Part 2: after you find a triple, move the pointers past equal numbers
  - When to stop early: as soon as the fixed number is above 0, because all later numbers are at least as big
  Learn: [3Sum, Leetcode 15 (NeetCode, video)](https://www.youtube.com/watch?v=jzZsG8n2R9A) — watch the first part, "Conceptual", and stop before "Coding Solution"
  Done: for `[-1, -1, 0, 1, 2]` you can find both triples by hand, and point at the moment when you skip the second -1.
- **When to sort first** — Sorting makes two pointers possible, but it costs `O(n log n)` and mixes up the original positions. Decide before you write code whether you can afford that.
  - If the problem asks for values, as 3Sum does, you can sort
  - If it asks for positions, as Two Sum does, use a dictionary, or sort pairs of value and position: `sorted((x, i) for i, x in enumerate(nums))`
  - The difference between `nums.sort()`, which changes the list you were given, and `sorted(nums)`, which makes a new one. Ask the interviewer whether you may change the input
  Learn: [Sorting techniques (Python docs)](https://docs.python.org/3/howto/sorting.html) — read "Sorting Basics" and "Decorate-Sort-Undecorate". The second one is the trick with pairs
  Done: you can sort `[30, 10, 20]` without losing the positions and get `[(10, 1), (20, 2), (30, 0)]`, and say for problems 1 and 15 whether you would sort.
### Pattern
```python
# Find two numbers with the given sum. `a` must be sorted.
def pair_with_sum(a, target):
    l, r = 0, len(a) - 1
    while l < r:
        s = a[l] + a[r]
        if s == target:
            return l, r
        if s < target:
            l += 1                 # a[l] is too small for everyone left
        else:
            r -= 1                 # a[r] is too big for everyone left
    return None
```
**The idea:** the sum of the two outer numbers tells you which of them can never be part of the answer. Drop it and look again.

With `a = [2, 3, 5, 8, 11]` and `target = 11`:

| Left number | Right number | Sum | What happens |
|---|---|---|---|
| 2 | 11 | 13 | Too big: drop 11 |
| 2 | 8 | 10 | Too small: drop 2 |
| 3 | 8 | 11 | Found: return `(1, 3)` |
### Solve
- 125 — Put one pointer at each end and compare the two characters. Move past everything that is not a letter or a digit, using `isalnum()`, which is True for letters and digits. Do it without building a cleaned copy of the text.
  Asks: does the text read the same forwards and backwards, if you ignore capital letters, spaces and punctuation? "Was it a car or a cat I saw?" gives True.
- 167 — Write today's pattern. At every move, say aloud why the number you drop cannot be part of the answer.
  Asks: the same as problem 1, but the list is sorted, positions start at 1, and you may use only `O(1)` space. `[1, 3, 6]` with target 9 gives `[2, 3]`.
- 15 — Sort, fix one number, and use two pointers for the rest. The hard part is skipping repeated numbers. Before you submit, test `[0, 0, 0, 0]`: the answer must contain `[0, 0, 0]` exactly once.
  Asks: find all different triples with the sum 0. `[-2, 0, 2, 0, 1]` gives only `[[-2, 0, 2]]`, although there are two zeros.
### Prove
- Q: Prove two pointers cannot miss the pair in a sorted array.
  A: Say the answer is at positions i and j. One pointer must get there first, for example the left one reaches i while the right one is still beyond j. The right number is at least as big as the one at j, so the sum is either exactly the target, which is also an answer, or too big. If it is too big, only the right pointer moves, until it reaches j. The other case works in the same way.
- Q: Can 3Sum be solved much faster than O(n^2)?
  A: Nobody knows a method that is much faster, and most researchers believe that there is none. So O(n^2) after sorting is the answer that interviewers expect.
### Read
- [Two Pointers (USACO Guide)](https://usaco.guide/silver/two-pointers) — read "Sum of Two Values" for the same idea in words. "Sliding Window" prepares you for day 13
- [3Sum, explained (NeetCode)](https://neetcode.io/solutions/3sum) — read "Common Pitfalls" after you have solved problem 15

## Day 9: Two pointers on harder shapes
Goal: Use "this one can be dropped" arguments on problems about areas, water and sorting into groups.
Time: 115 minutes
### Learn
- **Container with most water** — Lines of different heights stand in a row. Choose two of them so that the container between them holds the most water. Start with the two outer lines, and always move the pointer at the shorter one.
  - The amount of water: `min(left height, right height) * distance`. The shorter line sets the water level
  - Why you never move the taller line: the distance gets smaller, and the shorter line still limits the level. So the result can't be better
  - Why you can drop the shorter line for good: every partner that is left stands closer, and the water can't rise above this line
  - Practise saying this proof in two sentences
  Learn: [Container with Most Water, Leetcode 11 (NeetCode, video)](https://www.youtube.com/watch?v=UuiTKBwPgAo) — watch "Optimal Solution" and stop before the coding part
  Done: for the heights `[3, 7, 2, 5]` you can write down the amount at every step (9, 10, 2), and say why each move is safe.
- **Trapping rain water, three ways** — Bars of different heights stand side by side, and it rains. Water stays above a bar if there are higher bars on both sides. The water above one bar is the smaller of the two highest walls, minus the height of the bar.
  - The formula for one bar: `min(max_left, max_right) - height`, where both maximums include the bar itself
  - Way 1, two extra lists: the highest wall so far from the left, and the same from the right. `O(n)` space
  - Way 2, two pointers: always work on the side with the smaller maximum, because its limit is already certain. `O(1)` space
  - Way 3 uses a stack, a structure that you learn from day 17 on. Come back for it after day 19
  Learn: [Trapping Rain Water, Leetcode 42 (NeetCode, video)](https://www.youtube.com/watch?v=ZI2z5pq0TqA) — watch "O(n) Memory Solution" and "O(1) Memory Solution", and stop before the coding part
  Done: for `[3, 0, 1, 2]` you can write both lists of maximums and find 0, 2, 1 and 0 units of water, 3 in total.
- **Three-way partition** — This sorts a list that has only three different values, such as 0, 1 and 2, in one pass. Swap every 0 to the front and every 2 to the back, and the 1s end up in the middle. It is also called the Dutch national flag problem, after the three colours.
  Word: partition — split a list into groups by a rule
  - The four regions: 0s before `low`, 1s from `low` to just before `mid`, unknown from `mid` to `high`, 2s after `high`
  - After a swap with `high`, don't move `mid`: nobody has looked at the number that arrived
  - After a swap with `low`, move `mid`: the number that arrived was already checked
  - Where you meet it again: it helps quicksort, a sorting method from day 32, when many values are equal
  Learn: [Sort Colors, Leetcode 75 (NeetCode, video)](https://www.youtube.com/watch?v=4xbWSRZHqac) — watch "Drawing Explanation" and stop before the coding part
  Done: you can run `[2, 0, 1]` on paper with `low`, `mid` and `high`, and reach `[0, 1, 2]` in three steps.
### Pattern
```python
# Sort a list of 0s, 1s and 2s in place, in one pass
def dutch_flag(a):
    low, mid, high = 0, 0, len(a) - 1
    while mid <= high:
        if a[mid] == 0:
            a[low], a[mid] = a[mid], a[low]
            low += 1; mid += 1
        elif a[mid] == 2:
            a[mid], a[high] = a[high], a[mid]
            high -= 1              # do not move mid: the new value is unseen
        else:
            mid += 1               # a 1 is already in the right region
```
**The idea:** `mid` looks at one number at a time and sends it to its region. The unknown part between `mid` and `high` shrinks by one in every step, until nothing is left.

With `a = [1, 2, 0, 2]`, where `low`, `mid`, `high` start at 0, 0, 3:

| Number at mid | What happens | List afterwards | low, mid, high |
|---|---|---|---|
| 1 | Leave it | `[1, 2, 0, 2]` | 0, 1, 3 |
| 2 | Swap with `high` | `[1, 2, 0, 2]` | 0, 1, 2 |
| 2 | Swap with `high` | `[1, 0, 2, 2]` | 0, 1, 1 |
| 0 | Swap with `low` | `[0, 1, 2, 2]` | 1, 2, 1 |

Now `mid` is beyond `high`, so the loop stops. In the second row, another 2 arrived at `mid`. That is why `mid` must stay where it is after a swap with `high`.
### Solve
- 11 — Start with the widest pair. Which of the two pointers is safe to drop, and why? Keep the best amount you have seen.
  Asks: which two lines hold the most water between them? For the heights `[4, 1, 5]`, the outer lines hold min(4, 5) × 2 = 8.
- 75 — One pass, constant space. Before you code, write down what is true for each of the four regions.
  Asks: sort a list of 0s, 1s and 2s in place, without `sort()`. `[2, 0, 2, 1]` becomes `[0, 1, 2, 2]`.
- 42 — First solve it with the two lists of highest walls. When that works, replace the lists by two pointers and two variables.
  Asks: how much rain water stays between the bars? The heights `[2, 0, 3]` hold 2 units.
### Prove
- Q: In rain water, why can you settle the left cell when left_max < right_max?
  A: The water above a cell depends on the smaller of the two highest walls. On the right there is already a wall of height right_max, and any unseen wall could only make that side higher. So the smaller one is certainly left_max. The water is left_max minus the height of the cell, whatever stands in between.
- Q: Why does the Dutch flag loop use `mid <= high` and not `<`?
  A: The number at position `high` has not been checked yet. When `mid` and `high` meet, one unknown number is left. With `<` the loop would stop there and might leave a 0 in the wrong place, for example in `[1, 0]`.
### Read
- [Dutch national flag problem (Wikipedia)](https://en.wikipedia.org/wiki/Dutch_national_flag_problem) — read "The array case", which describes the three-way partition of today
- [Trapping Rain Water, explained (NeetCode)](https://neetcode.io/solutions/trapping-rain-water) — read "Common Pitfalls" after you have solved problem 42

## Day 10: Matrices
Goal: Move around a grid, and change it in place, without index errors.
Time: 105 minutes
### Learn
- **Rotate = transpose + reverse** — A matrix is a table of numbers, stored as a list of rows. To turn a square matrix 90 degrees clockwise, do two simple things: transpose it, then reverse each row.
  Word: m[r][c] — the number in row r and column c. Both start at 0
  Word: transpose — turn rows into columns, by swapping `m[r][c]` with `m[c][r]`
  - What the two steps do: `[[1, 2], [3, 4]]` becomes `[[1, 3], [2, 4]]`, and then `[[3, 1], [4, 2]]`
  - Why you swap only where `c > r`: if you go over all cells, every pair is swapped twice, and nothing changes
  - How to stay in place: swap inside the matrix, and use `row.reverse()` for each row
  - Work it out yourself: which second step turns the matrix anticlockwise?
  Learn: [Rotate a Matrix 90 Degrees Clockwise (takeUforward)](https://takeuforward.org/blogs/data-structure-and-algorithm/multi-dimensional-arrays/rotate-matrix-90-degrees-clockwise) — read "Optimal Approach: Transpose and Reverse" and the first question under "FAQs"
  Done: you can write down `[[1, 2, 3], [4, 5, 6], [7, 8, 9]]` after the transpose and after the turn, which gives `[[7, 4, 1], [8, 5, 2], [9, 6, 3]]`.
- **Spiral with four walls** — Read a matrix in a spiral: along the top, down the right side, back along the bottom, up the left side, and then inwards. Four variables mark the walls of the part you have not read yet.
  - What the walls are: `top`, `bottom`, `left`, `right`. After each side, move that wall one step inwards
  - The check in the middle: after the top and the right side, test again whether rows and columns are left. Without it, a single row is read twice
  - Which shapes to test: one row, one column, and one single cell
  Learn: [Spiral Matrix, Leetcode 54 (NeetCode, video)](https://www.youtube.com/watch?v=BJnMZNwUk1M) — watch "Drawing explanation" and stop before the coding part. The walls may be counted a little differently from ours: one past the last row and column
  Done: you can write the spiral of `[[1, 2, 3], [4, 5, 6]]` from the walls alone: 1, 2, 3, 6, 5, 4.
- **Use the matrix as its own notes** — The task: if a cell is 0, set its whole row and column to 0. You must remember which ones to clear. The first row and the first column can hold these notes, so you need no extra lists.
  Word: flag — a mark that means yes or no
  - Why you can't clear at once: the new zeros would look like original ones and clear even more
  - Version 1: two sets, one for row numbers and one for column numbers. That is `O(m + n)` space for m rows and n columns
  - Version 2: write a 0 into the first cell of that row and of that column as a flag. That is `O(1)` space
  - What to save first, in two variables: did the first row or the first column have a zero of its own? Clear these two last
  Learn: [Set Matrix Zeroes, Leetcode 73 (NeetCode, video)](https://www.youtube.com/watch?v=T41rL0L3Pnw) — watch the drawings of the O(m+n) and the O(1) solution, and stop before the coding part
  Done: you can do version 2 on paper for `[[5, 1, 0], [2, 3, 4]]` and get `[[0, 0, 0], [2, 3, 0]]`.
### Pattern
```python
# Read a matrix in a spiral, starting at the top left
def spiral(m):
    out = []
    top, bottom, left, right = 0, len(m) - 1, 0, len(m[0]) - 1
    while top <= bottom and left <= right:
        out += m[top][left:right + 1]; top += 1                         # top row
        for r in range(top, bottom + 1): out.append(m[r][right])        # right side
        right -= 1
        if top <= bottom:                       # is there still a row left?
            for c in range(right, left - 1, -1): out.append(m[bottom][c])
            bottom -= 1
        if left <= right:                       # is there still a column left?
            for r in range(bottom, top - 1, -1): out.append(m[r][left])
            left += 1
    return out
```
**The idea:** the walls surround the part that you have not read. Read one side, move that wall inwards, and go on until the walls cross.

With `m = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]`, the walls `top, bottom, left, right` start at 0, 2, 0, 2:

| Side | Numbers read | Walls afterwards |
|---|---|---|
| Top row | 1, 2, 3 | 1, 2, 0, 2 |
| Right side | 6, 9 | 1, 2, 0, 1 |
| Bottom row, backwards | 8, 7 | 1, 1, 0, 1 |
| Left side, upwards | 4 | 1, 1, 1, 1 |
| Top row again | 5 | 2, 1, 1, 1 |
| Right side again | nothing | 2, 1, 1, 0 |

Now `top` is beyond `bottom`, and `left` is beyond `right`. Both checks fail, so 5 is not read twice.
### Solve
- 48 — Transpose, then reverse each row, all inside the given matrix. When it works, write the version for 90 degrees anticlockwise too.
  Asks: turn a square matrix 90 degrees clockwise, in place. `[[1, 2], [3, 4]]` becomes `[[3, 1], [4, 2]]`.
- 54 — Write it with the four walls. Then test a matrix with one row, one with one column, and one with a single number.
  Asks: return all numbers of the matrix in spiral order. `[[1, 2], [3, 4], [5, 6]]` gives `[1, 2, 4, 6, 5, 3]`.
- 73 — First solve it with two sets, which needs O(m + n) space. Then use the first row and column as notes, which needs O(1).
  Asks: for every 0 in the matrix, set its whole row and column to 0, in place. `[[1, 2], [3, 0]]` becomes `[[1, 0], [0, 0]]`.
### Prove
- Q: Why is `[[0] * 3] * 3` a bug?
  A: The outer `* 3` does not make three rows. It stores the same inner list three times, so when you change one row, all three change. Write `[[0] * 3 for _ in range(3)]`, which creates a new list for each row.
- Q: Why might looping over rows first be faster than columns first?
  A: The processor loads neighbouring memory together into a small, very fast store, called the CPU cache. Numbers in the same row are neighbours, so reading along a row finds most of them there. Reading down a column jumps to a new place each time. The effect is big in the language C or the NumPy library, and smaller for Python lists, because they store only references to the numbers.
### Read
- [How do I create a multidimensional list? (Python docs)](https://docs.python.org/3/faq/programming.html#how-do-i-create-a-multidimensional-list) — the row bug from the first question above, with the fix
- [Matrix cheatsheet (Tech Interview Handbook)](https://www.techinterviewhandbook.org/algorithms/matrix/) — read "Corner cases" and "Techniques"

## Day 11: String building and parsing
Goal: Read messy text step by step, and never build a string in O(n^2) time.
Time: 100 minutes
### Learn
- **Strings cannot be changed** — In Python you cannot change a letter inside a string. `s += c` creates a new string and may copy everything that was there before. In a loop, these copies add up.
  - Count the copies: 1 + 2 + 3 and so on. For 100,000 letters, that is about 5,000,000,000 copied letters, which is `O(n^2)`
  - The safe way: collect the pieces in a list with `parts.append(c)`, and join them once at the end with `"".join(parts)`. That is `O(n)`
  - Why `+=` is sometimes fast anyway: the normal Python program (CPython) can avoid some copies. Never rely on that in an interview
  - How to change single letters: `chars = list(s)`, change the list, then `"".join(chars)`
  Learn: [How to join many strings (Python docs)](https://docs.python.org/3/faq/programming.html#what-is-the-most-efficient-way-to-concatenate-many-strings-together) — read this one answer. "Concatenate" means put together, and "quadratic" means `O(n^2)`
  Done: you can write a function that removes all spaces from a text without using `+=`, and explain why it is `O(n)`.
- **Parsing as phases** — Parsing means turning text into data, such as the text `"  -42abc"` into the number -42. Do it in small phases, one after the other, that share one position `i`.
  Word: 32-bit integer — a whole number from -2,147,483,648 to 2,147,483,647, the usual range in languages like Java
  Word: clamp — if a value is outside the allowed range, use the nearest allowed value
  - The four phases: skip the spaces, read one sign, read the digits, clamp the result
  - How to build a number from digits: `result = result * 10 + digit`. For "42" you get 4, then 4 * 10 + 2 = 42
  - Why every `s[i]` needs `i < len(s)` before it: after the last character, `s[i]` gives an error
  - Why several small loops beat one loop with many flags: you can check each phase alone
  Learn: [String to Integer, Leetcode 8, in Python (Google Engineer Explains, video)](https://www.youtube.com/watch?v=zwZXiutgrUE) — watch "Overview of Approach", then write your own version before "Implementation"
  Done: for `"  -42abc"` you can say where `i` stands after the spaces (2), after the sign (3) and after the digits (5).
- **Edge-case list** — An edge case is an unusual input that often breaks code, such as an empty string. Interviewers notice when you name such cases without being asked. So learn one short list and use it for every string problem.
  - The list: empty text, one character, all characters the same, spaces at the start and end, a sign without digits, a very long text
  - What to decide for each one: which answer is right? If the problem doesn't say, ask
  - Which code breaks first: `s[0]` gives an error when the text is empty
  - What to ask about the text: only small letters, or also capital letters, digits and spaces?
  Learn: [String cheatsheet (Tech Interview Handbook)](https://www.techinterviewhandbook.org/algorithms/string/) — read "Things to look out for during interviews" and "Corner cases", which is another name for edge cases
  Done: you can name all six cases from memory, and say what today's pattern returns for `""`, `"a"` and `"aaa"`.
### Pattern
```python
# Group equal neighbours: "aaab" gives [("a", 3), ("b", 1)]
def runs(s):
    out, i = [], 0
    while i < len(s):
        j = i
        while j < len(s) and s[j] == s[i]:   # check the length before reading s[j]
            j += 1
        out.append((s[i], j - i))
        i = j                      # jump to the next group
    return out
```
**The idea:** `i` stands at the start of a group, and `j` runs ahead to the first character that is different. The group has `j - i` characters. Then `i` jumps to `j`, so every character is read about once, and the whole thing is `O(n)`.

With `s = "aabccc"`:

| i | Letter | j stops at | Group |
|---|---|---|---|
| 0 | a | 2 | `("a", 2)` |
| 2 | b | 3 | `("b", 1)` |
| 3 | c | 6, the end of the text | `("c", 3)` |
### Solve
- 14 — Compare the words column by column: all first letters, then all second letters, and so on. Stop at the first difference, or when the shortest word ends.
  Asks: what is the longest beginning that all words share? `["car", "cart", "cat"]` gives "ca".
- 443 — Combine two patterns: find the groups as today, and write the result with a write pointer as on day 2. A count such as 12 needs two places, "1" and "2".
  Asks: in a list of characters, replace each group by its letter and its count, in place, and return the new length. A single letter gets no count. `["x", "x", "x", "y"]` becomes `["x", "3", "y"]`, which is 3.
- 8 — Write the four phases one after the other. Test `"+-12"` and `"words 987"`, which both give 0, and `"91283472332"`, which is too big and gives 2147483647.
  Asks: read the whole number at the start of a text, without converting the text with `int()`. `"  7 up"` gives 7.
### Prove
- Q: What is the cost of joining n strings with total length L?
  A: O(L). `join` first calculates the final size, reserves that space once, and copies each piece once. With repeated `+`, Python may copy everything built so far again for every piece, which costs up to O(n × L).
- Q: How do you check for 32-bit overflow before it happens?
  A: Overflow means that a number gets too big for its storage. Before you calculate `result * 10 + digit`, check whether `result > (LIMIT - digit) // 10`. If so, the next step would go over the limit, and you return the limit instead. Python's own numbers never overflow, but interviewers expect you to respect the limit in the problem.
### Read
- [String methods (Python docs)](https://docs.python.org/3/builtins/stdtypes.html#string-methods) — look up `strip`, `split`, `join`, `isdigit` and `isalnum`
- [String Compression, explained (NeetCode)](https://neetcode.io/solutions/string-compression) — read "Common Pitfalls" after you have solved problem 443

## Day 12: Review and mock interview 1
Goal: Solve two problems you have never seen in 45 minutes, while you explain your thinking aloud.
Time: 115 minutes
### Learn
- **The seven interview steps** — A coding interview is a conversation, not a silent test. The interviewer wants to follow your thinking. Use the same seven steps every time, so that you never start to code too early.
  Word: brute force — the simplest solution, which tries everything. It is slow, but it is correct
  - Steps 1 and 2: say the problem in your own words, then ask about the limits and the edge cases
  - Steps 3 and 4: give a brute force solution with its Big-O, then find the work that it does twice
  - Step 5: explain the better plan, and wait until the interviewer agrees
  - Steps 6 and 7: talk while you code, then test the code by hand with a small example
  - How to score yourself: one point for each step that you really did
  Learn: [Coding interview cheatsheet (Tech Interview Handbook)](https://www.techinterviewhandbook.org/coding-interview-cheatsheet/) — under "What to do during your coding interview", read parts 2 to 5
  Done: you solved one of today's new problems aloud, with a timer, and gave yourself a score from 0 to 7.
- **Build an error log** — An error log is a list of the problems that you could not solve alone, with one line about what you missed. It shows you what to practise next. Reading it again helps you more than fifty extra problems.
  Word: trigger — a word or a limit in a problem that should make you think of a certain pattern
  - What to write for each problem you failed or needed help with: the trigger you missed, and the pattern it points to
  - An example of a good line: "count subarrays, negative numbers allowed: running totals in a dictionary"
  - Where to keep it: in the notes box of each day
  - When to use it: read all lines before every review day, and solve one of these problems again
  Learn: [How to Review LeetCode Mistakes (DEV Community)](https://dev.to/alex_hunter_44f4c9ed6671e/how-to-review-leetcode-mistakes-after-solving-problems-a-system-for-real-learning-3pa6) — read "A 4-Step Review Framework You Can Use After Every Problem". You can ignore the tool it advertises
  Done: your notes have one line for every problem from days 1 to 11 that you could not solve alone.
### Solve
- redo 15 — Start with an empty file. You have 15 minutes and no hints. If you get stuck, write the reason in your error log.
  Asks: find all different triples with the sum 0. `[-2, 0, 2, 0, 1]` gives only `[[-2, 0, 2]]`.
- 36 — New problem, 15 minutes. Remember the digits you have seen in each row, each column and each 3×3 box. Rows and columns are easy. Which key is the same for all nine cells of a box? Look at what `r // 3` gives for the rows 0 to 8 (`//` divides and drops the rest).
  Asks: a 9×9 Sudoku is partly filled in. Is it free of repeated digits in every row, column and 3×3 box? Two 5s in one row give False. You don't have to solve the Sudoku.
- 41 — New and hard, 30 minutes. First explain why, with n numbers, the answer is always between 1 and n + 1. So the list has one place for every number that matters, and it can be its own dictionary. Where should the number 1 stand, and where the number 2?
  Asks: what is the smallest whole number above 0 that is missing? Use O(n) time and O(1) extra space. `[2, 1, 5]` gives 3.
### Prove
- Q: How should you use the first five minutes of a coding interview?
  A: Say the task in your own words. Ask how big the input is, which values are possible, whether there are repeated values, whether it is sorted, and whether it can be empty. Then go through one example together. This stops you from solving the wrong problem, and it shows the interviewer how you work.
- Q: What do you do when you are completely stuck?
  A: Say the brute force solution and its cost, and point at the work that it repeats. Then try your tools one by one: sorting, a hash map, two pointers, prefix sums, and later in this plan a heap and binary search. Keep talking, because the interviewer can only help you if they know what you are thinking.
### Read
- [Techniques to solve questions (Tech Interview Handbook)](https://www.techinterviewhandbook.org/coding-interview-techniques/) — read "How to find solutions to coding interview problems" for the moments when you are stuck
- [How candidates are evaluated (Tech Interview Handbook)](https://www.techinterviewhandbook.org/coding-interview-rubrics/) — what interviewers write down about you, and how they score it

