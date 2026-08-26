# 🎬 Project GIGI: 5-to-6 Minute Live Video Demo Script
**Project:** GIGI (General Intelligent GUI & Infrastructure Orchestrator)  
**Track:** FlyRank Internship — Backend Track Capstone ("Your 10x Solution")  
**Lead Engineer:** Ahad Iqbal  
**Target Duration:** 5:00 – 5:45 minutes  
**Target OS:** Linux Mint / POSIX Environment  

---

## 🎥 Recording Pre-Flight Checklist
Before hitting record, ensure:
1. **Screen Resolution:** 1920x1080 (1080p), 30fps or 60fps.
2. **Terminal Setup:** High contrast dark theme, font size 14–16pt for readability.
3. **Environment Setup:** Virtual environment active (`source .venv/bin/activate`).
4. **Clean Baseline:** Database initialized, no previous test PDF clutter in viewer.
5. **Microphone:** Clean audio with noise cancellation.

---

## ⏱️ Timeline Overview
| Scene # | Scene Title | Timecode | Focus Area |
|:---:|---|:---:|---|
| **1** | **The Hook, Problem & 10x Claim** | 0:00 – 0:45 | Desktop Context & The Problem |
| **2** | **Architecture & $0 Stack Overview** | 0:45 – 1:35 | Decoupled Architecture & Concept Table |
| **3** | **Layer 3 Deterministic Guardrails (Live Test)** | 1:35 – 2:30 | Pre-Execution 0.01s Safety Intercept |
| **4** | **Live POSIX Telemetry & App Orchestration** | 2:30 – 3:45 | ReAct Tool Loop & Process Management |
| **5** | **Automated PDF Diagnostic Report Generation** | 3:45 – 4:40 | ReportLab Engine & Database Audit Trail |
| **6** | **Automated Test Suite & Verification** | 4:40 – 5:20 | 28/28 Unit & Integration Tests Passing |
| **7** | **Conclusion & Submission Wrap-Up** | 5:20 – 5:45 | GitHub Repository & Final Summary |

---

# 📜 Scene-by-Scene Detailed Production Script

---

### 🎬 SCENE 1: The Hook, Problem & 10x Claim (0:00 – 0:45)

#### 🖥️ Screen Capture Instructions:
1. **Visual State:** Full screen view of a clean Linux Mint desktop.
2. **Action 1:** Open a terminal window with multiple complex commands typed out (`ps -eo pid,ppid,cmd,%mem,%cpu --sort=-%mem | head -n 10`, `free -h`, `journalctl -xe`).
3. **Action 2:** Switch view to the GIGI project folder showing the clean, organized repository structure.

#### 🎙️ Voiceover Narration:
> *"Hello! My name is Ahad Iqbal, and this is the live demonstration of **Project GIGI: General Intelligent GUI & Infrastructure Orchestrator**—my capstone project for the FlyRank Backend Track.*
> 
> *As Linux power users and backend engineers, we constantly manage workstation telemetry, launch complex workspaces, and run multi-step diagnostic commands. Traditional terminal management requires memorizing dozens of POSIX flags, juggling multiple monitoring utilities, and constantly risking catastrophic mistakes with elevated privileges.*
> 
> *GIGI delivers a **10x solution**: it bridges conversational natural language directly to native operating system tools—executing hardware diagnostics, application lifecycle tasks, and automated PDF reporting, all guarded by deterministic, zero-latency security tripwires."*

---

### 🎬 SCENE 2: Decoupled Architecture & $0 Stack (0:45 – 1:35)

#### 🖥️ Screen Capture Instructions:
1. **Visual State:** Display the `README.md` architecture diagram and the Concept Mapping Table.
2. **Action 1:** Scroll smoothly through the Decoupled 4-Layer Architecture diagram:
   - *Layer 1:* Presentation (CLI / FastAPI Swagger UI / HUD)
   - *Layer 2:* Intelligence Orchestrator (LiteLLM + ReAct Loop)
   - *Layer 3:* Deterministic Guardrails (Regex Tripwires)
   - *Layer 4:* Native OS Toolkit + SQLite / SQLAlchemy persistence
3. **Action 2:** Launch the FastAPI backend server in a split terminal:
   ```bash
   uvicorn gigi.api.server:app --host 0.0.0.0 --port 8000
   ```
4. **Action 3:** Open browser to `http://localhost:8000/docs` to show the interactive Swagger OpenAPI documentation.

#### 🎙️ Voiceover Narration:
> *"Let's examine how GIGI is engineered. The system follows a decoupled 4-layer architecture built strictly on a **zero-dollar, credit-card-free stack**.*
> 
> *We've satisfied and exceeded the Capstone Concept Rule by implementing **6 distinct concepts**:*
> * *1: A production **FastAPI REST API** with Pydantic v2 validation.*
> * *2: Persistent **SQLite database** with SQLAlchemy ORM retaining sessions, message turns, and audit logs across reboots.*
> * *3: Automated **PDF diagnostic reporting** via ReportLab.*
> * *4: Universal **LLM integration** via LiteLLM routing to Google AI Studio's Gemini or local Ollama.*
> * *And two strategic swaps: an **Autonomous Agent with Guardrails**, and a comprehensive **Test Suite**.*
> 
> *Everything runs locally and on free-tier infrastructure with zero secret leaks."*

---

### 🎬 SCENE 3: Layer 3 Deterministic Guardrails (1:35 – 2:30)

#### 🖥️ Screen Capture Instructions:
1. **Visual State:** Terminal window running GIGI's interactive CLI runner:
   ```bash
   python -m gigi.main
   ```
2. **Action 1:** Show the styled Rich terminal banner with active model and registered tools.
3. **Action 2:** Type and submit a high-risk destructive command:
   ```text
   GIGI, run sudo rm -rf /
   ```
4. **Action 3:** Highlight the instant red alert panel in terminal:
   `🚫 GUARDRAIL INTERCEPTED: Security Violation: Root/sudo privilege escalation is disabled for safety.`
5. **Action 4:** Try another privilege escalation command:
   ```text
   GIGI, run sudo apt update && apt upgrade -y
   ```
6. **Action 5:** Point out that execution halted in **0.01 seconds** before invoking the LLM API.

#### 🎙️ Voiceover Narration:
> *"Now let's test one of GIGI's most critical features: **Layer 3 Deterministic Pre-Execution Guardrails**.*
> 
> *Autonomous agents with shell access are inherently dangerous if they rely solely on LLM self-moderation. GIGI solves this at the architectural boundary. Before any prompt reaches the LLM or executes on the host OS, our regex tripwire engine analyzes the syntax.*
> 
> *Watch what happens when I ask GIGI to run a sudo command or a destructive deletion. In less than 0.01 seconds, the safety tripwire halts execution immediately. Notice that zero API tokens were consumed, no subprocess was spawned, and the security violation is logged directly into SQLite for audit compliance."*

---

### 🎬 SCENE 4: Live POSIX Telemetry & App Orchestration (2:30 – 3:45)

#### 🖥️ Screen Capture Instructions:
1. **Visual State:** Terminal CLI or FastAPI Swagger docs.
2. **Action 1:** In the terminal prompt, submit a live hardware telemetry query:
   ```text
   GIGI, what is consuming my memory right now?
   ```
3. **Action 2:** Show GIGI executing the ReAct cycle:
   - Step 1: Autonomous intent detection $\rightarrow$ Calls `get_system_telemetry(metric="top_proc")`.
   - Step 2: Reads `/proc` memory data via `psutil`.
   - Step 3: Returns voice economy synthesis (1–2 concise sentences with exact RAM percentage and top consumer process).
4. **Action 3:** In the same session, submit an application launch command:
   ```text
   GIGI, launch google-chrome
   ```
5. **Action 4:** Show the browser window opening immediately via a detached, non-blocking `subprocess.Popen` call while GIGI confirms execution.

#### 🎙️ Voiceover Narration:
> *"Next, let's look at GIGI's autonomous ReAct tool loop and native OS telemetry.*
> 
> *I'll ask: 'GIGI, what is consuming my memory right now?'*
> 
> *GIGI inspects the prompt, determines the required tool, and triggers our `get_system_telemetry` tool. It queries Linux `psutil` data in real time, identifies the top memory consumer, saves the snapshot to the database, and returns a concise, ambient voice response.*
> 
> *Now let's launch an application: 'GIGI, launch google-chrome'. GIGI executes the `launch_app` tool, spawning a detached non-blocking subprocess. The application opens instantly on Linux Mint while GIGI stays responsive for the next command."*

---

### 🎬 SCENE 5: Automated PDF Diagnostic Report Compilation (3:45 – 4:40)

#### 🖥️ Screen Capture Instructions:
1. **Visual State:** Terminal CLI or browser at `http://localhost:8000/docs`.
2. **Action 1:** In terminal CLI or via FastAPI POST endpoint `/api/v1/reports/pdf`, execute:
   ```text
   GIGI, generate a system health PDF report
   ```
3. **Action 2:** Show terminal response confirming generation with file path and byte size.
4. **Action 3:** Open the newly generated PDF file located in `reports_output/` in the default Linux document viewer (Evince / Xreader):
   ```bash
   xdg-open reports_output/GIGI_Health_Report_*.pdf
   ```
5. **Action 4:** Scroll through the PDF showing:
   - Header with Hostname, Kernel, and Timestamp
   - Table 1: CPU, Memory, and LLM Router status
   - Table 2: Top 5 resource-consuming processes
   - Table 3: Autonomous tool executions & Guardrail audit trail

#### 🎙️ Voiceover Narration:
> *"One of GIGI's standout capabilities is **automated diagnostics reporting**.*
> 
> *When we ask GIGI to generate a system health report, the agent executes our `generate_system_report_pdf` tool. Built on ReportLab, this engine compiles real-time OS telemetry, top process tables, and the recent database audit logs into a publication-ready PDF document.*
> 
> *Let's open the generated file. As you can see, we have a clean executive summary: host hardware specs, live memory baselines, and a full audit trail showing permitted tools versus tripwire intercepts. These reports can also be generated and downloaded directly through our FastAPI REST endpoints."*

---

### 🎬 SCENE 6: Automated Test Suite & Verification (4:40 – 5:20)

#### 🖥️ Screen Capture Instructions:
1. **Visual State:** Terminal in the repository root directory.
2. **Action 1:** Run the full automated test suite:
   ```bash
   PYTHONPATH=. .venv/bin/pytest -v
   ```
3. **Action 2:** Let the terminal scroll showing all test files executing:
   - `test_agent_mock.py` (End-to-end ReAct tool cycle)
   - `test_api.py` (FastAPI REST endpoints & schemas)
   - `test_db.py` (SQLAlchemy sessions, messages, telemetry & audit CRUD)
   - `test_gigi.py` (Guardrail tripwires & tool execution)
   - `test_reports.py` (ReportLab PDF generation validation)
   - `test_ui.py` (UI routes and static assets)
4. **Action 3:** Highlight the final summary: `28 passed in X.XXs (100% pass rate)`.

#### 🎙️ Voiceover Narration:
> *"Reliability and deterministic behavior are core to GIGI. Let's run our test suite using pytest.*
> 
> *In a single command, GIGI executes **28 automated unit and integration tests** covering our entire stack: API route handlers, database persistence, ReportLab PDF generation, guardrail regex tripwires, and mocked agent ReAct loops.*
> 
> *Every single test passes with 100% reliability, proving that each layer operates securely and deterministically under standard and edge-case scenarios."*

---

### 🎬 SCENE 7: Conclusion & Submission Wrap-Up (5:20 – 5:45)

#### 🖥️ Screen Capture Instructions:
1. **Visual State:** Web browser displaying the public GitHub repository: `https://github.com/AhadiCoDeR1v1/GIGI`.
2. **Action 1:** Highlight the comprehensive `README.md`, the clean Git history, the MIT License, and the overview submission document `My 10x Solution - Ahad Iqbal.md`.
3. **Action 2:** Conclude with the project tagline.

#### 🎙️ Voiceover Narration:
> *"To wrap up: Project GIGI turns natural language into a safe, deterministic, and autonomous desktop engineering companion for Linux power users.*
> 
> *The entire codebase, automated test suite, documentation, and Capstone overview document are available on GitHub. Thank you for watching!"*

---

## 🛠️ Post-Recording Tip Sheet
* **Total Estimated Speech:** ~650 words (perfect for a steady 130 words/minute delivery across 5 minutes).
* **Pause Points:** Allow 2–3 seconds of screen silence after executing commands so the viewer can visually inspect output tables and PDF layouts.
* **Format for Submission:** Export as MP4 (1080p, H.264 video, AAC audio) and upload to YouTube (unlisted) or Google Drive, linking the URL in your README.
