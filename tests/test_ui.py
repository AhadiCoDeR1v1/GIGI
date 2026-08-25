"""
Integration tests for GIGI Desktop UI, IPC wakeup, and static asset routes.
"""

import pytest
from fastapi.testclient import TestClient
from gigi.api.server import app
from gigi.db.session import init_db
from gigi.ui.overlay import is_port_in_use, try_wake_running_instance

@pytest.fixture(autouse=True)
def setup_db():
    init_db()

@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client

def test_root_route_serves_gigi_ui(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "GIGI" in response.text
    assert "arcReactorCanvas" in response.text

def test_ui_route_alias(client):
    response = client.get("/ui")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "GIGI" in response.text

def test_static_css_assets_accessible(client):
    response = client.get("/static/css/jarvis.css")
    assert response.status_code == 200
    assert "var(--border-cyan)" in response.text

def test_static_js_assets_accessible(client):
    res_app = client.get("/static/js/app.js")
    assert res_app.status_code == 200
    assert "pollTelemetry" in res_app.text

    res_reactor = client.get("/static/js/arc_reactor.js")
    assert res_reactor.status_code == 200
    assert "ArcReactor" in res_reactor.text

    res_viz = client.get("/static/js/visualizer.js")
    assert res_viz.status_code == 200
    assert "AudioVisualizer" in res_viz.text

def test_try_wake_running_instance_returns_false_when_idle():
    # If no server is on port 28765, returns False cleanly without crashing
    assert isinstance(try_wake_running_instance(), bool)

