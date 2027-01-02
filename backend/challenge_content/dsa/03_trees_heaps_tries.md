# Phase: Recursion, Trees, Heaps and Tries
Outcome: You trust recursion, and can say in one sentence what every tree function returns.

## Day 31: Recursion and divide and conquer
Goal: Write recursion by stating what the function promises, not by tracing every call.
Time: 115 minutes
### Learn
- **The contract** — A function can call itself with a smaller input. First write one sentence, the contract: "`total(a)` returns the sum of `a`". Then trust it for shorter lists: the sum of `[5, 2, 4]` is 5 plus `total([2, 4])`.
  Word: recursion — a function that solves a problem by calling itself with a smaller one
  Word: base case — the smallest input, where you know the answer without another call. Here: `total([])` is 0
  - In code: first `if not a: return 0`, and then `return a[0] + total(a[1:])`
  - Each call waits until the call below it has its answer:
  ```
  total([5, 2, 4])          5 + 6 = 11
    total([2, 4])           2 + 4 = 6
      total([4])            4 + 0 = 4
        total([])           0, the base case
  ```
  - Follow the calls by hand once. After that, only check the base case, the smaller input, and how you combine the answers. People who follow every call get stuck
  Learn: [Recursion in Python, for Beginners (freeCodeCamp)](https://www.freecodecamp.org/news/recursion-in-python-intro-for-beginners/) — read from "What Is Recursion?" to the end of "Recursion vs Iteration"
  Done: you can write `total(a)`, and also 206 with recursion, as day 26 promised: trust `reverse(head.next)`, and then attach `head` at its end.
- **Recursion tree cost** — To find the cost of a recursion, draw each call above the calls it makes. Add up the work per level, then add the levels. Example: merge sort cuts a list in half, sorts both halves with itself, and merges them.
  Word: divide and conquer — cut a problem into smaller ones, solve each of them, and combine the answers
  - With 8 items there are 3 levels of merging, and each handles all 8 items:
  ```
  size 8                       8 steps
  size 4        size 4         8 steps
  2      2      2      2       8 steps
  ```
  - n steps on each of log n levels: O(n log n)
  - `fib(n)` returns `fib(n - 1) + fib(n - 2)`. So the calls nearly double on each level: 21,891 calls for `fib(20)`, and 242,785 for `fib(25)`. That is about 1.6^n
  - Waiting calls need memory. So the longest chain of them is part of the space cost
  Learn: [Time complexity (Hello Algorithms)](https://www.hello-algo.com/en/chapter_computational_complexity/time_complexity/) — the pictures under "4. Exponential time" and "6. Linearithmic time". The second one also counts the level of single items
  Done: you can draw the tree for 16 items: 4 levels, with 16 steps each.
- **Merge as a tool** — The merge step can also count. Merge the sorted halves `[2, 4]` and `[1, 3]`. The 1 goes first, so it is smaller than everything that still waits on the left: 2 and 4. That is two pairs, found in one step.
  Word: inversion — a pair of numbers in the wrong order: the larger one comes first. `[2, 4, 1, 3]` has three: 2 and 1, 4 and 1, 4 and 3
  - Each time an item from the right half goes first, add the number of items that still wait in the left half. Here: 2 for the number 1, and 1 for the number 3
  - Add the inversions inside each half. The same function returns them, together with the sorted list
  - Comparing all pairs takes O(n^2). This way takes O(n log n). You need it again on day 90, in problem 493
  Learn: [Count Inversions of an Array (GeeksforGeeks)](https://www.geeksforgeeks.org/dsa/inversion-count-in-array-using-merge-sort/) — read the text and pictures under "Merge Step of Merge Sort", and then the Python code
  Done: you can find the 5 inversions of `[5, 2, 4, 1]` by merging by hand.
### Pattern
```python
def merge_sort(a):
    if len(a) <= 1:                           # base case: already sorted
        return a
    mid = len(a) // 2
    left, right = merge_sort(a[:mid]), merge_sort(a[mid:])
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):   # merge, as on day 3
        if left[i] <= right[j]:               # <= keeps equal items in order (stable)
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
    return out + left[i:] + right[j:]         # one of these two is empty
```
**The idea:** the contract is "`merge_sort(a)` returns the items of `a` in sorted order". Trust it for the two halves. Then your only real work is to merge two sorted lists.

With `[5, 2, 4, 1]`, these calls happen, in this order:

| Call | What it does | Returns |
|---|---|---|
| `merge_sort([5, 2, 4, 1])` | calls itself with `[5, 2]`, and waits | nothing yet |
| `merge_sort([5, 2])` | gets `[5]` and `[2]` back at once, and merges them | `[2, 5]` |
| `merge_sort([4, 1])` | gets `[4]` and `[1]` back at once, and merges them | `[1, 4]` |
| the first call goes on | merges `[2, 5]` and `[1, 4]` | `[1, 2, 4, 5]` |

The last merge, step by step: 1 is smaller than 2, so 1 goes first. Then 2 is smaller than 4, and then 4 is smaller than 5. Now the right half is empty, so the rest of the left half, `[5]`, is added at the end.

An empty list and a list with one item are base cases. Without them, the function would call itself forever, and Python would stop with a `RecursionError`.
### Solve
- 50 — Halve the exponent: 2^10 is 2^5 times 2^5. What is missing when the exponent is odd, as in 2^5? For a negative n, calculate 1 / x^(-n). Call the function once and keep the result in a variable. Why not call it twice? Count the calls for n = 1000.
  Asks: calculate x to the power n without `**`. For x = 2 and n = 10 the answer is 1024. For n = -2 it is 0.25.
- redo 146 — The LRU cache from day 29: an empty file, 20 minutes, and no notes. If you get stuck, write the reason in your error log.
  Asks: build a cache with a fixed capacity, where `get` and `put` take O(1). If there are too many keys, evict the least recently used one. With capacity 2, put 1, put 2, get 1, put 3: now key 2 is gone.
- 224 — Hard. First keep the promise of day 18, and solve 394 again with recursion: at `[` the function calls itself, and at `]` it returns. Then do the same here with `(` and `)`. All calls must share one index `i`. So keep it in the outer function, and write `nonlocal i` in the inner one. That line says: change the `i` from outside, and don't make a new one. Test `"-(2+3)"` and `"1-(-2)"`.
  Asks: calculate a text with numbers, +, -, spaces and round brackets, without `eval`. `"7-(2+(3-1))"` gives 3.
### Prove
- Q: What is a stable sort, and why does it matter?
  A: In a stable sort, equal items keep the order they had before. So you can sort by several rules, one after the other. For example, sort students by name first, and then by grade. Students with the same grade are still in the order of their names. Python's sort is stable. A typical quicksort, the method you meet tomorrow, is not.
- Q: What is Python's recursion limit and how do you deal with it?
  A: By default, Python stops at about 1000 calls inside each other and raises a `RecursionError`. A long linked list can need more than that, and so can a tree that is one long chain. The safe way is to rewrite the recursion as a loop with a stack of your own. You can also raise the limit with `sys.setrecursionlimit`, but a very deep recursion can still crash the program. One trap: `@lru_cache` makes a function remember its results, but it has a limit of its own. In a test with Python 3.13 on Windows, such a function still stopped near 1000 calls after the limit was raised. Storing the results in your own dictionary worked there.
### Read
- [The Recursive Leap of Faith, Explained (Al Sweigart)](https://inventwithpython.com/blog/leap-of-faith.html) — five guidelines for trusting the smaller call
- [Pow(x, n), Leetcode 50 (NeetCode, video)](https://www.youtube.com/watch?v=g9YQyYi4IQQ) — watch it after your own attempt at problem 50
- [Algorithms by Jeff Erickson: Recursion (free chapter)](https://jeffe.cs.illinois.edu/teaching/algorithms/book/01-recursion.pdf) — harder: a university chapter in which a Recursion Fairy solves the smaller problems for you

## Day 32: Sorting and quickselect
Goal: Find the k-th element in O(n) on average and sort with custom rules.
Time: 110 minutes
### Learn
- **Quickselect** — You want only the third largest number. Pick any number, and split the others into larger and smaller ones. If 4 are larger, the answer is one of them. Forget the rest, and repeat.
  Word: pivot — the number you compare all the others with
  Word: quicksort — the sorting method behind this: split around a pivot, then sort both sides in the same way
  - Quickselect continues on one side only. If each round halves the rest, the work is n + n/2 + n/4 and so on, which stays below 2n
  - A random pivot rarely hits the middle. Still, the average is O(n): about 2n to 3.4n steps, depending on k
  - Trap 1: always taking the first number as pivot. In a sorted list, a round can then remove only one. That is O(n^2): 500,500 steps for 1,000 numbers
  - Trap 2: many equal numbers. Use three groups, as on day 9
  Learn: [Kth Largest Element in an Array, explained (NeetCode)](https://neetcode.io/solutions/kth-largest-element-in-an-array) — read "Intuition" and "Algorithm" under "3. Quick Select". It makes two groups inside the list, without new lists
  Done: you can find the third largest of `[4, 9, 2, 7, 5, 9, 1]` by hand, with any pivots.
- **Custom order** — Python can sort by your own rule. With `key=`, you give a function that turns each item into the value to compare. So `sorted(words, key=len)` puts short words first.
  Word: comparison function — it gets two items, and says which goes first. A negative result means the first one, a positive result the second one
  - Several rules: return a tuple. Use a minus sign for "largest first". With `key=lambda w: (-len(w), w)`, long words come first, and words of the same length are in alphabetical order
  - A minus sign works only for numbers. For text, use `reverse=True`, or sort twice: first by the less important rule
  - Sometimes the order depends on pairs. To build the largest number from 3 and 30, compare "330" with "303": so 3 goes first. Write a comparison function, and pass it as `key=functools.cmp_to_key(compare)`
  Learn: [Sorting Techniques (Python docs)](https://docs.python.org/3/howto/sorting.html) — read "Key Functions", "Ascending and Descending", "Sort Stability and Complex Sorts" and "Comparison Functions"
  Done: you can sort `["fig", "kiwi", "apple", "plum"]` into apple, kiwi, plum, fig with one `key`.
- **Below n log n** — A sort that compares items cannot beat n log n in general. Each comparison has only two results, so at best it halves the possible orders. But small whole numbers can be counted instead of compared.
  Word: n! — "n factorial": 1 × 2 × 3 and so on up to n. That is how many orders n items can have. 3! is 6
  Word: counting sort — count how often each value appears, and then write the values out in order
  - Ten items have 3,628,800 orders. Halving that down to 1 takes at least 22 comparisons. In general, about n log n
  - Example: in `[2, 0, 2, 1]`, 0 appears once, 1 once and 2 twice. So the result is `[0, 1, 2, 2]`
  - The cost is O(n + range), where the range is the number of possible values. Great for ages, bad for ten numbers up to a billion
  Learn: [Counting Sort (Interview Cake)](https://www.interviewcake.com/concept/python/counting-sort) — read "Counting How Many Times Each Item Occurs", "Building the Sorted Output" and "When to Use Counting Sort"
  Done: you can say why counting sort does not break the n log n limit.
### Pattern
```python
import random

def kth_largest(nums, k):                     # k = 1 means the largest
    pivot = random.choice(nums)
    big   = [x for x in nums if x > pivot]
    equal = [x for x in nums if x == pivot]
    if k <= len(big):                         # the answer is among the larger ones
        return kth_largest(big, k)
    if k <= len(big) + len(equal):            # the answer is the pivot itself
        return pivot
    small = [x for x in nums if x < pivot]    # skip all larger and equal ones
    return kth_largest(small, k - len(big) - len(equal))
```
**The idea:** the contract is "`kth_largest(nums, k)` returns the k-th largest number of `nums`". The size of each group tells you in which group the answer is. So you throw the other groups away.

With `nums = [4, 9, 2, 7, 5, 9, 1]` and k = 3, and with the pivots 5, 9 and 7 chosen by chance:

| Call | pivot | big | equal | What now? |
|---|---|---|---|---|
| `[4, 9, 2, 7, 5, 9, 1]`, k = 3 | 5 | `[9, 7, 9]` | `[5]` | 3 numbers are larger, so the third largest is in `big` |
| `[9, 7, 9]`, k = 3 | 9 | `[]` | `[9, 9]` | The two 9s are the largest and the second largest. Look in `small`, with k = 3 - 0 - 2 = 1 |
| `[7]`, k = 1 | 7 | `[]` | `[7]` | k is not more than 0 + 1, so the answer is the pivot: 7 |

Check it: in sorted order, the numbers are 9, 9, 7, 5, 4, 2, 1. The third one is 7. Other pivots give other steps, but always the same answer.

When you go to `small`, k must become smaller, because you have skipped the larger and equal numbers. Forgetting this is the most common mistake here. This version is easy to read, but it makes new lists, so it needs O(n) extra space. An interviewer may ask for the version that swaps inside the list.
### Solve
- 215 — Solve it in two ways now: sort the list, and write quickselect, as day 30 promised. On day 41, add the way with a heap of size k, and compare all three.
  Asks: return the k-th largest number. Equal numbers count separately. `[5, 2, 7, 7, 1]` with k = 2 gives 7, and with k = 3 it gives 5.
- 148 — Use merge sort. Cut the list with the split of day 27, sort both halves with the function itself, and merge them as in problem 21. Which lists are the base case? Why does a linked list need no extra list for the merge?
  Asks: sort a linked list in O(n log n). `[4, 1, 3]` gives `[1, 3, 4]`.
- 179 — Turn the numbers into strings, and compare `a + b` with `b + a`. Test `[0, 0]`: the answer must be "0", not "00".
  Asks: put the numbers in the order that makes the largest possible number, and return it as a string. `[5, 30, 3]` gives "5330".
### Prove
- Q: Quicksort or merge sort: how do you choose?
  A: Quicksort works inside the list, so it needs little extra memory, and it is fast in practice. But its worst case is O(n^2), and it is not stable. Merge sort always takes O(n log n) and is stable, but for an array it needs O(n) extra space. It suits linked lists, where merging only changes pointers. It also suits data on disk that does not fit into memory, because it reads the data from front to back.
- Q: What does Python's built-in sort use?
  A: It uses a kind of merge sort with the name Timsort. It first looks for runs, which are parts that are already sorted, and then merges them. Since Python 3.11, it chooses which runs to merge first by a method called Powersort. The sort is stable and takes O(n log n) in the worst case. If the data is already sorted or nearly sorted, it takes only about O(n).
### Read
- [Python Sorting HOW TO](https://docs.python.org/3/howto/sorting.html) — after today's problems, read the rest of the page, such as "Partial Sorts"
- [VisuAlgo: Sorting](https://visualgo.net/en/sorting) — choose MER for merge sort, QUI for quicksort or COU for counting sort, and watch the bars

## Day 33: Binary trees and depth-first search
Goal: Solve tree problems by deciding what each node asks from its children.
Time: 95 minutes
### Learn
- **Three visiting orders** — A binary tree is a linked list that can fork: each node has up to two next nodes, its children `left` and `right`. To visit all nodes, go through the left part first, and then the right part. This is called depth-first search, or DFS.
  Word: root — the node at the top. It is the only one you get, like the head of a list
  Word: leaf — a node without children
  Word: subtree — a node together with everything below it
  ```
        1          1 is the root
       / \         2 and 3 are its children
      2   3        3, 4 and 5 are leaves
     / \
    4   5
  ```
  - Preorder handles a node before its children: 1, 2, 4, 5, 3. Use it to copy a tree
  - Inorder handles it between them: 4, 2, 5, 1, 3. On day 36, this gives sorted numbers
  - Postorder handles it after them: 4, 5, 2, 3, 1. Use it when a node needs the answers of its children first
  Learn: [Binary tree traversal (labuladong)](https://labuladong.online/en/algo/data-structure-basic/binary-tree-traverse-basic/) — read "Recursive Traversal (DFS)" and "Understanding Preorder, Inorder, and Postorder Traversal"
  Done: you can draw a tree with 6 nodes and write down all three orders.
- **Base case is None** — For trees, the base case is an empty place, not a leaf. Start with `if not node`, and decide what an empty tree returns. Then a leaf needs no code of its own: it is a node with two empty children.
  - What an empty tree returns depends on the question. For the depth, it is 0. For "are these two trees the same?", two empty trees give True
  - If you stop only at leaves, a node with one child breaks the code. It also calls the function for the missing child, and `None` has no `left`. Python then raises an `AttributeError`
  - For every tree problem, ask: "what do I need from my left subtree and from my right subtree?" The answer is what your function must return. For the sum of all values, each side returns its own sum
  Learn: [Return Values (Hello Interview)](https://www.hellointerview.com/learn/code/depth-first-search/return-values) — read from "Recursion" to the end of "Common Mistakes". Its code also checks for leaves, which you can leave out
  Done: you can write the sum of a tree in three lines, and say what it returns for an empty tree.
- **Cost** — DFS visits each node once, so it takes O(n) time. The extra space is the longest chain of calls that wait at the same moment. That chain goes from the root down, so it is as long as the tree is high.
  Word: height — the number of nodes on the longest way from the root down to a leaf. Some pages count the steps between them instead, which is one less
  Word: balanced — the two sides of every node have nearly the same height
  Word: skewed — most nodes have only one child, so the tree looks like a long chain
  - Balanced: 20 levels have room for 1,048,575 nodes. So the height is about log n, and the space is O(log n)
  - Skewed: the height is n. So the space is O(n), and a chain of 1,000 nodes already reaches Python's recursion limit
  - In an interview, say O(h), where h is the height. Then explain both cases
  Learn: [Fundamentals (Hello Interview)](https://www.hellointerview.com/learn/code/depth-first-search/fundamentals) — read "Binary Tree Properties" and "Time and Space Complexity"
  Done: you can draw a balanced tree and a skewed tree with 7 nodes each, and give both heights.
### Pattern
```python
class TreeNode:                       # LeetCode gives you this class
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

#       1
#      / \
#     2   3
#    / \
#   4   5
tree = TreeNode(1, TreeNode(2, TreeNode(4), TreeNode(5)), TreeNode(3))

def max_depth(node):                  # returns the height of this subtree
    if not node:
        return 0                      # an empty place has height 0
    return 1 + max(max_depth(node.left), max_depth(node.right))
```
**The idea:** the height of a tree is 1 for the node itself, plus the height of its higher side. Both sides are smaller trees, so the same function can answer for them. That is the contract from day 31.

Python goes down to the left first. A node can only return when both of its children have returned. So with `max_depth(tree)`, the nodes finish in this order:

| Node | Left side gives | Right side gives | Returns |
|---|---|---|---|
| 4 | 0 | 0 | 1 |
| 5 | 0 | 0 | 1 |
| 2 | 1 | 1 | 1 + 1 = 2 |
| 3 | 0 | 0 | 1 |
| 1 | 2 | 1 | 1 + 2 = 3 |

The order 4, 5, 2, 3, 1 is the postorder, because each node needs the answers of its children. The result is 3, and the longest way is 1, 2, 4 or 1, 2, 5.

There are 11 calls: one for each of the 5 nodes, and one for each of the 6 empty places. That is still O(n).

LeetCode writes this tree as `[1, 2, 3, 4, 5]`: level by level, from left to right. A missing child is `null`. So `[1, null, 2]` is a root 1 with only a right child.
### Solve
- 104 — First with today's recursion, from memory. Then with a loop and your own stack. Each item on the stack is a pair: a node and its depth. Where do you keep the best depth so far?
  Asks: how many nodes are on the longest way from the root down to a leaf? `[1, 2, 3, 4, 5]` gives 3.
- 226 — Swap `node.left` and `node.right`, and then do the same in both subtrees. What do you return, and what happens for an empty tree?
  Asks: mirror a tree, so that left and right are exchanged at every node. `[1, 2, 3, 4, 5]` gives `[1, 3, 2, null, null, 5, 4]`.
- 100 — Walk through both trees at the same time, with a function that gets two nodes. Write down all cases with `None` first: both are `None`, or only one of them is. After that, compare the values.
  Asks: do two trees have the same shape and the same values? `[1, 2]` and `[1, null, 2]` give False, because the 2 is on different sides.
### Prove
- Q: DFS or BFS on a tree: what is the memory difference?
  A: DFS goes deep, and it keeps the nodes on the way from the root to the current node. So it needs O(height). BFS, breadth-first search, goes level by level. You learn it on day 35. It keeps one whole level in memory, and the last level of a full tree has about half of all nodes. So for a wide, balanced tree DFS needs less memory, and for a deep, thin tree BFS needs less.
- Q: Which traversal deletes a tree safely in a language without garbage collection?
  A: Postorder. In a language such as C, you free the memory of each node yourself. Python does this for you, and that is called garbage collection. If you free a parent first, you lose its pointers, and you can no longer reach its children. In postorder, both children are freed before their parent.
### Read
- [VisuAlgo: Binary Search Tree](https://visualgo.net/en/bst) — choose "Traverse(root)", and watch the three orders one node at a time
- [Maximum Depth of Binary Tree, Leetcode 104 (NeetCode, video)](https://www.youtube.com/watch?v=hTM3phVI6YQ) — three solutions for the first problem. Leave the one with BFS for day 35

## Day 34: Return one thing, record another
Goal: Solve diameter and maximum path sum, the most important tree pattern.
Time: 115 minutes
### Learn
- **Two different values** — The diameter is the longest path in a tree, and it can bend at any node. So each node does two things. It records the path that bends here. But to its parent it returns only its longer side, because only a straight way can go on.
  Word: path — nodes that are connected one after the other, and no node is used twice
  Word: edge — the line between a node and its child. A path with 4 nodes has 3 edges
  ```
        1          Longest path: 4, 2, 1, 3
       / \         It has 3 edges, and it bends at 1
      2   3
     / \           Node 2 records 1 + 1 = 2 edges
    4   5          Node 2 returns its height, 2
  ```
  - Before you code, say both sentences: "this function returns ..." and "each node records ..."
  - For the diameter: return the height, and record the left height plus the right height
  - The root is not always on the best path. That is why you record at every node
  Learn: [Diameter of a Binary Tree (Hello Interview)](https://www.hellointerview.com/learn/code/depth-first-search/diameter-of-a-binary-tree) — read "Explanation", and play "Animated Solution"
  Done: you can say both sentences for the diameter, and explain why they are different.
- **Drop negative branches** — In the maximum path sum, nodes can have negative values. You don't have to take a branch. If the best way into it adds up to -2, leave it out and count 0 for it.
  - In code: `max(0, gain(node.left))`. This is the clamp from day 11, with only a lower limit
  - The node itself cannot be left out, because a path needs at least one node
  - Start `best` at minus infinity, never at 0. For a tree with the single node -3, the answer is -3. If you start at 0, you get 0, and no path has that sum
  - "Leave out" happens in the calculation of the parent. The branch has already recorded its own best path, so nothing is lost
  Learn: [Binary Tree Maximum Path Sum, explained (NeetCode)](https://neetcode.io/solutions/binary-tree-maximum-path-sum) — read only "Common Pitfalls", with its five mistakes and the code for them
  Done: you can find the best path in `[2, -1]` and in `[-3]` by hand, and say what a start at 0 would give.
- **Failing early** — A tree is balanced if the two sides of every node differ by at most 1 in height. The simple way calculates the height again at every node. The better way does it once: each call returns the height, or -1 for "already not balanced".
  Word: signal value — a result that cannot be a real answer, and so can carry a message. A height is never -1
  - If the left side gives -1, return -1 at once. Do the same for the right side. So the message goes straight up to the root
  - A balanced tree with 1,023 nodes: the simple way visits 8,194 nodes in total, and the better way 1,023
  - It gets worse for a tree that is one chain of 900 nodes. If the simple way checks every node, that makes 404,550 visits. So O(n^2) becomes O(n)
  Learn: [Balanced Binary Tree, explained (NeetCode)](https://neetcode.io/solutions/balanced-binary-tree) — read "Intuition" and "Algorithm" under "1. Brute Force" and "2. Depth First Search". It returns a pair instead of -1, which is the same idea
  Done: you can say what each call returns, and why -1 is a safe signal.
### Pattern
```python
# The tree for the example:      -3
#                               /  \
#                              4   -2
#                             / \
#                            5   1
def max_path_sum(root):
    best = float("-inf")
    def gain(node):                     # returns the best way DOWN from node
        nonlocal best                   # change the best from outside
        if not node:
            return 0
        left = max(0, gain(node.left))    # a negative side is left out
        right = max(0, gain(node.right))
        best = max(best, node.val + left + right)   # record: the path bends here
        return node.val + max(left, right)          # return: only one side can go up
    gain(root)
    return best
```
**The idea:** every path has one highest node, where it bends. So try every node as the highest one: its value, plus the best way down on the left, plus the best way down on the right. Each node gets these two numbers from its children.

With `[-3, 4, -2, 5, 1]`, the tree in the code, the nodes finish in postorder:

| Node | left | right | Path that bends here | best | Returns |
|---|---|---|---|---|---|
| 5 | 0 | 0 | 5 | 5 | 5 |
| 1 | 0 | 0 | 1 | 5 | 1 |
| 4 | 5 | 1 | 4 + 5 + 1 = 10 | 10 | 4 + 5 = 9 |
| -2 | 0 | 0 | -2 | 10 | -2 |
| -3 | 9 | 0 | -3 + 9 + 0 = 6 | 10 | 6 |

The answer is 10, from the path 5, 4, 1. Look at two places. Node 4 records 10 but returns only 9, because its parent can go on with one side only. And node -2 returns -2, but its parent uses `max(0, -2)`, which is 0.

What the last line returns for the root, 6, is not the answer. The answer is in `best`.
### Solve
- 543 — The diameter counts edges, not nodes. If each call returns the height in nodes, which sum is already the number of edges of the path that bends here? What does a single node give?
  Asks: how many edges are on the longest path between any two nodes? `[1, 2, 3, 4, 5]` gives 3, for the path 4, 2, 1, 3.
- 110 — Visit each node only once, with -1 as the failure signal. Then say what the simple version would do on a long chain.
  Asks: do the heights of both sides differ by at most 1 at every node? `[1, 2, 3, 4]` gives True. `[1, 2, null, 3]` gives False.
- 124 — Hard, but close to the diameter: only the sums are different. Write both sentences first: what is returned, and what is recorded? Then write it without looking at the pattern. Test a tree with the single node -3.
  Asks: find the path with the largest sum of values, and return that sum. The path needs at least one node, and may start and end anywhere. `[-3, 4, -2, 5, 1]` gives 10.
### Prove
- Q: Why not return left + node + right to the parent?
  A: A path may use each node once, and it cannot split. If it goes through both children, it has already turned at this node. To add the parent, it would need three ways out of this node, and that is a fork, not a path. So the parent can only make one side longer, and the function returns only the better side.
- Q: Why is the simple balanced check O(n^2) in the worst case?
  A: It calculates the height at every node, and each height walks through the whole subtree. So a node is visited once for each node above it. In a balanced tree, there are only about log n nodes above it, which gives O(n log n). In a tree that is one long chain, there can be n. That gives O(n^2), if the check goes on after the first failure. If you calculate the height and the balance together, each node is visited once.
### Read
- [Diameter of a Binary Tree, Leetcode 543 (NeetCode, video)](https://www.youtube.com/watch?v=bkxqA8Rfv04) — first the slow way, and then the fast one, with drawings
- [Binary Tree Maximum Path Sum, Leetcode 124 (NeetCode, video)](https://www.youtube.com/watch?v=Hr5cWUld4vU) — watch it after your own attempt

## Day 35: Breadth-first search on trees
Goal: Process a tree level by level.
Time: 95 minutes
### Learn
- **Freeze the level size** — To read a tree level by level, put the root into a queue. Take a node from the front, and put its children at the back. This is called breadth-first search, or BFS. To know where a level ends, count the queue before you start the level.
  Word: queue — a line, as in a shop: first in, first out
  Word: level — all nodes that are equally far from the root. Level 0 is the root, and level 1 its children
  - When a level starts, the queue holds exactly the nodes of this level. So its length is the size of the level
  - `for _ in range(len(queue))` reads the length only once, before the first turn. The children you add during the loop don't change the number of turns
  - Without this count, you still visit the nodes in the right order, but you don't know where one level ends and the next one begins
  Learn: [Breadth-First Search Fundamentals (Hello Interview)](https://www.hellointerview.com/learn/code/breadth-first-search/fundamentals) — read "BFS Procedure" and "Processing Levels"
  Done: you can write down what is in the queue at the start of each level, for a tree with 7 nodes.
- **Always use deque** — A queue takes from the front. In a Python list, `pop(0)` moves all other items one place, so it is O(n). In a wide tree, the queue gets long, and the whole search becomes O(n^2). `popleft()` of a deque is O(1).
  - You know both from day 1. Now you need them: `from collections import deque`, then `queue = deque([root])`
  - Measure it once. Make a list of 100,000 nodes, and connect node i to the nodes 2i + 1 and 2i + 2. Run BFS with both versions
  - In our test, the deque took about 0.01 seconds, and the list 0.4. With 400,000 nodes, it was 0.05 and 7.6 seconds. So for 4 times as many nodes, the list needed almost 20 times as long
  - Careful: `deque(root)` is an error, because a deque wants a list of items. Write `deque([root])`
  Learn: [Data Structures (Python tutorial)](https://docs.python.org/3/tutorial/datastructures.html) — read "Using Lists as Queues"
  Done: you have measured both versions, and can say why the gap grows with the number of nodes.
- **DFS can do levels too** — DFS can also collect nodes by level, if each call knows how deep it is. Pass the depth down as a second argument. A node at depth 2 adds its value to `levels[2]`. In an interview, offer this as the alternative.
  Word: depth — how many steps a node is below the root. The root has depth 0
  - Start with `levels = []`. If `depth == len(levels)`, you are the first at this depth, so append a new empty list
  - Go left before right. Then each level is filled from left to right, as with BFS
  - For the view from the right side, go right first, and keep only the first node you meet at each depth
  - The right view is not the same as following `right` all the time. In `[1, 2, 3, 4]`, node 4 is on the left side, but nothing stands in front of it
  Learn: [Binary Tree Right Side View, explained (NeetCode)](https://neetcode.io/solutions/binary-tree-right-side-view) — read "1. Depth First Search", and then "Common Pitfalls"
  Done: you can write both versions of the right side view, one with a queue and one with recursion.
### Pattern
```python
from collections import deque

# The tree for the example:       1
#                                / \
#                               2   3
#                              /     \
#                             4       5
def level_order(root):
    out, queue = [], deque([root] if root else [])
    while queue:                          # one turn for each level
        level = []
        for _ in range(len(queue)):       # the size of this level, read once
            node = queue.popleft()
            level.append(node.val)
            if node.left:  queue.append(node.left)    # wait for the next level
            if node.right: queue.append(node.right)
        out.append(level)
    return out
```
**The idea:** at the start of each turn of the `while` loop, the queue holds one complete level. The inner loop takes out exactly these nodes, and adds their children. So at the end of the turn, the queue holds the next level.

With `[1, 2, 3, 4, null, null, 5]`, the tree in the code:

| Turn | Queue at the start | Size | `level` | Queue at the end |
|---|---|---|---|---|
| 1 | 1 | 1 | `[1]` | 2, 3 |
| 2 | 2, 3 | 2 | `[2, 3]` | 4, 5 |
| 3 | 4, 5 | 2 | `[4, 5]` | empty, so the loop stops |

Look inside turn 2. After node 2 is taken out and its child 4 is added, the queue is 3, 4. It has two items again, but only one turn of the inner loop is left. So node 3 is taken out, and 4 waits for turn 3.

The result is `[[1], [2, 3], [4, 5]]`. For an empty tree, the queue starts empty, and the result is `[]`. Most BFS problems on trees change only what you do with `level`.
### Solve
- 102 — Write today's pattern from memory. Test the empty tree first, because that is where most first versions crash.
  Asks: return the values level by level, as a list of lists. `[1, 2, 3, 4, null, null, 5]` gives `[[1], [2, 3], [4, 5]]`.
- 199 — Solve it twice. With BFS, keep the last value of each level. With DFS, go right first, and keep the first node you see at each depth. Test a tree whose left side is deeper than its right side.
  Asks: you stand to the right of the tree. Which values do you see, from top to bottom? `[1, 2, 3, 4]` gives `[1, 3, 4]`.
- 103 — Use the same pattern, but reverse the values of every second level before you store them. Do not reverse the queue itself: then the children would come in the wrong order. Which levels are reversed, if the root is level 0?
  Asks: return the levels in a zigzag: the first from left to right, the next from right to left, and so on. `[1, 2, 3, 4, null, null, 5]` gives `[[1], [3, 2], [4, 5]]`.
### Prove
- Q: When is BFS clearly better than DFS on a tree?
  A: When the answer is near the root. An example is the minimum depth: how far is the nearest leaf? BFS goes down one level at a time, so the first leaf it meets is the nearest one, and it can stop there. DFS may first walk down a very deep branch, although there is a leaf just below the root.
- Q: What is the maximum size of the queue?
  A: About as many nodes as the widest level has. In a full binary tree, each level has twice as many nodes as the one before. So the last level holds about half of all nodes: 8 of 15, for example. That is why BFS needs O(n) space in the worst case.
### Read
- [collections.deque](https://docs.python.org/3/library/collections.html#collections.deque) — the official list of what a deque can do, such as `extend` and `maxlen`
- [Binary Tree Level Order Traversal, Leetcode 102 (NeetCode, video)](https://www.youtube.com/watch?v=6ZnyEApgFYg) — today's pattern, drawn step by step

## Day 36: Binary search trees
Goal: Use the ordering of a BST instead of searching everywhere.
Time: 135 minutes
### Learn
- **The rule covers the whole subtree** — In a binary search tree, or BST, smaller values are on the left and larger ones on the right. This is true for everything below a node, not only for its two children. So if the root is 8, every node on its left side must be smaller than 8.
  Word: BST — a binary tree with this rule at every node
  ```
        8          3 < 8, and 9 > 3. So each child looks right.
       / \         But 9 is on the left side of 8,
      3   10       and it is larger than 8.
     / \           This is not a BST
    1   9
  ```
  - Comparing each node only with its own children is the classic wrong answer. This tree passes that test
  - The cure: give each call the allowed range, `low` and `high`. Going left, the value of the node becomes the new `high`. Going right, it becomes the new `low`
  - The root has no limits, so it starts with minus infinity and infinity
  Learn: [Validate Binary Search Tree (Hello Interview)](https://www.hellointerview.com/learn/code/depth-first-search/validate-binary-search-tree) — read "Explanation"
  Done: you can build your own tree that passes the wrong test, and give the range for each of its nodes.
- **Inorder gives sorted order** — Inorder visits the left side, then the node, then the right side. In a BST, that means smaller values first. So you get all values in sorted order. The k-th smallest value is the k-th node you visit, and then you can stop.
  - A loop with your own stack can stop at any moment. From a node, go left as far as you can, and push every node on the way
  - Then pop one node: it is the next smallest. Go to its right child, and repeat
  - Example: the root is 8, with children 3 and 10, and 3 has the children 1 and 6. For k = 3 you push 8, 3, 1. You pop 1 and then 3, push 6, and pop 6. That is the answer, and you never touch 10
  - The cost is O(h + k): first the way down, and then k nodes
  Learn: [Kth Smallest Element in a BST, explained (NeetCode)](https://neetcode.io/solutions/kth-smallest-element-in-a-bst) — read "Intuition" and "Algorithm" under "2. Inorder Traversal" and "4. Iterative DFS (Optimal)"
  Done: you can write down the stack after each push and pop for the example above.
- **Following one path** — To search in a BST, compare at each node and go to one side only. So you skip a whole subtree at each step, as in binary search. Search, insert and the lowest common ancestor all follow one path: O(h).
  Word: ancestor — any node on the way up to the root. A node also counts as its own ancestor
  Word: lowest common ancestor — the deepest node that is an ancestor of two given nodes
  - In a balanced tree, h is about log n. But if you insert 1 to 7 in sorted order, you get a chain of height 7. The order 4, 2, 6, 1, 3, 5, 7 gives height 3
  - So databases use trees that repair themselves and stay balanced
  - The lowest common ancestor of p and q: if both are smaller than the node, go left. If both are larger, go right. Otherwise, this node is the answer
  Learn: [Binary search tree (Hello Algorithms)](https://www.hello-algo.com/en/chapter_tree/binary_search_tree/) — read "1. Search for a node", "2. Insert a node" and "7.4.2 Efficiency of binary search trees"
  Done: you can insert seven numbers by hand, and find an order that makes a chain.
### Pattern
```python
# Two trees to test:       8               8
#                         / \             / \
#                        3   10          3   10
#                       / \             / \
#                      1   6           1   9
#                      a BST           not a BST
def is_valid_bst(node, low=float("-inf"), high=float("inf")):
    if not node:
        return True                        # an empty tree breaks no rule
    if not low < node.val < high:          # outside the allowed range
        return False
    return (is_valid_bst(node.left, low, node.val)          # left: smaller than this node
            and is_valid_bst(node.right, node.val, high))   # right: larger than this node
```
**The idea:** the contract is "`is_valid_bst(node, low, high)` says whether this subtree is a BST, and all its values are between `low` and `high`". On day 34, answers came up from the children. Here, limits also go down from the parents.

For the second tree, `[8, 3, 10, 1, 9]`, the calls for real nodes are:

| Node | How you get there | low | high | In the range? |
|---|---|---|---|---|
| 8 | the root | minus infinity | infinity | Yes |
| 3 | left of 8 | minus infinity | 8 | Yes |
| 1 | left of 3 | minus infinity | 3 | Yes |
| 9 | right of 3 | 3 | 8 | No: 9 is not below 8 |

The 9 came from the right of 3, so `low` is 3. But the limit `high` = 8 is still there, from the root. That is what the simple test with the children misses.

Now the result is False. `and` stops at the first False, so node 10 is never checked. In the first tree, there is a 6 in this place. It lies between 3 and 8, and the result is True.

In a BST for LeetCode, equal values are not allowed. That is why both signs are `<` and not `<=`: a 2 with a child 2 gives False.
### Solve
- 98 — First pass the range down, as in today's pattern. Then solve it again with inorder: the values must go up strictly. Which single value do you have to remember from the step before?
  Asks: is the tree a valid BST? `[8, 3, 10, 1, 6]` gives True. `[8, 3, 10, 1, 9]` gives False.
- 230 — Use inorder with your own stack, and stop at the k-th node. Don't collect all the values first.
  Asks: return the k-th smallest value in a BST, where k = 1 means the smallest. `[8, 3, 10, 1, 6]` with k = 3 gives 6.
- 235 — Start at the root. Where do the paths to p and q split? A loop is enough, so you need O(1) extra space. Test the case where p itself is the answer.
  Asks: find the lowest common ancestor of two nodes in a BST. In `[8, 3, 10, 1, 6]`, it is 3 for the nodes 1 and 6, and also 3 for the nodes 1 and 3.
- 1448 — Carry the largest value on the path down as a second argument, the same idea as the range in 98. What is a good first value for the root? Is a node good if it equals the largest value so far?
  Asks: this is any binary tree, not a BST. A node is "good" if no node on the way from the root to it has a larger value. Count the good nodes. `[5, 3, 8, 6, null, 7, 9]` gives 4: the nodes 5, 6, 8 and 9.
### Prove
- Q: How would you speed up repeated k-th smallest queries when the tree changes often?
  A: Store in each node how many nodes its left subtree has, and update these numbers on the path whenever you insert or delete. Then you can walk straight down. If the left side has s nodes and k is s + 1, this node is the answer. If k is smaller, go left. If it is larger, go right, and look for number k - s - 1 there. That takes O(h) for each question instead of O(h + k).
- Q: Why use a BST when a hash map has O(1) lookup?
  A: A BST keeps its values in order, and a hash map does not. So a BST quickly answers questions such as "what is the next larger value?" or "which values are between 10 and 20?", and it gives you all values in sorted order. With a hash map, you would have to look at every key, or sort them all. If you only need to find exact keys, the hash map is the better choice.
### Read
- [VisuAlgo: Binary Search Tree](https://visualgo.net/en/bst) — insert 1 to 7 in order and watch the chain grow. Then choose "AVL Tree" at the top and do the same: this tree turns its nodes after an insert, so it stays balanced
- [Validate Binary Search Tree, Leetcode 98 (NeetCode, video)](https://www.youtube.com/watch?v=s6ATEkipzow) — the wrong idea first, and then the range

## Day 37: Ancestors and paths
Goal: Find the lowest common ancestor in any tree, and count paths with a given sum by using prefix sums on a tree.
Time: 110 minutes
### Learn
- **LCA by reporting** — LCA is short for lowest common ancestor, from day 36. This tree has no order, unlike a BST, so you must search both sides. Each call reports to its parent what it found below: p, q, or `None` for nothing.
  ```
        3          LCA of 6 and 2 is 5
       / \         LCA of 6 and 1 is 3
      5   1        LCA of 5 and 2 is 5
     / \
    6   2
  ```
  - If the node is `None`, p or q, return it at once
  - If both sides report a node, this node is the LCA. Return it
  - If only one side reports a node, pass that up. It is one of the two targets, or the finished answer
  - If p is an ancestor of q, as with 5 and 2: the call for 5 returns 5 at once, and nobody looks at 2. The right side of 3 reports nothing, so the result is 5, which is correct
  Learn: [Lowest Common Ancestor of a Binary Tree, explained (NeetCode)](https://neetcode.io/solutions/lowest-common-ancestor-of-a-binary-tree) — read "2. Depth First Search (Optimal)" and "Common Pitfalls"
  Done: you can say what each node returns for 6 and 2.
- **Prefix sums on a path** — The way from the root down to a node is like a list of numbers. So the method from day 5 works: keep a running total, and a dictionary with the earlier totals. But a tree has many such ways. The dictionary may only know the way you are on now.
  Word: backtracking — try one way, come back, undo your change, and then try the next way
  - Going down, add your total to the dictionary. Going back up, take it out again
  - If you forget that, the right side still sees totals from the left side. It then counts "paths" that jump across the tree
  - A path may start below the root, but it only goes down. Ask at each node: "how many paths with this sum end here?"
  - Each node is visited once, so this takes O(n). Starting a new search at every node takes O(n^2) in a tree that is one long chain
  Learn: [Path Sum III (AlgoMaster)](https://algomaster.io/learn/dsa/path-sum-iii) — read "Approach 2: Prefix Sum with Hash Map (Optimal)", down to "Algorithm"
  Done: you can say which totals are in the dictionary when you arrive at any node.
- **Leaf means no children** — Some problems ask for a path from the root to a leaf. Then test at a real leaf: `not node.left and not node.right`. Don't test at the empty places below it, because a node with one child also has an empty place.
  - Example: root 1 with only a left child 2, and the target 1. The only path from root to leaf has the sum 3, so the answer is False
  - If your code says at `None` "nothing is left to add, so True", then it also says this at the empty right side of the root. The answer is then True, which is wrong
  - So `None` always returns False here. An empty tree has no path, not even for the target 0
  - This is different from day 33. There, a leaf needed no code of its own. So read the question: does it say "leaf"?
  Learn: [Path Sum (Hello Interview)](https://www.hellointerview.com/learn/code/depth-first-search/path-sum) — read "Explanation", mainly "Base Case"
  Done: you can draw a tree with two nodes that breaks the wrong test.
### Pattern
```python
from collections import defaultdict

#       1          How many paths have the sum 6?
#      / \         1, 5 and 2, 4. So the answer is 2
#     2   5
#    /   /
#   4   3
def count_paths(root, target):
    seen = defaultdict(int)              # running total -> how often it is on the current way
    seen[0] = 1                          # the total before the root

    def dfs(node, total):                # returns how many such paths end in this subtree
        if not node:
            return 0
        total += node.val
        found = seen[total - target]     # paths that end exactly here
        seen[total] += 1                 # going down: add this total
        found += dfs(node.left, total)
        found += dfs(node.right, total)
        seen[total] -= 1                 # going back up: take it out again
        return found

    return dfs(root, 0)
```
**The idea:** the sum of a path is the difference between two running totals on the same way down. So at each node, look for an earlier total that is exactly `target` smaller. This is day 5, plus one line that undoes the change.

For the tree in the code and `target = 6`, the nodes are visited in preorder:

| Node | total | Look for total - 6 | Earlier totals in `seen` | Paths that end here |
|---|---|---|---|---|
| 1 | 1 | -5 | 0 | 0 |
| 2 | 3 | -3 | 0, 1 | 0 |
| 4 | 7 | 1 | 0, 1, 3 | 1: the path 2, 4 |
| 5 | 6 | 0 | 0, 1 | 1: the path 1, 5 |
| 3 | 9 | 3 | 0, 1, 6 | 0 |

Look at the row for 5. The totals 3 and 7 are gone, because nodes 4 and 2 took them out on the way back up.

Without that undo line, the 3 from node 2 would still be there when you reach node 3. It looks for exactly a 3, so the code would count one more path, and return 3 instead of 2. But no path goes down from node 2 to node 3.

`total` needs no undo. It is a number, and each call has its own. The dictionary is shared by all calls, so you must repair it.
### Solve
- 112 — Subtract the value of each node from the target on the way down. At a real leaf, compare what is left. Which value do you return for an empty tree?
  Asks: is there a path from the root to a leaf with exactly this sum? `[5, 4, 8, 11]` with the sum 20 gives True: 5, 4, 11. With the sum 9 it gives False, because 4 is not a leaf.
- 236 — First say what your function returns in each case: nothing found, one node found, both found. Compare nodes with `is`, not their values. Then trace the case where p is an ancestor of q.
  Asks: find the lowest common ancestor of two nodes in any binary tree. In `[3, 5, 1, 6, 2]`, it is 3 for the nodes 6 and 1, and 5 for the nodes 5 and 2.
- 437 — Day 5's dictionary on a tree: write today's pattern from memory. Why must you undo? Remove that line, and find a tree where the result is wrong.
  Asks: how many paths have exactly this sum? A path can start and end at any node, but it only goes down. `[1, 1, 1]` with the sum 2 gives 2.
### Prove
- Q: What if each node has a parent pointer in the LCA problem?
  A: A parent pointer leads from a node up to its parent. So the way from p to the root is a linked list, and the way from q is another one. They join at the LCA. Walk up from both nodes, one step at a time. When a walker passes the root, it continues at the start of the other one. So both walk the same number of steps until they meet, and they meet at the LCA. This takes O(h) time and O(1) space.
- Q: How would you answer many LCA queries on one large tree?
  A: Prepare the tree once with a method called binary lifting. Each node stores its ancestors 1, 2, 4, 8 and so on steps above it. This takes O(n log n) time and space. For a question, first lift the deeper node until both are at the same depth. If they are now the same node, that is the LCA. If not, lift both together in big jumps, but only as long as they stay on different nodes. Their parent is then the LCA. Each question takes only O(log n).
### Read
- [Lowest Common Ancestor: Binary Lifting (cp-algorithms)](https://cp-algorithms.com/graph/lca_binary_lifting.html) — optional and harder. Read only the first "Algorithm" part, if you want to see how the jumps are stored

## Day 38: Building and serialising trees
Goal: Turn a tree into text and back again, and rebuild a tree from two of its visiting orders.
Time: 115 minutes
### Learn
- **Preorder picks the root** — Two lists can describe a tree: its preorder and its inorder. From them, you can rebuild the tree. The first value in preorder is always the root. Find this value in inorder: everything before it belongs to the left side, and everything after it to the right side.
  - Example: preorder is 1, 2, 4, 5, 3 and inorder is 4, 2, 5, 1, 3. The root is 1. In inorder, three values come before it: 4, 2, 5. So the next three values in preorder, 2, 4, 5, are the left side. Now do the same for both sides
  - All values must be different. If not, you cannot say which one is the root
  - Searching for the root with a loop each time is slow. Store the position of every inorder value in a dictionary first
  - Slices such as `inorder[:i]` copy the list again and again. Pass the start and end positions instead. Both changes together turn O(n^2) into O(n)
  Learn: [Reconstructing a binary tree (Hello Algorithms)](https://www.hello-algo.com/en/chapter_divide_and_conquer/build_binary_tree_problem/) — read "2. Separating the subtrees" and "3. Representing subtree ranges with variables"
  Done: you can rebuild the example tree on paper.
- **Record the empty places** — To save or send a tree, you need it as text. Preorder alone is not enough: in `1,2`, the 2 could be the left or the right child. So also write a sign, such as `#`, for every empty place. Then one visiting order is enough.
  Word: serialise — turn an object into text, to store or send it. The way back is called deserialise
  Word: iterator — an object that gives one item after the other. `next(it)` returns the next item and moves on
  - A 2 on the left gives `1,2,#,#,#`. A 2 on the right gives `1,#,2,#,#`. Now the texts are different
  - Read the text back in the same order as you wrote it: node, left, right
  - Each call reads exactly the text of its own subtree. So the next call starts at the right place
  Learn: [Serialize and Deserialize Binary Tree, explained (NeetCode)](https://neetcode.io/solutions/serialize-and-deserialize-binary-tree) — read "1. Depth First Search" and "Common Pitfalls". It writes N instead of #
  Done: you can write the text for a tree with 4 nodes, and turn it back into a drawing.
- **Subtree matching** — Is a small tree also a complete part of a big tree, from one node down to all its leaves? The simple way compares the small tree at every node of the big one. That takes O(n × m) for n and m nodes. The other way turns both trees into text and looks for one text in the other.
  - In Python, `small in big` does this search. You can skip the Z-function on the linked page
  - The trap: a tree with only the node 12 gives `12,#,#`, and one with only the node 2 gives `2,#,#`. The second text is inside the first, but the trees are different
  - The cure: put a comma in front of every value, also the first one. Then `,2,#,#` is not inside `,12,#,#`
  Learn: [Subtree of Another Tree, explained (NeetCode)](https://neetcode.io/solutions/subtree-of-another-tree) — read "Intuition" and "Algorithm" in both parts, and "Confusing Subtree with Substructure"
  Done: you can name two trees that give a wrong answer without the comma in front.
### Pattern
```python
#       1          The text is  1,2,4,#,#,#,3,#,#
#      / \
#     2   3
#    /
#   4                                   TreeNode is the class from day 33
def serialize(root):
    out = []

    def write(node):
        if not node:
            out.append("#")              # an empty place
            return
        out.append(str(node.val))        # preorder: node, left, right
        write(node.left)
        write(node.right)

    write(root)
    return ",".join(out)

def deserialize(text):
    parts = iter(text.split(","))        # gives one part after the other

    def build():                         # reads exactly one subtree
        part = next(parts)
        if part == "#":
            return None
        node = TreeNode(int(part))
        node.left = build()              # the same order as in write
        node.right = build()
        return node

    return build()
```
**The idea:** both functions walk through the tree in the same order. So when `build` asks for a left child, the next part of the text is exactly this child, or a `#`.

This is how `deserialize` reads the text of the tree in the code:

| Part | What happens |
|---|---|
| 1 | Make node 1. Ask for its left child |
| 2 | Make node 2, the left child of 1. Ask for its left child |
| 4 | Make node 4, the left child of 2. Ask for its left child |
| # | Node 4 has no left child. Ask for its right child |
| # | Node 4 has no right child, so it is finished. Go back to 2 |
| # | Node 2 has no right child, so it is finished. Go back to 1 |
| 3 | Make node 3, the right child of 1 |
| #, # | Node 3 has no children, so it is finished. Node 1 is finished too |

All calls of `build` share the iterator `parts`. When one call reads a part, it is gone for all the others. So every part is used once, and no call needs to know a position. That is O(n) time.

The text has 9 parts: 4 nodes and 5 empty places. A tree with n nodes always has n + 1 empty places. An empty tree gives just `#`.
### Solve
- 105 — First build the dictionary with the inorder positions. Then write a function that gets the start and the end of its part of inorder, and use no slices. What does an empty part return? Build the left side before the right side.
  Asks: rebuild a tree from its preorder and its inorder. `[1, 2, 4, 3]` and `[4, 2, 1, 3]` give `[1, 2, 3, 4]`.
- 297 — First use preorder with a sign for the empty places: today's pattern. Then write a second version that goes level by level with a queue, as on day 35. Test an empty tree and negative values.
  Asks: write two functions. One turns a tree into text, and the other turns this text back into the same tree. You may choose the format. `[1, 2, 3, 4]` must come back as `[1, 2, 3, 4]`.
- 572 — Use both methods: compare at every node with your solution of 100, and then compare the texts. Which input breaks the second method if there is no comma in front?
  Asks: is the second tree a complete part of the first one? `[1, 2, 3, 4, 5]` and `[2, 4, 5]` give True. `[1, 2, 3, 4, 5]` and `[2, 4]` give False, because the 5 is missing.
### Prove
- Q: Can you rebuild a tree from preorder and postorder alone?
  A: Not in every case. Take a root 1 with one child 2. Preorder is 1, 2 and postorder is 2, 1, and both are the same whether the 2 is on the left or on the right. So a node with only one child makes it unclear. If every node has zero or two children, and all values are different, there is exactly one answer.
- Q: How does serialising a BST differ?
  A: You need no signs for the empty places. The preorder values are enough, because the order rule of a BST fixes the shape. To rebuild it, give each call an allowed range, `low` and `high`, as on day 36. A call takes the next value only if it lies in this range. If not, this place is empty, and the value belongs to another part of the tree. This makes the text shorter.
### Read
- [Python tutorial: Iterators](https://docs.python.org/3/tutorial/classes.html#iterators) — read "9.8. Iterators": what `iter` and `next` do, and how a `for` loop uses them
- [Serialize and Deserialize Binary Tree, Leetcode 297 (NeetCode, video)](https://www.youtube.com/watch?v=u4JAi2JJhI8) — today's pattern with a drawing

## Day 39: Changing BSTs and iterating lazily
Goal: Delete a node from a BST, and build an iterator that needs only O(h) memory.
Time: 105 minutes
### Learn
- **Deletion has three cases** — First walk down to the node, as in a search. Then count its children. With two children, you cannot just remove it, because two subtrees cannot both move into one place. You need another value there.
  Word: successor — the next larger value in the tree. For a node with a right side, it is the leftmost node of that side
  ```
    Delete 5. Its successor is 6.

        5                6
       / \              / \
      3   8            3   8
         / \                \
        6   9                9
  ```
  - No child: the place becomes empty. One child: this child moves up into the place
  - Two children: copy the successor into the node. Then delete the successor from the right side. That is easy: it has no left child
  - Let the function return the root of the changed subtree. Then `node.left = delete(node.left, key)` repairs the connection
  Learn: [Delete Node in a BST, explained (NeetCode)](https://neetcode.io/solutions/delete-node-in-a-bst) — read "1. Recursion - I" and "Common Pitfalls"
  Done: you can delete 3, then 8, then 5 from the first tree on paper.
- **Controlled recursion** — A recursive inorder runs from start to end, and you cannot pause it. Sometimes you want one value now and the next one later. So use your own stack, as on day 36, and keep it between the calls. Then the traversal waits until somebody asks for the next value.
  Word: traversal — one complete walk through all nodes of a tree
  Word: lazy — doing work only when somebody asks for the result
  - At the start, push the root, its left child, the left child of that, and so on
  - `next()` pops one node. If it has a right child, push this child and everything on the way down to the left
  - Every node is pushed once and popped once. So n calls do O(n) work together, and one call is O(1) amortised
  - The stack never holds more nodes than one way down. So the memory is O(h), and not O(n) as for a full list
  Learn: [Binary Search Tree Iterator, explained (NeetCode)](https://neetcode.io/solutions/binary-search-tree-iterator) — read "Intuition" and "Algorithm" under "1. Flattening the BST (DFS)" and "3. Iterative DFS - I"
  Done: you can explain the two numbers, O(1) amortised and O(h).
- **Balanced from sorted** — If you insert sorted numbers one by one, the BST becomes a chain. But if you have the whole sorted list, you can build a balanced tree directly. Take the middle value as the root. The left half becomes the left side, and the right half the right side. Repeat this for both halves.
  - Example: 1 to 7 gives the root 4, with the children 2 and 6. The height is 3, and a chain would have height 7
  - For 1,000 numbers, the height is only 10
  - Pass two positions, not slices. Slices copy the numbers on every level, so they take O(n log n). Positions take O(n)
  - For two or four numbers there are two middle values. Both are right
  Learn: [Convert Sorted Array to Binary Search Tree, explained (NeetCode)](https://neetcode.io/solutions/convert-sorted-array-to-binary-search-tree) — read "Intuition" and "Algorithm" under "2. Depth First Search (Optimal)", and then "Common Pitfalls"
  Done: you can build the tree for 1 to 7 on paper, and say which call makes each node.
### Pattern
```python
#       5          Calling next() again and again
#      / \         gives 3, 5, 6, 8, 9
#     3   8
#        / \
#       6   9
class BSTIterator:
    def __init__(self, root):
        self.stack = []                  # nodes that still wait for their turn
        self._push_left(root)

    def _push_left(self, node):
        while node:                      # this node, then left, left, left ...
            self.stack.append(node)
            node = node.left

    def next(self):
        node = self.stack.pop()          # the smallest value that is left
        self._push_left(node.right)      # the next larger values are in its right side
        return node.val

    def hasNext(self):
        return bool(self.stack)          # False when the stack is empty
```
**The idea:** the stack holds the nodes whose left side you have entered, but which you have not returned yet. The top one is always the next smallest. This is the loop from day 36, cut into pieces.

With the tree in the code, the top of the stack is on the right:

| Call | Pops | Then pushes | Stack after the call |
|---|---|---|---|
| start | nothing | 5, 3 | 5, 3 |
| next() | 3 | nothing | 5 |
| next() | 5 | 8, 6 | 8, 6 |
| next() | 6 | nothing | 8 |
| next() | 8 | 9 | 9 |
| next() | 9 | nothing | empty |

After the last call, `hasNext()` returns False.

Count the pushes: 2, 0, 2, 0, 1 and 0. One call can push several nodes, but together there are exactly 5 pushes for 5 nodes. That is the meaning of O(1) amortised.

The stack never holds more than 2 nodes here. In a balanced tree with a million nodes, it holds at most 20.
### Solve
- 108 — Write a function that gets two positions, `left` and `right`. What does it return when `left` is larger than `right`?
  Asks: build a balanced BST from a sorted list. `[1, 2, 3, 4, 5, 6, 7]` gives `[4, 2, 6, 1, 3, 5, 7]`.
- 450 — Three steps: search for the key, handle the three cases, and return the root of the subtree. Use `root.left = delete(root.left, key)`. Test a key that is not in the tree, and a tree with one node.
  Asks: delete one value from a BST and return the root. Deleting 5 from `[5, 3, 8, null, null, 6, 9]` can give `[6, 3, 8, null, null, null, 9]`. Any correct BST is accepted.
- 173 — Write today's pattern from memory. Then explain aloud why `next` is O(1) amortised, although it has a loop inside.
  Asks: write a class that gives the values of a BST in sorted order, one per call. For `[5, 3, 8, null, null, 6, 9]`, `next()` gives 3, then 5, then 6, and `hasNext()` is still True.
### Prove
- Q: How would you merge two BSTs into one sorted list with little memory?
  A: Use one lazy iterator for each tree. Hold the next value of both, take the smaller one, and then ask only that iterator for a new value. This is the merge step for two sorted lists. It takes O(n + m) time for n and m nodes. Besides the result, you only need the two stacks. That is O(h1 + h2), the two heights, instead of two full lists.
- Q: What keeps real trees balanced?
  A: After a change, they repair themselves with rotations. A rotation turns two neighbouring nodes, so that the child becomes the parent, and the order of the values stays the same. AVL trees and red-black trees both do this. Red-black trees allow a little more difference in height, so they repair less often, and writing is cheaper. Databases use B-trees. There, one node holds many values, and it is split in two when it is full.
### Read
- [AVL trees (Hello Algorithms)](https://www.hello-algo.com/en/chapter_tree/avl_tree/) — optional. Look at the pictures under "7.5.2 AVL tree rotations" to see how a tree repairs itself
- [Delete Node in a BST, Leetcode 450 (NeetCodeIO, video)](https://www.youtube.com/watch?v=LFzAoJJt92M) — the three cases with drawings

## Day 40: Iterative traversal and tree DP
Goal: Visit a tree in inorder without recursion, and let each node return two answers at once.
Time: 110 minutes
### Learn
- **Inorder with a stack** — You know the steps from day 36: go left and push every node, pop one, and then go to its right child. Today you write this loop for the whole tree. The difficult part is the condition `while cur or stack`. `cur` is the place where you are now, and the stack holds the nodes that still wait.
  - Only `while stack` is wrong: after the root is popped, the stack can be empty, but `cur` still points to the right side
  - Only `while cur` is wrong too: at an empty place, `cur` is `None`, but nodes are still waiting on the stack
  - After a pop, always set `cur = cur.right`, even if this is `None`. If you forget it, you go left again and never finish
  - Interviewers like to ask: "now do it without recursion". Write the loop five times, until you don't have to think about it
  Learn: [Binary Tree Inorder Traversal, explained (NeetCode)](https://neetcode.io/solutions/binary-tree-inorder-traversal) — read "Intuition" and "Algorithm" under "2. Iterative Depth First Search", and "Forgetting to Move Right in Iterative Approach"
  Done: you can write the loop without help, and say what each half of the condition is for.
- **Return a tuple of states** — In House Robber III, each node is a house with money. You may not take two houses that are directly connected. What is the most you can get? A parent must know two things about each child: the best sum if the child is taken, and the best sum if it is skipped. So return both.
  Word: state — one situation that needs its own answer. Here there are two: this node is taken, or it is skipped
  Word: memo table — a dictionary with results that are already calculated, so nobody calculates them again
  - Taken: the node's own value, plus both children skipped
  - Skipped: for each child, the better of its two numbers. A child of a skipped node may be taken, but it does not have to be
  - This is dynamic programming, or DP, on a tree. Each node is visited once: O(n). You need no memo table
  Learn: [House Robber III, explained (NeetCode)](https://neetcode.io/solutions/house-robber-iii) — read "Intuition" and "Algorithm" under "1. Recursion" and "3. Dynamic Programming (Optimal)"
  Done: you can write down both numbers for every node of a tree with 5 nodes.
- **Rewiring in place** — "Flatten" means: turn the tree into one long chain in preorder. Every `right` points to the next node, and every `left` is `None`. If you go from the front, you overwrite a `right` that you still need. So start from the end.
  - Visit the right side first, then the left side, then the node. This is preorder backwards
  - Keep the node that you finished last in a variable `prev`. It is the one that must come next in the chain. So set `node.right = prev` and `node.left = None`, and then `prev = node`
  - Example: the preorder is 1, 2, 5, 3, 4. You visit 4, 3, 5, 2, 1, and hang each node in front of the chain
  - Nothing gets lost, because both sides of a node are finished before you change its pointers
  Learn: [Flatten Binary Tree to Linked List, explained (NeetCode)](https://neetcode.io/solutions/flatten-binary-tree-to-linked-list) — read "Intuition" and "Algorithm" under "2. Reverse Preorder", and then "Common Pitfalls"
  Done: you can draw the chain after each of the five steps in the example.
### Pattern
```python
#       1          Money in each house. The best is 5 + 3 + 4 = 12
#      / \
#     2   4
#    / \
#   5   3
def inorder(root):
    out = []
    stack = []
    cur = root
    while cur or stack:
        while cur:                       # go left as far as you can
            stack.append(cur)
            cur = cur.left
        cur = stack.pop()
        out.append(cur.val)
        cur = cur.right                  # may be None
    return out

def rob(root):
    def best(node):                      # returns (best if taken, best if skipped)
        if not node:
            return 0, 0
        left_taken, left_skipped = best(node.left)
        right_taken, right_skipped = best(node.right)
        taken = node.val + left_skipped + right_skipped
        skipped = max(left_taken, left_skipped) + max(right_taken, right_skipped)
        return taken, skipped

    return max(best(root))
```
**The idea of inorder:** the stack does the work of Python's waiting calls. One turn of the outer loop puts one node into the result. For the tree in the code:

| Turn | Pushes | Pops | Stack after the pop | `cur` at the end |
|---|---|---|---|---|
| 1 | 1, 2, 5 | 5 | 1, 2 | `None` |
| 2 | nothing | 2 | 1 | 3 |
| 3 | 3 | 3 | 1 | `None` |
| 4 | nothing | 1 | empty | 4 |
| 5 | 4 | 4 | empty | `None` |

The result is `[5, 2, 3, 1, 4]`. After turn 1, only the stack keeps the loop alive. After turn 4, only `cur` does. So you need both halves of the condition.

**The idea of rob:** each node gives its parent two numbers, and the parent picks the one it needs. The children are finished first, as on day 33:

| Node | taken | skipped |
|---|---|---|
| 5 | 5 | 0 |
| 3 | 3 | 0 |
| 2 | 2 + 0 + 0 = 2 | 5 + 3 = 8 |
| 4 | 4 | 0 |
| 1 | 1 + 8 + 0 = 9 | max(2, 8) + max(4, 0) = 12 |

The answer is max(9, 12) = 12, for the houses 5, 3 and 4. Look at the last row: node 1 is skipped, and its child 2 is skipped as well. So "take every second level" is a wrong solution. Here it gives 9 or 6.
### Solve
- 94 — Use the loop, from memory. Test a chain that only goes to the right, and a tree with one node.
  Asks: return the values of any binary tree in inorder. `[1, 2, 4, 5, 3]` gives `[5, 2, 3, 1, 4]`.
- 114 — Visit right, left, node, and keep a `prev` variable. What is `prev` at the start? If you use an inner function, remember `nonlocal`.
  Asks: turn the tree into a chain in preorder, without new nodes. `[1, 2, 4, 5, 3]` gives `[1, null, 2, null, 5, null, 3, null, 4]`.
- 337 — Write the slow version first: the best of "this node plus its four grandchildren" and "both children". Count its calls for a chain of 30 nodes. Then return a pair, and count again.
  Asks: take the most money from a tree of houses, but never from two that are directly connected. `[1, 2, 4, 5, 3]` gives 12.
### Prove
- Q: Can you do inorder traversal in O(1) extra space?
  A: Yes, with Morris traversal. Before you go into the left side of a node, find the last node of this side in inorder. Its `right` is empty, so let it point back to your node for a while. Later you follow this link to come back, instead of using a stack. Then you remove it. This takes O(n) time. But the tree is changed while the code runs, so nobody else may use it at that moment.
- Q: Why does returning a pair remove the need for memoisation?
  A: Memoisation means that you store results in a memo table. You need that when the same question is asked more than once. In the slow version, a node is asked by its parent, and also by its grandparent. So the number of calls explodes: a chain of 30 nodes needs more than 2 million. With a pair, each node is asked once and gives its parent every answer it could need. So 30 nodes need 30 visits.
### Read
- [House Robber III, Leetcode 337 (NeetCode, video)](https://www.youtube.com/watch?v=nHR8ytpzz7c) — the pair of numbers with a drawing
- [DP on Trees (USACO Guide)](https://usaco.guide/gold/dp-trees) — optional and harder. "Solution 1" solves another tree problem with two states per node

## Day 41: Heaps from the inside
Goal: Build a heap by hand, and use Python's `heapq` without mistakes.
Time: 105 minutes
### Learn
- **A tree inside an array** — A heap is a binary tree with one rule: no parent is larger than its children. So the smallest value is at the top. Left and right have no order, unlike in a BST. There are no gaps, so a plain list can hold the heap, level by level.
  ```
        1          As a list:  [1, 3, 2, 7, 4]
       / \         Position:    0  1  2  3  4
      3   2
     / \           The 3 is at position 1,
    7   4          its children at 3 and 4.
  ```
  - The children of position i are at `2*i + 1` and `2*i + 2`. Its parent is at `(i - 1) // 2`
  - Push: add the new value at the end. While it is smaller than its parent, swap the two (sift up)
  - Pop: take the top away, and put the last value there. While a child is smaller, swap it with the smaller child (sift down)
  - Both follow one way through the tree: O(log n). Looking at the top is O(1)
  Learn: [Heap Overview (Hello Interview)](https://www.hellointerview.com/learn/code/heap/overview) — read from "Heap Properties" to "Peek"
  Done: you can push 0 and pop it again, on paper.
- **Heapify is O(n)** — Heapify turns any list into a heap, inside the same list. Start at the last node that has a child, and go back to the top. Let each of these nodes sink with sift down. Afterwards, every parent is in order.
  - Example: `[7, 4, 2, 3, 1]`. The 4 at position 1 has the children 3 and 1, so it swaps with 1: `[7, 1, 2, 3, 4]`. Then the 7 sinks two steps: `[1, 3, 2, 7, 4]`, the heap from above
  - It is cheap because most nodes are near the bottom. About half of them are leaves, and do nothing at all
  - If you push n values one by one, it is the other way round: most nodes are far from the top, and each may climb all the way. That is O(n log n)
  - With 1,023 values in the worst order, heapify needs 1,013 swaps, and pushing one by one needs 8,194
  Learn: [Heap Overview (Hello Interview)](https://www.hellointerview.com/learn/code/heap/overview) — read "Heapify", and follow the steps with a pencil
  Done: you can heapify five numbers on paper, and say why it is O(n). Interviewers do ask this.
- **heapq details** — Python has no heap type. You use a normal list, and the functions of the module `heapq`: `heapify(h)`, `heappush(h, x)` and `heappop(h)`. The smallest value is `h[0]`. Don't change the list in any other way, or the rule can break.
  Word: min-heap — a heap with the smallest value at the top. A max-heap has the largest there
  Word: priority — a number that says who comes first
  - For a maximum, push `-x`, and turn the sign back after a pop. Ready functions such as `heappush_max` exist only from Python 3.14
  - You can push tuples. Python compares the first parts, and if they are equal, the second parts
  - So `(1, node_a)` and `(1, node_b)` give a `TypeError`, because two nodes cannot be compared with `<`. Add a counter: `(priority, count, item)`. Two counts are never equal, so Python never looks at the item
  Learn: [heapq (Python docs)](https://docs.python.org/3/library/heapq.html) — read the list of functions down to `heapreplace`, and the first half of "Priority Queue Implementation Notes"
  Done: you can push two `TreeNode` objects with the same priority without an error.
### Pattern
```python
import heapq

# Part 1: the two moves by hand. heapq does this for you
def sift_up(heap, i):
    while i > 0 and heap[i] < heap[(i - 1) // 2]:     # smaller than its parent
        parent = (i - 1) // 2
        heap[i], heap[parent] = heap[parent], heap[i]
        i = parent

def sift_down(heap, i):
    while 2 * i + 1 < len(heap):                      # it has a left child
        child = 2 * i + 1
        if child + 1 < len(heap) and heap[child + 1] < heap[child]:
            child += 1                                # the right child is smaller
        if heap[i] <= heap[child]:
            return                                    # already in order
        heap[i], heap[child] = heap[child], heap[i]
        i = child

def push(heap, x):
    heap.append(x)
    sift_up(heap, len(heap) - 1)

def pop(heap):
    top = heap[0]
    last = heap.pop()                                 # the list method: removes the last item
    if heap:
        heap[0] = last
        sift_down(heap, 0)
    return top

# Part 2: the k largest numbers, with heapq
def k_largest(numbers, k):
    heap = []                                         # min-heap with the k largest so far
    for x in numbers:
        if len(heap) < k:
            heapq.heappush(heap, x)
        elif x > heap[0]:
            heapq.heapreplace(heap, x)                # pop the smallest, then push x
    return heap                                       # heap[0] is the k-th largest
```
**The idea of part 1:** a new value climbs up, and a value on top sinks down, until the rule is true again. Here the heap `[1, 3, 2, 7, 4]` gets a 0, and then loses it again:

| Step | The list |
|---|---|
| `push(heap, 0)`: the 0 goes to the end, position 5 | `[1, 3, 2, 7, 4, 0]` |
| Its parent is at position 2, with the value 2. Swap | `[1, 3, 0, 7, 4, 2]` |
| Its parent is at position 0, with the value 1. Swap | `[0, 3, 1, 7, 4, 2]` |
| `pop(heap)`: the 0 leaves, and the last value, 2, goes to the top | `[2, 3, 1, 7, 4]` |
| The children are 3 and 1. Swap with the smaller one | `[1, 3, 2, 7, 4]` |

Now the 2 is at position 2. Its children would be at 5 and 6, but the list ends at 4. So it stops.

**The idea of part 2:** keep only the k largest numbers. When a new number comes, compare it with the smallest of them. This one must go first, so you want it on top. That is why you use a min-heap to find the largest numbers.

With `numbers = [5, 2, 8, 6, 1]` and `k = 2`:

| x | What happens | heap |
|---|---|---|
| 5 | Not full yet: push | `[5]` |
| 2 | Not full yet: push | `[2, 5]` |
| 8 | 8 is larger than 2: the 2 leaves | `[5, 8]` |
| 6 | 6 is larger than 5: the 5 leaves | `[6, 8]` |
| 1 | 1 is not larger than 6: nothing | `[6, 8]` |

The second largest number is `heap[0]` = 6. Each number costs at most O(log k), so all n numbers take O(n log k), with only k numbers in memory.

Two older problems were waiting for this day:

- Problem 215, from day 32: solve it with this heap, and compare all three ways. Sorting takes O(n log n), quickselect takes O(n) on average, and the heap takes O(n log k).
- Problem 239, from day 21: push pairs `(-value, position)`. Before you read the maximum from the top, pop every pair whose position has already left the window.
### Solve
- 703 — Keep a heap with the k largest numbers, as in part 2. Why a MIN-heap for the k-th LARGEST? The first list can have fewer than k numbers.
  Asks: you get k and some numbers. Write a class whose method `add` takes one more number, and returns the k-th largest so far. With k = 2 and `[5, 2]`, `add(8)` gives 5, and then `add(6)` gives 6.
- 1046 — You need a max-heap, so push negative numbers. Be careful with the signs when you calculate the difference. What do you return if no stone is left?
  Asks: smash the two heaviest stones together, again and again. Equal stones both disappear. Otherwise a stone with the difference stays. What is the weight of the last stone? `[5, 3, 1]` gives 1.
- 973 — First use a heap of size k. Which point must be on top, and so which sign do you need? Then solve it again with quickselect from day 32. You need no square root, because the order stays the same without it.
  Asks: return the k points that are closest to (0, 0), in any order. `[[3, 3], [1, 0], [-2, 2]]` with k = 2 gives `[1, 0]` and `[-2, 2]`.
### Prove
- Q: Why is building a heap O(n) and not O(n log n)?
  A: Heapify lets every node sink, and a node can only sink as far as there are levels below it. Most nodes have very few. In a heap with 15 nodes, 8 are leaves and move 0 steps, 4 nodes move at most 1 step, 2 nodes at most 2, and the top at most 3. Together that is 4 + 4 + 3 = 11 steps, which is less than 15. This is true for every size: the sum always stays below n.
- Q: What can't a heap do efficiently?
  A: It cannot find or remove any other item than the top one quickly. The rule does not tell you where a value is, so you must look at all of them: O(n). It also cannot list its items in sorted order, unless you pop them one by one. To remove an item, people often only mark it as deleted, and throw it away when it reaches the top. Or they use a balanced search tree instead.
### Read
- [VisuAlgo: Binary Heap](https://visualgo.net/en/heap) — insert values, take the top away, and watch them climb and sink. It shows a max-heap, so the largest value is on top
- [Building a heap (Hello Algorithms)](https://www.hello-algo.com/en/chapter_heap/build_heap/) — optional: "8.2.3 Complexity analysis" shows with a picture why heapify is O(n)

## Day 42: Heaps for merging and scheduling
Goal: Merge k sorted lists with a heap, and plan tasks that need a waiting time in between.
Time: 115 minutes
### Learn
- **K-way merge** — You have k sorted lists, and you want one sorted list. The next smallest number must be the first one of some list, because every list is sorted. So keep only one number of each list in a min-heap. Pop the smallest, and then push the next number from the same list.
  - Each item in the heap must remember where it comes from. So push a tuple: (value, number of the list, position in the list)
  - The cost for N numbers in total is O(N log k). The heap never holds more than k items
  - Sorting everything together takes O(N log N). For 1,000,000 numbers in 8 lists, log k is 3 and log N is about 20
  - Only k numbers have to be in memory. So this also works for files that are too big for it. Databases such as RocksDB merge their sorted files in this way
  Learn: [Merge K Sorted Lists (Hello Interview)](https://www.hellointerview.com/learn/code/heap/merge-k-sorted-lists) — read "Explanation", and play the animation
  Done: you can write down the heap after each step for `[1, 4, 7]`, `[2, 4]` and `[3]`.
- **Greedy scheduling** — You have tasks such as A, A, A, B. Each takes one unit of time. Between two equal tasks, there must be at least n other units. Always run the ready task with the most copies left: it is the hardest to fit in.
  Word: cooldown — the time a task must wait before it can run again
  - Simulation: a max-heap holds the ready tasks. A queue holds pairs for the waiting ones: (time when ready, copies left)
  - A task that runs at time t is ready again at t + n + 1
  - With A, A, A, B and n = 2, you get `A B _ A _ _ A`: 7 units
  - The formula: `(max_count - 1) * (n + 1) + ties`. Here, `ties` is how many tasks share the largest count. So 2 × 3 + 1 = 7
  - If there are more tasks than this, the answer is the number of tasks
  Learn: [Task Scheduler, explained (NeetCode)](https://neetcode.io/solutions/task-scheduler) — read "2. Max-Heap" and "4. Math"
  Done: you can draw the plan for A, A, B, B with n = 2, and check it with the formula: 5.
- **Greedy with cancelling** — Reorganize String asks you to mix the letters of a word, so that no two equal letters are neighbours. This is scheduling with a cooldown of 1. Always take the letter with the most copies left, but never the one you have just used.
  - Keep the letters in a max-heap. After you use a letter, hold it back for one turn. Then push it again, if copies are left
  - It is impossible if one letter appears more than `(len(s) + 1) // 2` times. Check this first
  - Why: in 5 places, a letter fits at most 3 times, at the positions 0, 2 and 4. With 4 places, it fits only twice
  - So "aab" can become "aba", but "aaab" has no solution: 3 is more than 2
  Learn: [Reorganize String, explained (NeetCode)](https://neetcode.io/solutions/reorganize-string) — read "Intuition" and "Algorithm" under "2. Frequency Count (Max-Heap)", and then "Common Pitfalls"
  Done: you can say, for any word, whether it is possible, before you write code.
### Pattern
```python
import heapq

def merge_k(lists):
    heap = []
    for i in range(len(lists)):
        if lists[i]:                                  # skip empty lists
            heap.append((lists[i][0], i, 0))          # (value, which list, position in it)
    heapq.heapify(heap)

    out = []
    while heap:
        value, i, j = heapq.heappop(heap)             # the smallest of all first numbers
        out.append(value)
        if j + 1 < len(lists[i]):                     # this list has a next number
            heapq.heappush(heap, (lists[i][j + 1], i, j + 1))
    return out
```
**The idea:** the heap holds one number from each list that is not finished. Its top is the smallest number that is left anywhere.

With `lists = [[1, 4, 7], [2, 4], [3]]`, the heap starts with `(1, 0, 0)`, `(2, 1, 0)` and `(3, 2, 0)`. The last column shows the heap in sorted order, so it is easier to read:

| Pop | Push | Heap afterwards |
|---|---|---|
| `(1, 0, 0)` | `(4, 0, 1)` | `(2, 1, 0)`, `(3, 2, 0)`, `(4, 0, 1)` |
| `(2, 1, 0)` | `(4, 1, 1)` | `(3, 2, 0)`, `(4, 0, 1)`, `(4, 1, 1)` |
| `(3, 2, 0)` | nothing: list 2 is finished | `(4, 0, 1)`, `(4, 1, 1)` |
| `(4, 0, 1)` | `(7, 0, 2)` | `(4, 1, 1)`, `(7, 0, 2)` |
| `(4, 1, 1)` | nothing: list 1 is finished | `(7, 0, 2)` |
| `(7, 0, 2)` | nothing: list 0 is finished | empty |

The result is `[1, 2, 3, 4, 4, 7]`.

Look at the two 4s. The values are equal, so Python compares the next part, the number of the list. 0 is smaller than 1, so the 4 from list 0 comes first. This number is different for every list in the heap, so there is never a real tie.

That matters in problem 23, where you push nodes. With `(node.val, i, node)`, Python never has to compare two nodes. Without the `i`, equal values give the `TypeError` from day 41.
### Solve
- 23 — First use a heap with `(node.val, i, node)`, and a dummy node from day 26 for the result. Then solve it with divide and conquer: merge the lists in pairs with your solution of 21. Both take O(N log k).
  Asks: merge k sorted linked lists into one sorted list. `[[1, 4, 7], [2, 4], [3]]` gives `[1, 2, 3, 4, 4, 7]`.
- 621 — First write the simulation with a heap and a queue. What do you do when nothing is ready, but tasks are still waiting? Then find the formula from a drawing, and compare both results on random inputs.
  Asks: what is the shortest time to finish all tasks? Between two equal tasks, there must be at least n units of time. `["A", "A", "A", "B"]` with n = 2 gives 7.
- 767 — When is it impossible? Check that first, with a counter. Then always take the most frequent letter, but hold back the last one for one turn.
  Asks: change the order of the letters, so that no two neighbours are equal. If that is impossible, return an empty string. "aab" gives "aba", and "aaab" gives "".
### Prove
- Q: How would you sort 100 GB of data with 1 GB of memory?
  A: With external merge sort. "External" means that the data stays on disk. Read 1 GB at a time, sort it in memory, and write it back as a sorted file. That gives 100 files. Then merge them with a k-way merge. The heap holds only 100 items. Read each file in small parts of about 10 MB, because reading numbers one by one from a disk is very slow. Write the result in parts as well.
- Q: Merging k lists: why not merge one after another?
  A: Because the numbers of the first lists are copied again in every later merge. That gives O(N × k). If you merge in pairs, as in a tournament, there are only about log k rounds, and each round copies every number once: O(N log k). Take 64 lists with 100 numbers each. One after another copies 207,900 numbers. In pairs, it is 6 rounds with 6,400 numbers, so 38,400.
### Read
- [heapq.merge (Python docs)](https://docs.python.org/3/library/heapq.html#heapq.merge) — Python has this merge ready to use. It gives the numbers one by one, so it also works for big files
- [Task Scheduler, Leetcode 621 (NeetCode, video)](https://www.youtube.com/watch?v=s8p8ukTyA2I) — the simulation with a heap and a queue, step by step

## Day 43: Two heaps
Goal: Keep a running median and choose the best affordable option.
Time: 135 minutes
### Learn
- **Median from two halves** — Numbers arrive one by one, and after each one you want the median. Sorting again every time is slow. So keep two halves: the smaller numbers in a max-heap, and the larger numbers in a min-heap. Then the middle of the sorted order is always on top.
  Word: stream — data that arrives one item at a time, without a known end
  ```
      smaller half         larger half
      1   2   [5]    |    [8]   9
               ^           ^
        top of the        top of the
        max-heap          min-heap
  ```
  - The sizes differ by at most one. Here the smaller half has one more, so its top is the median: 5
  - If both halves have the same size, take the average of both tops. With a 10 added, that is (5 + 8) / 2 = 6.5
  - Adding a number is O(log n), and reading the median is O(1)
  Learn: [Find Median From Data Stream, explained (NeetCode)](https://neetcode.io/solutions/find-median-from-data-stream) — read "Intuition" and "Algorithm" under "2. Heap". It chooses the heap with a comparison; today's pattern needs none
  Done: you can write down both halves after each of the numbers 5, 2, 8, 1.
- **Unlock, then choose** — Some options are not open yet. In problem 502, a project needs some starting money, its capital. You only need to have it; you don't spend it. So sort the projects by the capital they need. Put every project you can afford into a max-heap of profits, and take the best one.
  Word: capital — the money you have, or the money a project asks you to have
  - Example: you have 1. The projects are A (needs 0, profit 2), B (needs 1, profit 3) and C (needs 4, profit 9). You may do two
  - A and B are open. B has the larger profit, so now you have 1 + 3 = 4
  - That opens C. Now the heap holds the profits 2 and 9. Take 9, and you have 13
  - The idea to remember: sort by when something opens, and heap by how good it is. It also works for tasks that open at a certain time
  Learn: [IPO, explained (NeetCode)](https://neetcode.io/solutions/ipo) — read "Intuition" and "Algorithm" under "3. Sorting + Max-Heap"
  Done: you can say why a project, once it is open, never closes again.
- **Follow-ups** — After problem 295, interviewers like to ask: "What if all numbers are between 0 and 100?" or "What if the stream is huge?" Two heaps store every number. Often you can use much less memory. Offer these ideas before they ask.
  - Numbers from 0 to 100: keep 101 counters, one per value. To find the median, add up the counters from the left until you reach the middle. That is at most 101 steps, no matter how many numbers came
  - If 99% are between 0 and 100: add two more counters, for "below 0" and "above 100". The middle is still inside the range, so you need not store the others
  - A huge stream with any numbers: accept an answer that is nearly right. A method called t-digest groups close numbers, and stores only the average and the count of each group
  Learn: [Find Median from Data Stream (AlgoMaster)](https://algomaster.io/learn/dsa/find-median-from-data-stream) — read "Approach 3: Bucket Counts (Bounded Value Range)", without the code
  Done: you can find the median of 5, 2, 8, 1 with counters, and explain the 99% case aloud.
### Pattern
```python
import heapq

class MedianFinder:
    def __init__(self):
        self.small = []                          # max-heap, so it holds negative numbers
        self.large = []                          # min-heap

    def addNum(self, x):
        heapq.heappush(self.small, -x)           # 1. into the smaller half
        biggest = -heapq.heappop(self.small)
        heapq.heappush(self.large, biggest)      # 2. its largest goes to the larger half
        if len(self.large) > len(self.small):    # 3. the larger half may not be bigger
            heapq.heappush(self.small, -heapq.heappop(self.large))

    def findMedian(self):
        if len(self.small) > len(self.large):
            return -self.small[0]                # odd count: one number in the middle
        return (-self.small[0] + self.large[0]) / 2
```
**The idea:** every new number goes through both heaps. In step 2, the largest number of the smaller half moves over. So you never have to compare the new number with anything yourself. Step 3 only repairs the sizes: both halves are equal, or `small` has one more.

Here the numbers 5, 2, 8 and 1 arrive. The table shows the real values in sorted order, without the minus signs:

| x | After step 1, small is | Step 2 moves | Step 3 | small | large | Median |
|---|---|---|---|---|---|---|
| 5 | 5 | 5 | moves 5 back | 5 | empty | 5 |
| 2 | 2, 5 | 5 | nothing | 2 | 5 | 3.5 |
| 8 | 2, 8 | 8 | moves 5 back | 2, 5 | 8 | 5 |
| 1 | 1, 2, 5 | 5 | nothing | 1, 2 | 5, 8 | 3.5 |

Look at the 8. After step 2, `large` holds 5 and 8, which is one too many. The smallest of them, 5, goes back.

Inside `self.small`, the last row is the list `[-2, -1]`. So its top is -2, and the real value is 2. Each number causes at most 3 pushes and 2 pops, so `addNum` is O(log n).
### Solve
- 295 — Write today's pattern from memory. Then explain aloud why each number goes through both heaps. Test a single number, equal numbers and negative numbers.
  Asks: write a class with two methods. `addNum` takes a number, and `findMedian` returns the median of all numbers so far. After 5, 2, 8 and 1 it returns 3.5.
- 502 — Sort the projects by capital, and keep the profits of the open ones in a max-heap. Use one pointer for the next project that is still closed. What do you do if nothing is open, or if fewer than k projects exist?
  Asks: you start with w money and may do at most k projects, each once. A project adds its profit to your money. How much can you have at the end? With k = 2, w = 1, profits `[2, 3, 9]` and capital `[0, 1, 4]`, the answer is 13.
- redo 23 — The version with a heap, in 15 minutes, with an empty file and no notes. Which three parts does each item in the heap have, and why the middle one? Test an empty list among the others.
  Asks: merge k sorted linked lists into one sorted list. `[[2, 6], [], [1, 3]]` gives `[1, 2, 3, 6]`.
### Prove
- Q: How would you find the median of a sliding window?
  A: Use the same two heaps. The problem is the number that leaves the window, because a heap cannot remove it from the middle. So delete it later: write in a dictionary that it is gone, and throw it away only when it reaches the top of its heap. Count the real sizes of both halves yourself, because `len` also counts the dead numbers. Instead, you can keep the window in a sorted list, for example with `SortedList` from the package sortedcontainers. Then each step is about O(log k) for a window of size k.
- Q: Why push through one heap and then the other in addNum?
  A: It makes sure that no number in the smaller half is larger than a number in the larger half. You need no comparison and no special cases. If you only push into `small` and repair the sizes, it goes wrong: for 1, 2, 9, the smaller half can hold 1 and 9 while the larger half holds 2. Then the median comes out as 9 and not as 2. The last step of `addNum` only repairs the sizes.
### Read
- [Find Median from Data Stream, Leetcode 295 (NeetCode, video)](https://www.youtube.com/watch?v=itmhHWaHupI) — both heaps, drawn step by step
- [t-digest (Redis docs)](https://redis.io/docs/latest/develop/data-types/probabilistic/t-digest/) — read "What is t-digest?" and "Use cases", to see where companies use it
- [Sliding Window Median, explained (NeetCode)](https://neetcode.io/solutions/sliding-window-median) — optional and harder: read "2. Two Heaps", for the first question above

## Day 44: Intervals
Goal: Merge, insert and remove overlapping intervals confidently.
Time: 105 minutes
### Learn
- **Overlap test** — An interval has a start and an end, such as a meeting from 1 to 4: `[1, 4]`. Two intervals overlap if they share some time. That is true when each starts before the other one ends.
  ```
  1 2 3 4 5 6
  |-----|            a = [1, 4]
      |-----|        b = [3, 6]    overlaps with a
          |-|        c = [5, 6]    does not overlap with a
  ```
  - In code: `a[0] <= b[1] and b[0] <= a[1]`. For a and b: 1 <= 6 and 3 <= 4, so True. For a and c: 1 <= 6, but 5 <= 4 is False
  - It also works if one interval lies inside the other
  - `[1, 2]` and `[2, 3]` only touch. In problems 56 and 57 that counts as an overlap, in 435 it does not. Then write `<`, not `<=`
  - So always ask the interviewer whether touching counts
  Learn: [Intervals cheatsheet (Tech Interview Handbook)](https://www.techinterviewhandbook.org/algorithms/interval/) — read "Corner cases" and "Techniques". Its test uses `<`
  Done: you can draw all the ways two intervals can lie, and say for each what the test gives.
- **Sort by start to merge, by end to choose** — Almost every interval problem starts with sorting. To merge overlapping intervals, sort by start: then the ones that belong together are neighbours. To keep as many intervals as possible without an overlap, sort by END: the one that ends first leaves the most room.
  ```
  1 2 3 4 5 6 7 8 9
  |---------------|      [1, 9]    starts first, but blocks all others
    |-|                  [2, 3]
        |---|            [4, 6]
            |---|        [6, 8]
  ```
  - Sorted by start, you take `[1, 9]` first, and nothing else fits: you keep 1
  - Sorted by end, you take `[2, 3]`, `[4, 6]` and `[6, 8]`: you keep 3. Here touching is allowed
  - Always taking the one that ends first is greedy. The first Prove question shows why it is right
  Learn: [Intervals Overview (Hello Interview)](https://www.hellointerview.com/learn/code/intervals/overview) — read from "Sorting by Start Time" to "Non-Overlapping Intervals", and play the animations
  Done: you can draw three intervals where sorting by start keeps fewer than sorting by end.
- **Three phases for insert** — In problem 57, the intervals are already sorted and do not overlap, and you add one new interval. So you don't sort. Go through the list once, in three phases: before the new one, overlapping with it, and after it.
  - Example: add `[4, 6]` to `[1, 2]`, `[3, 5]`, `[6, 7]`, `[9, 10]`
  - Phase 1, copy all that end before the new one starts: `[1, 2]`
  - Phase 2, join all that overlap: take the smaller start and the larger end. With `[3, 5]`, the new one grows to `[3, 6]`. With `[6, 7]`, it grows to `[3, 7]`. Then add it to the result
  - Phase 3, copy the rest: `[9, 10]`
  - Each interval is handled once, so this is O(n). Sorting again would take O(n log n)
  Learn: [Insert Interval (Hello Interview)](https://www.hellointerview.com/learn/code/intervals/insert-interval) — read "Explanation" with its three phases
  Done: you can name the condition that ends phase 1, and the one that ends phase 2.
### Pattern
```python
def merge(intervals):
    intervals.sort()                             # by start
    merged = []
    for start, end in intervals:
        if merged and start <= merged[-1][1]:    # it starts before the last one ends
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])          # there is a gap, so a new group starts
    return merged
```
**The idea:** go through the intervals in the order of their starts. Each one either makes the last interval of the result longer, or it starts a new one. `merged[-1]` is this last interval, and `merged[-1][1]` is its end.

With `intervals = [[1, 4], [2, 3], [8, 9], [3, 6]]`, sorting gives `[1, 4]`, `[2, 3]`, `[3, 6]`, `[8, 9]`:

| Interval | Compare its start with the last end | What happens | merged |
|---|---|---|---|
| `[1, 4]` | merged is empty | add it | `[1, 4]` |
| `[2, 3]` | 2 <= 4 | the end becomes max(4, 3) = 4 | `[1, 4]` |
| `[3, 6]` | 3 <= 4 | the end becomes max(4, 6) = 6 | `[1, 6]` |
| `[8, 9]` | 8 > 6 | add it | `[1, 6]`, `[8, 9]` |

Look at the second row. `[2, 3]` lies completely inside `[1, 4]`. Without `max`, the end would go back from 4 to 3. This is the most common mistake in this problem.

Why is it enough to compare with the last interval only? Because of the sorting. All earlier groups ended before the last group started, and the next interval starts even later.

Sorting takes O(n log n), and the loop takes O(n). So the total is O(n log n).
### Solve
- 56 — Write today's pattern from memory. Test one interval that lies completely inside another, two that only touch, and a list with a single interval.
  Asks: join all intervals that overlap or touch, and return the result. `[[1, 10], [2, 3], [10, 12]]` gives `[[1, 12]]`.
- 57 — Use the three phases, and no sorting. Write down both conditions before you code. Test an empty list, a new interval before all others, and one after all others.
  Asks: add one interval to a sorted list without overlaps, and join where you must. `[[1, 2], [3, 5], [6, 7], [9, 10]]` and `[4, 6]` give `[[1, 2], [3, 7], [9, 10]]`.
- 435 — It is easier to count the intervals you KEEP. Sort by end, and remember the end of the last one you kept. The answer is the total minus the number you kept.
  Asks: how many intervals must you remove, at least, so that no two overlap? Touching is fine here. `[[1, 4], [2, 3], [3, 6]]` gives 1: remove `[1, 4]`.
### Prove
- Q: Prove that choosing the earliest end is optimal.
  A: Take any best solution, and look at its first interval. The others start only after it ends. Swap it for the interval that ends first of all. That one ends at the same time or earlier, so it cannot overlap with the others either. The number of intervals stays the same, so this is still a best solution. Now look at everything that starts after this end, and do the same again. Step by step, you turn the best solution into ours, and it never gets smaller. This kind of proof is called an exchange argument.
- Q: How would you handle intervals that arrive one at a time?
  A: Keep a sorted list of intervals that do not overlap. When a new one arrives, find its place by binary search on the starts, and join it with its neighbours if they overlap. Binary search is fast, but inserting into a Python list moves the items behind it, so each step is O(n). A balanced search tree finds and inserts in O(log n). Joining can remove several intervals, but each one is removed only once, so that stays cheap on average.
### Read
- [Algorithms by Jeff Erickson: Greedy Algorithms (free chapter, PDF)](https://jeffe.cs.illinois.edu/teaching/algorithms/book/04-greedy.pdf) — read only the section about scheduling classes: the same exchange argument, with courses at a university
- [Non-Overlapping Intervals, Leetcode 435 (NeetCode, video)](https://www.youtube.com/watch?v=nONCGxWoUfM) — after your own try

## Day 45: Sweep line
Goal: Answer "how many at the same time?" by sorting events.
Time: 105 minutes
### Learn
- **Turn intervals into events** — How many meeting rooms do you need? As many as there are meetings at the same moment. So move through time from left to right, and count: +1 when a meeting starts, and -1 when one ends. The largest count is the answer.
  Word: event — here, a start or an end
  Word: sweep line — this method. Picture a vertical line that moves over the drawing
  ```
  1 2 3 4 5 6
  |-----|            A = [1, 4]
    |-----|          B = [2, 5]
        |---|        C = [4, 6]
  1 2 2 2 1 0        meetings that are running
  ```
  - Only starts and ends change the count. So you only need a sorted list of events
  - The most is 2, so 2 rooms are enough
  - A tie: at time 4, A ends and C starts. If the end comes first, both can use the same room. Tuples do this for you, because `(4, -1)` is smaller than `(4, 1)`
  Learn: [Meeting Rooms II, explained (NeetCode)](https://neetcode.io/solutions/meeting-rooms-ii) — read "Intuition" and "Algorithm" under "2. Sweep Line Algorithm"
  Done: you can draw three meetings, write the sorted events, and find the largest count.
- **Heap of end times** — Counting does not tell you WHICH room a meeting gets. For that, sort the meetings by start, and keep the end time of every room in a min-heap. On top is the room that is free first. If it is free in time, use it again. Otherwise, open a new room.
  - With the meetings from above: A gets room 1, so the heap holds the end time 4. B starts at 2, before 4, and gets room 2
  - C starts at 4. The top of the heap is 4, so room 1 is free again, and C gets it
  - You look only at the top. If even this room is still in use, all others are too
  - To know the room, push pairs: (end time, number of the room)
  - Each meeting costs at most one push and one pop, so the total is O(n log n)
  Learn: [Meeting Rooms II, explained (NeetCode)](https://neetcode.io/solutions/meeting-rooms-ii) — read "Intuition" and "Algorithm" under "1. Min Heap"
  Done: you can write down the heap after each of the three meetings.
- **Two lists at once** — You have the free times of two people, and you want the times when both are free. Each list is sorted and has no overlaps. Use one pointer per list, and compare the two intervals they point to.
  Word: intersection — the part that two intervals share
  ```
  1 2 3 4 5 6 7 8 9 10
  |-------|     |---|        first:  [1, 5], [8, 10]
    |-| |---------|          second: [2, 3], [4, 9]
    |-| |-|     |-|          both:   [2, 3], [4, 5], [8, 9]
  ```
  - The shared part goes from the larger start to the smaller end. For `[1, 5]` and `[4, 9]`, that is 4 to 5
  - If the larger start is after the smaller end, they share nothing
  - Then move the pointer whose interval ends first. It cannot meet anything else, because the next interval in the other list starts even later
  - Each step finishes one interval, so this is O(n + m) for lists with n and m intervals
  Learn: [Interval List Intersections, explained (NeetCode)](https://neetcode.io/solutions/interval-list-intersections) — read "Intuition" and "Algorithm" under "3. Two Pointers"
  Done: you can follow both pointers through the drawing, and say which one moves at each step.
### Pattern
```python
def max_concurrent(intervals):       # how many intervals are active at the same time?
    events = []
    for start, end in intervals:
        events.append((start, 1))
        events.append((end, -1))
    events.sort()                    # by time. At equal times, -1 comes before 1
    active = 0
    best = 0
    for time, change in events:
        active += change
        best = max(best, active)
    return best
```
**The idea:** forget which start belongs to which end. For the count, you only need to know when it goes up and when it goes down.

With `intervals = [[1, 4], [2, 5], [4, 6]]`, there are six events:

| time | change | active | best | What happened |
|---|---|---|---|---|
| 1 | +1 | 1 | 1 | A starts |
| 2 | +1 | 2 | 2 | B starts |
| 4 | -1 | 1 | 2 | A ends |
| 4 | +1 | 2 | 2 | C starts |
| 5 | -1 | 1 | 2 | B ends |
| 6 | -1 | 0 | 2 | C ends |

The result is 2. Now look at the two rows with time 4. Here a meeting no longer needs its room at its end time. People write this as [4, 6), and call it half-open: the start belongs to the interval, and the end does not.

What if the end still counts, as in problem 2406? Then A and C are both active at time 4, and the answer is 3. So at equal times, the starts must come first. With whole numbers there is a simpler way: use `end + 1` instead of `end`, and keep the rest.

Sorting the 2n events takes O(n log n). The loop is O(n).
### Solve
- 452 — One arrow bursts a whole group, if all balloons of the group share a point. Sort by end, as on day 44, and shoot at the end of the first balloon. Which balloons are gone then? Here touching counts.
  Asks: balloons are intervals on a line. An arrow at position x bursts every balloon with start <= x <= end. How many arrows do you need, at least? `[[1, 4], [3, 6], [7, 9]]` gives 2.
- 2406 — This is the free version of problem 253, Meeting Rooms II, which needs a paid account. Use today's pattern, but be careful: here the end belongs to the interval. Then solve it again with a heap.
  Asks: split the intervals into groups, so that no two in a group overlap, and touching counts as overlapping. What is the smallest number of groups? `[[1, 4], [2, 5], [4, 6]]` gives 3.
- 986 — Two pointers over two lists. Write down first how you calculate the shared part, and when it is empty. Test an empty list, and two intervals that share only one point.
  Asks: return all parts that two sorted lists of intervals share. `[[1, 5], [8, 10]]` and `[[2, 3], [4, 9]]` give `[[2, 3], [4, 5], [8, 9]]`.
### Prove
- Q: Events or a heap for meeting rooms: which one?
  A: Both are O(n log n), because both need sorting. Events are shorter, and they are enough if you only want the number of rooms. Use the heap if you must say which meeting gets which room. The heap also works when meetings come in one at a time, in the order of their starts. The sweep needs all events before it can sort them.
- Q: How do inclusive ends change the sweep?
  A: Inclusive means that the end still belongs to the interval. So an interval is still active at its end time, and another one that starts at this moment overlaps with it. At equal times you must handle the starts before the ends. If the times are whole numbers, you can also write the end event at `end + 1`. Then the normal order is right again.
### Read
- [Meeting Rooms II, Leetcode 253 (NeetCode, video)](https://www.youtube.com/watch?v=FdzJmTCVyJU) — the same problem, explained in a video
- [Search for a pair of intersecting segments (cp-algorithms)](https://cp-algorithms.com/geometry/intersecting_segments.html) — optional and harder: the sweep line in two dimensions. Read only "Algorithm"

## Day 46: Tries
Goal: Build a prefix tree and search it with wildcards.
Time: 105 minutes
### Learn
- **What a trie shares** — You type "ca" into your phone, and it suggests "car" and "cat". To find such words quickly, store them in a tree with one letter per step. Words with the same beginning share the same way down from the root. Such a tree is called a trie, and most people say "try".
  ```
          (root)
          /    \
         c      d         The words: car, cart, cat, dog
         |      |         A * means: a word ends here
         a      o
        / \     |
       r*  t*   g*
       |
       t*
  ```
  - The four words have 13 letters, but the tree needs only 8 nodes, because "ca" is stored once
  - To find "cart", take 4 steps: c, a, r, t. So insert and search cost O(length of the word), no matter how many words are stored
  - In each node, use a dictionary from a letter to the next node. A list with 26 places is a bit faster, but most places stay empty
  Learn: [Trie Overview (Hello Interview)](https://www.hellointerview.com/learn/code/trie/overview) — read "Basics", "Search" and "Insertion", and play both animations
  Done: you can draw the trie for "to", "ten", "tea", "in" and count its nodes: 7.
- **End marker** — In the tree above, you can walk to c, a. But "ca" is not a word; it is only the beginning of one. The tree must know the difference. So mark every node where a word ends.
  - Without this mark, you cannot tell whether "app" was stored, or only "apple"
  - `search("ca")` asks: does the way exist, AND is there a mark at its end? `startsWith("ca")` only asks: does the way exist?
  - A yes-or-no flag is enough. But it is better to store the whole word as the mark. Then, when you reach it, you know the word at once. You need this tomorrow
  Learn: [Implement Trie, explained (NeetCode)](https://neetcode.io/solutions/implement-trie-prefix-tree) — read "Common Pitfalls", and above all "Confusing search and startsWith"
  Done: you can say what `search` and `startsWith` return for "car", "ca" and "cow" in the tree above.
- **Wildcards mean branching** — In problem 211, a dot stands for any letter, so "c.t" finds "cat". For a normal letter, there is one way down. For a dot, you must try every child. So the search becomes a depth-first search, as in any other tree.
  Word: wildcard — a sign that stands for any letter
  - Write a helper that gets a node and a position in the word. At the end of the word, check the mark
  - In the tree above, "..g" first tries c and then a, which has no child g. Then it tries d, o and g, and finds "dog"
  - The worst case is 26 ways for each dot: with 3 dots, 26 × 26 × 26 = 17,576 ways
  - But you never visit more nodes than the trie has. Say both facts when the interviewer asks for the cost
  Learn: [Design Add and Search Words (AlgoMaster)](https://algomaster.io/learn/dsa/design-add-and-search-words-data-structure) — read "Approach 2: Trie with DFS for Wildcards" down to the code
  Done: you can follow "ca." and "...." through the tree by hand.
### Pattern
```python
class Trie:
    def __init__(self):
        self.root = {}                    # a node is a dictionary: letter -> next node

    def insert(self, word):
        node = self.root
        for ch in word:
            if ch not in node:
                node[ch] = {}             # build the missing node
            node = node[ch]               # go one step down
        node["$"] = word                  # the end marker holds the whole word

    def _walk(self, text):                # the node at the end of this way, or None
        node = self.root
        for ch in text:
            if ch not in node:
                return None
            node = node[ch]
        return node

    def search(self, word):
        node = self._walk(word)
        return node is not None and "$" in node

    def startsWith(self, prefix):
        return self._walk(prefix) is not None
```
**The idea:** the variable `node` starts at the root, and goes one step down for each letter. Insert builds what is missing. Search gives up when something is missing. The sign `$` cannot be mixed up with a letter, because the words have only the letters a to z.

Insert "an", "and" and "at". This is how `self.root` grows:

| After | self.root |
|---|---|
| `insert("an")` | `{"a": {"n": {"$": "an"}}}` |
| `insert("and")` | `{"a": {"n": {"$": "an", "d": {"$": "and"}}}}` |
| `insert("at")` | `{"a": {"n": {"$": "an", "d": {"$": "and"}}, "t": {"$": "at"}}}` |

"and" finds the nodes for a and n already there, so it builds only the d. "at" shares only the a.

Now ask for some texts:

| Text | Where the walk ends | search | startsWith |
|---|---|---|---|
| "an" | at n, with a `$` | True | True |
| "a" | at a, without a `$` | False | True |
| "ant" | n has no child t, so `_walk` returns None | False | False |

How can `node = node[ch]` change the tree, if `node` is only a local variable? It points to a dictionary that is already part of the tree. So `node[ch] = {}` changes the tree itself. It is the same with the nodes of a linked list.

Each method takes one step per letter, so it is O(L) for a text with L letters. The memory is at most one node for each letter you insert.
### Solve
- 208 — Write it with dictionaries, as in the pattern. Then write it again with a class `TrieNode` that has `children` and `is_end`. Interviewers see both versions often.
  Asks: write a class with `insert`, `search` and `startsWith`. After `insert("apple")`, `search("app")` gives False, and `startsWith("app")` gives True.
- 211 — Use a DFS for the dot. Pass the position in the word to the next call, not a shorter copy of the word, because a slice copies letters every time. In your loop over the children, be careful with the end marker: it is not a child.
  Asks: write a class that stores words, and finds them again. In a search, a dot matches any single letter. After you add "cat" and "dog", "c.t" and "..." give True, and ".." gives False.
- 648 — Put the roots into a trie. Then walk through the trie with each word of the sentence. Why can you stop at the first end marker? What do you do when the walk breaks off?
  Asks: you get some short roots and a sentence. Replace each word with the shortest root that it starts with. The roots "un", "care", "car" and the sentence "careful undo box" give "car un box".
### Prove
- Q: Trie or hash set: when is the trie better?
  A: When you need prefixes. Examples are suggestions while somebody types, all words that start with "ca", or stopping early because no word can match any more. A hash set knows only whole words, so for a prefix you would have to check every word. If you only ask whether an exact word is there, take the hash set: it is simpler and needs less memory.
- Q: How do you cut down the memory of a trie?
  A: Many nodes have only one child. You can join such a chain into one step that holds several letters. For "team" and "test", one step is "te", and then "am" and "st" follow. This is called a radix tree. You can also let words share their endings, such as "ing"; such a structure is called a DAWG. If the words never change, a sorted list is the simplest way: binary search finds the first word with a prefix, and all others stand right behind it.
### Read
- [Trie Visualization (University of San Francisco)](https://www.cs.usfca.edu/~galles/visualization/Trie.html) — insert your own words, and watch the nodes appear
- [Implement Trie, Leetcode 208 (NeetCode, video)](https://www.youtube.com/watch?v=oobqoCJlHA0) — the version with a node class
- [Trie (Wikipedia)](https://en.wikipedia.org/wiki/Trie) — optional and harder: "Compressed tries" and "Applications" show more kinds of tries, and what they are used for

## Day 47: Tries with search and bits
Goal: Combine a trie with grid search and with binary digits.
Time: 110 minutes
### Learn
- **Search all words at once** — Problem 212 gives you a grid of letters and a list of words. You may start at any cell, and then step down, up, right or left, but never use a cell twice for the same word. Which of the words can you find in this way?
  - One step at a time: mark the cell as used, try all four neighbours, and remove the mark when you come back. That is the backtracking from day 37
  - One search per word repeats a lot of work. "card", "care" and "cart" all walk c, a, r again. With 144 cells and 30,000 words, you start 4,320,000 times
  - So put all words into a trie, and walk through the grid and the trie together. Each step goes to a neighbour cell, and to the child with its letter
  - If there is no such child, no word has this beginning. Turn back at once. Now there are only 144 starts
  Learn: [Word Search II, explained (NeetCode)](https://neetcode.io/solutions/word-search-ii) — read "Intuition" and "Algorithm" under "2. Backtracking (Trie + Hash Set)"
  Done: you can say, for any cell, which two things must be true before you step on it.
- **Prune found words** — Once you have found a word, you don't need to look for it again. So take it out of the trie while you search. The trie gets smaller and smaller, and later walks stop earlier.
  Word: prune — cut off the parts of a tree that cannot help any more
  - After finding a word, remove its end marker. Otherwise, a second way to the same word reports it twice
  - When you step back from a node, look at it. Has it no children and no marker left? Then delete it from its parent
  - Example: a grid with 6 rows and 6 columns, only the letter a, and the one word "aaaaaaaa". Without pruning, the search makes 121,276 calls. With it, 59
  - In interviews and on LeetCode, this small change often decides between too slow and fast enough
  Learn: [Word Search II, explained (NeetCode)](https://neetcode.io/solutions/word-search-ii) — read "Common Pitfalls". The page counts the words below each node. Today's pattern only checks whether a node is empty
  Done: you can show in today's pattern which line does the first point, and which two lines do the second.
- **Binary trie** — A trie can also store numbers, if you write them with the digits 0 and 1. That helps in problem 421: find the two numbers with the largest XOR.
  Word: bit — one of these digits. From the right, they are worth 1, 2, 4, 8 and so on
  Word: XOR — compare bit by bit: different bits give 1, equal bits give 0. In Python: `^`
  ```
      5  =  101  =  4 + 1
      3  =  011  =  2 + 1
  5 ^ 3  =  110  =  4 + 2  =  6
  ```
  - Store each number as a way of 32 steps, from the highest bit down to the lowest
  - Then walk through the trie with each number. Try the opposite bit first, because different bits give a 1
  - Start with the highest bit: it is worth more than all lower bits together. 4 is more than 2 + 1
  - The cost is O(32 × n)
  Learn: [Maximum XOR, explained (NeetCode)](https://neetcode.io/solutions/maximum-xor-of-two-numbers-in-an-array) — first read the short part about bits under today's pattern. Then read "Intuition" and "Algorithm" under "2. Binary Trie"
  Done: you can calculate 6 ^ 3 by hand, and get 5.
### Pattern
```python
# Part 1: find many words in a grid
#     c a       Words: "cat" and "car"
#     r t
def find_words(board, words):
    root = {}
    for word in words:                            # the trie from day 46
        node = root
        for ch in word:
            if ch not in node:
                node[ch] = {}
            node = node[ch]
        node["$"] = word

    rows, cols = len(board), len(board[0])
    found = []

    def dfs(r, c, parent):                        # parent: the trie node before this letter
        ch = board[r][c]
        if ch not in parent:
            return                                # no word goes on like this
        node = parent[ch]
        if "$" in node:
            found.append(node.pop("$"))           # report the word, and remove its marker
        board[r][c] = "."                         # mark as used: no word contains a dot
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < rows and 0 <= nc < cols:
                dfs(nr, nc, node)
        board[r][c] = ch                          # undo the mark
        if not node:                              # nothing left below this node
            del parent[ch]

    for r in range(rows):
        for c in range(cols):
            dfs(r, c, root)
    return found

# Part 2: the largest XOR of two numbers
#        (root)            The trie for 3, 5 and 6,
#        /    \            with 3 bits for each number
#       0      1
#       |     / \
#       1    0   1
#       |    |   |
#       1    1   0
#       3    5   6
def max_xor(nums, bits=32):
    root = {}
    for x in nums:                                # store each number, highest bit first
        node = root
        for i in range(bits - 1, -1, -1):
            bit = (x >> i) & 1
            if bit not in node:
                node[bit] = {}
            node = node[bit]

    best = 0
    for x in nums:                                # find the best partner for x
        node = root
        result = 0
        for i in range(bits - 1, -1, -1):
            bit = (x >> i) & 1
            if 1 - bit in node:                   # some number has the opposite bit here
                result += 2 ** i
                node = node[1 - bit]
            else:
                node = node[bit]
        best = max(best, result)
    return best
```
**The idea of part 1:** you stand in the grid and in the trie at the same time. `dfs(r, c, parent)` asks: can the letter in this cell come next?

Take the grid and the two words from the top of the code. There are 10 calls:

| Call | Cell | What happens |
|---|---|---|
| 1 | c | the root has a child c: go in, and mark the cell |
| 2 | r, below c | node c has no child r: leave |
| 3 | a, right of c | node c has a child a: go in, and mark the cell |
| 4 | t, below a | node a has a child t, with a marker: "cat" is found. Remove the marker |
| 5 and 6 | the neighbours of t | a is a dot now, and node t has no child r: leave both |
| | back from t | node t is empty: delete it. Node a still has the child r |
| 7 | c, left of a | it is a dot now: leave |
| 8 to 10 | start at a, r and t | the root has only the child c: leave at once |

The result is `["cat"]`. "car" is not in the grid, because a and r are not neighbours.

**Bits in one minute:** part 2 reads one bit of a number with `(x >> i) & 1`. The bit at the right end has the number i = 0.

- `x >> i` drops the last i bits
- `&` compares two numbers bit by bit, and gives 1 only where both have a 1. The number 1 has only its last bit. So `x & 1` is the last bit of x

For x = 5, which is 101:

| i | `5 >> i` | the same in bits | `(5 >> i) & 1` |
|---|---|---|---|
| 2 | 1 | 1 | 1 |
| 1 | 2 | 10 | 0 |
| 0 | 5 | 101 | 1 |

From top to bottom, the last column is 1, 0, 1: the bits of 5.

**The idea of part 2:** look for a partner that differs as early as possible. With `max_xor([3, 5, 6], bits=3)`, the numbers are 011, 101 and 110. You see their trie in the code, above part 2. Walk through it with x = 3, which is 011:

| i | bit of 3 | You want | Is it there? | result |
|---|---|---|---|---|
| 2 | 0 | 1 | yes, go to 1 | 4 |
| 1 | 1 | 0 | yes, go to 0 | 4 + 2 = 6 |
| 0 | 1 | 0 | no, only a 1 is there | 6 |

You arrived at 5, and 3 ^ 5 = 6. Starting with 5 also gives 6, and starting with 6 gives 5. So the answer is 6. You learn more about bits on day 87.
### Solve
- 212 — Hard. Write part 1 from memory. Submit it first without the two lines that delete empty nodes, and then with them. Compare the times. Keep the line that removes the marker in both versions.
  Asks: which of the words can you find in the grid, going from cell to cell and never using a cell twice in one word? The grid `[["c", "a"], ["r", "t"]]` and the words "cat" and "car" give `["cat"]`.
- 421 — First use the binary trie, as in part 2, and go from i = 31 down to 0. Then solve it without a trie. For each i, put `x >> i` of all numbers into a set, and ask whether two of them can give a 1 at this bit. This helps: if `a ^ b` is c, then `a ^ c` is b.
  Asks: return the largest XOR of any two numbers in the list. `[3, 5, 6]` gives 6, because 3 ^ 5 = 6.
### Prove
- Q: What is the cost of Word Search II?
  A: Building the trie takes one step for each letter of all words. For the search, you can start at every cell. The first step has at most 4 directions, and each later step at most 3, because you never go straight back. So it is at most cells × 4 × 3^(L - 1), where L is the length of the longest word. That is the worst case. In practice the trie stops most walks after a few letters, and pruning makes it faster still.
- Q: Why go from the highest bit in maximum XOR?
  A: Because one high bit is worth more than all lower bits together. Bit 3 is worth 8, and the bits below it are worth at most 4 + 2 + 1 = 7. So if you can get a 1 at a high bit, take it, whatever happens below. You never have to go back and try the other way. That is why the greedy choice is correct here.
### Read
- [Bitwise Operations with Python (University of Vermont)](https://www.uvm.edu/~cbcafier/cs2210/content/03_bits_bytes_words/bitwise_ops_python.html) — more small examples, if bits are new for you
- [Word Search II, Leetcode 212 (NeetCode, video)](https://www.youtube.com/watch?v=asbcE9mZz_U) — the trie and the grid, drawn step by step
- [Aho-Corasick (cp-algorithms)](https://cp-algorithms.com/string/aho_corasick.html) — optional and hard: a trie that finds many words in a long text in one pass

## Day 48: Review and mock interview 3
Goal: Solve any tree problem by stating "returns" and "records" first.
Time: 105 minutes
### Learn
- **One-sentence contracts** — A tree solution is easy to forget, but its contract is short. Today you write it for ten solved problems: what does the helper return, and what does it record? If you know this, you can write the code again.
  - Today's order: 30 minutes for this, 10 for the next topic, then 124 (15 minutes), 297 (20) and 863 (25). The last 5 are for your error log and the Prove questions
  - Take 104, 226, 100, 110, 98, 112, 236, 437, 105 and 337, with closed notes and 3 minutes for each
  - Model 1, problem 543: returns the height of the subtree, and records the longest path that bends at this node
  - Model 2, problem 1448: returns the number of good nodes in the subtree, and records nothing. The largest value so far comes down from the parent
  - Then compare with your old solution: its `return` lines, and the line that changes the record
  Learn: [Passing Values Down and Helper Functions (Hello Interview)](https://www.hellointerview.com/learn/code/depth-first-search/global-variables) — if you got stuck: read the example with the good nodes, and "Global Variables"
  Done: you have ten sentences. If one is missing, solve that problem again this week.
- **Clean recursion under pressure** — Interviewers read your code while you write it. So it should be easy to follow, even when you are in a hurry. For tree problems, one shape is nearly always enough: an outer function, a helper inside it, and one variable for the record.
  - Look at the pattern of day 34. `best` lives inside `max_path_sum`, and the helper `gain` changes it with `nonlocal`
  - Don't put the record outside of all functions. LeetCode calls your function many times, and then the value of the last test is still there. The first test passes, and the second one fails
  - Names say what a value means: `left_gain`, not `l`. Call the helper `gain` or `height`, not `f`
  - Write the contract as a comment next to the helper. Say it aloud before you write the next line
  Learn: [Thinking Out Loud and Working With the Interviewer (Kinda Technical)](https://kindatechnical.com/technical-interview-preparation/whiteboard-interview-tips-how-to-think-out-loud) — read "Readable Code Under Time Pressure" and "Recovering From a Mistake Mid-Explanation"
  Done: you can write the empty shape for a tree problem in two minutes: outer function, record, helper, empty tree, both calls, return.
### Solve
- redo 124 — 15 minutes, with an empty file and no notes. Before you code, say both sentences aloud: what is returned, and what is recorded? Test a tree with one negative node. You pass if the first version you submit is right. If the time is up, stop, write one line in your error log, and repeat the problem in a week. These rules are for all three problems today.
  Asks: find the path with the largest sum of values, and return that sum. It may start and end at any node. `[-5, 4, 6]` gives 6: the node 6 alone is better than 4 - 5 + 6 = 5.
- redo 297 — 20 minutes for both directions. First decide on one format, and write the text for a tree with three nodes by hand. Then code. Test an empty tree, and a negative value.
  Asks: write two functions. One turns a tree into text, and the other turns this text back into the same tree. `[1, 2, 3, null, -4]` must come back as `[1, 2, 3, null, -4]`.
- 863 — New: this is your mock interview, 25 minutes, aloud, with your phone recording. Talk for 7 minutes, code for 13, and test for 5. Only one hint: the way to a node may also go UP. Open the Prove answers and the links below only after your try. Tomorrow, listen to the recording, and count the same two things as on day 30.
  Asks: you get a tree, one of its nodes as the target, and a number k. Return the values of all nodes that are exactly k steps away from the target, in any order. `[1, 2, 3, 4, 5, null, 6]` with target 2 and k = 1 gives 1, 4 and 5.
### Prove
- Q: How do you go up in a tree that has no parent pointers?
  A: Walk through the tree once with DFS, and store the parent of every node in a dictionary. Now you can go from each node to its left child, its right child and its parent. So the tree has become a graph: points with connections that work in both directions. You need a set of visited nodes, because otherwise you go up and come straight back down. Both take O(n) time and O(n) space. Graphs are the topic from day 53 on.
- Q: How do you choose between passing values down and returning them up?
  A: Ask where the information comes from. If a node needs to know something about its ancestors, pass it down as an argument: the allowed range in problem 98, or the sum so far in 437. If it needs to know something about its subtrees, let the children return it: the height in 110, or the best way down in 124. Some problems need both. In 1448, the largest value goes down, and the number of good nodes comes up.
### Read
- [All Nodes Distance K in Binary Tree, explained (NeetCode)](https://neetcode.io/solutions/all-nodes-distance-k-in-binary-tree) — only after your own try: read "Intuition", "Walkthrough" and "Common Pitfalls"
- [Tree cheatsheet (Tech Interview Handbook)](https://www.techinterviewhandbook.org/algorithms/tree/) — read "Corner cases" and "Common routines", as a last check before an interview

