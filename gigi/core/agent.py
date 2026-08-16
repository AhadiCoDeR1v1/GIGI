"""
Layer 2: GIGI Intelligence Orchestrator.
Manages the Model-Tools-Instructions execution loop with LiteLLM.
"""

import json
import time
from typing import List, Dict, Any, Optional
import litellm

from gigi.config import DEFAULT_MODEL, TEMPERATURE, MAX_TOKENS, VERBOSE
from gigi.prompts import GIGI_SYSTEM_PROMPT
from gigi.core.guardrails import check_safety_guardrails
from gigi.tools.registry import ToolRegistry

class GigiAgent:
    def __init__(
        self,
        model: str = DEFAULT_MODEL,
        system_prompt: str = GIGI_SYSTEM_PROMPT,
        max_history_turns: int = 10
    ):
        self.model = model
        self.system_prompt = system_prompt
        self.max_history_turns = max_history_turns
        self.registry = ToolRegistry()
        self.conversation_history: List[Dict[str, Any]] = [
            {"role": "system", "content": self.system_prompt}
        ]

    def reset_history(self) -> None:
        """Resets the context window back to just the system instructions."""
        self.conversation_history = [
            {"role": "system", "content": self.system_prompt}
        ]

    def _trim_history(self) -> None:
        """Keeps system prompt intact and limits user/assistant turns to max_history_turns."""
        if len(self.conversation_history) > (self.max_history_turns * 2) + 1:
            system_msg = self.conversation_history[0]
            recent_msgs = self.conversation_history[-(self.max_history_turns * 2):]
            self.conversation_history = [system_msg] + recent_msgs

    def _call_llm_with_retry(self, **kwargs: Any) -> Any:
        """Calls litellm.completion with automatic 1-step backoff retry on 429 rate limit."""
        try:
            return litellm.completion(**kwargs)
        except litellm.exceptions.RateLimitError:
            time.sleep(5)
            return litellm.completion(**kwargs)

    def run(self, user_input: str) -> Dict[str, Any]:
        """
        Executes one full autonomous cycle for a user query:
        1. Pre-execution Security Guardrail inspection
        2. LLM Intent & Tool Calling inference
        3. Local Tool Execution & Telemetry Observation
        4. Final Synthesis & Voice Economy response
        """
        result = {
            "query": user_input,
            "response": "",
            "tool_called": None,
            "tool_args": None,
            "tool_result": None,
            "blocked_by_guardrail": False,
            "error": None
        }

        # Step 1: Pre-Execution Guardrail Check
        is_safe, violation_msg = check_safety_guardrails(user_input)
        if not is_safe:
            result["blocked_by_guardrail"] = True
            result["response"] = violation_msg
            return result

        # Step 2: Append User Message to Context
        self.conversation_history.append({"role": "user", "content": user_input})
        self._trim_history()

        tools_schema = self.registry.get_schemas()

        try:
            # Step 3: Initial LLM Inference with Available Tools
            response = self._call_llm_with_retry(
                model=self.model,
                messages=self.conversation_history,
                tools=tools_schema if tools_schema else None,
                tool_choice="auto" if tools_schema else None,
                temperature=TEMPERATURE,
                max_tokens=MAX_TOKENS,
            )

            assistant_message = response.choices[0].message
            tool_calls = getattr(assistant_message, "tool_calls", None)

            # Step 4: If LLM requests a Tool Call
            if tool_calls and len(tool_calls) > 0:
                # Add assistant's tool-calling intent to conversation history
                self.conversation_history.append(assistant_message.model_dump())

                # Process the first tool call
                tool_call = tool_calls[0]
                tool_name = tool_call.function.name
                tool_args_raw = tool_call.function.arguments

                result["tool_called"] = tool_name
                result["tool_args"] = tool_args_raw

                # Execute the tool via Registry
                tool_output = self.registry.execute(tool_name, tool_args_raw)
                result["tool_result"] = tool_output

                # Append tool result to context
                self.conversation_history.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id or "call_1",
                    "name": tool_name,
                    "content": json.dumps(tool_output)
                })

                # Step 5: Second LLM Inference to Synthesize Final Ambient Voice Response
                synthesis_response = self._call_llm_with_retry(
                    model=self.model,
                    messages=self.conversation_history,
                    temperature=TEMPERATURE,
                    max_tokens=MAX_TOKENS,
                )

                final_text = synthesis_response.choices[0].message.content or ""
                self.conversation_history.append({
                    "role": "assistant",
                    "content": final_text
                })
                result["response"] = final_text.strip()

            else:
                # No tool called; direct text response (e.g. general conversation / clarification)
                final_text = assistant_message.content or ""
                self.conversation_history.append({
                    "role": "assistant",
                    "content": final_text
                })
                result["response"] = final_text.strip()

        except litellm.exceptions.AuthenticationError as e:
            result["error"] = f"Authentication error: Check your API key. Details: {str(e)}"
            result["response"] = "GIGI Authentication Error: Please verify your API key in the .env file."
        except litellm.exceptions.RateLimitError as e:
            result["error"] = "API rate limit reached on provider."
            result["response"] = "GIGI System Notice: Upstream LLM rate limit reached. Please retry in a few seconds."
        except litellm.exceptions.APIConnectionError as e:
            result["error"] = f"Connection error: {str(e)}"
            result["response"] = "GIGI Network Error: Unable to reach LLM provider. If using Ollama, ensure `ollama serve` is active."
        except Exception as e:
            result["error"] = f"Unexpected error: {str(e)}"
            result["response"] = f"GIGI System Error: {str(e)}"

        return result
