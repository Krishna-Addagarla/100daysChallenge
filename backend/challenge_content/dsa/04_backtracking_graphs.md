# Phase: Backtracking and Graphs
Outcome: You model messy stories as graphs and pick BFS, DFS, Dijkstra, topological sort or union-find for a reason.

## Day 49: Backtracking with subsets
Goal: Write the three steps choose, explore and un-choose, and save a copy of every answer.
Time: 105 minutes
### Learn
- **The decision tree** — Find all subsets of `[1, 2]`. There are four: `[]`, `[1]`, `[2]` and `[1, 2]`. To miss none, draw your choices as a tree. Start with nothing. Each line down is one choice.
  Word: subset — a selection of the items. Their order does not matter, and it may be empty
  ```
  Way 1: take or skip?          Way 2: which item is next?

            []                         []
        /        \                    /  \
   take 1       skip 1              [1]  [2]
     [1]          []                 |
    /   \       /    \             [1, 2]
  [1,2] [1]   [2]    []
  ```
  - In way 1, the answers are the leaves. In way 2, every node is an answer
  - Way 2 only looks to the right of the last item. So `[2, 1]` never appears
  - The code uses one list: append an item, go down, and remove it on the way back. That is the backtracking from day 37, and the promise of day 17: know how to go back one step
  Learn: [Subsets (Hello Interview)](https://www.hellointerview.com/learn/code/backtracking/subsets) — read "Explanation" and "Writing the Backtracking Function". It uses way 1
  Done: you can draw both trees for `[1, 2, 3]`, and find 8 subsets in each.
- **Copy at the leaf** — The whole search uses one list, `path`, and changes it all the time. So when `path` is an answer, save a copy: `out.append(path[:])`. Without the `[:]`, you save the list itself, and it changes later.
  - Example: `path` is `[1]`. After `out.append(path)`, `out` is `[[1]]`. After `path.pop()`, `out` is `[[]]`, because both names lead to the same list
  - At the end of the search, every item is removed again. So all your answers are empty
  - Make this mistake once on purpose. For `[1, 2, 3]`, today's pattern then returns eight empty lists
  - A copy of k items takes k steps. That is why the time is O(n × 2^n), and not O(2^n)
  Learn: [Programming FAQ (Python docs)](https://docs.python.org/3/faq/programming.html#why-did-changing-list-y-also-change-list-x) — read "Why did changing list 'y' also change list 'x'?", down to the list of the two factors and the example with numbers
  Done: you can say why `out.append(path)` gives eight empty lists, although `path` was different each time.
- **Skipping duplicates** — `[1, 2, 2]` has the value 2 twice. Without care, `[1, 2]` appears two times: once with the first 2, and once with the second. So sort the list, and then never start two branches of the same node with the same value.
  Word: branch — one of the lines down from a node, with everything below it
  - Sorting puts equal values side by side. In `[2, 1, 2]` without sorting, you would get `[2]` twice
  - The test: `if i > start and nums[i] == nums[i - 1]: continue`. The loop of one node begins at `start`
  - `i == start` is the first choice of this node, so it is always allowed. That is how `[2, 2]` is still found, one level deeper
  - With `i > 0` instead, you would lose `[2, 2]` and `[1, 2, 2]`
  Learn: [Subsets II (AlgoMaster)](https://algomaster.io/learn/dsa/subsets-ii) — read "Approach 2: Backtracking with Pruning (Optimal)", down to the end of "Example Walkthrough". It uses `[1, 2, 2]` too
  Done: you can draw the tree for `[1, 2, 2]`, and cross out the two branches that are skipped.
### Pattern
```python
# All different subsets of [1, 2, 2]:
#
#               []
#           /    |    \
#        [1]    [2]    x          x: the second 2 is skipped, because
#       /   \     |                  the first 2 was already tried here
#  [1, 2]    x  [2, 2]
#     |
# [1, 2, 2]
def subsets_with_dup(nums):
    nums.sort()
    out, path = [], []

    def explore(start):                       # may use the items from position start on
        out.append(path[:])                   # every node is an answer: save a copy
        for i in range(start, len(nums)):
            if i > start and nums[i] == nums[i - 1]:
                continue                      # same value, same node: skip
            path.append(nums[i])              # choose
            explore(i + 1)                    # explore
            path.pop()                        # un-choose

    explore(0)
    return out
```
**The idea:** one call of `explore` is one node of the tree. Its loop goes through the branches, from left to right. `path` always holds the choices from the top down to the place where you are now.

Follow the code with `[1, 2, 2]`. The two 2s are at the positions 1 and 2:

| Step | What happens | `path` after it | Saved |
|---|---|---|---|
| 1 | `explore(0)` | `[]` | `[]` |
| 2 | choose 1, call `explore(1)` | `[1]` | `[1]` |
| 3 | choose the first 2, call `explore(2)` | `[1, 2]` | `[1, 2]` |
| 4 | choose the second 2, call `explore(3)`. Nothing is left, so it returns | `[1, 2, 2]` | `[1, 2, 2]` |
| 5 | undo the second 2 | `[1, 2]` | |
| 6 | undo the first 2 | `[1]` | |
| 7 | the next choice is the second 2: skip it | `[1]` | |
| 8 | undo the 1 | `[]` | |
| 9 | choose the first 2, call `explore(2)` | `[2]` | `[2]` |
| 10 | choose the second 2, call `explore(3)` | `[2, 2]` | `[2, 2]` |
| 11 | undo the second 2, and then the first 2 | `[]` | |
| 12 | the next choice is the second 2: skip it | `[]` | |

There are 6 subsets. Without the two skips, `[1, 2]` and `[2]` would be there twice. Compare step 4 with step 7: in step 4, the second 2 is the first choice of its node, so `i` equals `start`. In step 7, it is the second choice.

If all numbers are different, you don't need the sorting and the skip. What is left is way 2 for problem 78.

**A third way for 78, with bits:** one number can describe one subset. Bit i says whether item i is in it: 1 for yes, 0 for no. Such a number is called a bitmask. For `[1, 2, 3]`, take the number 5, which is 101. Bits 0 and 2 are 1, so the subset is `[1, 3]`.

- So count from 0 to 7, and turn each number into a subset. You know the test `(m >> i) & 1` from day 47
- New is `1 << n`: a 1 with n zeros behind it, which is 2^n. So `range(1 << 3)` goes from 0 to 7
### Solve
- 78 — Write it in three ways: take or skip, which item is next, and the bitmask. In the first way, each call makes two more calls. When do you save a copy there?
  Asks: return all subsets of a list of different numbers, in any order. `[1, 2]` gives `[]`, `[1]`, `[2]` and `[1, 2]`.
- 90 — Write today's pattern from memory. Then draw the tree for `[1, 2, 2]`, and use it to explain `i > start` aloud.
  Asks: the same, but the list can hold equal numbers, and no subset may appear twice. `[2, 2]` gives `[]`, `[2]` and `[2, 2]`.
- 77 — Use way 2, and save only when `path` has k numbers. Then prune (day 47): how many numbers do you still need, and how many are left? If too few are left, stop the loop. Count the calls. For n = 20 and k = 16, it is 1,047,225 without this test, and 20,349 with it.
  Asks: return all ways to pick k numbers from 1 to n. The order does not matter. For n = 3 and k = 2: `[1, 2]`, `[1, 3]` and `[2, 3]`.
### Prove
- Q: What is the time complexity of generating all subsets?
  A: O(n × 2^n). Each item is in or out, so there are 2^n subsets, and copying one of them takes up to n steps. You cannot do better, because the output itself is that large. For 3 items, that is 8 subsets with 12 numbers in total.
- Q: What separates backtracking from plain brute force?
  A: Brute force builds every complete candidate, and tests it at the end. Backtracking builds a candidate step by step, and leaves a branch as soon as it cannot succeed. So everything below that branch is never built. The worst case can be the same, but good pruning often removes most of the tree.
### Read
- [Subsets, Leetcode 78 (NeetCode, video)](https://www.youtube.com/watch?v=REOH22Xwdkk) — the tree for take or skip, drawn step by step
- [Algorithms by Jeff Erickson: Backtracking (free chapter)](https://jeffe.cs.illinois.edu/teaching/algorithms/book/02-backtracking.pdf) — harder: a university text. The part on Subset Sum also takes or skips each item

## Day 50: Permutations and combinations
Goal: Decide for each problem: a start index or a used list, and may an item be used again?
Time: 80 minutes
### Learn
- **Does order matter?** — Ask this first: are `[1, 2]` and `[2, 1]` the same answer? If yes, you look for combinations. Only move forward, with `start`, as on day 49. If no, you look for permutations. Then every item that is still free can come next, also an earlier one.
  Word: combination — a selection whose order does not matter: a team of 2 out of 5 people
  ```
                  []
         /        |        \
       [1]       [2]       [3]
      /   \     /   \     /   \
   [1,2][1,3][2,1][2,3][3,1][3,2]
     |    |    |    |    |    |
    123  132  213  231  312  321
  ```
  - For permutations, the loop always starts at 0. A list `used` with True or False for each item says what is already in `path`
  - Choose means two changes: `used[i] = True` and `path.append(nums[i])`. So you must undo both
  - Only the leaves are answers: save when `path` has all n items
  Learn: [Permutations (AlgoMaster)](https://algomaster.io/learn/dsa/permutations) — read "Approach 1: Backtracking with Used Array", down to "Example Walkthrough"
  Done: you can say for a PIN code and for a pizza with 3 toppings which of the two it is, and why.
- **Reusing items** — May you take the same item again? Then the next call starts at the same place: `explore(i, ...)`. If each item can be used only once, it starts one place later: `explore(i + 1, ...)`.
  - Example: numbers 1 and 2, and the sum 3. With reuse you get `[1, 1, 1]` and `[1, 2]`. Without reuse, only `[1, 2]`
  - Why this ends, although you can reuse forever: every number is larger than 0, so what is left gets smaller with each step
  - Problem 39 allows reuse. Its sister, problem 40, does not, and its list can hold equal numbers. So 40 also needs the skip from day 49: `[2, 2, 3]` with the sum 5 gives `[2, 3]` only once
  - Problem 39 has no equal numbers in its list, so it needs no skip
  Learn: [Combination Sum II (AlgoMaster)](https://algomaster.io/learn/dsa/combination-sum-ii) — read "Approach 2: Backtracking with Sorting and Duplicate Skipping", down to "Algorithm". Today's pattern shows the version with reuse
  Done: you can name the two places where the code for 39 and 40 differs.
- **Prune with sorting** — If a number is larger than what is left, it cannot help. If the numbers are sorted, all later ones are even larger. So stop the whole loop with `break`.
  - Example: 3 is left, and the numbers are 2, 3, 6, 7. At the 6, stop. You need not look at the 7
  - `continue` is also correct, but it still looks at every later number. And without sorting, `break` is wrong: a smaller number could come later
  - Count it for `[2, 3, 6, 7]` with the sum 7. If you call first and only then notice that the rest is below 0, you need 28 calls. With the test before the call, 10
  - For the numbers 2 to 31 with the sum 30, it is 102,627 calls against 5,604
  Learn: [Combination Sum (AlgoMaster)](https://algomaster.io/learn/dsa/combination-sum) — read "Approach 2: Backtracking with Pruning (Optimal)", down to "Example Walkthrough"
  Done: you can say why `break` needs the sorting, and `continue` does not.
### Pattern
```python
# Numbers 2, 3, 5 and the sum 5. Each number can be used again.
#
#                  []  left 5
#            /      |       \
#         [2]      [3]      [5]
#       left 3    left 2    left 0: answer
#       /    \
#   [2, 2]  [2, 3]
#   left 1  left 0: answer
def combination_sum(cands, target):
    cands.sort()
    out, path = [], []

    def explore(start, left):                 # left: the sum that is still missing
        if left == 0:
            out.append(path[:])               # an answer: save a copy
            return
        for i in range(start, len(cands)):
            if cands[i] > left:
                break                         # too large, and all later ones too
            path.append(cands[i])             # choose
            explore(i, left - cands[i])       # i, not i + 1: the same number again
            path.pop()                        # un-choose

    explore(0, target)
    return out
```
**The idea:** this is day 49 with a goal. Each call knows how much is still missing. At 0 you have an answer. If the next number is too large, you go back.

`left` needs no undo: it is a number, and each call has its own. `path` is shared by all calls, so you must repair it.

Follow the code with `cands = [2, 3, 5]` and `target = 5`:

| Step | What happens | `path` after it | `left` |
|---|---|---|---|
| 1 | `explore(0, 5)` | `[]` | 5 |
| 2 | choose 2, call `explore(0, 3)` | `[2]` | 3 |
| 3 | choose 2 again, call `explore(0, 1)`. 2 is larger than 1: `break` | `[2, 2]` | 1 |
| 4 | undo the 2 | `[2]` | 3 |
| 5 | choose 3, call `explore(1, 0)`. Nothing is missing: save `[2, 3]` | `[2, 3]` | 0 |
| 6 | undo the 3. Next is the 5, larger than 3: `break` | `[2]` | 3 |
| 7 | undo the 2 | `[]` | 5 |
| 8 | choose 3, call `explore(1, 2)`. 3 is larger than 2: `break` | `[3]` | 2 |
| 9 | undo the 3 | `[]` | 5 |
| 10 | choose 5, call `explore(2, 0)`. Nothing is missing: save `[5]` | `[5]` | 0 |
| 11 | undo the 5 | `[]` | 5 |

The result is `[[2, 3], [5]]`, after 6 calls. Look at step 8: after the 3, the 2 is not tried any more, because `start` is 1. So `[3, 2]` never appears.

**Which template do you need?**

| The problem | The loop | The next call |
|---|---|---|
| order does not matter, each item once (78, 77) | from `start` | `explore(i + 1)` |
| order does not matter, reuse allowed (39) | from `start` | `explore(i)` |
| order matters, each item once (46) | from 0, skip the used items | `explore()` |
### Solve
- 46 — First write it with the `used` list. Then without it: the places before k are fixed. Swap each of the items from k on into place k, call the function for k + 1, and swap back.
  Asks: return all orders of a list of different numbers. `[1, 2]` gives `[1, 2]` and `[2, 1]`. For 3 numbers, there are 6.
- 39 — Write today's pattern from memory. Then change `explore(i, ...)` to `explore(i + 1, ...)`, and look at what is missing in the result.
  Asks: find all combinations with exactly this sum. Each number can be used as often as you like. `[2, 3, 5]` with the sum 5 gives `[2, 3]` and `[5]`.
### Prove
- Q: How do you produce the next permutation without generating all of them?
  A: "Next" means the next larger order, as in a dictionary. Go from the right, and find the first value that is smaller than its right neighbour. Swap it with the LAST value to its right that is larger than it. Then reverse everything behind this place. For `[1, 4, 3, 2]`: the value is 1, swap it with 2, and reverse the rest: `[2, 1, 3, 4]`. If there is no such value, the list is the largest order, so reverse all of it. This takes O(n) time and O(1) space.
- Q: What is the depth and size of the permutation tree?
  A: The depth is n, because each level adds one item. There are n! leaves: n choices for the first place, n - 1 for the second, and so on. Copying each answer takes n steps, so the total is O(n × n!). For 10 items, that is already 3,628,800 permutations. So it only works for n up to about 10.
### Read
- [Next Permutation, explained (NeetCode)](https://neetcode.io/solutions/next-permutation) — if you want more on the first question above: read "2. Greedy"
- [itertools (Python docs)](https://docs.python.org/3/library/itertools.html#itertools.permutations) — Python has `permutations` and `combinations` built in. Use them to test your own code

## Day 51: Backtracking under constraints
Goal: Build only valid candidates, instead of building everything and throwing the bad ones away.
Time: 105 minutes
### Learn
- **Build only what is legal** — Problem 22 wants all correct texts with n pairs of brackets, such as `(())` and `()()` for n = 2. You could build every text and test it. It is better to check before you add a bracket. Then no wrong text is ever finished.
  - Rule 1: you may add `(` if you have used fewer than n of them
  - Rule 2: you may add `)` if there are fewer `)` than `(` so far. Otherwise it closes nothing
  - Each finished text is now correct, so you need no test at the end
  - Compare for n = 10: there are 2^20 = 1,048,576 texts with 20 brackets, but only 16,796 of them are correct
  - Most backtracking problems have such rules. Say them aloud before you write code
  Learn: [Generate Parentheses (Hello Interview)](https://www.hellointerview.com/learn/code/backtracking/generate-parentheses) — read "Explanation", with its tree for n = 2, and "Writing the Backtracking Function"
  Done: you can say which brackets you may add after `(`, after `((` and after `()`, for n = 2.
- **Cutting a string** — Cut "aab" into pieces, so that every piece is a palindrome. The choice is where the first piece ends. If this piece is fine, do the same with the rest.
  Word: palindrome — a text that reads the same from both ends, such as "aba" or "aa"
  ```
              rest: aab
          a /     | aa   \ aab
     rest: ab   rest: b    no
     a /   \ ab    | b
  rest: b   no   done: aa, b
    | b
  done: a, a, b
  ```
  - One call gets `start`, the place where the rest begins. Its loop tries every `end` from `start` to the last letter
  - If the piece is no palindrome, go to the next `end`. Nothing below this branch is searched
  - When `start` is at the end of the string, all letters are used: save a copy
  - Many problems cut a string like this, for example into words from a dictionary
  Learn: [Palindrome Partitioning (AlgoMaster)](https://algomaster.io/learn/dsa/palindrome-partitioning) — read "Approach 1: Backtracking with Inline Palindrome Checks", down to "Example Walkthrough"
  Done: you can draw this tree for "aba", and find its two answers: a, b, a and aba.
- **Precompute checks** — The search asks again and again: is this piece a palindrome? For 16 times the letter a, it asks 65,535 times, but there are only 136 different pieces. So answer each of them once, before the search, and store the answers in a table.
  ```
           end 0   end 1   end 2       pal for "aab":
           a       a       b
  start 0  True    True    False       a, aa, aab
  start 1          True    False       a, ab
  start 2                  True        b
  ```
  - `pal[i][j]` is about the piece from i to j, both included
  - The rule: the first and the last letter are equal, and the part between them is a palindrome: `pal[i + 1][j - 1]`. With 1 or 2 letters, there is no part between them
  - The rule looks one row down. So fill the last row first
  - Filling it takes O(n^2). After that, every check is O(1)
  Learn: [Palindrome Partitioning (AlgoMaster)](https://algomaster.io/learn/dsa/palindrome-partitioning) — read "Approach 2: Backtracking with DP-Precomputed Palindrome Table", down to "Algorithm". It fills the table in another order, which also works
  Done: you can fill this table for "aba" by hand. Only "ab" and "ba" are False.
### Pattern
```python
# All correct texts with n = 2 pairs of brackets:
#
#              ""
#              |
#              (
#           /     \
#         ((       ()
#         |        |
#         (()      ()(
#         |        |
#         (())     ()()
def generate_parens(n):
    out, path = [], []

    def explore(opened, closed):              # how many "(" and ")" are in path
        if len(path) == 2 * n:
            out.append("".join(path))         # join makes a new string, so this is a copy
            return
        if opened < n:                        # rule 1
            path.append("(")
            explore(opened + 1, closed)
            path.pop()
        if closed < opened:                   # rule 2
            path.append(")")
            explore(opened, closed + 1)
            path.pop()

    explore(0, 0)
    return out
```
**The idea:** at every place there are only two choices, so you need no loop. Each choice has its own `if`, and each `if` is one of the two rules. Choose, explore and un-choose are the same as on day 49.

Follow the code with `n = 2`. There are 8 calls:

| Call | `opened, closed` | `path` | What happens |
|---|---|---|---|
| 1 | 0, 0 | empty | only `(` is allowed |
| 2 | 1, 0 | `(` | both are allowed: first `(` |
| 3 | 2, 0 | `((` | both `(` are used, so only `)` |
| 4 | 2, 1 | `(()` | only `)` |
| 5 | 2, 2 | `(())` | 4 brackets: save it |
| | back | `(` | undo the last three: `)`, then `)`, then `(`. You are in call 2 again |
| 6 | 1, 1 | `()` | call 2 now adds `)`. Here only `(` is allowed, because nothing is open |
| 7 | 2, 1 | `()(` | only `)` |
| 8 | 2, 2 | `()()` | 4 brackets: save it |
| | back | empty | undo all four, and call 1 ends |

The result is `["(())", "()()"]`. Every way down ends at an answer. So no call is wasted, and that is the whole point of today.
### Solve
- 17 — One digit per level of the tree, and the loop goes through its letters. Put the letters of the keys into a dictionary first. For an empty input, return `[]`, and not `[""]`.
  Asks: the keys 2 to 9 of an old phone stand for letters: 2 is abc, 3 is def, and so on. Return all texts that some digits can stand for. "23" gives 9 texts: ad, ae, af, bd, be, bf, cd, ce and cf.
- 22 — Say the two rules aloud before you write code. Then write today's pattern from memory.
  Asks: return all correct texts with n pairs of brackets. n = 1 gives `["()"]`, and n = 3 gives five texts.
- 131 — First test each piece with `piece == piece[::-1]`. When that works, add the table, and use it for the check.
  Asks: cut a string into palindromes, in all possible ways. "aab" gives `["a", "a", "b"]` and `["aa", "b"]`.
### Prove
- Q: How many valid parenthesis strings of n pairs exist?
  A: The n-th Catalan number: 1, 2, 5, 14, 42 for n = 1 to 5. The formula is C(2n, n) / (n + 1). Here C(2n, n) says in how many ways you can choose n places out of 2n. For n = 3, this is 20 / 4 = 5. It grows about as fast as 4^n / n^1.5. The same number counts the shapes of binary trees with n nodes: with 3 nodes, there are 5.
- Q: Why is the condition `closed < opened` enough for validity?
  A: A bracket text is correct if two things are true. Reading from the left, there are never more `)` than `(`. And at the end, there are equally many. The condition takes care of the first one, because a `)` is only added when a `(` is still open. For the second one: the text ends at 2n brackets, with at most n of `(` and never more `)` than `(`. So there are exactly n of each.
### Read
- [Algorithms by Jeff Erickson: Backtracking (free chapter)](https://jeffe.cs.illinois.edu/teaching/algorithms/book/02-backtracking.pdf) — harder: the part on Text Segmentation cuts a text without spaces into words

## Day 52: Backtracking on boards
Goal: Solve N-Queens with O(1) checks, and know how a Sudoku solver avoids useless guesses.
Time: 95 minutes
### Learn
- **Mark, explore, unmark** — In problem 79, you look for one word in a grid of letters. Step from cell to cell, as on day 47, and never use a cell twice. So write `"#"` into the cell, try its neighbours, and then write the letter back.
  - The `"#"` equals no letter of the word. So a used cell fails the normal test, and you need no extra set of visited cells
  - Write the letter back on EVERY way out. A typical mistake: `if dfs(...): return True` inside the loop. When the word is found, the function ends, and the `"#"` stays in the grid
  - For one word, nobody notices. But if you search the same grid for a second word, letters are missing
  - The safe order: store the result in `found`, write the letter back, and then `return found`
  Learn: [Word Search (Hello Interview)](https://www.hellointerview.com/learn/code/backtracking/word-search) — read "Explanation", "Depth-First Search Function" and "Keeping Track of Visited Cells"
  Done: you can search a grid for two words in a row, and it looks the same before and after.
- **Diagonals by arithmetic** — Problem 51: put n queens on a board with n rows and n columns. A queen attacks everything in its row, its column and its two diagonals, and no queen may attack another. Two sums find the diagonals.
  Word: diagonal — cells in a slanted line, like (0, 0), (1, 1), (2, 2)
  ```
  row - col              row + col
  0  -1  -2  -3          0   1   2   3
  1   0  -1  -2          1   2   3   4
  2   1   0  -1          2   3   4   5
  3   2   1   0          3   4   5   6
  ```
  - Left: going down to the right, the number stays the same. Right: going down to the left. So each diagonal has its own number
  - Keep three sets: used columns, used `row - col` and used `row + col`. A cell is free if none of its three numbers is there. That is O(1)
  - Rows need no set, because each call places one queen in its own row
  Learn: [N-Queens (AlgoMaster)](https://algomaster.io/learn/dsa/n-queens) — read "Approach 2: Backtracking with Hash Sets", down to "Example Walkthrough"
  Done: you can give the three numbers of a queen in row 2, column 1: 1, 1 and 3.
- **Pick the hardest spot first** — A Sudoku has 9 rows, 9 columns and 9 boxes, and each must hold the digits 1 to 9 once. A program can try digits with backtracking. But which empty cell should it fill first? The one with the fewest possible digits.
  - Say one cell allows only 4 or 7, and another allows five digits. Starting with the first gives 2 branches, and one of them is right. Starting with the second gives 5 branches, and 4 are wrong
  - A cell with one possible digit needs no guess at all. A cell with none tells you at once that an earlier guess was wrong
  - Example: a puzzle with 51 empty cells. Filled from left to right, it took 4,209 calls. With the fewest digits first, it took 52: not one wrong guess
  - The rule works for many puzzles: start where you have the least choice
  Learn: [Sudoku Solver (AlgoMaster)](https://algomaster.io/learn/dsa/sudoku-solver) — read "Intuition" under "Approach 3: Backtracking with Bitmask Constraints and MRV Heuristic". MRV is this rule: minimum remaining values
  Done: you can explain on a half-filled Sudoku why this rule leaves fewer branches.
### Pattern
```python
# The first answer for n = 4:
#
#         column 0 1 2 3
#   row 0        . Q . .
#   row 1        . . . Q
#   row 2        Q . . .
#   row 3        . . Q .
def n_queens(n):
    cols, d1, d2 = set(), set(), set()        # used columns, row - col, row + col
    place, out = [], []                       # place[r] is the column of the queen in row r

    def explore(r):                           # put a queen into row r
        if r == n:                            # all rows are filled: draw the board
            out.append(["." * c + "Q" + "." * (n - c - 1) for c in place])
            return
        for c in range(n):
            if c in cols or r - c in d1 or r + c in d2:
                continue                      # attacked by an earlier queen
            cols.add(c)                       # choose: four changes
            d1.add(r - c)
            d2.add(r + c)
            place.append(c)
            explore(r + 1)
            cols.remove(c)                    # un-choose: undo all four
            d1.remove(r - c)
            d2.remove(r + c)
            place.pop()

    explore(0)
    return out
```
**The idea:** each level of the tree is one row, and the choice is the column. A cell that is attacked is never used, so every full board is correct.

Follow the code with `n = 4` up to the first answer:

| Step | Row | What happens | `place` after it |
|---|---|---|---|
| 1 | 0 | put the queen in column 0 | `[0]` |
| 2 | 1 | 0 is the same column. 1 has `r - c` = 0, as the first queen. Take 2 | `[0, 2]` |
| 3 | 2 | all four are attacked: 0 and 2 by column, 1 by `r + c` = 3, and 3 by `r - c` = -1. Go back and undo | `[0]` |
| 4 | 1 | take the next column, 3 | `[0, 3]` |
| 5 | 2 | 0 is the same column. Take 1 | `[0, 3, 1]` |
| 6 | 3 | all four are attacked. Go back and undo | `[0, 3]` |
| 7 | 2 | 2 and 3 are attacked too. So undo row 1, and then row 0 | `[]` |
| 8 | 0 | take the next column, 1 | `[1]` |
| 9 | 1 | only 3 is free | `[1, 3]` |
| 10 | 2 | 0 is free | `[1, 3, 0]` |
| 11 | 3 | 0 and 1 are the same column. 2 is free | `[1, 3, 0, 2]` |
| 12 | 4 | all rows are filled: save the board | |

Steps 3, 6 and 7 show backtracking at its best. The first queen in the corner was wrong, and the code found out after very few tries. In total there are 2 answers for n = 4.

For n = 8, there are 92 answers. With one queen in each row, there are 8^8 = 16,777,216 boards. The code finds all the answers with 2,057 calls.
### Solve
- 79 — First count the letters: if the word needs more of a letter than the board has, return False at once. A test: a board of 6 rows and 6 columns with only the letter a, and the word "aaaaaaaaab". Without counting first, this takes more than 200,000 calls.
  Asks: can you find the word by stepping down, up, right or left, without using a cell twice? In the grid `[["c", "a"], ["r", "t"]]`, "cat" gives True. "car" gives False, because a and r are not neighbours.
- 51 — Hard. Before you start, write down from memory which number stays the same on which diagonal. Then write today's pattern, and check that you undo everything you changed.
  Asks: place n queens so that none attacks another, and return all such boards as lists of strings. For n = 1, it is `[["Q"]]`. For n = 2 and n = 3, there is no answer.
### Prove
- Q: Why is word search O(cells × 3^L) and not 4^L?
  A: L is the length of the word. You can start at every cell. The first step has four directions, but after that, the cell you came from is marked. So at most three directions are left for each letter. With the first step counted exactly, it is cells × 4 × 3^(L - 1), as on day 47. In big-O, this is the same as cells × 3^L, because 4/3 is a fixed number.
- Q: How do you return after finding just one solution?
  A: Let the function return True when it has solved the rest, and False when it cannot. In the loop, stop as soon as a call returns True, and return True yourself. So the success goes up through all the calls, and nobody tries anything else. Undo a choice only if the call returned False. Then the solution is still on the board at the end. In a Sudoku you want exactly that.
### Read
- [Solving Every Sudoku Puzzle (Peter Norvig)](https://norvig.com/sudoku.html) — a famous article. The part "Search" explains why the cell with the fewest digits comes first

## Day 53: Graphs and depth-first search
Goal: Store any graph in code, walk through it without going in circles, and count its separate parts.
Time: 100 minutes
### Learn
- **Adjacency list or matrix** — A graph is a set of points, called nodes, and lines between them, called edges. A tree is a graph too, but a graph can also have circles and separate parts. In code, each node gets a list of its neighbours.
  Word: vertex — another name for a node. V and E count the nodes and edges
  Word: directed — each edge goes one way, like "A follows B". Undirected: both ways, like a friendship
  ```
  0 --- 1      4          0: [1, 2]      3: [1, 2]
  |     |      |          1: [0, 3]      4: [5]
  2 --- 3      5          2: [0, 3]      5: [4]
  ```
  - On the right is the adjacency list. Each edge goes both ways, so it is there twice
  - It needs only O(V + E) memory, so it is the usual choice
  - An adjacency matrix is a V × V table, with a 1 for each edge. Checking for one edge takes O(1). But 10,000 nodes need 100,000,000 cells
  Learn: [DSA Graphs (W3Schools)](https://www.w3schools.com/dsa/dsa_theory_graphs.php) — read from the top to the end of "Adjacency List Graph Representation"
  Done: you can draw a directed graph with 4 nodes, and write its adjacency list.
- **Visited timing** — In the graph above, you can walk 0, 1, 3, 2, 0, and so on forever. So remember which nodes you have seen, in a set. Mark a node when you ADD it to the stack, not when you take it out.
  - Mark late, and the same node gets in twice. Start at 0 and add 1 and 2. Take 2, and add 3. Take 3: node 1 is waiting already, but it has no mark. So you add it again
  - Test it with today's part 2, on a grid of 300 rows and 300 columns, full of "1". Marking early adds 90,000 cells to the stack. Marking late adds 179,401, even if you skip marked cells when you take them out
  - Without this skip, it never ends in practice. With a queue, a grid of only 10 by 10 already adds 184,755 cells instead of 100
  Learn: [Number of Islands (AlgoMaster)](https://algomaster.io/learn/dsa/number-of-islands) — read "Approach 2: BFS (Breadth-First Search)", down to "Algorithm". The part "Correctness" is about this point
  Done: you can show in today's pattern the two lines in each part that mark a node.
- **Counting components** — The graph above has two separate parts: 0, 1, 2, 3 and 4, 5. To count such parts, go through all nodes. If a node is not visited yet, it belongs to a new part: add one, and visit everything you can reach from it.
  Word: component — a group of nodes that are connected with each other, and with nothing outside the group
  - One search visits exactly one component. So the number of searches is the answer
  - A node without edges is a component of its own. So loop over the nodes, not over the edges
  - The total is still O(V + E), although there is a search inside a loop: each node is visited only once in all the searches together
  Learn: [Number of Connected Components, explained (NeetCode)](https://neetcode.io/solutions/number-of-connected-components-in-an-undirected-graph) — read "Intuition" and "Algorithm" under "1. Depth First Search", and then "Common Pitfalls"
  Done: you can say at which nodes a new search starts in the graph above: at 0 and at 4.
### Pattern
```python
# Part 1: count the components of a graph
#   0 --- 1      4
#   |     |      |
#   2 --- 3      5
# n = 6, edges = [(0, 1), (0, 2), (1, 3), (2, 3), (4, 5)]
def count_components(n, edges):
    neighbours = {v: [] for v in range(n)}    # build the adjacency list
    for a, b in edges:
        neighbours[a].append(b)
        neighbours[b].append(a)               # leave this line out if the graph is directed

    visited = set()
    count = 0
    for start in range(n):
        if start in visited:
            continue
        count += 1                            # a new component
        visited.add(start)
        stack = [start]
        while stack:
            v = stack.pop()
            for w in neighbours[v]:
                if w not in visited:
                    visited.add(w)            # mark when adding
                    stack.append(w)
    return count

# Part 2: the same on a grid. "1" is land, "0" is water
#   1 1 0
#   0 1 0        2 islands: three cells, and one cell
#   0 0 1
def count_islands(grid):
    rows, cols = len(grid), len(grid[0])
    count = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] != "1":
                continue
            count += 1                        # a new island
            grid[r][c] = "0"                  # mark it: turn it into water
            stack = [(r, c)]
            while stack:
                x, y = stack.pop()
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= nx < rows and 0 <= ny < cols and grid[nx][ny] == "1":
                        grid[nx][ny] = "0"    # mark when adding
                        stack.append((nx, ny))
    return count
```
**The idea:** start at a node that nobody has visited, and take along everything you can reach. This is the DFS from day 33, with your own stack and with marks. A tree needs no marks, because you can only go down. A graph can lead you back.

Follow part 1 with the small graph:

| Step | What happens | Stack after it | `count` |
|---|---|---|---|
| 1 | 0 is new: mark it and start | 0 | 1 |
| 2 | take 0: mark and add 1 and 2 | 1, 2 | 1 |
| 3 | take 2: 0 is marked, so add only 3 | 1, 3 | 1 |
| 4 | take 3: 1 and 2 are marked, so add nothing | 1 | 1 |
| 5 | take 1: 0 and 3 are marked | empty | 1 |
| 6 | the loop goes on: 1, 2 and 3 are visited. 4 is new | 4 | 2 |
| 7 | take 4: add 5 | 5 | 2 |
| 8 | take 5: 4 is marked. Then the loop sees that 5 is visited | empty | 2 |

**A grid is a graph too.** Each cell is a node, and its edges go to the cells below, above, right and left. You need no adjacency list, because you can calculate the neighbours. In part 2, the marks are in the grid itself: visited land becomes "0". This saves the set, but it changes the input. In an interview, ask first whether you may do that.

With the small grid, a search starts at (0, 0). It adds (0, 1), and then (1, 1). The next "1" is at (2, 2), and a second search starts there. (1, 1) and (2, 2) touch only at a corner, so they are not neighbours. The result is 2.

Why not recursion? One island can have 90,000 cells. The calls could then be far deeper than Python's limit of about 1,000 (day 31). Your own stack has no such limit.
### Solve
- 733 — Start at the given cell, and go only to neighbours with its old colour. Painting is the mark. What happens if the new colour equals the old one? Think about it before you run your code.
  Asks: paint a cell of an image, and everything connected to it that has the same colour, as with the paint bucket in a drawing program. `[[1, 1, 0], [0, 1, 0], [0, 0, 1]]` from cell (0, 0) with the colour 2 gives `[[2, 2, 0], [0, 2, 0], [0, 0, 1]]`.
- 200 — Solve it with DFS, as in part 2. Then change it to BFS: a deque, and `popleft` instead of `pop`. Come back after day 58, and say how union-find would do it.
  Asks: count the islands in a grid of "1" (land) and "0" (water). Land is connected down, up, right and left. The grid in part 2 has 2 islands.
- 695 — Let one search count its cells, and keep the largest count. With recursion: a land cell returns 1 plus what its four neighbours return. What does water return? This grid holds the numbers 1 and 0, not text.
  Asks: how many cells does the largest island have? In the grid of part 2, it is 3. If there is no land, the answer is 0.
### Prove
- Q: Number of islands: what if the grid does not fit in memory?
  A: Read it row by row. Two rows are enough at a time: the last one and the new one. Give each group of land a label. If a new cell touches land above it or to its left, it gets the same label. If it touches two groups, they become one group. The structure that joins groups quickly is called union-find, and you learn it on day 58. With many computers, each one solves a block of the grid. At the end, join the groups that touch along the borders of the blocks.
- Q: Why is graph traversal O(V + E)?
  A: Each node is marked once, so it is added and taken out once. That is V. When you take a node out, you look at its list of neighbours. All these lists together hold each edge once if the graph is directed, and twice if it is undirected. That is E or 2E. The graph above has 6 nodes and 5 edges, and its lists have 10 entries. Added up, this is O(V + E).
### Read
- [Graph Traversal (VisuAlgo)](https://visualgo.net/en/dfsbfs) — draw a graph, and watch DFS and BFS walk through it
- [Graph Algorithms for Technical Interviews (freeCodeCamp, video)](https://www.youtube.com/watch?v=tWVWeAqZ0WU) — a long, slow course for beginners. Use it if graphs still feel strange after today

## Day 54: BFS and shortest steps
Goal: Find the smallest number of moves from a start to a goal, also when there are many starts.
Time: 80 minutes
### Learn
- **Why BFS gives the shortest path** — On day 35, BFS visited a tree level by level. On a graph, it does the same with marks. First come all nodes 1 step away, then all 2 steps away, and so on. So when you first reach a node, you came on a shortest path.
  Word: distance — the smallest number of edges you need from one node to another
  ```
  A --- B
  |     |        from A to D: 1 step
  D --- C
  ```
  - DFS gives no such promise. From A, it may walk to B, C and D, and reach D after 3 steps. BFS adds D right at the start
  - Store the distance when you add a node: the distance of the node you came from, plus 1. It is also the mark
  - This is only correct if every edge costs the same. If not, you need another method (day 61)
  Learn: [Breadth-first search (cp-algorithms)](https://cp-algorithms.com/graph/breadth-first-search.html) — read from the top to the end of "Description of the algorithm"
  Done: you can write the distances from node 0 in the graph of day 53: 0, 1, 1, 2 for the nodes 0 to 3, and none for 4 and 5.
- **Many sources at once** — In problem 994, some oranges in a box are rotten. Every minute, each rotten one infects the fresh ones next to it. When are all rotten? They all spread at the same time. So put ALL rotten oranges into the queue at the start, with time 0.
  Word: source — a node where the search starts
  - Each round of the queue is one minute, like one level on day 35
  - Picture one invisible node that is connected to all sources. Starting with all of them is the same as a normal BFS from this node
  - One search after the other gives a wrong time. Take the row 2, 1, 1, 1, 2, where 2 is rotten and 1 is fresh. Both ends spread, and all are rotten after 2 minutes. The left end alone would need 3
  Learn: [Rotting Oranges (Hello Interview)](https://www.hellointerview.com/learn/code/breadth-first-search/rotting-oranges) — read "Explanation", with the pictures of each minute, down to "Solution"
  Done: you can write down the queue after each minute for a row with the values 2, 1, 1, 1, 2.
- **Reverse the question** — Problem 542: for each 1 in a grid, how far is the nearest 0? Searching from each 1 is slow. So turn the question around: start at all 0s together, and let the distances spread. One search answers it for every cell.
  - Example: 30 rows and 30 columns of 1s, with a single 0 in the corner. One search from each 1 takes more than 500,000 cells out of its queue. One search from the 0 takes 900
  - With a search from each cell, the time is O(cells^2) in the worst case. With one search, it is O(cells)
  - You may turn it around because each step can be walked both ways. If the edges are directed, you must reverse them too
  - The rule: if there are many starts and few goals, start at the goals
  Learn: [01 Matrix (AlgoMaster)](https://algomaster.io/learn/dsa/01-matrix) — read "Intuition" under "Approach 1: BFS from Each Cell (Brute Force)", and then "Approach 2: Multi-source BFS (Optimal)", down to "Algorithm"
  Done: you can say what the sources are when you want the distance from every house to its nearest shop.
### Pattern
```python
from collections import deque

# How far is the nearest 0, for every cell?
#
#   0 1 1           0 1 2
#   1 1 1    gives  1 2 1
#   1 1 0           2 1 0
def distance_to_zero(mat):
    rows, cols = len(mat), len(mat[0])
    dist = [[-1] * cols for _ in range(rows)]        # -1: not visited yet
    queue = deque()
    for r in range(rows):
        for c in range(cols):
            if mat[r][c] == 0:                       # every 0 is a source
                dist[r][c] = 0
                queue.append((r, c))

    while queue:
        r, c = queue.popleft()                       # the oldest entry first
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < rows and 0 <= nc < cols and dist[nr][nc] == -1:
                dist[nr][nc] = dist[r][c] + 1        # one step further, and marked
                queue.append((nr, nc))
    return dist
```
**The idea:** it is part 2 of day 53 with two changes. `popleft` makes it a BFS, so near cells come before far cells. And all sources are in the queue before the loop starts.

Follow the code with the grid above. The sources are (0, 0) and (2, 2):

| Step | Taken out | Gets a distance | Queue after it |
|---|---|---|---|
| start | | (0, 0) and (2, 2) get 0 | (0, 0), (2, 2) |
| 1 | (0, 0) | (1, 0) and (0, 1) get 1 | (2, 2), (1, 0), (0, 1) |
| 2 | (2, 2) | (1, 2) and (2, 1) get 1 | (1, 0), (0, 1), (1, 2), (2, 1) |
| 3 | (1, 0) | (2, 0) and (1, 1) get 2 | (0, 1), (1, 2), (2, 1), (2, 0), (1, 1) |
| 4 | (0, 1) | (0, 2) gets 2 | (1, 2), (2, 1), (2, 0), (1, 1), (0, 2) |
| 5 to 9 | the other five | nothing: all cells have a distance | empty |

This is how the distances spread over the grid. A dot is a cell without a distance:

| | At the start | After step 2 | After step 4 |
|---|---|---|---|
| row 0 | `0 . .` | `0 1 .` | `0 1 2` |
| row 1 | `. . .` | `1 . 1` | `1 2 1` |
| row 2 | `. . 0` | `. 1 0` | `2 1 0` |

Look at the queue: all cells with distance 1 stand before all cells with distance 2. That is why the first number a cell gets is always the smallest.

`dist` does two jobs here. It holds the answer, and -1 means "not visited". So you need no set.
### Solve
- 994 — Count the fresh oranges first. Then run the BFS in rounds, as on day 35, and subtract each orange that turns rotten. What if some fresh ones are unreachable? Your count tells you. Also think of a box without any fresh orange: the answer is 0.
  Asks: 2 is a rotten orange, 1 is a fresh one, and 0 is an empty place. After how many minutes are all oranges rotten? `[[2, 1, 1], [0, 1, 1]]` gives 3. `[[2, 1, 0, 1]]` gives -1, because the last one is never reached.
- 1091 — There are eight directions here, also the slanted ones. Two loops over -1, 0 and 1 give you all of them. Check the start and the end cell first: if one of them is 1, there is no path. Note that the answer counts cells, not steps.
  Asks: how many cells are on the shortest path of 0s from the top left corner to the bottom right corner? `[[0, 1], [1, 0]]` gives 2. If there is no path, return -1.
### Prove
- Q: Why does BFS fail with different edge weights?
  A: A weight is the cost of an edge, such as the length of a road. BFS counts edges, and does not look at costs. Say one road goes straight to the goal and costs 10. Another way has three roads that cost 1 each. BFS finds the first one, because it has only one edge. But the second one costs only 3. If the weights differ and none is negative, use Dijkstra's algorithm. You learn it on day 61.
- Q: What is bidirectional BFS and why is it faster?
  A: Search from the start and from the goal at the same time, until the two searches meet. Say each node leads to b new nodes, and the goal is d steps away. A normal BFS visits about b^d nodes. Each of the two searches only goes half the way, so it visits about b^(d/2). With b = 10 and d = 6, that is about 1,000,000 nodes against 2 × 1,000. You must know the goal before you start.
### Read
- [BFS Algorithm Common Patterns (labuladong)](https://labuladong.online/en/algo/essential-technique/bfs-framework/) — optional: read "Bidirectional BFS Optimization" for the second question above
- [Rotting Oranges, Leetcode 994 (NeetCode, video)](https://www.youtube.com/watch?v=y704fEOx0s0) — many sources at once, drawn on a grid

## Day 55: Copying graphs and starting from borders
Goal: Copy a graph that has cycles, and solve grid problems by starting at the edge of the grid.
Time: 110 minutes
### Learn
- **Create before you recurse** — Problem 133 wants a copy of a whole graph. Walk through it with DFS, and make a new node for each old one. As on day 28, a dictionary leads from each old node to its copy. Store the copy in it BEFORE you go to the neighbours.
  Word: clone — an exact copy made of new objects only, so the same as a deep copy
  - Say the nodes 1 and 2 are connected. To finish the copy of 1, you need the copy of 2. And to finish that one, you need the copy of 1
  - If the copy of 1 is stored already, you just use it. If not, you copy 1 again, then 2 again, and so on. Python stops with a `RecursionError`
  - The dictionary does two jobs: it is the visited set, and it holds the results
  Learn: [Clone Graph (AlgoMaster)](https://algomaster.io/learn/dsa/clone-graph) — read "Approach 2: DFS with Hash Map (Recursive)", down to the end of "Algorithm"
  Done: you can say what goes wrong for two connected nodes if you store the copy only at the end.
- **Work from the border** — Problem 130: some groups of "O" touch the edge of the grid. All the others must become "X". You could collect each group and then test it. It is simpler to turn the question around, as yesterday: start at the edge.
  ```
  given        after the search    answer
  X O X X      X S X X             X O X X
  X O X X      X S X X             X O X X
  X X O X      X X O X             X X X X
  X X X X      X X X X             X X X X
  ```
  - Start at every "O" on the border, and mark all you can reach with "S", for safe
  - An "O" that is left cannot reach the edge. It becomes "X". Each "S" becomes "O" again
  - The lowest "O" touches another one only at a corner. That does not count
  - The "S" is a temporary mark. It also means "visited"
  Learn: [Surrounded Regions (Hello Interview)](https://www.hellointerview.com/learn/code/depth-first-search/surrounded-regions) — read "Explanation", with its pictures, and stop before the code
  Done: you can draw a grid with 4 rows and 4 columns, and do the three steps on paper.
- **Two searches, then intersect** — Problem 417: a grid holds the height of the land. The Pacific is above and on the left, the Atlantic below and on the right. Water flows to neighbours that are lower or equally high. From which cells can it reach both?
  ```
  heights    to the Pacific    to the Atlantic    both
  1 2 3          x x x              . . x         . . x
  1 5 2          x x .              . x x         . x .
  4 1 1          x . .              x x x         x . .
  ```
  - Turn it around: start at the ocean and climb, to neighbours that are higher or equally high
  - All cells at one ocean start together, like the sources of day 54
  - Search once for each ocean, and take the cells in both sets
  - The slow way goes down from every cell. In a flat grid of 30 by 30, it handles 810,000 cells. Two searches handle 1,800
  Learn: [Pacific Atlantic Water Flow (AlgoMaster)](https://algomaster.io/learn/dsa/pacific-atlantic-water-flow) — read "Approach 2: Reverse DFS from Ocean Borders (Optimal)", down to the end of "Example Walkthrough"
  Done: you can climb from the Atlantic in the small grid, and find its 6 cells.
### Pattern
```python
# Copy this graph:
#
#   1 --- 2
#   |     |
#   4 --- 3
class Node:                                   # LeetCode gives you this class
    def __init__(self, val=0, neighbors=None):
        self.val = val
        self.neighbors = neighbors if neighbors is not None else []

def clone_graph(node):
    copies = {}                               # old node -> its copy

    def dfs(old):                             # returns the copy of old
        if old in copies:
            return copies[old]                # we have it already
        new = Node(old.val)
        copies[old] = new                     # store it first ...
        for nb in old.neighbors:
            new.neighbors.append(dfs(nb))     # ... and then visit the neighbours
        return new

    return dfs(node) if node else None        # an empty graph has no node
```
**The idea:** `dfs(old)` always returns the copy of `old`. Either the copy is there already, or it is made now. So for each neighbour, you call `dfs` and add what it returns.

Follow the code with the graph above. Node 1 has the neighbours 2 and 4, node 2 has 1 and 3, node 3 has 2 and 4, and node 4 has 1 and 3. A new node is written with a star, so 1* is the copy of 1.

| Step | Call | In `copies`? | What happens |
|---|---|---|---|
| 1 | `dfs(1)` | no | make 1*, then ask for 2 |
| 2 | `dfs(2)` | no | make 2*, then ask for 1 |
| 3 | `dfs(1)` | yes | returns 1*. So 2* gets its first neighbour. Node 2 asks for 3 |
| 4 | `dfs(3)` | no | make 3*, then ask for 2 |
| 5 | `dfs(2)` | yes | returns 2*. Node 3 asks for 4 |
| 6 | `dfs(4)` | no | make 4*, then ask for 1 and for 3 |
| 7 | `dfs(1)` | yes | returns 1*. Node 4 asks for 3 |
| 8 | `dfs(3)` | yes | returns 3*. Now 4*, 3* and 2* are complete, one after the other. Node 1 asks for 4 |
| 9 | `dfs(4)` | yes | returns 4*. Now 1* is complete |

Look at step 3. The copy of 1 is returned although it has no neighbours yet. That is fine: everybody gets the same object, and its list is filled later.

There are 9 calls: one for the start, and one for each of the 8 entries in the four lists. So the time is O(V + E), as on day 53.
### Solve
- 133 — First write today's pattern from memory. Then write it with BFS: make the copy of a neighbour when you add it to the queue. Which line connects the copies? And what do you return for an empty graph?
  Asks: you get one node of a graph in which you can reach every node. Return the copy of this node, with all the nodes and edges behind it. For two connected nodes 1 and 2, the result is a new 1 whose neighbour is a new 2, and its neighbour is the new 1.
- 130 — Start from the border, and use a temporary mark. The grid can have 200 rows and 200 columns, so take your own stack and no recursion (day 53). At the end, go over all cells once. Careful: an "S" that becomes "O" must not become "X" one line later.
  Asks: change every group of "O" that does not touch the edge of the grid to "X". Change the grid itself, and return nothing. The first grid above becomes the last one.
- 417 — Write one function that gets the starting cells of an ocean, and returns the set of all cells it can climb to. Call it twice. Then give the cost of the slow way too: one search from each cell is O(cells^2) in the worst case.
  Asks: list all cells from which water can flow to both oceans. For the small grid above, these are `[0, 2]`, `[1, 1]` and `[2, 0]`, the cells with the heights 3, 5 and 4.
### Prove
- Q: How does Python's `copy.deepcopy` handle cycles?
  A: It keeps a dictionary, called memo. The key is the `id` of an old object, a number that belongs only to this object. The value is the copy. Before it copies an object, it looks there. If it finds a copy, it uses it and does not go in again. And it stores the copy of a list or of your own object before it fills it. So this is the same technique as in clone graph.
- Q: When is reversing the direction of a search a good idea?
  A: When many starting points ask about a few targets. Say 1,000 houses want to know the way to the nearest hospital, and there are 3 hospitals. Starting at the houses means 1,000 searches. Starting at all 3 hospitals together needs only one, and it answers everybody. If the edges have a direction, walk them backwards: water flows down, so the search of problem 417 climbs up.
### Read
- [The copy module (Python docs)](https://docs.python.org/3/library/copy.html) — the list after "Two problems often exist with deep copy operations" names both problems, and the memo dictionary
- [Pacific Atlantic Water Flow, explained (NeetCode)](https://neetcode.io/solutions/pacific-atlantic-water-flow) — read "Common Pitfalls" after you have solved problem 417

## Day 56: Topological sort
Goal: Put tasks into an order where nothing comes too early, and find out when no such order exists.
Time: 105 minutes
### Learn
- **Kahn's method** — Some tasks must come before others, and you need one order for all. Draw an edge from the earlier task to the later one. Then take a task that waits for nothing, cross it out with its edges, and repeat.
  Word: topological order — all nodes in a row, so that every edge leads from an earlier node to a later one
  Word: in-degree — how many edges point to a node
  ```
  2 --> 0 --> 1 --> 4
  |           ^
  +---> 3 ----+
  ```
  - Say the direction in words first: "a before b". In problem 207, `[a, b]` means that b comes first
  - The in-degrees of the nodes 0 to 4 are 1, 2, 0, 1, 1. Only node 2 waits for nothing
  - When a node is done, its neighbours wait for one task less. At 0, they can go
  - If fewer than n nodes come out, there is a cycle: its nodes wait for each other
  Learn: [Course Schedule II (AlgoMaster)](https://algomaster.io/learn/dsa/course-schedule-ii) — read "Approach 1: BFS Topological Sort (Kahn's Algorithm)", down to the end of "Algorithm"
  Done: you can find the two topological orders of this graph.
- **DFS with three colours** — DFS can find a cycle too. Give each node a colour. White: not visited yet. Grey: you are still busy with it, so it is on the current path. Black: finished, with everything behind it. If you meet a grey node, you have walked in a circle.
  - A node turns grey when you go in, and black when all its neighbours are done
  - Why a set of visited nodes is not enough: in the graph above, DFS walks 2, 0, 1, 4 and comes back to 2. Then it walks to 3, and meets 1 again. The set only says "visited". That looks like a cycle, but it is none: 1 is black
  - You get the order for free. Write a node down when it turns black: 4, 1, 0, 3, 2. Read it backwards: 2, 3, 0, 1, 4
  - Why backwards: a node turns black only after everything that must come later
  Learn: [Course Schedule II (AlgoMaster)](https://algomaster.io/learn/dsa/course-schedule-ii) — read "Approach 2: DFS Topological Sort", down to the end of "Algorithm"
  Done: you can say which nodes are grey when DFS meets node 1 for the second time: 2 and 3.
- **Where it is used** — You need this order whenever one thing depends on another. Before pip installs a Python package, it installs the other packages that this one needs. A spreadsheet calculates a cell after the cells in its formula. In an interview, name an example like this.
  Word: DAG — directed acyclic graph, which means a directed graph without cycles
  - More examples: course plans, building a program from many files, and data pipelines, where data goes through one step after the other
  - Airflow is a tool that runs such pipelines. It calls each of them a Dag
  - LangGraph is a tool for AI agents. Its flows may have loops, and with a loop there is no topological order
  - Python has this method built in: `graphlib.TopologicalSorter`. For a cycle, it raises a `CycleError`. In an interview, write Kahn's method yourself
  Learn: [Topological Sort (Hello Interview)](https://www.hellointerview.com/learn/ai-coding/patterns/topological-sort) — read the text at the top and "Recognizing the pattern". The last part of the page costs money, and you don't need it
  Done: you can name three words in a problem that make you think of this method.
### Pattern
```python
from collections import deque

#   2 --> 0 --> 1 --> 4         n = 5
#   |           ^               edges = [(2, 0), (2, 3), (0, 1), (3, 1), (1, 4)]
#   +---> 3 ----+
def topo_order(n, edges):                     # edges: pairs (before, after)
    after = [[] for _ in range(n)]            # after[a]: the tasks that wait for a
    waiting = [0] * n                         # the in-degree of each node
    for a, b in edges:
        after[a].append(b)
        waiting[b] += 1

    queue = deque(i for i in range(n) if waiting[i] == 0)    # these can start now
    order = []
    while queue:
        node = queue.popleft()
        order.append(node)
        for nxt in after[node]:
            waiting[nxt] -= 1                 # one task less to wait for
            if waiting[nxt] == 0:
                queue.append(nxt)
    return order if len(order) == n else []   # empty: there is a cycle
```
**The idea:** the queue holds all tasks that could be done right now. Each finished task may set others free.

Follow the code with the graph above:

| Step | Taken out | `waiting` for 0 to 4, after the step | Queue after it | `order` |
|---|---|---|---|---|
| start | | `[1, 2, 0, 1, 1]` | 2 | `[]` |
| 1 | 2 | `[0, 2, 0, 0, 1]` | 0, 3 | `[2]` |
| 2 | 0 | `[0, 1, 0, 0, 1]` | 3 | `[2, 0]` |
| 3 | 3 | `[0, 0, 0, 0, 1]` | 1 | `[2, 0, 3]` |
| 4 | 1 | `[0, 0, 0, 0, 0]` | 4 | `[2, 0, 3, 1]` |
| 5 | 4 | `[0, 0, 0, 0, 0]` | empty | `[2, 0, 3, 1, 4]` |

In step 2, node 1 still waits for 3. So it does not join the queue yet. That is why its number is counted down, instead of adding it at the first visit as in a normal BFS. You need no visited set: a number reaches 0 only once.

**Now add a cycle:** with one more edge from 4 to 3, the nodes 3, 1 and 4 wait for each other. The code takes out 2 and 0, and then the queue is empty. `order` has 2 nodes instead of 5, so the result is `[]`.

Each node is taken out once, and each edge is used once. So the time is O(V + E).
### Solve
- 207 — Kahn first, then three-colour DFS. Write down the direction of the edges before you code. For the DFS, start at every white node, because the graph can have separate parts. Up to 2,000 courses can form one long chain: think of Python's recursion limit (day 31).
  Asks: there are n courses, and `[a, b]` means: finish b before you take a. Can you finish all of them? For 2 courses, `[[1, 0]]` gives True. `[[1, 0], [0, 1]]` gives False.
- 210 — The same, but return the order. Solve it with both methods. With DFS, don't forget to turn the list around at the end.
  Asks: return an order in which you can take all courses. If there are several, each of them is correct. If there is none, return `[]`. For 2 courses and `[[1, 0]]`, it is `[0, 1]`.
- 2115 — Recipes and ingredients: what are the nodes, and what are the edges? Then think about the start. An ingredient that is no recipe has in-degree 0. But may it go into the queue if you don't have it?
  Asks: you have some supplies, as much as you want of each. Which recipes can you make? A recipe can be an ingredient of another one. Bread needs flour and water, and toast needs bread and butter. With flour and water, you can make only bread, because the butter is missing.
### Prove
- Q: How do you find the minimum time to finish all tasks when independent ones run in parallel?
  A: At first, set `finish[i]` to the time of task i alone. Then go through the tasks in topological order. For each edge from a to b, set `finish[b] = max(finish[b], finish[a] + time[b])`, because b can only start when its slowest earlier task is done. The answer is the largest finish time. In the graph above, say the tasks 2, 0, 3, 1, 4 take 3, 2, 5, 1, 2 days. Then everything is done after 11 days: 2, 3, 1 and 4 take 3 + 5 + 1 + 2. This longest path is called the critical path.
- Q: Why do you need three colours to find a cycle in a directed graph?
  A: Two different paths can lead to the same node, and that is no cycle. So "visited before" proves nothing. Only a node that is still on the current path proves a cycle, because then a path leads from this node back to itself. That is why "in progress" (grey) and "done" (black) must be different.
### Read
- [Topological Sorting (cp-algorithms)](https://cp-algorithms.com/graph/topological-sort.html) — the version with DFS once more, with short code in C++
- [graphlib (Python docs)](https://docs.python.org/3/library/graphlib.html) — try the small example with `static_order()`. Careful: its dictionary lists for each node what comes BEFORE it

## Day 57: Harder dependency graphs
Goal: Turn a graph around, carry information along the topological order, and build a graph from words.
Time: 95 minutes
### Learn
- **Safe nodes** — Problem 802: follow the edges from a node. If every possible way comes to an end, the node is safe. If even one way can lead into a cycle, it is not safe.
  Word: terminal node — a node without an edge that goes out, so every way ends there
  ```
  0 --> 1 --> 2
  |
  +---> 3 --> 4 --+
        ^         |
        +---------+
  ```
  - Here, 1 and 2 are safe. 0 is not: one way ends at 2, but the other one goes round and round
  - With three colours: if a neighbour is grey, or turns out to be unsafe, stop and leave your own node grey. So at the end, black means safe
  - With Kahn's method: start at the terminal nodes and walk backwards. For each node, count the edges that go OUT. At 0, all its neighbours are safe, so it is safe too
  Learn: [Find Eventual Safe States (AlgoMaster)](https://algomaster.io/learn/dsa/find-eventual-safe-states) — read "Approach 2: Topological Sort on Reverse Graph", down to the end of "Algorithm"
  Done: you can find the safe nodes of this graph in both ways.
- **Passing sets forward** — Must course a come before course b? One search per question is slow if there are many questions. So go through the courses once, in topological order. Each course hands on a set: all courses before it, and itself.
  Word: bitset — one number used as a set. Bit a is 1 if a is in the set, as with the bitmask of day 49
  - When you come to a node, its own set is complete, because everything before it is done
  - In Python, a set works. A bitset is faster, because the computer joins many bits in one step
  - In our test with 2,000 courses and 100,000 edges, sets took 0.8 seconds and bitsets 0.03
  - The cost is O(V × E), divided by the number of bits per step: 30 in Python, often 64 in other languages
  Learn: [Course Schedule IV (AlgoMaster)](https://algomaster.io/learn/dsa/course-schedule-iv) — read "Approach 4: Topological Sort with Reachability Propagation", down to the end of "Algorithm". It uses sets, and today's pattern uses bitsets
  Done: you can write the set of every node in the graph of day 56. Node 1 has 0, 2 and 3.
- **Building the graph from words** — Problem 269: a list of words is sorted by an alphabet you don't know. Find the order of the letters. Each letter is a node. Compare each word with the next one: the first place where they differ gives you one edge.
  - Example: "ba", "bc", "ac". The first two words say "a before c". The last two say "b before a". So the order is b, a, c
  - Only the FIRST difference counts. In "ba" and "ac", the second letters tell you nothing
  - If a longer word stands before its own beginning, as in "abc", "ab", the list is wrong. Return an empty string
  - Letters without any edge are nodes too. Put all letters into the graph first
  - A cycle also means that the list is wrong
  Learn: [Alien Dictionary (AlgoMaster)](https://algomaster.io/learn/dsa/alien-dictionary) — read "Approach 1: BFS Topological Sort (Kahn's Algorithm)", down to the end of "Algorithm"
  Done: you can write the edges for "ca", "cb", "ab", and then the order of the letters: c, a, b.
### Pattern
```python
# The graph of day 56:
#   2 --> 0 --> 1 --> 4
#   |           ^
#   +---> 3 ----+
order = [2, 0, 3, 1, 4]                       # from topo_order of day 56
after = [[1], [4], [0, 3], [1], []]           # after[a]: the nodes that a leads to

def reachable_sets(n, order, after):
    before = [0] * n                          # one bitset per node, all empty
    for a in order:
        for b in after[a]:
            before[b] |= before[a] | (1 << a)    # all that is before a, and a itself
    return before

def is_before(before, a, b):                  # must a come before b?
    return (before[b] >> a) & 1 == 1          # look at bit a
```
**The idea:** everything that comes before a also comes before b, if an edge leads from a to b. So b takes over the whole set of a, and adds a itself.

`1 << a` is the set that holds only a. The sign `|` joins two sets: a bit is 1 if it is 1 in at least one of them. And `x |= y` is short for `x = x | y`.

Follow the code with the graph above. Read the bits from the right: the last digit is node 0.

| a | Edge to | The set of a, plus a | Set of b after it | As bits |
|---|---|---|---|---|
| 2 | 0 | 2 | node 0: 2 | `00100` |
| 2 | 3 | 2 | node 3: 2 | `00100` |
| 0 | 1 | 2, 0 | node 1: 0, 2 | `00101` |
| 3 | 1 | 2, 3 | node 1: 0, 2, 3 | `01101` |
| 1 | 4 | 0, 2, 3, 1 | node 4: 0, 1, 2, 3 | `01111` |

Node 1 gets something twice: first from 0, and then from 3. Only then is it its turn to hand on its set. That is why you need the topological order. If 1 came before 3, node 4 would never hear of node 3.

`is_before(before, 2, 4)` is True, although no edge leads from 2 to 4. `is_before(before, 0, 3)` is False.
### Solve
- 802 — First with three colours, then with the reversed graph. Up to 10,000 nodes can form one long chain, so the recursion can get too deep (day 31). Kahn's method has no such problem.
  Asks: `graph[i]` is the list of nodes that node i leads to. Return all safe nodes, from small to large. The graph in the first topic is `[[1, 3], [2], [], [4], [3]]`, and the answer is `[1, 2]`.
- 269 — Premium, which means that LeetCode wants money for it. Use the free copy on [NeetCode ("Alien Dictionary")](https://neetcode.io/problems/foreign-dictionary/question), or do it on paper. The same edge can appear twice. If you keep the edges in sets, raise the in-degree only when the edge is new.
  Asks: the words are sorted by an unknown alphabet. Return the letters in their order, as one string. "ba", "bc", "ac" gives "bac". If several orders fit, each of them is correct. If none fits, return an empty string.
### Prove
- Q: How do you detect that a topological order is unique?
  A: Look at the queue in Kahn's method. It must hold exactly one node before every step. If two nodes are ready at the same time, neither of them waits for the other. So you can take either one first, and there is more than one order. In the graph of day 56, 0 and 3 are in the queue together, and that graph has two orders.
- Q: How do you return the smallest order alphabetically?
  A: Use a min-heap instead of the queue. Then the smallest node that is ready always goes next. For example, there are the nodes 0, 1 and 2, and only one edge, from 0 to 1. The normal queue gives 0, 2, 1, and the heap gives 0, 1, 2. Each node goes into the heap once and comes out once, so the cost is O(E + V log V).
### Read
- [Finding a cycle (cp-algorithms)](https://cp-algorithms.com/graph/finding-cycle.html) — read "Algorithm": the three colours once more, and how to get the nodes of the cycle
- [Alien Dictionary, Leetcode 269 (NeetCode, video)](https://www.youtube.com/watch?v=6kTZYvNNyps) — if building the graph from words is still unclear

## Day 58: Union-find
Goal: Keep track of connected groups while new edges arrive.
Time: 110 minutes
### Learn
- **Two operations** — Which nodes belong together? `find` names the leader of a group, and `union` joins two groups when an edge arrives.
  Word: leader — the one member that stands for the whole group. Many pages say "root"
  - How `find` walks from parent to parent until it reaches the leader
  - Why careless joining makes long chains, so that one `find` takes `O(n)`
  - Union by size: hang the smaller group under the leader of the larger one
  - Path compression: each `find` moves the nodes on its way closer to the leader
  Learn: [Introduction to Union Find (AlgoMaster)](https://algomaster.io/learn/dsa/union-find-introduction) — read from "What is Union Find?" to the end of "Optimizations". Rank there means height
  Done: you can draw the groups after joining 1-2, 3-4 and 2-4, and name the leader. Today's code says 1.
- **Cycle detection for free** — If both ends of a new edge already have the same leader, this edge closes a cycle.
  - Same leader means: a path between the two nodes exists already
  - `union` tells you: it returns False, and joins nothing
  - This works only for undirected graphs. For directed ones, use three colours (day 56)
  Learn: [Graphs Cycle Detection (W3Schools)](https://www.w3schools.com/dsa/dsa_algo_graphs_cycledetection.php) — play the animation, and read "Union-Find Cycle Detection"
  Done: you can say why, of the edges 0-1, 1-2, 3-2, 0-3, 4-5, only 0-3 closes a cycle.
- **DFS or union-find** — For a graph that never changes, DFS is simpler. Union-find wins when edges arrive one by one, with questions in between.
  - Why a new DFS after every edge is too slow
  - Problem 200 (day 53) with union-find: join each land cell with its land neighbours
  - Union-find cannot remove edges. If you know all removals, go backwards and add them
  Learn: [Number of Islands II (AlgoMaster)](https://algomaster.io/learn/dsa/number-of-islands-ii) — read "Approach 1: BFS/DFS After Each Operation", and "Intuition" under "Approach 2: Union Find (Optimal)"
  Done: you can say how the number of islands changes when a new cell touches two islands: 1 more, then 2 fewer.
### Pattern
```python
#   0 --- 1      4
#         |      |      joined: 0-1, 1-2, 3-2, 4-5
#   3 --- 2      5      groups: 2
class DSU:                                    # disjoint set union = union-find
    def __init__(self, n):
        self.parent = list(range(n))          # at first, each node is its own leader
        self.size = [1] * n
        self.groups = n

    def find(self, x):                        # the leader of x
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]    # path compression
            x = self.parent[x]
        return x

    def union(self, a, b):                    # join the groups of a and b
        a, b = self.find(a), self.find(b)
        if a == b:
            return False                      # already together: a cycle
        if self.size[a] < self.size[b]:
            a, b = b, a                       # now a leads the larger group
        self.parent[b] = a
        self.size[a] += self.size[b]
        self.groups -= 1
        return True
```
**The idea:** a leader is a node that is its own parent. `union` changes only one arrow, from one leader to the other, so first find both leaders. Each real join makes one group out of two.
### Solve
- 547 — Call `union` for every 1 in the table, and return `groups`. Then solve it with DFS, and compare: which code is shorter?
  Asks: `isConnected[i][j]` is 1 if the cities i and j are connected. How many groups are there? `[[1, 1, 0], [1, 1, 0], [0, 0, 1]]` gives 2.
- 684 — Go through the edges in order. Which one joins nothing? The nodes start at 1, so make the `DSU` one larger.
  Asks: a tree got one extra edge. Which edge can go? If several can, return the last one in the list. `[[1, 2], [1, 3], [2, 3]]` gives `[2, 3]`.
- 1319 — Count the spare cables, which join nothing, and the groups. How many cables connect g groups?
  Asks: cables join n computers, and you may move cables. How many moves connect all? n = 4 and `[[0, 1], [0, 2], [1, 2]]` gives 1. Too few cables: -1.
### Prove
- Q: What happens without path compression and union by size?
  A: The groups can become long chains, so one `find` takes `O(n)`. Either improvement alone brings this down to about `O(log n)`. Both together cost `O(α(n))`, say "alpha of n". This number is never above 4 in practice, so the time is nearly constant.
- Q: How do you support removing edges with union-find?
  A: If you know all steps in advance, go through them backwards. Then each removal becomes an addition. Otherwise you need another structure, such as a union-find that can undo its last joins, or "dynamic trees".
- Q: How do you check that an undirected graph with n nodes is a tree?
  A: It must be connected and have exactly n - 1 edges. With union-find: if one edge joins nothing, it closes a cycle, so return False. At the end, exactly one group must be left.
### Read
- [Disjoint Set Union (cp-algorithms)](https://cp-algorithms.com/data_structures/disjoint_set_union.html) — read "Path compression optimization", with its picture, and "Union by size / rank"

## Day 59: Union-find in disguise
Goal: Spot grouping problems that never mention a graph.
Time: 80 minutes
### Learn
- **What are the nodes?** — The story is about accounts or equations, not about a graph. You decide what a node is, and what joins two nodes.
  - Accounts: a node is an account. A shared email joins two accounts
  - A dictionary leads from each email to the first account that has it
  - Equations: a node is a letter. `a==b` joins two letters
  Learn: [Accounts Merge (AlgoMaster)](https://algomaster.io/learn/dsa/accounts-merge) — read "Approach 3: Union Find on Account Indices", down to the end of "Algorithm"
  Done: you can finish this sentence for accounts and for equations: "A node is ..., and two nodes are joined when ...".
- **Order the work** — First do all joins, and only then the checks. A check that comes too early does not know the later joins.
  - Example: `a!=b`, `b==c`, `a==c`. In this order, the first check finds no problem
  - After all joins, a and b are in one group. So the answer is False
  - So go through the list twice: first every `==`, then every `!=`
  Learn: [Satisfiability of Equality Equations (James Plank, University of Tennessee)](https://web.eecs.utk.edu/~jplank/topcoder-writeups/Leetcode/Satisfiability-of-Equality-Equations/index.html) — read "Hints"
  Done: you can say why one pass from left to right gives the wrong answer for this example.
- **Grid cells as numbers** — Union-find wants the nodes 0 to n - 1. So the cell (r, c) becomes the number `r * cols + c`.
  Word: virtual node — an extra node that is no cell, but stands for something like "the border"
  - Why you multiply by the number of columns, not of rows
  - Join every border cell of problem 130 (day 55) with one virtual node
  - Then ask once: do this cell and the virtual node have the same leader?
  Learn: [Surrounded Regions (AlgoMaster)](https://algomaster.io/learn/dsa/surrounded-regions) — read "Approach 3: Union Find", down to the end of "Example Walkthrough". It calls the virtual node "sentinel"
  Done: you can give the cell (2, 1) its number in a grid with 3 rows and 4 columns: 9. The virtual node gets 12.
### Pattern
```python
# ["a==b", "b==c", "d!=a"]  ->  True
# ["a!=b", "b==c", "a==c"]  ->  False: a and b are both equal to c
def equations_possible(equations):
    parent = {}                               # letter -> the next one on the way to its leader

    def find(x):
        if x not in parent:
            parent[x] = x                     # a new letter is its own leader
        while parent[x] != x:
            parent[x] = parent[parent[x]]     # path compression
            x = parent[x]
        return x

    for e in equations:                       # first pass: all joins
        if e[1] == "=":
            parent[find(e[0])] = find(e[3])
    for e in equations:                       # second pass: all checks
        if e[1] == "!" and find(e[0]) == find(e[3]):
            return False
    return True
```
**The idea:** this is the union-find of day 58, with a dictionary instead of a list. So the nodes can be letters, emails or anything else that is hashable. There is no union by size here: with path compression alone, `find` is fast enough.
### Solve
- 721 — Join the accounts that share an email. Then put each email into the list of its leader, and sort the lists.
  Asks: an account is a name and some emails. Accounts that share an email belong to one person. Merge them, with sorted emails. The same name alone proves nothing.
- 947 — Join stones that share a row or a column. One stone per group must stay. Why? The answer is the number of stones minus the number of groups.
  Asks: you may take a stone if another stone is left in its row or column. How many can you take? `[[0, 0], [0, 1], [1, 1], [2, 2]]` gives 2.
### Prove
- Q: What is the complexity of accounts merge?
  A: Let N be the number of emails in all accounts together. Joining the accounts takes about `O(N)`, because each `find` is nearly constant. Sorting the emails for the output takes `O(N log N)`. That is the larger part, so it decides.
- Q: How would you merge user accounts across billions of records?
  A: Use many machines, in rounds. Each record starts with its own label, and takes the smallest label of its neighbours until nothing changes. After that, handle only new links. Watch out for a shared email such as `none@none.com`: it would join thousands of strangers.
### Read
- [Most Stones Removed, explained (NeetCode)](https://neetcode.io/solutions/most-stones-removed-with-same-row-or-column) — after your own try: read "2. Union-Find on Rows and Columns", where a node is a row or a column
- [Union/Find (OpenDSA, Virginia Tech)](https://opendsa-server.cs.vt.edu/OpenDSA/Books/CS3/html/UnionFind.html) — "Weighted Union" and "Path Compression" show how the structure gets faster step by step

## Day 60: Searching through states
Goal: Run BFS where a node is a whole situation, not a place.
Time: 110 minutes
### Learn
- **State = all you must remember** — In a maze with locked doors, your place is not enough. You also need to know which keys you hold.
  Word: state — one complete situation: everything that decides what you can do next
  - For a lock with four wheels, the state is the four digits, such as "0000"
  - For the maze, it is (row, column, keys held). Leave out how you got there
  - Count the states before you code: 10,000 is fine, 1,000,000,000 is too many
  Learn: [Open the Lock (AlgoMaster)](https://algomaster.io/learn/dsa/open-the-lock) — read "Understanding the Problem", and "Approach 1: BFS" down to the end of "Algorithm"
  Done: you can name the state of both examples, and count the states of the lock: 10 × 10 × 10 × 10.
- **Implicit neighbours** — In word ladder, nobody gives you the edges. "hot" and "dot" are neighbours because they differ in one letter.
  Word: implicit — not stored anywhere. Your code finds the neighbours when it needs them
  - Comparing all pairs costs `O(n^2 × L)` for n words with L letters
  - Patterns: "hot" belongs to `*ot`, `h*t` and `ho*`. Words in the same pattern are neighbours
  - Or try all 26 letters in each place, and look in a set
  Learn: [Word Ladder (AlgoMaster)](https://algomaster.io/learn/dsa/word-ladder) — read "Approach 2: BFS with Pattern Map", down to the end of "Algorithm"
  Done: you can compare the work for 5,000 words with 5 letters: about 12.5 million pairs, or 625,000 new words to look up.
- **Visited must cover the whole state** — You may enter the same cell again if you hold a new key. So mark the state, not the cell.
  - Put the full tuple into the set: `(row, col, walls_left)`
  - Same cell, more walls left: that is another state, and it can reach more
  - With marks on cells only, the first visit blocks a better one later
  Learn: [Shortest Path in a Grid with Obstacles Elimination (AlgoMaster)](https://algomaster.io/learn/dsa/shortest-path-in-a-grid-with-obstacles-elimination) — read "Understanding the Problem", and "Intuition" under "Approach 1: BFS with State Tracking"
  Done: you can say why (1, 2) with 1 wall left and (1, 2) with 0 left are two states.
### Pattern
```python
from collections import deque

def fewest_steps(start, goal, neighbours):    # neighbours: a function, state -> list of states
    if start == goal:
        return 0
    visited = {start}
    queue = deque([start])
    steps = 0
    while queue:
        steps += 1
        for _ in range(len(queue)):           # one level = one step
            for state in neighbours(queue.popleft()):
                if state == goal:
                    return steps
                if state not in visited:
                    visited.add(state)        # mark the whole state
                    queue.append(state)
    return -1

def turn_one_wheel(state):                    # "0000" -> "1000", "9000", "0100", ...
    result = []
    for i in range(4):
        for turn in (1, 9):                   # 9 forward is the same as 1 back
            digit = (int(state[i]) + turn) % 10
            result.append(state[:i] + str(digit) + state[i + 1:])
    return result

# fewest_steps("0000", "0190", turn_one_wheel) gives 2
```
**The idea:** the BFS never changes. Only `neighbours` knows the rules of the puzzle, so for a new problem you write only this function. A state goes into a set, so it must be hashable: a string or a tuple, not a list.
### Solve
- 127 — Hard. The answer counts words, not steps. Then add bidirectional BFS: search from both ends, always grow the smaller side. With 5,000 random words (5 letters, a to h), ours was over 10 times faster.
  Asks: change one letter at a time, using only listed words. How many words has the shortest way? "hit" to "cog" with hot, dot, dog, cog gives 5.
- 1293 — The state is (row, col, walls left). Then try marks on cells only: the example below gives -1, which is wrong.
  Asks: walk from corner to corner, breaking at most k walls (1). How many steps? `[[0, 0, 1, 0, 1], [1, 0, 0, 1, 0]]` with k = 1 gives 5.
### Prove
- Q: How do you estimate whether BFS over states is feasible?
  A: Multiply the number of values of each part, and then the moves per state. A 40 × 40 grid with 0 to 1,600 walls left has about 2.6 million states, and 4 moves each. That is about 10 million checks: possible, but slow in Python.
- Q: How do you return the path itself, not just its length?
  A: Use a dictionary instead of the visited set. When you first reach a state, store the state you came from. At the goal, follow these entries back to the start, and reverse the list.
### Read
- [Introduction to the A* Algorithm (Red Blob Games)](https://www.redblobgames.com/pathfinding/a-star/introduction.html) — read "Breadth First Search", down to "Early exit": how to get the path itself, with pictures you can move

## Day 61: Dijkstra
Goal: Find the cheapest path when edges have different costs, and no cost is negative.
Time: 80 minutes
### Learn
- **The greedy idea** — BFS only counts edges. Dijkstra's algorithm adds up their costs, and always goes on from the node with the smallest total so far. This total is then final: every other way there has already cost at least as much, and it can only grow.
  Word: Dijkstra — the name of the inventor. Say "dike-stra"
  Word: settled — the smallest cost to this node is certain now
  ```
  A --4--> B --1--> D
  |        ^        ^
  1        2        5
  |        |        |
  +------> C -------+
  ```
  - From A, C costs 1 and B costs 4. So C is settled first: any other way there starts with B, and has already cost 4
  - Through C, B costs only 1 + 2 = 3. Lowering a cost like this is called relaxing an edge
  - It needs costs of 0 or more. With a negative road, a long way could become cheap again
  - A heap (day 41) gives you the nearest node. It holds pairs: `(cost, node)`
  Learn: [Dijkstra's Algorithm (W3Schools)](https://www.w3schools.com/dsa/dsa_algo_graphs_dijkstra.php) — read "Manual Run Through", and follow the pictures
  Done: you can settle the four nodes by hand, in this order: A 0, C 1, B 3, D 4.
- **Lazy deletion** — In the example, B enters the heap with cost 4, and later again with cost 3. `heapq` has no function to change an entry in the middle. So leave the old entry where it is, push the new one, and ignore the old one when it comes out. This is called lazy deletion.
  - The test for an old entry: `cost > dist[node]`. The dictionary `dist` already knows a smaller cost
  - Each edge can add at most one entry. So the heap holds at most about E entries, and the time is O(E log V)
  - If you forget the test, the answer is still right, but the code can be slow. Example: 1,000 ways lead into one city, each cheaper than the one before, and 1,000 roads lead out of it. With the test, the code looks at 3,000 edges. Without it, 1,002,000
  Learn: [Network Delay Time (AlgoMaster)](https://algomaster.io/learn/dsa/network-delay-time) — read "Approach 2: Dijkstra's Algorithm (Min-Heap)", down to the end of "Algorithm"
  Done: you can find the two old entries in the table below today's pattern: B with cost 4, and D with cost 6.
- **Other meanings of cost** — The cost of a path need not be a sum. In problem 1631 you walk over hills, and the cost is the largest single climb on the way. Only one thing changes in the code: `max(cost, weight)` instead of `cost + weight`.
  Word: weight — the cost of one edge
  - Example: a path with the climbs 3, 1 and 2 has the sum 6, but the largest climb is 3
  - Dijkstra works for a cost with two properties. First: a longer path is never cheaper. Second: if one way to a node is at least as good as another, this is still true after you add the same edge to both
  - The maximum has both. A sum with negative weights breaks the first. A limit such as "at most 2 stops" breaks the second, and that is tomorrow's topic
  Learn: [Path With Minimum Effort (AlgoMaster)](https://algomaster.io/learn/dsa/path-with-minimum-effort) — read "Approach 2: Modified Dijkstra's Algorithm (Optimal)", down to the end of "Algorithm". "Bottleneck" means the largest single step
  Done: you can say why the best way from the 1 to the 4 in `[[1, 5], [2, 4]]` has the cost 2, and not 4.
### Pattern
```python
import heapq
from collections import defaultdict

#   A --4--> B --1--> D
#   |        ^        ^
#   1        2        5
#   |        |        |
#   +------> C -------+
# edges = [("A", "B", 4), ("A", "C", 1), ("C", "B", 2), ("B", "D", 1), ("C", "D", 5)]
def dijkstra(edges, start):
    graph = defaultdict(list)                 # node -> list of (next node, weight)
    for a, b, weight in edges:
        graph[a].append((b, weight))          # directed: only from a to b

    dist = {start: 0}                         # the smallest cost found so far
    heap = [(0, start)]
    while heap:
        cost, node = heapq.heappop(heap)      # the cheapest entry
        if cost > dist[node]:
            continue                          # an old entry: skip it
        for nxt, weight in graph[node]:
            new_cost = cost + weight
            if nxt not in dist or new_cost < dist[nxt]:
                dist[nxt] = new_cost          # a cheaper way
                heapq.heappush(heap, (new_cost, nxt))
    return dist                               # nodes you cannot reach are missing
```
**The idea:** it is the BFS from day 54 with a heap instead of a queue. A BFS takes the oldest entry, and Dijkstra takes the cheapest one. There is a second difference: a node may get a new, smaller cost after it was added.

Follow the code from A. The heap is shown in sorted order:

| Taken out | What happens | `dist` after it | Heap after it |
|---|---|---|---|
| start | | A 0 | (0, A) |
| (0, A) | B and C are new | A 0, B 4, C 1 | (1, C), (4, B) |
| (1, C) | B: 1 + 2 = 3 is cheaper than 4. D is new: 1 + 5 = 6 | A 0, B 3, C 1, D 6 | (3, B), (4, B), (6, D) |
| (3, B) | D: 3 + 1 = 4 is cheaper than 6 | A 0, B 3, C 1, D 4 | (4, B), (4, D), (6, D) |
| (4, B) | old: B costs only 3. Skip it | no change | (4, D), (6, D) |
| (4, D) | no edge leaves D | no change | (6, D) |
| (6, D) | old: D costs only 4. Skip it | no change | empty |

The costs come out of the heap as 0, 1, 3, 4, 4, 6. They never go down. That is the greedy idea at work: when a node comes out for the first time, nothing cheaper can follow.

The pair must be `(cost, node)`, with the cost first, because the heap compares the first part (day 41).
### Solve
- 743 — The plain template. Build the graph, and start at node k. The answer is the largest distance in `dist`. But first compare the length of `dist` with n: is a node missing?
  Asks: a signal starts at node k. An entry `[u, v, w]` means that it needs the time w from u to v. When has every node got it? `[[1, 2, 4], [1, 3, 1], [3, 2, 2]]` with n = 3 and k = 1 gives 3. If a node never gets it, return -1.
- 1631 — The nodes are the cells of the grid, as on day 53. Cost = the largest climb on the path. A climb is the height difference between two neighbours, up or down, so use `abs`. You may stop when the last cell comes OUT of the heap, but not when it goes in. Why?
  Asks: walk from the top left corner to the bottom right corner, and keep the largest climb as small as possible. How large is it? `[[1, 5], [2, 4]]` gives 2, on the way 1, 2, 4.
### Prove
- Q: Give a small example where Dijkstra fails with a negative edge.
  A: A to B costs 2, A to C costs 5, and C to B costs -4. Many versions keep a set of settled nodes, and never look at them again. Such a version settles B first, with cost 2. But the way through C costs only 5 - 4 = 1. Today's pattern has no such set. It pushes B again and finds 1. But its time limit is gone, because a node can come back many times. And if you can walk in a circle with a negative sum, it never ends.
- Q: What does A* add to Dijkstra?
  A: A* (say "A star") is for a search with one goal. To the cost so far, it adds an estimate of the rest of the way, such as the distance in a straight line. The heap sorts by this sum, so the search prefers nodes in the direction of the goal. If the estimate is never larger than the real rest, the result is still the cheapest path. Take an empty grid, with the goal 10 steps to the right. Dijkstra takes about 200 cells out of the heap, and A* only 11.
### Read
- [Introduction to the A* Algorithm (Red Blob Games)](https://www.redblobgames.com/pathfinding/a-star/introduction.html) — read from "Movement costs" on. You can move the start and the goal, and watch BFS, Dijkstra and A* search
- [Network Delay Time, Leetcode 743 (NeetCode, video)](https://www.youtube.com/watch?v=EaphyqKU4PQ) — watch "Drawing Explanation" if the table above was too fast
- [Dijkstra on sparse graphs (cp-algorithms)](https://cp-algorithms.com/graph/dijkstra_sparse.html) — more about the heap and the running time, with code in C++

## Day 62: Shortest paths with extra limits
Goal: Find the cheapest path when there is also a limit, such as "at most k stops".
Time: 95 minutes
### Learn
- **The limit joins the state** — Problem 787: fly from one city to another as cheaply as possible, with at most k stops. Yesterday's Dijkstra is wrong here: it keeps only the cheapest way to each city, and this way may have too many flights.
  Word: stop — a city between the start and the goal. A trip with 2 flights has 1 stop
  ```
  0 --1--> 1
  |        |
  5        1
  |        v
  +------> 2 --1--> 3
  ```
  - Fly from 0 to 3 with at most 1 stop. The cheapest way to city 2 costs 2, through city 1. But then the flight to 3 is the third one, and you have 2 stops
  - The direct flight to 2 costs 5, but leaves you one more flight. So the answer is 5 + 1 = 6
  - So the state (day 60) is a pair: (city, flights used). Keep the best cost for each pair
  Learn: [Cheapest Flights Within K Stops (AlgoMaster)](https://algomaster.io/learn/dsa/cheapest-flights-within-k-stops) — read its first example, and then "Approach 3: Dijkstra with Flight Count in the State", down to the end of "Algorithm"
  Done: you can say why yesterday's code finds 3 for this picture, and why that trip is not allowed.
- **Bellman-Ford by rounds** — You can also do it without a heap. Go through the list of all flights, and let each one lower a cost if it can. That is one round. After round 1 you know the cheapest trips with at most 1 flight, after round 2 those with at most 2, and so on.
  Word: Bellman-Ford — the name of this method, after two of its inventors
  - k stops means k + 1 flights, so you need k + 1 rounds
  - Read the old costs, and write the new ones into a copy. Without the copy, one round can use several flights in a row
  - Negative weights are fine here, because no cost is ever final
  - The time is O(k × E). Without a limit on the stops, you need V - 1 rounds, so O(V × E). That is slower than Dijkstra
  Learn: [Bellman-Ford, Cheapest Flights within K Stops (NeetCode, video)](https://www.youtube.com/watch?v=5eIK3zUdYmE) — watch "Drawing Explanation", and stop before the coding part
  Done: you can fill in the table below today's pattern by hand, without looking.
- **0-1 BFS** — Sometimes each edge costs 0 or 1. Example: in a grid, a step to a free cell costs nothing, and breaking a wall costs 1. Then you need no heap. A deque is enough: what you reach with cost 0 goes to the front, and what you reach with cost 1 goes to the back.
  - Why it works: nodes with some cost d are in front, and those with cost d + 1 behind them. So the cheapest is always first
  - Use `appendleft` for 0, `append` for 1, and `popleft` to take one out. All are O(1), so the total is O(V + E)
  - Add a node again if its cost gets smaller, as in Dijkstra. Example: S to X costs 1, but S to Y and Y to X cost 0. Then X gets in with 1 first, and with 0 a moment later
  Learn: [Minimum Obstacle Removal to Reach Corner (AlgoMaster)](https://algomaster.io/learn/dsa/minimum-obstacle-removal-to-reach-corner) — read "Approach 2: 0-1 BFS (Optimal)", down to the end of "Example Walkthrough"
  Done: you take out a cell with cost 3. You can say where a free neighbour goes (front, cost 3), and where a wall goes (back, cost 4).
### Pattern
```python
#   0 --1--> 1
#   |        |        flights = [(0, 1, 1), (1, 2, 1), (2, 3, 1), (0, 2, 5)]
#   5        1        from 0 to 3 with at most k = 1 stop: cost 6
#   |        v
#   +------> 2 --1--> 3
def cheapest_with_stops(n, flights, start, goal, k):
    INF = float("inf")                        # no way known yet
    cost = [INF] * n
    cost[start] = 0
    for _ in range(k + 1):                    # k stops means k + 1 flights
        new = cost[:]                         # a copy: only one more flight per round
        for a, b, price in flights:
            if cost[a] + price < new[b]:      # read the old list
                new[b] = cost[a] + price      # write the new one
        cost = new
    return -1 if cost[goal] == INF else cost[goal]
```
**The idea:** each round makes all trips one flight longer, and keeps the cheaper cost for each city. So the number of rounds is the limit.

Follow the costs, city by city. "inf" is infinity: no way is known yet.

| | City 0 | City 1 | City 2 | City 3 |
|---|---|---|---|---|
| start | 0 | inf | inf | inf |
| after round 1 | 0 | 1 | 5 | inf |
| after round 2 | 0 | 1 | 2 | 6 |
| after round 3 | 0 | 1 | 2 | 3 |

With k = 1, the code stops after round 2 and returns 6. Look at city 3 in this round: it is calculated from the OLD cost of city 2, which is 5. City 2 becomes cheaper in the same round, but this cost needs 2 flights already. Only round 3 may use it, and that is the answer for k = 2.

**Without the copy** there is only one list, and round 1 goes wrong. The flight 0 to 1 sets city 1 to 1. The next flight in the list reads this new cost, and sets city 2 to 2. The next one sets city 3 to 3. That is a trip with three flights in a single round. So for k = 1 you would return 3 instead of 6.
### Solve
- 787 — Bellman-Ford from memory. Then solve it a second time, with BFS over (city, stops): each level of the BFS is one more flight, and you stop after k + 1 levels. Put the cost into the queue with the city. Add a city again only if the trip is cheaper than any trip to it so far.
  Asks: the cheapest trip from `src` to `dst` with at most k stops, or -1. Each flight is `[from, to, price]`. The picture above with k = 1 gives 6, and with k = 0 it gives -1.
- 778 — Dijkstra with `max`, as in problem 1631. Here the cost is the highest cell on the path, and the start counts too. After that, don't code, but say aloud how two other ways would work. One: binary search on the time (day 24), and a DFS that only enters cells up to that height. Two: open the cells from low to high, and join open neighbours with union-find (day 58).
  Asks: each cell of a square grid has a height. At time t, the water is t high everywhere, and you can swim through all cells that are not higher than t. When can you get from the top left to the bottom right? `[[0, 3], [1, 2]]` gives 2, on the way 0, 1, 2.
### Prove
- Q: How do you detect a negative cycle?
  A: A negative cycle is a circle whose weights add up to less than 0. Each time you walk around it, you get cheaper, so there is no cheapest path. To find one, run Bellman-Ford for V - 1 rounds. Without such a cycle, everything is final then: a cheapest path visits no node twice, so it has at most V - 1 edges. Now run one more round. If any cost still gets lower, you can reach a negative cycle from the start.
- Q: Why must you copy the cost array each round?
  A: One round must add only one flight to each trip. Without a copy, you change a cost, and a later flight in the same round already reads it. So one round can build a trip with two or three flights, and the limit on stops is broken. In the example above, you would get 3 instead of 6 for k = 1. If there is no limit on stops, you need no copy: then it does not matter that some costs are found early.
### Read
- [Bellman-Ford Algorithm (W3Schools)](https://www.w3schools.com/dsa/dsa_algo_graphs_bellmanford.php) — read "Manual Run Through" and "Negative Cycles in The Bellman-Ford Algorithm" to see it without a limit
- [0-1 BFS (cp-algorithms)](https://cp-algorithms.com/graph/01_bfs.html) — read "Algorithm" for the reason why two costs are enough. The code is in C++
- [Swim in Rising Water, Leetcode 778 (NeetCode, video)](https://www.youtube.com/watch?v=amvrKlMLuGY) — watch "Drawing Explanation" if you are stuck with problem 778

## Day 63: Minimum spanning trees
Goal: Connect all nodes at the lowest total cost, with two methods.
Time: 100 minutes
### Learn
- **Kruskal** — Four houses need the internet. Each edge is a cable you could lay, with its price. Connect all houses as cheaply as possible. Kruskal's method: sort the edges by price, and go through them from cheap to expensive. Take an edge if its two ends are not connected yet.
  Word: spanning tree — edges that connect all nodes without a cycle. With n nodes, it always has n - 1 edges
  Word: MST — minimum spanning tree: the spanning tree with the lowest total
  ```
  A --1-- B
  | \     |
  4   3   2
  |     \ |
  D --5-- C
  ```
  - Take A-B (1) and B-C (2). Skip A-C (3), because A and C are connected already. Take A-D (4). You have 3 edges, so stop. The total is 7
  - "Connected already?" is a question for union-find (day 58): do both ends have the same leader?
  - The sorting is the slowest part, so the time is O(E log E)
  Learn: [Kruskal's Algorithm (W3Schools)](https://www.w3schools.com/dsa/dsa_algo_mst_kruskal.php) — read "How it works" and "Manual Run Through"
  Done: you can write down in which order Kruskal looks at the edges above, and which one it skips.
- **Prim** — Kruskal starts everywhere at once. Prim grows one tree from one node. In each step, it adds the cheapest edge that leads from the tree to a node outside. In the picture, from A: A-B, then B-C, then A-D.
  Word: dense — a graph where nearly every pair of nodes has an edge. Sparse: most pairs have none
  - It looks like Dijkstra, but Dijkstra compares the whole way from the start, and Prim only the last edge
  - For each node outside, store the cheapest edge from the tree to it: `best[v]`. When a node joins the tree, only its own edges can lower these values
  - In problem 1584, every pair of points can be connected. 1,000 points have 499,500 edges, about n^2 / 2. So a heap takes O(n^2 log n). Going through a list of n nodes in each step takes only O(n^2)
  - For a sparse graph, the heap is better: O(E log V)
  Learn: [Prim's Algorithm (W3Schools)](https://www.w3schools.com/dsa/dsa_algo_mst_prim.php) — read "How it works" and "Manual Run Through". It keeps its data in lists, not in a heap
  Done: you can do Prim by hand, starting at D: 4, then 1, then 2.
- **The cut property** — Both methods take cheap edges and never regret it. Why? Split the nodes into two groups, in any way you like. The cheapest edge between the groups always belongs to an MST, so it is safe to take.
  Word: cut — a split of all nodes into two groups
  - Example: the groups A, B and C, D. Three edges go across: B-C (2), A-C (3) and A-D (4). The cheapest, B-C, is in the tree
  - Why: say a tree leaves the cheapest one out. Add it, and you get a cycle that crosses the cut twice. Take the other crossing edge of this cycle out. All nodes are still connected, and the total is not higher
  - Prim uses the cut between its tree and the rest. Kruskal: between one group and all others
  - An MST does not give you shortest paths. Draw a triangle that shows it, and compare it with the first question below
  Learn: [Kruskal's Algorithm (AlgoMaster)](https://algomaster.io/learn/dsa/kruskals-algorithm) — read "Proof of Correctness", with "The Cut Property" and why Kruskal satisfies it
  Done: you can choose another cut of the picture, such as D against the rest, and name its cheapest edge: A-D.
### Pattern
```python
# Prim without a heap, for points on a map
# The cost between two points: |x1 - x2| + |y1 - y2|
#
#   2
#   |                points = [(0, 0), (3, 0), (0, 4), (3, 2)]
#   |     3
#   |     |          The MST costs 3 + 2 + 4 = 9
#   0 --- 1
def min_cost_connect(points):
    n = len(points)
    best = [float("inf")] * n                 # the cheapest edge from the tree to each node
    best[0] = 0                               # start with node 0: it costs nothing
    in_tree = [False] * n
    total = 0
    for _ in range(n):
        outside = [v for v in range(n) if not in_tree[v]]
        node = min(outside, key=lambda v: best[v])      # the nearest node outside
        in_tree[node] = True
        total += best[node]
        x, y = points[node]
        for v in outside:                     # can the new node reach them more cheaply?
            distance = abs(x - points[v][0]) + abs(y - points[v][1])
            best[v] = min(best[v], distance)
    return total
```
**The idea:** in each round, the nearest node outside joins the tree. Then check whether this new node has a cheaper edge to the others. The signs around `x1 - x2` mean "without the minus": the distance from 3 to 5 is 2, and from 5 to 3 also. In Python, that is `abs`.

Follow `best` with the four points. Nodes in the tree have a dash, because their value is not used any more:

| Round | Joins the tree | Cost | `best` of 1 | `best` of 2 | `best` of 3 | total |
|---|---|---|---|---|---|---|
| start | | | inf | inf | inf | 0 |
| 1 | 0 | 0 | 3 | 4 | 5 | 0 |
| 2 | 1 | 3 | - | 4 | 2 | 3 |
| 3 | 3 | 2 | - | 4 | - | 5 |
| 4 | 2 | 4 | - | - | - | 9 |

Look at round 2. Node 3 is 5 away from node 0, but only 2 away from node 1. So its value drops from 5 to 2. Node 2 is 4 away from node 0, and 7 away from node 1. So its value stays 4.

There are n rounds, and each goes through the nodes a few times. So the time is O(n^2), and the space is O(n). The code never stores the edges: it calculates a distance when it needs it.
### Solve
- 1584 — Prim, then Kruskal. For Kruskal, build a list of all pairs as `(distance, i, j)`, sort it, and use your union-find from day 58. Compare the times for 1000 points with random coordinates. Prim should be clearly faster, because it never builds or sorts the 499,500 edges.
  Asks: you get points on a map. Connecting two of them costs `|x1 - x2| + |y1 - y2|`. What is the lowest cost to connect all of them? `[[0, 0], [3, 0], [0, 4], [3, 2]]` gives 9.
- 1489 — Hard. Force an edge in, or leave it out, and compare totals. Write one Kruskal function with two extras: an edge to leave out, and an edge to take first. Run it once without extras, to know the best total. Then test every edge. Is the total higher without it, or are some nodes cut off? If not: is the total the same when you take it first? Sorting changes the order, so store the number of each edge before you sort.
  Asks: which edges are in every MST (critical), and which are only in some (pseudo-critical)? With n = 3 and `[[0, 1, 1], [1, 2, 2], [0, 2, 2]]`, the answer is `[[0], [1, 2]]`. Edge 0 is always needed, and then you need one of the other two.
### Prove
- Q: Is a minimum spanning tree the same as a shortest path tree?
  A: No. Take a triangle: A-B costs 2, B-C costs 2, and A-C costs 3. The MST takes the two cheapest edges, A-B and B-C, with the total 4. In this tree, the way from A to C costs 4. But the shortest way is the direct edge, which costs 3. An MST makes the sum of all its edges small. Dijkstra makes each way from the start small.
- Q: Kruskal or Prim?
  A: For a sparse graph that comes as a list of edges, take Kruskal. It is short if you have union-find, and even faster if the edges are sorted already. For a dense graph, take Prim without a heap. It needs O(V^2), while Kruskal must sort about V^2 / 2 edges. Both give the same total. If some edges have equal costs, they may choose different edges.
### Read
- [Min Cost to Connect All Points (AlgoMaster)](https://algomaster.io/learn/dsa/min-cost-to-connect-all-points) — read "Approach 3: Optimized Prim's (No Heap)" if you want a second explanation of today's pattern
- [Prim's Algorithm, Leetcode 1584 (NeetCode, video)](https://www.youtube.com/watch?v=f7JOBJIC-NA) — watch "Drawing Explanation" to see the version with a heap
- [Kruskal with Disjoint Set Union (cp-algorithms)](https://cp-algorithms.com/graph/mst_kruskal_with_dsu.html) — Kruskal step by step, with code in C++

## Day 64: All-pairs paths
Goal: Know when to calculate the distances between all pairs of nodes, and how.
Time: 95 minutes
### Learn
- **Floyd-Warshall** — For every pair (i, j), ask again and again: is the way through a middle node k shorter?
  Word: all pairs — the distance from every node to every other node, as a table
  - The update: compare `d[i][j]` with `d[i][k] + d[k][j]`, and keep the smaller one
  - Round k allows the nodes 0 to k as middle nodes
  - Why the loop over k must be the outer one
  - The time is `O(n^3)`. In plain Python, n = 200 takes about a second
  Learn: [Floyd-Warshall Algorithm (AlgoMaster)](https://algomaster.io/learn/dsa/floyd-warshall-algorithm) — read from "2. The Key Idea: Intermediate Nodes" to "5. Why the Loop Over k Comes First"
  Done: you can do round k = 0 of its example by hand. Two distances change.
- **Choosing a method** — You now know four ways to shortest paths. Look at the weights first, then at the number of start nodes.
  - Equal weights: BFS. Weights of 0 or more: Dijkstra. Negative weights: Bellman-Ford
  - All pairs in a small, dense graph: Floyd-Warshall
  - All pairs in a sparse graph: Dijkstra from each node
  Learn: [Introduction to Shortest Path (AlgoMaster)](https://algomaster.io/learn/dsa/shortest-path-introduction) — read "Algorithm Overview" and "When to Use Each Algorithm", with its picture
  Done: with a closed page, you can name the method for each of these five cases.
- **Ratios are edges** — Treat a / b = 2 as an edge from a to b, and multiply along the path.
  Word: ratio — the result of a division
  - Example: a / b = 2 and b / c = 3, so a / c = 6
  - Each division gives two edges: one with 2, and one back with 1/2
  - Why every path from a to c gives the same product
  - Currencies and units work the same way, such as metres to feet
  Learn: [Evaluate Division (AlgoMaster)](https://algomaster.io/learn/dsa/evaluate-division) — read "Approach 1: BFS (Graph Traversal)", down to the end of "Algorithm"
  Done: you can draw the four edges of the example, and find c / a = 1/6 with them.
### Pattern
```python
#   0 --2-- 1
#   |       |        edges = [(0, 1, 2), (1, 3, 1), (2, 3, 2), (0, 2, 9)]
#   9       1
#   |       |        from 0 to 2: not 9, but 2 + 1 + 2 = 5
#   2 --2-- 3
def all_distances(n, edges):
    INF = float("inf")
    d = [[INF] * n for _ in range(n)]
    for i in range(n):
        d[i][i] = 0
    for a, b, weight in edges:
        d[a][b] = min(d[a][b], weight)
        d[b][a] = min(d[b][a], weight)        # leave this line out if directed
    for k in range(n):                        # the middle node: the OUTER loop
        for i in range(n):
            for j in range(n):
                if d[i][k] + d[k][j] < d[i][j]:
                    d[i][j] = d[i][k] + d[k][j]
    return d
```
**The idea:** round 1 finds the way from 0 to 3 through node 1, with cost 3. Round 3 uses this result, and finds 3 + 2 = 5 from 0 to 2. Long ways are built from short ways that are ready.

**With k as the inner loop**, the code looks at the pair (0, 2) before it knows the way from 0 to 3. So it keeps 9, which is wrong. Try it.
### Solve
- 1334 — Take the table from today's pattern, and count in each row. Then solve it again with Dijkstra from each city. Careful with ties.
  Asks: which city has the fewest other cities within a given distance? If several do, return the largest number. The graph above with the limit 3 gives 2.
- 399 — Build the graph with both directions, and search from one letter to the other. What if a letter is in no equation? Also think of `x / x` then.
  Asks: from some divisions, calculate others: a / b = 2 and b / c = 3 give a / c = 6.0. Unknown: -1.0.
### Prove
- Q: Why must k be the outer loop in Floyd-Warshall?
  A: After round k, `d[i][j]` is the best path that uses only the nodes 0 to k in the middle. The next round builds on these finished results. With k inside, some pairs are calculated only once, from values that are not finished yet.
- Q: How can you find currency arbitrage with shortest paths?
  A: Arbitrage means: exchange money in a circle, and end with more. Each exchange is an edge with the weight -log(rate), because adding logarithms is like multiplying rates. A circle whose product is above 1 is then a negative cycle, which Bellman-Ford finds (day 62).
### Read
- [Floyd-Warshall (cp-algorithms)](https://cp-algorithms.com/graph/all-pair-shortest-path-floyd-warshall.html) — read "Retrieving the sequence of vertices in the shortest path": how to get the path, not only its cost
- [Problem 1334, explained (NeetCode)](https://neetcode.io/solutions/find-the-city-with-the-smallest-number-of-neighbors-at-a-threshold-distance) — after your own try: read "Common Pitfalls"

## Day 65: Bipartite graphs, bridges and Euler paths
Goal: Answer three special graph questions that senior interviewers like.
Time: 95 minutes
### Learn
- **Two-colouring** — Can you split the nodes into two teams, so that every edge goes from one team to the other?
  Word: bipartite — this split is possible, as with workers on one side and jobs on the other
  - Colour a node 0, its neighbours 1, their neighbours 0, and so on
  - Two neighbours with the same colour: the split is impossible
  - It fails exactly when the graph has a cycle with an odd number of edges
  - Start a new search in every component, not only at node 0
  Learn: [Bipartite Graph Detection (AlgoMaster)](https://algomaster.io/learn/dsa/bipartite-graph-detection) — read "What Is a Bipartite Graph?" and "The Core Idea"
  Done: you can colour a cycle of 4 nodes, and show where a cycle of 5 nodes fails.
- **Bridges (Tarjan)** — A bridge is an edge whose loss cuts a component into two. One DFS finds them all.
  Word: Tarjan — the inventor of this method
  - `time[v]` counts when the DFS reached v: 0, 1, 2 and so on
  - `low[v]` is the earliest time that v, or anything below it, can reach another way
  - The edge u-v is a bridge if `low[v] > time[u]`: no other way back up
  Learn: [Critical Connections in a Network (AlgoMaster)](https://algomaster.io/learn/dsa/critical-connections-in-a-network) — read "Approach 2: Tarjan's Bridge-Finding Algorithm (Optimal)", down to the end of "Example Walkthrough". It calls the time `disc`
  Done: you can write `time` and `low` next to each node of today's picture, without looking at the table.
- **Euler path** — Draw a figure without lifting your pen, and draw each line exactly once. That is an Euler path.
  Word: degree — the number of edges at a node
  - It needs connected edges, and 0 or 2 nodes with an odd degree
  - Hierholzer's method: walk until stuck, add nodes on the way back, reverse the list
  - Every NODE once is a Hamiltonian path. For that, nobody knows a fast method
  Learn: [Euler and Hamiltonian Paths (AlgoMaster)](https://algomaster.io/learn/dsa/euler-and-hamiltonian-paths) — read parts 1 and 2, and then "5. Hierholzer's Algorithm" and "6. Walking Through Hierholzer's Algorithm"
  Done: you can draw a square with one diagonal in one line, and say why you must start at an end of the diagonal.
### Pattern
```python
#   0 --- 1 --- 3        graph = [[1, 2], [0, 2, 3], [0, 1], [1, 4], [3]]
#    \   /      |
#      2        4        bridges: 1-3 and 3-4
def find_bridges(n, graph):
    time = [-1] * n                           # -1: not visited yet
    low = [0] * n
    clock = 0
    bridges = []

    def dfs(u, parent):
        nonlocal clock
        time[u] = low[u] = clock
        clock += 1
        for v in graph[u]:
            if v == parent:                   # the edge we came from
                continue
            if time[v] == -1:
                dfs(v, u)
                low[u] = min(low[u], low[v])  # what v can reach, u can reach too
                if low[v] > time[u]:
                    bridges.append((u, v))
            else:
                low[u] = min(low[u], time[v])    # an edge back up: a cycle

    for i in range(n):                        # every component
        if time[i] == -1:
            dfs(i, -1)
    return bridges
```
**The idea:** an edge in a cycle is never a bridge, because the rest of the cycle is another way. Node 2 has an edge back to 0, so 0, 1 and 2 all get `low` 0.

| Node | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| `time` | 0 | 1 | 2 | 3 | 4 |
| `low` | 0 | 0 | 0 | 3 | 4 |

For the edge 1-3, `low[3]` is 3 and `time[1]` is 1. Since 3 > 1, it is a bridge. The code assumes that no edge appears twice.
### Solve
- 785 — One list of colours, with -1 for "no colour yet". BFS from every node that still has -1.
  Asks: `graph[i]` lists the neighbours of i. Is the graph bipartite? The square `[[1, 3], [0, 2], [1, 3], [0, 2]]` gives True, and a triangle gives False.
- 1192 — Hard. Build the lists of neighbours, then use today's pattern. A long chain of servers needs a higher recursion limit (day 31).
  Asks: servers are joined by cables. Return every cable whose loss cuts some servers off from others. Today's picture gives 1-3 and 3-4.
### Prove
- Q: Where do bridges matter in real systems?
  A: A bridge is a single point of failure: if this one network link breaks, the system falls into two parts. So finding the bridges shows you where a spare link helps most. A cable that closes a cycle protects every link in it.
- Q: Why does a graph with an odd cycle fail two-colouring?
  A: The colours must alternate along the cycle. After an odd number of steps you are back at the start, and it would need the other colour. Without odd cycles it always works: colour each node by its distance from the start, even or odd.
### Read
- [Finding bridges (cp-algorithms)](https://cp-algorithms.com/graph/bridge-searching.html) — read "Algorithm" for a second explanation of `low`
- [Reconstruct Itinerary (AlgoMaster)](https://algomaster.io/learn/dsa/reconstruct-itinerary) — an interview problem with an Euler path: read "Approach 2: Hierholzer's Algorithm (Optimal)"

## Day 66: Review and mock interview 4
Goal: Choose the graph algorithm in one minute, and give good reasons for it.
Time: 100 minutes
### Learn
- **Graph decision list** — Write one page from memory: which question leads to which algorithm? You will use this page before every interview.
  - Ask first: are the edges directed? Do they have weights? One start or many?
  - Fewest steps: BFS. Cheapest path: Dijkstra. Negative weights: Bellman-Ford
  - Order of tasks: Kahn. Groups that grow: union-find. Cheapest network: Kruskal or Prim
  - An extra limit, such as "at most k stops", goes into the state
  Learn: [Graph Problems Guide (TechInterview)](https://www.techinterview.org/post/3233474361/coding-interview-graph-problems-comprehensive-guide-adjacency-list-bfs-dfs-dijkstra-topological-sort-union-find-mst/) — first write your own list, then compare it with "Graph Problem Decision Framework"
  Done: your page is complete, and you marked every line that you had forgotten.
- **Model first, code later** — Most graph interviews are decided before the code: what is a node, and what is an edge?
  Word: model — your translation of the story into nodes, edges and costs
  - Say: "A node is ..., an edge exists when ..., the cost is ..."
  - Practise it aloud with 994, 207, 721, 127 and 787, one minute for each
  - Write no code before the interviewer agrees with your model
  Learn: [Graph Problems Guide (TechInterview)](https://www.techinterview.org/post/3233474361/coding-interview-graph-problems-comprehensive-guide-adjacency-list-bfs-dfs-dijkstra-topological-sort-union-find-mst/) — read "Hidden Graph Problems", after your five sentences
  Done: you have five such sentences, and each one names a node, an edge and a cost.
### Solve
- redo 210 — 12 minutes, Kahn from memory. Empty file, no notes. If the time is up, write one line in your error log, and repeat it in a week.
  Asks: find an order for all courses, or `[]`. `[a, b]` means b before a. 3 courses with `[[1, 0], [2, 1]]` give `[0, 1, 2]`.
- redo 743 — 12 minutes, Dijkstra from memory. Say aloud why you skip old entries in the heap. Same rules as for 210.
  Asks: a signal starts at node k. When has every node got it, or -1? n = 3, k = 2 and `[[2, 1, 1], [2, 3, 4], [1, 3, 1]]` give 2.
- 815 — Unseen and hard, 35 minutes, aloud, with a recording. Say your model first. Are the nodes stops or buses? Compare the costs of both, then code.
  Asks: each bus repeats its list of stops. How few buses take you from one stop to another, or -1? `[[1, 5, 7], [7, 3], [3, 9]]` from 1 to 9 gives 3.
### Prove
- Q: How do you present a graph solution to an interviewer?
  A: Name the nodes, the edges and the weights. Then say what kind of question it is: reachability, order, shortest path or groups. Choose the algorithm and give a reason. At the end, give the cost in V and E, and put in the real numbers of the problem.
- Q: DFS works but hits the recursion limit. What now?
  A: Use your own stack in a loop, or switch to BFS. Python stops at about 1,000 calls inside each other by default. A grid with 300 rows and 300 columns has 90,000 cells, so one large island can go far beyond this limit.
### Read
- [Bus Routes, explained (NeetCode)](https://neetcode.io/solutions/bus-routes) — only after your own try: read both "Intuition" parts and "Common Pitfalls"
- [Network Delay Time, explained (NeetCode)](https://neetcode.io/solutions/network-delay-time) — if 743 went wrong: read "5. Dijkstra's Algorithm" and "Common Pitfalls"
- [Graph cheatsheet (Tech Interview Handbook)](https://www.techinterviewhandbook.org/algorithms/graph/) — read "Corner cases" as a last check before an interview

