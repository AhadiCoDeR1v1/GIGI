"""
End-to-End Agent Loop Test with Mocked LLM.
Validates the full Tool-Calling -> Execution -> Synthesis cycle autonomously.
"""

from unittest.mock import patch, MagicMock
from gigi.core.agent import GigiAgent

def test_full_autonomous_tool_cycle():
    agent = GigiAgent()

    # Step 1: Mock the first LLM call to return a tool call for get_system_telemetry
    mock_tool_call = MagicMock()
    mock_tool_call.id = "call_test_123"
    mock_tool_call.function.name = "get_system_telemetry"
    mock_tool_call.function.arguments = '{"metric": "ram"}'

    mock_msg_1 = MagicMock()
    mock_msg_1.content = None
    mock_msg_1.tool_calls = [mock_tool_call]
    mock_msg_1.model_dump.return_value = {
        "role": "assistant",
        "tool_calls": [{
            "id": "call_test_123",
            "type": "function",
            "function": {"name": "get_system_telemetry", "arguments": '{"metric": "ram"}'}
        }]
    }

    mock_choice_1 = MagicMock()
    mock_choice_1.message = mock_msg_1

    mock_resp_1 = MagicMock()
    mock_resp_1.choices = [mock_choice_1]

    # Step 2: Mock the second LLM call to synthesize the ambient response
    mock_msg_2 = MagicMock()
    mock_msg_2.content = "System memory usage is currently 38.2% across 16 GB RAM. Top consumer is Chrome."
    mock_msg_2.tool_calls = None

    mock_choice_2 = MagicMock()
    mock_choice_2.message = mock_msg_2

    mock_resp_2 = MagicMock()
    mock_resp_2.choices = [mock_choice_2]

    with patch("litellm.completion", side_effect=[mock_resp_1, mock_resp_2]):
        result = agent.run("GIGI, what is consuming my memory right now?")

        assert result["blocked_by_guardrail"] is False
        assert result["tool_called"] == "get_system_telemetry"
        assert result["tool_result"]["status"] == "success"
        assert "percent_used" in result["tool_result"]
        assert result["response"] == "System memory usage is currently 38.2% across 16 GB RAM. Top consumer is Chrome."
        assert len(agent.conversation_history) == 5
