# Module 0: Before you set sail: The Code

**Time:** about 2.5 hours. **Prerequisites:** none.

## Learning objectives

By the end you can:

- Explain what interviewers actually grade: structure, trade-offs and communication.
- Run any design in the same six steps (The Code).
- Turn a vague prompt into scope, actors and numbers by asking five questions.
- Name the three common mutinies and avoid them.

## 1. What a system is

Every system is three things:

- **State:** data that must survive.
- **Compute:** code that transforms it.
- **Communication:** moving data between the two, and between machines.

Cache, queue, CDN and load balancer are ways to rearrange those three to win on speed, scale, cost or safety. Two forces always push on you: **load** (more users, more data) and **failure** (things break, networks lie). A quieter third force is **change**: keep it simple enough to change.

> A design is a set of trade-offs under constraints, not a drawing. The drawing is the receipt.

## 2. The Code

| Step | Pirate name | First-principles question |
|---|---|---|
| 1 | Read the map | Who uses it, what data, how is it touched, how fresh, how big? |
| 2 | Count the crew and cargo | What is the load, and what does it force? |
| 3 | Chart the route | What are the entities, the key, the API? |
| 4 | Build the ship | What is the simplest design that meets the numbers? |
| 5 | Reinforce the hull | Where is the riskiest part, and what are the options? |
| 6 | Weather the storm | What breaks, and what happens to users when it does? |

Rule: never set sail without asking the captain (the interviewer) where the treasure is.

The pirate names are labels to help you remember. The questions are the real content.

## 3. Read the map: five questions

1. **Who uses it, and for what?** Actors and the 3 to 5 core use cases. Say what is out of scope.
2. **What data exists?** Entities, relationships, size per item.
3. **How is it touched?** Reads vs. writes, ratio, peak vs. average, burstiness.
4. **How fresh and how correct must it be?** Staleness tolerance, loss tolerance, ordering.
5. **How big and how fast?** Users, requests per second, storage, latency target.

Functional requirements tell you the API and data model. Non-functional requirements tell you the architecture.

Commit to assumptions out loud ("I'll assume availability over consistency, say if you disagree") instead of waiting for permission. Budget the clock: requirements take about 5 to 8 minutes.

## 4. Running example: a library lending app

1. **Who:** members (search, borrow, return), librarians (add books, handle fines). Out of scope: e-books, payments.
2. **Data:** books (title, author), copies (a physical item), members, loans (member, copy, due date).
3. **Touch:** browsing and search are reads and dominate; borrowing is a rare write; spike at the start of term.
4. **Fresh and correct:** "is this copy available?" must be right (two people cannot borrow one copy); search results can be a few minutes stale.
5. **Size:** 500k members, 2M copies, about 100k loans a day, which is about 1 write per second on average. One relational database is plenty.

The payoff to say out loud: question 4 says the borrow path needs strong consistency and question 5 says that is cheap at this size, so no exotic database is needed. Question 3 says search is the part that might need a separate index.

The same app runs through the whole Code:

| Step | In the library app |
|---|---|
| 1. Read the map | Members and librarians; borrowing must be exact, search may be stale; about 1 write per second |
| 2. Count the crew and cargo | Tiny write load, so one relational database is enough; term-start read spike |
| 3. Chart the route | Books, copies, members, loans; `POST /loans`, `GET /books?query=` |
| 4. Build the ship | App servers, one database, a search index for browsing |
| 5. Reinforce the hull | Two people borrowing the last copy: row lock vs. unique constraint |
| 6. Weather the storm | Search down: fall back to basic title lookup; database failover: read-only for a few minutes |

## 5. Common mutinies

- **Jumping to boxes.** Drawing before you know the scope.
- **Silent thinking.** The interviewer cannot grade what they cannot hear.
- **Buzzword dropping.** Naming a technology without saying the problem it solves and what it costs.

![Comic: a candidate stares silently at a whiteboard. Ten minutes later the captain says, I couldn't hear anything, please think out loud. The candidate answers, I was! Internally. Caption: Mutiny number two, silent thinking.](assets/comics/silent-thinking.svg)

## 6. Live session (60 min, Fellowhire whiteboard)

In pairs, one person designs and one plays the captain. Swap halfway.

- Round 1: clarify only. Prompt: *design a bike-share system*. Spend 8 minutes on the five questions, then stop.
- Round 2: say your plan out loud in 60 seconds, then do steps 1 to 3 for a podcast app that logs listening events.

An example opening for bike-share: *"Before I draw anything I want to confirm scope. I'll focus on finding a bike, unlocking it and ending a ride; billing and maintenance are out of scope unless you want them. Quick scale check: roughly how many bikes and riders? Then I'll estimate load, define the API, sketch the high-level design, and pick one area to go deep on. Does that plan work for you?"*

## Homework

1. Write The Code from memory, with the first-principles question for each step.
2. Run the five questions on an **online bookstore** (written, half a page). Say which question changes the design most, and why.
3. Record yourself (2 minutes) doing the opening for a prompt of your choice. Listen back and note one mutiny you committed.

## Check yourself

- [ ] I can list the six steps and their questions.
- [ ] I stated scope and out-of-scope before drawing.
- [ ] I committed to assumptions out loud.
- [ ] I can say what each of the five questions decides.
