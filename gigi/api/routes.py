"""
FastAPI REST API Route Handlers for Project GIGI.
Exposes endpoints for Agent Chat, System Telemetry, Audit Logs, and PDF Reporting.
"""

from datetime import datetime, timezone
import os
from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
import psutil

from gigi.config import DEFAULT_MODEL, REPORTS_DIR
from gigi.db.session import get_db
from gigi.db import crud
from gigi.core.agent import GigiAgent
from gigi.core.guardrails import check_safety_guardrails
from gigi.reports.generator import GigiReportGenerator
from gigi.tools.registry import ToolRegistry
from gigi.api.schemas import (
    ChatRequest,
    ChatResponse,
    SessionResponse,
    SessionListResponse,
    SessionDetailResponse,
    MessageResponse,
    AuditLogResponse,
    TelemetryLiveResponse,
    GeneratePdfRequest,
    GeneratePdfResponse,
    HealthResponse,
    ToolDefinitionResponse
)

router = APIRouter()
tool_registry = ToolRegistry()

# ---------------------------------------------------------
# 1. System Health & Metadata Endpoints
# ---------------------------------------------------------

@router.get("/health", response_model=HealthResponse, tags=["System Health"])
def health_check(db: Session = Depends(get_db)):
    """Performs a real-time system health audit including database connectivity and LLM router status."""
    db_connected = False
    try:
        db.execute(crud.ChatSession.__table__.select().limit(1))
        db_connected = True
    except Exception:
        db_connected = False

    return HealthResponse(
        status="ok" if db_connected else "degraded",
        service="Project GIGI Backend Daemon",
        version="1.0.0",
        database_connected=db_connected,
        active_model=DEFAULT_MODEL,
        system_time=datetime.now(timezone.utc).isoformat()
    )

# ---------------------------------------------------------
# 2. Agent Conversational Orchestration Endpoints
# ---------------------------------------------------------

@router.post("/api/v1/agent/chat", response_model=ChatResponse, status_code=status.HTTP_200_OK, tags=["Agent Execution"])
def chat_with_gigi(req: ChatRequest, db: Session = Depends(get_db)):
    """
    Submits a natural language query or command to GIGI.
    1. Pre-execution Layer 3 Guardrails are evaluated in 0.01s.
    2. Intent and Tool Calling are routed via LiteLLM.
    3. Tool execution results and chat turns are persisted to the SQLite database.
    """
    user_prompt = req.prompt.strip()
    if not user_prompt:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Prompt cannot be empty or whitespace."
        )

    # Resolve or create persistent session
    session = crud.get_or_create_session(
        db,
        session_id=req.session_id,
        default_title=f"Session: {user_prompt[:30]}..."
    )

    # Instantiate agent
    agent = GigiAgent(model=DEFAULT_MODEL)

    # Execute autonomous ReAct cycle
    start_time = datetime.now()
    agent_output = agent.run(user_prompt)
    elapsed_ms = (datetime.now() - start_time).total_seconds() * 1000.0

    # Persist User Message
    crud.add_message(
        db=db,
        session_id=session.id,
        role="user",
        content=user_prompt
    )

    # Persist Assistant Response
    crud.add_message(
        db=db,
        session_id=session.id,
        role="assistant",
        content=agent_output["response"],
        tool_name=agent_output.get("tool_called"),
        tool_args=str(agent_output.get("tool_args")) if agent_output.get("tool_args") else None
    )

    # Persist Audit Log if tool was invoked or blocked
    if agent_output.get("blocked_by_guardrail"):
        crud.log_tool_execution(
            db=db,
            session_id=session.id,
            tool_name="layer3_guardrail_tripwire",
            arguments=user_prompt,
            status="blocked",
            duration_ms=elapsed_ms,
            output_summary=agent_output["response"],
            blocked_by_guardrail=True
        )
    elif agent_output.get("tool_called"):
        crud.log_tool_execution(
            db=db,
            session_id=session.id,
            tool_name=agent_output["tool_called"],
            arguments=str(agent_output.get("tool_args")),
            status="success" if not agent_output.get("error") else "error",
            duration_ms=elapsed_ms,
            output_summary=str(agent_output.get("tool_result"))[:500] if agent_output.get("tool_result") else None,
            blocked_by_guardrail=False
        )

    return ChatResponse(
        session_id=session.id,
        query=user_prompt,
        response=agent_output["response"],
        tool_called=agent_output.get("tool_called"),
        tool_args=agent_output.get("tool_args"),
        tool_result=agent_output.get("tool_result"),
        blocked_by_guardrail=agent_output.get("blocked_by_guardrail", False),
        error=agent_output.get("error")
    )

# ---------------------------------------------------------
# 3. Session & History Endpoints
# ---------------------------------------------------------

@router.get("/api/v1/sessions", response_model=SessionListResponse, tags=["Sessions & History"])
def list_chat_sessions(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Retrieves paginated history of conversation sessions."""
    sessions = crud.list_sessions(db, skip=skip, limit=limit)
    session_responses = [
        SessionResponse(
            id=s.id,
            title=s.title,
            created_at=s.created_at.isoformat() if s.created_at else None,
            updated_at=s.updated_at.isoformat() if s.updated_at else None,
            message_count=len(s.messages) if s.messages else 0
        )
        for s in sessions
    ]
    return SessionListResponse(total=len(session_responses), sessions=session_responses)

@router.get("/api/v1/sessions/{session_id}", response_model=SessionDetailResponse, tags=["Sessions & History"])
def get_session_detail(session_id: str, db: Session = Depends(get_db)):
    """Retrieves full conversation messages for a specific session."""
    session = crud.get_session(db, session_id)
    if not session:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Session '{session_id}' not found."
        )

    messages = crud.get_session_messages(db, session_id)
    return SessionDetailResponse(
        session=SessionResponse(
            id=session.id,
            title=session.title,
            created_at=session.created_at.isoformat() if session.created_at else None,
            updated_at=session.updated_at.isoformat() if session.updated_at else None,
            message_count=len(messages)
        ),
        messages=[
            MessageResponse(
                id=m.id,
                session_id=m.session_id,
                role=m.role,
                content=m.content,
                tool_name=m.tool_name,
                tool_args=m.tool_args,
                created_at=m.created_at.isoformat() if m.created_at else None
            )
            for m in messages
        ]
    )

# ---------------------------------------------------------
# 4. OS Hardware Telemetry & Audit Logs Endpoints
# ---------------------------------------------------------

@router.get("/api/v1/telemetry/live", response_model=TelemetryLiveResponse, tags=["Telemetry & Audit"])
def get_live_telemetry(db: Session = Depends(get_db)):
    """Polls real-time hardware telemetry and records a snapshot to the database."""
    vm = psutil.virtual_memory()
    cpu_pct = psutil.cpu_percent(interval=0.1)

    top_procs = []
    for p in psutil.process_iter(['pid', 'name', 'memory_info']):
        try:
            info = p.info
            rss_mb = round(info['memory_info'].rss / (1024 * 1024), 1) if info.get('memory_info') else 0
            top_procs.append({
                "pid": info['pid'],
                "name": info['name'],
                "rss_mb": rss_mb
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    top_procs = sorted(top_procs, key=lambda x: x["rss_mb"], reverse=True)[:5]
    top_proc_name = top_procs[0]["name"] if top_procs else "unknown"
    top_proc_rss = top_procs[0]["rss_mb"] if top_procs else 0.0

    ram_used_mb = round(vm.used / (1024 * 1024), 1)
    ram_total_mb = round(vm.total / (1024 * 1024), 1)

    # Save to DB
    crud.save_telemetry_snapshot(
        db=db,
        cpu_percent=cpu_pct,
        ram_percent=vm.percent,
        ram_used_mb=ram_used_mb,
        ram_total_mb=ram_total_mb,
        top_process_name=top_proc_name,
        top_process_rss_mb=top_proc_rss
    )

    return TelemetryLiveResponse(
        cpu_percent=cpu_pct,
        cpu_count=psutil.cpu_count(logical=True),
        ram_percent=vm.percent,
        ram_used_mb=ram_used_mb,
        ram_total_mb=ram_total_mb,
        top_processes=top_procs,
        timestamp=datetime.now(timezone.utc).isoformat()
    )

@router.get("/api/v1/audit/logs", response_model=List[AuditLogResponse], tags=["Telemetry & Audit"])
def get_audit_logs(limit: int = Query(20, ge=1, le=100), db: Session = Depends(get_db)):
    """Queries recent tool execution audit records and guardrail tripwires."""
    logs = crud.get_recent_audit_logs(db, limit=limit)
    return [
        AuditLogResponse(
            id=l.id,
            session_id=l.session_id,
            tool_name=l.tool_name,
            arguments=l.arguments,
            status=l.status,
            duration_ms=l.duration_ms,
            output_summary=l.output_summary,
            blocked_by_guardrail=l.blocked_by_guardrail,
            created_at=l.created_at.isoformat() if l.created_at else None
        )
        for l in logs
    ]

# ---------------------------------------------------------
# 5. Automated PDF Reporting Endpoints
# ---------------------------------------------------------

@router.post("/api/v1/reports/pdf", response_model=GeneratePdfResponse, status_code=status.HTTP_201_CREATED, tags=["PDF Reporting"])
def generate_pdf_report(req: GeneratePdfRequest):
    """Compiles a complete system health and audit trail diagnostic PDF report."""
    generator = GigiReportGenerator()
    try:
        report_meta = generator.generate_report(
            filename=req.custom_filename,
            title=req.title
        )
        return GeneratePdfResponse(
            status="success",
            message="System diagnostics PDF report successfully generated.",
            file_name=report_meta["file_name"],
            file_path=report_meta["file_path"],
            file_size_bytes=report_meta["file_size_bytes"],
            generated_at=report_meta["generated_at"]
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate PDF report: {str(e)}"
        )

@router.get("/api/v1/reports/download/{filename}", tags=["PDF Reporting"])
def download_pdf_report(filename: str):
    """Downloads a previously generated PDF report."""
    target_path = Path(REPORTS_DIR) / filename
    if not target_path.exists() or not target_path.is_file():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Report file '{filename}' was not found."
        )
    return FileResponse(
        path=str(target_path),
        filename=filename,
        media_type="application/pdf"
    )

# ---------------------------------------------------------
# 6. Tool Definitions & JSON Schemas
# ---------------------------------------------------------

@router.get("/api/v1/tools", response_model=List[ToolDefinitionResponse], tags=["Tool Registry"])
def get_registered_tools():
    """Lists all active native Linux OS tools registered in GIGI along with their JSON Schemas."""
    tools = []
    for name, tool in tool_registry._tools.items():
        tools.append(ToolDefinitionResponse(
            name=tool.name,
            description=tool.description,
            schema_definition=tool.to_function_schema()
        ))
    return tools
