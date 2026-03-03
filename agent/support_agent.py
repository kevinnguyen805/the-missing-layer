"""
Core agent loop using the Anthropic Python SDK.
Standard tool-use pattern: send → check for tool_use → execute → loop.
"""

import json
import anthropic

from agent.tools import TOOL_DEFINITIONS, handle_tool_call
from agent.prompts import SYSTEM_PROMPT
from agent.conversation_manager import ConversationManager

MAX_TOOL_ROUNDS = 10  # safety limit — prevents runaway tool-calling loops

_ACTION_TYPES = {
    "process_refund": "refund",
    "update_account": "account_update",
    "escalate_to_human": "escalation",
}


class SupportAgent:
    def __init__(self, api_key: str, model: str = "claude-sonnet-4-6"):
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = model
        self.conversation = ConversationManager()
        self._api_messages: list[dict] = []  # messages sent to the API
        self.total_input_tokens = 0
        self.total_output_tokens = 0

    def handle_message(self, user_message: str) -> str:
        """
        Process a user message through the full agentic loop.
        Returns the agent's final text response.
        """
        # 1. Track in conversation manager
        self.conversation.add_message("user", user_message)

        # 2. Add to API message history
        self._api_messages.append({"role": "user", "content": user_message})

        # 3. Agentic loop: call Claude, execute tools, repeat
        response = self._run_loop()

        # 4. Extract final text response
        final_text = self._extract_text(response)

        # 5. Track assistant response
        self.conversation.add_message("assistant", final_text)
        self._api_messages.append({"role": "assistant", "content": response.content})

        # 6. Check if escalation rules triggered
        escalation = self.conversation.check_escalation_needed()
        if escalation["needed"] and not self.conversation.needs_escalation:
            self.conversation.needs_escalation = True
            self.conversation.escalation_reason = escalation["reason"]

        return final_text

    def _run_loop(self) -> anthropic.types.Message:
        """Run the tool-use loop until Claude returns a text response."""
        for _round in range(MAX_TOOL_ROUNDS):
            response = self.client.messages.create(
                model=self.model,
                max_tokens=4096,
                system=SYSTEM_PROMPT,
                tools=TOOL_DEFINITIONS,
                messages=self._api_messages,
            )

            # Track token usage
            self.total_input_tokens += response.usage.input_tokens
            self.total_output_tokens += response.usage.output_tokens

            # If no tool calls, we're done
            if response.stop_reason == "end_turn":
                return response

            # Extract tool use blocks
            tool_use_blocks = [b for b in response.content if b.type == "tool_use"]
            if not tool_use_blocks:
                return response

            # Append assistant's response (preserves tool_use blocks)
            self._api_messages.append({"role": "assistant", "content": response.content})

            # Execute each tool and collect results
            tool_results = []
            for tool_block in tool_use_blocks:
                result = handle_tool_call(tool_block.name, tool_block.input)

                # Track in conversation manager
                self.conversation.record_tool_use(tool_block.name, tool_block.input, result)

                # Track irreversible actions
                if tool_block.name in _ACTION_TYPES:
                    self.conversation.record_action(
                        action_type=_ACTION_TYPES[tool_block.name],
                        details={"input": tool_block.input, "result": json.loads(result)},
                    )

                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": tool_block.id,
                    "content": result,
                })

            # Send tool results back
            self._api_messages.append({"role": "user", "content": tool_results})

        # Safety: if we hit the limit, return the last response as-is
        return response

    def _extract_text(self, response: anthropic.types.Message) -> str:
        """Extract text content from a response."""
        text_blocks = [b.text for b in response.content if b.type == "text"]
        return "\n".join(text_blocks) if text_blocks else ""

    def get_usage(self) -> dict:
        """Return token usage stats."""
        return {
            "input_tokens": self.total_input_tokens,
            "output_tokens": self.total_output_tokens,
            "total_tokens": self.total_input_tokens + self.total_output_tokens,
        }

    def reset(self) -> None:
        """Reset for a new conversation."""
        self.conversation = ConversationManager()
        self._api_messages = []
        self.total_input_tokens = 0
        self.total_output_tokens = 0
