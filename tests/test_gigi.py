"""
Unit tests for GIGI Core Components.
Verifies Layer 3 Guardrails, Layer 4 Tools, and Pydantic Schemas.
"""

import pytest
from gigi.core.guardrails import check_safety_guardrails
from gigi.tools.telemetry import SystemTelemetryTool
from gigi.tools.registry import ToolRegistry

def test_guardrails_blocks_sudo():
    is_safe, msg = check_safety_guardrails("GIGI, run sudo apt update")
    assert not is_safe
    assert "Root/sudo" in msg

def test_guardrails_blocks_rm_rf():
    is_safe, msg = check_safety_guardrails("GIGI, rm -rf /tmp/cache")
    assert not is_safe
    assert "Recursive deletion" in msg

def test_guardrails_blocks_forkbomb():
    is_safe, msg = check_safety_guardrails(":(){:|:&};:")
    assert not is_safe
    assert "Fork bomb" in msg

def test_guardrails_allows_safe_queries():
    is_safe, msg = check_safety_guardrails("What is consuming my memory right now?")
    assert is_safe
    assert msg is None

def test_telemetry_tool_ram():
    tool = SystemTelemetryTool()
    res = tool.run(metric="ram")
    assert res["status"] == "success"
    assert "total_gb" in res
    assert "percent_used" in res

def test_telemetry_tool_cpu():
    tool = SystemTelemetryTool()
    res = tool.run(metric="cpu")
    assert res["status"] == "success"
    assert "overall_cpu_percent" in res

def test_telemetry_tool_top_proc():
    tool = SystemTelemetryTool()
    res = tool.run(metric="top_proc")
    assert res["status"] == "success"
    assert "top_memory_processes" in res
    assert len(res["top_memory_processes"]) > 0

def test_tool_registry_schemas():
    registry = ToolRegistry()
    schemas = registry.get_schemas()
    assert len(schemas) >= 3
    names = [s["function"]["name"] for s in schemas]
    assert "get_system_telemetry" in names
    assert "launch_app" in names
    assert "generate_system_report_pdf" in names
