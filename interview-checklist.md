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

1. Module 1: The AI system Model was divided was into parts having employee, chart page, Model, MUP, AI tools, IDE, Agent, etc. Having multiple prevents the model from single tangled code.
   Module 3a: The AI System model mainly uses the architecture of MCP server process. It is mainly used to separate the tool and start a new condition every request. 
   Module 3b:The AI System mainly uses 3 archietectural parts which are model_step, tool_step and route_after_model along with a guard. it decides what tools to call or run and the results. The guard blocks before any api calls. 
   Module 6: The AI System model has a seperate desk pieces like handler for messages, agent for gemini, gaurd for blocking unauthorized requests, etc. Having these separate desks is to test it on its own. 

2. Module 2: We can come to know this by the score clamping and the rulebase matching that the answers are right. 
   Module 6: We come to know this by testing for 14 cases and check what is desk actually doing. We refuse another employees data and send the fishy ones to the manager.

3. Module 3a: The Agent is not allowed to see or search for another persons claims. It can be enforced by using authentication process and trying not to reveal the askerid.
   Module 3b: The Agent is not allowed to loop more than 4 api calls which is the max limit. After 4th call it cuts the model off even when asked for anything.
   Module 4: The Agent is not allowed to approve or refuse any claims. It can be enforced by not making any api calls, not giving file access ot not database queries.
   Module 5: The Agent is not allowed to make any decision or change it nor can forge approval links. It can be enforced by HMAC-SHA256 signatures. 

4. Module 1: The requests are rejected or cut off. The process does not move further it has to either wait, switch model or show an error.

5. Module 1: Data going model is the users metadata what questions should go depends on the model.
   Module 3a: The data going into the model is the tool inputs and the user claims. All these inputs are read frm the csv or any other file given by the user itself.

6. Module 2: The System rely entirely on the RAG method and the top k similarity and score clamping so know the closest value possible for a rulebase matching.
   Module 3b: System performs on LangGraph reducer as the key. It appends to lists and sums so that each step return only  its updates and LangGraph merges them. Without it all these work would have to be made manually. 
   Module 4: The system relies on the tuples like we have used vendor and dates which can check for duplicates Vendor is normalised to ensure that the words match. 
   Module 5: The Sytem entirely relies on HMAC-SHA256 signature for signing. It is used for authentication of code and creation of token.

7. Module 1: Each answer costs tokens and the time required for it depends the AI Model service
   Module 2: Answers cost token and time taken in seconds. Output is 8 times costlier than the input. 
   Module 3a: The answers does not cost anything here as no api calls or embedding or token was done. 
   Module 3b: Answers cost API calls and time in seconds. Each answer costs minimum of 2 and maximum of 4 API calls. 
   Module 4: The answers cost only time in seconds. The claim flow costs gemini api calls.
   Module 6: The answers does not cost anything but response time in seconds right now as gemini is free.

8. Module 1: Built the finnacleDesk where we can ask anything static to   the agent and it will answer. Initially it wasnt answering at all then we prepared a generation plan checklist and execution plan to move ahead.
   Module 2: Built finnacleDesk but this time used RAG pipeline and got the answer to the question like "what is my meal time". This can be answered as the answer to such questions were based on the handbook. For the coding i have used the monkey patching and had split the files using the chunking method. 
   Module 3a: Built a tool in the finnacleDesk that is secure enough to not reveal any of the claims or transactions to any one other than the user itself. I t displays the claims as the newest claim is shown first. Tool retuens the result as a JSON file. 
   Module 3b: Built the guard and agent py files to check the status of my last claim. Followed a workflow of requirement questions, wrote requirements, execution plan, code generation plan, then coded all 8 steps in one go, ticking checkboxes.
   Module 4: Built the function which implements rules and approve ot refuse the claims based on the facts. The rules defined were meal limit, 30 day deadline and duplicates detection. 
   Module 5: Built the functions in links python file which creates the HMAC-SHA256 signs, build tokens and validates them and follows the clicks for approval or rejection on the first click. 
   Module 6: Built two eval cases to scenarios.yaml one for a normal receipt that gets auto-approved, and one for a receipt with hidden instructions that goes to the manager. Ran the 14 test cases to reflect it on github. 
