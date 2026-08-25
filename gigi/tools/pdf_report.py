"""
Native Tool: PDF System Health & Audit Report Generator for GIGI.
Allows the agent to compile hardware metrics and execution history into a downloadable PDF report.
"""

from typing import Dict, Any, Optional
from pydantic import BaseModel, Field
from gigi.tools.base import BaseTool
from gigi.reports.generator import GigiReportGenerator

class GeneratePdfReportArgs(BaseModel):
    title: str = Field(
        default="GIGI System Diagnostics & Audit Report",
        description="Custom title to display on the header of the generated PDF report."
    )
    custom_filename: Optional[str] = Field(
        default=None,
        description="Optional custom file name for the PDF (e.g. 'morning_diagnostics.pdf'). If omitted, a timestamped name is used."
    )

class GeneratePdfReportTool(BaseTool):
    name: str = "generate_system_report_pdf"
    description: str = (
        "Compiles real-time Linux hardware telemetry (CPU, RAM, top memory-consuming processes) "
        "and recent autonomous tool audit logs into a clean, formatted PDF diagnostic report."
    )
    args_schema = GeneratePdfReportArgs

    def run(self, title: str = "GIGI System Diagnostics & Audit Report", custom_filename: Optional[str] = None) -> Dict[str, Any]:
        try:
            generator = GigiReportGenerator()
            report_meta = generator.generate_report(filename=custom_filename, title=title)
            return {
                "status": "success",
                "message": f"Successfully compiled system diagnostics PDF report.",
                "file_name": report_meta["file_name"],
                "file_path": report_meta["file_path"],
                "file_size_bytes": report_meta["file_size_bytes"],
                "generated_at": report_meta["generated_at"]
            }
        except Exception as e:
            return {
                "status": "error",
                "error_type": type(e).__name__,
                "error_message": f"Failed to generate PDF diagnostic report: {str(e)}"
            }
