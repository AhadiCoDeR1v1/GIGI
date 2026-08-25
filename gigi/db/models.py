"""
SQLAlchemy ORM Data Models for Project GIGI.
Persists conversation sessions, chat messages, tool audit logs, and system telemetry records.
"""

from datetime import datetime, timezone
import uuid
from typing import Optional, List
from sqlalchemy import Column, Integer, String, Text, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

def get_utc_now() -> datetime:
    return datetime.now(timezone.utc)

class ChatSession(Base):
    __tablename__ = "chat_sessions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title = Column(String(255), nullable=False, default="Interactive Session")
    created_at = Column(DateTime, default=get_utc_now, nullable=False)
    updated_at = Column(DateTime, default=get_utc_now, onupdate=get_utc_now, nullable=False)

    # Relationships
    messages = relationship("ChatMessage", back_populates="session", cascade="all, delete-orphan", order_by="ChatMessage.created_at")
    audit_logs = relationship("ToolAuditLog", back_populates="session", cascade="all, delete-orphan", order_by="ToolAuditLog.created_at")

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "message_count": len(self.messages) if self.messages else 0
        }


class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(36), ForeignKey("chat_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    role = Column(String(20), nullable=False)  # user, assistant, system, tool
    content = Column(Text, nullable=False)
    tool_name = Column(String(100), nullable=True)
    tool_args = Column(Text, nullable=True)
    tool_call_id = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=get_utc_now, nullable=False)

    # Relationships
    session = relationship("ChatSession", back_populates="messages")

    def to_dict(self):
        return {
            "id": self.id,
            "session_id": self.session_id,
            "role": self.role,
            "content": self.content,
            "tool_name": self.tool_name,
            "tool_args": self.tool_args,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }


class ToolAuditLog(Base):
    __tablename__ = "tool_audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(36), ForeignKey("chat_sessions.id", ondelete="SET NULL"), nullable=True, index=True)
    tool_name = Column(String(100), nullable=False, index=True)
    arguments = Column(Text, nullable=True)
    status = Column(String(20), nullable=False)  # success, error, blocked
    duration_ms = Column(Float, nullable=True)
    output_summary = Column(Text, nullable=True)
    blocked_by_guardrail = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=get_utc_now, nullable=False, index=True)

    # Relationships
    session = relationship("ChatSession", back_populates="audit_logs")

    def to_dict(self):
        return {
            "id": self.id,
            "session_id": self.session_id,
            "tool_name": self.tool_name,
            "arguments": self.arguments,
            "status": self.status,
            "duration_ms": self.duration_ms,
            "output_summary": self.output_summary,
            "blocked_by_guardrail": self.blocked_by_guardrail,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }


class TelemetrySnapshot(Base):
    __tablename__ = "telemetry_snapshots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    cpu_percent = Column(Float, nullable=False)
    ram_percent = Column(Float, nullable=False)
    ram_used_mb = Column(Float, nullable=False)
    ram_total_mb = Column(Float, nullable=False)
    top_process_name = Column(String(100), nullable=True)
    top_process_rss_mb = Column(Float, nullable=True)
    details_json = Column(Text, nullable=True)
    created_at = Column(DateTime, default=get_utc_now, nullable=False, index=True)

    def to_dict(self):
        return {
            "id": self.id,
            "cpu_percent": self.cpu_percent,
            "ram_percent": self.ram_percent,
            "ram_used_mb": self.ram_used_mb,
            "ram_total_mb": self.ram_total_mb,
            "top_process_name": self.top_process_name,
            "top_process_rss_mb": self.top_process_rss_mb,
            "details_json": self.details_json,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
