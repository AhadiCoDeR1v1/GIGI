# 📜 Project GIGI: Engineering Rules & Branching Protocol

## 🔒 Golden Branching Rule
1. **Never develop directly on `main`**:
   - For every new feature, improvement, architectural component, or UI update, **ALWAYS** create and switch to a dedicated feature branch (e.g. `feature/jarvis-nextgen-ui`, `feature/audio-loop`, `fix/...`).
2. **Develop & Test in Isolation**:
   - Perform all code edits, asset additions, and automated verification tests on the feature branch.
3. **Manual User Evaluation Gate**:
   - When the feature is complete and verified, present the manual testing steps to the user.
   - **DO NOT** merge into `main` until the user has tested, verified, and explicitly passed/approved the stage.
4. **Merge Protocol**:
   - Only after explicit user approval, merge the feature branch cleanly into `main` and push updates.

---

## 🛡️ System & Architecture Rules
1. **Deterministic Layer 3 Security**:
   - Never bypass pre-execution regex guardrails for root escalation (`sudo`, `su`), destructive file deletion (`rm -rf`), or malicious system scripts.
2. **Zero-Secret Policy**:
   - No credentials, tokens, or private endpoints in Git. All secrets must reside in `.env` (ignored by `.gitignore`).
3. **Free & Open-Source ($0 Stack)**:
   - All tools, databases, and dependencies must run on $0 cost / free-tier / local tools.
4. **Automated Verification**:
   - Every stage must maintain a 100% passing test suite (`pytest -v`).
5. **Mandatory End-to-End Runtime Verification**:
   - Every build, UI change, or bugfix must be executed and strictly verified end-to-end at runtime after building before presenting to the user, ensuring what the user receives is a fully functional, tested, and reliable product.
