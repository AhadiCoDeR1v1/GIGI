"""
Unit tests for GIGI SQLite Database Engine & CRUD operations.
"""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from gigi.db.models import Base, ChatSession, ChatMessage, ToolAuditLog, TelemetrySnapshot
from gigi.db import crud

@pytest.fixture
def db_session():
    """In-memory SQLite database session fixture."""
    engine = create_engine("sqlite:///:memory:", echo=False)
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()

def test_create_and_get_session(db_session):
    session = crud.create_session(db_session, title="Diagnostics Test")
    assert session.id is not None
    assert session.title == "Diagnostics Test"

    fetched = crud.get_session(db_session, session.id)
    assert fetched is not None
    assert fetched.id == session.id

def test_add_and_retrieve_messages(db_session):
    session = crud.create_session(db_session, title="Chat Session")
    
    msg1 = crud.add_message(db_session, session.id, "user", "What is my RAM usage?")
    msg2 = crud.add_message(db_session, session.id, "assistant", "Your RAM is at 45%.", tool_name="get_system_telemetry")

    messages = crud.get_session_messages(db_session, session.id)
    assert len(messages) == 2
    assert messages[0].content == "What is my RAM usage?"
    assert messages[1].tool_name == "get_system_telemetry"

def test_tool_audit_logging(db_session):
    session = crud.create_session(db_session, title="Audit Session")
    
    log = crud.log_tool_execution(
        db=db_session,
        session_id=session.id,
        tool_name="get_system_telemetry",
        arguments='{"metric": "top_proc"}',
        status="success",
        duration_ms=12.5,
        output_summary="Chrome using 500MB",
        blocked_by_guardrail=False
    )
    assert log.id is not None
    assert log.status == "success"
    assert log.blocked_by_guardrail is False

    logs = crud.get_recent_audit_logs(db_session, limit=5)
    assert len(logs) == 1
    assert logs[0].tool_name == "get_system_telemetry"

def test_telemetry_snapshot_persistence(db_session):
    snapshot = crud.save_telemetry_snapshot(
        db=db_session,
        cpu_percent=15.4,
        ram_percent=62.1,
        ram_used_mb=8192.0,
        ram_total_mb=16384.0,
        top_process_name="python",
        top_process_rss_mb=420.0
    )
    assert snapshot.id is not None
    assert snapshot.cpu_percent == 15.4
    assert snapshot.top_process_name == "python"

    history = crud.get_telemetry_history(db_session, limit=10)
    assert len(history) == 1
    assert history[0].ram_percent == 62.1
