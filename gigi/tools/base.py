"""
Base tool interface for GIGI.
Generates OpenAPI/JSON function calling schemas compatible with LiteLLM/OpenAI/Claude/Gemini.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Type
from pydantic import BaseModel

class BaseTool(ABC):
    name: str
    description: str
    args_schema: Type[BaseModel]

    @abstractmethod
    def run(self, **kwargs: Any) -> Dict[str, Any]:
        """Execute the tool logic and return a structured dictionary."""
        pass

    def to_function_schema(self) -> Dict[str, Any]:
        """Converts the tool definition into standard OpenAI/LiteLLM function calling schema."""
        schema = self.args_schema.model_json_schema()
        # Clean up JSON schema for LLM consumption
        properties = schema.get("properties", {})
        required = schema.get("required", [])

        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": {
                    "type": "object",
                    "properties": properties,
                    "required": required,
                },
            },
        }
