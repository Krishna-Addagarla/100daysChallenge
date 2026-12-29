# Phase: Recursion, Trees, Heaps and Tries
Outcome: You trust recursion, and can say in one sentence what every tree function returns.

## Day 31: Recursion and divide and conquer
Goal: Write recursion by stating what the function promises, not by tracing every call.
Time: 130 minutes
### Learn
- **The contract** — Write one sentence: "f(x) returns ...". Then assume it works for smaller inputs and only write how to combine. Trace by hand once to believe it, then stop. Most people get stuck because they try to follow every call.
- **Recursion tree cost** — Merge sort does O(n) work on each of log n levels, giving n log n. `fib(n)` doubles its calls and is about 1.6^n. Draw the tree, sum the work per level, and add up. Stack depth is part of the space cost.
- **Merge as a tool** — The merge step can also count things: when an element of the right half goes first, it is smaller than everything left in the left half. This counts inversions in O(n log n) and returns on day 90.
### Pattern
```python
def merge_sort(a):
    if len(a) <= 1:
        return a
    mid = len(a) // 2
    left, right = merge_sort(a[:mid]), merge_sort(a[mid:])
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:               # <= keeps equal items in order (stable)
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
    return out + left[i:] + right[j:]
```
### Solve
- 50 — Halve the exponent. Handle negative n. Why not call the function twice?
- 912 — Write merge sort yourself, no built-in sort.
- redo 146 — LRU cache from memory, 20 minutes.
- 224 — Hard. Recurse on "(" and return on ")", sharing one index. Test `"-(2+3)"` and `"1-(-2)"`.
### Prove
- Q: What is a stable sort, and why does it matter?
  A: Equal items keep their original order. It lets you sort by a second key first and then by the main key. Python's sort is stable; a typical quicksort is not.
- Q: What is Python's recursion limit and how do you deal with it?
  A: 1000 frames by default. A skewed tree or long list can exceed it. Convert to an explicit stack, or raise it with `sys.setrecursionlimit`, though very deep recursion can still crash. On Python 3.13 `@lru_cache` functions may stop near depth 1000 anyway; use a dict memo there.
### Read
- [Algorithms by Jeff Erickson: Recursion (free chapter)](https://jeffe.cs.illinois.edu/teaching/algorithms/book/01-recursion.pdf)

## Day 32: Sorting and quickselect
Goal: Find the k-th element in O(n) on average and sort with custom rules.
Time: 110 minutes
### Learn
- **Quickselect** — Partition around a random pivot, then continue only on the side that contains position k. Work is n + n/2 + n/4..., about 2n on average. A fixed pivot on sorted data becomes O(n^2), and many equal values also hurt unless you partition three ways.
- **Custom order** — `key=` returns a value to compare; use a tuple for several rules and a minus sign for descending numbers. When order depends on pairs, as in largest number, use `functools.cmp_to_key` and compare `a+b` with `b+a`.
- **Below n log n** — Comparison sorting cannot beat n log n, since there are n! orders to tell apart. Counting sort beats it only because it does not compare: O(n + range). Use it when the range of values is small.
### Pattern
```python
import random

def kth_largest(nums, k):
    pivot = random.choice(nums)
    big   = [x for x in nums if x > pivot]
    equal = [x for x in nums if x == pivot]
    if k <= len(big):
        return kth_largest(big, k)
    if k <= len(big) + len(equal):
        return pivot
    small = [x for x in nums if x < pivot]
    return kth_largest(small, k - len(big) - len(equal))
```
### Solve
- 215 — Two ways now: sort and quickselect. Add the heap of size k on day 41, then compare all three.
- 148 — Merge sort on a linked list using day 27's split.
- 179 — Custom comparison. Test `[0,0]`.
### Prove
- Q: Quicksort or merge sort: how do you choose?
  A: Quicksort works in place and is fast in memory, but has an O(n^2) worst case and is not stable. Merge sort guarantees n log n and is stable, but needs O(n) extra space. It suits linked lists and data on disk.
- Q: What does Python's built-in sort use?
  A: A merge sort based on finding runs that are already sorted (Timsort, with newer versions using the Powersort merge order). It is stable, O(n log n) in the worst case and O(n) on nearly sorted data.
### Read
- [Python Sorting HOW TO](https://docs.python.org/3/howto/sorting.html)
- [VisuAlgo: Sorting](https://visualgo.net/en/sorting)

## Day 33: Binary trees and depth-first search
Goal: Solve tree problems by deciding what each node asks from its children.
Time: 95 minutes
### Learn
- **Three visiting orders** — Preorder handles the node before its children (copying), inorder between them (sorted order in a BST), postorder after them (when the node needs answers from children). Ask "do I need my children's answers first?" If so, it is postorder.
- **Base case is None** — Handling `if not node` keeps the code short. Checking for leaves instead causes bugs when a node has just one child. Decide what an empty tree returns: 0 for depth, True for "is same".
- **Cost** — DFS visits each node once: O(n) time. Space is the height h: log n if balanced, n if skewed. Always say O(h), then explain both cases.
### Pattern
```python
def max_depth(node):
    if not node:
        return 0
    return 1 + max(max_depth(node.left), max_depth(node.right))
```
### Solve
- 104 — Recursive, then iterative with a stack of (node, depth).
- 226 — Swap the children, then recurse.
- 100 — Two trees at once. List all the None cases first.
### Prove
- Q: DFS or BFS on a tree: what is the memory difference?
  A: DFS stores one path, O(height). BFS stores one level, which can be about n/2 nodes in a full tree. For a deep thin tree BFS is cheaper; for a wide balanced tree DFS is.
- Q: Which traversal deletes a tree safely in a language without garbage collection?
  A: Postorder, because both children are freed before their parent. Freeing the parent first would lose the pointers to the children.
### Read
- [VisuAlgo: Binary Search Tree](https://visualgo.net/en/bst)

## Day 34: Return one thing, record another
Goal: Solve diameter and maximum path sum, the most important tree pattern.
Time: 115 minutes
### Learn
- **Two different values** — What a node RETURNS to its parent (the best single branch) differs from what it RECORDS as an answer (left + node + right). A path that bends at this node cannot continue upward. Say both sentences before coding any tree problem of this type.
- **Drop negative branches** — In maximum path sum use `max(0, child)`: a branch that hurts is not taken. Start the answer at minus infinity or the root's value, never at 0, because all values may be negative.
- **Failing early** — In balanced tree, return -1 as "already unbalanced" and pass it straight up. This avoids recomputing height at every node, turning O(n^2) into O(n).
### Pattern
```python
def max_path_sum(root):
    best = float("-inf")
    def gain(node):                           # best path going DOWN from node
        nonlocal best
        if not node:
            return 0
        left, right = max(0, gain(node.left)), max(0, gain(node.right))
        best = max(best, node.val + left + right)   # path bending here
        return node.val + max(left, right)          # only one side can go up
    gain(root)
    return best
```
### Solve
- 543 — Diameter counts edges, not nodes.
- 110 — One pass with a failure signal.
- 124 — Hard, but only three lines away from diameter.
### Prove
- Q: Why not return left + node + right to the parent?
  A: A path may visit each node once and cannot split. If it uses both children, it has already turned at this node, so adding the parent would need a fork. The parent can extend only one side.
- Q: Why is the simple balanced check O(n^2) in the worst case?
  A: It calls height at every node, and height walks the whole subtree, so each node is counted once per ancestor: O(n log n) on a balanced tree, O(n^2) on a skewed tree if it keeps checking after a failure. Computing height and balance together visits each node once.
### Read
- [NeetCode practice list](https://neetcode.io/practice) — trees section

## Day 35: Breadth-first search on trees
Goal: Process a tree level by level.
Time: 95 minutes
### Learn
- **Freeze the level size** — `for _ in range(len(queue))` fixes how many nodes belong to this level before their children are added. The number is read once at the start of the loop. This single line is the whole pattern.
- **Always use deque** — `list.pop(0)` is O(n) and turns BFS into O(n^2). Use `collections.deque` with `popleft`. Measure both on 10^5 nodes once.
- **DFS can do levels too** — Pass the depth down and append to `levels[depth]`. For the right side view, visit right first and keep the first node seen at each depth. Offer both versions when asked for an alternative.
### Pattern
```python
from collections import deque

def level_order(root):
    out, queue = [], deque([root] if root else [])
    while queue:
        level = []
        for _ in range(len(queue)):
            node = queue.popleft()
            level.append(node.val)
            if node.left:  queue.append(node.left)
            if node.right: queue.append(node.right)
        out.append(level)
    return out
```
### Solve
- 102 — The template.
- 199 — BFS (last of each level) and DFS (right first).
- 103 — Reverse alternate levels. Do not reverse the queue itself.
### Prove
- Q: When is BFS clearly better than DFS on a tree?
  A: When the answer is near the root, such as minimum depth. BFS stops at the first leaf, while DFS may explore a very deep branch first.
- Q: What is the maximum size of the queue?
  A: The widest level. In a full binary tree the last level holds about n/2 nodes, so space is O(n).
### Read
- [collections.deque](https://docs.python.org/3/library/collections.html#collections.deque)

## Day 36: Binary search trees
Goal: Use the ordering of a BST instead of searching everywhere.
Time: 115 minutes
### Learn
- **The rule covers the whole subtree** — Every node on the left must be smaller, not only the left child. So validation passes an allowed range (low, high) down. Comparing only with the direct children is the classic wrong answer; build a tree that breaks it.
- **Inorder gives sorted order** — The k-th smallest is the k-th node visited inorder. Use the iterative version with a stack so you can stop early at O(h + k).
- **Following one path** — Search, insert and lowest common ancestor follow one path, O(h). In a balanced tree that is log n; in a skewed one it is n. That is why databases use balanced trees.
### Pattern
```python
def is_valid_bst(node, low=float("-inf"), high=float("inf")):
    if not node:
        return True
    if not low < node.val < high:
        return False
    return (is_valid_bst(node.left, low, node.val)
            and is_valid_bst(node.right, node.val, high))
```
### Solve
- 98 — Pass the range down, then solve it again with inorder.
- 230 — Iterative inorder with early stop.
- 235 — Where do the paths to p and q split?
- 1448 — Carry the largest value on the path down, the same idea as the range in 98.
### Prove
- Q: How would you speed up repeated k-th smallest queries when the tree changes often?
  A: Store the size of each node's left subtree and update it on insert and delete. Then walk down comparing k with that size: O(h) per query instead of O(h + k).
- Q: Why use a BST when a hash map has O(1) lookup?
  A: A BST keeps order. It answers next larger, previous smaller, range queries and sorted iteration. A hash map cannot do these without scanning or sorting everything.
### Read
- [VisuAlgo: Binary Search Tree](https://visualgo.net/en/bst) — watch AVL rotations too

## Day 37: Ancestors and paths
Goal: Combine recursion with prefix sums and find a common ancestor.
Time: 110 minutes
### Learn
- **LCA by reporting** — The function returns the target it found below, or None. If both sides return something, this node is the lowest common ancestor. If just one does, pass it up. Trace the case where p is an ancestor of q.
- **Prefix sums on a path** — The path from the root to a node is an array. Keep the prefix map while going down, and REMOVE your entry when going back up. Without the removal, sums from another branch leak in. This is your first backtracking.
- **Leaf means no children** — In root-to-leaf problems test `not node.left and not node.right`. A node with one child is not a leaf; returning at None gives wrong results for those nodes.
### Pattern
```python
from collections import defaultdict

def path_sum_count(root, target):
    seen = defaultdict(int, {0: 1})
    def dfs(node, total):
        if not node:
            return 0
        total += node.val
        found = seen[total - target]
        seen[total] += 1
        found += dfs(node.left, total) + dfs(node.right, total)
        seen[total] -= 1                      # undo when leaving this branch
        return found
    return dfs(root, 0)
```
### Solve
- 112 — Subtract as you go down and test at a real leaf.
- 236 — State the meaning of the return value first.
- 437 — Day 5's prefix map on a tree. Why must you undo?
### Prove
- Q: What if each node has a parent pointer in the LCA problem?
  A: It becomes the intersection of two linked lists. Walk up from both nodes and switch to the other start on reaching the top; they meet at the LCA. O(h) time and O(1) space.
- Q: How would you answer many LCA queries on one large tree?
  A: Preprocess with binary lifting: store each node's 2^k-th ancestor in O(n log n). Each query lifts the deeper node, then both together, taking O(log n).
### Read
- [cp-algorithms: LCA with binary lifting](https://cp-algorithms.com/graph/lca_binary_lifting.html)

## Day 38: Building and serialising trees
Goal: Turn a tree into text and back, and rebuild one from traversals.
Time: 115 minutes
### Learn
- **Preorder picks the root** — The first preorder value is the root; its place in inorder splits left from right. Store inorder positions in a dict and pass index bounds instead of slices, going from O(n^2) to O(n).
- **Record the empty places** — Preorder alone is ambiguous. Writing a marker for None makes it unique, so one traversal is enough. Read back with an iterator: each call consumes exactly its own subtree.
- **Subtree matching** — The simple check compares at each node, O(n × m). Serialising both and searching for the substring is faster, but every value needs a separator BEFORE it too: "2,#,#" is found inside "12,#,#". Put a comma in front of both strings and test that case.
### Pattern
```python
def serialize(root):
    if not root:
        return "#"
    return f"{root.val},{serialize(root.left)},{serialize(root.right)}"

def deserialize(data, Node):
    values = iter(data.split(","))
    def build():
        v = next(values)
        if v == "#":
            return None
        node = Node(int(v))
        node.left, node.right = build(), build()   # same order as written
        return node
    return build()
```
### Solve
- 105 — Index map and bounds, no slicing.
- 297 — Preorder with markers, then a level-order version.
- 572 — Both methods. Which input breaks serialising without a comma in front?
### Prove
- Q: Can you rebuild a tree from preorder and postorder alone?
  A: Not uniquely. If a node has a single child, both orders look the same whether it is left or right. It is possible only when each node has zero or two children.
- Q: How does serialising a BST differ?
  A: No markers are needed. Preorder values plus the ordering rule fix the shape: rebuild using a (low, high) range per call and take a value only if it fits.
### Read
- [Python iterators](https://docs.python.org/3/tutorial/classes.html#iterators)

## Day 39: Changing BSTs and iterating lazily
Goal: Delete from a BST and build an iterator with O(h) memory.
Time: 105 minutes
### Learn
- **Deletion has three cases** — No child: remove. One child: replace with it. Two children: copy the next larger value (leftmost of the right subtree), then delete that value from the right. Returning the new subtree root from the recursion makes relinking simple.
- **Controlled recursion** — The iterator keeps a stack of the left spine. `next()` pops a node, then pushes the left spine of its right child. Each node is pushed once, so `next` is O(1) on average with O(h) memory.
- **Balanced from sorted** — Choosing the middle as root keeps the height at log n. Pass indices, not slices, to stay O(n).
### Pattern
```python
class BSTIterator:
    def __init__(self, root):
        self.stack = []
        self._push_left(root)
    def _push_left(self, node):
        while node:
            self.stack.append(node)
            node = node.left
    def next(self):
        node = self.stack.pop()
        self._push_left(node.right)
        return node.val
    def hasNext(self):
        return bool(self.stack)
```
### Solve
- 108 — Middle as root, using indices.
- 450 — Three cases. Use `root.left = delete(root.left, key)`.
- 173 — Explain why `next` is O(1) amortised.
### Prove
- Q: How would you merge two BSTs into one sorted list with little memory?
  A: Run one lazy iterator on each and repeatedly take the smaller value, like merging sorted lists. O(n + m) time and only O(h1 + h2) memory.
- Q: What keeps real trees balanced?
  A: Rotations that restore a height rule after changes, as in AVL and red-black trees. Red-black rebalances less strictly, so writes are cheaper. Database B-trees split and merge wide nodes instead.
### Read
- [Princeton Algorithms: Balanced Search Trees](https://algs4.cs.princeton.edu/33balanced/)

## Day 40: Iterative traversal and tree DP
Goal: Traverse without recursion and return several states from each node.
Time: 110 minutes
### Learn
- **Inorder with a stack** — Go left while pushing, pop and visit, then move right. The condition `while cur or stack` is easy to get wrong. Write it five times until it is automatic.
- **Return a tuple of states** — House robber III returns (best if this node is taken, best if skipped). The parent combines them. Returning both avoids recomputing and needs no memo table. This is dynamic programming on a tree.
- **Rewiring in place** — To flatten a tree into a list, process right, then left, then node, keeping the previous node in a variable. Visiting in reverse means the right pointer is already saved when you overwrite it.
### Pattern
```python
def inorder(root):
    out, stack, cur = [], [], root
    while cur or stack:
        while cur:
            stack.append(cur)
            cur = cur.left
        cur = stack.pop()
        out.append(cur.val)
        cur = cur.right
    return out

def rob_tree(node):                           # returns (take node, skip node)
    if not node:
        return 0, 0
    lt, ls = rob_tree(node.left)
    rt, rs = rob_tree(node.right)
    return node.val + ls + rs, max(lt, ls) + max(rt, rs)
```
### Solve
- 94 — Iterative, from memory.
- 114 — Reverse postorder with a `prev` variable.
- 337 — Return a pair. Write the slow version first to feel the difference.
### Prove
- Q: Can you do inorder traversal in O(1) extra space?
  A: Yes, Morris traversal. It temporarily links the rightmost node of the left subtree back to the current node, follows it to return, then removes the link. O(n) time, but it changes the tree while running.
- Q: Why does returning a pair remove the need for memoisation?
  A: Each node is visited once and gives its parent every state it could need. The slow version calls grandchildren again from several places, which repeats work.
### Read
- [USACO Guide: DP on Trees](https://usaco.guide/gold/dp-trees)

## Day 41: Heaps from the inside
Goal: Build a heap by hand and use heapq correctly.
Time: 105 minutes
### Learn
- **A tree inside an array** — Children of i are at 2i+1 and 2i+2, the parent at (i-1)//2. Push adds at the end and moves up; pop moves the last item to the top and sinks it. Both are O(log n). Write `sift_up` and `sift_down` yourself once.
- **Heapify is O(n)** — Sinking from the last parent backward costs little, since half of the nodes are leaves and do nothing. Pushing n items one by one is n log n. Interviewers do ask this.
- **heapq details** — It is a min-heap; push negatives for a maximum (max-heap functions exist only from Python 3.14). Tuples compare item by item, so when priorities tie Python compares the next field and crashes on objects. Add a counter: `(priority, count, item)`.
### Pattern
```python
import heapq

def k_largest(stream, k):
    heap = []                                 # min-heap with the k largest so far
    for x in stream:
        if len(heap) < k:
            heapq.heappush(heap, x)
        elif x > heap[0]:
            heapq.heapreplace(heap, x)        # pop the smallest, then push x
    return heap                               # heap[0] is the k-th largest
```
### Solve
- 703 — Why a MIN-heap for the k-th LARGEST?
- 1046 — Maximum heap with negatives.
- 973 — Heap of size k, then quickselect. No square root needed.
### Prove
- Q: Why is building a heap O(n) and not O(n log n)?
  A: A node sinks at most its height. Half the nodes have height 0, a quarter 1, and so on. The sum of n/2^(h+1) × h over all heights stays below n.
- Q: What can't a heap do efficiently?
  A: Search for or remove an arbitrary item (O(n)), or list items in order without popping. For removal, mark items as deleted and skip them when they reach the top, or use a balanced tree.
### Read
- [heapq module](https://docs.python.org/3/library/heapq.html) — read the priority queue notes
- [VisuAlgo: Heap](https://visualgo.net/en/heap)

## Day 42: Heaps for merging and scheduling
Goal: Merge k sorted sources and schedule tasks with cooldowns.
Time: 115 minutes
### Learn
- **K-way merge** — Keep one item from each source in the heap. Pop the smallest, then push the next from the same source. Cost is O(N log k) with only k items in memory. This is how databases and Kafka-style systems merge sorted files.
- **Greedy scheduling** — Always run the most frequent available task. Use a max-heap for ready tasks and a queue of (ready time, count) for cooling ones. Then learn the formula version: `(max_count - 1) * (n + 1) + ties`, and never less than the number of tasks.
- **Greedy with cancelling** — Reorganize string places the most common letter, holds it back one turn, and is impossible when a count exceeds (n+1)//2. Check that first.
### Pattern
```python
import heapq

def merge_k(lists):
    heap = [(lst[0], i, 0) for i, lst in enumerate(lists) if lst]
    heapq.heapify(heap)
    out = []
    while heap:
        val, i, j = heapq.heappop(heap)       # i breaks ties safely
        out.append(val)
        if j + 1 < len(lists[i]):
            heapq.heappush(heap, (lists[i][j + 1], i, j + 1))
    return out
```
### Solve
- 23 — Heap, then divide and conquer. Both are O(N log k).
- 621 — Simulation first, then derive the formula.
- 767 — When is it impossible?
### Prove
- Q: How would you sort 100 GB of data with 1 GB of memory?
  A: External merge sort. Read 1 GB pieces, sort each and write it to disk, then k-way merge the sorted files with a heap, reading each through a small buffer.
- Q: Merging k lists: why not merge one after another?
  A: Early items are copied again in every later merge, giving O(N × k). Merging in pairs, like a tournament, copies each item only log k times.
### Read
- [heapq.merge](https://docs.python.org/3/library/heapq.html#heapq.merge)

## Day 43: Two heaps
Goal: Keep a running median and choose the best affordable option.
Time: 110 minutes
### Learn
- **Median from two halves** — A max-heap holds the smaller half, a min-heap the larger half, with sizes differing by at most one. Push to the small side, move its largest to the big side, then rebalance. The median is at one or both tops.
- **Unlock, then choose** — In IPO, sort projects by required capital. As capital grows, move affordable ones into a max-heap of profit and take the best. This "sort by when it becomes available, heap by value" idea solves many scheduling problems.
- **Follow-ups** — If all numbers are between 0 and 100, a count array gives the median in O(100). If the stream is huge, use an approximate sketch such as t-digest. Offer these without being asked.
### Pattern
```python
import heapq

class MedianFinder:
    def __init__(self):
        self.small, self.large = [], []       # small holds negatives (max-heap)
    def addNum(self, x):
        heapq.heappush(self.small, -x)
        heapq.heappush(self.large, -heapq.heappop(self.small))
        if len(self.large) > len(self.small):
            heapq.heappush(self.small, -heapq.heappop(self.large))
    def findMedian(self):
        if len(self.small) > len(self.large):
            return -self.small[0]
        return (-self.small[0] + self.large[0]) / 2
```
### Solve
- 295 — Explain why each push goes through both heaps.
- 502 — Sort by capital, heap by profit.
- redo 23 — Heap version, 15 minutes.
### Prove
- Q: How would you find the median of a sliding window?
  A: Use two heaps with lazy deletion: record leaving elements in a map and drop them when they reach a top, tracking the real sizes separately. A sorted container also works at O(log n) per step.
- Q: Why push through one heap and then the other in addNum?
  A: It guarantees that every value in the small half is no larger than those in the large half, without comparing cases by hand. The last step only fixes the sizes.
### Read
- [heapq module: priority queue notes](https://docs.python.org/3/library/heapq.html#priority-queue-implementation-notes)

## Day 44: Intervals
Goal: Merge, insert and remove overlapping intervals confidently.
Time: 105 minutes
### Learn
- **Overlap test** — Two intervals overlap when `a.start <= b.end and b.start <= a.end`. Clarify whether touching counts, since [1,2] and [2,3] differ between problems. Ask the interviewer; that question alone earns credit.
- **Sort by start to merge, by end to choose** — Merging looks at starts. Keeping the maximum number of non-overlapping intervals sorts by END, because the one finishing first leaves the most room. Learn the exchange argument for it.
- **Three phases for insert** — Copy those that end before, merge those that overlap by taking min and max, and copy the rest. It is O(n) with no sorting, since the input is already ordered.
### Pattern
```python
def merge(intervals):
    intervals.sort()
    out = []
    for start, end in intervals:
        if out and start <= out[-1][1]:
            out[-1][1] = max(out[-1][1], end) # max: the new one may be inside
        else:
            out.append([start, end])
    return out
```
### Solve
- 56 — Test one interval fully inside another.
- 57 — Three phases, no sorting.
- 435 — Sort by end. Answer = total minus maximum kept.
### Prove
- Q: Prove that choosing the earliest end is optimal.
  A: Take any optimal set and replace its first interval with the one that ends earliest. That one ends no later, so nothing after it breaks and the count stays equal. Repeat for the rest.
- Q: How would you handle intervals that arrive one at a time?
  A: Keep them sorted and disjoint. Find the position by binary search, then merge with neighbours. A list costs O(n) to insert; a balanced tree gives O(log n) plus the number merged.
### Read
- [Algorithms by Jeff Erickson: Greedy (free chapter)](https://jeffe.cs.illinois.edu/teaching/algorithms/book/04-greedy.pdf)

## Day 45: Sweep line
Goal: Answer "how many at the same time?" by sorting events.
Time: 105 minutes
### Learn
- **Turn intervals into events** — Each start is +1 and each end is −1. Sort by time; the running sum is the number active, and its maximum is the rooms needed. The order of ties decides whether touching intervals share a room: with (time, -1) sorted first, ends go before starts.
- **Heap of end times** — Sort by start and keep the end times of rooms in use in a min-heap. If the earliest end is before the new start, reuse that room. This also tells you WHICH room, which the event version cannot.
- **Two lists at once** — For the intersection of two sorted interval lists, take the max of starts and the min of ends, then advance whichever ends first, as it cannot meet anything later.
### Pattern
```python
def max_concurrent(intervals):                # half-open [start, end)
    events = []
    for s, e in intervals:
        events.append((s, 1))
        events.append((e, -1))
    events.sort()                             # at equal times, -1 comes first
    active = best = 0
    for _, change in events:
        active += change
        best = max(best, active)
    return best
```
### Solve
- 452 — One arrow per group. Sort by end.
- 2406 — The free twin of Meeting Rooms II. Here ends are inclusive.
- 986 — Two pointers over two lists.
### Prove
- Q: Events or a heap for meeting rooms: which one?
  A: Both are O(n log n). Events are shorter when you need only the count. Use the heap if you must assign particular rooms or handle meetings as they arrive.
- Q: How do inclusive ends change the sweep?
  A: An interval still occupies its end time, so at equal times starts must be processed before ends. Or treat the end as end + 1 when times are integers.
### Read
- [cp-algorithms: sweep line example](https://cp-algorithms.com/geometry/intersecting_segments.html)

## Day 46: Tries
Goal: Build a prefix tree and search it with wildcards.
Time: 105 minutes
### Learn
- **What a trie shares** — Words with the same beginning share nodes. Insert and lookup cost O(length of the word) no matter how many words are stored. A dict per node is flexible; a list of 26 is faster but wastes memory on sparse nodes.
- **End marker** — Without a flag, "app" cannot be told apart from the beginning of "apple". Store `is_end`, or better the whole word, which helps tomorrow.
- **Wildcards mean branching** — "." must try every child, so the search becomes DFS. Worst case is 26^dots, bounded by the size of the trie. State this cost when asked.
### Pattern
```python
class Trie:
    def __init__(self):
        self.root = {}
    def insert(self, word):
        node = self.root
        for ch in word:
            node = node.setdefault(ch, {})
        node["$"] = word                      # end marker holds the word
    def _walk(self, text):
        node = self.root
        for ch in text:
            if ch not in node: return None
            node = node[ch]
        return node
    def search(self, word):
        node = self._walk(word)
        return node is not None and "$" in node
    def startsWith(self, prefix):
        return self._walk(prefix) is not None
```
### Solve
- 208 — Write it with dicts, then with a node class.
- 211 — DFS on ".". Pass an index, not a sliced string.
- 648 — Stop at the first end marker.
### Prove
- Q: Trie or hash set: when is the trie better?
  A: When you need prefixes: autocomplete, words starting with x, or stopping early once no word can match. For exact lookup alone a hash set is simpler and uses less memory.
- Q: How do you cut down the memory of a trie?
  A: Compress chains of single children into one edge holding a string, known as a radix tree. You can also share equal endings, giving a DAWG, or keep a sorted array with binary search.
### Read
- [Princeton Algorithms: Tries](https://algs4.cs.princeton.edu/52trie/)

## Day 47: Tries with search and bits
Goal: Combine a trie with grid search and with binary digits.
Time: 120 minutes
### Learn
- **Search all words at once** — For Word Search II, running a DFS per word repeats work. Build a trie of the words and walk grid and trie together: leave a path as soon as no word has that prefix. That pruning is the whole gain.
- **Prune found words** — After finding a word remove its marker, so it is not reported twice, and delete empty trie nodes when stepping back. This one change often decides between a timeout and a pass.
- **Binary trie** — Store numbers as 32 bits from the highest down. For maximum XOR, always try the opposite bit, because a high bit is worth more than all lower bits together. Cost is O(32n).
### Pattern
```python
def find_words(board, words):
    root = {}
    for w in words:
        node = root
        for ch in w: node = node.setdefault(ch, {})
        node["$"] = w
    R, C, out = len(board), len(board[0]), []
    def dfs(r, c, parent):
        ch = board[r][c]
        node = parent.get(ch)
        if node is None: return
        if "$" in node: out.append(node.pop("$"))
        board[r][c] = "."                     # mark as used
        for nr, nc in ((r+1,c), (r-1,c), (r,c+1), (r,c-1)):
            if 0 <= nr < R and 0 <= nc < C: dfs(nr, nc, node)
        board[r][c] = ch                      # undo
        if not node: del parent[ch]           # prune dead branch
    for r in range(R):
        for c in range(C): dfs(r, c, root)
    return out
```
### Solve
- 212 — Hard. Submit without pruning, then with it, and compare the times.
- 421 — Binary trie, then the prefix-set trick. Bit i of x is `(x >> i) & 1`; go from i = 31 down to 0.
### Prove
- Q: What is the cost of Word Search II?
  A: Building the trie takes the total number of letters. The search is at most cells × 4 × 3^(L−1), where L is the longest word, because you never step straight back. Pruning makes it far faster in practice.
- Q: Why go from the highest bit in maximum XOR?
  A: Bit k is worth 2^k, more than all lower bits combined (2^k − 1). So a 1 there is always better, whatever happens lower down. That makes the greedy choice correct.
### Read
- [cp-algorithms: Aho-Corasick](https://cp-algorithms.com/string/aho_corasick.html) — tries for many patterns, optional

## Day 48: Review and mock interview 3
Goal: Solve any tree problem by stating "returns" and "records" first.
Time: 120 minutes
### Learn
- **One-sentence contracts** — For ten tree problems you have solved, write what the helper returns and what it records. If you cannot write the sentence, solve that problem again. This is the fastest tree revision there is.
- **Clean recursion under pressure** — Use a nested helper, `nonlocal` for the record, and no global state. Name variables after their meaning (`left_gain`, not `l`). Interviewers read your code, so readable names count.
### Solve
- redo 124 — 15 minutes, both sentences spoken aloud.
- redo 297 — 20 minutes, both directions.
- 662 — Unseen, 25 minutes. Number the nodes as in a heap.
- 863 — Unseen, 25 minutes. A tree is a graph once you can also go up.
### Prove
- Q: How do you go up in a tree that has no parent pointers?
  A: Do one DFS that builds a child-to-parent map, then treat the tree as an undirected graph with a visited set. O(n) time and space.
- Q: How do you choose between passing values down and returning them up?
  A: Pass down facts from ancestors, such as an allowed range or a running sum. Return facts about the subtree, such as height or best path. Some problems need both.
### Read
- [Tech Interview Handbook: tree cheatsheet](https://www.techinterviewhandbook.org/algorithms/tree/)
