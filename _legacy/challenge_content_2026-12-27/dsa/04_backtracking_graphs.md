# Phase: Backtracking and Graphs
Outcome: You model messy stories as graphs and pick BFS, DFS, Dijkstra, topological sort or union-find for a reason.

## Day 49: Backtracking with subsets
Goal: Write choose, explore, un-choose without copying state by mistake.
Time: 105 minutes
### Learn
- **The decision tree** — At each step you make a choice, recurse, then undo it. Draw the tree for `[1,2,3]`: either "take or skip each item", or "which item is next". Both give 2^n subsets. The second avoids duplicates more easily.
- **Copy at the leaf** — `out.append(path)` stores a reference to a list that you later empty, so every answer ends up `[]`. Use `path[:]`. Make this mistake once on purpose and look at the output.
- **Skipping duplicates** — Sort first, then skip when `i > start and nums[i] == nums[i-1]`. This means: at the SAME depth do not start with an equal value twice, but allow it deeper. Check it by drawing `[1,2,2]`.
### Pattern
```python
def subsets_with_dup(nums):
    nums.sort()
    out, path = [], []
    def explore(start):
        out.append(path[:])
        for i in range(start, len(nums)):
            if i > start and nums[i] == nums[i - 1]:
                continue                      # same value at the same depth
            path.append(nums[i])              # choose
            explore(i + 1)                    # explore
            path.pop()                        # un-choose
    explore(0)
    return out
```
### Solve
- 78 — Three ways: take/skip, next item, and bitmask.
- 90 — Explain `i > start` using a drawing.
- 77 — Prune when too few numbers remain.
### Prove
- Q: What is the time complexity of generating all subsets?
  A: O(n × 2^n): there are 2^n subsets and copying each takes up to n. You cannot do better, because the output itself has that size.
- Q: What separates backtracking from plain brute force?
  A: Backtracking builds candidates step by step and leaves a branch as soon as it cannot succeed. The worst case can be the same, but good pruning removes most of the tree.
### Read
- [Algorithms by Jeff Erickson: Backtracking (free chapter)](https://jeffe.cs.illinois.edu/teaching/algorithms/book/02-backtracking.pdf)

## Day 50: Permutations and combinations
Goal: Choose correctly between start index, used set and reuse.
Time: 120 minutes
### Learn
- **Does order matter?** — If [1,2] and [2,1] are the same answer, pass a `start` index so you only move forward. If they differ, loop over everything with a `used` marker. This one question picks the template.
- **Reusing items** — For unlimited reuse, recurse with `i`; for single use, with `i + 1`. Combination Sum I and II differ by this and the duplicate skip.
- **Prune with sorting** — If the candidates are sorted and this one exceeds the remaining target, `break`, not `continue`: all later ones are larger too. Count the calls with and without the break.
### Pattern
```python
def combination_sum(cands, target):           # reuse allowed
    cands.sort()
    out, path = [], []
    def explore(start, left):
        if left == 0:
            out.append(path[:]); return
        for i in range(start, len(cands)):
            if cands[i] > left:
                break                         # the rest are bigger too
            path.append(cands[i])
            explore(i, left - cands[i])       # i, not i + 1: may reuse
            path.pop()
    explore(0, target)
    return out
```
### Solve
- 46 — Used set first, then in-place swapping.
- 39 — Reuse allowed.
- 40 — No reuse, with duplicates in the input.
- 31 — Find the rule on paper with [1,3,2] first. Test [3,2,1] and [1,3,2,2].
### Prove
- Q: How do you produce the next permutation without generating all of them?
  A: From the right, find the first value smaller than its right neighbour. Swap it with the LAST value to its right that is larger, then reverse the tail. If there is no such value, reverse the whole list. O(n) time and O(1) space.
- Q: What is the depth and size of the permutation tree?
  A: Depth n, with n! leaves. Total work is O(n × n!) including copying. That is why it is only possible for n up to about 10.
### Read
- [itertools recipes](https://docs.python.org/3/library/itertools.html)

## Day 51: Backtracking under constraints
Goal: Only generate valid candidates instead of filtering bad ones.
Time: 105 minutes
### Learn
- **Build only what is legal** — For parentheses, add "(" while open < n and ")" while close < open. Every leaf is then valid. Compare with generating all 2^(2n) strings and testing: the difference is enormous.
- **Cutting a string** — In palindrome partitioning, the choice is where the next cut goes. Loop over the end of the first piece, check it, and recurse on the rest. Many string problems have this shape.
- **Precompute checks** — If the same check repeats, store the results. A table `pal[i][j]` built in O(n^2) makes every palindrome test O(1).
### Pattern
```python
def generate_parens(n):
    out, path = [], []
    def explore(opened, closed):
        if len(path) == 2 * n:
            out.append("".join(path)); return
        if opened < n:
            path.append("("); explore(opened + 1, closed); path.pop()
        if closed < opened:
            path.append(")"); explore(opened, closed + 1); path.pop()
    explore(0, 0)
    return out
```
### Solve
- 17 — One digit per level. Return `[]` for an empty string.
- 22 — State the two rules before coding.
- 131 — Then add the palindrome table.
### Prove
- Q: How many valid parenthesis strings of n pairs exist?
  A: The n-th Catalan number, (1/(n+1)) × C(2n, n), growing like 4^n / n^1.5. The same number counts the shapes of binary trees with n nodes.
- Q: Why is the condition `closed < opened` enough for validity?
  A: It ensures that no prefix has more closing than opening brackets. Together with exactly n of each at the end, that is the definition of balanced.
### Read
- [Algorithms by Jeff Erickson: Backtracking (free chapter)](https://jeffe.cs.illinois.edu/teaching/algorithms/book/02-backtracking.pdf)

## Day 52: Backtracking on boards
Goal: Solve N-Queens and Sudoku with O(1) validity checks.
Time: 125 minutes
### Learn
- **Mark, explore, unmark** — In word search, overwrite the cell with "#" and restore it afterwards. This saves a visited set. Restore on EVERY path out, including when a match is found if the board is used again.
- **Diagonals by arithmetic** — Cells on one diagonal share `row - col`, on the other `row + col`. Three sets (columns and both diagonals) make the queen check O(1) instead of O(n).
- **Pick the hardest spot first** — In Sudoku, fill the empty cell with the fewest options. This cuts the search dramatically. Count the recursive calls with and without this rule.
### Pattern
```python
def n_queens(n):
    cols, d1, d2, place, out = set(), set(), set(), [], []
    def explore(r):
        if r == n:
            out.append(["." * c + "Q" + "." * (n - c - 1) for c in place]); return
        for c in range(n):
            if c in cols or r - c in d1 or r + c in d2:
                continue
            cols.add(c); d1.add(r - c); d2.add(r + c); place.append(c)
            explore(r + 1)
            cols.remove(c); d1.remove(r - c); d2.remove(r + c); place.pop()
    explore(0)
    return out
```
### Solve
- 79 — Prune: if the board lacks some letters, return early.
- 51 — Hard. Write the diagonal rule from memory.
- 37 — Hard. Sets for rows, columns and boxes.
### Prove
- Q: Why is word search O(cells × 3^L) and not 4^L?
  A: After the first step you cannot go back to the cell you came from, since it is marked. That leaves at most three directions per letter for a word of length L.
- Q: How do you return after finding just one solution?
  A: Let the function return True when solved and stop the loop as soon as a recursive call returns True. Undo choices only when it returned False.
### Read
- [Peter Norvig: Solving Every Sudoku Puzzle](https://norvig.com/sudoku.html)

## Day 53: Graphs and depth-first search
Goal: Represent any graph and count its separate parts.
Time: 100 minutes
### Learn
- **Adjacency list or matrix** — A list takes O(V+E) memory and suits sparse graphs, so it is nearly always right. A matrix takes O(V^2) but answers "is there an edge?" in O(1). A grid is a graph with hidden edges: four neighbours per cell.
- **Visited timing** — Mark a node when you ADD it, not when you remove it. Marking late puts the same node in many times and can blow up the memory. Test it on a 300×300 grid.
- **Counting components** — Loop over all nodes; each time you find an unvisited one, start a DFS and add one. Total cost is still O(V+E), since each node and edge is handled once.
### Pattern
```python
def count_islands(grid):
    R, C, count = len(grid), len(grid[0]), 0
    for r in range(R):
        for c in range(C):
            if grid[r][c] != "1":
                continue
            count += 1
            grid[r][c] = "0"
            stack = [(r, c)]
            while stack:
                x, y = stack.pop()
                for nx, ny in ((x+1,y), (x-1,y), (x,y+1), (x,y-1)):
                    if 0 <= nx < R and 0 <= ny < C and grid[nx][ny] == "1":
                        grid[nx][ny] = "0"    # mark when adding
                        stack.append((nx, ny))
    return count
```
### Solve
- 733 — What happens if the new colour equals the old one?
- 200 — DFS, then BFS. Come back after day 58 and say how union-find would do it.
- 695 — Return the area from the DFS.
### Prove
- Q: Number of islands: what if the grid does not fit in memory?
  A: Process it row by row with union-find (day 58), keeping labels only for the previous and current row. When split across machines, solve each block, then join labels along the shared borders.
- Q: Why is graph traversal O(V + E)?
  A: Every vertex is marked and expanded once, and expanding looks at its edges. Added up, the edges are seen once if directed or twice if undirected.
### Read
- [VisuAlgo: Graph Traversal](https://visualgo.net/en/dfsbfs)

## Day 54: BFS and shortest steps
Goal: Find the minimum number of moves, including from many starting points.
Time: 110 minutes
### Learn
- **Why BFS gives the shortest path** — It reaches all nodes at distance 1, then 2, and so on. The first arrival is therefore the shortest, but only when every edge costs the same. DFS gives no such guarantee.
- **Many sources at once** — For rotting oranges or distance to the nearest 0, put ALL sources in the queue at time 0. It acts like one invisible source joined to them. Running BFS from each cell separately would be O(cells^2).
- **Reverse the question** — "Distance from each 1 to the nearest 0" is slow; "spread from all 0s" is one BFS. When there are many starts and few ends, start from the ends.
### Pattern
```python
from collections import deque

def distance_to_zero(mat):
    R, C = len(mat), len(mat[0])
    dist = [[0 if v == 0 else -1 for v in row] for row in mat]
    queue = deque((r, c) for r in range(R) for c in range(C) if mat[r][c] == 0)
    while queue:
        r, c = queue.popleft()
        for nr, nc in ((r+1,c), (r-1,c), (r,c+1), (r,c-1)):
            if 0 <= nr < R and 0 <= nc < C and dist[nr][nc] == -1:
                dist[nr][nc] = dist[r][c] + 1
                queue.append((nr, nc))
    return dist
```
### Solve
- 994 — All rotten oranges start together. What if some fresh ones are unreachable?
- 542 — Start from the zeros.
- 1091 — Eight directions. Check the start and end cells first.
### Prove
- Q: Why does BFS fail with different edge weights?
  A: BFS orders by number of edges, not total cost. A path with one edge of cost 10 is found before one with three edges of cost 1. Use Dijkstra when weights differ and are not negative.
- Q: What is bidirectional BFS and why is it faster?
  A: Search from both ends until they meet. With branching b and distance d, each side explores about b^(d/2) nodes instead of b^d, which is a huge saving.
### Read
- [cp-algorithms: Breadth-first search](https://cp-algorithms.com/graph/breadth-first-search.html)

## Day 55: Copying graphs and starting from borders
Goal: Clone a graph with cycles, and work inward from the edge of a grid.
Time: 105 minutes
### Learn
- **Create before you recurse** — When cloning, store `copies[node]` BEFORE visiting neighbours. Otherwise a cycle recurses forever. The map is both the visited set and the result.
- **Work from the border** — "Regions not touching the edge" is hard to test from inside. Start from the border, mark everything reachable as safe, and the rest is the answer. This is the reversed thinking of yesterday.
- **Two searches, then intersect** — For Pacific Atlantic, climb UPWARD from each ocean and take the cells in both sets. Going down from every cell repeats a great deal of work.
### Pattern
```python
def clone_graph(node):
    copies = {}
    def dfs(old):
        if old in copies:
            return copies[old]
        new = copies[old] = type(old)(old.val)    # register first
        new.neighbors = [dfs(nb) for nb in old.neighbors]
        return new
    return dfs(node) if node else None
```
### Solve
- 133 — DFS and BFS versions.
- 130 — Start from the border and use a temporary mark.
- 417 — Climb from both oceans. Give the cost of the slow way too.
### Prove
- Q: How does Python's `copy.deepcopy` handle cycles?
  A: It keeps a memo dictionary from object id to its copy. When it meets an object again it returns the stored copy. This is the same technique as clone graph.
- Q: When is reversing the direction of a search a good idea?
  A: When many starting points ask about a few targets. One search from the targets, along reversed edges, answers all of them at once.
### Read
- [copy module](https://docs.python.org/3/library/copy.html)

## Day 56: Topological sort
Goal: Order tasks with dependencies and detect cycles.
Time: 105 minutes
### Learn
- **Kahn's method** — Count incoming edges for each node. Start with those at zero, remove them, and lower their neighbours' counts. If fewer than n nodes come out, a cycle exists. Write the edge direction in words first: "a before b".
- **DFS with three colours** — White is unvisited, grey is on the current path, black is finished. Reaching a grey node means a cycle. A plain visited set cannot tell grey from black and gives false alarms. The order is reversed finishing order.
- **Where it is used** — Build systems, course plans, spreadsheets, package installers and data pipelines. A LangGraph or Airflow flow without loops is this. Use that link in interviews.
### Pattern
```python
from collections import deque

def topo_order(n, edges):                     # edges: (before, after)
    after, waiting = [[] for _ in range(n)], [0] * n
    for a, b in edges:
        after[a].append(b)
        waiting[b] += 1
    queue = deque(i for i in range(n) if waiting[i] == 0)
    order = []
    while queue:
        node = queue.popleft()
        order.append(node)
        for nxt in after[node]:
            waiting[nxt] -= 1
            if waiting[nxt] == 0:
                queue.append(nxt)
    return order if len(order) == n else []   # empty means a cycle
```
### Solve
- 207 — Kahn first, then three-colour DFS.
- 210 — Same, returning the order.
- 2115 — Recipes and ingredients. What are the nodes and what are the edges?
### Prove
- Q: How do you find the minimum time to finish all tasks when independent ones run in parallel?
  A: Process in topological order with `finish[b] = max(finish[b], finish[a] + time[b])`. The answer is the largest finish time, the longest path, also called the critical path.
- Q: Why do you need three colours to find a cycle in a directed graph?
  A: Two paths may lead to the same finished node without a cycle. Only reaching a node still on the current path proves a cycle, so "in progress" and "done" must be separate.
### Read
- [cp-algorithms: Topological Sort](https://cp-algorithms.com/graph/topological-sort.html)
- [graphlib in Python](https://docs.python.org/3/library/graphlib.html)

## Day 57: Harder dependency graphs
Goal: Use reversed graphs and sets passed along the order.
Time: 110 minutes
### Learn
- **Safe nodes** — A node is safe if every path from it ends. Reverse the edges and run Kahn from the terminal nodes, or use three colours where black means safe. Solve both ways.
- **Passing sets forward** — For many "is a before b?" queries, carry a set of all earlier courses along the topological order. It costs O(V × E / 64) with integers used as bitsets: `reach[b] |= reach[a] | (1 << a)`.
- **Building the graph from words** — In alien dictionary, only the FIRST difference between neighbouring words gives an edge. If the longer word comes before its own prefix, the input is invalid. It is a premium problem; NeetCode hosts a free copy.
### Pattern
```python
def reachable_sets(n, order, after):
    before = [0] * n                          # each int is a set of bits
    for a in order:
        for b in after[a]:
            before[b] |= before[a] | (1 << a)
    return before                             # is a before b?  before[b] >> a & 1
```
### Solve
- 802 — Three colours, then the reversed graph.
- 1462 — Bitsets along the topological order.
- 269 — Premium: use the free copy on NeetCode ("Alien Dictionary"), or do it on paper.
### Prove
- Q: How do you detect that a topological order is unique?
  A: During Kahn's method the queue must hold exactly one node at every step. If two are ready together they can be swapped, so more than one order exists.
- Q: How do you return the smallest order alphabetically?
  A: Replace the queue with a min-heap, so the smallest ready node always goes next. The cost becomes O(E + V log V).
### Read
- [cp-algorithms: Finding a cycle](https://cp-algorithms.com/graph/finding-cycle.html)

## Day 58: Union-find
Goal: Track connected groups as edges arrive.
Time: 105 minutes
### Learn
- **Two operations** — `find` returns a group's leader; `union` joins two groups. With path compression (point nodes nearer the leader) and union by size (attach small under large), each call is almost constant: O(α(n)), which is below 5 for any real n.
- **Cycle detection for free** — If both ends of a new edge already have the same leader, this edge closes a cycle. That is the full solution to redundant connection.
- **DFS or union-find** — For a fixed graph, DFS is simpler. Union-find wins when edges arrive over time and you ask about connectivity in between. It cannot remove edges; process deletions in reverse order as additions.
### Pattern
```python
class DSU:
    def __init__(self, n):
        self.parent, self.size, self.groups = list(range(n)), [1] * n, n
    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]   # halve the path
            x = self.parent[x]
        return x
    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if a == b:
            return False                      # already joined: a cycle
        if self.size[a] < self.size[b]:
            a, b = b, a
        self.parent[b] = a
        self.size[a] += self.size[b]
        self.groups -= 1
        return True
```
### Solve
- 547 — Use the group counter. Then solve with DFS and compare.
- 684 — The first edge whose ends are already joined.
- 1319 — Count the spare cables and the groups.
### Prove
- Q: What happens without path compression and union by size?
  A: Trees can become long chains, so find takes O(n). Either improvement alone gives O(log n), and both together give nearly constant time.
- Q: How do you support removing edges with union-find?
  A: If all queries are known in advance, process them backwards so that deletions become additions. Otherwise you need a different structure, such as a rollback version or dynamic trees.
- Q: How do you check that an undirected graph with n nodes is a tree?
  A: It must have exactly n − 1 edges and be connected. With union-find, reject any edge whose ends are already joined (a cycle), then check that one group is left.
### Read
- [cp-algorithms: Disjoint Set Union](https://cp-algorithms.com/data_structures/disjoint_set_union.html)

## Day 59: Union-find in disguise
Goal: See grouping problems that never mention graphs.
Time: 110 minutes
### Learn
- **What are the nodes?** — In accounts merge, union accounts that share an email: keep a map from email to the first account index. In equations, union the letters joined by "==", then test every "!=". Naming the nodes is the real task.
- **Order the work** — With equations you must process all equalities first. In general, sort or split the operations so that joins come before checks.
- **Grid cells as numbers** — Turn (r, c) into `r * cols + c`. A virtual extra node can stand for "the border" or "the top", so one find answers "is it connected to the edge?"
### Pattern
```python
def equations_possible(equations):
    parent = {}
    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for e in equations:
        if e[1] == "=":
            parent[find(e[0])] = find(e[3])
    return all(e[1] == "=" or find(e[0]) != find(e[3]) for e in equations)
```
### Solve
- 990 — Equalities first.
- 721 — Union accounts, then group emails by leader.
- 947 — Stones share a row or a column. Answer = stones minus groups.
### Prove
- Q: What is the complexity of accounts merge?
  A: With N emails in total, the union work is about O(N). Sorting the emails for the output takes O(N log N), which dominates.
- Q: How would you merge user accounts across billions of records?
  A: Run connected components as a distributed batch job: repeatedly send the smallest label to neighbours until nothing changes. Then handle new links as they stream in, and watch for one bad shared email that joins everything.
### Read
- [Princeton Algorithms: Union-Find case study](https://algs4.cs.princeton.edu/15uf/)

## Day 60: Searching through states
Goal: Run BFS where a node is a whole situation, not a place.
Time: 120 minutes
### Learn
- **State = all you must remember** — For the lock, a state is the four digits. With keys, it is (row, col, keys held). If two situations have the same future, they are the same state. Count the states first: 10^4 is fine, 10^9 is not.
- **Implicit neighbours** — Word ladder links words that differ by one letter. Comparing all pairs is O(n^2 × L). Using patterns like `h*t` as buckets, or trying 26 letters per position, is much better.
- **Visited must cover the whole state** — If you may pass a cell again with a new key, a visited set of cells alone gives wrong answers. The set must contain the full tuple.
### Pattern
```python
from collections import deque

def bfs_states(start, goal, neighbours):
    if start == goal:
        return 0
    seen, queue, steps = {start}, deque([start]), 0
    while queue:
        steps += 1
        for _ in range(len(queue)):
            for nxt in neighbours(queue.popleft()):
                if nxt == goal:
                    return steps
                if nxt not in seen:
                    seen.add(nxt)
                    queue.append(nxt)
    return -1
```
### Solve
- 752 — Dead ends go into the seen set. What if the start itself is dead?
- 127 — Hard. Then add bidirectional BFS and compare times.
- 1293 — State is (row, col, walls left).
### Prove
- Q: How do you estimate whether BFS over states is feasible?
  A: Multiply the number of values each part can take, then multiply by the moves per state. For (row, col, k) on a 40×40 grid with k ≤ 1600, that is 2.5 million states, which is workable.
- Q: How do you return the path itself, not just its length?
  A: Store the parent of each state when you first reach it. At the goal, follow parents back to the start and reverse the list.
### Read
- [Red Blob Games: Introduction to A*](https://www.redblobgames.com/pathfinding/a-star/introduction.html)

## Day 61: Dijkstra
Goal: Find the cheapest path when edges have different non-negative costs.
Time: 115 minutes
### Learn
- **The greedy idea** — Always settle the closest unsettled node. With no negative edges, no later path can improve it. Use a heap of (distance, node), and skip an entry if it is worse than the known distance.
- **Lazy deletion** — heapq cannot lower a priority, so push a new entry and ignore old ones when popped. The heap can hold E entries, and the cost is O(E log V). Forgetting the skip makes it slow, but not wrong.
- **Other meanings of cost** — Path With Minimum Effort uses the MAXIMUM step instead of the sum. Dijkstra still works, because extending a path never makes the cost smaller. That is the real condition.
### Pattern
```python
import heapq

def dijkstra(graph, src):                     # graph: defaultdict(list), u -> [(v, weight)]
    dist, heap = {src: 0}, [(0, src)]
    while heap:
        d, u = heapq.heappop(heap)
        if d > dist[u]:
            continue                          # an old, worse entry
        for v, w in graph[u]:
            nd = d + w
            if nd < dist.get(v, float("inf")):
                dist[v] = nd
                heapq.heappush(heap, (nd, v))
    return dist
```
### Solve
- 743 — The plain template. The answer is the largest distance.
- 1631 — Cost = the largest climb on the path.
- 1514 — Maximise a product. Use negatives in the heap.
### Prove
- Q: Give a small example where Dijkstra fails with a negative edge.
  A: A→B costs 2, A→C costs 5, C→B costs −4. A version with a settled set fixes B at 2, but the real cost is 1 through C. Today's lazy version re-queues B and gets 1, but it loses its time bound and never ends on a negative cycle.
- Q: What does A* add to Dijkstra?
  A: It orders the heap by distance so far plus an estimate to the goal. If the estimate never exceeds the true remaining cost, the result is still optimal, and far fewer nodes are explored.
### Read
- [Red Blob Games: Introduction to A*](https://www.redblobgames.com/pathfinding/a-star/introduction.html)
- [cp-algorithms: Dijkstra on sparse graphs](https://cp-algorithms.com/graph/dijkstra_sparse.html)

## Day 62: Shortest paths with extra limits
Goal: Add a limit such as "at most k stops" to a shortest path.
Time: 115 minutes
### Learn
- **The limit joins the state** — With at most k stops, a more expensive route with fewer stops may still win. So plain Dijkstra, which settles each city once, is wrong. Use state (city, stops used), or Bellman-Ford with k+1 rounds.
- **Bellman-Ford by rounds** — After round i you know the best cost using at most i edges. Copy the array before each round, or one round will use several edges. This works with negative edges too, in O(k × E).
- **0-1 BFS** — If edges cost only 0 or 1, use a deque: 0-cost moves go to the front, 1-cost to the back. You get O(V+E) without a heap.
### Pattern
```python
def cheapest_with_stops(n, flights, src, dst, k):
    INF = float("inf")
    cost = [INF] * n
    cost[src] = 0
    for _ in range(k + 1):                    # k stops means k + 1 flights
        nxt = cost[:]                         # copy: only one more flight per round
        for u, v, w in flights:
            if cost[u] + w < nxt[v]:
                nxt[v] = cost[u] + w
        cost = nxt
    return -1 if cost[dst] == INF else cost[dst]
```
### Solve
- 787 — Bellman-Ford, then BFS over (city, stops).
- 778 — Dijkstra with max. Then only say how binary search + DFS and union-find by time would work.
- 1368 — 0-1 BFS: following the arrow is free.
### Prove
- Q: How do you detect a negative cycle?
  A: Run Bellman-Ford for V − 1 rounds. If one more round still lowers any distance, a negative cycle is reachable, because a shortest simple path has at most V − 1 edges.
- Q: Why must you copy the cost array each round?
  A: Otherwise a cost updated in this round is used again in the same round, chaining several flights and breaking the limit on stops.
### Read
- [cp-algorithms: Bellman-Ford](https://cp-algorithms.com/graph/bellman_ford.html)
- [cp-algorithms: 0-1 BFS](https://cp-algorithms.com/graph/01_bfs.html)

## Day 63: Minimum spanning trees
Goal: Connect everything at the lowest total cost.
Time: 105 minutes
### Learn
- **Kruskal** — Sort edges by weight and add each one that joins two different groups, using union-find. Cost O(E log E). Stop after n − 1 edges.
- **Prim** — Grow one tree, always adding the cheapest edge leaving it. For a complete graph of points, the simple O(n^2) array version beats a heap, because E is already n^2. Know why.
- **The cut property** — For any split of the nodes into two sides, the cheapest edge across is safe to take. Both algorithms rest on this. It is also why MST is not the same as shortest paths: build a triangle where they differ.
### Pattern
```python
def min_cost_connect(points):                 # Prim, O(n^2), no heap needed
    n = len(points)
    best, used, total = [float("inf")] * n, [False] * n, 0
    best[0] = 0
    for _ in range(n):
        u = min((i for i in range(n) if not used[i]), key=best.__getitem__)
        used[u] = True
        total += best[u]
        for v in range(n):
            if not used[v]:
                d = abs(points[u][0]-points[v][0]) + abs(points[u][1]-points[v][1])
                best[v] = min(best[v], d)
    return total
```
### Solve
- 1584 — Prim, then Kruskal. Compare the times for 1000 points.
- 1489 — Hard. Force an edge in, or leave it out, and compare totals.
### Prove
- Q: Is a minimum spanning tree the same as a shortest path tree?
  A: No. With edges A-B 2, B-C 2 and A-C 3, the MST takes A-B and B-C, so A to C costs 4. The shortest path from A uses the direct edge of 3.
- Q: Kruskal or Prim?
  A: Kruskal suits sparse graphs and edges that are already sorted. Prim suits dense graphs, where the O(V^2) version avoids sorting all edges.
### Read
- [cp-algorithms: Kruskal with DSU](https://cp-algorithms.com/graph/mst_kruskal_with_dsu.html)

## Day 64: All-pairs paths
Goal: Know when to compute distances between every pair.
Time: 95 minutes
### Learn
- **Floyd-Warshall** — Three nested loops: for each middle node k, can i→k→j beat i→j? The k loop must be OUTERMOST, since it means "using only the first k nodes as stops". O(n^3), so about n ≤ 200 in plain Python.
- **Choosing a method** — One source with non-negative weights: Dijkstra. Negative edges: Bellman-Ford. All pairs in a small dense graph: Floyd. All pairs in a sparse graph: Dijkstra from each node. Equal weights: BFS.
- **Ratios are edges** — In evaluate division, a/b = 2 is an edge with weight 2 and a reverse edge of 1/2. A query is the product along a path. Many "conversion" stories, such as currencies and units, are graphs like this.
### Pattern
```python
def floyd(n, edges):
    INF = float("inf")
    d = [[0 if i == j else INF for j in range(n)] for i in range(n)]
    for u, v, w in edges:
        d[u][v] = min(d[u][v], w)
        d[v][u] = min(d[v][u], w)             # remove this line if directed
    for k in range(n):                        # the middle node is outermost
        for i in range(n):
            for j in range(n):
                if d[i][k] + d[k][j] < d[i][j]:
                    d[i][j] = d[i][k] + d[k][j]
    return d
```
### Solve
- 1334 — Floyd, then Dijkstra from each city.
- 399 — Build a weighted graph and search it. What about unknown letters?
### Prove
- Q: Why must k be the outer loop in Floyd-Warshall?
  A: After step k, d[i][j] is the best path using only nodes 0..k as stops. Step k+1 depends on complete results of step k. With k inside, some pairs use unfinished values.
- Q: How can you find currency arbitrage with shortest paths?
  A: Use edge weight −log(rate). Multiplying rates becomes adding weights, and a cycle with a product above 1 becomes a negative cycle, which Bellman-Ford detects.
### Read
- [cp-algorithms: Floyd-Warshall](https://cp-algorithms.com/graph/all-pair-shortest-path-floyd-warshall.html)

## Day 65: Bipartite graphs, bridges and Euler paths
Goal: Handle three special graph questions that senior interviewers like.
Time: 125 minutes
### Learn
- **Two-colouring** — A graph splits into two sides with no edge inside a side exactly when it has no odd cycle. Colour by BFS and fail if two neighbours share a colour. Start from every component, not just node 0.
- **Bridges (Tarjan)** — `low[v]` is the earliest node reachable from v's subtree without using the edge to its parent. The edge u–v is a bridge when `low[v] > time[u]`: nothing below can climb back. One DFS, O(V+E).
- **Euler path** — To use every EDGE once, run Hierholzer: follow edges until stuck, add nodes while backing out, then reverse. Using every NODE once (Hamilton) is far harder. Know the difference.
### Pattern
```python
def bridges(n, graph):
    time, low, out, clock = [-1] * n, [0] * n, [], 0
    def dfs(u, parent):
        nonlocal clock
        time[u] = low[u] = clock
        clock += 1
        for v in graph[u]:
            if v == parent:        # assumes no parallel edges
                continue
            if time[v] == -1:
                dfs(v, u)
                low[u] = min(low[u], low[v])
                if low[v] > time[u]:
                    out.append((u, v))
            else:
                low[u] = min(low[u], time[v])
    for i in range(n):
        if time[i] == -1:
            dfs(i, -1)
    return out
```
### Solve
- 785 — BFS colouring over all components.
- 1192 — Hard. Bridges in a network.
- 332 — Hard. Hierholzer with sorted tickets.
### Prove
- Q: Where do bridges matter in real systems?
  A: They are single points of failure: one network link whose loss splits the system. Finding them shows where to add a spare link.
- Q: Why does a graph with an odd cycle fail two-colouring?
  A: Colours must alternate along the cycle. After an odd number of steps, the start would need both colours. Without odd cycles, colouring by distance parity always works.
### Read
- [cp-algorithms: Finding bridges](https://cp-algorithms.com/graph/bridge-searching.html)
- [cp-algorithms: Eulerian path](https://cp-algorithms.com/graph/euler_path.html)

## Day 66: Review and mock interview 4
Goal: Choose the graph algorithm in one minute and defend it.
Time: 125 minutes
### Learn
- **Graph decision list** — Write it from memory: nodes, edges, weights, directed or not, one source or many, what is asked. Then choose: equal weights BFS, order Kahn, groups union-find, weights Dijkstra, limits put into the state.
- **Model first, code later** — In graph interviews most marks come from the modelling. Say "a node is ..., an edge exists when ..., the cost is ..." before writing any line. Practise this on five solved problems.
### Solve
- redo 210 — 12 minutes, Kahn from memory.
- redo 743 — 12 minutes, Dijkstra from memory.
- 815 — Unseen and hard, 35 minutes. Are the nodes stops or buses?
- 827 — Unseen and hard, 35 minutes. Label the islands first.
### Prove
- Q: How do you present a graph solution to an interviewer?
  A: Define nodes, edges and weights, name the question type (reachability, order, shortest path, grouping), pick the algorithm with a reason, then give the cost in V and E for the real input size.
- Q: DFS works but hits the recursion limit. What now?
  A: Use an explicit stack or switch to BFS. In Python the default limit is 1000, so a 300×300 grid (90,000 cells) can overflow it.
### Read
- [Tech Interview Handbook: graph cheatsheet](https://www.techinterviewhandbook.org/algorithms/graph/)
