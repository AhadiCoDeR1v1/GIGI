"""
Unit tests for GIGI PDF Report Generator.
"""

import os
from pathlib import Path
import pytest
from gigi.reports.generator import GigiReportGenerator
from gigi.tools.pdf_report import GeneratePdfReportTool

def test_pdf_report_generator_creates_valid_pdf(tmp_path):
    generator = GigiReportGenerator(output_dir=tmp_path)
    result = generator.generate_report(filename="test_diagnostics.pdf", title="Test Health Report")

    assert result["status"] == "success"
    assert result["file_name"] == "test_diagnostics.pdf"
    
    file_path = Path(result["file_path"])
    assert file_path.exists()
    assert file_path.stat().st_size > 500  # PDF should have substantive byte size

    # Verify standard PDF magic bytes
    with open(file_path, "rb") as f:
        header = f.read(5)
        assert header == b"%PDF-"

def test_pdf_report_tool_execution(tmp_path):
    tool = GeneratePdfReportTool()
    output = tool.run(title="Tool Integration Test", custom_filename="tool_test.pdf")
    
    assert output["status"] == "success"
    assert "tool_test.pdf" in output["file_name"]
    assert Path(output["file_path"]).exists()
