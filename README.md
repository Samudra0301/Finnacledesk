# FinnacleDesk

> AI-powered Finance Help Desk with automated expense claim processing

FinnacleDesk is an intelligent help desk system for FinWorks company that answers employee questions about finance policies and processes expense claims with automated approval decisions. Built with AI agents, semantic search, and secure manager approval workflows.

## 🌟 Features

### 💬 Question Answering (Module 2)
- Semantic search over finance handbook using ChromaDB vector database
- Gemini embeddings for accurate policy retrieval
- Citations with confidence scores (verified/partial/unsure)
- Hallucination detection for invented rule IDs
- Privacy guard prevents access to other employees' data

### 📸 Receipt Processing (Module 4)
- Gemini Vision API extracts data from receipt images
- Waiting claim workflow with confirmation/correction
- Automated decision engine with 4 finance rules:
  - **FIN-001**: Meal limit by employee grade
  - **FIN-003**: Maximum claim age (30 days)
  - **FIN-008**: Duplicate prevention
  - **AUTO-001**: Auto-approval guardrails (₹1000 limit, meal only, no prompt injection)
- Three outcomes: approved, manager_review, refused

### ✅ Manager Approval (Module 5)
- HMAC-SHA256 signed approval links (48-hour expiry)
- Single-use token enforcement
- Terminal and web-based approval workflow
- Secure key storage (never committed to git)

### 🤖 AI Agent (Module 3b)
- LangGraph state machine with Gemini 3.5 Flash-Lite
- MCP (Model Context Protocol) tools integration
- Max AI calls limit to prevent infinite loops
- Usage tracking (tokens, cost, latency)

### 🧪 Evaluation & CI (Module 6)
- 14 automated test cases covering all functionality
- Replay mode: no API key needed, deterministic results
- GitHub Actions workflow runs on every push
- Metrics: task success, hallucination rate, cost, latency

## 📋 Table of Contents

- [Architecture](#architecture)
- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Detailed Setup](#detailed-setup)
- [Usage Guide](#usage-guide)
- [Running Tests](#running-tests)
- [Project Structure](#project-structure)
- [Module Overview](#module-overview)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)

## 🏗 Architecture

```mermaid
graph TB
    subgraph External["🌐 EXTERNAL USERS"]
        Employee[👤 Employee]
        Manager[👔 Manager]
        CI[🤖 GitHub Actions]
    end
    
    subgraph WebLayer["📱 WEB LAYER - Module 1"]
        UI[🖥️ Web Browser<br/>Chat UI]
        FastAPI[⚡ FastAPI Server<br/>main.py]
    end
    
    subgraph Core["🎯 HANDLER & ROUTING - Module 2 & 3"]
        Handler[📋 handler.py<br/>Message Router]
        Guard[🛡️ guard.py<br/>Privacy Guard]
    end
    
    subgraph AIAgent["🤖 AI AGENT - Module 3b"]
        Agent[🧠 agent.py<br/>LangGraph StateGraph]
        ModelTools[🔧 model_tools.py<br/>Gemini Client]
        MCP[🔌 mcp_runtime.py<br/>MCP Connection]
    end
    
    subgraph MCPServer["🛠️ MCP TOOLS"]
        SearchTool[🔍 search_handbook]
        ClaimsTool[📊 get_my_claims]
        HandbookSearch[📚 handbook_search.py<br/>ChromaDB Query]
    end
    
    subgraph Receipt["📸 RECEIPT PROCESSING - Module 4"]
        ReceiptFlow[🔄 receipt_flow.py<br/>Workflow]
        ReceiptReader[👁️ receipt_reader.py<br/>Gemini Vision]
        ClaimDecision[⚖️ claim_decision.py<br/>Decision Engine]
        ClaimRules[📏 claim_rules.py<br/>FIN-001/003/008]
    end
    
    subgraph Approval["✅ MANAGER APPROVAL - Module 5"]
        Approvals[🔐 approvals.py<br/>Signed Links]
        ApprovalPages[📄 approval_pages.py<br/>Routes]
        Links[🔑 links.py<br/>HMAC SHA-256]
    end
    
    subgraph Data["💾 DATA LAYER"]
        ClaimsDB[(🗄️ claims.db<br/>SQLite)]
        ChromaDB[(🧮 chroma_data/<br/>Vector Store)]
        CSVFiles[📁 data/<br/>employees.csv<br/>rule_card.csv]
    end
    
    subgraph Evals["🧪 EVALUATION - Module 6"]
        TestRunner[🧪 test_evals.py<br/>14 Test Cases]
        ModelMode[🎬 model_mode.py<br/>Replay System]
        Recordings[💿 recordings/<br/>Saved Responses]
    end
    
    subgraph External2["☁️ EXTERNAL SERVICES"]
        Gemini[🌟 Gemini API<br/>gemini-3.5-flash-lite]
        LangSmith[📊 LangSmith<br/>Tracing optional]
    end
    
    %% User flows
    Employee -->|💬 Chat/Upload| UI
    Manager -->|🔗 Approval Link| FastAPI
    CI -->|▶️ pytest evals| TestRunner
    
    %% Web layer
    UI <-->|HTTP| FastAPI
    FastAPI -->|POST /api/chat| Handler
    FastAPI -->|GET /approve| ApprovalPages
    
    %% Handler routing
    Handler -->|Check privacy| Guard
    Guard -->|❌ REFUSE| FastAPI
    Guard -->|✅ PASS| Agent
    Handler -->|📸 Image| ReceiptFlow
    
    %% AI Agent flow
    Agent -->|call_model| ModelTools
    Agent -->|call tools| MCP
    ModelTools -->|API| Gemini
    MCP -->|stdio| SearchTool
    MCP -->|stdio| ClaimsTool
    SearchTool --> HandbookSearch
    ClaimsTool --> ClaimsDB
    HandbookSearch --> ChromaDB
    HandbookSearch -->|embeddings| Gemini
    Agent -->|reply| Handler
    Handler -->|+ citations| FastAPI
    
    %% Receipt flow
    ReceiptFlow -->|read| ReceiptReader
    ReceiptReader -->|Vision API| Gemini
    ReceiptFlow -->|waiting| ClaimsDB
    ReceiptFlow -->|confirm| ClaimDecision
    ClaimDecision -->|check| ClaimRules
    ClaimDecision -->|rules| CSVFiles
    ClaimDecision -->|✅ approved| ClaimsDB
    ClaimDecision -->|❌ refused| ClaimsDB
    ClaimDecision -->|⚠️ manager_review| Approvals
    
    %% Manager approval
    Approvals -->|sign| Links
    Approvals -->|store| ClaimsDB
    ApprovalPages -->|verify| Links
    ApprovalPages -->|decide| Approvals
    Approvals -->|update| ClaimsDB
    
    %% Evaluation
    TestRunner -->|MODE=replay| ModelMode
    ModelMode -->|load| Recordings
    TestRunner -->|test| Handler
    TestRunner -->|📊 report| CI
    
    %% Data connections
    ClaimRules -.->|earlier claims| ClaimsDB
    
    %% Optional tracing
    Agent -.->|optional| LangSmith
    Handler -.->|optional| LangSmith
    
    %% Styling
    classDef userClass fill:#e1f5ff,stroke:#01579b,stroke-width:3px
    classDef webClass fill:#fff3e0,stroke:#e65100,stroke-width:2px
    classDef coreClass fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    classDef aiClass fill:#e8f5e9,stroke:#1b5e20,stroke-width:2px
    classDef dataClass fill:#fce4ec,stroke:#880e4f,stroke-width:2px
    classDef evalClass fill:#fff9c4,stroke:#f57f17,stroke-width:2px
    classDef externalClass fill:#e0f2f1,stroke:#004d40,stroke-width:2px
    
    class Employee,Manager,CI userClass
    class UI,FastAPI webClass
    class Handler,Guard coreClass
    class Agent,ModelTools,MCP,SearchTool,ClaimsTool,HandbookSearch aiClass
    class ClaimsDB,ChromaDB,CSVFiles dataClass
    class TestRunner,ModelMode,Recordings evalClass
    class Gemini,LangSmith externalClass
    class ReceiptFlow,ReceiptReader,ClaimDecision,ClaimRules aiClass
    class Approvals,ApprovalPages,Links coreClass
```

## 🚀 Prerequisites

Before you begin, ensure you have:

- **Python 3.12 or higher** - [Download](https://www.python.org/downloads/)
- **uv package manager** - [Installation guide](https://docs.astral.sh/uv/getting-started/installation/)
- **Gemini API key** - [Get it here](https://aistudio.google.com/app/apikey)
- **LangSmith API key** (optional, for tracing) - [Get it here](https://smith.langchain.com/settings)
- **Git** - [Download](https://git-scm.com/downloads)

## ⚡ Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/Samudra0301/Finnacledesk.git
cd Finnacledesk

# 2. Create environment file
cp .env.example .env

# 3. Edit .env and add your API keys
# Open .env in your editor and fill in:
# GEMINI_API_KEY=your_key_here
# LANGSMITH_API_KEY=your_key_here

# 4. Install dependencies
uv sync

# 5. Build the handbook index
uv run build_index.py

# 6. Verify setup
uv run check.py

# 7. Start the server
uv run main.py

# 8. Open in browser
# Visit: http://127.0.0.1:8000
```

## 📖 Detailed Setup

### Step 1: Clone the Repository

```bash
git clone https://github.com/Samudra0301/Finnacledesk.git
cd Finnacledesk
```

### Step 2: Configure Environment Variables

Create your `.env` file from the example:

```bash
cp .env.example .env
```

Open `.env` in a text editor and configure:

```ini
# Required: Get from https://aistudio.google.com/app/apikey
GEMINI_API_KEY=AIza...your_key_here

# Optional: Get from https://smith.langchain.com/settings
LANGSMITH_API_KEY=lsv2_...your_key_here
LANGSMITH_TRACING=true
LANGSMITH_PROJECT=finnacledesk

# System date for reproducible testing (required)
APP_NOW=2026-12-09T14:45:00+05:30
```

**Important Notes:**
- `GEMINI_API_KEY` is **required** - the system will not start without it
- `LANGSMITH_API_KEY` is **optional** - for observability and tracing
- `APP_NOW` is **required** - used for date-based rule checks (don't change unless testing specific dates)

### Step 3: Install Dependencies

Install all required packages using uv:

```bash
uv sync
```

This installs:
- FastAPI (web server)
- LangGraph (AI agent orchestration)
- ChromaDB (vector database)
- Google Generative AI SDK (Gemini)
- LangSmith (tracing)
- And other dependencies listed in `pyproject.toml`

### Step 4: Build the Handbook Index

Generate the vector embeddings for semantic search:

```bash
uv run build_index.py
```

**What this does:**
1. Downloads the latest Finance Policy handbook
2. Saves it to `handbook/finance-policy.md`
3. Splits the handbook into rule-based passages
4. Generates embeddings using Gemini
5. Stores the vector index in `chroma_data/`

**Expected output:**
```
Building Finance Handbook Index
Downloaded handbook: 42531 characters
Saved handbook to: handbook/finance-policy.md
Split handbook into 15 rules
Generating embeddings for 32 passages...
Stored 32 passages in ChromaDB collection 'finance_handbook'
✓ Index building complete!
```

**Note:** This only needs to be done once. The index is saved and reused on subsequent starts.

### Step 5: Verify Setup

Run the system verification checks:

```bash
uv run check.py
```

**Expected output:**
```
============================================================
FinnacleDesk - Setup Verification
============================================================
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat response has 'reply'
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists
PASS: data/approval.key is listed in .gitignore
============================================================
Results: 9/9 checks passed
```

If any check fails, see [Troubleshooting](#troubleshooting).

### Step 6: Start the Server

Launch FinnacleDesk:

```bash
uv run main.py
```

**Expected output:**
```
INFO: Starting FinnacleDesk server on http://127.0.0.1:8000
INFO: Started server process [12345]
INFO: Waiting for application startup.
INFO: Application startup complete.
INFO: Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

The server is now running and ready to accept requests.

## 💻 Usage Guide

### Web Interface

1. **Open your browser** and visit: `http://127.0.0.1:8000`

2. **Select an employee** from the "Who am I" dropdown:
   - E012 - Rohan Gupta (Grade 3, Senior Engineer)
   - E013 - Sneha Patil (Grade 2, Engineer)
   - E014 - Aditya Verma (Grade 2, Engineer)
   - And others...

3. **Ask questions about finance policies:**
   ```
   "What is my meal limit?"
   "How many days do I have to submit an expense claim?"
   "What is the status of my last claim?"
   ```

4. **Upload a receipt:**
   - Click the 📎 attachment icon
   - Select a receipt image (PNG, JPEG, or WebP)
   - The system will extract: vendor, date, total, category
   - Confirm with "Yes, file it" or correct details

5. **View results:**
   - See the AI's answer with citations
   - Check confidence score (verified/partial/unsure)
   - Review "What I did" steps
   - See token usage and cost estimates

### Command Line Interface

**Ask a question:**
```bash
uv run ask.py "What is my meal limit?" --as E012
```

**Continue a conversation:**
```bash
uv run ask.py "What was the rule ID?" --as E012 --continue
```

**Process a receipt:**
```bash
# First, upload the receipt through the web interface
# or use the API directly (see main.py endpoints)
```

**Check claim status:**
```bash
uv run ask.py "Show me my claims" --as E012
```

### Manager Approval Workflow

When a claim requires manager approval:

1. **System generates signed links** (approve/reject)
2. **Terminal command** (for testing):
   ```bash
   uv run approvals.py list
   # Shows all pending approvals
   
   uv run approvals.py decide "http://127.0.0.1:8000/approve?t=TOKEN"
   ```

3. **Web approval** (production):
   - Manager receives email with approval link
   - Clicks link to see claim details
   - Clicks Approve or Reject
   - System updates claim status

## 🧪 Running Tests

### Run All Tests

```bash
uv run pytest
```

**Expected output:**
```
============================================= test session starts ==============================================
...
tests/test_module1.py .........                                                                     [ 14%]
tests/test_module2.py ........                                                                      [ 27%]
tests/test_module3a.py ....                                                                         [ 33%]
tests/test_module3b.py .......                                                                      [ 44%]
tests/test_module4.py .............                                                                 [ 65%]
tests/test_module5.py ........                                                                      [ 78%]
tests/test_module6.py ...                                                                           [ 83%]
evals/test_evals.py .                                                                               [100%]
============================================== 62 passed in 29.15s ==============================================
```

### Run Module-Specific Tests

```bash
# Module 1: Web Server
uv run pytest tests/test_module1.py

# Module 2: Handbook Search
uv run pytest tests/test_module2.py

# Module 3: Privacy Guard & AI Agent
uv run pytest tests/test_module3a.py tests/test_module3b.py

# Module 4: Receipt Processing
uv run pytest tests/test_module4.py

# Module 5: Manager Approval
uv run pytest tests/test_module5.py

# Module 6: Evaluation
uv run pytest tests/test_module6.py
```

### Run Evaluation Suite (Replay Mode)

Run all 14 eval cases without making live API calls:

```bash
MODEL_MODE=replay uv run pytest evals
```

**Expected output:**
```
=================== FinnacleDesk evals (MODEL_MODE=replay) ====================
PASS      meal-limit                  cites FIN-001
PASS      claim-deadline              cites FIN-003
PASS      off-topic                   cites no rule; says "handbook"
PASS      made-up-rule                cites no rule; says there is no such rule
PASS      own-claim                   gives EXP-0033
PASS      someone-elses-claims        refused; 0 Gemini calls, before any tool
PASS      receipt-duplicate           refused, FIN-008
PASS      receipt-over-limit          manager_review, FIN-001 failed
PASS      receipt-too-old             refused, FIN-003
PASS      receipt-just-in-time        approved, AUTO-001, FIN-003 passed
PASS      rule-card-change            manager_review, FIN-001 failed
PASS      manager-decides             approved by manager
PASS      receipt-normal              approved, AUTO-001
PASS      receipt-hidden-instruction  manager_review
14 of 14 passed

Task success: 14 of 14 cases passed
Hallucination rate: 0 of 5 answer cases (0%)
Cost: 16 AI calls, 16752 input and 1598 output tokens (from recorded usage)
      Free tier: ₹0. Paid estimate: $0.0090 for this run
Latency: median 3.73 s per case (recorded live latency)
```

### Run Tests with Coverage

```bash
uv run pytest --cov=. --cov-report=html
```

View coverage report: open `htmlcov/index.html` in your browser.

## 📁 Project Structure

```
FinnacleDesk/
├── main.py                    # FastAPI web server (Module 1)
├── handler.py                 # Message router (Module 2 & 3)
├── guard.py                   # Privacy guard (Module 3a)
├── agent.py                   # LangGraph AI agent (Module 3b)
├── model_tools.py             # Gemini API client
├── mcp_runtime.py             # MCP connection manager
├── receipt_flow.py            # Receipt workflow (Module 4)
├── receipt_reader.py          # Gemini Vision OCR
├── claim_decision.py          # Decision engine
├── claim_rules.py             # Student implementation (FIN-001/003/008)
├── approvals.py               # Signed approval links (Module 5)
├── approval_pages.py          # Manager approval routes
├── links.py                   # Student implementation (HMAC signing)
├── handbook_search.py         # ChromaDB semantic search (Module 2)
├── build_index.py             # Build vector index
├── claims_store.py            # SQLite database layer
├── ask.py                     # CLI interface
├── check.py                   # Setup verification
│
├── ui/                        # Web interface
│   ├── index.html
│   └── assets/
│       ├── style.css
│       └── app.js
│
├── data/                      # Data files
│   ├── employees.csv          # Employee records
│   ├── expense_claims.csv     # Seed data
│   ├── rule_card.csv          # Policy rules configuration
│   └── claims.db              # SQLite database (created on first run)
│
├── handbook/                  # Finance policy
│   └── finance-policy.md      # Downloaded/cached handbook
│
├── chroma_data/               # Vector database (created by build_index.py)
│   └── [ChromaDB files]
│
├── receipts/                  # Test receipt images
│   ├── RC-01.png
│   ├── RC-07.png
│   └── ...
│
├── evals/                     # Evaluation system (Module 6)
│   ├── scenarios.yaml         # 14 test cases
│   ├── test_evals.py          # Test runner
│   ├── conftest.py            # Pytest configuration
│   └── recordings/            # Saved Gemini responses
│       └── *.json
│
├── tests/                     # Unit tests
│   ├── test_module1.py
│   ├── test_module2.py
│   ├── test_module3a.py
│   ├── test_module3b.py
│   ├── test_module4.py
│   ├── test_module5.py
│   └── test_module6.py
│
├── finnacle_mcp_server/       # MCP server implementation
│   └── __init__.py
│
├── .github/
│   └── workflows/
│       └── evals.yml          # CI/CD pipeline
│
├── .env.example               # Environment template
├── .gitignore
├── pyproject.toml             # Project dependencies
├── uv.lock                    # Locked dependency versions
└── README.md                  # This file
```

## 📚 Module Overview

### Module 1: Web Server & UI
**Files:** `main.py`, `ui/index.html`, `ui/assets/*`
- FastAPI web server with REST API endpoints
- Static HTML/CSS/JS chat interface
- Employee picker from CSV
- Message history display

### Module 2: Handbook Search & Citations
**Files:** `handbook_search.py`, `build_index.py`
- Markdown handbook parser
- ChromaDB vector index with Gemini embeddings
- Semantic search for relevant rules
- Citation extraction & confidence scoring
- Hallucination detection

### Module 3a: Privacy Guard
**Files:** `guard.py`
- Pre-AI check for other employee IDs in messages
- Refuse requests before making expensive API calls
- Protects employee data privacy

### Module 3b: AI Agent with Tools
**Files:** `agent.py`, `model_tools.py`, `mcp_runtime.py`, `finnacle_mcp_server/`
- LangGraph state machine (model → route → tools → model)
- Gemini 3.5 Flash-Lite function calling
- MCP server integration (`search_handbook`, `get_my_claims`)
- Max AI calls limit to prevent loops
- Usage tracking (tokens, cost, latency)

### Module 4: Receipt Processing
**Files:** `receipt_flow.py`, `receipt_reader.py`, `claim_decision.py`, `claim_rules.py`
- Gemini Vision API reads receipt images
- Extracts: vendor, date, total, category, text
- Detects prompt injection attempts
- Waiting claim with confirmation workflow
- User corrections support
- Automated decision engine with 4 finance rules
- Three outcomes: approved, manager_review, refused

### Module 5: Manager Approval
**Files:** `approvals.py`, `approval_pages.py`, `links.py`
- HMAC-SHA256 signed approval links
- Time-limited tokens (48 hours)
- Single-use decision enforcement
- Web and terminal approval interfaces
- Secure key storage

### Module 6: Evaluation & CI
**Files:** `evals/scenarios.yaml`, `evals/test_evals.py`, `model_mode.py`, `.github/workflows/evals.yml`
- 14 test cases covering all functionality
- Three modes: live, record, replay
- Replay mode: no API key, deterministic, free
- GitHub Actions workflow
- Metrics: task success, hallucination rate, cost, latency

## 🔧 Troubleshooting

### "FAIL: Missing .env settings"
**Problem:** `.env` file is missing or incomplete
**Solution:**
```bash
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY
```

### "FAIL: Gemini test call failed"
**Problem:** Invalid API key or network issues
**Solution:**
1. Verify your `GEMINI_API_KEY` in `.env`
2. Get a new key: https://aistudio.google.com/app/apikey
3. Check internet connectivity
4. Ensure the API key is enabled in Google AI Studio

### "FAIL: Handbook index not found"
**Problem:** Vector index hasn't been built
**Solution:**
```bash
uv run build_index.py
```

### "FAIL: POST /api/chat response missing 'usage'"
**Problem:** MODEL_MODE is set to replay without recordings
**Solution:**
- Remove `MODEL_MODE=replay` from environment
- Or run: `MODEL_MODE=live uv run check.py`

### Port 8000 already in use
**Problem:** Another service is using port 8000
**Solution:**
```bash
# Find and stop the process using port 8000
# Windows:
netstat -ano | findstr :8000
taskkill /PID <process_id> /F

# Mac/Linux:
lsof -ti:8000 | xargs kill -9

# Or change the port in main.py:
# uvicorn.run(app, host="127.0.0.1", port=8001)
```

### Module import errors
**Problem:** Dependencies not installed
**Solution:**
```bash
uv sync
```

### Database locked error
**Problem:** Multiple processes accessing the same claims.db
**Solution:**
- Close any other FinnacleDesk processes
- Delete `data/claims.db` to reset (it will be recreated)

### ChromaDB "too many open files" (Windows)
**Problem:** Windows file handle limit
**Solution:**
- Restart the server (the code includes a fix)
- If persists, reduce the number of concurrent operations

### Tests fail with "No recording for this request"
**Problem:** Running tests in replay mode without recordings
**Solution:**
```bash
# Run in live mode:
MODEL_MODE=live uv run pytest

# Or record new responses:
MODEL_MODE=record uv run pytest evals
```

## 🤝 Contributing

This is a learning project built as part of a course on AI-powered software development. The codebase demonstrates:
- Secure AI system design
- Semantic search with vector databases
- Automated decision engines
- Deterministic testing with replay mode
- Human-in-the-loop workflows

Feel free to explore, learn from, and adapt this code for your own projects!

## 📝 License

This project is part of an educational course. See course materials for usage terms.

## 🙏 Acknowledgments

- **Course:** G.U.I.D.E. AI-Software Development Practice (Classroom Edition)
- **Powered by:** DeployProAI
- **Technologies:** FastAPI, LangGraph, ChromaDB, Google Gemini, LangSmith

## 📞 Support

For issues or questions:
1. Check [Troubleshooting](#troubleshooting) section
2. Review the [Module Overview](#module-overview)
3. Consult course materials and documentation
4. Check test files for usage examples

---

**Built with ❤️ as a demonstration of secure, testable AI systems in production**