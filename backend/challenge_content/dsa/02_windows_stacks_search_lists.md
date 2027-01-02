# Phase: Windows, Stacks, Binary Search and Linked Lists
Outcome: You recognise the seven most common interview patterns from the wording alone.

## Day 13: Fixed-size sliding window
Goal: Move a window of fixed size along a list, and correct its sum or its counts in O(1) at each step instead of starting again.
Time: 100 minutes
### Learn
- **Add one, remove one** — A window of size k is k neighbours in a list. When it moves one step to the right, one item enters and one item leaves. All the others stay. So keep the sum and correct it, instead of adding everything again.
  - Example: `[4, 1, 3, 5]` with k = 3. The first sum is 8. Then 5 enters and 4 leaves: `8 + 5 - 4 = 9`
  - Which item leaves: if the new item is at index `right`, the old one is at `right - k`
  - When the first window is complete: at `right = k - 1`. Don't record an answer before that
  - The cost: adding up every window again takes `O(n × k)`. With two corrections per step, it is `O(n)`
  Learn: [Fixed Length Sliding Window (Hello Interview)](https://www.hellointerview.com/learn/code/sliding-window/fixed-length) — read "Problem: Maximum Sum of Subarray with Size K" and "Template". It removes the old item at the end of a step. Our pattern removes it right after the new item enters. Both work
  Done: for `[1, 5, 3, 2]` and k = 2 you can get the sums 6, 8 and 5, with one addition and one subtraction per step.
- **Tracking matches** — To find a permutation of a word inside a longer text, move a window of the word's length. The window holds a permutation if its letter counts equal the counts of the word.
  Word: permutation — the same items in any order: "ab" and "ba"
  - The simple way: compare up to 26 counts at each step. Since 26 never grows, this is still `O(n)`
  - The faster way: one number, `matches`, says how many letters have exactly the right count
  - When `matches` changes: plus 1 when a letter reaches the needed count, minus 1 when it moves away from it
  - Example: the word "aab" needs two a's and one b. The window "aac" has the right a's but no b, so 1 of 2 letters match
  Learn: [Permutation in String, explained (NeetCode)](https://neetcode.io/solutions/permutation-in-string) — read "Intuition" and "Algorithm" under "3. Sliding Window". It also counts unused letters, so it waits for 26 matches
  Done: for the word "aab" you can say how many of the 2 letters match in the windows "aba" (2), "aac" (1) and "aaa" (0).
- **Spotting it** — A few words in the problem tell you that a window fits. The items must be neighbours. If the problem lets you leave items out, a window does not work.
  Word: contiguous — side by side, without gaps
  Word: substring — a contiguous part of a string: "bcd" in "abcde"
  Word: subsequence — some of the items, in their original order. You may leave items out: "ace" in "abcde"
  - Words that point to a window: "contiguous", "substring", "subarray of size k", "every window"
  - The word that rules it out: "subsequence"
  - How many there are: "abcd" has 10 substrings, but 16 subsequences if you count the empty one. With 20 letters it is 210 against more than a million
  Learn: [Subarray, substring and subsequence (GeeksforGeeks)](https://www.geeksforgeeks.org/dsa/subarraysubstring-vs-subsequence-and-programs-to-generate-them/) — read the text under "Subarray/Substring" and under "Subsequence", and skip the code
  Done: you can say which of "bc", "bd" and "db" is a substring of "abcd", which is only a subsequence, and which is neither.
### Pattern
```python
from collections import Counter

# Where in s does an anagram of p start?
def find_anagrams(s, p):
    need, have, out = Counter(p), Counter(), []
    for right, ch in enumerate(s):
        have[ch] += 1                      # the new letter enters
        if right >= len(p):
            left_ch = s[right - len(p)]    # the oldest letter leaves
            have[left_ch] -= 1
            if have[left_ch] == 0:
                del have[left_ch]
        if have == need:
            out.append(right - len(p) + 1)
    return out
```
**The idea:** the window always has the length of `p`. One letter enters, one leaves, and then you compare the two sets of counts. If the window ends at `right`, it starts at `right - len(p) + 1`.

With `s = "cbab"` and `p = "ab"`, `need` is one a and one b:

| right | Enters | Leaves | Window | have | Equal? | out |
|---|---|---|---|---|---|---|
| 0 | c | nothing yet | c | c: 1 | no | `[]` |
| 1 | b | nothing yet | cb | c: 1, b: 1 | no | `[]` |
| 2 | a | c | ba | b: 1, a: 1 | yes | `[1]` |
| 3 | b | b | ab | b: 1, a: 1 | yes | `[1, 2]` |

Why the `del`: before Python 3.10, a leftover `c: 0` made two Counters unequal. With `del` the code is right in every version.
### Solve
- 643 — Warm-up. Keep the largest sum, and divide by k only once, at the end. Start with the sum of the first window, not with 0, because all numbers can be negative.
  Asks: what is the largest average of k neighbours? `[1, 5, 3, 2]` with k = 2 gives 4.0, from 5 and 3.
- 567 — A permutation has the same length and the same counts as the word. So which window size do you need, and what do you compare?
  Asks: does `s2` contain a permutation of `s1`? With `s1 = "ab"` and `s2 = "cba"` the answer is true, because of "ba".
- 438 — The same idea, but collect every start instead of stopping at the first. Write today's pattern from memory. Then write it a second time with the `matches` counter.
  Asks: at which positions of `s` does an anagram of `p` start? `s = "xyyx"` and `p = "xy"` gives `[0, 2]`.
### Prove
- Q: Why is comparing two Counters inside the loop still linear?
  A: There are at most 26 different letters, so one comparison takes at most 26 small steps, however long the text is. In total that is at most 26 × n steps, which is O(n). If there were no limit on the number of different characters, you would use the `matches` counter instead.
- Q: Substring, subarray and subsequence: what is the difference?
  A: A substring (of a string) and a subarray (of a list) have no gaps. A subsequence keeps the order but may leave items out. With n items there are about n²/2 substrings, but 2^n subsequences, because each item is either in or out. So you can go through all substrings of a short text, but subsequences need a very different method.
### Read
- [Permutation in String, Leetcode 567 (NeetCode, video)](https://www.youtube.com/watch?v=UbyhOgBN834) — watch "Drawing Explanation" if the `matches` counter is still unclear
- [Permutation in String, explained (NeetCode)](https://neetcode.io/solutions/permutation-in-string) — read "Common Pitfalls" after you have solved problem 567

## Day 14: Variable-size sliding window
Goal: Let a window grow and shrink to find the longest or the shortest part of a list that follows a rule.
Time: 115 minutes
### Learn
- **Longest versus shortest** — Now nobody tells you the size of the window. The right end moves forward and adds one item per step. The left end moves forward only when the recipe says so. There are two recipes, and mixing them up is the most common mistake.
  Word: valid — the window follows the rule of the problem, such as "no letter twice"
  - Longest: add the new item. While the window is NOT valid, move left. Then record the length
  - Shortest: add the new item. While the window IS valid, record the length, then move left
  - Why they differ: for the longest window, you shrink only because you must. For the shortest, you shrink because you can
  - Start values: 0 for the longest, `float("inf")` (infinity) for the shortest. If it is still infinity at the end, no window was valid
  Learn: [Sliding Window Technique (CodeWithHarry)](https://www.codewithharry.com/tutorial/dsa-sliding-window) — read "How a Variable-Size Sliding Window Works" and "Longest vs Shortest Window: Where the Update Goes"
  Done: you can write both recipes from memory, in plain words.
- **Why nested loops are still O(n)** — A `while` inside a `for` looks like n × n steps. Here it is not, because the left end never goes back. It can move at most n times in the whole run, not n times for every step of the right end.
  - The count: right moves n times and left at most n times. Together that is at most 2n steps, so `O(n)`
  - Example: in "abba", without repeated letters, right moves 4 times and left moves 2 times. That is 6 steps, not 16
  - When two loops really are `O(n²)`: if the inner loop starts again from the beginning each time
  - A sentence for the interview: "Every item enters the window once and leaves it at most once"
  Learn: [Sliding Window Algorithm Code Template (labuladong)](https://labuladong.online/en/algo/essential-technique/sliding-window-framework/) — read only "Sliding Window Framework Overview", up to the end of the part "Why is it O(N)?". The code there is Java, but the text is enough
  Done: you can explain aloud, in two sentences, why the `while` inside the `for` does not make it `O(n²)`.
- **The replacement window** — You may change at most k letters, and you want the longest run of one letter. In any window, keep the most common letter and change all the others. So the window is valid when its length minus the count of the most common letter is at most k.
  - Example with k = 1: "aaba" has length 4 and three a's. One letter must change, so it is valid
  - Keep `max_count`: the highest count of one letter that you have seen in a window so far
  - Why you need not lower `max_count` when you shrink: the window shrinks only after it has reached the length `max_count + k`. To get longer than that, some letter needs a count higher than `max_count`. And then `max_count` is correct again
  Learn: [Longest Repeating Character Replacement, explained (NeetCode)](https://neetcode.io/solutions/longest-repeating-character-replacement) — read "Intuition" and "Algorithm" under "3. Sliding Window (Optimal)", and stop before the code
  Done: for k = 1 you can say why "aaba" is valid and "aabb" is not.
### Pattern
```python
# How long is the longest substring without a repeated letter?
def longest_unique(s):
    last, left, best = {}, 0, 0               # last: letter -> its latest position
    for right, ch in enumerate(s):
        if ch in last and last[ch] >= left:   # the repeat is INSIDE the window
            left = last[ch] + 1               # start right after the earlier one
        last[ch] = right
        best = max(best, right - left + 1)
    return best
```
**The idea:** remember where you last saw each letter. If a letter repeats inside the window, left jumps to the place right after its earlier position. This is the recipe for the longest window, with one jump instead of a `while` loop.

With `s = "abba"`:

| right | ch | Seen before at | Inside the window? | left | Window | best |
|---|---|---|---|---|---|---|
| 0 | a | never | no | 0 | a | 1 |
| 1 | b | never | no | 0 | ab | 2 |
| 2 | b | 1 | yes, 1 is not before left (0) | 2 | b | 2 |
| 3 | a | 0 | no, 0 is before left (2) | 2 | ba | 2 |
### Solve
- 3 — Write it twice. First with a set and a `while` loop that removes letters on the left until the new letter is unique. Then with the last positions, as in today's pattern. Test `"abba"`: the answer is 2.
  Asks: how long is the longest substring without a repeated letter? `"abcad"` gives 4, from "bcad".
- 209 — Use the recipe for the shortest window. While you write it, ask yourself why it needs positive numbers.
  Asks: how long is the shortest subarray with a sum of at least `target`? `[2, 1, 4, 3]` with target 6 gives 2, from `[4, 3]`. If there is none, the answer is 0.
- 424 — What makes a window valid? You need only its length and one count: how often its most common letter appears.
  Asks: you may change at most k letters. How long can a run of one single letter become? `"aabab"` with k = 1 gives 4, because "aaba" can become "aaaa".
### Prove
- Q: What property must a problem have for a sliding window to work?
  A: Being valid must be monotonic, which means that it changes in one direction only. For the longest window: if a window is valid, every smaller window inside it is valid too. For the shortest, every larger window around a valid one is valid too. Then left never has to go back. Negative numbers usually break this for sums. Look for the shortest part of `[5, -4, 3, 3]` with a sum of at least 6: the window finds length 4 and misses `[3, 3]`.
- Q: In "abba", why is the check `last[ch] >= left` needed?
  A: At the last "a", the earlier "a" is at position 0. The window already starts at 2, so that "a" is no longer in it. Without the check, left would jump back from 2 to 1. The window would be "bba", which has two b's, and the answer would be 3 instead of 2.
### Read
- [Minimum Size Subarray Sum, Leetcode 209 (NeetCode, video)](https://www.youtube.com/watch?v=aYqYMIqZx5s) — watch "Drawing Explanation" if the recipe for the shortest window is not clear yet
- [Longest Repeating Character Replacement, Leetcode 424 (NeetCode, video)](https://www.youtube.com/watch?v=gqXU1UyA8pk) — "Drawing Explanation" shows step by step why `max_count` need not go down

## Day 15: Hard sliding windows
Goal: Write "minimum window substring", a famous hard problem, without bugs in 20 minutes.
Time: 120 minutes
### Learn
- **Need, have and missing** — You look for a window that contains all the letters of a word `t`. Keep two things: `need`, a dictionary with how many of each letter you still need, and `missing`, one number: how many letters are missing in total. At 0, the window has everything.
  Word: surplus — more of something than you need
  - How to read `need[ch]`: above 0, the letter is still needed. At 0, there is enough. Below 0, there is a surplus
  - When a letter enters: if its `need` is above 0, lower `missing` by 1. Then always lower its `need` by 1
  - When a letter leaves: raise its `need` by 1. If it is now above 0, raise `missing` by 1
  - Example: `t = "aab"` starts with a: 2, b: 1 and 3 missing. After "aaa" it is a: -1, b: 1 and 1 missing
  Learn: [Minimum Window Substring, explained (NeetCode)](https://neetcode.io/solutions/minimum-window-substring) — read "Intuition" and "Algorithm" under "2. Sliding Window". It uses two numbers, `have` and `need`, instead of one
  Done: for `t = "aab"` you can say what you have after "bb" enters: a: 2, b: -1 and 2 missing.
- **Shrink to the tightest window** — When nothing is missing, the window is valid, but it may be longer than necessary. So use the recipe for the shortest window: record it, drop the letter on the left, and repeat while nothing is missing.
  - What you can drop for free: a surplus letter, or one that is not in `t`. The window stays valid
  - What ends the loop: dropping a letter that was needed. Then something is missing, and the right end moves on
  - Store only the length and the start of the best window. Cut out the text once, at the end, because every cut copies letters
  - Why `min` works on the pairs: Python compares tuples by the first value, so the shorter length wins
  Learn: [Minimum Window Substring, Leetcode 76 (NeetCode, video)](https://www.youtube.com/watch?v=jSto0O4AJbM) — watch "Drawing Linear Solution" and stop before the coding part
  Done: you can shrink "baac" for `t = "ca"` by hand: "baac", "aac", "ac", then stop.
- **At most K of something** — Many problems tell a different story but ask the same question: what is the longest window with at most k of something? Translate the story into this sentence first. Then the code is the recipe for the longest window.
  Word: distinct — different from each other: `[1, 2, 2]` has 2 distinct values
  - "You have two baskets, and each holds one kind of fruit": the longest window with at most 2 distinct values
  - "You may turn k zeros into ones": the longest window with at most k zeros
  - What to keep: for zeros, one number is enough. For distinct values, keep a dictionary with counts
  - When a count falls to 0, delete the key. Otherwise `len(count)` still counts a value that is gone
  Learn: [Variable Length Sliding Window (Hello Interview)](https://www.hellointerview.com/learn/code/sliding-window/variable-length) — read "Problem: Fruit Into Baskets" and "Template". This is problem 904, so close the page before you write your own code
  Done: you can turn both stories into a sentence that starts with "the longest window with at most".
### Pattern
```python
from collections import Counter

# What is the shortest part of s that contains all the letters of t?
def min_window(s, t):
    need, missing = Counter(t), len(t)
    left, best = 0, (float("inf"), 0)      # best: (length, start)
    for right, ch in enumerate(s):
        if need[ch] > 0:                   # this letter was really needed
            missing -= 1
        need[ch] -= 1
        while missing == 0:                # valid: record it, then drop one letter
            best = min(best, (right - left + 1, left))
            need[s[left]] += 1
            if need[s[left]] > 0:          # we dropped a needed letter
                missing += 1
            left += 1
    size, start = best
    return "" if size == float("inf") else s[start:start + size]
```
**The idea:** grow until nothing is missing, then shrink until something is missing, and repeat. `float("inf")` is infinity. If the length is still infinity at the end, no window was valid.

With `s = "baac"` and `t = "ca"`:

| Step | Window | need c | need a | missing | What it means |
|---|---|---|---|---|---|
| b enters | b | 1 | 1 | 2 | b is not in `t`, so `missing` stays |
| a enters | ba | 1 | 0 | 1 | this a was needed |
| a enters | baa | 1 | -1 | 1 | a second a is a surplus |
| c enters | baac | 0 | -1 | 0 | valid: record length 4 |
| b leaves | aac | 0 | -1 | 0 | still valid: record length 3 |
| a leaves | ac | 0 | 0 | 0 | still valid: record length 2 |
| a leaves | c | 0 | 1 | 1 | an a is missing, so stop shrinking |

The answer is "ac".
### Solve
- 1004 — Translate the story first: the longest window with at most k zeros. You need only one number: how many zeros are in the window.
  Asks: you may turn at most k zeros into ones. How long can a run of ones become? `[1, 0, 1, 1, 0, 0]` with k = 1 gives 4.
- 904 — Translate first: the longest window with at most 2 distinct values. Use a dictionary with counts.
  Asks: each number is a kind of fruit. You pick fruit from trees that stand side by side, but only two kinds. How many can you pick? `[1, 2, 3, 3, 2]` gives 4.
- 76 — The classic hard one, and today's pattern. Write it from memory. Write it three times this week, on three different days.
  Asks: what is the shortest part of `s` that contains all the letters of `t`, each as often as in `t`? `s = "cabba"` and `t = "ab"` gives "ab". If there is none, return an empty string.
### Prove
- Q: Why use one `missing` integer instead of comparing maps?
  A: A map is a dictionary, here with letter counts. Comparing two of them costs up to one step per different letter, and you would do it at every move of the window. The integer changes only when a needed letter enters or leaves. So checking if the window is valid is one comparison with 0, which is O(1).
- Q: What is the complexity of minimum window substring?
  A: The time is O(|s| + |t|), where |s| means the length of s. Counting `t` takes one pass. Then right and left each go over `s` once and never go back. The extra space is one count per different character, so it depends on the size of the alphabet and not on the length of the text.
### Read
- [Minimum Window Substring, explained (NeetCode)](https://neetcode.io/solutions/minimum-window-substring) — read "Common Pitfalls" after you have solved problem 76
- [Max Consecutive Ones III, Leetcode 1004 (Greg Hogg, video)](https://www.youtube.com/watch?v=HsGKI02yw6M) — "Sliding window logic" explains the version with zeros

## Day 16: Counting windows with "at most"
Goal: Count how many subarrays have EXACTLY k of something, such as exactly 2 distinct values.
Time: 125 minutes
### Learn
- **Exactly = atMost(k) − atMost(k−1)** — How many subarrays have exactly 2 distinct values? One window cannot count them. But it easily counts those with at most 2, and those with at most 1. Subtract the second number from the first, and only the subarrays with exactly 2 are left.
  Word: monotonic — changing in one direction only. "At most k" is monotonic: a valid window stays valid when you make it smaller
  - Why "exactly k" is not monotonic: if you make a window with exactly 2 distinct values smaller, it may have only 1
  - Example: in `[1, 2, 1]`, 6 subarrays have at most 2 distinct values and 3 have at most 1. So `6 - 3 = 3` have exactly 2
  - The cost: two passes over the list, which is still `O(n)`
  Learn: [Subarrays with K Different Integers, explained (NeetCode)](https://neetcode.io/solutions/subarrays-with-k-different-integers) — read "Intuition" and "Algorithm" under "2. Sliding Window"
  Done: for `[1, 2, 2]` you can count by hand: 6 subarrays with at most 2 distinct values, 4 with at most 1, so 2 with exactly 2.
- **Counting by right end** — After you shrink, `left` is the first start that gives a valid window. Every later start, up to `right`, works too, because smaller windows stay valid. So at each step you add `right - left + 1` subarrays. All of them end at `right`.
  - Example: `[1, 2, 1]` with k = 2. At the last item, left is 0 and right is 2. Add 3: `[1, 2, 1]`, `[2, 1]` and `[1]`
  - The total for this list: `1 + 2 + 3 = 6`
  - Why nothing is counted twice: every subarray ends at exactly one position
  - A common mistake: adding 1 for each valid window. That counts only the longest one at each end
  Learn: [Count Number of Nice Subarrays, explained (NeetCode)](https://neetcode.io/solutions/count-number-of-nice-subarrays) — read "Intuition" and "Algorithm" under "2. Sliding Window (At Most K)". There, "every suffix" means: every subarray with this same end
  Done: for `[1, 2, 1]` and k = 1 you can find the amounts to add, 1, 1 and 1, and the total 3.
- **The alternative** — For "exactly k odd numbers" there is a second way. Write 1 for each odd number and 0 for each even number. Then the sum of a subarray is the number of its odd numbers. So the question becomes "subarray sum equals k", which you solved on day 5.
  - Example: `[2, 1, 2, 3]` becomes `[0, 1, 0, 1]`
  - In Python: `x % 2` gives 1 for an odd number and 0 for an even one
  - The difference in memory: counting odd numbers in a window needs `O(1)` extra space. The dictionary of running totals can need `O(n)`
  - Why it pays to know both: interviewers like to ask "Can you do it in a different way?"
  Learn: [Binary Subarrays with Sum, explained (NeetCode)](https://neetcode.io/solutions/binary-subarrays-with-sum) — read "Intuition" and "Algorithm" under "2. Prefix Sum + Hash Map". It is the same problem after the change to 0 and 1
  Done: for `[2, 1, 2, 3]` and k = 1 you can find all 6 subarrays with exactly one odd number, and get 6 from the dictionary too.
### Pattern
```python
from collections import defaultdict

# How many subarrays have at most k distinct values?
def at_most_k_distinct(nums, k):
    count, left, total = defaultdict(int), 0, 0
    for right, x in enumerate(nums):
        count[x] += 1
        while len(count) > k:              # too many distinct values: shrink
            count[nums[left]] -= 1
            if count[nums[left]] == 0:
                del count[nums[left]]
            left += 1
        total += right - left + 1          # all valid subarrays that end here
    return total

def exactly_k_distinct(nums, k):
    return at_most_k_distinct(nums, k) - at_most_k_distinct(nums, k - 1)
```
**The idea:** the loop is the recipe for the longest window. Only the last line is different: it adds up subarrays instead of keeping the longest length.

With `nums = [1, 2, 1, 3]` and k = 2, `at_most_k_distinct` does this:

| right | x | left after shrinking | Window | Add | total |
|---|---|---|---|---|---|
| 0 | 1 | 0 | `[1]` | 1 | 1 |
| 1 | 2 | 0 | `[1, 2]` | 2 | 3 |
| 2 | 1 | 0 | `[1, 2, 1]` | 3 | 6 |
| 3 | 3 | 2 | `[1, 3]` | 2 | 8 |

With k = 1 the same function gives 4. So `8 - 4 = 4` subarrays have exactly 2 distinct values: `[1, 2]`, `[2, 1]`, `[1, 2, 1]` and `[1, 3]`.
### Solve
- 1248 — Solve it twice. First with the subtraction: your "at most" function now counts odd numbers, not distinct values. Then with 1 for odd, 0 for even and the dictionary from day 5.
  Asks: how many subarrays contain exactly k odd numbers? `[2, 1, 2, 3]` with k = 1 gives 6.
- 992 — Exactly k distinct values. Write today's "at most" function from memory and call it twice.
  Asks: how many subarrays have exactly k different values? `[1, 2, 2]` with k = 2 gives 2: `[1, 2]` and `[1, 2, 2]`.
- redo 76 — Start with an empty file. You have 20 minutes and no hints. If you get stuck, write the reason in your error log.
  Asks: what is the shortest part of `s` that contains all the letters of `t`? `s = "abbca"` and `t = "ac"` gives "ca".
### Prove
- Q: Why can't one window count subarrays with exactly k distinct values?
  A: Fix the right end and look at all starts. Early starts give too many distinct values, late starts give too few. The good ones lie in between. In `[1, 2, 1, 1, 3]` with k = 2, for subarrays that end at the last item, only the starts 2 and 3 work. One left pointer can mark only one end of this range. Two "at most" counts give you both ends.
- Q: Why add `right - left + 1` each step?
  A: It is the number of valid subarrays that END at right: one for each start from left to right. Every subarray has exactly one right end. So if you add these numbers up over all right ends, each valid subarray is counted exactly once.
### Read
- [Count Number of Nice Subarrays, Leetcode 1248 (NeetCodeIO, video)](https://www.youtube.com/watch?v=4zNK0rhFfcA) — watch "Drawing Explanation" after your own solution
- [Subarrays with K Different Integers, explained (NeetCode)](https://neetcode.io/solutions/subarrays-with-k-different-integers) — read "Common Pitfalls" after you have solved problem 992

## Day 17: Stacks
Goal: Use a stack when the most recent unfinished thing must be finished first.
Time: 95 minutes
### Learn
- **Last opened, first closed** — A stack is like a pile of plates. You put a new plate on top, and you take the top plate off first. That fits brackets: in `([])` the `[` was opened last, so it must be closed first.
  Word: stack — a list where you add and remove items only at one end, called the top
  Word: push and pop — to push is to put an item on top, and to pop is to take the top item off
  - In Python, a normal list does it: `stack.append(x)` pushes, `stack.pop()` pops, and `stack[-1]` looks at the top. Each is `O(1)`
  - Where you meet it: brackets inside brackets, functions that call functions, and the "undo" of an editor
  - Before every pop: check that the stack is not empty, because `[].pop()` is an error
  - At the end: check that the stack IS empty. What is left was never closed
  Learn: [Stack Overview (Hello Interview)](https://www.hellointerview.com/learn/code/stack/overview) — read "Fundamentals", "Using an Array as a Stack" and "Nested Sequences"
  Done: you can write down the stack after each character of `([]{})`. It is empty at the end.
- **Carry extra state in each entry** — A "min stack" must tell you its smallest value in O(1) at any time. The trick: with every value, also store the smallest value so far. When you pop the top pair, the pair below still knows the older minimum.
  - Example: push 5, 3, 4. The stack is `(5, 5)`, `(3, 3)`, `(4, 3)`, so the minimum is 3. After two pops it is 5 again
  - Why one variable for the minimum is not enough: when the 3 is gone, you no longer know the minimum before it
  - The idea behind it, which returns on day 49: store what you need to go back one step
  - A second version stores each value minus the minimum before it. So 5, 3, 4 becomes 0, -2, 1. A negative number means "this value was a new minimum"
  Learn: [Min Stack, explained (NeetCode)](https://neetcode.io/solutions/min-stack) — read "Intuition" and "Algorithm" under "2. Two Stacks" and under "3. One Stack". It uses a second stack instead of pairs
  Done: you can write down the pairs after pushing 6, 2, 7, 1, and the minimum after each of two pops: 2 and 2.
- **Evaluating postfix** — In postfix notation the sign comes after its two numbers: `3 4 +` means 3 + 4. A stack works it out. Push every number. When a sign comes, pop two numbers, calculate, and push the result.
  Word: postfix — this way of writing. Another name is Reverse Polish Notation
  Word: operator — a sign such as + or *. The numbers it works on are its operands
  - The order matters: the number you pop FIRST is the one on the RIGHT. `7 2 -` means 7 - 2, so 5
  - Example: `8 3 1 - /` is first 3 - 1 = 2, and then 8 / 2 = 4
  - Dividing: problem 150 cuts off the part after the point, so -3.5 becomes -3. Use `int(-7 / 2)`, which gives -3. But `-7 // 2` gives -4, because `//` always rounds down
  Learn: [Infix, Prefix and Postfix Expressions (Bradfield)](https://bradfieldcs.com/algos/stacks/infix-prefix-and-postfix-expressions/) — read only the last section, "Postfix Evaluation"
  Done: you can work out `4 1 2 + -` by hand with a stack and get 1.
### Pattern
```python
# Is every bracket closed by the right partner, in the right order?
def is_valid(s):
    pairs, stack = {")": "(", "]": "[", "}": "{"}, []
    for ch in s:
        if ch in pairs:                # a closing bracket
            if not stack or stack.pop() != pairs[ch]:
                return False
        else:                          # an opening bracket waits on the stack
            stack.append(ch)
    return not stack                   # leftovers were never closed
```
**The idea:** the stack holds the open brackets that wait for their partner. A closing bracket must fit the one on top, because that one was opened last.

With `s = "([]{})"`:

| ch | What happens | Stack after it, top on the right |
|---|---|---|
| ( | push | `(` |
| [ | push | `( [` |
| ] | pop `[`, it fits | `(` |
| { | push | `( {` |
| } | pop `{`, it fits | `(` |
| ) | pop `(`, it fits | empty |

The stack is empty, so the answer is True. With `"([)]"` the third character pops `[`, but `)` needs `(`. So the answer is False.
### Solve
- 20 — Today's pattern. Test `"]"`, `"["` and `"([)]"`: all three must give false, and each for a different reason.
  Asks: is every bracket closed by the right type and in the right order? `"([]{})"` gives true.
- 155 — Every action must be O(1). Start with pairs of value and minimum. Then do it a second time, with one stack that stores differences.
  Asks: build a stack that can also tell you its smallest value. After pushing 5, 3 and 4 it is 3. After two pops it is 5.
- 150 — Mind the order of the two numbers, and how you round when you divide. `"-7"` is a number and `"-"` is a sign, so check if the text is exactly one of the four signs.
  Asks: calculate the value of a postfix expression. `["2", "3", "+", "4", "*"]` gives 20.
### Prove
- Q: How would you build a queue from two stacks, and what does it cost?
  A: A queue gives items back in the order they came: first in, first out. Push new items on an inbox stack. To take one out, pop from an outbox stack. If the outbox is empty, first move everything from the inbox to it, which turns the order around. Each item is moved only once, so every action is O(1) amortised, even if one single move is slow.
- Q: Why is a list good as a stack but bad as a queue?
  A: A stack uses only the end of the list, and `append` and `pop` are O(1) there. A queue must remove the first item. `pop(0)` shifts all the other items one place to the left, which is O(n). For a queue, use `collections.deque`, which is O(1) at both ends.
### Read
- [Data Structures (Python tutorial)](https://docs.python.org/3/tutorial/datastructures.html#using-lists-as-stacks) — the short sections "Using Lists as Stacks" and "Using Lists as Queues"
- [Implement Queue using Stacks, Leetcode 232 (NeetCodeIO, video)](https://www.youtube.com/watch?v=eanwa3ht3YQ) — "Drawing Explanation" shows the inbox and the outbox with pictures

## Day 18: Stacks for nested structure
Goal: Read a text with groups inside groups, such as `3[a2[c]]`, and calculate `3+2*4` in the right order.
Time: 115 minutes
### Learn
- **Save context, then restore** — In `3[a2[c]]`, the inner group must be finished before the outer one. So at each `[`, save your unfinished work on the stack and start with a clean page. At each `]`, take the old work back.
  Word: nested — one inside another, like the group `2[c]` inside `3[...]`
  Word: context — here, all you need to continue later: the text so far and the number before the `[`
  - Inside out: `2[c]` is "cc", so the inside of the outer group is "acc". Three times that is "accaccacc"
  - At `[`: push the pair (text so far, number), then set both back to "" and 0
  - At `]`: pop the pair. The new text is the old text, plus the current text repeated that many times
  - Function calls work the same way: Python saves where you were, runs the inner function, and goes on. On day 31 you learn recursion. Then solve this problem again with it, and compare
  Learn: [Decode String (Hello Interview)](https://www.hellointerview.com/learn/code/stack/decode-string) — read "Explanation"
  Done: you can say what is on the stack in `3[a2[c]]` just after the second `[`: ("", 3) and ("a", 2).
- **Operator priority** — Multiplying and dividing come before adding and subtracting. A stack takes care of that. Numbers to add wait on the stack. For a multiplication or a division, change the top number at once. At the end, add up the stack.
  - For + and -: push the number, with a minus in front for -. So `9-4` becomes 9 and -4
  - For * and /: pop the top number, calculate with the new number, and push the result
  - When to do it: you see a sign before you have read the number after it. So remember the sign, and apply it when the NEXT sign appears
  - The last number has no sign after it. Add an extra "+" at the end of the text, so it is not forgotten
  - Example: `3+2*4` gives the stacks `[3]`, `[3, 2]` and `[3, 8]`. The sum is 11
  Learn: [Basic Calculator II, explained (NeetCode)](https://neetcode.io/solutions/basic-calculator-ii) — read "Intuition" and "Algorithm" under "1. Stack", and then "Forgetting to Process the Last Number"
  Done: you can write down the stack for `14-3/2` step by step: `[14]`, `[14, -3]`, `[14, -1]`, so 13.
- **Splitting as a tool** — Reading a text letter by letter needs many `if` lines. Sometimes you can cut it into useful parts first. Then you only decide what to do with each part. A path to a folder, such as `/home/user`, is a good example: cut it at each `/`.
  - What you get: `"/a//b/./c/".split("/")` gives `["", "a", "", "b", ".", "c", ""]`
  - Skip "" and ".": an empty part comes from an extra `/`, and "." means "this same folder"
  - At ".." go one folder up: pop, but only if the stack is not empty
  - Everything else is a name, so push it. Even "..." is a name
  - Put it together again: `"/" + "/".join(stack)`
  Learn: [Simplify Path, explained (NeetCode)](https://neetcode.io/solutions/simplify-path) — read "Intuition" and "Algorithm" under "2. Stack - II", and stop before the code
  Done: you can say what the stack holds after each part of `/x/../y/`, and that the answer is `/y`.
### Pattern
```python
# "2[a3[b]]" means: a and three b's, and all of that two times
def decode(s):
    stack, cur, num = [], "", 0
    for ch in s:
        if ch.isdigit():
            num = num * 10 + int(ch)        # numbers can have more than one digit
        elif ch == "[":
            stack.append((cur, num))        # save the unfinished work
            cur, num = "", 0                # and start with a clean page
        elif ch == "]":
            prev, times = stack.pop()       # take the old work back
            cur = prev + cur * times
        else:
            cur += ch
    return cur
```
**The idea:** `cur` is the text of the group you are in. All outer groups wait on the stack. In Python, `"b" * 3` gives "bbb".

With `s = "2[a3[b]]"`:

| ch | stack after it | cur | num |
|---|---|---|---|
| 2 | empty | "" | 2 |
| [ | ("", 2) | "" | 0 |
| a | ("", 2) | "a" | 0 |
| 3 | ("", 2) | "a" | 3 |
| [ | ("", 2), ("a", 3) | "" | 0 |
| b | ("", 2), ("a", 3) | "b" | 0 |
| ] | ("", 2) | "abbb" | 0 |
| ] | empty | "abbbabbb" | 0 |

At the first `]`, `prev` is "a", `times` is 3 and `cur` is "b", so the new `cur` is "a" + "bbb".

Why `num * 10`: in "12", you read the 1 first. Then comes the 2, and 1 × 10 + 2 = 12.
### Solve
- 71 — Split at "/", then use a stack of folder names. Test `"/../"`, which gives "/", and `"/a//b/./c/"`, which gives "/a/b/c".
  Asks: write the shortest form of a path to a folder. "." means this folder, and ".." means one folder up. `"/x/../y/"` gives "/y".
- 394 — Write today's pattern from memory. Test `"10[a]"`, a number with two digits, and a group inside a group.
  Asks: `3[ab]` means "ab" three times. Write out the whole text. `"2[a3[b]]"` gives "abbbabbb".
- 227 — Don't use `eval`, the Python function that would do the whole calculation for you. When you read a sign, which one do you apply now: this one, or the one before it? Skip the spaces.
  Asks: calculate a text with +, -, * and /, without brackets. When you divide, cut off the part after the point. `"3+2*4"` gives 11 and `"14-3/2"` gives 13.
### Prove
- Q: How would you extend the calculator to support parentheses?
  A: A part in brackets is a small calculation of its own, and its result is one number. At "(", save the current state (the stack of numbers and the last sign) on another stack, and start with a clean page. At ")", finish the inner calculation, take the old state back, and use the result like a normal number. You can also write a function that calls itself for the inner part. Then all calls must share one position in the text.
- Q: What is the relation between recursion and a stack?
  A: Recursion means that a function calls itself. For each call, Python puts a frame on a stack. The frame holds the local variables and the place to return to. So you can rewrite any recursion with a stack of your own. This helps when the recursion is very deep, because Python stops at about 1000 calls inside each other by default.
### Read
- [Parsing Expressions (Crafting Interpreters)](https://craftinginterpreters.com/parsing-expressions.html) — only "Ambiguity and the Parsing Game": how a real programming language decides what to calculate first. This is hard, so it is fine to skip it
- [Decode String, Leetcode 394 (NeetCode, video)](https://www.youtube.com/watch?v=qB0zZpBJlh8) — watch "Drawing Explanation" if you want to see the stack drawn step by step

## Day 19: Monotonic stack
Goal: Find the next larger or smaller number for every position of a list, in one pass.
Time: 105 minutes
### Learn
- **What the stack holds** — For every number, you look for the first larger number to its right. Until it comes, the number waits on a stack. A new number is the answer for every smaller number that still waits.
  Word: next greater element — the first larger number to the right. In `[5, 2, 4, 7]` it is 7 for the 5, and 4 for the 2
  Word: monotonic stack — a stack whose values never go up from bottom to top, or never go down
  - One step: while the top is smaller than the new number, pop it and write down its answer. Then push the new number
  - Why it is enough to look at the top: it is the smallest number that waits. If the new number does not beat the top, it beats none of them
  - Numbers that still wait at the end have no answer. So fill the list of answers with -1 at the start
  Learn: [Monotonic Stack (Hello Interview)](https://www.hellointerview.com/learn/code/stack/monotonic-stack) — read "Problem: Next Greater Element", up to "Next Smaller Element"
  Done: for `[5, 2, 4, 7]` you can say why the 4 pops the 2 but not the 5.
- **Choosing the direction** — Next or previous, greater or smaller: that makes four questions. One recipe answers them all. Only two things change: which values you pop, and when you read the answer.
  - Next greater: pop the smaller values. Each popped value has found its answer, the new number
  - Next smaller: pop the larger values. Again, the answer comes when a value is popped
  - Previous greater: pop the smaller and the equal values. What is on top now is the answer for the new number. Read it just before you push
  - Previous smaller: pop the larger and the equal values, and read the top in the same way
  - Remember: if you look for something greater, the values on the stack go down from bottom to top. If you look for something smaller, they go up. Copy the four cases as a table into your notes
  Learn: [Monotonic Stack (CodeWithHarry)](https://www.codewithharry.com/tutorial/dsa-monotonic-stack) — read "Next Smaller, Previous Greater and Previous Smaller", with its table
  Done: for the 5 in `[6, 2, 5, 3]` you can give all four answers: next greater none, next smaller 3, previous greater 6, previous smaller 2.
- **Store indices, not values** — Put the position (index) on the stack, not the number. From the index `i` you get the number with `nums[i]`, and you can also calculate how far apart two places are. From a number alone, you cannot.
  - Distance: if the number at index 3 is the answer for index 0, the answer is 3 - 0 = 3 places away
  - `<` or `<=`? Ask what an equal number should do. In `[4, 4, 6]`, the next greater number of the first 4 is 6. So the second 4 must not pop it, and you need `<`
  - With `<=`, the first 4 would get the answer 4, which is wrong. Only inputs with equal numbers show this mistake, so always test one
  Learn: [Daily Temperatures, explained (NeetCode)](https://neetcode.io/solutions/daily-temperatures) — read "Intuition" and "Algorithm" under "2. Stack", and then "Common Pitfalls". It puts pairs of temperature and index on the stack, which also works
  Done: you can say which of `<` and `<=` gives `[6, 6, -1]` for `[4, 4, 6]`, and why.
### Pattern
```python
# For each number: the first larger number to its right, or -1
def next_greater(nums):
    ans, stack = [-1] * len(nums), []    # the stack holds indices that wait
    for i, x in enumerate(nums):
        while stack and nums[stack[-1]] < x:
            ans[stack.pop()] = x         # x is the answer for that index
        stack.append(i)                  # now i waits for its own answer
    return ans
```
**The idea:** every index waits on the stack until a larger number arrives. `stack[-1]` is the index on top, so `nums[stack[-1]]` is its number.

With `nums = [5, 2, 4, 7]`:

| i | x | What happens | Waiting (index: number) | ans |
|---|---|---|---|---|
| 0 | 5 | nobody waits, push 0 | 0: 5 | -1, -1, -1, -1 |
| 1 | 2 | 5 is not smaller than 2, push 1 | 0: 5, 1: 2 | -1, -1, -1, -1 |
| 2 | 4 | pop index 1. 5 is not smaller than 4, push 2 | 0: 5, 2: 4 | -1, 4, -1, -1 |
| 3 | 7 | pop index 2, pop index 0, push 3 | 3: 7 | 7, 4, 7, -1 |

Index 3 is still waiting at the end, so its answer stays -1.
### Solve
- 496 — Forget the small list at first. Find the next greater number for every number of the large list, and store it in a dictionary: number to answer. Then look up the numbers of the small list.
  Asks: for each number of the first list, find the next larger number in the second list, or -1. No number appears twice in a list. `[2, 5]` and `[5, 2, 4, 7]` give `[4, 7]`.
- 739 — This is today's pattern, but what do you write down when you pop an index: the number, or something you calculate from the two indices?
  Asks: how many days must you wait for a warmer day? Write 0 if it never comes. `[20, 18, 19, 23]` gives `[3, 1, 1, 0]`.
- 901 — The prices arrive one by one, so you never see the whole list. Push pairs: the price, and the number of days it covers. What happens to the days of a pair when you pop it?
  Asks: you get one price per day. For how many days in a row, up to and including today, was the price at most as high as today? The prices 30, 10, 20, 20, 40 give 1, 1, 2, 3, 5.
### Prove
- Q: Why is a monotonic stack O(n)?
  A: Each index is pushed once and popped at most once. So in the whole run there are at most n pushes and n pops, together 2n. One single step of the `for` loop can pop many items. But each of them was pushed earlier, and it can never be popped again.
- Q: How do you handle a circular array for next greater element?
  A: In a circular array, the first item comes again after the last one. So go around twice: let `i` run from 0 to 2n - 1, and read the number at `i % n`. Push only in the first round. The second round only gives answers to those that still wait. For `[3, 1, 2]`, the 2 at the end now finds the 3 at the start, so the result is `[-1, 2, 3]`.
### Read
- [Daily Temperatures, Leetcode 739 (NeetCode, video)](https://www.youtube.com/watch?v=cTBiBSnjO3c) — "Drawing Explanation" draws the stack step by step
- [Online Stock Span, Leetcode 901 (NeetCode, video)](https://www.youtube.com/watch?v=slYh0ZNEqSw) — watch "Intuition" if the pairs in 901 are not clear

## Day 20: Monotonic stack for areas and contributions
Goal: Find the largest rectangle under a row of bars, and add up the smallest values of all subarrays without listing them.
Time: 140 minutes
### Learn
- **Largest rectangle** — Picture bars side by side, each 1 wide. A rectangle as high as one bar can grow to both sides until it meets a shorter bar. So you need the first shorter bar on both sides. A monotonic stack finds both in one pass.
  Word: histogram — a chart made of bars that stand side by side
  Word: sentinel — an extra value at the edge of a list, so the code needs no special case
  - The stack holds indices, and the heights go up from bottom to top
  - When a shorter bar arrives at `i`, pop the taller ones. For a popped bar, the right limit is `i`, and the left limit is the new top of the stack
  - The width is what lies between the two limits: `i - stack[-1] - 1`
  - Sentinels: -1 at the bottom of the stack is a wall on the left. A bar of height 0 at the end pops all the others
  Learn: [Largest Rectangle in Histogram (Hello Interview)](https://www.hellointerview.com/learn/code/stack/largest-rectangle-in-histogram) — read "Explanation", up to the end of "Emptying the Stack"
  Done: for the heights `[2, 5, 4, 1]` you can say why the rectangle of the bar 4 is 2 wide.
- **From 1D to 2D** — Now look for the largest rectangle of ones in a grid. Stand on one row and look up: in each column, count the ones above you without a gap. These counts are bars. So each row gives you a histogram, and you already know how to solve that.
  - For the next row: a "1" makes the bar of its column 1 higher. A "0" sets it back to 0, because a rectangle cannot pass through a zero
  - Example: the rows `110` and `111` give the bars `[1, 1, 0]` and then `[2, 2, 1]`. The best area is 2 on the first row and 4 on the second
  - Work: one pass per row, so `O(rows × cols)` in total. That is the size of the grid, and you cannot do better, because you must read every cell
  - On LeetCode the cells are the texts "1" and "0", not numbers
  Learn: [Maximal Rectangle, explained (NeetCode)](https://neetcode.io/solutions/maximal-rectangle) — read "Intuition" and "Algorithm" under "2. Histogram + Monotonic Stack", and then "Common Pitfalls"
  Done: you can write the bars for each row of `101`, `111`, `110`. The last row gives `[3, 2, 0]`.
- **Contribution technique** — You want the sum of the smallest values of all subarrays. Don't list the subarrays. Ask each number: in how many subarrays are you the smallest? Multiply the number by that count, and add the results.
  Word: contribution — the part that one number adds to the total
  - The count is the number of possible left ends times the number of possible right ends. Each side stops before the first smaller number
  - Example `[4, 1, 3]`: the 1 has 2 left ends and 2 right ends, so it is the smallest in 4 subarrays. The total is 4 × 1 + 1 × 4 + 3 × 1 = 11
  - Equal numbers: in `[2, 2]`, both could claim the whole list, and you get 8 instead of 6. So stop at a smaller number on the left, but at a smaller or equal one on the right
  Learn: [Sum of Subarray Minimums, explained (NeetCode)](https://neetcode.io/solutions/sum-of-subarray-minimums) — read "Intuition" and "Algorithm" under "2. Monotonically Increasing Stack (Two Pass)", and then "Double Counting with Duplicate Elements"
  Done: you get 11 for `[4, 1, 3]` in both ways: from a list of all 6 subarrays, and from the contributions.
### Pattern
```python
# The largest rectangle that fits under the bars
def largest_rectangle(heights):
    stack, best = [-1], 0                     # -1 is the wall on the left
    for i, h in enumerate(heights + [0]):     # the last bar, 0, pops all the others
        while stack[-1] != -1 and heights[stack[-1]] >= h:
            height = heights[stack.pop()]
            width = i - stack[-1] - 1         # stack[-1] is now the left limit
            best = max(best, height * width)
        stack.append(i)
    return best
```
**The idea:** a bar waits on the stack until a bar arrives that is not taller. At that moment you know both limits, so you calculate its rectangle.

With `heights = [2, 5, 4, 1]`:

| i | h | Popped bar: width, area | stack after it | best |
|---|---|---|---|---|
| 0 | 2 | none | -1, 0 | 0 |
| 1 | 5 | none | -1, 0, 1 | 0 |
| 2 | 4 | bar 5: 2 - 0 - 1 = 1, area 5 | -1, 0, 2 | 5 |
| 3 | 1 | bar 4: 3 - 0 - 1 = 2, area 8 | | 8 |
| | | bar 2: 3 - (-1) - 1 = 3, area 6 | -1, 3 | 8 |
| 4 | 0 | bar 1: 4 - (-1) - 1 = 4, area 4 | -1, 4 | 8 |

The bar 4 can also use the place of the 5, because the 5 is taller. That is why its width is 2.
### Solve
- 84 — First write today's pattern from memory. Then draw the stack on paper for each step of `[2,1,5,6,2,3]`. The answer is 10. Also test two equal bars, `[3, 3]`, which give 6.
  Asks: what is the largest rectangle that fits under the bars? `[2, 5, 4, 1]` gives 8.
- 85 — Call your function from 84 once for each row. All you have to write is how the bars change from one row to the next.
  Asks: how many cells has the largest rectangle that contains only ones? The rows `110` and `111` give 4.
- 907 — For each number, find the first smaller one on the left and the first smaller or equal one on the right. The sum gets huge, so LeetCode wants only the remainder: return `total % (10**9 + 7)`.
  Asks: add up the smallest values of all subarrays. `[4, 1, 3]` gives 11.
### Prove
- Q: When bar j is popped at i, why is the width `i - stack[-1] - 1`?
  A: Bar i is the first bar on the right that is not taller than bar j. The new top of the stack is the first shorter bar on the left. All bars strictly between these two are at least as tall as j, so the rectangle covers exactly them. With equal bars, the first one gets a width that is too small. But the last of the equal bars gets the full width, so the best area is still right.
- Q: How does the contribution technique avoid O(n^2)?
  A: It changes what you count. A list has about n²/2 subarrays, and finding the minimum of each one takes at least that much work. Instead, you go through the n numbers and ask how many subarrays each number is the minimum of. The stack finds the limits for all numbers in `O(n)`, and then each count is one multiplication.
### Read
- [Largest Rectangle in Histogram, Leetcode 84 (NeetCode, video)](https://www.youtube.com/watch?v=zx5Sw9130L0) — watch "Intuition" and "Conceptual Algorithm" if you want to see the bars drawn
- [Finding the largest zero submatrix (cp-algorithms)](https://cp-algorithms.com/dynamic_programming/zero_matrix.html) — the idea of 85 once more, for zeros instead of ones. It is written for programming contests, so it is fine to skip it

## Day 21: Monotonic deque
Goal: Get the largest or smallest number of every window in O(n), without searching each window again.
Time: 135 minutes
### Learn
- **Drop hopeless elements** — A window of size k moves along a list, and you want its largest number after every step. The trick: forget the numbers that can never be the largest again. The others form a line, with the largest in front.
  Word: monotonic deque — a deque whose values only go down from front to back, or only go up
  - Who is hopeless: an older number that is smaller than a new one. The new one is larger AND stays longer
  - So before you add a number at the back, pop all smaller and equal ones there
  - The front is the largest number. Remove it when it has left the window. If the window ends at `i`, that means an index of `i - k` or less
  - Each index enters once and leaves at most once, so the work is `O(n)` for every k
  Learn: [Sliding Window Maximum (CodeWithHarry)](https://www.codewithharry.com/tutorial/dsa-monotonic-queue) — read "The Key Observation" and "The Monotonic Deque Algorithm", and then "Common Mistakes"
  Done: in `[5, 2, 4]` you can say why the 2 is hopeless when the 4 arrives, and why the 4 is not, although the 5 is larger.
- **Two deques together** — Some problems need the largest and the smallest number of a window at the same time. Example: the longest part of a list where the largest minus the smallest number is at most a limit. Use one deque for each of them, and a window with a variable size.
  - The deque for the largest goes down from front to back. The deque for the smallest goes up
  - Add the new index to both. While the difference between the two fronts is above the limit, move left one step
  - After each step of left, remove the front of a deque if its index is before left
  - This is the recipe for the longest window from day 14. The deques only answer one question quickly: is the window valid?
  Learn: [Longest Continuous Subarray With Absolute Diff, explained (NeetCode)](https://neetcode.io/solutions/longest-continuous-subarray-with-absolute-diff-less-than-or-equal-to-limit) — read "Intuition" and "Algorithm" under "4. Deque - I". It stores values, but indices work as well
  Done: for `[5, 7, 2]` and limit 2, you can say what left does when the 2 arrives: it moves two steps, past the 5 and the 7.
- **Deque on prefix sums** — On day 14, the window failed for `[5, -4, 3, 3]` and a sum of at least 6, because of the negative number. Prefix sums and a deque solve it. The prefix sums are 0, 5, 1, 4, 7, and the sum of a part is a later one minus an earlier one.
  - Pop from the back: the prefix 1 comes after the prefix 5 and is smaller. So starting there gives a larger sum and a shorter part, and the 5 is hopeless. That is why the deque goes up from front to back
  - Pop from the front: 7 - 0 is at least 6, so you have a part of length 4. Remove the 0, because every later end only gives a longer part with this start
  - The next front is the 1. 7 - 1 = 6 is also enough, and gives length 2, from `[3, 3]`
  Learn: [Shortest Subarray with Sum at Least K, explained (NeetCode)](https://neetcode.io/solutions/shortest-subarray-with-sum-at-least-k) — read "Intuition" and "Algorithm" under "3. Monotonic Deque", and then "Applying a Standard Two-Pointer Sliding Window"
  Done: you can say why a prefix leaves at the back, and why one leaves at the front.
### Pattern
```python
from collections import deque

# The largest number in every window of size k
def window_max(nums, k):
    dq, out = deque(), []                     # dq holds indices, their numbers go down
    for i, x in enumerate(nums):
        while dq and nums[dq[-1]] <= x:       # hopeless: older and not larger
            dq.pop()
        dq.append(i)
        if dq[0] <= i - k:                    # the front has left the window
            dq.popleft()
        if i >= k - 1:                        # the first full window ends at k - 1
            out.append(nums[dq[0]])
    return out
```
**The idea:** `dq[0]` is the front, with the largest number. `dq[-1]` is the back, where new indices come in.

With `nums = [5, 2, 4, 1, 3]` and `k = 3`:

| i | x | What happens | Deque after it (index: number) | out |
|---|---|---|---|---|
| 0 | 5 | add 0 | 0: 5 | |
| 1 | 2 | add 1 | 0: 5, 1: 2 | |
| 2 | 4 | pop the 2 at the back, add 2 | 0: 5, 2: 4 | 5 |
| 3 | 1 | add 3. Index 0 is at most 3 - 3, so the 5 leaves at the front | 2: 4, 3: 1 | 5, 4 |
| 4 | 3 | pop the 1 at the back, add 4 | 2: 4, 4: 3 | 5, 4, 4 |

The window has moved one step per turn, so at most one index can leave at the front. That is why an `if` is enough there.
### Solve
- 239 — First write the brute force with `max` of each window, and say how much work it is. Then write today's pattern. Test `k = 1`, and `k` equal to the length of the list. After day 41, come back and solve it with a heap.
  Asks: give the largest number in every window of size k. `[5, 2, 4, 1, 3]` with k = 3 gives `[5, 4, 4]`.
- 1438 — Use two deques and one window with a variable size. Which two numbers do you compare to know if the window is valid?
  Asks: how long is the longest subarray in which any two numbers differ by at most `limit`? `[5, 7, 2, 3, 4]` with limit 2 gives 3, from `[2, 3, 4]`.
- 862 — This one is hard. Calculate the prefix sums first, and start with the 0. Before you write code, answer this: why can you throw a prefix at the front away after you used it once?
  Asks: how long is the shortest subarray with a sum of at least k? The numbers can be negative. `[5, -4, 3, 3]` with k = 6 gives 2. If there is none, the answer is -1.
### Prove
- Q: Sliding window maximum: heap or deque?
  A: Both work. A heap can be set up to give you the largest number quickly. A number that has left the window stays in the heap at first. You throw it away only when it comes up as the largest. This is called lazy deletion, and it costs `O(n log n)`. The deque costs `O(n)`, because each index enters and leaves only once. In an interview, offer the heap first, because it is easier to explain. Then improve it with the deque.
- Q: Why must the deque hold indices?
  A: You have to know when the front leaves the window, and only an index tells you that. A number alone does not say where it came from. With equal numbers you could not even tell which of them has left. From the index, you still get the number with `nums[i]`.
### Read
- [Sliding Window Maximum, Leetcode 239 (NeetCode, video)](https://www.youtube.com/watch?v=DfljaUwZsOk) — "Drawing Solution" shows step by step which numbers leave the deque
- [Longest Continuous Subarray, Leetcode 1438 (NeetCodeIO, video)](https://www.youtube.com/watch?v=V-ecDfY5xEw) — watch "Drawing Explanation" if the two deques are not clear yet

## Day 22: Binary search done right
Goal: Write one short search that always stops, and that always ends on the right position.
Time: 100 minutes
### Learn
- **Search for a boundary** — To find a name in a phone book, open it in the middle, drop the half that cannot contain it, and repeat. In code, ask a No-or-Yes question whose answer changes only once, and find the first Yes.
  Word: binary search — a search that halves the rest at every step
  Word: log n — how often you can halve n until 1 is left: about 20 times for 1,000,000
  - Example: is the number at least 4? For `[2, 4, 4, 7, 9]` the answers are No, Yes, Yes, Yes, Yes. The first Yes is at index 1
  - Start with `lo = 0` and `hi = n`, which means "no Yes found so far"
  - If the middle, `mid`, is a Yes, set `hi = mid`, because it may be the first one. If it is a No, set `lo = mid + 1`. When `lo == hi`, you have the boundary
  Learn: [Binary Search (CodeWithHarry)](https://www.codewithharry.com/tutorial/dsa-binary-search) — read "How Binary Search Works", "Lower Bound and Upper Bound" and "Binary Search on a Condition"
  Done: you can find the first number that is at least 7 in this list on paper, with lo, hi and mid each time.
- **Why loops hang** — A common mistake is a loop that never ends. It happens when a step changes neither `lo` nor `hi`. You find it by following the smallest case by hand: `lo` and `hi` right next to each other.
  - With `lo = 1` and `hi = 2`, mid is `(1 + 2) // 2 = 1`, because `//` rounds down. So mid is the same as `lo`
  - If the code then says `lo = mid`, nothing changes, and the loop runs forever. With `lo = mid + 1` it ends
  - `hi = mid` is safe. Because mid is rounded down, it is always smaller than `hi`, so `hi` gets smaller
  - If you really need `lo = mid`, round up: `mid = (lo + hi + 1) // 2`. You need this when you look for the last Yes
  Learn: [Binary Search (USACO Guide)](https://usaco.guide/silver/binary-search) — read only "Mistake 1 - Off By One". The other parts of the page are for day 24
  Done: for any binary search, you can test the case `lo = 1`, `hi = 2` by hand, for the answer Yes and for the answer No.
- **bisect in Python** — Python already has this search, in the module `bisect`. It tells you where a value belongs in a sorted list. In an interview, you may use it for a small step, but be ready to write it yourself.
  - `bisect_left(a, x)` gives the first position with a value of at least x. `bisect_right(a, x)` gives the first position with a value larger than x
  - In `[2, 4, 4, 7, 9]` and for x = 4, these are 1 and 3. The difference, 2, says how often 4 is in the list
  - If x is larger than everything, both give the length of the list. That is not a valid index, so check before you use it
  - With `key=` you can search by one part of each item, such as the age of a person. This works since Python 3.10. The list must be sorted by that part
  Learn: [bisect (Python docs)](https://docs.python.org/3/library/bisect.html) — read the descriptions of `bisect_left` and `bisect_right`, and then "Searching Sorted Lists"
  Done: you can say what both functions give for x = 5 in `[2, 4, 4, 7, 9]`: both give 3, so there is no 5 in the list.
### Pattern
```python
# The smallest x with ok(x) True, from lo up to hi - 1. If there is none: hi
def first_true(lo, hi, ok):
    while lo < hi:
        mid = (lo + hi) // 2
        if ok(mid):
            hi = mid          # mid may be the answer, so keep it
        else:
            lo = mid + 1      # mid is not the answer, so drop it
    return lo
```
**The idea:** everything before `lo` is No, and everything from `hi` on is Yes. The gap between them gets smaller until it is gone.

With `nums = [2, 4, 4, 7, 9]`, look for the first number that is at least 4: `first_true(0, 5, lambda i: nums[i] >= 4)`.

| lo | hi | mid | nums[mid] | At least 4? | What changes |
|---|---|---|---|---|---|
| 0 | 5 | 2 | 4 | Yes | hi = 2 |
| 0 | 2 | 1 | 4 | Yes | hi = 1 |
| 0 | 1 | 0 | 2 | No | lo = 1 |

Now `lo` and `hi` are both 1, so the answer is index 1. The first step already found a 4, but not the first 4. That is why the search goes on.

If you ask for a number that is at least 10, every answer is No. Then the result is 5, the value of `hi` at the start.
### Solve
- 704 — Use today's pattern to find the first number that is at least the target. Then check two things: is the position inside the list, and is the target really there?
  Asks: at which index is the target in a sorted list? Return -1 if it is missing. In `[2, 4, 7, 9]`, 7 is at index 2, and 5 gives -1.
- 35 — This is exactly `bisect_left`. Write it by hand, and then compare with the library.
  Asks: at which index is the target, or where would you insert it? The list stays sorted. In `[2, 4, 7, 9]`, 5 belongs at index 2.
- 34 — Use the pattern twice: for the first number that is at least the target, and for the first number that is larger. How do you get the last position from the second result?
  Asks: give the first and the last position of the target, or `[-1, -1]`. `[2, 4, 4, 7, 9]` and 4 give `[1, 2]`.
### Prove
- Q: What does binary search really need, a sorted array?
  A: No. It needs a question with the answer No or Yes that changes only once: first only No, and then only Yes. In a sorted array, "is this number at least 4?" is such a question. But others exist too. That is why binary search also works on rotated arrays and peaks (day 23), and when you guess the answer itself (day 24).
- Q: Why do some languages use `lo + (hi - lo) / 2`?
  A: In languages like Java, a normal whole number has 32 bits, and the largest one is 2,147,483,647. For a very large array, `lo + hi` can be larger than that. Then the result is wrong, often negative. This is called an overflow. `lo + (hi - lo) / 2` gives the same middle without the large sum. Python numbers can be as large as you like, so you don't need it there. But it is good to mention it.
### Read
- [Binary Search, Leetcode 704 (NeetCode, video)](https://www.youtube.com/watch?v=s4DPM8ct1pI) — watch "Drawing Explanation" if you want to see the halving. It uses a second common form, with `lo <= hi`
- [Nearly All Binary Searches and Mergesorts are Broken (Google Research)](https://research.google/blog/extra-extra-read-all-about-it-nearly-all-binary-searches-and-mergesorts-are-broken/) — the true story of the overflow mistake, which stayed in Java for about nine years

## Day 23: Binary search on rotated and peaked arrays
Goal: Decide which half you can throw away, although the whole list is not sorted.
Time: 105 minutes
### Learn
- **One half is always sorted** — Take the sorted list `[2, 4, 5, 7, 9]` and move the 7 and the 9 to the front: `[7, 9, 2, 4, 5]`. Now there is one break, between 9 and 2. Cut the list anywhere, and the break is in one half only. So the other half is sorted.
  Word: rotated array — a sorted list whose last part was moved to the front
  - Find the sorted half: if `nums[lo] <= nums[mid]`, it is the left one. If not, it is the right one
  - In the sorted half, you can see from the two ends if the target can be inside. If it can, go there. If not, go to the other half
  - Why `<=` and not `<`: with two items left, `mid` is the same as `lo`. In `[2, 1]`, the code with `<` does not find the 1
  Learn: [Binary Search Variants (CodeWithHarry)](https://www.codewithharry.com/tutorial/dsa-binary-search-variants) — read "Search in a Rotated Sorted Array" and then "Common Mistakes"
  Done: for `[7, 9, 2, 4, 5]` and the target 9, you can say after the first step which half is sorted, and why you go to the other one.
- **Compare with the right end** — Now find the smallest number of a rotated list. It stands right after the break. Ask about the middle: is it larger than the last number, `nums[hi]`? Then the break is still to the right.
  - Larger: the minimum is after mid, so `lo = mid + 1`
  - Not larger: mid itself may be the minimum, so `hi = mid`. The loop runs while `lo < hi`, as yesterday
  - In `[7, 9, 2, 4, 5]`, the middle 2 is smaller than 5, so the minimum is the 2 or something before it
  - Why not compare with `nums[lo]`: in `[1, 2, 3]`, nothing was moved. The middle 2 is larger than the first number, 1. The rule "larger means go right" then ends at 3, the largest number
  Learn: [Find Minimum in Rotated Sorted Array, explained (NeetCode)](https://neetcode.io/solutions/find-minimum-in-rotated-sorted-array) — read "Intuition" and "Algorithm" under "3. Binary Search (Lower Bound)", and then "Common Pitfalls"
  Done: you can follow both rules by hand on `[1, 2, 3]` and show which one gives the wrong answer.
- **Climb the slope** — Think of the numbers as heights on a walk. If the next step goes up, keep walking that way, and you must come to a top. So you can find a top with binary search, although nothing is sorted.
  Word: peak — a number that is larger than both of its neighbours. Outside the list, everything counts as lower
  - If `nums[mid] < nums[mid + 1]`, the way goes up to the right, so `lo = mid + 1`. If not, mid may be a peak itself, so `hi = mid`
  - Why there must be a peak on that side: either the numbers go up until the end, and then the last one is a peak. Or they turn down somewhere, and the turning point is a peak
  - You find one peak, not always the highest. In `[2, 5, 3, 4, 1]` the search ends at the 4, and that is a correct answer
  Learn: [Find Peak Element, explained (NeetCode)](https://neetcode.io/solutions/find-peak-element) — read "Intuition" and "Algorithm" under "4. Binary Search (Optimal)"
  Done: you can explain aloud why there must be a peak to the right of the 3 in `[2, 5, 3, 4, 1]`.
### Pattern
```python
# Find the index of target in a rotated array without equal numbers, or -1
def search_rotated(nums, target):
    lo, hi = 0, len(nums) - 1                  # hi is now the last index
    while lo <= hi:                            # so one item still needs a look
        mid = (lo + hi) // 2
        if nums[mid] == target:
            return mid
        if nums[lo] <= nums[mid]:              # the left half is sorted
            if nums[lo] <= target < nums[mid]:
                hi = mid - 1                   # the target can only be there
            else:
                lo = mid + 1
        else:                                  # the right half is sorted
            if nums[mid] < target <= nums[hi]:
                lo = mid + 1
            else:
                hi = mid - 1
    return -1
```
**The idea:** look at the sorted half first, because there the two ends tell you if the target fits. This is the second common form of binary search. It stops as soon as it finds the target, and mid is dropped in every step.

With `nums = [7, 9, 2, 4, 5]` and `target = 9`:

| lo | hi | mid | nums[mid] | Sorted half | Is 9 in it? | What changes |
|---|---|---|---|---|---|---|
| 0 | 4 | 2 | 2 | right: 2 to 5 | no | hi = 1 |
| 0 | 1 | 0 | 7 | left: only the 7 | no | lo = 1 |
| 1 | 1 | 1 | 9 | | found | return 1 |
### Solve
- 153 — Compare with the right end. Also test a list that is not rotated at all, such as `[1, 2, 3]`, and a list with one item.
  Asks: what is the smallest number in a rotated array? All numbers are different. `[7, 9, 2, 4, 5]` gives 2.
- 33 — In each step, answer two questions in this order. Which half is sorted? And is the target between its two ends? Test `[2, 1]` with target 1.
  Asks: at which index is the target in a rotated array? Return -1 if it is missing. `[7, 9, 2, 4, 5]` and 9 give 1, and 6 gives -1.
- 162 — Before you write code, say why there must be a peak on the side that you keep.
  Asks: give the index of any peak. Two neighbours are never equal. `[1, 3, 2]` gives 1. For `[2, 5, 3, 4, 1]`, both 1 and 3 are correct.
### Prove
- Q: Why does search in a rotated array with duplicates degrade to O(n)?
  A: Duplicates are equal numbers. Look at `[3, 3, 1, 3, 3, 3, 3]` and `[3, 3, 3, 3, 3, 1, 3]`. In both, the first, the middle and the last number are 3. But the 1 is on the left in one list and on the right in the other. So you cannot know which half to drop. All you can do is move `lo` and `hi` one step inwards. If nearly all numbers are equal, that takes about n steps.
- Q: Why does find-peak work without a sorted array?
  A: It only needs to know in which direction the numbers go up. Go towards the higher neighbour. On that side, the numbers either go up until the edge, and the edge counts as a peak. Or they turn down somewhere, and that point is a peak. So the half you keep always has a peak in it, and the order of the other numbers does not matter.
### Read
- [Search in Rotated Sorted Array, Leetcode 33 (NeetCode, video)](https://www.youtube.com/watch?v=U8XENwh8Oy8) — "Conceptual" draws the two halves. Watch it if the four cases in the code are not clear
- [Find Peak Element, Leetcode 162 (NeetCodeIO, video)](https://www.youtube.com/watch?v=kMzJy9es7Hc) — "Drawing Explanation" shows why one side always has a peak

## Day 24: Binary search on the answer
Goal: Solve problems such as "the smallest capacity that is enough" by guessing an answer and checking it.
Time: 115 minutes
### Learn
- **Turn finding into checking** — A ship must carry packages in 3 days. What is the smallest capacity that is enough? That is hard to calculate. But one question is easy: is capacity 6 enough? So guess a capacity, check it, and let binary search choose the next guess.
  Word: greedy — always take as much as you can right now, without planning ahead
  - Why binary search works: if 6 is enough, 7 is enough too. So for growing capacities, the answers are No, No, Yes, Yes, and you look for the first Yes, as on day 22
  - There is no list to search. `lo` and `hi` are possible answers now, not positions
  - You only write the check, `can_do(x)`. It is usually one greedy loop: fill the day until the next package does not fit, then start a new day
  Learn: [Binary Search on Answer (CodeWithHarry)](https://www.codewithharry.com/tutorial/dsa-binary-search-on-answer) — read "What Is Binary Search on Answer?" and "How Binary Search on Answer Works". Its example is a printer
  Done: you can say which question the check answers for the ship, and why the answers never go back from Yes to No.
- **Setting the range** — Binary search needs a first and a last possible answer. For the ship, the low end is the heaviest package, because the ship must be able to carry it. The high end is the weight of all packages together, because that surely works in one day.
  - Low end: the smallest value that could possibly work. High end: a value that surely works
  - What a wrong low end does: take the weights `[1, 9, 1]` and 3 days. If you start at 1, the check counts 3 days for capacity 1, and says Yes. But no ship of capacity 1 can carry the 9. The right answer is 9
  - A speed starts at 1, never at 0, because you will divide by it
  - Don't make the range small by clever tricks. A range twice as large costs only one more check
  Learn: [Capacity to Ship Packages, explained (NeetCode)](https://neetcode.io/solutions/capacity-to-ship-packages-within-d-days) — read "Intuition" and "Algorithm" under "2. Binary Search", and then "Common Pitfalls"
  Done: for the weights `[3, 2, 2, 4, 1]` you can say the low end, 4, and the high end, 12, with a reason for each.
- **Trigger phrases** — In an interview, nobody tells you to use binary search. You notice it from the words of the problem, and from one test: is it easy to check a given answer, but hard to calculate the best one?
  - Look for "the minimum speed", "the smallest capacity", "split into k parts so that the largest part is as small as possible"
  - "Make the smallest distance as large as possible" is the same idea turned around. The answers are Yes, Yes, No, No, and you look for the last Yes. Then round the middle up, as on day 22
  - Work: one check costs `O(n)`, and you need about log(range) checks. A range of 1,000,000,000 needs only about 30
  Learn: [Binary Search on Answer (CodeWithHarry)](https://www.codewithharry.com/tutorial/dsa-binary-search-on-answer) — read "The Two Templates" and "When to Use Binary Search on Answer", and then "Common Mistakes"
  Done: you can name three phrases that make you think of this pattern.
### Pattern
```python
# The smallest ship that carries all packages, in this order, within the given days
def min_capacity(weights, days):
    def can_ship(cap):                   # is this capacity enough?
        used, load = 1, 0                # day 1, and the ship is empty
        for w in weights:
            if load + w > cap:           # it does not fit, so take a new day
                used += 1
                load = 0
            load += w
        return used <= days
    lo, hi = max(weights), sum(weights)
    while lo < hi:                       # the search from day 22
        mid = (lo + hi) // 2
        if can_ship(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo
```
**The idea:** the second half is the search for the first Yes. Only the check is new.

With `weights = [3, 2, 2, 4, 1]` and `days = 3`:

| lo | hi | mid | How the days are filled | Days | Enough? | What changes |
|---|---|---|---|---|---|---|
| 4 | 12 | 8 | 3+2+2, 4+1 | 2 | Yes | hi = 8 |
| 4 | 8 | 6 | 3+2, 2+4, 1 | 3 | Yes | hi = 6 |
| 4 | 6 | 5 | 3+2, 2, 4+1 | 3 | Yes | hi = 5 |
| 4 | 5 | 4 | 3, 2+2, 4, 1 | 4 | No | lo = 5 |

Now `lo` and `hi` are both 5, so the answer is 5.
### Solve
- 875 — Guess the speed. How many hours does one pile take? Round up: 7 bananas at speed 3 take 3 hours. In Python, that is `(7 + 3 - 1) // 3` or `-(-7 // 3)`.
  Asks: you eat piles of bananas at a speed of k per hour. In one hour, you eat from one pile only. What is the smallest k that finishes all piles within h hours? `[4, 9, 6]` and 6 hours give 4.
- 1011 — What is the smallest capacity that can carry every single package? Start there. Then write today's pattern from memory.
  Asks: what is the smallest capacity that ships all packages in the given order and number of days? `[3, 2, 2, 4, 1]` and 3 days give 5.
- 410 — The story is different, but the code is the same as for 1011. What are the days here? Say aloud that you noticed it. Interviewers like that.
  Asks: cut a list into k parts without changing the order, so that the largest sum of a part is as small as possible. `[6, 1, 4, 3]` and k = 2 give 7, from `[6, 1]` and `[4, 3]`.
### Prove
- Q: How do you justify binary searching on the answer?
  A: Show that the answers change only once. If capacity c is enough, every larger capacity is enough too, because the same plan still works. So for growing capacities the answers are first only No, and then only Yes. The first Yes is the smallest capacity that is enough, and binary search finds exactly this place.
- Q: Why is the greedy check correct for splitting into parts?
  A: The greedy check fills each part until the next item does not fit. Compare it with any other valid plan. After the first part, greedy has used at least as many items as the other plan. The same is true after the second part, and after every later one. So greedy is never behind, and it never needs more parts. If even greedy needs too many parts, no plan works for that limit.
### Read
- [Koko Eating Bananas, Leetcode 875 (NeetCode, video)](https://www.youtube.com/watch?v=U2SozAs9RzA) — watch "Intuition" and "Drawing Explanation", and stop before the coding part
- [Binary Search (USACO Guide)](https://usaco.guide/silver/binary-search) — "Example - Maximum Median" uses the same idea on another problem. This is hard, so it is fine to skip it

## Day 25: Binary search, the hard ones
Goal: Explain the median of two sorted arrays so clearly that another beginner can follow you.
Time: 120 minutes
### Learn
- **Partition, do not merge** — You want the middle of all numbers in two sorted lists. You don't have to join them. Cut each list once, so that the smaller half of all numbers is on the left.
  Word: median — the middle number in sorted order. If the count is even, it is the average of the two middle numbers: 3.5 for `[1, 3, 4, 8]`
  - Take `i` numbers from the start of `a`. If the left side needs `half` numbers, `j = half - i` must come from `b`. So you only guess `i`
  - The cut is right if nothing on the left is larger than anything on the right. Two checks are enough: `a[i-1] <= b[j]` and `b[j-1] <= a[i]`
  - If `a[i-1]` is too large, take fewer from `a`. If `b[j-1]` is too large, take more. That is binary search
  - Guess in the shorter list: with 10 and 1,000,000 numbers, 4 guesses are enough
  Learn: [Median of Two Sorted Arrays (AlgoMaster)](https://algomaster.io/learn/dsa/median-of-two-sorted-arrays) — read "Approach 3: Binary Search on Partition", up to the code
  Done: for `[2, 6]` and `[3, 9]` you can show that one number from each list is the right cut, and that the median is 4.5.
- **Infinity guards** — If you cut at the very start or the very end of a list, there is no number on one side of the cut. Pretend that there is one: minus infinity on the left, or plus infinity on the right. Then the same two checks always work.
  Word: infinity — in Python `float("inf")`, which is larger than every number. `float("-inf")` is smaller than every number
  - Nothing of `a` is on the left (`i = 0`): `a_left` is minus infinity, so it is never too large
  - Nothing of `a` is on the right (`i = len(a)`): `a_right` is plus infinity, so it is never too small
  - In Python, a missing guard is hard to see. `a[-1]` gives no error, but reads the last number. So you get a wrong answer without a message
  - Always test an empty list, and two lists that don't overlap: `[1, 2]` and `[5, 8]` give 3.5
  Learn: [Median of Two Sorted Arrays, explained (NeetCode)](https://neetcode.io/solutions/median-of-two-sorted-arrays) — read "Common Pitfalls", above all "Mishandling Edge Cases with Empty Partitions"
  Done: for `[2]` and `[5, 8]` you can write down all four numbers next to the cut, for `i = 0` and for `i = 1`.
- **2D as 1D** — In some matrices, each row starts with a larger number than the last one of the row above. Then the rows together are one long sorted list. So one binary search over all positions is enough.
  Word: divmod — a Python function that divides and also gives the rest: `divmod(6, 4)` is `(1, 2)`
  - From a position to a cell: `r, c = divmod(mid, cols)`. With 4 columns, position 6 is in row 1 and column 2
  - Start with `lo = 0` and `hi = rows * cols`
  - In other matrices, only each row and each column is sorted, and the rows overlap: `[[1, 5, 8], [3, 6, 10], [4, 9, 12]]`. Then this trick fails
  - There, start in the top-right corner. If the number is too large, go left. If it is too small, go down. To find 6, you visit 8, 5 and 6
  Learn: [Search a 2D Matrix, explained (NeetCode)](https://neetcode.io/solutions/search-a-2d-matrix) — read "Intuition" and "Algorithm" under "4. Binary Search (One Pass)" and under "2. Staircase Search"
  Done: for a matrix you have not seen, you can say which of the two methods works, and why.
### Pattern
```python
def median_sorted(a, b):
    if len(a) > len(b):
        a, b = b, a                       # a is the shorter list
    total = len(a) + len(b)
    half = (total + 1) // 2               # how many numbers go left
    lo, hi = 0, len(a)
    while True:
        i = (lo + hi) // 2                # i numbers of a go left
        j = half - i                      # the others come from b
        a_left  = a[i-1] if i > 0 else float("-inf")
        a_right = a[i]   if i < len(a) else float("inf")
        b_left  = b[j-1] if j > 0 else float("-inf")
        b_right = b[j]   if j < len(b) else float("inf")
        if a_left > b_right:
            hi = i - 1                    # too many from a
        elif b_left > a_right:
            lo = i + 1                    # too few from a
        elif total % 2:                   # odd: the last number on the left
            return max(a_left, b_left)
        else:                             # even: average of the two middle ones
            return (max(a_left, b_left) + min(a_right, b_right)) / 2
```
**The idea:** guess how many numbers of the shorter list belong to the smaller half. The four numbers next to the cut tell you if the guess is right, too high or too low.

With `a = [7, 9]` and `b = [1, 3, 4, 8]`, there are 6 numbers, so 3 go left. In each list, the numbers before "cut" go left:

| lo | hi | i | j | Cut in a | Cut in b | Check |
|---|---|---|---|---|---|---|
| 0 | 2 | 1 | 2 | 7 **cut** 9 | 1, 3 **cut** 4, 8 | 7 on the left is larger than 4 on the right: too many from a, hi = 0 |
| 0 | 0 | 0 | 3 | **cut** 7, 9 | 1, 3, 4 **cut** 8 | minus infinity is at most 8, and 4 is at most 7: the cut is right |

On the left, the largest number is 4. On the right, the smallest is 7. So the median is (4 + 7) / 2 = 5.5. Check: in sorted order the numbers are 1, 3, 4, 7, 8, 9, and the two in the middle are 4 and 7.

If the total is odd, `half` is rounded up. Then the left side has one number more, and its largest number is the median.
### Solve
- 74 — Write one binary search over all positions, with the pattern from day 22. At the end, check two things: is the position inside the matrix, and is the target really there?
  Asks: each row is sorted, and starts with a larger number than the last one of the row above. Is the target in the matrix? In `[[1, 3, 5, 7], [9, 11, 13, 15]]`, 11 gives True and 8 gives False.
- 981 — The times arrive in increasing order, so the list of each key is already sorted. You need the last time that is not too late. Which `bisect` function gives you the position just after it?
  Asks: store values with a key and a time. Later, get the newest value that was stored at or before a given time, or an empty string. After "happy" at time 1 and "tired" at time 5, asking for time 3 gives "happy".
- 4 — This one is hard. First merge the two lists with two pointers and take the middle, which is O(m + n). When that works, write the version with the cut, and compare the results of both.
  Asks: what is the median of two sorted lists together? You need O(log(m + n)). `[2, 6]` and `[3, 9]` give 4.5.
### Prove
- Q: Why binary search on the shorter array in the median problem?
  A: First, it keeps `j = half - i` inside the other list. In the shorter list, `i` is never larger than `half`, so `j` is never negative. If you search the longer list, it can go wrong: with 5 and 1 numbers, `half` is 3, and `i = 5` gives `j = -2`. Second, it is faster: O(log min(m, n)), where m and n are the two lengths.
- Q: How do you search a matrix where only rows and columns are sorted?
  A: Start in the top-right corner. If the number is too large, everything below it in this column is even larger, so drop the column and go left. If it is too small, everything to its left in this row is even smaller, so drop the row and go down. Each step removes one row or one column, so it takes at most rows + cols steps.
### Read
- [Median of Two Sorted Arrays, Leetcode 4 (NeetCode, video)](https://www.youtube.com/watch?v=q6IEA26hvXc) — "Drawing explanation" shows the cut on two lists. The code there counts positions a little differently from ours
- [Time Based Key Value Store, explained (NeetCode)](https://neetcode.io/solutions/time-based-key-value-store) — read "Common Pitfalls" after you solved 981

## Day 26: Linked lists
Goal: Change the pointers of a linked list without losing nodes, and reverse a list from memory.
Time: 95 minutes
### Learn
- **Save before you cut** — A linked list is a chain of small boxes. Each box points to the next one. To reverse the list, you turn these pointers around, one by one. Before each change, save where the rest of the chain is.
  Word: node — one box of the chain: an object with a value, `val`, and a pointer, `next`
  Word: pointer — in a linked list, not an index, but a variable that refers to a node or to `None`
  Word: head — the first node, and the only one you get. In the last node, `next` is `None`
  - There is no `a[4]`. To get to the fifth node, you walk through the four before it
  - Reversing needs three names: `prev` (already reversed), `cur` (the node you change now) and `nxt` (the saved rest)
  - If you write `cur.next = prev` before you save the old `cur.next`, the rest of the list is lost: nothing refers to it any more
  Learn: [Linked List Overview (Hello Interview)](https://www.hellointerview.com/learn/code/linked-list/overview) — read "Basics", "Basic Operations" and "2. Reversing a Linked List", with the animations
  Done: you can draw three nodes and show where `prev` and `cur` are after each turn of the loop.
- **Dummy head** — Sometimes the first node changes: you delete it, or you don't know yet which node comes first. Then put a fake node before the head. Now every real node has a node before it, and the first one is not a special case.
  Word: dummy — a fake node whose value does not matter. You never return it
  - To delete a node, you need the one before it: `before.next = before.next.next`. Without a dummy, the head has no node before it
  - To build a new list, start with `dummy = ListNode(0)` and `tail = dummy`. Put each new node at `tail.next`, and then move `tail` to it
  - At the end, return `dummy.next`, the first real node. It is also right for an empty list: then it is `None`
  Learn: [Linked List Overview (Hello Interview)](https://www.hellointerview.com/learn/code/linked-list/overview) — read "3. Merging Two Linked Lists" and "Dummy Nodes", and compare the code without and with a dummy
  Done: you can say why you return `dummy.next`, and neither `dummy` nor the old head.
- **Fast and slow** — Two pointers start at the head. In each step, `slow` moves one node and `fast` moves two. If the list ends, `fast` gets there first, and `slow` is in the middle. If the list goes in a circle, `fast` catches `slow`.
  Word: cycle — a list where the last node points back to an earlier node, so the walk never ends
  - Middle: for 5 nodes, `slow` stops at node 3. For 4 nodes, it also stops at node 3, the second of the two middle nodes
  - Cycle: take the nodes 1 to 4, where 4 points back to 2. After each step, `slow` and `fast` are at 2 and 3, then 3 and 2, then 4 and 4. They met, so there is a cycle
  - The loop needs `while fast and fast.next`, in this order. If `fast` is `None`, Python stops there. The other order asks `None` for its `next`, and that is an error
  Learn: [Linked List Cycle (Hello Interview)](https://www.hellointerview.com/learn/code/linked-list/linked-list-cycle) — read "2. Optimal Solution: Fast and Slow Pointers"
  Done: you can move both pointers by hand on a list of 4 nodes, with and without a cycle.
### Pattern
```python
class ListNode:                       # LeetCode gives you this class
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

def make(values):                     # for your own tests: list to nodes
    head = None
    for v in reversed(values):        # build from the back to the front
        head = ListNode(v, head)
    return head

def show(head):                       # and back: nodes to list
    values = []
    while head:
        values.append(head.val)
        head = head.next
    return values

def reverse(head):
    prev, cur = None, head
    while cur:
        nxt = cur.next                # 1 save the rest
        cur.next = prev               # 2 turn the pointer around
        prev, cur = cur, nxt          # 3 both move one node on
    return prev                       # the old last node is the new head
```
**The idea:** at every moment you have two lists: the part that is already reversed, which starts at `prev`, and the part that is still to do, which starts at `cur`. Each turn moves one node from the second to the first.

With `reverse(make([1, 2, 3]))`, an arrow shows where `next` points:

| After | prev | cur | Already reversed | Still to do |
|---|---|---|---|---|
| the start | None | 1 | nothing | `1 → 2 → 3 → None` |
| turn 1 | 1 | 2 | `1 → None` | `2 → 3 → None` |
| turn 2 | 2 | 3 | `2 → 1 → None` | `3 → None` |
| turn 3 | 3 | None | `3 → 2 → 1 → None` | nothing |

Now `cur` is `None`, so the loop ends. `prev` is at node 3, the new head. So `show` gives `[3, 2, 1]`. For an empty list, the loop never runs, and the result is `None`, which is right.
### Solve
- 206 — Write today's pattern from memory, and say the three steps aloud. After day 31, add the recursive version. Which of the two needs O(n) extra memory, and where is that memory?
  Asks: reverse a linked list and return its new head. LeetCode writes linked lists like arrays, so `[1, 2, 3]` gives `[3, 2, 1]`.
- 21 — Use a dummy and a `tail`. Always attach the smaller of the two first nodes. When one list is empty, you can attach the whole rest of the other one in a single step. Why is that allowed?
  Asks: merge two sorted linked lists into one sorted list, by reusing the nodes. `[1, 4]` and `[2, 3, 6]` give `[1, 2, 3, 4, 6]`.
- 141 — Use `fast` and `slow`. Compare the nodes only after both have moved, because at the start both are at the head.
  Asks: does the list have a cycle? For the nodes 1, 2, 3, 4, where 4 points back to 2, the answer is True. Use O(1) extra space.
### Prove
- Q: Why must fast and slow meet inside a cycle?
  A: At some point both are inside the cycle. Count how many nodes `fast` is behind `slow`. In each step, `fast` goes two nodes and `slow` goes one, so this distance gets smaller by exactly 1. So it goes 3, 2, 1, 0, and at 0 they are at the same node. Because it shrinks by 1, it can never jump over 0.
- Q: When is a linked list better than an array in practice?
  A: When you often insert or remove at a place where you already hold the node, as in the cache you build on day 29. Then only a few pointers change, and nothing has to move. In most other cases, an array is better. It finds an item by its index at once. Its items also lie side by side in memory, and a computer reads neighbours much faster than boxes that are spread out.
### Read
- [Reverse Linked List, Leetcode 206 (NeetCode, video)](https://www.youtube.com/watch?v=G0_I-ZF0S38) — watch "Drawing Iterative" and "Coding Iterative". Leave the recursive part for day 31
- [Linked List (VisuAlgo)](https://visualgo.net/en/list) — run "Insert" and "Remove", and watch which pointers change

## Day 27: Linked list combinations
Goal: Solve a larger linked list problem with three small steps that you already know: find the middle, reverse, and join.
Time: 105 minutes
### Learn
- **Compose small helpers** — Some linked list problems look hard, but they are only two or three easy steps in a row. Write each step as its own small function, test it, and then call one after the other.
  Word: weave — join two lists by taking one node from each in turn: `[1, 2, 3]` and `[5, 4]` become `[1, 5, 2, 4, 3]`
  - The example is problem 143: turn `[1, 2, 3, 4, 5]` into first, last, second, second from the end, and so on
  - The three steps: find the middle and cut, which gives `[1, 2, 3]` and `[4, 5]`. Reverse the second list, which gives `[5, 4]`. Then weave the two
  - Why interviewers like this: each function has a clear name, and you can test it alone. One long loop with five pointers is hard to check
  Learn: [Reorder List (Hello Interview)](https://www.hellointerview.com/learn/code/linked-list/reorder-list) — read "Solution" with its steps 1 to 3. The code there is one function without a cut. You will write three
  Done: you can name the three steps for 143, and say what each one gives for `[1, 2, 3, 4]`.
- **Cut the list** — After you find the middle, set `next` of that node to `None`. Without this cut, the last node of the first half still points into the second half. Then weaving makes a cycle, and your program never ends.
  - Which node is the middle? You need the last node of the first half, because there you cut. For 4 nodes, this is node 2
  - If `fast` starts at the head, as on day 26, `slow` stops at node 3. So start `fast` one node further, at `head.next`
  - Try it without the cut: `[1, 2, 3, 4]` then gives 1, 4, 2, 3, 3, 3, and so on, because node 3 points to itself
  - To find such a bug, let `show` from day 26 stop after 20 nodes. Otherwise it runs forever too
  Learn: [Reorder List, explained (NeetCode)](https://neetcode.io/solutions/reorder-list) — read "Intuition" and "Algorithm" under "3. Reverse And Merge", and then "Common Pitfalls"
  Done: you can say where `slow` stops for 4 and for 5 nodes, and which pointer you then set to `None`.
- **Gap of n** — How do you find the second node from the end, if you can only walk forward? Use two pointers with a fixed distance, or gap, between them. When the front one is at the last node, the back one is at the right place.
  - To delete a node, you need the node before it. So put both pointers on a dummy before the head
  - Move `fast` n nodes ahead. Then move both, one node at a time, until `fast` is at the last node
  - For `[1, 2, 3, 4, 5]` and n = 2, the gap starts with `slow` at the dummy and `fast` at 2. It ends with `slow` at 3 and `fast` at 5. Now skip node 4: `slow.next = slow.next.next`
  - If n is the length of the list, `slow` stays at the dummy. So deleting the head needs no extra code
  Learn: [Remove Nth Node From End of List (Hello Interview)](https://www.hellointerview.com/learn/code/linked-list/remove-nth-node-from-end-of-list) — read "2. Use Two Pointers" and "3. Dummy Node"
  Done: you can move both pointers by hand for `[1, 2, 3]` and n = 3, where the head is deleted.
### Pattern
```python
# Both functions need at least one node. ListNode is the class from day 26
def middle(head):                 # the last node of the first half
    slow, fast = head, head.next
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
    return slow

def split(head):                  # cut the list into two halves
    mid = middle(head)
    second = mid.next             # save the second half
    mid.next = None               # cut, or you get a cycle later
    return head, second
```
**The idea:** `fast` is twice as fast. When it reaches the end, `slow` has done half of the way. There you cut.

Follow `middle`, first with 5 nodes and then with 4. The values are the nodes that the pointers are at:

| After | 5 nodes: slow | 5 nodes: fast | 4 nodes: slow | 4 nodes: fast |
|---|---|---|---|---|
| the start | 1 | 2 | 1 | 2 |
| turn 1 | 2 | 4 | 2 | 4 |
| turn 2 | 3 | None | no more turns | |

- With 5 nodes, `fast` runs past the end, so it is `None`. `split` cuts after node 3: `[1, 2, 3]` and `[4, 5]`
- With 4 nodes, `fast` is at the last node, so `fast.next` is `None`. `split` cuts after node 2: `[1, 2]` and `[3, 4]`
- With 1 node, `fast` is `None` from the start. The first half is the whole list, and the second half is `None`, an empty list

With an odd number of nodes, the first half gets one node more.
### Solve
- 19 — Use a dummy and the gap of n, and go through the list only once. Test deleting the head, and a list with a single node.
  Asks: delete the n-th node from the end and return the head. `[1, 2, 3, 4, 5]` and n = 2 give `[1, 2, 3, 5]`.
- 2 — Add digit by digit, as on paper, and keep what you carry over to the next digit. The loop goes on while either list still has a node, or while there is something to carry. Which input shows that you forgot the last carry?
  Asks: two numbers are stored as linked lists, with the last digit first. Return their sum in the same form. 57 + 68 = 125, so `[7, 5]` and `[8, 6]` give `[5, 2, 1]`.
- 143 — Use three helpers: `split` from today, `reverse` from day 26, and a new one, `weave`. In `weave`, which two pointers must you save before you change anything? Test with 4 nodes and with 5.
  Asks: change the order to first, last, second, second from the end, and so on. Move the nodes, not the values. `[1, 2, 3, 4, 5]` becomes `[1, 5, 2, 4, 3]`.
### Prove
- Q: How do you check whether a linked list is a palindrome in O(1) space?
  A: Split the list in the middle and reverse the second half. Then walk through both halves together and compare the values, until the second half ends. With an odd number of nodes, the one in the middle has no partner, and that is fine. This takes O(n) time. At the end, reverse the second half again and join it to the first. Say this step aloud, because the caller may not expect that the list has changed.
- Q: Why is a dummy node worth using?
  A: With a dummy, every real node has a node before it, even the head. So you delete or insert the head with the same code as any other node. Without it, you need extra `if` lines for the first node and for an empty list. People forget those lines, or get them wrong under stress.
### Read
- [Reorder List, Leetcode 143 (NeetCode, video)](https://www.youtube.com/watch?v=S5bfdUTrKLM) — "Drawing Explanation" shows the three steps on paper
- [Palindrome Linked List (Hello Interview)](https://www.hellointerview.com/learn/code/linked-list/palindrome-linked-list) — "3. Optimal Solution: Reverse Second Half" shows the answer to the first question above

## Day 28: Cycles and copying
Goal: Find the node where a cycle starts, and copy a list whose nodes can point anywhere.
Time: 110 minutes
### Learn
- **Floyd phase two** — On day 26, `fast` and `slow` only told you that there is a cycle. To find where it starts, add a second phase: put one pointer back at the head, and move both one node at a time. They meet at the entrance.
  Word: Floyd's algorithm — the name of this method with two pointers, after Robert Floyd
  Word: entrance — the first node of the cycle, where the last node points back to
  - Example: the nodes 1 to 5, where 5 points back to 3. From the head to the entrance, it is 2 steps. The pointers first meet at 4, which is 1 step past the entrance
  - From 4, it is also 2 steps to the entrance: 5, then 3. So both pointers arrive there together
  - Why this always works: when `slow` has walked k steps, `fast` has walked 2k. Its k extra steps are whole rounds of the cycle
  Learn: [Two Pointer Techniques for Linked List Problems (labuladong)](https://labuladong.online/en/algo/essential-technique/linked-list-skills-summary/) — read "Check if a Linked List Has a Cycle", up to the end of "Why does this work?"
  Done: you can explain with a drawing why both pointers reach the entrance at the same time.
- **An array can be a linked list** — A list of numbers can also be a chain. Start at index 0, read the number there, go to the index with that number, and repeat. If a number appears twice, two places lead to the same index. That index is the entrance of a cycle.
  - Take `[2, 4, 3, 1, 3]`. From index 0 you go to 2, 3, 1, 4, and then to 3 again. So 3 is the entrance, and 3 is the number that appears twice
  - In problem 287 there are n + 1 numbers, all from 1 to n. So every number is a valid index, and the walk never leaves the list
  - No number is 0, so nothing leads back to index 0. That is why it is a safe head
  - "The next node" is now `nums[i]` instead of `node.next`. So you need O(1) extra space, and you don't change the array
  Learn: [Find the Duplicate Number, explained (NeetCode)](https://neetcode.io/solutions/find-the-duplicate-number) — read "Intuition" and "Algorithm" under "Fast And Slow Pointers"
  Done: you can draw the chain for `[1, 3, 2, 2]`, and show its entrance.
- **Copy with a map** — In problem 138, each node has a second pointer, `random`, to any node or to `None`. You cannot copy it at once, because the new node it needs may not exist yet. So first make all new nodes, and then set the pointers.
  Word: deep copy — a copy made of new objects only. No pointer in it leads to an old node
  - Keep a dictionary from each old node to its new node. In round 1, create the new nodes
  - In round 2, translate each pointer: `new[old].random = new[old.random]`, and the same for `next`
  - Put `new[None] = None` into the dictionary. Then a missing pointer needs no extra `if`
  - Without a dictionary: put each copy right after its original. Then the copy of any node is simply `node.next`
  Learn: [Copy List With Random Pointer, explained (NeetCode)](https://neetcode.io/solutions/copy-list-with-random-pointer) — read "Intuition" and "Algorithm" under "2. Hash Map (Two Pass)" and "4. Space Optimized - I"
  Done: you can say why one round with simple copying is not enough for the `random` pointers.
### Pattern
```python
def cycle_start(head):
    slow = fast = head
    while fast and fast.next:             # phase 1: do they meet?
        slow = slow.next
        fast = fast.next.next
        if slow is fast:
            slow = head                   # phase 2: one goes back to the head
            while slow is not fast:
                slow = slow.next          # now both move one node
                fast = fast.next
            return slow                   # the entrance
    return None                           # fast reached the end: no cycle
```
**The idea:** phase 1 finds some node inside the cycle. Phase 2 turns it into the entrance, because the way from the head is as long as the way from the meeting point, apart from whole rounds.

Take the nodes `1 → 2 → 3 → 4 → 5`, where 5 points back to 3:

| Phase | Step | slow | fast | Same node? |
|---|---|---|---|---|
| 1 | start | 1 | 1 | not compared yet |
| 1 | 1 | 2 | 3 | No |
| 1 | 2 | 3 | 5 | No |
| 1 | 3 | 4 | 4 | Yes, so go to phase 2 |
| 2 | start | 1 | 4 | No |
| 2 | 1 | 2 | 5 | No |
| 2 | 2 | 3 | 3 | Yes: node 3 is the entrance |

In step 3, `fast` goes from 5 to 3 and on to 4. That is the jump back inside the cycle.

Two special cases: if the whole list is one circle, they first meet at the head itself. Then phase 2 ends at once, and the head is the entrance, which is right. If there is no cycle, `fast` reaches the end, and the result is `None`.
### Solve
- 142 — Write today's pattern from memory. Then explain aloud, with a drawing, why the two pointers meet at the entrance. An interviewer will ask for this.
  Asks: return the node where the cycle starts, or `None` if there is no cycle. For the nodes 1 to 5, where 5 points back to 3, the answer is node 3.
- 287 — First use the chain of indices with both phases. Then solve it again by guessing the answer, as on day 24. If no number appeared twice, how many numbers could be at most 3? And how many are there really?
  Asks: n + 1 numbers are between 1 and n, and one of them appears at least twice. Which one? Don't change the array, and use O(1) extra space. `[2, 4, 3, 1, 3]` gives 3.
- 138 — Write the version with the dictionary first. Then write the one that puts each copy right after its original. At the end of that version, separate the two lists, so that the original is as it was before.
  Asks: make a deep copy of a list where each node has `next` and `random`. If `random` of the first node points to the third node, the same must be true in the copy, with new nodes only.
### Prove
- Q: Prove that phase two finds the cycle entrance.
  A: Use three lengths: a steps from the head to the entrance, b steps from the entrance to the meeting point, and c nodes in the cycle. At the meeting, `slow` walked a + b steps and `fast` walked 2(a + b). The difference, a + b, must be whole rounds of the cycle, say k rounds. So a + b = k * c, and a = k * c - b. Now walk a steps from the meeting point. You were b steps past the entrance, so now you are a + b steps past it. Those are whole rounds, so you stand at the entrance again. The pointer from the head also needs a steps to get there, so they meet there.
- Q: Why use `is` rather than `==` for nodes?
  A: You want to know if two variables refer to the same node, and that is what `is` checks. Two different nodes can hold the same value, so comparing values finds a cycle where there is none. For a simple class, `==` gives the same result as `is`. But a class can define its own `==`, for example one that compares the values. So `is` is the safe choice, and it shows what you mean.
### Read
- [Find the Duplicate Number, Leetcode 287 (NeetCode, video)](https://www.youtube.com/watch?v=wjYnzkAhcNk) — watch "Drawing Explanation" if you don't see the chain in the array
- [Tortoise and Hare Algorithm (cp-algorithms)](https://cp-algorithms.com/others/tortoise_and_hare.html) — the same proof with formulas, under "Why does it work"

## Day 29: LRU cache and partial reversal
Goal: Build an LRU cache from scratch. It is one of the most frequent interview questions where you design and code at the same time.
Time: 120 minutes
### Learn
- **Two structures, one job each** — An LRU cache keeps only a few items. If it is full, the one that was unused for the longest time must go. To find items fast and also know the order of use, you need two structures.
  Word: cache — a small, fast store for things you may need again
  Word: LRU — least recently used: unused for the longest time
  Word: doubly linked list — a linked list where each node also points back to the one before it, with `prev`
  - The dictionary finds the node of a key at once, but it does not show the order of use
  - The list keeps the order, oldest first. A node knows its neighbours, so you take it out in O(1)
  - Every `get` and `put` counts as a use, so the node moves to the newest end
  - With a dummy at both ends, you never check for `None`
  Learn: [Design an LRU Cache (CodeWithHarry)](https://www.codewithharry.com/tutorial/dsa-lru-cache) — read "What Is an LRU Cache?" and "LRU Cache Design: Hash Map Plus Doubly Linked List". The newest item is on the left there, but on the right in our code
  Done: you can say what each structure cannot do fast alone.
- **Store the key in the node** — When the cache is full, you remove the oldest node from the list. But the dictionary still has an entry for it, and you must delete that too. For this you need its key. So each node stores the key as well as the value.
  Word: evict — remove an item to make room
  - If you forget this, the dictionary grows forever, and `get` finds items that should be gone
  - A `put` with a key that is already there changes the value and counts as a use. Nothing is evicted
  - After the long version, write the short one with `OrderedDict` from `collections`. This is a dictionary that can move a key to the end, with `move_to_end(key)`, and remove the oldest one, with `popitem(last=False)`
  - In an interview, ask if you may use it. Most interviewers want to see the linked list
  Learn: [LRU Cache, explained (NeetCode)](https://neetcode.io/solutions/lru-cache) — read "Common Pitfalls", and then "Intuition" and "Algorithm" under "3. Built-In Data Structure"
  Done: your version with `OrderedDict` has about ten lines and gives the same answers as your long version.
- **Reversing a part** — To reverse only the nodes from place m to place n, stop at the node before m. Then take the next node again and again, and move it to the front of the part. The rest of the list stays as it is.
  - For `[1, 2, 3, 4, 5]` from place 2 to 4: move 3 to the front, which gives `[1, 3, 2, 4, 5]`. Then move 4, which gives `[1, 4, 3, 2, 5]`
  - That takes n - m moves, here 2. Node 2 never moves itself. It only slides back, and ends as the last node of the part
  - Use a dummy, because m can be 1
  - For groups of k nodes, do the same with each group. But first check that k nodes are really left. If not, leave the rest unchanged
  Learn: [Reverse Linked List II (AlgoMaster)](https://algomaster.io/learn/dsa/reverse-linked-list-ii) — read "Approach 2: In-Place Reversal with Pointer Manipulation", up to the code
  Done: you can draw the list after each move for `[1, 2, 3]`, from place 1 to 3.
### Pattern
```python
class Node:
    def __init__(self, key=0, val=0):
        self.key = key                    # needed when the node is evicted
        self.val = val
        self.prev = self.next = None

class LRUCache:
    def __init__(self, capacity):
        self.cap = capacity
        self.map = {}                     # key: its node
        self.head, self.tail = Node(), Node()     # two dummies
        self.head.next = self.tail        # the oldest is right after head
        self.tail.prev = self.head        # the newest is right before tail

    def _remove(self, n):                 # take n out of the list
        n.prev.next = n.next
        n.next.prev = n.prev

    def _add(self, n):                    # put n at the newest end
        last = self.tail.prev
        last.next = n
        n.prev = last
        n.next = self.tail
        self.tail.prev = n

    def get(self, key):
        if key not in self.map:
            return -1
        n = self.map[key]
        self._remove(n)                   # these two lines move n
        self._add(n)                      # to the newest end
        return n.val

    def put(self, key, val):
        if key in self.map:
            self._remove(self.map[key])   # drop the old node
        n = Node(key, val)
        self.map[key] = n
        self._add(n)
        if len(self.map) > self.cap:
            old = self.head.next          # the oldest node
            self._remove(old)
            del self.map[old.key]
```
**The idea:** the list shows the order of use, and the dictionary leads straight into the list. Every use moves a node to the newest end, so the oldest one is always right after `head`. Names that start with `_`, such as `_remove`, are only for use inside the class.

Here are six calls on a cache with capacity 2:

| Call | Returns | Keys in the list, oldest first | What happened |
|---|---|---|---|
| `put(1, 10)` | | 1 | a new node |
| `put(2, 20)` | | 1, 2 | a new node, now it is full |
| `get(1)` | 10 | 2, 1 | 1 was used, so it moves to the newest end |
| `put(3, 30)` | | 1, 3 | too many, so the oldest key, 2, is evicted |
| `get(2)` | -1 | 1, 3 | 2 is gone |
| `put(1, 11)` | | 3, 1 | the key was there: a new value, and nothing is evicted |

Now look closely at `get(1)` in the third row. The list is head, 1, 2, tail, and `n` is node 1:

| Line | What changes | The list, from head to tail |
|---|---|---|
| `n.prev.next = n.next` | `next` of head is now 2 | head, 2, tail |
| `n.next.prev = n.prev` | `prev` of 2 is now head | node 1 is out in both directions |
| `last = self.tail.prev` | `last` is node 2 | |
| `last.next = n` | `next` of 2 is now 1 | |
| `n.prev = last` | `prev` of 1 is now 2 | |
| `n.next = self.tail` | `next` of 1 is now tail | head, 2, 1, tail |
| `self.tail.prev = n` | `prev` of tail is now 1 | correct in both directions |
### Solve
- 146 — First study the pattern. Then close it, and write the whole class from memory in under 20 minutes. Start with `_remove` and `_add`, and test them alone. Do it again tomorrow.
  Asks: build a cache with a fixed capacity. `get(key)` returns the value or -1. `put(key, value)` stores a value, and evicts the least recently used key if there are too many. Both must take O(1). The six calls in the table above are a good test.
- 92 — Use a dummy, and go through the list only once. How many steps does it take from the dummy to the node before place m?
  Asks: reverse only the nodes from place m to place n, counted from 1. `[1, 2, 3, 4, 5]` with 2 and 4 gives `[1, 4, 3, 2, 5]`.
- 25 — This one is hard. Write a helper that checks if k nodes are left. Then reverse one group with your code from 92. Which node is the last one of the group afterwards? The next group hangs on it.
  Asks: reverse the list in groups of k nodes. If fewer than k are left at the end, leave them as they are. `[1, 2, 3, 4, 5]` gives `[2, 1, 4, 3, 5]` for k = 2, and `[3, 2, 1, 4, 5]` for k = 3.
### Prove
- Q: How would you make this LRU cache thread-safe?
  A: Thread-safe means that several threads, parts of a program that run at the same time, can use the cache without breaking it. The simplest way is one lock: only the thread that holds it may work with the cache. You need it for `get` too, because even `get` moves a node. If many threads wait for the lock, split the keys into several small caches by their hash. Each one has its own lock and its own list. Then each part evicts its own oldest item, which may not be the oldest of all. That is usually good enough.
- Q: LRU or LFU: when is each better?
  A: LFU means least frequently used: it evicts the item that was used the fewest times. LRU is good if things that were used a moment ago will soon be used again, and it adapts quickly. But if somebody reads a long list of items once, they push out everything useful. LFU keeps items that are popular for a long time. But an old favourite can stay long after people stopped using it, unless the counts shrink with time.
### Read
- [LRU Cache, Leetcode 146 (NeetCode, video)](https://www.youtube.com/watch?v=7ABFKPK2hD4) — "Drawing solution" shows how the dictionary and the list work together
- [functools.lru_cache (Python docs)](https://docs.python.org/3/library/functools.html#functools.lru_cache) — Python's ready-made LRU cache, which remembers the results of a function

## Day 30: Review and mock interview 2
Goal: Name the right pattern within two minutes of reading a problem.
Time: 120 minutes
### Learn
- **Pattern triggers** — In an interview, nobody tells you which pattern you need. But its words often give it away. Today you collect these triggers on one page, from memory. So you see which patterns you really know.
  Word: quickselect — finds the k-th smallest number without sorting everything. You learn it on day 32
  - First 15 minutes: close your notes. Write a table with two columns, phrase and pattern, for everything since day 1
  - Four lines to start with: "longest" and "contiguous" mean a sliding window. "Next greater" means a monotonic stack. "Make the largest part as small as possible" means binary search on the answer. "k-th largest" means a heap or quickselect
  - Next 5 minutes: compare with your notes and with the linked page, and add what was missing
  - Last 10 minutes: choose ten problems from days 13 to 29. Read only the "Asks" line. Say the pattern, and the word that told you
  Learn: [Pattern Recognition Guide (CS_basics)](https://yennj12.js.org/CS_basics/patterns.html) — read the table "Array / String Keywords". The tables after it are for later days
  Done: you named at least 8 of the ten patterns, each within two minutes. The others are in your error log.
- **Talk while coding** — An interviewer can only judge what they hear and see. So solve problem 402 today like in a real interview: aloud, with a timer, and with your phone recording. Then listen to yourself. It shows habits that you never notice.
  - Minutes 0 to 7: only talk. Say the problem in your own words, name the edge cases, and explain your plan and its Big-O
  - Minutes 7 to 17: before each block of code, say what it is for. Not "for i in range n", but "now I go through the digits"
  - Minutes 17 to 20: follow a small example through the code
  - Then listen, and count two things: silences longer than 20 seconds, and blocks of code that you wrote before you explained them. The aim is 0 and 0
  - If you need a quiet moment, announce it: "Let me think about the last digit for a moment"
  Learn: [How to Explain Your Code While Writing It (DEV Community)](https://dev.to/alex_hunter_44f4c9ed6671e/how-to-explain-your-code-while-writing-it-in-an-interview-2gl9) — read from "The Golden Rule: Explain Logic, Not Syntax" to "What If You Get Stuck?". You can ignore the tool it advertises
  Done: you wrote down both counts, and chose one habit to change in 658.
### Solve
- redo 84 — 20 minutes, with an empty file and no notes. Explain aloud where the width `i - stack[-1] - 1` comes from, and what the -1 at the bottom of the stack does. You pass if the first version you submit is right. If the time is up, stop, write one line in your error log, and repeat the problem in a week. These rules are for all four problems today.
  Asks: what is the largest rectangle that fits under the bars? `[3, 1, 3, 2, 2]` gives 6, from the last three bars with height 2.
- redo 33 — 15 minutes, and no mistakes with two numbers. Before you submit, test `[2, 1]` and `[1, 2]`, each with target 1, 2 and 3.
  Asks: at which index is the target in a rotated array? Return -1 if it is missing. `[5, 6, 1, 3]` and 3 give 3, and 2 gives -1.
- 402 — New, 20 minutes, with the recording. Which digit do you want to remove first? Read the number from left to right, and think about what makes it smaller. Also test a number whose digits only go up, and one with a zero in it.
  Asks: remove k digits, so that the number that is left is as small as possible. `"4382"` and k = 2 give `"32"`. `"1020"` and k = 1 give `"20"`, because zeros at the front are dropped. If no digit is left, return `"0"`.
- 658 — New, 20 minutes, aloud, with your new habit. Start with any solution that works. Then notice that the answer is always k neighbours in the list. Can you binary search the START of this window? Compare the number that would leave with the number that would come in.
  Asks: find the k numbers that are closest to x in a sorted list, and return them in sorted order. If two are equally close, the smaller one wins. `[1, 3, 4, 8, 9]` with k = 3 and x = 5 gives `[3, 4, 8]`.
### Prove
- Q: How do you decide between a sliding window and prefix sums plus a map?
  A: Ask what happens to your value when the window grows by one item. If it can only go one way, use a window. Examples are the sum of positive numbers, or the count of distinct values. Then you always know which end to move. If there are negative numbers, the sum can go up or down, and a window does not know what to do. Then use prefix sums with a dictionary. They also work well if you need the count of subarrays with an exact sum.
- Q: You finished with ten minutes left. What do you do?
  A: First follow a small example through the code by hand, line by line. Then test the edge cases: an empty input, one item, equal values. Say the time and the space in Big-O. Then name one thing you could improve, or what your solution costs compared with another one. Don't sit there in silence, and don't start to write everything again.
### Read
- [Remove K Digits, explained (NeetCode)](https://neetcode.io/solutions/remove-k-digits) — after your try: read "2. Greedy + Stack" and "Common Pitfalls"
- [Find K Closest Elements, explained (NeetCode)](https://neetcode.io/solutions/find-k-closest-elements) — after your try: read "5. Binary Search"
- [15 LeetCode patterns (AlgoMaster)](https://blog.algomaster.io/p/15-leetcode-patterns) — each pattern with a sentence about when to use it. You have already seen numbers 1 to 6

