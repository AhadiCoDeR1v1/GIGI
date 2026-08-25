"""
Database CRUD Operations for Project GIGI.
Handles query creation and persistence for sessions, chat history, tool audits, and telemetry.
"""

from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import desc
from gigi.db.models import ChatSession, ChatMessage, ToolAuditLog, TelemetrySnapshot

def create_session(db: Session, title: str = "Interactive Session") -> ChatSession:
    """Creates a new conversation session."""
    session = ChatSession(title=title)
    db.add(session)
    db.commit()
    db.refresh(session)
    return session

def get_session(db: Session, session_id: str) -> Optional[ChatSession]:
    """Fetches a session by its ID."""
    return db.query(ChatSession).filter(ChatSession.id == session_id).first()

def get_or_create_session(db: Session, session_id: Optional[str] = None, default_title: str = "Default Session") -> ChatSession:
    """Fetches existing session or creates a new one if session_id is None or not found."""
    if session_id:
        existing = get_session(db, session_id)
        if existing:
            return existing
    return create_session(db, title=default_title)

def list_sessions(db: Session, skip: int = 0, limit: int = 50) -> List[ChatSession]:
    """Lists conversation sessions ordered by most recently updated."""
    return db.query(ChatSession).order_by(desc(ChatSession.updated_at)).offset(skip).limit(limit).all()

def add_message(
    db: Session,
    session_id: str,
    role: str,
    content: str,
    tool_name: Optional[str] = None,
    tool_args: Optional[str] = None,
    tool_call_id: Optional[str] = None
) -> ChatMessage:
    """Appends a message to a session."""
    msg = ChatMessage(
        session_id=session_id,
        role=role,
        content=content,
        tool_name=tool_name,
        tool_args=tool_args,
        tool_call_id=tool_call_id
    )
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return msg

def get_session_messages(db: Session, session_id: str) -> List[ChatMessage]:
    """Retrieves all messages for a given session."""
    return db.query(ChatMessage).filter(ChatMessage.session_id == session_id).order_by(ChatMessage.created_at).all()

def log_tool_execution(
    db: Session,
    tool_name: str,
    status: str,
    session_id: Optional[str] = None,
    arguments: Optional[str] = None,
    duration_ms: Optional[float] = None,
    output_summary: Optional[str] = None,
    blocked_by_guardrail: bool = False
) -> ToolAuditLog:
    """Records a tool execution or security guardrail interception in the audit log."""
    log = ToolAuditLog(
        session_id=session_id,
        tool_name=tool_name,
        arguments=arguments,
        status=status,
        duration_ms=duration_ms,
        output_summary=output_summary,
        blocked_by_guardrail=blocked_by_guardrail
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log

def get_recent_audit_logs(db: Session, limit: int = 20) -> List[ToolAuditLog]:
    """Returns recent tool execution logs for audit and diagnostics."""
    return db.query(ToolAuditLog).order_by(desc(ToolAuditLog.created_at)).limit(limit).all()

def save_telemetry_snapshot(
    db: Session,
    cpu_percent: float,
    ram_percent: float,
    ram_used_mb: float,
    ram_total_mb: float,
    top_process_name: Optional[str] = None,
    top_process_rss_mb: Optional[float] = None,
    details_json: Optional[str] = None
) -> TelemetrySnapshot:
    """Saves a point-in-time snapshot of system resource utilization."""
    snapshot = TelemetrySnapshot(
        cpu_percent=cpu_percent,
        ram_percent=ram_percent,
        ram_used_mb=ram_used_mb,
        ram_total_mb=ram_total_mb,
        top_process_name=top_process_name,
        top_process_rss_mb=top_process_rss_mb,
        details_json=details_json
    )
    db.add(snapshot)
    db.commit()
    db.refresh(snapshot)
    return snapshot

def get_telemetry_history(db: Session, limit: int = 50) -> List[TelemetrySnapshot]:
    """Fetches recent telemetry snapshots for trend reporting."""
    return db.query(TelemetrySnapshot).order_by(desc(TelemetrySnapshot.created_at)).limit(limit).all()
