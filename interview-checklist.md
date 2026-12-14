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

1.  
Module 1: The architecture starts with the EMPLOYEE, then the CHAT AGENT, then the GUARDRAIL, then the AGENT LOOP, which consists of the AI MODEL, the KNOWLEDGE HANDBOOK, and the CODE. Here, this takes help from CODING RULES and HUMAN APPROVAL. Later, it feeds to RECORDS. This whole system comes under the AI G.U.I.D.E.
Module 3a: We did the GuardRail and the MCP tool handling in this module. It sits outside of the AGent Loop. So only our code enforces the rules and does the rejection work.
Module 3b: Here we monitor the messages passed.
Module 6: We added evals scenraios.yaml file to check the responses. Also, we get the answers without making the AI Gemini calls because they are already recorded.
   
 2.
Module 2: We can always check the citations to manually verify the AI results.
Module 6: We added automated evals to verify the AI's responses against expected results. Now our tests run using previously recorded Geimini responses. Thus, we can get consistent correct results.
    
3.
Module 3a: The agent is not able to view another employee id's claims. It is not going to get that input only. Handled outside the agent loop with the help of GuardRail, which enforces the tool funciton we wrote the body of. The function get_my_expense_claims was used here.
Module 3b: Agent not allowed to fetch someone else's data, same as the module 3a. We added a limit of 4 AI calls.
Module 4: Agent is not allowed to approve or reject on its own. It tells whether the rules are passed/rejected. You can only decide the claim as approvable, and if any rule(s) get violated, then passed on to the manager so he/she can review it themselves.
Module 5: The agent not allowed to auto-approve the claims which have one or more rules failing. Here, the claim is sent to the manager who can approve / reject using links given. The links are generated by the employee id, and unique to the employee, so also ensuring security. No one can tamper the link without the secret key used for signing.

4.
Module 1: If API fails, we return the error which is handled by handler.py file. We write a generic line which is already going to be described by the handler.py file. Some common errors are when multiple people using same WIFI network sending requests. Here, Gemini feels like a DDOS attack. So switching to Mobile Hotspot will fix the error of handling too many requests.
  
  5.
Module 1: Only the made up data goes in to the model. Data like the API keys which are supposed to be secret NEVER go into the model, they are safe.
Module 3a: The data of the employee, the expense claims etc.

 6.
Module 2: Depends on the RAG Retrieval Augmented Generation daat structure. It tries to match which vector closely matches based on various parameter, for exmple the finnacledesk used around 3000 vectors / parameters.
Module 3b: This uses Lang Graph state graph.
Module 4: Just normal if-then-else blocks in the claim_rules.py file. And normal for loops used.
Module 5: Normal if blocks used here. We also did the sqlite3 codes....actual sequel queries to Update the Status = approve/reject. We also used the signing algorithms and performed various checks like correct link format like 4 parts, 3 '.' counts, then correct EXP-XXXX format for claims, then 64 bytes hex format.
   
 7.
Module 1: One answer costs tokens (smallest unit of text). Here, output tokens cost more than input tokens. The time taken is the total time for the response which also includes any retries.  
Module 2: I dk what RAG costs. But the handbook vector matching takes time which wasn't there in Module 1. And total of 5 paassages here.
Module 3a: 
Module 3b: 
Module 4: The image scanning takes the longest time to process. The claim evaluation cost isn't much, as the claim_rules is evaluated in python code itself, so few milliseconds.
Module 6: Normally, the evals run in replay mode require almost no time, they are very quick. But, for times like updating the AI model, for example from Gemini 3.5 to some newer model, at that time we will run the evals again in live and recording mode, which take significant time. Even take hours to record and store.
 
8.
Moule 1: We wanted to add just one feature - the Gemini Call. For that, we needed to write down Functional Requirements and Guardrails. So one functionality produced so many features/guardrails to consider. We cloned the pre-existing Git repository into out local machine. We then made the necessary changes, documented the requirements, created an execution plan, an implementation plan, and then with the help of our companion Kiro, made the necessary changes and ran the tests. All the tests passed except one, which was skipped. We then committed to the repo with label Module 1 something. We created own repository (name: finnacledesk) on our own GitHub account and committed and pushed the tags. To finish off, we typed answers to interview questions, which are also going to be pushed into our GitHub repo.
Module 2: We had to build a RAG based system which would return the most relevant rule along with its calculated score and citations. The basic flow is that you have a big Document, then you break it into RULES/CHUNKS and then create vector for each chunk. Now, you convert given customer order into numerical values between 0 and 1. Then map the order with each rule and return the TOP-K results. Here, we did not use the threshold to discard the irrelevant results. We also did citations part which returns where the rule is in the document, so easy to verify.
Module 3a: We built the actual function, the get_expense_claims function which we decorated using @mcptool. So now the handling is done on the code part itself, not the AI model.
Module 3b: We wrote into guard.py and agent.py. We handled max AI calls to 4, also made sure an employee can only read its own data, cannot view someone else's data. We got the Guard outside of the agent loop, so the AI model never gets another employee's data as input.
Module 4: We built tha claim_rules.py file into the system so that FinnacleDesk is able to read through the images and then also evaluate on the claims, with 3 rules : Duplicate, Grade Limit, 30 Day Limit.
Module 5: We built the manager approve / reject mechanism in the desk. Here, we formed two links each for approve and reject. Also learnt about UNIX timestamps. The link made of 4 parts - claim id, approve/reject, UNIX timestamp, and the HMAC signature 64 byte formed using the first three parts + secret key. We performed various security checks to make sure no link is tampered and the correct claim which is supposed to be approved by manager is approved/rejected. We We reviewed the pytest files as well to get a good understanding of how tests are written.
Module 6: Here, we added automated evaluation (evals) scenarios in the desk. We also checked the evals on GitHub after out 'git push' commands on powershell. It made us better understand where exactly changes are made. And also verified the time taken to run the eval tests is significantly large.