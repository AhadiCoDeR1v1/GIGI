"""
Database persistence package for Project GIGI.
"""

from gigi.db.models import Base, ChatSession, ChatMessage, ToolAuditLog, TelemetrySnapshot
from gigi.db.session import engine, SessionLocal, init_db, get_db
from gigi.db.crud import (
    create_session,
    get_session,
    get_or_create_session,
    list_sessions,
    add_message,
    get_session_messages,
    log_tool_execution,
    get_recent_audit_logs,
    save_telemetry_snapshot,
    get_telemetry_history
)

__all__ = [
    "Base",
    "ChatSession",
    "ChatMessage",
    "ToolAuditLog",
    "TelemetrySnapshot",
    "engine",
    "SessionLocal",
    "init_db",
    "get_db",
    "create_session",
    "get_session",
    "get_or_create_session",
    "list_sessions",
    "add_message",
    "get_session_messages",
    "log_tool_execution",
    "get_recent_audit_logs",
    "save_telemetry_snapshot",
    "get_telemetry_history"
]
