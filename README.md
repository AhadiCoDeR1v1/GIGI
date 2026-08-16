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
                      [ User Input (CLI / Desktop Shell) ]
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
 │ LAYER 4: NATIVE LINUX OPERATING SYSTEM TOOLKIT                            │
 │ - Telemetry Inspector (`psutil.virtual_memory`, `cpu_percent`, `proc_iter`)│
 │ - Detached Application Spawner (`subprocess.Popen`)                       │
 └─────────────────────────────────────┬─────────────────────────────────────┘
                                       │ (OS Observation)
                                       ▼
 ┌───────────────────────────────────────────────────────────────────────────┐
 │ LAYER 1: AMBIENT VOICE ECONOMY SYNTHESIS                                  │
 │ - 1 to 2 natural sentence operational summaries without cognitive burden  │
 └───────────────────────────────────────────────────────────────────────────┘
```

---

## 🌟 Key Features

* 🛡️ **Zero-Latency Security Tripwires:** Pre-execution regex inspection intercepts root escalation (`sudo`) and destructive commands before LLM inference, preventing unnecessary token costs and system corruption.
* 📊 **POSIX Telemetry Integration:** Real-time hardware inspection querying RAM utilization, CPU load averages, and top memory-consuming processes directly via `psutil`.
* 🚀 **Universal LLM Compatibility:** Powered by `LiteLLM`, allowing seamless switching between cloud frontier models (Google Gemini, Anthropic Claude, OpenAI) and 100% offline local models (`ollama/qwen2.5-coder:7b`).
* 🎙️ **Ambient Voice Economy:** Generates concise 1–2 sentence operational feedback designed for audio-first developer assistants.
* 🧪 **Automated Testing Suite:** Includes 9 unit and mock end-to-end integration tests verifying tool execution, guardrails, and ReAct loops.

---

## 📂 Project Structure

```text
GIGI/
├── .env.example               # Environment variables configuration template
├── .gitignore                 # Excludes environments, bytecode, and secrets
├── BUILD_LOG.md               # FL-07 Capstone build log & iteration history
├── PROJECT_STATUS.md          # Detailed spec audit & roadmap tracking
├── README.md                  # Comprehensive project documentation
├── requirements.txt           # Minimal pinned production dependencies
│
├── gigi/
│   ├── __init__.py
│   ├── config.py              # Central configuration & LiteLLM settings
│   ├── main.py                # Rich interactive CLI REPL & single-shot runner
│   ├── prompts.py             # Master system instruction contract
│   │
│   ├── core/
│   │   ├── __init__.py
│   │   ├── agent.py           # Core ReAct agent orchestration loop
│   │   └── guardrails.py      # Layer 3 deterministic regex tripwires
│   │
│   └── tools/
│       ├── __init__.py
│       ├── base.py            # BaseTool class with Pydantic JSON schema generator
│       ├── registry.py        # Dynamic tool registration and safe execution dispatcher
│       ├── telemetry.py       # Live Linux psutil OS telemetry connector
│       └── app_launcher.py    # Native process spawner via subprocess
│
└── tests/
    ├── __init__.py
    ├── test_gigi.py           # Unit tests for guardrails, tools, and schema exports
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
pip install -r requirements.txt pytest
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

### Interactive REPL Mode
Launch the interactive terminal companion:
```bash
source .venv/bin/activate
python -m gigi.main
```

### Single Command Runner
Run one-off operational commands directly from your terminal:
```bash
# Telemetry Query
python -m gigi.main --prompt "GIGI, what is consuming my memory right now?"

# CPU Load Inspection
python -m gigi.main --prompt "GIGI, check my CPU load."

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
pytest
```
*Executes all 9 unit tests and end-to-end mock loops.*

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
