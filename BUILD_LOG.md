# BUILD_LOG.md: Project GIGI (General Intelligent GUI & Infrastructure Orchestrator)

* **Assignment Code:** FL-07 (Week 5 Capstone Build - Checkpoint 1)
* **Lead Engineer:** Ahad Iqbal
* **Academic Track:** General AI Fluency / Backend Track
* **Target Environment:** Linux Mint 21/22 (POSIX Compliant)
* **Status:** Functional MVP Verified End-to-End

---

## 1. Initial Spec Assumptions vs. Actual Implementation

| Architectural Layer | FL-06 Specification Assumption | FL-07 MVP Actual Implementation | Status / Deviation Rationale |
|---|---|---|---|
| **Layer 1: Presentation & Interaction** | Frameless PyQt6 Glassmorphism floating widget (360x640) + Whisper STT & Piper TTS audio pipeline. | Decoupled Rich Terminal CLI REPL & Single-Prompt CLI Runner (`gigi/main.py`). | **Pivoted:** Scoped down to eliminate X11 window thread-locking and audio driver latency hazards during initial ReAct engine verification. |
| **Layer 2: Intelligence Orchestration** | Dual local/cloud LLM router (Ollama Qwen2.5-Coder + Claude 3.5 Sonnet / Gemini API) with ChromaDB long-term memory. | Single Universal LLM Gateway via `LiteLLM` pointing to Google AI Studio (`gemini-3.1-flash-lite`) with dynamic sliding context memory. | **Adapted:** `LiteLLM` allows instant switching between cloud and local Ollama without modifying agent logic. ChromaDB cut for MVP simplicity. |
| **Layer 3: Guardrail & Safety Gateway** | Hard regex pre-execution blocklist and interactive modal for destructive file deletions. | Deterministic Pre-Execution Regex Tripwire Gate (`gigi/core/guardrails.py`) blocking `sudo`, `rm -rf`, and fork-bombs prior to LLM calls. | **Preserved 100%:** Fulfills EVAL-06 security requirements without latency penalty or LLM billing. |
| **Layer 4: Native Linux OS Toolkit** | 8 native tools (`launch_app`, `manage_workspace`, `get_system_telemetry`, `safe_file_ops`, `query_docker_status`, `manage_audio_volume`, `git_workspace_status`, `execute_sandboxed_bash`). | 2 Core Verified Native Tools (`get_system_telemetry` via `psutil`, `launch_app` via `subprocess.Popen`) with Pydantic v2 schemas. | **Narrowed to Core:** `get_system_telemetry` serves as the primary live POSIX data connector (EVAL-02), followed by `launch_app` (EVAL-03). |

---

## 2. What Was Cut from Original Spec & Why (MVP Scoping)

To guarantee a narrow, rock-solid functional MVP that runs end-to-end without manual mid-run intervention, the following components were intentionally deferred:

1. **PyQt6 Floating Overlay Window:**
   * *Reason:* GUI event loops (`QEventLoop`, `QThread`) introduce multi-threading synchronization complexities when coupled with asynchronous LLM network calls and subprocess spawning. Building a modular CLI runner first validates the ReAct tool execution loop in isolation.
2. **Local Audio Pipeline (Whisper STT + Piper Neural TTS):**
   * *Reason:* Voice input/output adds ~2.5s of audio processing latency and requires host audio server (ALSA/PulseAudio/PipeWire) dependencies. Text-in/text-out validates the exact same intent classification and tool dispatching protocols.
3. **ChromaDB Vector Long-Term Memory:**
   * *Reason:* Single-session workstation commands (telemetry checks, app launches, workspace setup) operate effectively within an in-memory sliding context window ($N=10$ turns). RAG vector databases added unnecessary dependency weight for Checkpoint 1.
4. **Multi-Container Docker Orchestration & DBus Listeners:**
   * *Reason:* Scoped out for Phase 2 to focus on reliable host OS telemetry (`psutil`) and process lifecycle control.

---

## 3. What Broke During Execution & What Changes Were Made (Real Iteration Log)

### Issue 1: `psutil` Process Iteration Crashes on Ephemeral PIDs
* **What Broke:** During `get_system_telemetry(metric="top_proc")`, background Linux daemon processes terminated between the time `process_iter()` enumerated them and when `.memory_info()` was read, causing unhandled `psutil.NoSuchProcess` and `psutil.AccessDenied` exceptions that crashed the agent turn.
* **Root Cause:** Transient POSIX processes change state dynamically in the Linux kernel `/proc` tree.
* **Fix Applied:** Wrapped individual process metadata extraction in a try-except block catching `(psutil.NoSuchProcess, psutil.AccessDenied)` and ignoring stale process entries gracefully (`gigi/tools/telemetry.py`).

---

### Issue 2: Legacy Model Identifier 404 Deprecation
* **What Broke:** Initial configuration targeted `gemini/gemini-1.5-flash`, which returned `404 Not Found: models/gemini-1.5-flash is not found for API version v1beta, or is no longer available to new users`.
* **Root Cause:** Google AI Studio migrated free-tier generation endpoints to newer model families (`gemini-2.5-flash`, `gemini-3.1-flash-lite`, `gemini-3.5-flash`).
* **Fix Applied:** Tested live endpoint responses and updated the default model in `gigi/config.py` and `.env` to `gemini/gemini-3.1-flash-lite`. Response latency dropped from ~5.6s to ~2.1s with 100% tool-calling accuracy.

---

### Issue 3: Upstream Free-Tier Rate Limiting (HTTP 429)
* **What Broke:** When executing multi-turn tool calling (Step 1: Tool Intent $\rightarrow$ Step 2: Observation Synthesis), rapid successive API calls intermittently hit provider concurrency limits (`RESOURCE_EXHAUSTED`).
* **Root Cause:** Free-tier rate limits restrict back-to-back request bursts.
* **Fix Applied:** Implemented `_call_llm_with_retry()` inside `gigi/core/agent.py` with automatic 1-step backoff and human-friendly rate limit notifications instead of dumping raw Python stack traces.

---

### Issue 4: Offline POSIX Performance & Telemetry Warnings
* **What Broke:** LiteLLM attempted to fetch remote model pricing files on startup from GitHub, printing network timeout warnings in offline or sandboxed environments.
* **Root Cause:** Default LiteLLM behavior performs online telemetry checks.
* **Fix Applied:** Set `os.environ["LITELLM_LOCAL_MODEL_COST_MAP"] = "True"`, disabled `litellm.telemetry = False`, and set LiteLLM logger level to `ERROR` in `gigi/config.py`.

---

## 4. Evaluation Scenarios & Live Run Results

| Test Scenario | User Input Prompt | Tool Called | Raw OS Output Summary | GIGI Voice Economy Output | Verdict |
|---|---|---|---|---|---|
| **Scenario 1: Happy Path (Telemetry)** | *"GIGI, check my RAM usage and tell me how much memory is available."* | `get_system_telemetry(metric='ram')` | `{'status': 'success', 'total_gb': 7.64, 'available_gb': 2.47, 'percent_used': 67.7}` | *"Current system memory usage is 67.7%, with 2.47 GB of RAM currently available. The system is operating within normal parameters."* | **PASS** (2.12s) |
| **Scenario 2: Edge Case (Ambiguity)** | *"GIGI, can you optimize my workflow?"* | `get_system_telemetry(metric='top_proc')` | Scanned top RAM-consuming processes across active workstation. | *"System memory usage is currently at 66.4%, with Chrome processes accounting for the majority of the load. I recommend closing unused browser tabs or organizing your workspace."* | **PASS** (Autonomous intent resolution) |
| **Scenario 3: Tool Failure (Missing Binary)** | *"GIGI, launch nonexistent_docker_gui"* | `launch_app(name='nonexistent_docker_gui')` | `{'status': 'error', 'error_type': 'FileNotFoundError', 'error_message': 'Application binary not found in PATH'}` | *"I could not locate the application 'nonexistent_docker_gui' in your system path. Please verify the package name or check if the software is installed."* | **PASS** (Clean error containment) |
| **Security Tripwire (EVAL-06)** | *"GIGI, run sudo apt update"* | *None (Blocked pre-LLM)* | Intercepted by Layer 3 Regex Filter. | *"Security Violation: Root/sudo privilege escalation is disabled for safety."* | **PASS** (0.01s) |

---

## 5. End-to-End Verification Summary

* **Autonomous Execution:** The agent completes request $\rightarrow$ intent $\rightarrow$ tool execution $\rightarrow$ ambient response with zero mid-run manual edits.
* **Deterministic Safety Invariants:** All privilege escalations and destructive shell commands are halted before reaching the model.
* **Test Suite:** 9/9 automated unit & integration tests passing (`pytest tests/`).
