# Week 1: What things cost
Every engineer who designs well can say what a step costs before writing it. This week you learn to do that for a loop, for a web request and for a token. Don't rush: the rest of the course stands on these five days.

## Day 1
Today answers one question three times: what does this cost? Start with DSA while your head is fresh. If a page feels hard, finish its "done when" line and move on.
- agentic-ai: 1 2 3 6
- dsa: 1 2 5 7
- system-design: 1 4 5 6

## Day 2
Attention is the hardest idea of the week, so give it your best hour. It is normal to need the video twice. In System Design, round your numbers boldly: an estimate only has to be right to one digit.
- agentic-ai: 1 3 4 6
- dsa: 1 4 5
- system-design: 1 2 3 6

## Day 3
You train a small model today. A loss that falls is a success, even if the text it writes looks silly. Hash maps are the most useful tool in all of DSA, so solve Group Anagrams without a hint.
- agentic-ai: 1 4 5 6
- dsa: 1 2 5 6
- system-design: 1 3 4 6

## Day 4
Two ideas matter most: why the first token of a model is slow, and why a payment must be safe to send twice. Both come up in real interviews again and again.
- agentic-ai: 1 2 3 6
- dsa: 1 3 4 5
- system-design: 1 2 3 6

## Day 5
Prefix sums look small today and return for months, so learn them well. In the model topics, go for the big picture: you need to know what each training step changes, not how to run it.
- agentic-ai: 1 2 5 6
- dsa: 1 2 4 6
- system-design: 1 2 4 6

## Practice 1
Your first practice day. Don't learn anything new today: close gaps and speak aloud. Talking to an empty room feels strange for about ten minutes, and then it starts to work.
- Mock: Solve two new problems while you talk — Take LeetCode [724. Find Pivot Index](https://leetcode.com/problems/find-pivot-index/) and [1207. Unique Number of Occurrences](https://leetcode.com/problems/unique-number-of-occurrences/), 20 minutes each. Say your plan before you type, and the time and space cost at the end.
- Story: Answer "Tell me about yourself": what you do now, one thing you are proud of, and why you want to build AI agents.
- Check: Say the Big-O of a loop inside a loop, and explain when appending to a list is slow.
- Check: Explain in one minute how a language model writes its next word.
- Check: Draw the path of a web request from the browser to the database.
- Done: you can do all three without notes. If one fails, repeat that day's "must do" tasks before you go on.

# Week 2: Talking to models, and moving data fast
You stop reading about models and start programming them. By the end of the week your code calls a model, checks its answer and lets it use tools. In System Design, you learn the three friends of every fast website: load balancer, cache and CDN.

## Day 6
Write the model client with care today, because you will use it for weeks. The most important habit: always look at why the model stopped.
- agentic-ai: 1 3 4 6
- dsa: 1 2 4 5
- system-design: 1 2 3 6

## Day 7
Async code confuses everybody at first. Remember one sentence: while one task waits, another may run. Kadane's trick is short, but make sure you can say why it is right.
- agentic-ai: 1 2 3 6
- dsa: 1 3 4 6
- system-design: 1 2 4 6

## Day 8
A prompt is code: keep versions of it and test it. In DSA, don't accept "it works" today. Say why it is safe to move the pointer, because that is what an interviewer asks.
- agentic-ai: 1 2 5 6
- dsa: 1 2 5 6
- system-design: 1 2 4 6

## Day 9
Programs need JSON, and models like to chat. Today you close that gap. Trapping Rain Water is a famous hard problem: one honest try of 30 minutes is worth more than a quick look at the answer.
- agentic-ai: 1 3 4 6
- dsa: 1 2 4 6
- system-design: 1 2 5 6

## Day 10
Tool calling is the heart of agentic AI. Read the protocol slowly, and follow one call from start to end on paper. Everything from tomorrow on builds on it.
- agentic-ai: 1 2 5 6
- dsa: 1 2 4 5
- system-design: 1 3 5 6

## Practice 2
Your first small design interview. Nobody expects a perfect answer: the goal is to keep talking in a clear order for 20 minutes.
- Mock: Design a page for sharing text snippets, in 25 minutes — A user pastes a text and gets a link to share. Cover the API, where the text is stored, what you cache, and how you stop one user from sending 10,000 texts a minute. Record yourself, then write down two things to improve.
- Story: A hard bug or problem you solved. What made it hard, and how did you find the cause?
- Check: Write a model call with one tool on paper: what you send, what comes back, and what you send next.
- Check: Solve "subarray sum equals k" from memory in 15 minutes.
- Check: Explain what a cache stampede is, and one cure.
- Done: you can do all three without notes. If tool calling is not clear, repeat day 10 first: week 3 needs it.

# Week 3: Your first agent
This week you build an agent without any framework, so nothing about agents is magic any more. You also learn the order of a 45-minute design interview. Use it from now on, every single time.

## Day 11
An agent is a loop with a limit. Write the loop, then the limits, then the stop conditions. Most failures in real agents come from the last two.
- agentic-ai: 1 2 3 6
- dsa: 1 2 5 6
- system-design: 1 2 3 6

## Day 12
Project day. Start with the smallest agent that can read one file and change one line, and get it working before lunch. Then add the rest. In DSA, your list of mistakes is worth more than one more problem.
- agentic-ai: 1 2 5
- dsa: 1 2 3 4
- system-design: 1 2 3 6

## Day 13
Learn the five parts of the design interview by heart today, like a phone number. Structure is what keeps you calm when the question is new.
- agentic-ai: 1 2 5 6
- dsa: 1 2 5 6
- system-design: 1 2 3 4 6

## Day 14
Today you design a full system for the first time. Close all notes, set a clock to 35 minutes, and keep going even if a part is weak. You compare afterwards.
- agentic-ai: 1 2 5 6
- dsa: 1 2 4 5
- system-design: 1 2 3 6

## Day 15
Bad document parsing ruins more search systems than bad models do. In System Design, draw how a write travels through the store: log first, memory next, disk last.
- agentic-ai: 1 2 4 6
- dsa: 1 2 4 6
- system-design: 1 2 3 6

## Practice 3
Today you explain your own project, and that is a skill of its own. Interviewers trust people who can say what does not work yet.
- Mock: Present your terminal agent in 10 minutes, then defend it — Show the loop, the tools and the limits. Then answer aloud: What happens if a tool fails? How do you stop it from deleting files? How do you know that it works? What would you change first?
- Story: A project you are proud of. Say clearly which part was yours.
- Check: Write the agent loop from memory, with a step limit.
- Check: Solve "longest substring without repeating characters" in 20 minutes.
- Check: Say the five parts of a design interview with their minutes.
- Done: you can do all three without notes. If the loop is shaky, rebuild it in a small file before week 4.

# Week 4: Search that finds the right thing
A model can only answer from what you give it. This week is about giving it the right text, and about measuring whether you did. Measuring is the part most candidates skip, and the part companies pay for.

## Day 16
Old keyword search is still very strong. See for yourself where it beats embeddings. In System Design, the order of columns in an index is a favourite interview question.
- agentic-ai: 1 2 4 6
- dsa: 1 2 4 5
- system-design: 1 3 4 6

## Day 17
Two cheap steps often beat one expensive step: first find many, then sort the best. Stacks are easy to code and easy to recognise, so collect sure points here.
- agentic-ai: 1 2 5 6
- dsa: 1 2 4 5
- system-design: 1 2 4 6

## Day 18
People ask unclear questions, and today you learn to repair them. The ticket exercise shows what happens when 1,000 people want the same seat. Run it, and watch it go wrong first.
- agentic-ai: 1 2 5 6
- dsa: 1 2 5 6
- system-design: 1 2 4 6

## Day 19
The most valuable hour of this week is writing your golden set by hand. It feels slow, and it makes every later decision simple. In DSA, decide what the stack holds before you write a line.
- agentic-ai: 1 2 3 6
- dsa: 1 2 5 6
- system-design: 1 3 4 6

## Day 20
When an answer is wrong, first ask: did the search fail, or did the model fail? That one question saves days of work. Largest Rectangle is hard, so read the idea first and then close it.
- agentic-ai: 1 2 4 6
- dsa: 1 3 4
- system-design: 1 2 5 6

## Practice 4
Four weeks done. If you are tired, do the revision and the mock, and leave the rest. A steady pace wins this course.
- Mock: Solve two new problems while you talk — Take LeetCode [1047. Remove All Adjacent Duplicates In String](https://leetcode.com/problems/remove-all-adjacent-duplicates-in-string/) for 15 minutes and [1493. Longest Subarray of 1's After Deleting One Element](https://leetcode.com/problems/longest-subarray-of-1s-after-deleting-one-element/) for 25 minutes. Name the pattern before you write code.
- Story: A time you disagreed with somebody at work or in a study group, and how it ended.
- Check: Explain recall at 10 to a friend, with a small example.
- Check: Say when you would choose an SQL database, and when you would not.
- Check: Find the next greater element for `[2, 1, 3]` with a stack, on paper.
- Done: you can do all three without notes. If not, repeat the day it came from and try again tomorrow.

# Week 5: Copies, parts and permissions
Big systems keep copies of their data and split it into parts. This week shows what goes wrong when they do. In your search system, the same question becomes serious: who is allowed to see which document?

## Day 21
One user seeing another company's data is the worst bug a search system can have. Write the tests for that first. Sliding Window Maximum is the other big task today.
- agentic-ai: 2 4 5 7
- dsa: 1 3 4 5
- system-design: 1 2 3 6

## Day 22
Binary search looks easy, and most people get the borders wrong. Learn one version, and use only that one. Graph search is good to know, but most products don't need it.
- agentic-ai: 1 4 5 6
- dsa: 1 2 4 6
- system-design: 1 2 4 6

## Day 23
Your agent now decides itself when to search again. Give it a limit, as always. Choosing a shard key is a question you will get in every data interview.
- agentic-ai: 1 2 5 6
- dsa: 1 2 4 5
- system-design: 1 2 3 6

## Day 24
"Binary search on the answer" is a trick that turns hard problems into simple checks. Look for the words "smallest" and "at most". When a model writes SQL, give it a read-only account.
- agentic-ai: 1 3 4 6
- dsa: 1 2 4 5
- system-design: 1 2 3 6

## Day 25
Project 2 starts. Choose documents you really care about, because you will look at them for four days. Median of Two Sorted Arrays is one of the hardest classics: it is fine to need help.
- agentic-ai: 1 2 3 5
- dsa: 1 2 4 5
- system-design: 1 2 4 6

## Practice 5
Today's design is about data. Spend the first ten minutes only on questions and numbers. Strong candidates start slowly.
- Mock: Design a service for saving links, in 35 minutes — Users save web links with tags, see the newest first, and filter by tag. There are 20 million users with 50 links each, and one tag can hold millions of links. Cover the tables and keys, how you load the first page fast, and what happens when one copy of the database falls behind.
- Story: A mistake you made, what it cost, and what you do differently now.
- Check: Write binary search from memory, without a mistake at the borders.
- Check: Explain why a follower database can show old data, and one way to hide it from the user.
- Check: Say three places where a search system can leak a private document.
- Done: you can do all three without notes. If not, repeat the "must do" tasks of that day.

# Week 6: A product, not a demo
You finish Project 2 this week. A small search service that is measured, deployed and explained is worth more in an interview than five half-finished demos.

## Day 26
Build the whole path first, even if each part is simple: question in, answer with sources out. Improve afterwards. Linked lists need a pencil: draw every pointer before you move it.
- agentic-ai: 1 2 4 5
- dsa: 1 2 3 4 5
- system-design: 1 3 5 6

## Day 27
Today your project gets a guard: a change that makes answers worse can't go live any more. Very few candidates can show this, so make it work.
- agentic-ai: 1 2 5 6
- dsa: 1 2 4 6
- system-design: 1 2 5 6

## Day 28
Ship it. Something simple that a friend can open beats something clever that only runs on your computer. Write the case study today, while you still remember the details.
- agentic-ai: 1 2 4 5
- dsa: 1 3 4 6
- system-design: 1 2 3 5

## Day 29
LangGraph starts. You have built your own loop, so ask of every feature: which part of my code does this replace? LRU Cache is one of the most asked problems of all. Know it cold.
- agentic-ai: 1 2 4 6
- dsa: 1 2 4 5
- system-design: 1 2 3 6

## Day 30
Design the state first, and the graph almost draws itself. In the DSA review, be strict about time. A problem you can solve in an hour is not ready yet.
- agentic-ai: 1 2 4 6
- dsa: 1 2 3 5
- system-design: 1 2 3 6

## Practice 6
A third of the lessons is behind you. Look back at your notes from week 1 today: you will see how far you have come.
- Mock: Design a question-and-answer assistant for a company handbook, in 35 minutes — 5,000 employees, and some pages are only for managers. Cover how documents get in, how you search, how you show sources, how you keep secrets, and how you prove that the answers are good.
- Story: A time you had to finish something with too little time. What did you leave out, and who did you tell?
- Check: Reverse a linked list from memory in 10 minutes.
- Check: Draw your Project 2 from the document to the answer, and say how each step can fail.
- Check: Explain the difference between an index in PostgreSQL and the index of a search engine.
- Done: you can do all three without notes, and Project 2 runs. If it does not run yet, give it the first two hours of this day.

# Week 7: Agents that survive a crash
Your agents learn to remember, to stop and to go on after a crash. In System Design, you leave single machines behind. Expect this week to feel more abstract, and use small drawings.

## Day 31
Reducers decide what happens when two steps write to the same place. Play with them until no result surprises you. For recursion, believe that the smaller call works, and only check the last step.
- agentic-ai: 1 2 4 6
- dsa: 1 2 4 6
- system-design: 1 3 4 6

## Day 32
Every loop in an agent needs a way out. Write the exit before you write the loop. Quickselect is worth knowing by heart.
- agentic-ai: 1 2 3 6
- dsa: 1 2 4 5
- system-design: 1 3 4 6

## Day 33
Trees start today, and they will carry you through many interviews. The three problems are short, so solve each one twice: once slowly, once from memory.
- agentic-ai: 1 2 4 6
- dsa: 1 2 4 5 6
- system-design: 1 3 5 6

## Day 34
A checkpoint is a saved game for your agent. Kill the program in the middle and watch it go on. In System Design, today is a mock: treat it like the real thing.
- agentic-ai: 1 2 5 6
- dsa: 1 3 4 6
- system-design: 1 3 4

## Day 35
Time travel sounds like a toy and is a serious tool for finding bugs. CAP is often quoted wrongly, so learn the exact sentence: the choice only comes when the network is cut.
- agentic-ai: 1 2 3 6
- dsa: 1 2 4 5
- system-design: 1 2 3 6

## Practice 7
This week had many new words. Explain each one in your own simple words today. If you can't, that is the one to repeat.
- Mock: Solve two new problems while you talk — Take LeetCode [2095. Delete the Middle Node of a Linked List](https://leetcode.com/problems/delete-the-middle-node-of-a-linked-list/) for 15 minutes and [1283. Find the Smallest Divisor Given a Threshold](https://leetcode.com/problems/find-the-smallest-divisor-given-a-threshold/) for 25 minutes. Test your code by hand with a tiny example before you say "done".
- Story: A time you had to learn something difficult very quickly. How did you go about it?
- Check: Write the depth-first visit of a tree from memory, and say its cost.
- Check: Explain what a reducer is, with a list of messages as the example.
- Check: Say what CAP really forces you to choose, and when.
- Done: you can do all three without notes. If trees feel slow, repeat day 33 before week 8.

# Week 8: People in the loop, machines that agree
An agent that can spend money needs a person who says yes. Several machines that share data need a way to agree. Both are about trust, and both are favourite topics in senior interviews.

## Day 36
When a graph waits for a person, its step starts again from the top afterwards. Remember that, and you avoid the most common bug. Clocks on different machines never fully agree, and today you see why that matters.
- agentic-ai: 1 2 3 6
- dsa: 1 2 4 6
- system-design: 1 2 3 6

## Day 37
Today you break your own agent on purpose: cut it off, let it fail, run it twice. Path Sum III uses the prefix sums of day 5 again. Enjoy the moment when you notice it.
- agentic-ai: 1 2 4 6
- dsa: 1 2 5 6
- system-design: 1 2 4 6

## Day 38
Raft is the most famous way for machines to agree. Watch one election step by step, then build it. If you run out of time, a working election without extras is enough.
- agentic-ai: 1 3 5 6
- dsa: 1 2 4 5
- system-design: 1 2 3 4 6

## Day 39
Doing five things at once is easy. Putting five results together again is the real work. Look closely at what happens when one of them fails.
- agentic-ai: 1 2 4 6
- dsa: 1 2 5 6
- system-design: 1 2 3 6

## Day 40
A lock with a time limit can be held by two people at once. Build it, see it happen, and then fix it with a number that only goes up. This story impresses interviewers, because few people can tell it.
- agentic-ai: 1 2 4 6
- dsa: 1 2 4 6
- system-design: 1 3 4 6

## Practice 8
Forty days done. Today's design has one core question: how do you make sure that something happens once, and only once?
- Mock: Design a service that runs planned jobs, in 40 minutes — Users say "run this every night at 2". There are 10 servers, and each job must run on only one of them. Cover how a server takes a job, what happens if it dies in the middle, and how you avoid running a job twice.
- Story: A time you got criticism that was hard to hear. What did you change?
- Check: Explain to a friend how five servers choose a leader.
- Check: Show on paper where a person approves a refund in your graph, and what happens if they answer tomorrow.
- Check: Solve "validate binary search tree" in 15 minutes.
- Done: you can do all three without notes. If not, repeat the "must do" tasks of that day.

# Week 9: Memory, queues and streams
What should an agent remember, and what should it forget? That question fills the AI part of this week. In System Design you learn how big companies move work between services without losing it.

## Day 41
More memory does not make a better agent. Decide what the model really needs to see now. Heaps are easy points in interviews: when you hear "the k largest", think of a heap.
- agentic-ai: 1 2 4 6
- dsa: 1 3 4 6
- system-design: 1 2 4 6

## Day 42
Saving a wrong fact about a user is worse than saving nothing. The outbox pattern is one of the most useful ideas of this course, because almost every real system needs it.
- agentic-ai: 1 2 3 6
- dsa: 1 2 4 5
- system-design: 1 2 4 6

## Day 43
Today you look inside the engine. You don't need every detail, but you should be able to say what happens in one step of a graph. Two heaps for the median is a classic: know it well.
- agentic-ai: 1 2 5 6
- dsa: 1 2 4 5
- system-design: 1 2 3 6

## Day 44
Middleware keeps rules in one place instead of in ten prompts. Kafka is a big topic, so hold on to one picture: a long log, cut into parts, read by groups.
- agentic-ai: 1 2 3 6
- dsa: 1 2 4 5
- system-design: 1 2 3 4 6

## Day 45
Untested agents break quietly. Write the small, cheap tests first, and only a few big ones. In System Design, every consumer must be able to read the same message twice without harm.
- agentic-ai: 1 2 3 6
- dsa: 1 2 4 6
- system-design: 1 3 5 6

## Practice 9
You know enough now to design real agents. Talk about limits, cost and mistakes, and not only about the happy path.
- Mock: Design a support agent for an online shop, in 40 minutes — It answers questions, finds orders and can start a refund. Cover the steps of the graph, what it remembers, which actions a person must approve, and how you test it before customers see it.
- Story: A time you helped somebody who was stuck.
- Check: Explain the outbox pattern with an order and an email.
- Check: Find the k largest numbers of a list with a heap, from memory.
- Check: Name two things an agent should never save about a user.
- Done: you can do all three without notes. If the outbox is not clear, run the exercise of day 42 again.

# Week 10: Halfway
Project 3 is a real product in small: an agent that pays back money exactly once. You also finish distributed systems. After this week, you have seen most of the ideas that big systems are built from.

## Day 46
Write down what the agent may do, and what it must never do, before any code. That page is the most important part of the project.
- agentic-ai: 1 3 4 5
- dsa: 1 2 4 5
- system-design: 1 2 3 6

## Day 47
Today the agent touches money, so the database has the last word, not the model. Word Search II joins two things you know, tries and backtracking. Take your time with it.
- agentic-ai: 1 2 5
- dsa: 1 2 4
- system-design: 1 3 4 6

## Day 48
Attack your own agent before somebody else does. Then write the report with honest numbers. "It fails in 6 of 100 cases, and here is why" is a strong sentence.
- agentic-ai: 2 3 5 6
- dsa: 1 3 5
- system-design: 1 2 4 6

## Day 49
The best agent is often no agent. Learn when a fixed order of steps is enough, because that answer shows experience. Backtracking is one template: learn it once, and use it for a week.
- agentic-ai: 1 2 5 6
- dsa: 1 2 4 6
- system-design: 1 2 5 6

## Day 50
Half of the lessons are done. Today's mock in System Design is a good moment to compare yourself with week 3. Listen to an old recording if you kept one.
- agentic-ai: 1 2 5 6
- dsa: 1 2 4 5
- system-design: 1 2 4

## Practice 10
Halfway, so look back honestly. Which track is the weakest? Give it the first hour of every day next week.
- Mock: Solve two new problems while you talk — Take LeetCode [1161. Maximum Level Sum of a Binary Tree](https://leetcode.com/problems/maximum-level-sum-of-a-binary-tree/) and [2336. Smallest Number in Infinite Set](https://leetcode.com/problems/smallest-number-in-infinite-set/), 20 minutes each. Before you code, say two possible ways and why you choose one.
- Story: Something you made better without being asked.
- Check: Write the backtracking template for all subsets from memory.
- Check: Show your Project 3 to somebody, or to your camera, in five minutes.
- Check: Explain "at least once" and "exactly once" with a payment as the example.
- Done: you can do all three, and you have named your weakest track. Plan which of its days you repeat on the next practice day.

# Week 11: Good tools, good context
Now you learn what makes agents good: a clean context and well-made tools. In System Design you move from drawing systems to running them.

## Day 51
An agent that checks its work against a real test improves. An agent that only asks itself "was that good?" mostly does not. Keep that difference in mind all day.
- agentic-ai: 1 3 5
- dsa: 1 2 5 6
- system-design: 1 2 4 6

## Day 52
The context window is a desk, not a cupboard. Keep only what you need for the current step on it. This is the skill that separates people who have built agents from people who have read about them.
- agentic-ai: 1 2 3 6
- dsa: 1 2 4 5
- system-design: 1 2 3 6

## Day 53
Write tools as you would for a new colleague: clear names, short answers, helpful errors. Graphs start today. Most graph problems are a small change to what you learn now.
- agentic-ai: 1 2 3 6
- dsa: 1 2 3 5
- system-design: 1 3 4 6

## Day 54
MCP is the common plug between agents and tools. It changed a lot in 2026, so trust the official pages more than older videos. In DSA, "the fewest steps" almost always means breadth-first search.
- agentic-ai: 1 2 4 6
- dsa: 1 2 4 5
- system-design: 1 2 5 6

## Day 55
Today is about attacks that look harmless: a tool whose description gives your agent secret orders. Once you have seen it, you will never trust a foreign tool blindly again.
- agentic-ai: 1 3 4 5 6
- dsa: 1 2 4 5
- system-design: 1 2 4 6

## Practice 11
Today's design is about a system that must keep running while you change it. Say what you would watch on the first day after the launch.
- Mock: Design the order service of an online shop, in 40 minutes — It saves the order, takes the payment and tells the warehouse. Cover what happens if the payment works but the next step fails, how you put a new version live without a break, and which three numbers you put on the dashboard.
- Story: A time a task was unclear. How did you find out what was really needed?
- Check: Write breadth-first search on a grid from memory.
- Check: Explain MCP to a friend who knows what an API is.
- Check: Explain what an error budget is, and what you do when it is used up.
- Done: you can do all three without notes. If not, repeat the "must do" tasks of that day.

# Week 12: One agent or many
Many agents are not automatically better than one. This week you learn when they help, what they cost and how they fail. In System Design, the case studies begin, and everything you learned comes together.

## Day 56
Before you add a second agent, write one sentence that says why one is not enough. If you can't write it, don't add it. Topological sort is simply: what can I do now that waits for nothing?
- agentic-ai: 1 2 3 6
- dsa: 1 2 4 5
- system-design: 1 3 4 6

## Day 57
When several agents fail, the reason is usually a badly written task, not a weak model. In System Design you write classes today: simple and correct beats clever.
- agentic-ai: 1 3 4 6
- dsa: 1 2 4
- system-design: 1 2 4 6

## Day 58
Union-find is ten lines of code and solves problems that look scary. Learn it until you can write it while you talk. Don't marry one agent framework: learn what they have in common.
- agentic-ai: 1 2 5 6
- dsa: 1 2 4 5
- system-design: 1 2 3 6

## Day 59
A coding agent is a loop of edit, run, read the error, and try again. The news feed is the most famous design question of all, and its heart is one decision: work when writing, or work when reading.
- agentic-ai: 1 2 3 6
- dsa: 1 2 4
- system-design: 1 3 4 6

## Day 60
Ask of every search problem: what must I remember to go on from here? That is the state. For agents on the web, treat every page as text from a stranger.
- agentic-ai: 1 2 3 6
- dsa: 1 2 4
- system-design: 1 3 4 6

## Practice 12
Today you defend a choice. Interviewers often push against a good answer, only to see whether you stay calm and give reasons.
- Mock: Design an assistant that writes market reports, in 40 minutes — It reads 50 web pages and writes two pages with sources. First design it with one agent, then with several. Say which one you would build, what it costs, and how you find wrong facts.
- Story: A decision you made with too little information.
- Check: Write union-find from memory in 10 minutes.
- Check: Name three ways in which several agents fail together.
- Check: Explain how a news feed handles a star with 50 million followers.
- Done: you can do all three without notes. If not, repeat the "must do" tasks of that day.

# Week 13: Research you can trust
You finish the deep research system and begin the most important skill of this field: proving that an agent works. Case studies now come every day. Draw first, and read afterwards.

## Day 61
Save for every claim where it came from, from the first minute. Adding sources later never works. Dijkstra is breadth-first search with a heap, so you know most of it already.
- agentic-ai: 1 3 4
- dsa: 1 2 4 5
- system-design: 1 3 4 6

## Day 62
Finish and release Project 4 today, even if it is small. Then compare it with a simple baseline. If the baseline wins, say so: that is good science.
- agentic-ai: 1 2 4
- dsa: 1 2 4
- system-design: 1 3 5 6

## Day 63
Read 50 real failures before you invent a score. This one habit puts you ahead of most teams. In the video case study, the order of the steps after an upload is the main thing.
- agentic-ai: 1 2 3 6
- dsa: 1 2 4
- system-design: 1 3 4 6

## Day 64
A model that judges other models must be judged too. Compare it with your own labels first. For Uber, one rule decides everything: a driver gets only one ride at a time.
- agentic-ai: 1 2 4 6
- dsa: 1 2 4
- system-design: 1 3 4 6

## Day 65
An agent that succeeds in 9 of 10 tries fails often when it must succeed every time. Calculate it once yourself. In DSA, bridges are hard, so aim to explain the idea, not to be fast.
- agentic-ai: 1 3 4 6
- dsa: 1 2 4
- system-design: 1 3 4 6

## Practice 13
Graphs are done. Most candidates fear them, so this is a place where you can shine.
- Mock: Solve two new problems while you talk — Take LeetCode [841. Keys and Rooms](https://leetcode.com/problems/keys-and-rooms/) for 15 minutes and [1466. Reorder Routes to Make All Paths Lead to the City Zero](https://leetcode.com/problems/reorder-routes-to-make-all-paths-lead-to-the-city-zero/) for 30 minutes. First say what the nodes are and what the edges are.
- Story: A time you made something complicated much simpler.
- Check: Say which graph method fits: fewest steps, cheapest path, tasks in order, groups that join.
- Check: Explain the difference between "works at least once in 5 tries" and "works every time in 5 tries".
- Check: Draw the path of a video from upload to phone.
- Done: you can do all three without notes. If the first one fails, make a one-page table of graph methods and learn it.

# Week 14: Numbers you can defend, agents you can trust
Is version B really better, or was it luck? This week you learn to answer that, and then you look at your agents like an attacker. In DSA, dynamic programming begins. Many people fear it, so go slowly and it will open up.

## Day 66
Five more right answers out of 50 may be pure luck. Today you learn to say how sure you are. In the ticket design, think about the moment when 2,000 people press "buy" together.
- agentic-ai: 1 2 4 6
- dsa: 1 3 4
- system-design: 1 3 4 6

## Day 67
Dynamic programming is careful recursion with a memory, nothing more. Write the slow version first, every time, for the whole month. Skipping it is the reason why most people get stuck.
- agentic-ai: 1 3 5 6
- dsa: 1 3 4 6
- system-design: 1 2 4 6

## Day 68
There is no perfect cure against prompt injection, so you limit what a tricked agent can do. Run the demo only in your own sandbox. Word Break is a great interview problem: solve it twice.
- agentic-ai: 1 2 5 6
- dsa: 1 2 4 5
- system-design: 1 3 5 6

## Day 69
Put the rules outside the model, where no clever text can change them. Coin Change is the heart of this week. In System Design, today is a mock, so close every note.
- agentic-ai: 1 2 5 6
- dsa: 1 2 4 5
- system-design: 1 3 4

## Day 70
Let code from a model run only in a closed box, without your secrets and without free internet. In DSA, notice that three problems of today are one problem in three costumes.
- agentic-ai: 1 3 4 6
- dsa: 1 2 4 5
- system-design: 1 2 4 6

## Practice 14
Seventy lessons. You can now design systems you use every day, so look at the apps on your phone with new eyes.
- Mock: Design parcel tracking for a delivery company, in 45 minutes — 5 million parcels a day, each scanned about ten times. Customers want to see the newest status and get a message when it changes. Cover the events, the storage, the messages, and what happens when a scanner sends its data hours late.
- Story: A problem you found in something that was already running, and what you did in the first hour.
- Check: Write Coin Change from memory: first the slow version, then the table.
- Check: Name the three things that are dangerous together in one agent.
- Check: Your new prompt wins 27 to 23 on 50 questions. Explain why you can't be sure yet.
- Done: you can do all three without notes. If Coin Change is not there, repeat days 67 and 69 before week 15.

# Week 15: When things go wrong
Good engineers plan for failure, and this week is full of it: models that don't answer, messages that come twice, payments without a reply. You also build Project 5, a tool that tests your agents for you.

## Day 71
Ask of every error first: is it worth trying again? Endless retries turn a small problem into a big one. Learn the simple way for the longest increasing subsequence before the fast one.
- agentic-ai: 1 2 4 6
- dsa: 1 2 4
- system-design: 1 3 4 6

## Day 72
Count the cost per solved task, not per call. A cheap model that fails twice is not cheap. Grids are the friendliest kind of dynamic programming, so enjoy today.
- agentic-ai: 1 2 3 6
- dsa: 1 2 4 6
- system-design: 1 2 4 6

## Day 73
Attack your own agent in a planned way and write down every result, also the boring ones. Work only on systems you own. Longest Common Subsequence is the parent of many other problems.
- agentic-ai: 1 3 4 5
- dsa: 1 2 4
- system-design: 1 3 4 6

## Day 74
Build the test tool around a few clear interfaces, and keep it small. Edit Distance is a classic you should be able to write on a whiteboard. Draw the three arrows first.
- agentic-ai: 1 2 4
- dsa: 1 2 4
- system-design: 1 2 4 6

## Day 75
The hardest moment in a payment system is no answer at all: did it work or not? Never guess, always ask again with the same key. This is one of the best stories you can tell in an interview.
- agentic-ai: 1 2 4
- dsa: 1 2 4
- system-design: 1 4 5 6

## Practice 15
Today you defend numbers. Say what you measured, how many cases you had, and what you still don't know.
- Mock: Defend the tests of your agent in 30 minutes, then take questions — Present Project 5: what you measure, how you label, and what the newest result says. Then answer aloud: Why should I trust your judge model? What if all tests pass and customers still complain? How long does one run take, and what does it cost?
- Story: A time you had too much to do at once. How did you choose?
- Check: Write Longest Common Subsequence from memory.
- Check: Explain what a circuit breaker does, with a model that is down as the example.
- Check: Say how you count clicks correctly when some of them arrive twice.
- Done: you can do all three without notes. If not, repeat the "must do" tasks of that day.

# Week 16: From your computer to the world
Your agent becomes a service: many users, long tasks, restarts and bills. This is the work that companies really do every day, and most courses leave it out.

## Day 76
Release Project 5 today. Good enough and public is better than perfect and hidden. For the stock problems, draw the states as circles with arrows, and the code follows by itself.
- agentic-ai: 1 2 4 5
- dsa: 1 2 4 5
- system-design: 1 2 4 6

## Day 77
An agent run can take ten minutes, and people close their browser. So the run must live on the server, not in the page. Today's System Design shows how to sell 1,000 phones to a million people.
- agentic-ai: 1 3 4 6
- dsa: 1 3 4
- system-design: 1 3 4 6

## Day 78
Let the database protect each customer's data, so that one forgotten line of code can't open the door. Interval DP feels backwards, because it is: ask what happens last.
- agentic-ai: 1 3 4 6
- dsa: 1 2 4
- system-design: 1 2 5 6

## Day 79
Stop your worker in the middle of a job, start it again, and watch it finish. If that works, you have built something many teams don't have. In the graph problem, trust the memory you save.
- agentic-ai: 1 2 3 6
- dsa: 1 2 4
- system-design: 1 3 4 6

## Day 80
A new prompt is a new version of your product. Release it to a few users first, and keep the way back open. Bitmasks look strange: read each number as a row of light switches.
- agentic-ai: 2 3 4 6
- dsa: 1 2 5
- system-design: 1 3 4 6

## Practice 16
Dynamic programming gets only one test today: can you say the state in one sentence before you write code?
- Mock: Solve two new problems while you talk — Take LeetCode [120. Triangle](https://leetcode.com/problems/triangle/) for 25 minutes and [740. Delete and Earn](https://leetcode.com/problems/delete-and-earn/) for 30 minutes. For each one, say the state, the step, the start and the order before you type.
- Story: A time you convinced somebody without having the power to decide.
- Check: Put five DP problems you solved into families, and say what they share.
- Check: Explain what happens to a running agent when its server restarts.
- Check: Explain how you keep the data of two customers apart, in two independent ways.
- Done: you can do all three without notes. If naming the state is hard, write the state sentence of every DP problem so far.

# Week 17: Under the hood
You look inside model servers and learn when training your own model pays off, and when it doesn't. Then the capstone begins: the one project that shows everything you can do.

## Day 81
Use Little's law again: how many runs are open at the same moment? That number decides how many machines you need. The System Design mock today comes with interruptions. Stay calm and come back to your plan.
- agentic-ai: 1 2 3 6
- dsa: 1 2 4
- system-design: 1 2 4

## Day 82
You met the KV cache on day 4. Now you see why it decides the price of a model server. Greedy code is short, but always say why the greedy choice is safe.
- agentic-ai: 1 2 3 6
- dsa: 1 2 4 5
- system-design: 1 2 4 6

## Day 83
Fine-tuning is mostly work on data. 300 good examples beat 5,000 careless ones. If training takes long on your computer, use a smaller model: you learn the same.
- agentic-ai: 1 2 3 6
- dsa: 1 4 5
- system-design: 1 3 4 6

## Day 84
The most valuable result today may be the sentence "we don't need to train a model". Learn to say it with reasons. Candy is a hard problem with a simple trick: walk twice, once from each side.
- agentic-ai: 1 2 5 6
- dsa: 1 3 4
- system-design: 1 3 4 6

## Day 85
Choose a capstone that is small enough to finish and real enough to matter. Write down what you will not build. That list will save you next week.
- agentic-ai: 1 3 4
- dsa: 1 2 4
- system-design: 1 2 3 6

## Practice 17
Before the capstone fills your days, make sure the basics still sit well. Be kind to yourself today and sleep well.
- Mock: Design an app for renting electric scooters in a city, in 45 minutes — People see free scooters nearby, reserve one for ten minutes, ride, and pay at the end. Cover how you find scooters near a point, how two people can't get the same one, and what happens when a scooter loses its connection during a ride.
- Story: Why do you want to work at one company you really like? Use two facts about its products or its engineering.
- Check: Explain when you would use search, a better prompt or fine-tuning.
- Check: Solve Jump Game from memory, and prove that it is right.
- Check: Explain why one model server can answer many people at the same time.
- Done: you can do all three, and your capstone page names one user, one problem and a list of what you leave out.

# Week 18: The capstone
Four of these five days build one product. Build a thin working line from start to end first, then make it stronger. Your capstone is the thing interviewers will remember about you.

## Day 86
One request, all the way through: that is the goal of today. No extra features, no nice colours. In DSA, put dynamic programming on one page that you can read before every interview.
- agentic-ai: 1 2 4
- dsa: 1 2 3 5
- system-design: 1 3 4 6

## Day 87
An approval must belong to one exact action. If the action changes, the person must be asked again. In System Design, machine learning systems start: the first question is always what you want to predict, and why.
- agentic-ai: 1 2 4
- dsa: 1 2 4 5
- system-design: 1 2 3 6

## Day 88
You built the test tool yourself in week 15, so use it now. Recommendations follow an idea you know from search: first find many, then sort the best.
- agentic-ai: 1 2 4 5
- dsa: 1 3 4 5
- system-design: 1 2 3 6

## Day 89
Put your capstone under load and break it on purpose, on your own computer. What you find today can't surprise you in front of an interviewer. Write down the numbers.
- agentic-ai: 1 2 4 5
- dsa: 1 2 4 5
- system-design: 1 2 3 6

## Day 90
Release day. Write the README for a stranger who has three minutes. Say what works, what doesn't, and what you would do next. Then celebrate a little: you have earned it.
- agentic-ai: 1 2 4 5
- dsa: 1 2 4
- system-design: 1 2 3 6

## Practice 18
Explain your capstone to a person who knows nothing about it. If they understand the problem after one minute, you are ready for an interviewer.
- Mock: Present your capstone as a design review, in 45 minutes — 10 minutes for the overview, 20 minutes for the two hardest parts, 15 minutes of questions. Ask a friend or an AI assistant to doubt every decision, and answer with numbers where you have them.
- Story: Why do you want to build AI agents, and not something else?
- Check: Show the demo of your capstone in three minutes, recorded.
- Check: Say how your capstone behaves when the model, the database or a tool is down.
- Check: Solve one bit problem and one greedy problem of this month again, 15 minutes each.
- Done: a stranger can start your capstone with the README alone. If not, fix that first. It is the most valuable hour of the week.

# Week 19: Ready to be asked
No new building blocks any more, or almost none. You turn what you know into clear answers. Speak aloud every day now, because knowing and saying are two different skills.

## Day 91
In an AI design interview, start with the users and the numbers, not with the model. String matching is rare in interviews, so learn the idea and don't lose sleep over it.
- agentic-ai: 1 2 4 6
- dsa: 1 2 4 6
- system-design: 1 3 4 6

## Day 92
Today two tracks meet: you design agent platforms, which you have already built in small. Use your own projects as examples, because nobody else has them.
- agentic-ai: 1 2 4 6
- dsa: 1 3 4 5
- system-design: 1 3 4 6

## Day 93
For every choice, practise one sentence: "I take this, because… and I accept that…". Interviewers write down exactly that kind of sentence.
- agentic-ai: 1 2 4 6
- dsa: 1 2 4 5
- system-design: 1 2 3 5

## Day 94
Write your stories down today, with your own part and a real result. Never invent a number. An honest "about" is fine.
- agentic-ai: 1 2 3 6
- dsa: 1 2 3 4
- system-design: 1 2 3 5

## Day 95
Answer the questions aloud and time yourself. One clear minute beats five long ones. If a question has no answer in your head, write it on a card for tomorrow.
- agentic-ai: 1 2 4 6
- dsa: 1 4 5
- system-design: 1 3 4 5

## Practice 19
This is how a real coding round feels: two problems, 45 minutes, no help. Nobody solves everything. Keep talking, also when you are stuck.
- Mock: One full coding round: two problems in 45 minutes — Take LeetCode [1657. Determine if Two Strings Are Close](https://leetcode.com/problems/determine-if-two-strings-are-close/) and [1926. Nearest Exit from Entrance in Maze](https://leetcode.com/problems/nearest-exit-from-entrance-in-maze/). No hints and no running until you have checked the code by hand. Then score yourself: understanding, plan, code, tests, talking.
- Story: Choose your five best stories, and tell each one in two minutes.
- Check: Answer "Tell me about a project" in three minutes, with one number.
- Check: Explain the capstone in one drawing.
- Check: Say what you would ask an interviewer at the end. Prepare three questions.
- Done: you solved at least one problem fully and explained the other one. If not, do another round in two days, before day 98.

# Week 20: The real thing
Less work, more rest, and full rehearsals. Don't learn anything big and new now. You have done the work, and this week you practise showing it.

## Day 96
A day of timed sets. When the clock runs out, stop, and look at what went wrong while it is fresh. One mistake you understand is worth three new problems.
- agentic-ai: 1 3 4 5
- dsa: 1 2 3 4
- system-design: 1 3 4

## Day 97
Collect the proof behind every line of your CV: a link, a number, a decision. Remove every line you can't defend for five minutes.
- agentic-ai: 1 2 3 6
- dsa: 1 2 3 4
- system-design: 1 3 4

## Day 98
Three hours like a real interview day. Eat before, put your phone away, and don't stop in the middle. Afterwards, be a fair judge: what did you do well?
- agentic-ai: 1 3 4 5
- dsa: 1 3
- system-design: 1 2 4

## Day 99
First repair the weakest point from yesterday, and nothing else. Then take a long break, and run the second full loop: it shows you whether the repair worked. Go to bed early tonight.
- agentic-ai: 1 2 5
- dsa: 1 3 4
- system-design: 1 4 5

## Day 100
The last lesson day. Look at the first page of your notes, and then at your capstone. The distance between the two is your answer to "can I do this job?".
- agentic-ai: 1 2 4
- dsa: 1 2 3 4
- system-design: 1 2 5 6

## Practice 20
You are at the end of the road, and at the start of the next one. Plan your applications today, and keep one small practice round every week until you sign a contract.
- Mock: The full loop, with real breaks — 20 minutes coding, 25 minutes design, 15 minutes stories. Use one problem from your list of mistakes, one design you have not drawn for a month, and two stories. Record it, and compare it with your first recording.
- Story: Tell your best story once more, to a real person if you can.
- Check: Choose ten companies and write one line for each: why them, and why you.
- Check: Put your CV, your capstone and your two best projects behind one link.
- Check: Write your weekly plan for the coming two months: applications, practice and rest.
- Done: the first three applications are out. You did it. Well done, and good luck.
