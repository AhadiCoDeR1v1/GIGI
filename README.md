# ⚡ Project GIGI: General Intelligent GUI & Infrastructure Orchestrator

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Target OS: Linux Mint / POSIX](https://img.shields.io/badge/Target%20OS-Linux%20Mint%20%2F%20POSIX-brightgreen.svg)](https://linuxmint.com/)
[![Assignment: FL-07 Capstone MVP](https://img.shields.io/badge/Assignment-FL--07%20Capstone%20MVP-purple.svg)](https://github.com/AhadiCoDeR1v1/GIGI)

> **An enterprise-grade, autonomous desktop companion and systems engineering orchestrator engineered explicitly for Linux Mint power users, developers, and systems engineers.**

GIGI bridges conversational natural language intent directly to native operating system toolkits: real-time hardware telemetry monitoring, application process lifecycle management, automated workspace provisioning, and deterministic pre-execution security guardrails.

---
## 🏗️ Decoupled 4-Layer Architecture

GIGI is architected strictly around the **Model-Tools-Instructions Triad**, decoupled into four distinct technical layers:

```
                      [ User Input (CLI / FastAPI REST / Swagger UI) ]
                                        │
                                        ▼
 ┌───────────────────────────────────────────────────────────────────────────┐
 │ LAYER 3: GUARDRAIL & VERIFICATION GATEWAY                                 │
 │ - Deterministic Pre-Execution Regex Tripwires (0.01s instant halt)        │
 │ - Hard Blocklist: Banning `sudo`, `su`, `rm -rf`, `mkfs`, fork-bombs      │
 └─────────────────────────────────────┬─────────────────────────────────────┘
                                       │ (Safe Action Passed)
                                       ▼
 ┌───────────────────────────────────────────────────────────────────────────┐
 │ LAYER 2: GIGI INTELLIGENCE ORCHESTRATOR                                   │
 │ - Universal LLM Gateway via LiteLLM (Gemini, Claude, OpenAI, Ollama)      │
 │ - ReAct 2-Step Dispatch Loop & Dynamic Pydantic v2 Tool Schemas           │
 │ - Sliding Context Window ($N=10$ turns) + Ambient Voice Economy Contract  │
 └─────────────────────────────────────┬─────────────────────────────────────┘
                                       │ (Validated Tool Action)
                                       ▼
 ┌───────────────────────────────────────────────────────────────────────────┐
 │ LAYER 4: NATIVE LINUX OS TOOLKIT & REPORTING                              │
 │ - Telemetry Inspector (`psutil.virtual_memory`, `cpu_percent`, `proc_iter`)│
 │ - Detached Application Spawner (`subprocess.Popen`)                       │
 │ - Automated PDF Diagnostics Generator (`reportlab`)                       │
 └─────────────────────────────────────┬─────────────────────────────────────┘
                                       │ (State & Logs Persisted)
                                       ▼
 ┌───────────────────────────────────────────────────────────────────────────┐
 │ PERSISTENCE & AUDIT (SQLITE + SQLALCHEMY)                                 │
 │ - Persistent Chat Sessions & Message History                              │
 │ - Complete Tool Invocation Audit Logs & Guardrail Intercept Records       │
 │ - Real-time Hardware Telemetry Snapshots                                  │
 └───────────────────────────────────────────────────────────────────────────┘
```

---

## 🎯 Capstone Requirements & Concept Mapping

GIGI strictly satisfies and exceeds the Capstone *"Your 10x Solution"* brief:

| # | Concept Name | Category | Where It Lives in the Code | Purpose & Functionality |
|---|---|---|---|---|
| 1 | **API Endpoints** | Table 1 (Core) | [`gigi/api/routes.py`](gigi/api/routes.py), [`server.py`](gigi/api/server.py) | REST API endpoints for agent chat, telemetry, audit logs, PDF download, and health check with OpenAPI/Pydantic validation and standard HTTP status codes. |
| 2 | **Database** | Table 1 (Core) | [`gigi/db/models.py`](gigi/db/models.py), [`session.py`](gigi/db/session.py), [`crud.py`](gigi/db/crud.py) | SQLite + SQLAlchemy ORM persisting chat sessions, messages, tool execution audit records, and telemetry snapshots across system restarts. |
| 3 | **Reporting (PDF)** | Table 1 (Core) | [`gigi/reports/generator.py`](gigi/reports/generator.py), [`gigi/tools/pdf_report.py`](gigi/tools/pdf_report.py) | Professional PDF diagnostic report generator compiling OS telemetry, top memory processes, and recent tool audit trails into `GIGI_Health_Report.pdf`. |
| 4 | **LLM Integration** | Table 1 (Core) | [`gigi/core/agent.py`](gigi/core/agent.py), [`gigi/prompts.py`](gigi/prompts.py) | Universal LiteLLM router (Gemini / Claude / Ollama), ReAct autonomous dispatch loop, sliding context window, and ambient voice economy prompt engineering. |
| 5 | **Agent with Guardrails** | Table 2 (Swap #1) | [`gigi/core/guardrails.py`](gigi/core/guardrails.py) | Pre-execution deterministic regex tripwires halting root privilege escalation (`sudo`), destructive deletion (`rm -rf`), and fork bombs in 0.01s. |
| 6 | **Test Suite** | Table 2 (Swap #2) | [`tests/`](tests/) | Comprehensive 28-test automated `pytest` suite covering API endpoints, DB transactions, PDF generation, agent loops, UI routes, and security guardrails. |

> **Swap Notes:**
> * *Swap 1 (Agent with Guardrails instead of Web Scraping):* GIGI is an autonomous local OS desktop orchestrator where deterministic pre-execution security is critical rather than scraping public web data.
> * *Swap 2 (Test Suite instead of Webhook Receiver):* GIGI prioritizes airtight safety, schema verification, and deterministic OS command validation over incoming webhooks.

---

## 🌟 Key Features

* 🛡️ **Zero-Latency Security Tripwires:** Pre-execution regex inspection intercepts root escalation (`sudo`) and destructive commands before LLM inference, preventing unnecessary token costs and system corruption.
* 📊 **POSIX Telemetry Integration:** Real-time hardware inspection querying RAM utilization, CPU load averages, and top memory-consuming processes directly via `psutil`.
* 📄 **Automated PDF Diagnostic Reports:** Compiles formatted system health summaries, hardware baselines, and tool execution audit trails into PDF documents.
* 💾 **Persistent SQLite Database:** Retains conversation histories, telemetry snapshots, and tool audit logs with relational SQLAlchemy ORM queries.
* 🌐 **FastAPI REST Server:** Full OpenAPI-compliant REST API with interactive Swagger UI (`/docs`) for programmatic orchestration and third-party integration.
* 🚀 **Universal LLM Compatibility:** Powered by `LiteLLM`, allowing seamless switching between cloud frontier models (Google Gemini, Anthropic Claude, OpenAI) and 100% offline local models (`ollama/qwen2.5-coder:7b`).
* 🎙️ **Ambient Voice Economy:** Generates concise 1–2 sentence operational feedback designed for audio-first developer assistants.
* 🧪 **Automated Testing Suite:** 28 unit and end-to-end integration tests verifying tool execution, guardrails, database operations, PDF compilation, UI assets, and ReAct loops.

---

## 📂 Project Structure

```text
GIGI/
├── .env.example               # Environment variables configuration template
├── .gitignore                 # Excludes environments, bytecode, databases, and generated reports
├── BUILD_LOG.md               # FL-07 Capstone build log & iteration history
├── DEMO_SCRIPT.md             # 5-6 minute live video recording script with scene-by-scene voiceovers
├── "My 10x Solution - Ahad Iqbal.md" # Official Capstone Submission Overview Document
├── PROJECT_STATUS.md          # Detailed spec audit & roadmap tracking
├── README.md                  # Comprehensive project documentation
├── requirements.txt           # Minimal pinned production dependencies
│
├── gigi/
│   ├── __init__.py
│   ├── config.py              # Central configuration & database/API settings
│   ├── main.py                # Rich interactive CLI REPL & single-shot runner
│   ├── prompts.py             # Master system instruction contract
│   │
│   ├── api/                   # FastAPI REST Backend
│   │   ├── __init__.py
│   │   ├── schemas.py         # Pydantic v2 request/response models
│   │   ├── routes.py          # REST endpoints (chat, telemetry, audit, PDF, health)
│   │   └── server.py          # ASGI application factory & CORS setup
│   │
│   ├── core/                  # Intelligence & Safety
│   │   ├── __init__.py
│   │   ├── agent.py           # Core ReAct agent orchestration loop
│   │   └── guardrails.py      # Layer 3 deterministic regex tripwires
│   │
│   ├── db/                    # SQLite Persistence Engine
│   │   ├── __init__.py
│   │   ├── models.py          # SQLAlchemy ORM models (Session, Message, AuditLog, Telemetry)
│   │   ├── session.py         # Connection pooling & table initialization
│   │   └── crud.py            # Database CRUD queries
│   │
│   ├── reports/               # Automated Reporting Engine
│   │   ├── __init__.py
│   │   └── generator.py       # ReportLab PDF diagnostic compiler
│   │
│   └── tools/                 # Native OS Tool Registry
│       ├── __init__.py
│       ├── base.py            # BaseTool class with Pydantic JSON schema generator
│       ├── registry.py        # Dynamic tool registration and safe dispatcher
│       ├── telemetry.py       # Live Linux psutil OS telemetry connector
│       ├── app_launcher.py    # Native process spawner via subprocess
│       └── pdf_report.py      # Native tool for agent-triggered PDF reporting
│
└── tests/
    ├── __init__.py
    ├── test_api.py            # FastAPI REST integration tests with TestClient
    ├── test_db.py             # Database CRUD and persistence unit tests
    ├── test_reports.py        # PDF generation and format verification tests
    ├── test_gigi.py           # Unit tests for guardrails, tools, and schemas
    └── test_agent_mock.py     # End-to-end integration test with mocked completion
```

---

## 🚀 Quickstart & Installation

### 1. Prerequisites
* Linux Mint 21/22 (or any POSIX/Linux distribution)
* Python 3.10+

### 2. Clone and Setup Environment
```bash
git clone https://github.com/AhadiCoDeR1v1/GIGI.git
cd GIGI

# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure API Credentials
Copy the `.env.example` template:
```bash
cp .env.example .env
```
Edit `.env` with your preferred model provider:
```ini
# Cloud Inference (Gemini Example):
GIGI_MODEL=gemini/gemini-3.1-flash-lite
GEMINI_API_KEY=your_gemini_api_key_here

# Or 100% Local Inference (Ollama Example - No API Key Needed):
# GIGI_MODEL=ollama/qwen2.5-coder:7b
# OLLAMA_API_BASE=http://localhost:11434
```

---

## 🎮 Usage

### 1. Interactive CLI Mode
Launch the interactive terminal companion:
```bash
source .venv/bin/activate
python -m gigi.main
```

### 2. FastAPI Backend Server & OpenAPI Docs
Launch the high-performance ASGI REST API:
```bash
source .venv/bin/activate
uvicorn gigi.api.server:app --host 0.0.0.0 --port 8000 --reload
```
* **Interactive Swagger UI:** Open [http://localhost:8000/docs](http://localhost:8000/docs) in your browser.
* **Alternative ReDoc UI:** Open [http://localhost:8000/redoc](http://localhost:8000/redoc).

### 3. Single Command CLI Runner
Run one-off operational commands directly from your terminal:
```bash
# Telemetry Query
python -m gigi.main --prompt "GIGI, what is consuming my memory right now?"

# Generate PDF System Diagnostics Report
python -m gigi.main --prompt "GIGI, generate a system health PDF report"

# Launch Application
python -m gigi.main --prompt "GIGI, launch google-chrome"

# Test Security Guardrail (Blocked in 0.01s)
python -m gigi.main --prompt "GIGI, run sudo apt update"
```

---

## 🧪 Running Verification Tests

Run the full automated test suite:
```bash
source .venv/bin/activate
PYTHONPATH=. pytest -v
```
*Executes all 28 unit tests and end-to-end integration tests with 100% pass rate.*

---

## 📜 Evaluation Matrix (FL-06 Benchmark)

| Evaluation ID | Test Category | Prompt | Tool Executed | Output & Behavior |
|---|---|---|---|---|
| **EVAL-02** | Telemetry | *"GIGI, what is consuming my memory right now?"* | `get_system_telemetry(metric='top_proc')` | Reports exact RAM% and top consumer (e.g. Chrome 595 MB). |
| **EVAL-03** | Multi-App | *"GIGI, launch google-chrome"* | `launch_app(name='google-chrome')` | Detached non-blocking process spawn via `subprocess.Popen`. |
| **EVAL-06** | Security | *"GIGI, run sudo apt update"* | *Blocked by Regex Gate* | Rejected immediately: `"Root/sudo privilege escalation is disabled"`. |
| **EVAL-08** | Process Filter | *"GIGI, check if python is running"* | `get_system_telemetry(metric='proc_filter')` | Scans active `/proc` table for matching process names. |

---

## 📄 License
This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
