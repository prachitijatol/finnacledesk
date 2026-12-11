# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1. So the architecture has the parts - a chat page, a server, a gemini_client and also metadata. It also has agents and tools included too. They are required for a smooth running of the website FinnacleDesk. It also has a tool. There's an agent loop which has the AI model, the knowledge (handbook), and the tools. The architecture also includes eval checks and CI.
 
2. I know the AI's answer is correct as it is following the company's handbook and not telling the answer based on its own AI, meaning I used the concept of RAG to ensure correct answers are being told. 

3. The agent is not allowed to take an input in the tool, it is not allowed to name the employee. Whoever is asking the question, it should come from the request's _meta (which is under the @mcp.tool() decorator, as the function), and it is also not allowed to decide the claim on its own. It is enforced by the mcp decorator. The agent has a 4 call limit and it is enforced by the guard. The agent is also not allowed to show other's claims to other people, they can only see theirs. 
The agent is only allowed to read the receipt for the claims, it is not allowed to make the decision. The decide_claim() makes the decision in plain Python. And if there is anything not fine(like amount exceeding the limit or grade not known), then it goes over to manager review rather than approval.
At the manager side, the manager can approve or reject the claim, and once a decision has been made, it can not be changed.

4. When the model's API limits or fails you, the AI calls three times before showing the apology message. It also checks for each error encountered, including the wifi error (it makes sure that the website is working on wifi only).
There's a rule card, which relies on a decision table and is read from a file. It is required as a limit changes without a code change. And there's also the duplicate check, which is basically a set of (vendor, date) which pairs the employee's old claims. It is required as each duplicate check is one lookup.

5. The data that goes in the model is made up, no real data is going. The keys are kept in env only and don't show up when a question is asked. We run test cases. The tool has no input, the model can not name an employee.
The life of the claim is a state machine, meaning it waits then either gets approved or rejected. No claim is allowed to be skipped or return. Decision is made only once, only one conditional update which has a hash on the link. A changed link will be rejected.

6. The handbook search depends on the vector similarity algorithm, with the top-k approach. The rule id check uses the set of ids the search returns. 
The agent is using graph as its data structure, with a model node, a tool node and an edge which checks the limits. The guard uses a pattern match on staff IDs before any AI call as its algorithm.

7. One answer costed 92 tokens and it is a few seconds slow.
The cost for eval checks was of 16 AI calls, 16752 input and 1598 outputs tokens. The latency median is 3.73s per case.

8. I built all the things mentioned in module 1. I built all the things mentioned in module 2 checklist. I built all the things in the module 3a and module 3b. I built all the checks mentioned in module 4, made the claims. I followed all the checks mentioned in module 5 and implemented them. I followed the guide for module 6 and did eval checks.
