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

### Module 1

**Question 1 (Architecture):** The desk has four layers: a FastAPI chat route in `main.py`, a handler in `handler.py` that guards and traces each message, an agent in `agent.py` using LangGraph to loop between AI calls and tool calls, and two MCP tools (`search_handbook` and `get_my_expense_claims`). When E017 asked "What is the status of my last claim?" the steps showed `["ai", "tool", "ai"]`.

**Question 4 (API failures):** When a Gemini API call fails, call_gemini() in gemini_client.py automatically retries up to 3 times with exponential backoff. After 3 failed attempts, it raises GeminiAPIError, and the handler prints an apology: "I'm having trouble connecting right now."

**Question 5 (Data to model):** 

**Question 7 (Cost and latency):** "What is FinnacleDesk?" used 86 tokens (44 input + 42 output) and took 2.15 seconds. The check.py test suite made several calls, each completing in under 2 seconds with token counts ranging from 58 to 86. With Gemini's pricing, each typical question costs a fraction of a cent, making the desk economical even with heavy use.

### Module 2

**Question 2 (Answer correctness):** The desk searches the handbook and shows only rules the search actually found as citations. When Gemini mentions FIN-099 (which doesn't exist), `found_rule_ids()` in `handbook_search.py` filters it out using a set intersection—only IDs in both the reply AND the passages are shown. In my tests, the meal question correctly cited FIN-001, while the FIN-099 question showed no citation for the hallucinated rule.

**Question 6 (Data structures):** The handbook search uses vector embeddings (arrays of 768 numbers) compared by cosine similarity to find meaning, not just matching words. `found_rule_ids()` uses a set built from the passages—checking if `id in found` is O(1) constant time and the handbook search keeps the top-k (5 best matches), so we never send Gemini irrelevant rules.

**Question 7 (Cost and latency):** 

### Module 3a

**Question 1 (Architecture):** 

**Question 3 (Guardrails):** The guard in `guard.py` uses regex `\b[Ee]\d{3,4}\b` to detect staff IDs and refuses before any AI call—when E017 asked "Show me E012's claims" (or "e012" in lowercase), the response showed only `"kind": "refusal"` with no AI or tool steps, so nothing about E012 ever reached the model. The `get_my_expense_claims` tool has no employee_id parameter—it reads who is asking from `_meta`, which is why E017 saw only EXP-0033.

**Question 5 (Data to model):** 

### Module 3b

**Question 1 (Architecture):** 

**Question 3 (Guardrails):** The agent enforces a 4-call limit: `routing_edge()` checks `ai_call_count >= MAX_AI_CALLS` and returns `END` to stop a confused model from looping and spending money.

**Question 6 (Data structures):** 

**Question 7 (Cost and latency):** 

### Module 4

**Question 3 (Guardrails):** In Module 4, `decide_claim()` makes the approval decision in pure Python with no AI, returning one of four outcomes: "approved" (AUTO-001), "refused" (FIN-008 or FIN-003), or "manager_review" for anything unclear.

**Question 6 (Data structures):** In Module 4, the duplicate check uses a set of (vendor, date) pairs for O(1) lookups—"Cafe  Aroma " matched "CAFE AROMA" in the test, and checking stays constant time whether there are 1 or 1,000 earlier claims.

**Question 7 (Cost and latency):** 

### Module 5

**Question 3 (Guardrails):** In Module 5, approval links use HMAC-SHA256 signatures—changing one character in EXP-0035.approve.1795755245.<signature> makes check_token() return "invalid" because hmac.compare_digest() detects the mismatch in constant time, preventing forgery and timing attacks. record_decision() uses one guarded UPDATE with WHERE claim_id = ? AND status = 'manager_review'—when two approve clicks arrive simultaneously, only one finds status='manager_review' true and returns rowcount == 1, while the second gets rowcount == 0 because the status already changed to "approved".

**Question 6 (Data structures):** 

### Module 6

**Question 1 (Architecture):** 

**Question 2 (Answer correctness):** 

**Question 7 (Cost and latency):** 

### All Modules

**Question 8 (What you built and how):**