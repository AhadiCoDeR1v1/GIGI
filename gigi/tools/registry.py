"""
Tool Registry for GIGI.
Manages tool discovery, schema exports, and safe execution.
"""

import json
from typing import Dict, Any, List, Optional
from pydantic import ValidationError
from gigi.tools.base import BaseTool
from gigi.tools.telemetry import SystemTelemetryTool
from gigi.tools.app_launcher import AppLauncherTool
from gigi.tools.pdf_report import GeneratePdfReportTool

class ToolRegistry:
    def __init__(self):
        self._tools: Dict[str, BaseTool] = {}
        # Register default native tools from FL-06 spec & Capstone additions
        self.register(SystemTelemetryTool())
        self.register(AppLauncherTool())
        self.register(GeneratePdfReportTool())

    def register(self, tool: BaseTool) -> None:
        self._tools[tool.name] = tool

    def get_tool(self, name: str) -> Optional[BaseTool]:
        return self._tools.get(name)

    def get_schemas(self) -> List[Dict[str, Any]]:
        """Returns OpenAI/LiteLLM tool definitions for all registered tools."""
        return [tool.to_function_schema() for tool in self._tools.values()]

    def execute(self, tool_name: str, arguments: Any) -> Dict[str, Any]:
        """
        Safely executes a registered tool with input validation.
        Arguments can be a dict or a JSON string.
        """
        tool = self.get_tool(tool_name)
        if not tool:
            return {
                "status": "error",
                "error_message": f"Tool '{tool_name}' not found in registry."
            }

        try:
            # Parse arguments if passed as JSON string
            if isinstance(arguments, str):
                parsed_args = json.loads(arguments) if arguments.strip() else {}
            elif isinstance(arguments, dict):
                parsed_args = arguments
            else:
                parsed_args = {}

            # Validate against tool's Pydantic model
            validated_args = tool.args_schema(**parsed_args)
            return tool.run(**validated_args.model_dump())

        except json.JSONDecodeError as e:
            return {
                "status": "error",
                "error_type": "JSONDecodeError",
                "error_message": f"Invalid JSON arguments supplied: {str(e)}"
            }
        except ValidationError as e:
            return {
                "status": "error",
                "error_type": "ValidationError",
                "error_message": f"Parameter validation failed: {e.errors()}"
            }
        except Exception as e:
            return {
                "status": "error",
                "error_type": type(e).__name__,
                "error_message": f"Tool execution error: {str(e)}"
            }
