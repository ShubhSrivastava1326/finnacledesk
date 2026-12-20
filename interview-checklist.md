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

**Question 1 (Architecture):** FastAPI receives messages, the handler applies guards and tracing, and the LangGraph agent manages AI and MCP tool calls. The steps `["ai", "tool", "ai"]` show the AI called a tool and then generated the final answer.

**Question 4 (API failures):** Gemini retries failed API calls up to 3 times using exponential backoff. If all attempts fail, it raises `GeminiAPIError`, and the handler displays an apology.

**Question 5 (Data to model):**

**Question 7 (Cost and latency):** Typical questions use around 58–86 tokens and take under 2.15 seconds. Gemini costs a fraction of a cent per question, making the system economical.

### Module 2

**Question 2 (Answer correctness):** Handbook citations are verified against actual search results using set intersection. This prevents hallucinated rules like FIN-099 from appearing as valid citations.

**Question 6 (Data structures):** The system uses 768-dimensional vector embeddings and cosine similarity to find relevant handbook rules. It retrieves only the top 5 results, while set lookups take O(1) time.

**Question 7 (Cost and latency):**

### Module 3a

**Question 1 (Architecture):**

**Question 3 (Guardrails):** Regex detects staff IDs and blocks requests involving other employees before any AI call. The claims tool uses `_meta` to identify the logged-in employee, preventing access to others' claims.

**Question 5 (Data to model):**

### Module 3b

**Question 1 (Architecture):**

**Question 3 (Guardrails):** The agent has a maximum limit of 4 AI calls. Once reached, `routing_edge()` sends the workflow to END, preventing infinite loops and unnecessary costs.

**Question 6 (Data structures):**

**Question 7 (Cost and latency):**

### Module 4

**Question 3 (Guardrails):** Claim decisions are made using pure Python logic without AI. Claims are automatically approved, refused based on policy, or sent for manager review when unclear.

**Question 6 (Data structures):** Duplicate detection uses a set of normalized vendor and date pairs. This provides O(1) lookups and catches duplicates despite differences in capitalization or spacing.

**Question 7 (Cost and latency):**

### Module 5

**Question 3 (Guardrails):** Approval links use HMAC-SHA256 signatures to prevent tampering and forgery. Database updates use conditional SQL to ensure only one simultaneous approval request succeeds.

**Question 6 (Data structures):**

### Module 6

**Question 1 (Architecture):**

**Question 2 (Answer correctness):** Added 14 automated evaluation cases running on every GitHub push. The tests showed 0% hallucination across 5 answer cases and confirmed hidden receipt instructions cannot bypass approval checks.

**Question 7 (Cost and latency):** The full evaluation used 16 AI calls and cost approximately $0.009. Median latency was 3.73 seconds, showing the system is inexpensive and efficient.

### All Modules

**Question 8 (What you built and how):** Built FinnacleDesk, an AI-powered employee expense assistant using FastAPI, LangGraph, Gemini, and MCP tools. Added handbook search, secure employee-specific claim access, automated policy decisions, manager approvals, receipt processing, security guardrails, and automated evaluations.