# Phase: Distributed Systems
Outcome: You can reason about consistency, ordering, consensus and messaging under failure, and choose the cheapest guarantee that keeps a product correct.

## Day 35: CAP, PACELC and Consistency Models
Goal: For each feature, name the consistency it needs, and say what a user would see if you gave it less.
Time: 70 minutes

### Learn
- **CAP stated correctly** — Ana and Ben run two shops with one stock list, and they agree on every sale by phone. Now the line is dead, and a customer in each shop wants the last lamp. Either one shop says "sorry, not now", or both sell it. That is the CAP theorem.
  Word: network partition — a cut in the network. Two groups of servers still run, but can't reach each other
  Word: CAP — consistency, availability, partition tolerance
  - "Choose two of three" is misleading. Cables break anyway. So you only choose what to do during a cut
  - CP: refuse some requests. AP: answer everything, perhaps with old data
  - The words are strict. C means linearizable, as on day 22. A means that every running server answers, also the one that is cut off
  - Choose for each operation, not for the whole company. The shop may refuse to sell the last lamp and still show its photo
  Learn: [An Illustrated Proof of the CAP Theorem (Michael Whittaker)](https://mwhittaker.github.io/blog/an_illustrated_proof_of_the_cap_theorem/) — the whole page, mostly pictures
  Done: you can tell the story of the two shops, and say why nobody can choose "consistent and available, and no partitions please".
- **PACELC** — CAP only talks about the bad day when the network is cut. PACELC adds all the normal days: if there is a Partition, choose Availability or Consistency. Else, choose Latency or Consistency. (Say "pass-elk".)
  - The second half costs you something every day. Your leader is in Virginia and a copy is in Sydney, 200 ms away. If each write waits for Sydney, each write takes 200 ms longer, although nothing is broken
  - If it doesn't wait, writing is fast, but readers in Sydney sometimes get old data
  - PA/EL means: stay available during a cut, be fast otherwise. Dynamo and Cassandra are built this way
  - PC/EC means: always correct, and pay with waiting. Spanner is the example
  - The letters describe the normal settings. Cassandra with quorum reads and writes moves towards consistency
  Learn: [Big Data World, Part 6: PACELC (JetBrains)](https://blog.jetbrains.com/blog/2021/06/11/big-data-world-part-6-pacelc/) — "PACELC theorem"
  Done: you can use PACELC to explain why a social feed copies its posts to other regions asynchronously.
- **Linearizable versus sequential** — Ana's phone shows the final score, and she shouts it to Ben. Ben reloads after that, but his phone still shows the game. A linearizable system never does this. A sequential one may.
  Word: sequential consistency — everybody sees all changes in the same order, but some people see them later than others
  - Sequential: nobody sees the final score before the last goal. But Ben can be a minute behind Ana
  - Linearizable adds real time: once a write has finished, every read that starts afterwards sees it, on every server
  - What needs linearizable: locks, unique user names, choosing a leader. There, "a minute behind" means two winners
  - Don't mix it up with serializable from day 17. That one is about whole transactions, this one about single values and real time
  Learn: [Please stop calling databases CP or AP (Martin Kleppmann)](https://martin.kleppmann.com/2015/05/11/please-stop-calling-databases-cp-or-ap.html) — "CAP uses very narrow definitions" and "Linearizability", with the football story as a picture
  Done: you can say which of the two allows Ben's old page, and name three things that must be linearizable.
- **Causal and session guarantees** — Ana asks in a chat: "Lunch?" Ben answers: "Yes." Nobody should see the "Yes" first. For this you don't need the strongest and slowest promise. There are cheaper ones in the middle.
  Word: causal consistency — if one change could have influenced another, everybody sees the two in that order
  Word: session guarantee — a promise about what one user sees, not about everybody
  - How it works: the answer carries the number of the question. A server that doesn't have the question yet holds the answer back
  - Unrelated changes may appear in different orders. If Ben and Cleo answer at the same moment, either can be first
  - Two session guarantees from day 21: read-your-writes, and monotonic reads, which means that time never runs backwards for you
  - They are cheap. The user stays with one server, or brings along the last position that they have seen
  Learn: [Eventually Consistent, Revisited (Werner Vogels, Amazon)](https://www.allthingsdistributed.com/2008/12/eventually_consistent.html) — only "Client-side Consistency"
  Done: you can name the missing guarantee: your new photo is gone after a reload, 5 comments become 4, an answer comes before its question (read-your-writes, monotonic reads, causal).
- **Eventual consistency honestly** — It promises this: if nobody writes any more, all copies are equal at some point. Notice what it doesn't say: when that is, and what you see until then.
  - So always add three things: how old the data can be, what happens with conflicts, and what the user sees
  - Example for product reviews: "99% of reviews reach the other region within 2 seconds. Each review has one author, so there are no conflicts. Another customer sees a new review a little later"
  - Good for likes, view counters and feeds
  - Wrong for stock, permissions and money. The lamp is sold twice, or a dismissed employee can still log in
  - "Eventual is fine" without the three things is a classic mistake in interviews
  Learn: [Distributed Systems 7.3: Eventual consistency (Martin Kleppmann, video)](https://www.youtube.com/watch?v=9uCP3qHNbWw) — the whole video
  Done: you can say the three things for a like counter, aloud and in 30 seconds.

### Build
- **Consistency table for a marketplace** — You decide for six features of an online marketplace how much consistency each one needs. Interviewers ask for exactly this: not one answer for the whole system, but one for each operation, with a reason that a user would understand.
  1. The situation: two regions, Virginia and Frankfurt. Each row has its leader in one region and an asynchronous copy in the other. Sometimes the connection between them is cut.
  2. Draw a table with five columns: operation, model, what a user sees if it is weaker, how you do it, and what happens during a cut.
  3. Start with this finished row. View counter. Model: eventual. If it is weaker: that isn't possible, this is the weakest. How: each region counts alone, and the numbers are merged later, as with the G-counter of day 22. During a cut: both regions go on counting, and the number shown is too low for a while.
  4. Add five rows: a login permission is taken away, a seller changes a price, the stock goes down by one, a customer writes a product review, two people chat.
  5. For "how", choose from these: read from the leader, bring along the log position (day 21), a transaction, or an asynchronous copy.
  6. Look at the price again and split it into two moments. Somebody who is only looking may see an old price. What must happen in the moment when they pay?
  7. Write A (stays available) or C (stays consistent) behind each row, for the time of the cut. Add one sentence that an angry or happy user could say, such as "I paid for a lamp that doesn't exist".
  Done: six rows without empty fields. At least two rows say A and at least two say C, each with a sentence from a user. Stock and permissions are the clearest cases for C, the view counter and reviews for A. If you decided differently, you can defend it in two sentences.

### Prove
- Q: Is a database that is CP unavailable during a partition?
  A: Not completely. The side with the majority of the servers goes on. The smaller side refuses everything that could break linearizability, so clients that can only reach that side get errors. How bad this is depends on two things: how fast a new leader is found, and whether clients can find a way to the larger side.
- Q: What is the difference between linearizable and serializable?
  A: Linearizable is about one value and real time: once a write has finished, every later read sees it. Serializable is about transactions with many values: the result is the same as if they had run one after the other. But that order doesn't have to match real time. If you have both together, it is called strict serializability, and Spanner offers it.
- Q: A user blocks someone, then posts a photo. Which guarantee matters?
  A: Causal order, across two different pieces of data. The block came first, so it must count before anybody can see the photo. If the photo reaches another region before the block, the blocked person sees it. One fix is to check the block at its leader. Another is to send a version along with the photo, so that a server waits until it knows that block.

### Read
- [Jepsen: Consistency models](https://jepsen.io/consistency/models) — a map of all models, from weak to strong. Click on one to read a short description
- [Problems with CAP, and Yahoo's little known NoSQL system (Daniel Abadi)](http://dbmsmusings.blogspot.com/2010/04/problems-with-cap-and-yahoos-little.html) — the blog post that invented PACELC. The first half is enough

## Day 36: Clocks and Ordering Events
Goal: Decide which kind of clock puts the events of a system in order, and spot designs where a wrong clock loses data.
Time: 70 minutes

### Learn
- **Physical clocks lie** — Set two cheap clocks to the same time, and look again after a month. They disagree. Computers have the same problem. NTP from day 33 only makes the error small.
  Word: drift — how fast a clock runs away from the right time. An error of 50 millionths is about 4 seconds per day
  Word: wall clock — the time of day, in Python `time.time()`. A correction can make it jump, even backwards
  Word: monotonic clock — a counter that only goes forward, in Python `time.monotonic()`. It means nothing on another computer
  - How large is the error that remains? With NTP over the internet, a few milliseconds on a good day, much more on a bad one
  - For "how long did it take?" and for timeouts, use the monotonic clock. Use the wall clock to show a date
  - Never let wall clocks decide which write wins. On day 22, a clock that was 5 seconds fast made the older address win
  Learn: [Distributed Systems 3.2: Clock synchronisation (Martin Kleppmann, video)](https://www.youtube.com/watch?v=mAyW-4LeXZo) — the whole video
  Done: you can say which clock you use for a timeout, for a date on a receipt, and for "which write was first?" (neither).
- **Happened-before** — If clocks lie, what can you still know for sure? One thing: a message is sent before it arrives. From this small fact, Leslie Lamport built a whole order of events.

  ```
  A:  a1 ----- a2 (sends "hi")
                 \
  B:  b1 -------- b2 (gets "hi") ----- b3
  ```

  Word: happened before — event x could have influenced event y. The opposite is concurrent, as on day 22
  - Rule 1: on one computer, the order is known. So a1 happened before a2
  - Rule 2: sending happened before receiving, so a2 before b2
  - Rule 3: it works like a chain. So a1 happened before b3
  - But b1 and a2 are concurrent. Neither could know about the other, whatever the clocks say
  - Most questions about order really mean this: could x have caused y?
  Learn: [Distributed Systems 3.3: Causality and happens-before (Martin Kleppmann, video)](https://www.youtube.com/watch?v=OKHIdpOAxto) — the whole video
  Done: you can find all events in the drawing that are concurrent with b1 (a1 and a2).
- **Lamport clocks** — Everybody numbers their letters. Whoever gets a letter with a higher number continues from there. So an answer always has a higher number than its question.
  Word: Lamport clock — a counter on each computer that travels with every message
  - The rules: add 1 for each event, and send the number along. When a message arrives, take the larger of both numbers and add 1
  - Example: you are at 3, and a message with 7 arrives. You go on with 8. If you are at 9, you go on with 10
  - The promise: if x happened before y, then x has the smaller number
  - The trap: it doesn't work the other way round. A smaller number doesn't prove that x came first
  - Equal numbers? Let the name of the computer decide
  Learn: [Lamport Clocks (Kevin Sookocheff)](https://sookocheff.com/post/time/lamport-clock/) — "The Algorithm" and "Using Lamport Clocks to Version Values"
  Done: you can number the five events in the drawing above (a1 is 1, a2 is 2, b1 is 1, b2 is 3, b3 is 4), and show a pair where the smaller number proves nothing (b1 and a2).
- **Vector clocks** — A Lamport number hides who knew what. So keep one counter for each computer. It is the version vector from day 22, but now it counts every event and not only the changes to one value.
  - On each event, a computer raises its own place. When a message arrives, it also takes the larger number in every place
  - x happened before y if no number in x is larger and at least one is smaller: [2, 0] and [2, 3]
  - If each side has a larger number somewhere, they are concurrent: [2, 0] and [0, 1]
  - So vectors answer the question exactly, in both directions
  - The price: one number for each computer that writes. With 10,000 phones this is too much. So systems count the few servers that hold copies, not the clients, and carefully delete old places
  Learn: [Distributed Systems 4.1: Logical time (Martin Kleppmann, video)](https://www.youtube.com/watch?v=x-D8iFU1d-o) — it repeats Lamport clocks first, and then shows vector clocks
  Done: you can write the vectors for a2, b1 and b3 in the drawing, as [A, B]: [2, 0], [0, 1] and [2, 3].
- **Hybrid clocks and TrueTime** — Lamport numbers don't tell you the time of day. But a database wants both: the right order, and a question such as "how did it look at 10:00?" There are two famous answers.
  Word: hybrid logical clock — a wall time plus a small counter. CockroachDB uses it
  Word: TrueTime — Google's clock for Spanner. It answers with a span, such as "between 10:00:00.001 and 10:00:00.006"
  - Hybrid example: a message stamped 105 ms arrives, but your clock says 100. You don't go back. You stamp your event (105, 1), and then (105, 2), until your clock has passed 105
  - TrueTime is honest about its error, and atomic clocks and GPS keep that error at a few milliseconds
  - Spanner takes the latest possible time as its stamp, and waits until that time has surely passed. Only then does it say "saved". So a smaller error means a shorter wait
  Learn: [TrueTime (Kevin Sookocheff)](https://sookocheff.com/post/time/truetime/) — "Representing TrueTime" and "Leveraging the Uncertainty Interval"
  Done: you can explain why Google pays for atomic clocks: the smaller the error, the shorter every write in Spanner has to wait.

### Build
- **Clock simulator** — Three computers with wrong clocks send each other messages. You give every event three stamps, and then you check which stamp tells the truth. In a simulation you know the truth, and that is why it teaches more than any real system.
  1. Create `clocks.py` with this. The set `before` is the truth: it holds the numbers of all events that happened before this one.

  ```
  import random
  from itertools import combinations

  OFFSET = [0, 25, -15]            # how wrong each wall clock is, in ms
  lamport = [0, 0, 0]
  vector = [[0, 0, 0] for _ in range(3)]
  last = [None, None, None]        # the newest event of each computer
  inbox = [[], [], []]             # (arrival time, the event that sent it)
  events = []

  def event(p, t, sent=None):      # sent is only given when p receives
      before = set()
      for e in (last[p], sent):
          if e:
              before |= e["before"] | {e["id"]}
      # steps 2 and 3 come here
      e = {"id": len(events), "p": p, "wall": t + OFFSET[p],
           "before": before, "lamport": lamport[p], "vector": vector[p][:]}
      events.append(e)
      last[p] = e
      return e

  for t in range(300):             # one event in each millisecond
      p = random.randrange(3)
      other = random.choice([q for q in range(3) if q != p])
      if inbox[p] and inbox[p][0][0] <= t:
          event(p, t, inbox[p].pop(0)[1])
      elif random.random() < 0.5:
          inbox[other].append((t + random.randint(1, 10), event(p, t)))
      else:
          event(p, t)
  ```

  2. Write the Lamport rule: if `sent` is given, first set `lamport[p]` to the larger of itself and `sent["lamport"]`. Then, in every case, add 1.
  3. Write the vector rule in the same way: with `sent`, take the larger number in every place. Then add 1 to place `p`.
  4. Take `compare(a, b)` from day 22. It answers "same", "a is newer", "b is newer" or "concurrent".
  5. Go through `combinations(events, 2)`. In each pair, `a` was made first. If `a["id"]` is in `b["before"]`, then a happened before b. If not, they are concurrent.
  6. Count four things: pairs in which a happened before b but the wall time of a is not smaller, the same for Lamport, concurrent pairs with different Lamport numbers, and pairs for which `compare` gives a wrong answer.
  7. Print one complete example of the first error and one of the third. Then set all offsets to 0 and run it again.
  Done: of 44,850 pairs, the vectors get every single one right. Lamport never puts a cause behind its effect, but gives different numbers to more than 80% of the concurrent pairs, as if one came first. Wall time is wrong for hundreds of pairs, and for none when all offsets are 0. You can explain both printed examples.

### Prove
- Q: Two servers log events at 10:00:00.005 and 10:00:00.010. Which came first?
  A: You can't know. The clocks of two servers can easily differ by more than these 5 milliseconds. If one event caused the other through a message, a Lamport number or a vector shows it. So does a trace, which is a record of one request on its way through all servers. If you need a definite order, send both events through one place that numbers them, such as one log.
- Q: Why do lease timeouts use a monotonic clock?
  A: A wall clock can jump when it is corrected. Then a lease could end too early, or seem valid for too long. A monotonic clock only goes forward, so a duration measured with it is right. But its numbers mean nothing on another computer. So you send "valid for 10 seconds", never "valid until 84,213".
- Q: Why does Spanner wait before confirming a commit?
  A: It gives the transaction the latest time that it could be right now. Then it waits until this time has passed for certain, on every server. So each transaction that starts later gets a larger stamp. That gives the real order without asking all servers. How long it waits depends on how small the error of the clocks is.

### Read
- [Time, Clocks, and the Ordering of Events in a Distributed System (Leslie Lamport, 1978)](https://lamport.azurewebsites.net/pubs/time-clocks.pdf) — the famous paper behind today. Read the parts about the partial ordering and about logical clocks
- [Hybrid Logical Clock (Sergei Turukin)](https://sergeiturukin.com/2017/06/26/hybrid-logical-clocks.html) — "Hybrid clocks" explains how time and counter share 64 bits
- [Spanner, TrueTime and the CAP Theorem (Eric Brewer, Google)](https://research.google/pubs/spanner-truetime-and-the-cap-theorem/) — by the person who invented CAP. It connects today with yesterday

## Day 37: Failure Detection and Gossip
Goal: Notice dead servers quickly, without throwing out servers that are only slow.
Time: 65 minutes

### Learn
- **Slow and dead look identical** — You call a friend, and nobody answers. Is the phone broken, is your friend asleep, or is the line bad? You can't hear the difference. A server that waits for an answer has exactly this problem.
  Word: failure detector — the part of a system that decides which servers are down. It always guesses
  - Four different stories, one silence: the server crashed, the message was lost, the answer was lost, or the server is busy
  - Busy can be harmless. A long garbage collection stops a program for some seconds, and then it goes on as if nothing had happened
  - A short timeout gives false alarms, and each one may start a needless failover. A long timeout means that users wait
  - So no timeout is right. Plan for the mistake: whatever you do with a "dead" server must be safe even if it still runs
  Learn: [Distributed Systems 2.4: Fault tolerance (Martin Kleppmann, video)](https://www.youtube.com/watch?v=43TDfUNsM3E) — the whole video. It begins with availability and ends with failure detectors
  Done: you can name the four stories behind a missing answer, and say what goes wrong with a timeout of 1 second and with one of 5 minutes.
- **Heartbeats and phi accrual** — The simple rule: each server says "I'm here" every second, and after 3 missing messages it counts as dead. But on a shaky connection, 3 seconds of silence are normal. On a good one, they are alarming.
  Word: phi accrual — a detector that learns the usual gaps and answers with a level of suspicion, called phi (φ), not with yes or no
  - Phi 1 means: a gap this long still happens in about 1 of 10 cases. Phi 2 means 1 of 100, and phi 3 means 1 of 1,000
  - You only choose the limit. Cassandra uses 8 by default
  - So the same limit works on a fast and on a slow network
  - Who listens to the heartbeats? One watcher for 5,000 servers is a bottleneck. And if its own network is bad, it declares healthy servers dead
  Learn: [Phi Accrual Failure Detection (Arpit Bhayani)](https://arpitbhayani.me/blogs/phi-accrual/) — the whole page. You can skip the formulas in "Estimating the probability of receiving another heartbeat"
  Done: you can explain why a fixed limit of 3 seconds is wrong for two different networks, and what phi does better.
- **Gossip spreading** — You met gossip on day 25: each node tells random others what it knows. Why is that so fast? Because those who know it tell others too, the number of nodes that know it grows like an epidemic.
  - In a test where every node tells 3 random others per round, 200 nodes know the news after about 6 rounds, and 5,000 nodes after about 10
  - So 25 times as many nodes need only 4 rounds more. Each node sends the same few messages, and there is no centre that can break
  - The price: for some seconds, the nodes believe different things
  - Which news is newer? Every node counts up its own entry. The higher number wins
  - After a restart this counter begins at 0 again. So a second number, the generation, grows with each restart and is compared first
  Learn: [Gossip Protocol Explained (High Scalability)](https://highscalability.com/gossip-protocol-explained/) — "Strategies to Spread a Message through Gossip Protocol" and "Gossip Protocol Performance"
  Done: you can explain with an epidemic why ten times more nodes need only a few more rounds.
- **SWIM protocol** — One unanswered call is a weak reason to declare somebody dead. So a node asks around first: "Can one of you reach node 7?" That is SWIM, and Consul, a tool that tracks which servers are up, builds on it.
  Word: suspect — the state between alive and dead: "I can't reach it, does anybody know more?"
  Word: incarnation number — a counter that only the node itself may raise. It uses it to say "I'm alive, forget the older news"
  - Each second, a node pings one random node. If nothing comes back, it asks 3 others to ping it. So one bad connection is not enough
  - Still no answer? Then it spreads "suspect" by gossip. The suspect hears this and can deny it
  - Only after a waiting time without a denial does the node count as dead
  - If 5% of all messages get lost, 1 ping in 10 fails. With 3 helpers it is 1 in 1,600
  Learn: [SWIM: The scalable membership protocol (Brian Storti)](https://www.brianstorti.com/swim/) — the whole page
  Done: you can tell the story of node 7, which sleeps for 3 seconds, from the first missed ping to its denial.
- **Partial and grey failures** — Some servers are neither alive nor dead. The disk is ten times slower, or only half of the others can reach them. But they still answer every health check with "I'm fine".
  Word: grey failure — a server that looks healthy to the checker, but not to the users
  - "The program runs" says little. Measure real work: how many requests succeed, and how long do they take?
  - Ask the callers. They feel the problem, the sick server often doesn't
  - Compare each server with the others, and take out the one that is much worse
  - But set a limit, for example 10% of the servers. If the database is slow, all servers look sick, and without a limit you would switch off everything
  Learn: [Implementing health checks (Amazon)](https://aws.amazon.com/builders-library/implementing-health-checks/) — "Small failures with outsized impact", "Anomaly detection" and "Fail open"
  Done: you can describe a server that passes its health check and still hurts users, and say who would notice it first.

### Build
- **Gossip and SWIM simulation** — You run 200 nodes on your laptop. One is dead, one sleeps for 3 seconds, and 5% of all messages get lost. Then you compare three detectors. You will see why one missed ping is never enough.
  1. Create `swim.py` with this start. One round is one second. A view holds what a node believes about the others. `learn` accepts only newer news, and `nonlocal` lets `hop` change the counter of `run`.

  ```
  import random

  N, LOSS, ROUNDS = 200, 0.05, 30      # node 0 is dead, node 1 sleeps in rounds 1 to 3
  RANK = {"alive": 0, "suspect": 1, "dead": 2}

  def run(helpers, wait):
      view = [{} for _ in range(N)]    # view[me][node] = (number, status): what me believes
      heard = [{} for _ in range(N)]   # the round in which me heard it
      r, messages, wrong, known = 0, 0, set(), None

      def get(me, node):
          return view[me].get(node, (0, "alive"))

      def up(n):
          return n != 0 and not (n == 1 and r <= 3)

      def hop(a, b):                   # one message from a to b. True if it arrives
          nonlocal messages
          messages += 1
          return up(b) and random.random() > LOSS

      def learn(me, node, news):       # me hears news about node
          if node == me and news[1] != "alive" and news[0] >= get(me, me)[0]:
              news = (news[0] + 1, "alive")          # "I am not dead!"
          old = get(me, node)
          if (news[0], RANK[news[1]]) > (old[0], RANK[old[1]]):
              view[me][node], heard[me][node] = news, r
              if news[1] == "dead" and node != 0:
                  wrong.add(node)
  ```

  2. Add the loop inside `run`: for every round `r` from 1 to `ROUNDS`, and for every node `me` that is `up`. Pick a random `peer` that is not `me` and that `me` doesn't believe to be dead. The ping is `ok = hop(me, peer) and hop(peer, me)`. If it works, both tell each other everything: call `learn` for each entry of the other view. Loop over `list(....items())`, because the views change while you read them.
  3. If the ping failed, ask `helpers` random nodes. For each helper `h`, four messages must arrive: me to h, h to peer, peer to h, h to me. One helper with success is enough.
  4. Still no answer? `learn` that the peer is "suspect", or at once "dead" if `wait` is 0. Use the number that `me` knows from `get(me, peer)`.
  5. At the beginning of each turn, look through the view of `me`. A suspicion that is `wait` rounds old or older becomes "dead", with the same number.
  6. After each round, count how many living nodes know that node 0 is dead. Keep the first round with at least 99% of them in `known`. At the end, return `known`, `len(wrong)` and `messages / N / ROUNDS`.
  7. Run each detector 20 times: `run(0, 0)` is the plain ping, `run(3, 0)` adds helpers, `run(3, 12)` adds the suspicion. Make a table with the average of the three results.
  Done: the plain ping finds the dead node after about 7 rounds, but it also declares more than 180 healthy nodes dead at some time. With helpers it is about 5, and the sleeping node is usually one of them. With suspicion it is 0 in all 20 runs. The price is about 17 rounds and 3 messages per node and round, where the plain ping sends 2.

### Prove
- Q: How quickly should you declare a database leader dead?
  A: I weigh the waiting time of the users against needless failovers. Often it is several missed heartbeats over some seconds, and in any case longer than a normal pause. But the data must be safe even if I am wrong. So the new leader needs a majority, and the old one is fenced, which means that it can't write any more. Then a false alarm costs a few seconds, but no data.
- Q: When would you not use gossip?
  A: When all nodes must agree at the same moment, for example on one leader or on the owner of a lock. Gossip news arrives at different times, so two nodes can act on different beliefs. For such decisions I use consensus: a majority votes, and only one result is possible. Gossip is good for hints in large groups, such as who is up and who is busy.
- Q: A node passes health checks, but its requests time out. What is happening?
  A: This is a grey failure. The path of the health check works, but the path of the real requests has a problem, such as a slow disk, a pool with no free connections, or a network that is half broken. I look at errors and waiting times as the callers see them. Or I let the check do a small piece of real work. Then I take the node out for a while, with a limit on how many may be out at once.

### Read
- [SWIM: Scalable Weakly-consistent Infection-style Process Group Membership](https://www.cs.cornell.edu/projects/Quicksilver/public_pdfs/SWIM.pdf) — the original paper, short and readable. Compare its suspicion with yours
- [Gray Failure: The Achilles' Heel of Cloud-Scale Systems (Microsoft)](https://www.microsoft.com/en-us/research/publication/gray-failure-achilles-heel-cloud-scale-systems/) — a short paper about failures that health checks miss. The page links to the PDF

## Day 38: Raft 1 - Elections and Log Replication
Goal: Play through a Raft election and a copied write by hand, including a leader that crashes in the middle.
Time: 75 minutes

### Learn
- **The replicated state machine idea** — Two cooks with the same list of steps, in the same order, make the same cake. Servers too: if all of them run the same commands in the same order, they all hold the same data.
  Word: state machine — here: a program whose state depends only on the commands so far. So no random numbers, and no look at the clock
  Word: consensus — several servers agree on one result, and nobody can change it later
  - So the whole problem becomes smaller: agree on one list of commands, the log
  - A majority must agree. Of 3 servers that is 2, so one may fail. Of 5 it is 3, so two may fail
  - Of 4 servers you need 3, and still only one may fail. So people take odd numbers
  - Paxos is the older method with the same result. Raft was designed to be easier to understand. Both allow servers that crash, but not servers that lie
  Learn: [Implementing Raft: Part 0 (Eli Bendersky)](https://eli.thegreenplace.net/2020/implementing-raft-part-0-introduction/) — "Replicated State Machines" and "Consensus module and Raft log"
  Done: you can say how many servers may fail with 3, 4, 5 and 7 servers (1, 1, 2 and 3).
- **Terms and roles** — Each server plays one of three parts. Followers only listen and answer. A candidate asks for votes. The leader gives the orders. And time is cut into numbered pieces, like the terms of a president.
  Word: term — a number that goes up with every new election. Each term has one leader, or none
  - Every message carries the term of its sender. It works like the Lamport clock of day 36: whoever sees a higher number takes it over
  - A leader that sees a higher term knows that it has been replaced. It becomes a follower at once
  - A message with a lower term is refused
  - So an old leader that wakes up after a long sleep can't do harm. Its first message gets the answer: "We are in term 8 already"
  Learn: [Understanding Raft (Shubham Arora)](https://arorashu.github.io/posts/raft.html) — "Leaders, Candidates and Followers" and "Time"
  Done: you can say what a leader of term 5 does when it receives a message from term 7, and what a server in term 7 does with a message from term 5.
- **Leader election** — The leader sends a heartbeat several times per second. When a follower hears nothing for too long, it becomes a candidate and says: "I want to lead term 6. Who votes for me?"
  Word: split vote — two candidates ask at the same time, and neither gets a majority
  - The steps: raise the term, vote for yourself, ask all others. With a majority you are the leader, and your heartbeats tell everybody
  - Each server has one vote per term, for the first who asks. Two majorities always share a server, so two leaders in one term are impossible
  - Each server waits for a random time, in the paper 150 to 300 ms. So usually one wakes up first, and a split vote is rare
  - The vote must be on the disk before the answer goes out. A server that restarts and forgets its vote could vote twice, and then there could be two leaders
  Learn: [Understanding Raft (Shubham Arora)](https://arorashu.github.io/posts/raft.html) — "Leader Election". Skip the code in Go
  Done: you can play an election with five coins on a table, once with a clear winner and once with a split vote.
- **Log replication and commit** — All writes go to the leader. It adds the command to its log and sends it to the others. Once a majority has stored it, it is committed: it can't get lost any more. Then the leader runs it and answers the client.
  - With each new entry, the leader says what comes before it: "after position 3 from term 3". If the follower has something else there, it refuses
  - Then the leader goes back step by step until both agree. From there, its own log replaces the other one. In brackets is the term:

  | Position | 1 | 2 | 3 | 4 |
  |---|---|---|---|---|
  | leader | x (1) | y (1) | z (3) | w (3) |
  | follower before | x (1) | y (1) | q (2) | |
  | follower after | x (1) | y (1) | z (3) | w (3) |

  - Is q a loss? No. It never had a majority, so no client was told "saved"
  Learn: [Understanding Raft (Shubham Arora)](https://arorashu.github.io/posts/raft.html) — "Log Replication"
  Done: you can explain with the table why the follower refuses w at first, and when it accepts it.
- **What the client experiences** — How long does a write take? The leader needs one round trip to the majority, and they must write to their disks. The slowest servers don't matter, because nobody waits for them.
  - With 5 servers, the leader waits for the 2 fastest others. In one region this takes a few milliseconds or less
  - With servers on three continents, each write can take 100 ms or more. So keep the majority close together
  - The dangerous moment: the leader commits your payment and dies before it answers. You don't know whether it worked, and you send it again
  - The fix: each command carries the client's ID and a running number. If the servers have seen "client 7, number 42" already, they don't run it twice, but give the old answer again
  Learn: [Implementing Raft: Part 5 (Eli Bendersky)](https://eli.thegreenplace.net/2024/implementing-raft-part-5-exactly-once-delivery/) — "The problem with client retries - demonstrated with APPEND" and "Solving the retry problem with command de-duplication"
  Done: you can say why a slow fifth server doesn't slow down the writes, and how a retry becomes safe.

### Build
- **Raft election in Python** — You build five nodes that elect leaders, and then you attack them with crashes and network cuts. The time in this program is not real. It jumps from one event to the next, so 1,000 runs need only a few seconds.
  1. Create `raft.py` with this. `heapq` always gives you the event with the smallest time. `side` cuts the network: nodes with different numbers can't reach each other. `lambda:` packs a call, so that it can run later.

  ```
  import heapq, random
  from itertools import count

  class Sim:
      def __init__(self, show=False):
          self.now, self.queue, self.order = 0, [], count()
          self.show, self.down, self.side = show, set(), [0] * 5
          self.leaders = {}                 # term: set of leaders
          self.commits = []                 # (time, leader) for each answered heartbeat
          self.nodes = [Node(self, i) for i in range(5)]

      def after(self, ms, action):          # do action() in ms milliseconds
          heapq.heappush(self.queue, (self.now + ms, next(self.order), action))

      def run(self, until):
          while self.queue[0][0] <= until:
              self.now, _, action = heapq.heappop(self.queue)
              action()
          self.now = until

      def send(self, a, b, kind, term):
          def arrive():
              if b not in self.down and self.side[a] == self.side[b]:
                  self.nodes[b].receive(a, kind, term)
          if self.side[a] == self.side[b]:
              self.after(random.uniform(2, 10), arrive)

      def log(self, node, text):
          if self.show:
              print(f"{self.now:6.0f} ms  node {node.me}  term {node.term}  {text}")

  class Node:
      def __init__(self, sim, me):
          self.sim, self.me = sim, me
          self.term, self.voted = 0, None   # a real node saves these two on disk
          self.role, self.votes, self.timer = "follower", set(), 0
          self.reset_timer()

      def reset_timer(self):                # only the newest timer counts
          self.timer += 1
          number = self.timer
          self.sim.after(random.uniform(150, 300), lambda: self.timeout(number))

      def tell_all(self, kind):
          for b in range(5):
              if b != self.me:
                  self.sim.send(self.me, b, kind, self.term)
  ```

  2. Write `timeout(self, number)` in `Node`. If `number` is not the newest timer, or the node is leader or down, return. Otherwise become candidate: raise the term, vote for yourself (`voted`, and `votes` with your own number), set a new timer and `tell_all("vote?")`.
  3. Write `heartbeat(self, term)`. If the node is still leader in this term and not down, set `self.acks = {self.me}`, `tell_all("heartbeat")`, and use `after` to do the same again in 50 ms.
  4. Write `receive(self, a, kind, term)`. First the rules for all messages. Higher term: take it over, forget the vote, become follower, set a new timer. Lower term: send back "old" and stop.
  5. Then the four kinds. "vote?": if you have not voted for anybody else, vote for `a`, set a new timer and send "yes". "yes": a candidate collects it, and with 3 votes it becomes leader, adds itself to `sim.leaders` for this term, and starts its heartbeat. "heartbeat": become follower, set a new timer, send "ok". "ok": a leader collects it in `acks`, and when there are exactly 3, it adds `(now, me)` to `sim.commits`. At this moment a real leader could commit a write.
  6. Call `log` in the interesting places. Then make `Sim(show=True)`, run it until 1,000 ms, put the leader into `down`, and go on until 2,000. Read the story aloud. Repeat it 1,000 times without printing, and measure the time from the crash to the next leader: call `run(sim.now + 1)` until there is one.
  7. Cut the network: put the leader and one other node on side 1, run for 2 seconds, and join them again. Then 1,000 random runs with 20 attacks each, and a random wait of 50 to 400 ms before each: cut, join, take a node down, or bring one back as a follower with a new timer. Never have more than 2 nodes down.
  Done: in 1,000 random runs, no term ever has two leaders. An election takes about 180 ms on average. While the network is cut, the old leader still believes that it leads, but adds nothing to `commits` (answers from the last 20 ms before the cut may still count). After the join, it steps down within a moment, and exactly one leader is left.

### Prove
- Q: Why does Raft need a majority and not just two copies?
  A: Two majorities always have at least one server in common. So among the voters of a new leader, there is always one who knows each committed entry. And two candidates can't both win the same term. If any two of five were enough, one pair could decide A while another pair decides B.
- Q: A leader is cut off with one follower out of five nodes. What happens to its writes?
  A: It can still add them to its own log, but they only reach two servers. That is not a majority, so nothing is committed, and the clients get a timeout. The other three elect a new leader with a higher term. When the network is back, the old leader sees this term and steps down. Its uncommitted entries are replaced.
- Q: Does adding nodes to a Raft cluster make writes faster?
  A: No. Every write still goes through one leader. Now it must send to more followers and wait for a larger majority. More nodes only mean that more of them may fail. For more writes per second, split the data into many parts, each with its own small Raft group, and spread the leaders over the machines.

### Read
- [In Search of an Understandable Consensus Algorithm](https://raft.github.io/raft.pdf) — the Raft paper. Today sections 5.1 to 5.3, tomorrow the rest
- [Raft visualisation](https://raft.github.io/) — under "Raft Visualization", click on servers to stop them, and watch the election
- [The Secret Lives of Data: Raft](https://thesecretlivesofdata.com/raft/) — you saw this animation on day 31. Watch it again, and you will notice the terms and timeouts

## Day 39: Raft 2 - Safety, Membership, etcd and ZooKeeper
Goal: Explain the finer safety rules of Raft, and use a service such as etcd in the right way in a design.
Time: 75 minutes

### Learn
- **Election restriction** — A new leader copies its own log to everybody. So it must not miss a committed entry. Raft checks this in the vote: I only choose you if your log is at least as new as mine.
  - Compare the term of the last entry first. Only if it is equal, the longer log is newer. Here are the terms of all entries:

  | Server | 1 | 2 | 3 | 4 | 5 |
  |---|---|---|---|---|---|
  | A | 1 | 1 | 2 | | |
  | B | 1 | 1 | 1 | 1 | 1 |
  | C | 1 | 1 | 2 | 2 | |

  - B has the longest log, but its last term is only 1. So it can't win
  - Why this is enough: a committed entry is on a majority, and a winner needs a majority. They share a server, which refuses everybody without the entry
  Learn: [Distributed Systems 6.2: Raft (Martin Kleppmann, video)](https://www.youtube.com/watch?v=uXEYuDwm7e4) — the whole video: yesterday as code, plus the check before a vote
  Done: you can say who can become leader (A with the vote of B, and C, but not B).
- **Commit rule for old terms** — Yesterday's rule: on a majority means committed. There is one famous exception. X is from term 1, Y from term 2:

  | What happens | A | B | C |
  |---|---|---|---|
  | Term 1: A leads, saves X, crashes | X | | |
  | Term 2: C leads, saves Y, crashes | X | | Y |
  | Term 3: A leads again, copies X to B, crashes | X | X | Y |
  | Term 4: C leads again and copies Y | X | Y | Y |

  Word: no-op — a command that does nothing
  - In term 3, X was on two of three servers, but it got lost. Y has the higher term, so C could win
  - So a leader never counts the copies of an older entry. It commits one of its own term, and then everything before it is safe too
  - That is why a new leader writes a no-op at once
  Learn: [Why Raft Can't Safely Commit Old-Term Entries (Abdellani)](https://dev.to/abdellani/why-raft-cant-safely-commit-old-term-entries-370p) — the same story with pictures
  Done: you can explain why C could not win term 4 if A had also copied a no-op of term 3 to B.
- **Linearizable reads** — A leader is cut off from the others. They have already chosen a new one, and the price has changed from 10 to 12 euros. But the old leader doesn't know this. If you ask it, it still says 10.
  Word: ReadIndex — before it answers, the leader asks the others: "Am I still your leader?" It needs a yes from a majority
  Word: leader lease — after such a yes, nobody else can be elected for a short time. Until then, the leader answers alone
  - ReadIndex costs one round trip, but no write to the disk
  - The lease saves the round trip. But it trusts that all clocks run at nearly the same speed, and you know from day 36 that clocks drift
  - Followers can help too. They ask the leader how far the log is committed, wait until they have reached this position, and then answer
  Learn: [How TiKV Uses "Lease Read" (TiKV blog)](https://tikv.org/blog/lease-read/) — "ReadIndex Read" and "Lease Read". A "Region" is one copy of a Raft group there
  Done: you can name the three ways to read, and say what each one costs or trusts.
- **Snapshots and membership change** — Two practical problems. The log grows for ever, and sometimes you must replace a server while everything is running.
  Word: joint consensus — a step in between, in which the old and the new group must both agree
  - A server saves its whole state as a snapshot and deletes the log before it. A follower that is too far behind gets the snapshot
  - Going from 3 servers straight to 5 is dangerous. For a moment, A and B still think that 2 of 3 is a majority, while C, D and E already count 3 of 5. So there could be two leaders
  - Add one server at a time. Then the old and the new majority always share a server
  - A new server starts empty. Let it copy everything first, without a vote. etcd calls it a learner
  Learn: [etcd learner design (etcd docs)](https://etcd.io/docs/latest/learning/design-learner/) — "1. New Cluster member overloads Leader", "Raft Learner" and "Features in v3.4"
  Done: you can show with 3 and 5 servers how two majorities can appear, and why this can't happen from 3 to 4.
- **Using etcd and ZooKeeper** — You will hardly ever write Raft yourself. You use a small store that has it built in: etcd or ZooKeeper. Think of it as the notice board of your system. It is always right, but it is small.
  Word: watch — "tell me when this key changes", so that nobody has to ask again and again
  - Put there: who leads, which servers exist, the configuration
  - Three tools: compare-and-set, watches, and keys that vanish when their owner dies. In etcd they hang on a lease, in ZooKeeper they are called ephemeral nodes
  - Don't put there: user data, sessions or queues. Each write goes to the disks of a majority, and a few gigabytes are the limit
  - If it is down, your services should go on with the last configuration that they know. So don't ask it during every user request
  Learn: [etcd versus other key-value stores (etcd docs)](https://etcd.io/docs/latest/learning/why/) — "Using etcd for metadata" and "Using etcd for distributed coordination"
  Done: you can sort these into "etcd" or "not etcd": the current leader, shopping carts, the address of each server, chat messages.

### Build
- **Leader election with etcd or a mock** — Three workers want to be the boss, and a small store lends the title for one second at a time. You kill the boss, and then you freeze one. That shows you the most important weakness of every lease. The store below plays the part of etcd, so you need no installation.
  1. Create `election.py` with this. `campaign` is a compare-and-set: it only changes the owner if the lease is free, over, or already yours.

  ```
  import threading, time

  LEASE, BEAT = 1.0, 0.3             # seconds
  START = time.monotonic()

  def log(text):
      print(f"{time.monotonic() - START:6.2f} s  {text}")

  class Store:                       # plays the part of etcd
      def __init__(self):
          self.lock = threading.Lock()
          self.owner, self.until = None, 0

      def campaign(self, name):      # take the lease, or renew it. True if you have it
          with self.lock:            # so compare and set happen in one step
              now = time.monotonic()
              if self.owner == name or now >= self.until:
                  self.owner, self.until = name, now + LEASE
                  return True
              return False

  class Worker(threading.Thread):
      def __init__(self, name, store):
          super().__init__(name=name, daemon=True)
          self.store, self.leads, self.killed, self.freeze = store, False, False, 0
  ```

  2. Write `run(self)` in `Worker`. While it is not killed: call `self.store.campaign(self.name)` and save the answer in `self.leads`. If it leads, print with `log` that it works. Then sleep for `BEAT` seconds.
  3. Between asking and working, build in the freeze. If `self.freeze` is not 0, set it back to 0 and sleep for that long. Print when it freezes and when it wakes up.
  4. The crash: start workers A, B and C, and wait for one second. Set `killed = True` for the leader. Then look every 5 ms whether another worker leads, and print how long it took. Do this five times, each time with a new store.
  5. The freeze: set `freeze = 2.5` for the leader. For 4 seconds, look every 5 ms how many workers have `leads == True`. Print the first and the last moment with two.
  6. Half a repair: save `time.monotonic() + LEASE` before you call `campaign`. Only work if this time is not over yet. Run step 5 again. Then move the freeze behind this check, directly before the work, and run it once more.
  7. On paper: the store is down for one minute. What must the leader do, what may the others do, and what should your users notice?
  Done: after the crash, a new leader appears within 0.7 to 1.3 seconds. During the freeze, two workers believe that they lead for about 1.5 to 1.8 seconds, and the sleeper does one wrong job after it wakes up. The check in step 6 prevents this, until you move the freeze behind it. Tomorrow you close this gap.

### Prove
- Q: Why must a new Raft leader write an entry in its own term?
  A: Because it can't be sure about older entries, even if it sees them on a majority. A server with a newer term could still win and replace them. Once an entry of the leader's own term is on a majority, no such server can win any more. Then everything before it is safe too. A no-op does this at once. After that, the leader knows what is committed and can answer linearizable reads.
- Q: Should user sessions be stored in etcd?
  A: No. Each write must reach the disks of a majority, and every server holds all data. So etcd is made for small things that rarely change. Sessions change all the time, and if one is lost, the user just logs in again. I put them into Redis or a database, and keep etcd for leaders and configuration.
- Q: Your etcd cluster loses quorum. What should happen to the services depending on it?
  A: Normal requests go on, because each service remembers the last configuration and the last list of servers. New elections, deployments and changes of the configuration have to wait. A leader that can't renew its lease must stop the work that only one may do. If everything breaks at once, somebody put etcd into the path of the user requests, and that is the real mistake.

### Read
- [In Search of an Understandable Consensus Algorithm](https://raft.github.io/raft.pdf) — sections 5.4, 6, 7 and 8 today. Figure 8 shows the exception with five servers
- [etcd API guarantees (etcd docs)](https://etcd.io/docs/latest/learning/api_guarantees/) — what etcd promises for reads, watches and leases
- [ZooKeeper Recipes and Solutions](https://zookeeper.apache.org/doc/r3.9.5/recipes.html) — "Locks" and "Leader Election" with ephemeral nodes. If you have Docker, try the same exercise with a real etcd or ZooKeeper

## Day 40: Distributed Locks, Leases and Fencing
Goal: Say when a lock between servers is safe enough, and make it really safe with fencing tokens when wrong data would hurt.
Time: 65 minutes

### Learn
- **Efficiency or correctness** — A lock between servers says: "Only one of you may do this now." Before you build one, ask a simple question. What happens if, once a month, two of them do it at the same time?
  Word: distributed lock — a lock that many servers share. It lives in a store that all of them can reach, such as Redis or etcd
  - Two servers fill the same cache entry twice? You lost a second of work. That is a lock for efficiency, and a simple one in Redis is fine
  - Two servers charge the same card, or write the same file? That is a lock for correctness. Here the lock alone is never enough
  - Then the thing that you protect must check too: the database, the file store, the payment service
  - Say this difference first in an interview. It decides everything that follows
  Learn: [How to do distributed locking (Martin Kleppmann)](https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html) — "What are you using that lock for?"
  Done: you can sort these three: sending the nightly report twice, refreshing a cache, selling one seat.
- **Redis lock done properly** — One command takes the lock: `SET seat:12 a8f3 NX PX 10000`. NX means: only if nobody has it. PX 10000 means: it ends by itself after 10 seconds. And `a8f3` is a random value that only you know.
  Word: Redlock — the same lock on five separate Redis servers. You have it if at least three say yes quickly enough
  - Why the random value? You are slow, your lock ends, and Ben takes it. Now you finish and delete "your" lock, but it is Ben's
  - So delete it only if the value is still yours. Since Redis 8.4, one command does this: `DELEX seat:12 IFEQ a8f3`. Before, people used a small script
  - The weak point: Redis copies to its replica asynchronously. If the main server dies right after your `SET`, the replica doesn't know your lock and gives it to somebody else
  Learn: [Distributed Locks with Redis (Redis docs)](https://redis.io/docs/latest/develop/clients/patterns/distributed-locks/) — "Why Failover-based Implementations Are Not Enough" and "Correct Implementation with a Single Instance"
  Done: you can explain each part of the `SET` command, and tell the story of the deleted lock that belonged to Ben.
- **Leases and the pause problem** — You know leases from day 33, and yesterday you broke one. A lease is a lock with an end. Without the end, a crashed owner would block everybody for ever. With it, the owner can lose the lock without noticing.
  - The story: a worker checks its lease, and it is valid. Then it freezes for 15 seconds, for example in a garbage collection. Meanwhile, another worker gets the lease and writes. The first one wakes up and writes too
  - "So check again just before writing!" It doesn't help. The pause can come exactly between the check and the write
  - A slow network does the same. The write leaves in time, but arrives 15 seconds later
  - So the owner can never be sure. Somebody else must check, and that leads to the next topic
  Learn: [How to do distributed locking (Martin Kleppmann)](https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html) — "Protecting a resource with a lock", with a picture of the pause
  Done: you can draw both workers on a time line, and mark the moment when no check of the first one can help.
- **Fencing tokens** — A cinema gives out numbered tickets, and the door remembers the highest number so far. Whoever comes later with a lower one stays outside. Storage can work like this door.
  Word: fencing token — a number that the lock service gives out with each lock, one higher every time
  - Worker 1 gets 33 and freezes. Worker 2 gets 34 and writes, so the storage remembers 34. Worker 1 wakes up and writes with 33: refused
  - The storage must take part. In SQL, a condition on a column is enough: `WHERE id = 7 AND token <= 33`
  - Show the token already when you read. Otherwise the storage doesn't know that 34 exists, lets 33 write, and worker 2 overwrites that with its old numbers
  - Where do the numbers come from? In etcd, the revision of a key always grows, so you can use that. Redis locks give you none
  Learn: [How to do distributed locking (Martin Kleppmann)](https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html) — "Making the lock safe with fencing"
  Done: you can play the story with 33 and 34, and say who must check the number (the storage, not the workers).
- **Avoid the lock** — The best lock is often no lock. The database can already let only one win, and nothing has to expire.
  - A unique constraint: both insert "seat 12, Friday", and the second one gets an error
  - A condition in the update, from day 18: `SET stock = stock - 1 WHERE id = 7 AND stock > 0`. Zero changed rows mean "sold out"
  - A version check, also from day 18: write only if the version is still the one that you read
  - One worker for each key: all orders for product 7 go into the same queue and are done one after the other. Day 44 shows this with Kafka
  - If you need a lock after all: hold it briefly, lock "product 7" and not "all products", and don't wait for it for ever
  Learn: [I Replaced Redis Locks with Database Atomicity (DEV)](https://dev.to/gaw/i-replaced-redis-locks-with-database-atomicity-and-you-should-too-3i0m) — from "The Great Redis Lock Disaster of 2025" to "The New Approach: Beautifully Boring"
  Done: you can solve "two users book the same seat" in three ways without a lock service.

### Build
- **Break a lease, then fence it** — Two clients sell from the same stock, and one of them falls asleep with the lease in its hand. First you see the wrong number in the stock. Then you repair it with a token, and your small program does what real storage has to do.
  1. Create `fence.py` with this:

  ```
  import threading, time

  START = time.monotonic()

  def log(text):
      print(f"{time.monotonic() - START:5.1f} s  {text}")

  class LockService:
      def __init__(self):
          self.guard = threading.Lock()
          self.until, self.token = 0, 0

      def acquire(self, seconds=2):        # gives you a token, or None if it is taken
          with self.guard:
              if time.monotonic() < self.until:
                  return None
              self.until = time.monotonic() + seconds
              self.token += 1
              return self.token

  class Storage:
      def __init__(self, fenced):
          self.guard = threading.Lock()
          self.stock, self.highest, self.fenced = 10, 0, fenced

      def allowed(self, token):            # step 5 changes this
          return True

      def read(self, token):
          with self.guard:
              return self.stock if self.allowed(token) else None

      def write(self, stock, token):
          with self.guard:
              if not self.allowed(token):
                  return False
              self.stock = stock
              return True
  ```

  2. Write `client(name, sold, pause, locks, storage)`. It asks `locks.acquire()` every 0.05 seconds until it gets a token. Then it reads the stock, sleeps for `pause` seconds, and writes the stock minus `sold`. Print each step with `log`, and the token too.
  3. Without protection, `Storage(False)`: start A as a thread, with 1 sold and a pause of 3 seconds. Half a second later, start B, with 4 sold and no pause. Wait for both with `join`, and print the stock.
  4. Write down the timeline. 10 minus 1 minus 4 should be 5. What does it show, and whose sale is lost?
  5. Now the fence. Change `allowed`: if `self.fenced` is true and the token is smaller than `self.highest`, return False. Otherwise save the larger number in `highest` and return True. A client that is refused starts again from the beginning, with a new token and no pause.
  6. Run it with `Storage(True)`. Then give B a pause of 1.5 seconds and run it again. Last, remove the check from `read` only, and run that once more. What changes, and why?
  7. The same in SQL. With `sqlite3` and `":memory:"`, make a table `products` with `id`, `stock` and `token`, and a row (7, 10, 0). Run `UPDATE products SET stock = ?, token = ? WHERE id = 7 AND token <= ?`, first with 6, 2, 2 for B, and then with 9, 1, 1 for A. Look at `rowcount`.
  Done: without the fence, the stock ends at 9, and the sale of B is lost. With the fence it is 5, also with the pause for B. Without the check in `read`, it is 6, because A could still write with its old token. In SQL, the first update changes 1 row and the second 0. You have both timelines on one page.

### Prove
- Q: Is Redlock safe for guarding a payment?
  A: I wouldn't rely on it. It assumes that clocks, pauses and the network behave well in time, and it gives no fencing token that always grows. For a payment, I save an idempotency key, a number that stays the same for each retry, under a unique constraint. And I change the state only under a condition, such as "from open to paid". A lock may save some double work, but it is not what makes the payment correct.
- Q: How long should a lease last?
  A: Longer than the normal work and the normal pauses, and short enough that you can wait for it after a crash. Often that is some seconds up to a minute. The owner renews it after about a third of the time, and stops its work if that fails. Even then, two owners can overlap for a moment. If that would do harm, I add a fencing token.
- Q: How would you make sure a cron job runs once across ten servers?
  A: A cron job is a program that starts at fixed times. At that time, each server tries to insert a row with the name of the job and the planned time. A unique constraint lets only one of them win, and that one runs the job. It also saves its progress and a lease, so that another server can take over after a crash. Then a part of the job may run twice. So the job itself must be idempotent: doing it twice has the same effect as once.

### Read
- [Is Redlock safe? (Salvatore Sanfilippo)](https://antirez.com/news/101) — the inventor of Redis answers Kleppmann's article. Read both sides, because interviewers like this debate
- [The Chubby lock service (Google)](https://research.google/pubs/the-chubby-lock-service-for-loosely-coupled-distributed-systems/) — the paper about Google's own lock service. What it calls a sequencer is a fencing token
- [Leader Election in Distributed Systems (Amazon)](https://aws.amazon.com/builders-library/leader-election-in-distributed-systems/) — "How Amazon elects a leader" and "Best practices for leader election"

## Day 41: Distributed Transactions - 2PC, Sagas and TCC
Goal: Change data in several services as one action, and say what the data looks like after any step fails.
Time: 75 minutes

### Learn
- **Two-phase commit** — A transaction works inside one database. But now half of your change is on server A and half on server B. Two-phase commit, short 2PC, works like a wedding: first both are asked, and only if both say yes, it counts.
  Word: coordinator — here: the one server that asks the questions and announces the decision
  - Phase 1: "Can you do it?" Each server writes its part to the disk, keeps the rows locked, and answers yes or no
  - Phase 2: if all said yes, the coordinator says "commit". After a single no, it says "abort", and everybody undoes their part
  - The weak point: everybody said yes, and then the coordinator crashes. Nobody knows the decision. So they wait, and their rows stay locked
  - Inside one database, this is fine. Spanner keeps several copies of the coordinator with consensus. Between independent services, avoid it
  Learn: [It's Time to Move on from Two Phase Commit (Daniel Abadi)](https://dbmsmusings.blogspot.com/2019/01/its-time-to-move-on-from-two-phase.html) — "Overview of the 2PC protocol" and "The problems with 2PC"
  Done: you can play the crash after phase 1, and say why a server may neither commit nor undo on its own.
- **Saga** — You book a trip: first the flight, then the hotel. The hotel is full, so you cancel the flight. That is a saga. Each step is finished at once in its own service, and for each step you know how to take it back.
  Word: compensation — the step that takes an earlier step back, such as a refund for a payment
  - For an order: reserve the product, charge the card, send the parcel. If the last one fails: refund, then release the product
  - A compensation is a new action, not "as if it never happened". The customer sees both the payment and the refund, and a sent email stays sent
  - Others can see the state in between. So show it openly: the order is "pending"
  - Save after every step how far you are. Otherwise nobody can go on after a crash
  Learn: [Saga design pattern explained (Temporal)](https://temporal.io/blog/saga-pattern-made-easy) — "A simple way to understand the saga pattern" and "How do you build a saga?"
  Done: you can list the steps of a food delivery order, each with its compensation, and name one that can't be taken back.
- **Orchestration versus choreography** — Who tells each service when it is its turn? In an orchestra, one conductor does. In a dance group, everybody watches the others and reacts. Both ways exist for sagas.
  Word: event — a short message that says what happened, such as "order 7 was paid"
  - Orchestration: one component knows all steps, calls the services one by one, and saves the state
  - Choreography: the payment service hears "order created", charges the card, and announces "paid". The warehouse hears that, and so on
  - Choreography starts simple, and no service knows the whole plan. But with four or five steps, nobody can say any more where order 7 is stuck
  - For orders and money, take orchestration. Give the reason too: one place shows the state of every order, and you can test it
  Learn: [Pattern: Saga (microservices.io)](https://microservices.io/patterns/data/saga.html) — "Example: Choreography-based saga" and "Example: Orchestration-based saga"
  Done: you can describe an order in both ways, and say where you would look for a stuck order in each.
- **Step order and the pivot** — The order of the steps decides how much can go wrong. Put the harmless steps first, and the ones that can't be taken back last.
  Word: pivot — the point of no return. After it, the saga only goes forward
  - Before the pivot: steps that may fail and can be taken back, such as "check the address" and "reserve the product"
  - The pivot itself: for example, take the money
  - After it: steps that will work in the end if you repeat them, such as "confirm the order" and "send the email"
  - A bad order: first the email "Your order is on its way", then the payment. If the card is refused, you can't call the email back
  Learn: [Saga distributed transactions pattern (Microsoft)](https://learn.microsoft.com/en-us/azure/architecture/patterns/saga) — "Key concepts in the Saga pattern"
  Done: you can put these into a good order and mark the pivot: send the ticket, block the seat, take the money, check the passport number.
- **Try-Confirm-Cancel** — A hotel blocks 300 euros on your card when you arrive, and takes the money when you leave. This is TCC. Every service first sets something aside (try). Later it either uses it (confirm) or gives it back (cancel).
  - Why it is better than a plain saga: others see at once that the money or the seat isn't free. Nobody builds on something that is taken back later
  - The price: every service needs three actions instead of one
  - A try needs an end date. Otherwise a crashed order blocks the seat for ever
  - Confirm and cancel can arrive twice, so they must be idempotent
  - The nasty case: the try gets stuck in the network, and the cancel arrives first. The service must remember this cancel, and refuse the late try
  Learn: [Introduction to TCC (Apache Seata)](https://seata.apache.org/blog/tcc-mode-design-principle/) — "II. TCC Design". The English is a bit rough, but the example with the 30 dollars is good
  Done: you can play try, confirm and cancel for an account with 100 euros and a payment of 30, also with the cancel arriving first.

### Build
- **Order saga with crash tests** — You write the conductor of an order: reserve, charge, ship. Then you let it crash at every possible place and start it again. If you wrote it well, nobody pays twice, and nobody pays for nothing.
  1. Create `saga.py` with this. The function `call` plays all three services. Each service remembers the keys that it has already seen.

  ```
  import os, sqlite3

  class Crash(Exception): pass             # the program dies here
  class Refused(Exception): pass           # a service says no

  crash_at = None                          # for example "after charge"
  refuses = set()                          # for example {"ship"}

  WORK = {"reserve": "stock = stock - 1",  "release": "stock = stock + 1",
          "charge":  "money = money + 30", "refund":  "money = money - 30",
          "ship":    "parcels = parcels + 1"}

  def crash_point(name):
      global crash_at
      if name == crash_at:
          crash_at = None                  # crash only once
          raise Crash(name)

  def open_db(new=False):
      if new and os.path.exists("saga.db"):
          os.remove("saga.db")
      db = sqlite3.connect("saga.db")
      if new:
          db.executescript("""
              CREATE TABLE shop(stock, money, parcels);  INSERT INTO shop VALUES (10, 0, 0);
              CREATE TABLE seen(key PRIMARY KEY);
              CREATE TABLE saga(id PRIMARY KEY, state);  INSERT INTO saga VALUES (1, 'NEW');""")
      return db

  def call(db, action, key):
      if action in refuses:
          raise Refused(action)
      with db:                             # one transaction: both lines or neither
          if db.execute("INSERT OR IGNORE INTO seen VALUES (?)", (key,)).rowcount == 1:
              db.execute(f"UPDATE shop SET {WORK[action]}")
  ```

  2. Draw the state machine: a circle for each state, and an arrow for each action. Start with NEW, RESERVED, CHARGED and DONE. If a service refuses, the way back goes through REFUNDING and RELEASING to CANCELLED. If a refund fails for good, the order ends in NEEDS_HELP.
  3. Write your drawing as a dictionary `NEXT`. Each line says: in this state, do this action, then go here if it worked, or there if it was refused. The first line is `"NEW": ("reserve", "RESERVED", "CANCELLED")`. Four more follow.
  4. Write `run(db)`, a loop. Read the state from the table `saga`. If it isn't in `NEXT`, return it. Otherwise: `crash_point("before " + action)`, then `call` with the key `"order-1:" + action`, then `crash_point("after " + action)`, and only now save the new state. Try `refund` and `release` up to five times before you give up.
  5. Write `test(crash, no)`. It sets `crash_at` and `refuses`, opens a new database and calls `run`. After a `Crash`, it closes the database, opens it again without `new`, and calls `run` again. At the end, print the state and the row of `shop`.
  6. Test all six crash points: before and after `reserve`, `charge` and `ship`. Do it once with no refusal, and once with `ship` refused. Then refuse both `ship` and `refund`.
  7. Now make the services forgetful: remove the `if` line in `call`, so that the update always runs. Test the six points again. Which ones do harm?
  Done: without a refusal, all six end in DONE with stock 9, money 30 and 1 parcel. With `ship` refused, all six end in CANCELLED with 10, 0 and 0. With `refund` refused too, the order waits in NEEDS_HELP, and the shop still has the 30 euros. Without the keys, a crash "after" a step does harm: two pieces leave the stock, 60 euros are taken, or two parcels are sent.

### Prove
- Q: The refund step of a saga keeps failing. What now?
  A: First I repeat it, with longer and longer breaks. That is safe, because the refund is idempotent. After a fixed number of tries, the order goes into a state that everybody can see, such as NEEDS_HELP. Then a person gets an alert and has a tool to solve it. I never give up silently, because the customer's money is in the wrong place.
- Q: Charge request timed out. Was the customer charged?
  A: I don't know. The request or only the answer may be lost. So I neither say "failed" nor start a new charge. I send the same request again with the same idempotency key, or I ask the payment provider about my order number. Until then, the order is in the state PAYMENT_UNKNOWN. The provider's webhook and a daily comparison of both lists catch the rest.
- Q: Why not use 2PC across Stripe and your database?
  A: Stripe doesn't offer "prepare" and "commit" to my coordinator. And my rows would stay locked while I wait for an answer over the internet. I use what Stripe has: first authorise, which only blocks the money, and later capture, which takes it. Add idempotency keys, a saved state after every step, and a daily comparison with the list of the provider.

### Read
- [Sagas (1987)](https://www.cs.cornell.edu/andru/cs711/2002fa/reading/sagas.pdf) — the paper that invented the word. The introduction is enough
- [Compensating Transaction pattern (Microsoft)](https://learn.microsoft.com/en-us/azure/architecture/patterns/compensating-transaction) — "Problems and considerations" lists what goes wrong with compensations in practice
- [Distributed Systems 7.1: Two-phase commit (Martin Kleppmann, video)](https://www.youtube.com/watch?v=-_rdWB9hN1c) — the same protocol as a lecture, and how to survive the crash of the coordinator

## Day 42: Outbox, CDC, Idempotency and "Exactly Once"
Goal: Send events to other services and process them, so that a crash neither loses an event nor counts it twice.
Time: 75 minutes

### Learn
- **The dual-write problem** — You know the dual write from day 27: one change goes to two systems, and a crash in between leaves them different. Today the second system is a message broker, and you solve the problem completely.
  Word: message broker — a server that takes messages from one program and passes them on to others, such as Kafka or RabbitMQ
  - First save the order, then send the event: a crash in between, and the warehouse never hears of the order
  - First send the event, then save the order: a crash in between, and the warehouse packs an order that doesn't exist
  - "I'll just try again" doesn't help. The crash also deletes the memory of what you wanted to try again
  - Look for this in every drawing: one box with two arrows, one to a database and one to a broker. Interviewers ask about exactly this place
  Learn: [Reliable Microservices Data Exchange With the Outbox Pattern (Debezium)](https://debezium.io/blog/2019/02/19/reliable-microservices-data-exchange-with-the-outbox-pattern/) — "The Issue of Dual Writes"
  Done: you can tell both stories, with the crash in the middle, and say who is hurt each time.
- **Transactional outbox** — Write the event into a table of the same database, in the same transaction as the order. Then there is either both or nothing. It is like a letter tray on your desk: somebody takes the letters to the post later.
  Word: relay — the small program that reads the table, sends the events and marks them as sent
  Word: at least once — every message arrives, but some arrive twice
  - The relay can crash after sending and before marking. Then it sends the same event again. So the outbox gives you "at least once"
  - Give every event its own ID, so that the receiver can recognise it
  - Events of one order must stay in order: "created", then "cancelled"
  - Delete old rows, because this table grows with every order
  Learn: [Pattern: Transactional outbox (microservices.io)](https://microservices.io/patterns/data/transactional-outbox.html) — "Problem", "Solution" and "Result context"
  Done: you can draw the order table, the outbox, the relay and the broker, and mark the crash that leads to a double event.
- **Change data capture** — A relay that asks "anything new?" every second is work for the database. But the database already writes every change into its own log, the WAL from day 15. Change data capture, short CDC, simply reads along there.
  Word: Debezium — a well-known free tool that reads the log of PostgreSQL, MySQL and others, and sends each change on
  Word: replication slot — PostgreSQL's bookmark for one reader of the log. Nothing behind the bookmark is deleted
  - It is fast, it sees deletes too, and the order is the order of the commits. An asking relay can get that order wrong
  - But raw changes show your tables to everybody. Rename a column, and other teams break. So use CDC on the outbox table only
  - The danger: the reader stops, and the log grows until the disk is full. By default, PostgreSQL sets no limit. Set `max_slot_wal_keep_size` and an alert
  Learn: [Revisiting the Outbox Pattern (Gunnar Morling)](https://www.morling.dev/blog/revisiting-the-outbox-pattern/) — "Recap: What's The Outbox Pattern?" and "Polling vs. Log-Based CDC"
  Done: you can name two advantages of reading the log, and say what happens to the disk if Debezium stands still for a week.
- **Idempotent consumers** — "At least once" means that the receiver must cope with doubles. The trick: note the ID of the message in the same transaction as the work itself.
  Word: consumer — a program that reads messages and does the work
  - Insert the ID into a table `processed` with a unique key. If that fails, you have done this one already, so skip it. Otherwise change the data. Then commit both together
  - A wrong way: ask Redis "seen it?", do the work, then note it in Redis. After a crash between the last two steps, the work is done again
  - The other way round is no better: note it first, crash, and the work is never done
  - Sometimes you need no table. "Set the state from open to paid" can run twice without harm, and so can "save version 8 if you have an older one"
  Learn: [Handling duplicate messages using the Idempotent consumer pattern (microservices.io)](https://microservices.io/post/microservices/patterns/2020/10/16/idempotent-consumer.html) — down to "Save messages in a PROCESSED_MESSAGE table"
  Done: you can write the consumer in five lines of pseudocode, and show why no crash makes it count twice.
- **Exactly-once effect** — You send a letter and hear nothing. Was the letter lost, or only the answer? You can send it again and risk a double, or give up and risk a loss. No network can take this choice from you.
  Word: at most once — every message arrives once or not at all
  - So nobody can promise exactly one delivery. But you can have exactly one effect: send at least once, and let the receiver ignore doubles
  - Say it like this in an interview: "at-least-once delivery plus an idempotent consumer"
  - Kafka advertises "exactly once". That is true for reading from Kafka and writing back to Kafka. Your email or your call to a payment service is outside. More on day 45
  Learn: [You Cannot Have Exactly-Once Delivery (Brave New Geek)](https://bravenewgeek.com/you-cannot-have-exactly-once-delivery/) — the whole article. Skip the names of theorems you don't know
  Done: you can explain with a lost answer why exactly one delivery is impossible, and what you build instead.

### Build
- **Outbox with crash injection** — You build the whole chain: shop, outbox, relay, broker and bank. Between any two actions, the program may crash. At the end, 1,000 orders of 10 euros must be exactly 10,000 euros. Then you take out one protection after the other and count the damage.
  1. Create `outbox.py` with this. The shop, the broker and the bank have a database each, as in real life.

  ```
  import random, sqlite3

  class Crash(Exception): pass

  def crash():                             # put this between every two actions
      if random.random() < 0.05:
          raise Crash

  def until_done(job, *args):              # start the program again after every crash
      while True:
          try:
              return job(*args)
          except Crash:
              pass

  def new_world():
      global shop, broker, bank
      shop, broker, bank = (sqlite3.connect(":memory:") for _ in range(3))
      shop.executescript("""CREATE TABLE orders(id PRIMARY KEY, euros);
                            CREATE TABLE outbox(id INTEGER PRIMARY KEY, order_id, euros, sent DEFAULT 0);""")
      broker.execute("CREATE TABLE messages(id INTEGER PRIMARY KEY, order_id, euros, done DEFAULT 0)")
      bank.executescript("""CREATE TABLE balance(euros);  INSERT INTO balance VALUES (0);
                            CREATE TABLE processed(order_id PRIMARY KEY);
                            CREATE TABLE booked(order_id);""")   # booked: only for counting at the end
  ```

  2. Write `create_order(n)`. If order `n` exists already, return. Otherwise insert the order and its outbox row inside one `with shop:`. This block is a transaction: if a crash happens inside, both rows disappear.
  3. Write `relay()`. For each outbox row with `sent = 0`, in the order of `id`: insert it into `messages`, then set `sent = 1`. These are two databases, so use two separate `with` blocks.
  4. Write `consumer()`. For each message with `done = 0`, use one `with bank:` block for three things: `INSERT OR IGNORE INTO processed`, then add the euros to the balance, and add a row to `booked`. Do the last two only if the `rowcount` of the insert is 1. After the block, set `done = 1` in the broker.
  5. Put `crash()` between any two actions in all three functions.
  6. Call `until_done(create_order, n)` for 1 to 1,000, then `until_done(relay)` and `until_done(consumer)`. Print the balance. Count the doubles, which are the rows in `booked` minus the different orders in it. Count the lost orders, which are 1,000 minus the different orders.
  7. Take out the protection against doubles: always book, without looking at `processed`. Run it again.
  8. Put that back and take out the outbox: `create_order` saves the order, commits, calls `crash()`, and then writes directly into `messages`. Run it again.
  Done: with both protections, the balance is exactly 10,000, every time, although the broker got about 1,050 messages. Without `processed`, about 75 to 145 orders are booked twice. Without the outbox, about 30 to 80 orders are lost, although the shop has saved all 1,000. You can say which crash causes each damage.

### Prove
- Q: How long should you keep processed message IDs?
  A: Longer than a message can possibly come back. So I add up how long the broker keeps messages, how long retries take, and how late somebody may send old ones again by hand. If that makes the table too big, I use versions instead. For each order I save only the last version, and ignore every event that isn't newer. Then the table grows with the orders, not with the messages.
- Q: Does outbox guarantee that consumers see events in order?
  A: Only if every part keeps the order. The relay must send in the order of the commits. It must not send event 8 while event 7 of the same order still fails. In the broker, all events of one order must go into the same lane, so I use the order ID as the key. And the consumer must do them one after the other. A version number in each event shows when one is missing.
- Q: How do you make sending an email idempotent?
  A: Not completely, because the email and my note about it can't be in one transaction. First I save "email for order 7" under a unique key, then I send it. If the email service accepts an idempotency key, I send that too. For the crash in between, I must choose. A receipt may come twice in rare cases, and an advertisement may be missing in rare cases.

### Read
- [Outbox Event Router (Debezium docs)](https://debezium.io/documentation/reference/stable/transformations/outbox-event-router.html) — "Basic outbox table" shows the columns that people really use
- [Mastering Postgres Replication Slots (Gunnar Morling)](https://www.morling.dev/blog/mastering-postgres-replication-slots/) — "Define a Maximum Replication Slot Size" and "Monitor, Monitor, Monitor!", so that the disk never gets full
- [Life beyond Distributed Transactions (Pat Helland, PDF)](https://www.cidrdb.org/cidr2007/papers/cidr07p15.pdf) — a famous paper about large systems that do without 2PC

## Day 43: Queues, Visibility Timeouts, DLQs and Backpressure
Goal: Design a queue that survives crashes, bad messages and overload, and know how its length behaves.
Time: 65 minutes

### Learn
- **What a queue buys and costs** — A queue is a waiting list between two programs: the shop adds "send email 7", a worker sends it later.
  Word: producer — the program that puts messages into the queue
  - The win: each side keeps its own speed, and one may be down
  - The price: late results, double messages, errors hard to find
  - If 300 jobs arrive and 200 are done per second, it grows without end
  Learn: [Key Technologies (Hello Interview)](https://www.hellointerview.com/learn/system-design/in-a-hurry/key-technologies) — only the part "Queue"
  Done: you can name a job for a queue, and one where the user is waiting.
- **Visibility timeout and acknowledgement** — A worker takes a message. The queue hides it for 30 seconds, but doesn't delete it.
  Word: acknowledge — tell the queue "done, delete it". Short: ack
  Word: visibility timeout — how long the message stays hidden
  - No ack in time: another worker gets it
  - Work takes 45 seconds, the timeout is 30: two workers do one job
  - Set it above the p99 of the work, and extend it during long jobs
  Learn: [Amazon SQS visibility timeout (AWS)](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.html) — "Setting and adjusting the visibility timeout" and "Handling failures"
  Done: you can draw a worker that crashes after 10 seconds, and when its message comes back.
- **Poison messages and DLQ** — An order without an address fails every time. Without a limit, workers try it forever.
  Word: DLQ — dead-letter queue, a second queue for messages that fail too often
  - Move a message there after a few tries, together with the error
  - Set an alert, because nobody looks there by chance
  - After the repair, send them again, slowly. The consumer must be idempotent
  Learn: [Dead Letter Queues (Rost Glukhov)](https://glukhov.org/app-architecture/integration-patterns/dead-letter-queues/) — "Poison Messages" and "Replay Strategies"
  Done: you can tell the story of one bad message.
- **Ordering and fairness** — Two workers take messages 1 and 2, and message 2 is finished first. So the order is lost.
  Word: group key — a label such as the order ID. Messages with the same label run one after the other
  - Different orders still run at the same time
  - One customer adds a million jobs, and everybody else waits
  - The cure: a queue per customer, or one job from each in turn
  Learn: [Amazon SQS fair queues (AWS)](https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-fair-queues.html) — from the start to "How to use fair queues"
  Done: you can choose a group key for a food delivery app, and say why long jobs get their own queue.
- **Backpressure and age** — 10,000 waiting messages can mean one second of work or one hour. The age of the oldest shows which.
  Word: backpressure — telling producers to slow down when workers can't keep up
  - Time to empty: waiting messages, divided by (done minus arriving per second)
  - Slow down: limit producers, answer with 429, or drop old work
  - More workers may only move the overload to the database
  Learn: [Avoiding insurmountable queue backlogs (AWS)](https://builder.aws.com/content/3EuRcgkTP1MI0c7zM8W6HL3WIqA/avoiding-insurmountable-queue-backlogs) — "The duplicitous nature of queues" and "Measuring availability and latency"
  Done: you can calculate why 9,000 messages need 5 minutes, if 50 arrive and 80 finish per second.

### Build
- **Queue on PostgreSQL or SQLite** — You write a small queue in SQLite. Five pretend workers do 1,000 jobs, and some crash.
  1. Save this as `my_queue.py`. The clock is pretend.

  ```
  import random, sqlite3

  db = sqlite3.connect(":memory:", isolation_level=None)
  db.execute("CREATE TABLE jobs(id INTEGER PRIMARY KEY, created, visible_at, tries DEFAULT 0, state DEFAULT 'open')")
  db.execute("CREATE TABLE effects(job_id PRIMARY KEY)")     # one row for each job that was really done
  now, HIDE = 0, 1000                                        # the clock and the visibility timeout, in ms

  # put your functions here

  busy, sent, oldest = {}, 0, 0                              # busy: worker number and its (job, end time)
  while sent < 1000 or db.execute("SELECT 1 FROM jobs WHERE state = 'open'").fetchone():
      now += 50
      for _ in range(2 if 20_000 <= now < 30_000 else 1):    # twice as many jobs for 10 seconds
          if sent < 1000:
              sent += 1
              enqueue(sent)
      for w in range(5):
          if w in busy and now >= busy[w][1]:
              finish(busy.pop(w)[0])
          if w not in busy and (job := claim()):
              busy[w] = (job, now + (3000 if job == 1 else 200))     # job 1 is a long one
      first = db.execute("SELECT min(created) FROM jobs WHERE tries = 0").fetchone()[0]
      if first is not None:
          oldest = max(oldest, now - first)
  ```

  2. Write `enqueue(job)`, `ack(job)` (state `done`) and `claim()`: take the open job with the smallest `visible_at` up to `now`, hide it, count the try.
  3. In `claim()`, set a job with 3 tries to `dead` and take the next. Return `None` if nothing is left.
  4. Write `fail(job)`, your backoff: show the job again after `500 * tries` ms.
  5. Write `finish(job)`. Every 100th job fails. Otherwise `INSERT OR IGNORE` into `effects`, then `ack`. Before each, crash (just return) with 1% chance.
  6. Write `extend(job)`, which hides it again. Call it for every busy worker in each round.
  Done: 990 effects and 10 dead jobs (very rarely 11). `oldest` is 6.2 to 6.6 seconds. Job 1 needs 3 tries without `extend`, and normally 1 with it.

### Prove
- Q: The queue has 2 million messages and is growing. What do you do?
  A: I compare arriving and finished messages, to see which side changed. Before adding workers, I look for errors and a slow database. I drop expired messages, pause unimportant producers, and calculate the time to empty.
- Q: SQS or RabbitMQ versus Kafka: when each?
  A: SQS and RabbitMQ suit separate jobs, each with its own ack, retry and delay. Kafka suits event streams that several teams read in order, even twice. Since 4.2, its share groups are ready for production: they ack single messages, but lose the order.
- Q: Why can't you just acknowledge first and process later?
  A: If the worker crashes after the ack, the queue has forgotten the message and the work is lost: "at most once". That is fine for a measurement that is repeated every second. For orders, I save first, then ack, and make the work idempotent.

### Read
- [Consumer Acknowledgements (RabbitMQ)](https://www.rabbitmq.com/docs/confirms) — "Consumer Acknowledgement Modes and Data Safety Considerations"

## Day 44: Kafka 1 - Log, Partitions, Replication and Consumer Groups
Goal: Explain how Kafka stores, copies and reads a message, and choose partitions and keys.
Time: 75 minutes

### Learn
- **The log abstraction** — Kafka is like a diary: new messages go at the end, and reading deletes nothing.
  Word: topic — a named stream of messages, such as `orders`, split into partitions. Each partition is a log
  Word: offset — the position of a message in its partition: 0, 1, 2
  - Messages disappear after a time or a size, by default after 7 days
  - So several teams can read the same topic, even twice
  - It is fast on cheap disks, because it only writes at the end
  Learn: [Introduction (Apache Kafka)](https://kafka.apache.org/intro/) — "Main Concepts and Terminology"
  Done: you can say why a new team can still read yesterday's orders.
- **Keys and ordering** — Each message may have a key, such as `order-7`. The same key always goes to the same partition.
  - The partition is the hash of the key, modulo the number of partitions
  - Order is kept inside one partition, never across the whole topic
  - One huge customer as a key makes a hot partition
  - More partitions later: keys move, and their order can break
  Learn: [Partitions (Confluent)](https://developer.confluent.io/courses/apache-kafka/partitions/) — "Kafka Partitioning Introduction"
  Done: you can choose a key for the events of a bank.
- **Replication and acks** — Each partition has a leader and followers on different servers, as on day 21.
  Word: broker — one Kafka server. Since version 4.0, brokers use Raft instead of ZooKeeper
  Word: ISR — in-sync replicas: the leader and all followers that keep up
  - `acks=1`: only the leader has it. If it dies now, the message is lost
  - `acks=all`, the default: the whole ISR has it
  - Use 3 copies and `min.insync.replicas=2` (the default is 1). One broker may fail. After two, writing stops
  Learn: [Kafka Design (Apache Kafka)](https://kafka.apache.org/44/design/design/) — only "Availability and Durability Guarantees"
  Done: you can say what happens when one broker dies, then a second.
- **Consumer groups** — Consumers with the same group name share the work: each partition is read by one member.
  Word: commit — here: save the offset of the next message to read
  - 12 partitions: 12 members can work, number 13 waits
  - Every group gets all messages, and has its own offsets
  - Commit after the work: at least once. Commit before it: at most once
  Learn: [Consumers (Confluent)](https://developer.confluent.io/courses/apache-kafka/consumers/) — "Consumer Offsets and Recovery" and "Consumer Groups and Parallelism"
  Done: you can draw 4 partitions and a group of 5, and mark who has nothing to do.
- **Sizing partitions** — Measure what one partition and one consumer can do. Divide your peak by each, and take the larger result.
  - Peak 10,000 messages per second, one consumer does 500: at least 20
  - Add some for growth, because adding later moves the keys
  - Too many cost open files, memory and a slower recovery
  Learn: [How to choose the number of partitions (Confluent)](https://www.confluent.io/blog/how-choose-number-topics-partitions-kafka-cluster/) — "More partitions lead to higher throughput"
  Done: for a peak of 30,000 and 800 per consumer, you get 38.

### Build
- **Kafka in Docker** — No Docker needed: you build a tiny Kafka in Python, and watch a consumer group.
  1. In `mini_kafka.py`, make a topic of 6 lists. `send(key, value)` appends to list `zlib.crc32(key.encode()) % 6`. Don't use `hash()`: it changes with every start.
  2. Send 100,000 events. The value counts from 0, and the key is one of 1,000 random orders.
  3. Write `run(consumers)`: partition `p` belongs to consumer `p % consumers`. Each round, every consumer adds up to 500 events to `seen`, then commits its offsets.
  4. Run it with 1, 3, 6 and 8 consumers. Print the rounds, and the partitions of each.
  5. Check `seen`: do the values of each key rise? Do all values rise?
  6. With 3 consumers, let consumer 0 crash in round 10, between work and commit, then continue. Repeat with the commit first.
  Done: 200 rounds, then about 70, 36 and 36 again, as 2 of 8 consumers stay idle. The order holds per key, but not overall. The crash gives 500 duplicates, or 500 lost events with the commit first.

### Prove
- Q: You need strict ordering and high throughput. How does Kafka help?
  A: I look for the smallest thing that needs order, such as one account, and use it as the key. Each account stays in one partition, and different accounts run in parallel. Order over everything needs a single partition, so one consumer does all the work.
- Q: With acks=all, can Kafka still lose data?
  A: Yes. If `min.insync.replicas` is 1 and only the leader is left, losing it loses data. So can a power cut on all copies, because Kafka doesn't wait for the disk. I use 3 zones, a minimum of 2, and never let an outdated copy become leader, which is the default.
- Q: Consumers are lagging. Is adding consumers the answer?
  A: Only up to the number of partitions, and only if the consumers are slow. First I check for slow database calls, small batches, a hot key and frequent rebalancing. If every partition has its consumer, I make each one faster, or plan more partitions and protect the order.

### Read
- [Hands-Free Kafka Replication (Confluent)](https://www.confluent.io/blog/hands-free-kafka-replication-a-lesson-in-operational-simplicity/) — how Kafka finds slow followers

## Day 45: Kafka 2 - Transactions, Rebalancing, Compaction and Operations
Goal: Run Kafka consumers safely, and say where Kafka's "exactly once" ends.
Time: 70 minutes

### Learn
- **Idempotent producer** — The producer sends a message, but the answer gets lost. It sends again, and the broker must notice.
  - Each producer has an ID, and numbers its messages per partition
  - The broker drops a number it already has, and keeps the order
  - It is on by default today
  - It doesn't help if your own code sends one event twice
  Learn: [Exactly-Once Semantics Are Possible (Confluent)](https://www.confluent.io/blog/exactly-once-semantics-are-possible-heres-how-apache-kafka-does-it/) — "Failures That Must Be Handled" and "Idempotence: Exactly-Once in Order Semantics per Partition"
  Done: you can name one double that Kafka removes, and one that it can't see.
- **Transactions** — A program reads from one topic, calculates, and writes to another. A Kafka transaction saves its results and its offsets together.
  Word: transactional ID — a fixed name for a producer. After a restart, its old copy is locked out
  - Readers need `isolation.level=read_committed`. Without it, they also see cancelled messages
  - The price: readers wait for the commit
  - PostgreSQL isn't included. There, save result and offset in one database transaction
  Learn: [Transactions (Confluent)](https://developer.confluent.io/courses/architecture/transactions/) — "Why Are Transactions Needed?" and "Interacting with External Systems"
  Done: you can draw the crash between result and offset, with and without a transaction.
- **Rebalancing** — When a consumer joins, leaves or hangs, Kafka shares out the partitions again.
  Word: poll — ask Kafka for the next messages
  - No poll for 5 minutes (`max.poll.interval.ms`): Kafka thinks the consumer is dead
  - The oldest method stops everybody. The new one (`group.protocol=consumer`, since 4.0) doesn't. Switch it on yourself
  - A fixed name (`group.instance.id`) avoids a rebalance at a quick restart
  Learn: [Kafka Consumer Design (Confluent)](https://docs.confluent.io/kafka/design/consumer-design.html) — "Consumer rebalance protocols and partition assignments"
  Done: you can calculate why 500 messages of 0.7 seconds each are too many for one poll.
- **Log compaction** — Some topics hold a state, such as the address of each customer. Compaction keeps at least the newest value of each key.
  - A new service reads the topic from the start, and has every current address
  - An empty value (null) is a tombstone: the key disappears, and the tombstone a day later
  - It runs in the background, so you still see some old values
  Learn: [Kafka Log Compaction (Confluent)](https://docs.confluent.io/kafka/design/log_compaction.html) — "Compaction in action" and "Compaction guarantees"
  Done: you can write down what is left of A=1, B=2, A=3, B=empty.
- **Retry topics and schema change** — One bad message blocks everything behind it in its partition.
  Word: schema registry — a server that stores the allowed message formats, and refuses changes that break readers
  - Send it to a retry topic, later to a dead-letter topic. Its key loses the order
  - If order matters more, stop this key until it is repaired
  - "Backward compatible": new readers understand old messages, so update the consumers first
  Learn: [Error Handling Patterns (Confluent)](https://www.confluent.io/blog/error-handling-patterns-in-kafka/) — "Pattern 2: Dead letter queue" and "Pattern 3: Add a retry topic and retry application"
  Done: you can choose between a retry topic and stopping, for payments and for page views.

### Build
- **Safe consumer lab** — Your consumer adds money to accounts, crashes about 20 times, and must still be exactly right.
  1. Fill yesterday's 6 lists with 50,000 events `(account, euros)`. Add up the euros: this is the right total.
  2. In SQLite, make the tables `balance(account, euros)`, `offsets(partition, next)` and `dead(partition, offset, value)`.
  3. Write `step(p)`: take 100 events from the saved offset. In one `with db:` block, save balances and the new offset. Between them, raise `Crash` with 4% chance.
  4. Do all partitions, and repeat a crashed step. Compare the totals. Then try two `with` blocks, with the crash between them.
  5. Put the value `"oops"` at position 1,000 of partition 2. Where does its offset stop? Then write bad events into `dead`, and go on.
  6. Play a rebalance: read a batch of partition 0, let `step` finish it, then save the old batch. Add `AND next = ?` to the update, and roll back if no row changed.
  Done: with one block, the total is exact. With two, it is about 4% too high. Partition 2 stops at 1,000, until `dead` takes the bad event. The late batch changes nothing.

### Prove
- Q: The team says "we use Kafka exactly-once, so payments cannot be doubled". Do you agree?
  A: No. Kafka's transactions cover only messages and offsets inside Kafka. If we call the payment service and crash before the commit, we call it again. So I always send an idempotency key made from the event ID, and save the result.
- Q: Your consumer group rebalances every few minutes. Why?
  A: Often a batch takes longer than `max.poll.interval.ms`, so Kafka removes the consumer, and the work starts again. Other causes are missed heartbeats, restarts and autoscaling. I poll fewer messages, work faster, and use the new protocol and fixed names.
- Q: How do you reprocess last week's data after fixing a bug?
  A: If Kafka still has it, I start a new consumer group at last week's time and write into a new table. I compare, then switch the readers over. Emails stay off, and I limit the speed to protect other systems.

### Read
- [Consumer Rebalance Protocol (Apache Kafka)](https://kafka.apache.org/44/operations/consumer-rebalance-protocol/) — "Evolution Timeline"

## Day 46: Stream Processing
Goal: Calculate correct results per minute from late events, and get them back after a crash.
Time: 75 minutes

### Learn
- **Event time versus processing time** — A phone in a tunnel sends its clicks ten minutes later. Do they belong to the minute of the click or of the arrival?
  Word: event time — when it happened. Processing time is when your program sees it
  - By arrival, clicks land in the wrong minute, and a replay gives other numbers
  - Business numbers use event time. Beware of phones with a wrong clock
  - Processing time is fine for watching servers
  Learn: [Streaming 101 (Tyler Akidau)](https://www.oreilly.com/radar/the-world-beyond-batch-streaming-101/) — only the part that explains "Event time" and "Processing time"
  Done: you can choose the right time for a bill and for a server alarm.
- **Windows** — A stream never ends, so you count in pieces of time: windows.
  - Tumbling: every minute for itself, without overlap
  - Sliding: the last 5 minutes, new each minute. Each event counts in 5 windows
  - Session: ends after a pause. A late event can join two sessions into one
  Learn: [Streaming Analytics (Apache Flink)](https://nightlies.apache.org/flink/flink-docs-stable/docs/learn-flink/streaming_analytics/) — "Window Assigners" and "Sliding Windows Make Copies"
  Done: you can choose a window for page views per minute, a live trend, and one shop visit.
- **Watermarks and lateness** — When is the minute 12:05 complete? You can't know, so you decide: "30 seconds later, I close it."
  Word: watermark — the claim "everything up to this time has arrived", such as the newest event time minus 30 seconds
  - When the watermark passes the end of a window, you send out the result
  - Later events are dropped, put aside, or correct the result
  - Waiting longer is more complete, but slower
  - One silent partition holds the watermark back. Mark it as idle
  Learn: [Timely Stream Processing (Apache Flink)](https://nightlies.apache.org/flink/flink-docs-stable/docs/concepts/time/) — "Event Time and Watermarks" and "Lateness"
  Done: you can say which click closes the window 12:00 to 12:01.
- **State and checkpoints** — A counter in memory is gone after a crash. So the system regularly saves counters and its position in Kafka together.
  Word: checkpoint — a saved picture of all counters and offsets from one moment
  Word: barrier — a mark in the stream of Flink, a popular stream system. At the mark, each step saves its state
  - After a crash, everything returns to the last checkpoint and reads on from there
  - So results can be sent twice, and the target must be idempotent or transactional
  Learn: [Fault Tolerance via State Snapshots (Apache Flink)](https://nightlies.apache.org/flink/flink-docs-stable/docs/learn-flink/fault_tolerance/) — "How does State Snapshotting Work?" and "Exactly Once Guarantees"
  Done: you can explain why the offset alone is not enough.
- **Joins and skew** — To match each click with the advert shown before, you must keep the shown adverts for a while.
  Word: skew — the work is shared unfairly, because one key has far more events
  - Set a time limit, such as one hour, or the memory grows forever
  - Use the price valid at event time, not today's
  - Hot key: count in 10 random parts first, then add them up
  - Overload spreads back to the source, where you see Kafka lag
  Learn: [Joins (Apache Flink)](https://nightlies.apache.org/flink/flink-docs-stable/docs/sql/reference/queries/joins/) — "Regular Joins" and "Interval Joins"
  Done: you can say what an endless join does to the memory, and how to treat a hot key.

### Build
- **Windowed counter with watermark** — You count clicks per advert and minute, although 10% arrive late and the program crashes.
  1. Make 100,000 clicks, 100 per second, on 20 adverts. Delay a random 10% by 0 to 60 seconds. Sort by arrival.
  2. Count per `(advert, minute)` by event time. The watermark is the newest event time minus 30 seconds.
  3. When the watermark reaches the end of a minute, move its counters to `results`. A click for a closed minute goes to `late`.
  4. Every 5,000 clicks, write counters, results, late clicks, newest time and position into one JSON file.
  5. Crash at click 43,217 and continue from the file. Compare with a run without a crash. Then restore everything except the counters.
  6. Measure the share of late clicks for a wait of 10, 30 and 60 seconds.
  Done: with the whole file, both runs are equal. Without the counters, about 4,000 clicks are missing. The late share is about 3.3% for 10 seconds, 1.2% for 30, and 0 for 60.

### Prove
- Q: How do you choose the allowed lateness?
  A: I measure how late events really are, and ask how complete the number must be, for example 99.5% after one minute. A dashboard gets an early number and later corrections. For bills I count again daily. Waiting longer needs more memory.
- Q: What is the difference between a checkpoint and committing a Kafka offset?
  A: An offset is only the reading position. A checkpoint holds the position and all counters from the same moment. With the offset alone, counters are gone or events count twice, because both no longer fit together.
- Q: When is stream processing the wrong choice?
  A: When a result every hour or every day is enough. Streams bring state, late events and programs that always run. A nightly SQL job is cheaper and easier to repair. Streaming pays off when seconds matter, as with fraud or alarms.

### Read
- [Generating Watermarks (Apache Flink)](https://nightlies.apache.org/flink/flink-docs-stable/docs/dev/datastream/event-time/generating_watermarks/) — "Dealing With Idle Sources"

## Day 47: Batch, Lakehouse, Lambda and Kappa
Goal: Design daily jobs whose results are right, and that you can safely run again after a bug.
Time: 70 minutes

### Learn
- **MapReduce and the shuffle** — 1,000 computers count the words in a million books. Each counts its own books, then they add up by word.
  Word: batch — a job over a finished pile of data, such as every night
  Word: shuffle — sending everything with the same key to the same computer
  - Map makes pairs such as `(tree, 1)`. Reduce adds them up
  - The shuffle costs most, because data crosses the network. So add up locally first
  - A failed part simply runs again, because the input never changes
  Learn: [MapReduce Tutorial (Apache Hadoop)](https://hadoop.apache.org/docs/stable/hadoop-mapreduce-client/hadoop-mapreduce-client-core/MapReduceTutorial.html) — "Overview" and "Walk-through"
  Done: you can show map, shuffle and reduce for two sentences on paper.
- **Spark execution** — Spark is the modern MapReduce. It keeps data in memory where it can.
  Word: stage — the steps between two shuffles, with one task per partition of the data
  - Broadcast: copy a small table to every computer, so the large one needs no shuffle
  - One task runs far longer: a hot key. In large joins, Spark splits it by itself
  - For counts, add a random number to the key, count, then add up
  Learn: [Data Skew (AWS)](https://aws.github.io/aws-emr-best-practices/docs/bestpractices/Applications/Spark/data_skew/) — "Salting" and "Isolated broadcast join"
  Done: you can say why 199 quick tasks wait for one slow one.
- **Lake and lakehouse** — A data lake is a big folder of files in object storage, such as Amazon S3. Cheap, but readers can see half-written data.
  Word: table format — a list of the files that belong to a table right now, such as Iceberg or Delta Lake
  - A new list replaces the old one in a single step: readers see all or nothing
  - Old lists let you look at yesterday's table
  - Merge small files and delete old lists regularly, or it gets slow
  Learn: [What is a data lakehouse? (Databricks)](https://docs.databricks.com/aws/en/lakehouse/) — the last part, "Lakehouse" compared with "Data Lake" and "Data Warehouse"
  Done: you can explain what a lakehouse adds to a folder of files.
- **Idempotent, backfillable jobs** — A job takes a date and replaces this day completely. So a second run does no harm.
  - Appending is the classic mistake: the second run doubles the revenue
  - Never use "today" in the code. The date comes from outside
  - Before you publish, check rows, empty fields and totals
  Learn: [How to make data pipelines idempotent (Start Data Engineering)](https://www.startdataengineering.com/post/why-how-idempotent-data-pipeline/) — "Why idempotency matters" and "Making your data pipeline idempotent"
  Done: you can say how to repair seven wrong days.
- **Lambda versus Kappa** — You want live numbers and exact numbers. There are two famous ways.
  - Lambda: a fast stream plus an exact batch. The same rules exist twice, and drift apart
  - Kappa: only a stream. To correct it, replay the log. That needs a long log and speed
  - Flink and Spark run nearly the same code both ways
  Learn: [Questioning the Lambda Architecture (Jay Kreps)](https://www.oreilly.com/radar/questioning-the-lambda-architecture/) — from "And the bad…" to "An alternative"
  Done: you can draw both, and name their main weakness.

### Build
- **Re-runnable daily pipeline** — You turn raw sales into daily revenue, as often as you like, with the same result.
  1. Make 10,000 events a day for 7 days: ID, day, kind (5% refunds), euros. Write one JSON file per arrival day. 2% come a day late.
  2. Write `run(day)`: read the file of this day and the next, if it exists. Keep only `day`.
  3. Write them to `clean/<day>.tmp`, and check for missing rows or euros. Then `os.replace` it to `.csv`, and `INSERT OR REPLACE` the revenue in SQLite.
  4. Run day 1 before the file of day 2 exists. Then add the file, and run it three times.
  5. Add a bug: count refunds as sales. Run all days. Repair it, and run `python pipeline.py 2026-03-01 2026-03-07`.
  6. Let the job crash before `os.replace`, and look at the old result.
  Done: three runs give the same total. Before the late events, day 1 is about 2% too low. The bug adds about 11%, and one command repairs 7 days. After a crash, the old file is intact.

### Prove
- Q: The nightly job ran twice and revenue doubled. How do you prevent this?
  A: The job replaces a whole day, or merges by event ID, but never just appends. The new result appears in one step, so nobody sees half of it. I also compare totals with the source, and stop if they differ too much.
- Q: A Spark job has 199 tasks finished and one running for an hour. Why?
  A: Probably one key has most of the rows, for example "empty" or one huge customer. I filter out useless keys, broadcast the smaller table, or split the hot key with a random number and add up twice. More computers don't help a single task.
- Q: Do you need both batch and streaming for ad reporting?
  A: Often yes. Advertisers want live numbers, but a bill must be complete and free of fraud. The stream gives a preliminary number, a daily batch over the raw events the final one. Large differences show bugs in the stream.

### Read
- [MapReduce (Google)](https://research.google/pubs/mapreduce-simplified-data-processing-on-large-clusters/) — the original paper
- [Reliability (Apache Iceberg)](https://iceberg.apache.org/docs/latest/reliability/) — how a list of files becomes a safe table

## Day 48: Papers - GFS, Bigtable and Spanner
Goal: Say the problem, the main idea and the price of three famous papers, and use their ideas in interviews.
Time: 85 minutes

### Learn
- **How to read a systems paper** — Don't read a paper from start to end. Read it up to three times, and stop when you have what you need.
  - First, 10 minutes: title, introduction, headings, pictures, end
  - Then the design part. Ask: what do they assume about the data and the failures?
  - Last, only the parts that you will use. Skip the measurements
  - Write five lines: problem, assumption, main idea, price, what is different today
  Learn: [How to Read a Paper (S. Keshav, PDF)](https://web.stanford.edu/class/ee384m/Handouts/HowtoReadPaper.pdf) — the first two pages, on the three passes
  Done: you have an empty card with these five lines for each paper.
- **GFS** — The Google File System stores huge files on cheap computers that fail every day. Most writes only add to the end of a file.
  Word: chunk — a piece of 64 MB of a file, kept on three servers
  - One master knows where each chunk is. The data never passes through it
  - For each chunk, one copy has a lease, and decides the order of the changes
  - The limits: one master's memory, and records that can appear twice
  Learn: [Lecture 3 - GFS (Timi Learning)](https://timilearning.com/posts/mit-6.824/lecture-3-gfs/) — "Design Overview" and "Atomic Record Appends"
  Done: you can draw how a client reads a file, and count the questions to the master.
- **Bigtable** — A huge sorted table on top of GFS. You find a value by row, column and time.
  Word: tablet — a range of rows that lie together. Exactly one server looks after it
  - The files are not on that server. So a tablet moves quickly, without copying
  - Which server is alive? Chubby knows, the lock service from day 40
  - Rows are sorted: the key `com.example` keeps all pages of a site together
  Learn: [Bigtable overview (Google Cloud)](https://docs.cloud.google.com/bigtable/docs/overview) — "Bigtable storage model" and "Bigtable architecture"
  Done: you can choose a row key for chat messages, and say which rows lie together.
- **Spanner** — A database with SQL and transactions across the world. Each part of the data has copies in several data centres.
  Word: Paxos — a consensus method like Raft, only older
  - A change in two parts uses 2PC. Each side is a Paxos group, so one broken computer blocks nothing
  - TrueTime gives each change a time, so reads of the past need no locks
  - The price: writes wait for distant data centres, and the clocks are special
  Learn: [Lecture 13 - Spanner (Timi Learning)](https://timilearning.com/posts/mit-6.824/lecture-13-spanner/) — "Spanner partitions data into Paxos groups" and "TrueTime"
  Done: you can explain why 2PC is less dangerous here than on day 41.
- **Patterns to reuse** — The three papers share a few ideas, and interviewers love the reason behind them more than the names.
  - Ask one server where the data is, then fetch it directly elsewhere
  - A lease says who is responsible right now
  - Files that never change plus a log, stored apart from the computing
  - Many small parts: after a crash, many servers help with the recovery
  Learn: [The Google File System (Paper Trail)](https://www.the-paper-trail.org/post/2008-10-01-the-google-file-system/) — "Architecture" and "Reads and Writes (and Appends)"
  Done: you can finish "clients fetch the data directly, because ..." for each idea.

### Build
- **One-page comparison** — You put three papers on one page, which you can read again an hour before an interview.
  1. Open the three papers under "Read" below. Spend 10 minutes on the first pass of each.
  2. Make a table with a column for each. Rows: data model, unit of partition, who assigns it, how copies are made.
  3. Add four rows: guarantee for one row, guarantee for many rows, what if the coordinator fails, biggest limit.
  4. Draw the path of a write for each paper, with fewer than 8 boxes.
  5. Put the papers away. Explain each drawing aloud in 2 minutes.
  Done: 24 fields are full, and you explained three drawings without the papers. Check: the units are chunk, tablet and Paxos group. Transactions over many rows exist only in Spanner.

### Prove
- Q: Why did GFS use 64 MB chunks, and what was the downside?
  A: Large chunks mean fewer entries, so the master keeps them all in memory, and clients ask it less often. Small files are the downside. A popular file of one chunk overloads its three servers, and millions of small files still fill the master's memory.
- Q: Does Spanner break the CAP theorem?
  A: No. If the network is cut, Spanner chooses consistency, and the smaller side can't write. Google calls it "effectively" available, because its private network is cut so rarely that other failures matter more. The theorem still holds.
- Q: Bigtable keeps each tablet on only one server. Is that a single point of failure?
  A: Only for a short time. The tablet's files and log are safe in GFS, so the master gives it to another server, which replays the log. One owner makes strong guarantees for a row simple. The price is a short break.

### Read
- [The Google File System](https://research.google/pubs/the-google-file-system/) — sections 2 and 3 of the PDF
- [Bigtable](https://research.google/pubs/bigtable-a-distributed-storage-system-for-structured-data/) — sections 2, 5 and 6
- [Spanner](https://research.google/pubs/spanner-googles-globally-distributed-database-2/) — sections 3 and 4

## Day 49: Services - Monolith, Microservices, Gateway, Mesh, CQRS and Event Sourcing
Goal: Decide how to split an application, how the parts talk, and which complexity you don't need.
Time: 75 minutes

### Learn
- **Monolith first, split for a reason** — A monolith is one program with everything inside. Calls are fast, and one transaction covers all.
  Word: microservices — many small programs that call each other over the network. Each has its own database
  - Split when teams block each other, or when one part must grow or fail alone
  - Each function call becomes a network call that can fail
  - The worst mix: many services with one database, always deployed together
  Learn: [Monolith First (Martin Fowler)](https://martinfowler.com/bliki/MonolithFirst.html) — the whole short article
  Done: you can give one good and one bad reason to split an app of 8 developers.
- **Finding boundaries** — Split by what the business does, such as Orders or Payments, not by technical layer, such as "the database team".
  - Each service owns its data. Others must ask it
  - The test: can one team change and release it alone?
  - Services that always call each other, or need one transaction, belong together
  Learn: [Decompose by business capability (microservices.io)](https://microservices.io/patterns/decomposition/decompose-by-business-capability.html) — "Solution", "Examples" and "Resulting Context"
  Done: you can name four services for an online shop, and the data of each.
- **Gateway and service discovery** — An API gateway is the front door. It checks the login, limits requests, and sends each to the right service.
  Word: service discovery — finding the addresses of the healthy servers behind a name such as `orders`
  - Keep business rules out of the gateway, or every team waits for it
  - Either the client gets the list and chooses, or a proxy in between does it
  - If the list server is down, go on with the last known list
  Learn: [Use API gateways in microservices (Microsoft)](https://learn.microsoft.com/en-us/azure/architecture/microservices/design/gateway) — "What is an API gateway?" and "Why use an API gateway?"
  Done: you can list three jobs for the gateway.
- **Service mesh** — 50 services need encryption, retries and metrics. A mesh puts a small helper program next to them, so nobody writes this 50 times.
  Word: mTLS — both sides of a connection prove who they are with certificates
  - The price: more delay, more memory, and one more thing to operate
  - The danger: the app tries 3 times, and the mesh 3 times each, so 9 calls
  - For five services, a shared library is enough
  Learn: [What is a service mesh? (Linkerd)](https://linkerd.io/what-is-a-service-mesh/) — "Service mesh in a nutshell" and "What does a service mesh actually do?"
  Done: you can say when a mesh is worth its price.
- **CQRS and event sourcing** — Two ideas that people often mix up. They fit together, but each works without the other.
  Word: CQRS — one model for writing, and separate views for reading, updated by events
  Word: event sourcing — you store each change, such as "+10 euros", and calculate the balance from them
  - CQRS helps when screens need very different shapes
  - Its price: two models to maintain, and views that are a little late
  - Event sourcing keeps all history. But old event formats and deleting personal data are hard
  Learn: [CQRS (Martin Fowler)](https://martinfowler.com/bliki/CQRS.html) — the whole article, above all "When to use it"
  Done: you can say which idea suits a bank account.

### Build
- **Boundaries for an online shop** — You draw one shop twice, and make sure that people can pay while half of it is broken.
  1. Draw one program with the parts Orders, Payments, Recommendations and Email. Arrows show who calls whom.
  2. Draw it again with four services, each with its own database.
  3. For the checkout, list all network calls: timeout, wait for it or not, and what happens if it is down.
  4. Each service works 99.9% of the time. Calculate the checkout if it needs all four, and if it needs only Orders and Payments.
  5. Cross out Recommendations and Email. Does the checkout still finish?
  Done: you get about 99.6% for four, or 35 bad hours a year, and 99.8% or 17.5 hours for two. Without recommendations the page shows a fixed list, and emails wait in a queue.

### Prove
- Q: Four services, each 99.9% available, are called in sequence. What is the result?
  A: 0.999 four times multiplied is about 99.6%, so four times the downtime of one service. That holds if all are needed and fail independently. I make optional calls asynchronous, keep local copies of data, and remove steps.
- Q: How do you show an order list with customer names if services own separate data?
  A: Either the gateway asks both services, with one call for all names together. That is fresh, but slower, and both must be up. Or Orders keeps a copy of the names, updated by events. That is fast, but a little old, and I must be able to rebuild it.
- Q: Would you use event sourcing for a to-do app?
  A: No. The app needs the current state and simple queries, so a normal table and maybe a small history table are enough. Replaying events and keeping old versions would be work for nothing. I would use it for accounts, where each change matters.

### Read
- [A pattern language for microservices (microservices.io)](https://microservices.io/patterns/index.html) — a map of all these patterns

## Day 50: Review and Mock Interview 2
Goal: Show that you can use the ideas of days 35 to 49 under time pressure, and when parts fail.
Time: 90 minutes

### Learn
- **Failure drill** — Draw an order on its way: client, API, database, outbox, Kafka, worker, payment service. That makes six arrows. Take 10 minutes.
  - For each arrow: what if the message is lost, comes twice, or comes late?
  - And what if the sender dies just after sending?
  - Write down the protection: a key, a unique constraint, a retry, a timeout, or a daily comparison of both sides
  Learn: [Challenges with distributed systems (AWS)](https://builder.aws.com/content/3F08f7GPFiZMCgXD8gny6OjxR0Z/challenges-with-distributed-systems) — "Messaging across a network" and "Handling failure"
  Done: no arrow has an empty field. An empty one is your first topic to repeat.
- **Guarantee ladder** — Write the guarantees from cheap to costly, from memory, with an example for each. Take 10 minutes.
  Word: strict serializable — serializable and linearizable together, as on day 35
  - Reading: eventual, read-your-writes, causal, linearizable, strict serializable
  - Serializable is a side branch: many keys, but no promise about real time
  - Messages: at most once, at least once, exactly-once effect
  - For each step: which bug appears if you go one step lower?
  Learn: [Consistency Models (Jepsen)](https://jepsen.io/consistency/models) — the map at the top. Compare it with your ladder
  Done: you can name the weakest step that is enough for likes, for your own profile, and for a unique user name.
- **Phase self-test** — Explain eight ideas aloud without notes, 2 minutes each: Raft commit, fencing tokens, outbox, saga compensation, watermarks, ISR, consumer rebalance and PACELC.
  - Give 0 to 2 points each for: how it works, what can fail, and the price
  - Go back to the days of the three lowest scores
  - Write a new example for each of these three, with numbers
  Learn: [Distributed Systems notes (Martin Kleppmann, PDF)](https://www.cl.cam.ac.uk/teaching/2122/ConcDisSys/dist-sys-notes.pdf) — only the chapters on your weak topics
  Done: you have eight scores out of 6, and three new examples.

### Build
- **Mock 2: payment webhook platform** — A practice interview of 45 minutes. Record it, as on day 34.
  1. Read aloud: "Design a service that sends webhooks to 100,000 shops. 5,000 events per second, at least once, in order for each payment. Some shops are slow or dead."
  2. Keep to the time of day 34: questions and numbers, API, simple design, two deep dives, failures.
  3. Stop at 45 minutes. Give 0 to 2 points each for: scope, numbers, API and signature, outbox, partitioning, retry and DLQ, protecting shops from each other, order, monitoring, clear speaking.
  4. Compare the numbers: 432 million events a day, 432 GB at 1 KB each. At 200 ms per call, 1,000 calls are open at once.
  5. Compare the danger: if 1% of the events hang for 30 seconds, they hold 1,500 calls, more than all the others. A timeout of 5 seconds makes that 250.
  6. Compare the design: outbox, then Kafka with the payment ID as key, senders with a limit per shop, a table for retries, and a DLQ that the shop can see.
  Done: you have a recording and a score. 15 of 20 is the target. Then do the weakest part again.

### Prove
- Q: One merchant's endpoint takes 30 seconds to answer. How do you protect others?
  A: A short timeout, and a limit on open calls per merchant, so one shop can't use up all workers. Queues are fair or separate. After many errors, a circuit breaker stops sending for a while. The events wait in the retry table, and we tell the merchant.
- Q: Ordered delivery per object conflicts with retries. What do you do?
  A: If later events wait for a failed one, the order holds, but that object is blocked. So I normally send a version number and an event ID, and say clearly that the order can change. The merchant can fetch the newest state. Strict order only if they need it.
- Q: How can a merchant trust that a webhook came from you?
  A: I sign the time and the raw body with a secret that only this merchant and I know (an HMAC). The merchant calculates it again, compares in constant time, and refuses old times. Two secrets are valid during a change, and the event ID shows doubles.

### Read
- [Receive Stripe events in your webhook endpoint (Stripe)](https://docs.stripe.com/webhooks) — "Event delivery": compare retries and order with your design
- [Analyses (Jepsen)](https://jepsen.io/analyses) — open one report, and name the broken guarantee

