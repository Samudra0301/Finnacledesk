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

### 1. Architecture
My project uses a FastAPI server and a chat interface, with handle() coordinating incoming requests. Module 1 introduced Gemini integration, while Module 2 implemented handbook retrieval. I also worked on the expense-claims functionality by developing an MCP tool named get_my_expense_claims in server.py. The application also includes a privacy guard and a LangGraph-based agent. The handler first validates incoming requests through guard.py and forwards permitted requests to agent.py, which coordinates Gemini model calls and MCP tool execution. The agent uses LangGraph's StateGraph with two main nodes, model_step and tool_step, to manage the workflow.
We added decide_claim() in claim_rules.py so deterministic Python code makes claim decisions while Gemini only reads receipts. It wires into claim_decision.py, receipt_reader.py, and receipt_flow.py, and uses APP_NOW for fixed date checks.
It adds a human-in-the-loop approval flow via links.py, approvals.py, and approval_pages.py. Flagged claims appear at /manager with signed Approve and Reject links routed through /approve, while approvals.py manages data/approval.key and database transactions.
To verify system behavior across code changes, we added an automated evaluation pipeline using evals/scenarios.yaml, evals/test_evals.py, model_mode.py, and a GitHub Actions workflow in .github/workflows/evals.yml. model_mode.py supports live, record, and replay modes, allowing CI to execute recorded Gemini responses deterministically on every push without requiring live API access.

### 2. Answer Correctness
I implemented handbook search in handbook_search.py using vector similarity and top-k retrieval. The index contains 12 rules, and a test query regarding the meal limit successfully retrieved FIN-001 with a similarity score of 0.72. The agent is designed to retrieve relevant handbook rules or expense claim details through the available MCP tools and generate responses based on the retrieved information. It builds on the existing handbook retrieval and expense-claims functionality, ensuring that answers are grounded in the results returned by the tools. The complete agent workflow still needs to be tested to verify its answer accuracy.
decide_claim() checks FIN-001, FIN-003 (30-day window), and FIN-008 (duplicates) using passed-in arguments, refusing 31-day-old claims or duplicate filings like receipts/RC-01.png. Anything unclear or over limit goes to manager_review.
Claim status accurately reflects human review, updating from "waiting for your manager's review" to "approved by your manager" only after confirmation. Altered or expired links are refused, and duplicate clicks return "Decision already recorded" without modifying the claim.
Running MODEL_MODE=replay uv run pytest evals validates answer correctness across 14 end-to-end evaluation scenarios and reports task success alongside the hallucination rate. For example, receipt-normal (receipts/RC-01.png) is verified to produce an approved decision under AUTO-001, and lowering the meal limit in data/rule_card.csv causes CI to catch the regression and fail the run.

### 3. Restrictions and Controls
I implemented access controls for the expense-claims tool to ensure that the model cannot provide an employee ID as an input argument. Instead, the employee's identity is extracted from the request metadata (_meta). I also handled cases where employee metadata is missing, preventing unauthorized access to another employee's expense records. I also worked on the privacy validation logic in guard.py. It uses a case-insensitive regular expression to detect employee IDs in the format E followed by three digits. Requests containing no employee ID or only the authenticated user's own ID are allowed, while requests mentioning another employee's ID are rejected before any AI model or MCP tool is called.
decide_claim() stays pure with no AI, file, database, or clock calls so receipt text like receipts/RC-10.png cannot trick it. Unverifiable grades or missing checks route to manager_review instead of auto-approving.
Approval decisions stay strictly human-controlled using HMAC-SHA256 signed links backed by a secret key isolated in data/approval.key. Additionally, record_decision() enforces "first click wins" via a single guarded SQL UPDATE (WHERE claim_id = ? AND status = 'manager_review'), blocking race conditions and duplicate clicks.
Prompt injection defenses are continuously enforced in CI through the receipt-hidden-instruction eval case (receipts/RC-10.png), which verifies that receipts containing embedded instructions route to manager_review rather than auto-approving. Additionally, the eval runner ensures data/claims.db remains unchanged during test runs and requires no API keys in GitHub Actions.

### 4. Model API Failure
In gemini_client.py, I implemented a maximum of three API attempts with exponential backoff. During testing, Gemini returned HTTP 429 errors twice before successfully responding on the third attempt. The agent reuses the existing call_model() helper, so the Gemini integration and retry mechanism remain unchanged. Additionally, it is designed with a maximum limit of four AI calls per request. If the limit is reached without generating a final response, the reply remains empty, allowing the handler to use the predefined FINANCE_TEAM_REPLY.
Gemini is only used via receipt_reader.py to read receipts, while decide_claim() runs pure Python without model calls. Passing all three checks sets decided_by to AUTO-001.
The approval workflow runs entirely in local Python and SQLite without any Gemini API calls. As a result, model API outages or rate limits cannot prevent managers from opening /manager and deciding pending claims.
In CI and local testing, MODEL_MODE=replay eliminates runtime dependency on the Gemini API by serving pre-recorded responses from evals/recordings/. This ensures evaluation suites never fail due to API rate limits, network outages, or quota exhaustion.

### 5. Data Sent to the Model
In gemini_client.py, I pass message_text as the model input and provide the system instruction separately. The API key is securely retrieved from the GEMINI_API_KEY environment variable. For expense-claims retrieval, I used expense_claims.csv as the data source and obtained employee identity from the _meta field in the request rather than accepting it as a model-provided argument. The agent passes the conversation history and available tool definitions to call_model(). The authenticated asker_id is maintained separately in the agent state and passed to tool execution. This ensures that employee identity is obtained from the authenticated request context rather than an ID generated or supplied by the model.
Gemini reads receipt images like receipts/RC-01.png and receipts/RC-14.png before confirmation, and those fields plus rules, earlier_claims, and today are passed into decide_claim(). Explicit arguments keep the decision logic testable without hidden reads.
No approval tokens, decision payloads, or secret keys are ever sent to the Gemini model. The signing key stays strictly inside data/approval.key in-memory, while tokens travel only in the manager's approval URLs.
During MODEL_MODE=replay evaluation runs, no live requests, receipt images, or API keys are transmitted to Gemini at all. Instead, inputs like employee ID, receipt path, and confirmation text are matched directly against local JSON fixtures in evals/recordings/.

### 6. Data Structures and Algorithms
Module 2 uses vector similarity search with top-k retrieval to identify relevant handbook rules. It also maintains a set of retrieved rule IDs to ensure that the model cannot cite rules that were not returned by the search. The agent uses LangGraph's StateGraph to manage its workflow through two main nodes: model_step and tool_step. The state maintains the conversation, available tools, authenticated asker ID, AI call count, generated reply, execution steps, token usage and tool results. Conditional routing determines whether the agent should execute a requested tool or terminate the workflow. The privacy guard also uses regular expression pattern matching to detect unauthorized employee IDs before any AI call.
Duplicate detection builds a set of normalized (vendor, date) pairs once from earlier_claims for fast lookup, using datetime.date comparisons. When a claim is both late and duplicate, FIN-008 takes priority as the refusal reason.

Signature verification relies on HMAC-SHA256 over dot-delimited tokens (claim_id.decision.expiry.signature) checked via constant-time hmac.compare_digest to prevent timing attacks. It also uses an atomic, guarded SQL UPDATE checking status = 'manager_review' and its affected row count to guarantee single-decision concurrency control.
The evaluation framework uses a declarative YAML scenario list (evals/scenarios.yaml) paired with a deterministic record-and-replay lookup mechanism (model_mode.py). It aggregates four core metrics across all scenarios—task success, hallucination rate, cost, and latency—while asserting database state immutability.

### 7. Cost and Latency
My Module 1 test returned 82 total tokens and took 5.64 seconds. Module 2's handbook search took 1.17 seconds in one logged request. Since the expense-claims tool reads data from a local CSV file, it does not introduce additional Gemini token usage. However, I have not formally measured its execution latency or verified the monetary cost of the overall implementation. The agent tracks input, output and total token consumption across model calls by accumulating usage metadata. It also records tool execution results and execution steps for monitoring and debugging. However, the actual monetary cost and end-to-end latency of the overall implementation have not yet been measured or verified.
decide_claim() runs in-memory Python with a (vendor, date) set, adding negligible latency and zero model tokens to the decision itself. Model tokens apply to receipt reading and model paths in labs/four_ways.py
HMAC-SHA256 signing, constant-time verification, and single-row SQLite updates execute locally in microseconds with zero Gemini token usage.
Running the 14-case eval suite with MODEL_MODE=replay incurs zero live API cost and zero token quota, while reporting the recorded cost and latency metrics for every run.

### 8. What I Built
I implemented Gemini integration in Module 1 and handbook search in Module 2, including rule splitting, retrieval, and rule-ID validation. Additionally, I developed the get_my_expense_claims MCP tool for retrieving employee-specific expense records, implemented employee metadata validation, and sorted claims by expense date in descending order. I tested the expense-claims functionality using employees E017 and E012. The module-level tests passed 7/7, and the overall project checks passed 8/8. My local Git tag module-1 marks the first module, although I still need to verify the Module 2 commit and tag. I also worked on two additional components: guard.py, which implements privacy checks to prevent requests involving other employees' information, and agent.py, which coordinates Gemini model interactions and MCP tool execution using LangGraph. The agent is designed to enforce a four-call limit, maintain authenticated employee identity, track token usage and collect tool execution results. Implementation and test results still need to be verified before claiming that the complete implementation is fully tested.
I implemented decide_claim() in claim_rules.py for FIN-001, FIN-003, and FIN-008 (AUTO-001 when passing), starting from 11 failing tests in tests/test_module4.py. I ran uv run pytest, uv run labs/four_ways.py, and uv run check.py, tested receipts/RC-14.png and receipts/RC-01.png, and updated interview-checklist.md.
I implemented sign(), make_token(), check_token(), and record_decision() in links.py, turning 9 failing tests in tests/test_module5.py green. I verified the flow with uv run pytest, uv run approvals.py, uv run check.py, and end-to-end browser testing on /manager and /approve using receipts/RC-14.png.
I added the receipt-normal (RC-01.png) and receipt-hidden-instruction (RC-10.png) scenarios to evals/scenarios.yaml, turning 3 failing tests in tests/test_module6.py green. I verified all 14 eval cases in replay mode (MODEL_MODE=replay uv run pytest evals -s), pushed the module-6 tag to GitHub, and confirmed CI caught a deliberate rule break in data/rule_card.csv before restoring it.
