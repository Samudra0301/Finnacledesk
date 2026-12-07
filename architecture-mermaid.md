# FinnacleDesk System Architecture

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
