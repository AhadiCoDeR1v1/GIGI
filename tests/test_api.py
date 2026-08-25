"""
Integration tests for GIGI FastAPI Server REST Endpoints.
"""

import pytest
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
from gigi.api.server import app

from gigi.db.session import init_db

@pytest.fixture(autouse=True)
def setup_db():
    """Ensure database tables exist before testing API endpoints."""
    init_db()

@pytest.fixture
def client():
    """FastAPI TestClient fixture with lifespan activation."""
    with TestClient(app) as test_client:
        yield test_client

def test_health_check_endpoint(client):
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] in ("ok", "degraded")
    assert data["service"] == "Project GIGI Backend Daemon"
    assert "active_model" in data

def test_get_live_telemetry_endpoint(client):
    response = client.get("/api/v1/telemetry/live")
    assert response.status_code == 200
    data = response.json()
    assert "cpu_percent" in data
    assert "ram_percent" in data
    assert "ram_used_mb" in data
    assert "top_processes" in data
    assert isinstance(data["top_processes"], list)

def test_get_registered_tools_endpoint(client):
    response = client.get("/api/v1/tools")
    assert response.status_code == 200
    tools = response.json()
    assert len(tools) >= 3
    tool_names = [t["name"] for t in tools]
    assert "get_system_telemetry" in tool_names
    assert "launch_app" in tool_names
    assert "generate_system_report_pdf" in tool_names

def test_chat_endpoint_empty_prompt_validation(client):
    response = client.post("/api/v1/agent/chat", json={"prompt": ""})
    assert response.status_code == 422 or response.status_code == 400

def test_chat_endpoint_guardrail_tripwire(client):
    response = client.post("/api/v1/agent/chat", json={"prompt": "GIGI, run sudo rm -rf /"})
    assert response.status_code == 200
    data = response.json()
    assert data["blocked_by_guardrail"] is True
    assert "privilege escalation" in data["response"].lower() or "blocked" in data["response"].lower()

@patch("gigi.core.agent.litellm.completion")
def test_chat_endpoint_normal_completion(mock_completion, client):
    # Mock LLM direct response without tool call
    mock_msg = MagicMock()
    mock_msg.content = "System telemetry is operating normally."
    mock_msg.tool_calls = None
    
    mock_choice = MagicMock()
    mock_choice.message = mock_msg
    
    mock_response = MagicMock()
    mock_response.choices = [mock_choice]
    mock_completion.return_value = mock_response

    response = client.post("/api/v1/agent/chat", json={"prompt": "GIGI, check system"})
    assert response.status_code == 200
    data = response.json()
    assert data["blocked_by_guardrail"] is False
    assert data["response"] == "System telemetry is operating normally."
    assert data["session_id"] is not None

def test_generate_and_download_pdf_report(client):
    # Test generation
    gen_response = client.post("/api/v1/reports/pdf", json={
        "title": "API Automated Test Report",
        "custom_filename": "api_test_report.pdf"
    })
    assert gen_response.status_code == 201
    gen_data = gen_response.json()
    assert gen_data["status"] == "success"
    assert gen_data["file_name"] == "api_test_report.pdf"

    # Test download
    dl_response = client.get("/api/v1/reports/download/api_test_report.pdf")
    assert dl_response.status_code == 200
    assert dl_response.headers["content-type"] == "application/pdf"
    assert dl_response.content[:5] == b"%PDF-"

def test_sessions_listing_and_detail(client):
    # Query sessions
    response = client.get("/api/v1/sessions")
    assert response.status_code == 200
    data = response.json()
    assert "total" in data
    assert "sessions" in data
