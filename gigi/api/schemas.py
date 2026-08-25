"""
Pydantic v2 Request and Response Schemas for GIGI FastAPI REST Server.
Includes strict typing, field constraints, and OpenAPI documentation examples.
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

# --- Chat & Agent Schemas ---

class ChatRequest(BaseModel):
    prompt: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="The natural language prompt or command directed to GIGI.",
        examples=["GIGI, what is consuming my memory right now?", "GIGI, generate a system health PDF report."]
    )
    session_id: Optional[str] = Field(
        default=None,
        description="Optional session UUID to maintain persistent conversational context."
    )

class ChatResponse(BaseModel):
    session_id: str = Field(..., description="The unique session ID where this turn was saved.")
    query: str = Field(..., description="The original user query.")
    response: str = Field(..., description="GIGI's synthesized natural language response.")
    tool_called: Optional[str] = Field(default=None, description="Name of native OS tool executed, if any.")
    tool_args: Optional[Any] = Field(default=None, description="Arguments passed to the executed tool.")
    tool_result: Optional[Any] = Field(default=None, description="Observation output returned by the executed tool.")
    blocked_by_guardrail: bool = Field(default=False, description="Whether execution was halted by Layer 3 security tripwires.")
    error: Optional[str] = Field(default=None, description="Error details if an operational failure occurred.")

# --- Session & History Schemas ---

class SessionResponse(BaseModel):
    id: str
    title: str
    created_at: Optional[str]
    updated_at: Optional[str]
    message_count: int = 0

class SessionListResponse(BaseModel):
    total: int
    sessions: List[SessionResponse]

class MessageResponse(BaseModel):
    id: int
    session_id: str
    role: str
    content: str
    tool_name: Optional[str] = None
    tool_args: Optional[str] = None
    created_at: Optional[str] = None

class SessionDetailResponse(BaseModel):
    session: SessionResponse
    messages: List[MessageResponse]

# --- Audit & Telemetry Schemas ---

class AuditLogResponse(BaseModel):
    id: int
    session_id: Optional[str] = None
    tool_name: str
    arguments: Optional[str] = None
    status: str
    duration_ms: Optional[float] = None
    output_summary: Optional[str] = None
    blocked_by_guardrail: bool
    created_at: Optional[str] = None

class TelemetryLiveResponse(BaseModel):
    cpu_percent: float
    cpu_count: int
    ram_percent: float
    ram_used_mb: float
    ram_total_mb: float
    top_processes: List[Dict[str, Any]]
    timestamp: str

# --- PDF Report Schemas ---

class GeneratePdfRequest(BaseModel):
    title: str = Field(
        default="GIGI System Diagnostics & Audit Report",
        description="Custom title to display on the report header."
    )
    custom_filename: Optional[str] = Field(
        default=None,
        description="Optional custom file name (e.g., 'system_health_monday.pdf')."
    )

class GeneratePdfResponse(BaseModel):
    status: str
    message: str
    file_name: str
    file_path: str
    file_size_bytes: int
    generated_at: str

# --- System Health & Metadata Schemas ---

class HealthResponse(BaseModel):
    status: str = "ok"
    service: str = "Project GIGI Backend Daemon"
    version: str = "1.0.0"
    database_connected: bool
    active_model: str
    system_time: str

class ToolDefinitionResponse(BaseModel):
    name: str
    description: str
    schema_definition: Dict[str, Any]
