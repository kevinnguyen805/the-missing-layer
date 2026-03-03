"""
ConversationManager — the "missing layer" between Claude's API and production CS.

Tracks everything that enterprise platforms build on top of raw LLM APIs:
customer context, intent, actions, escalation state, and resolution metrics.
"""

import time
import json


class ConversationManager:
    def __init__(self):
        # Customer context
        self.customer_id: str | None = None
        self.customer_name: str | None = None
        self.customer_plan: str | None = None

        # Intent tracking
        self.intent: str | None = None
        self.confidence: float = 0.0

        # Tool & action tracking
        self.tools_used: list[str] = []
        self.tool_calls: list[dict] = []  # full input/output log
        self.actions_taken: list[dict] = []  # irreversible actions only

        # Resolution state
        self.resolved: bool = False
        self.resolution_type: str | None = None  # auto | human_escalation | abandoned
        self.start_time: float = time.time()
        self.resolution_time: float | None = None

        # Escalation
        self.needs_escalation: bool = False
        self.escalation_reason: str | None = None
        self.failed_resolution_attempts: int = 0

        # Conversation
        self.messages: list[dict] = []
        self.conversation_summary: str | None = None
        self.turn_count: int = 0

    def add_message(self, role: str, content: str) -> None:
        """Append a message to the conversation history."""
        self.messages.append({
            "role": role,
            "content": content,
            "timestamp": time.time(),
        })
        if role == "user":
            self.turn_count += 1

    def record_tool_use(self, name: str, input_data: dict, output: str) -> None:
        """Log a tool call with its input and output."""
        self.tools_used.append(name)
        self.tool_calls.append({
            "tool": name,
            "input": input_data,
            "output": output,
            "timestamp": time.time(),
        })

        # Auto-extract customer context from lookup results
        if name == "lookup_customer":
            try:
                result = json.loads(output)
                if "customer_id" in result:
                    self.customer_id = result["customer_id"]
                    self.customer_name = result.get("name")
                    self.customer_plan = result.get("plan")
            except (json.JSONDecodeError, KeyError):
                pass

        # Infer intent from tool usage patterns
        self._update_intent(name, input_data)

    def _update_intent(self, tool_name: str, input_data: dict) -> None:
        """Infer intent from tool usage — a simple heuristic, not a classifier.
        In production, this would be a dedicated intent classification model
        that runs *before* the LLM sees the message (deterministic routing)."""
        _TOOL_INTENTS = {
            "process_refund": ("billing_refund", 0.95),
            "check_subscription": ("billing_inquiry", 0.80),
            "escalate_to_human": ("escalation", 0.90),
            "update_account": ("account_management", 0.85),
            "search_knowledge_base": ("information_request", 0.60),
            "lookup_customer": ("account_lookup", 0.50),
        }
        if tool_name in _TOOL_INTENTS:
            intent, confidence = _TOOL_INTENTS[tool_name]
            # Higher-signal tools override lower-signal ones
            if confidence > self.confidence:
                self.intent = intent
                self.confidence = confidence

    def record_action(self, action_type: str, details: dict) -> None:
        """Log an irreversible action (refund, account update, escalation)."""
        self.actions_taken.append({
            "type": action_type,
            "details": details,
            "timestamp": time.time(),
        })

        if action_type == "escalation":
            self.needs_escalation = True
            self.escalation_reason = details.get("reason")
            self.resolved = True
            self.resolution_type = "human_escalation"
            self.resolution_time = time.time() - self.start_time

        if action_type in ("refund", "account_update"):
            self.resolved = True
            self.resolution_type = "auto"
            self.resolution_time = time.time() - self.start_time

    def check_escalation_needed(self) -> dict:
        """Rule-based escalation check. Returns {"needed": bool, "reason": str | None}."""
        # Already escalated
        if self.needs_escalation:
            return {"needed": True, "reason": self.escalation_reason}

        # Too many turns without resolution
        if self.turn_count >= 6 and not self.resolved:
            return {
                "needed": True,
                "reason": "Extended conversation without resolution (6+ customer messages)",
            }

        # Repeated failed lookups
        failed_lookups = sum(
            1 for tc in self.tool_calls
            if tc["tool"] == "lookup_customer" and '"error"' in tc["output"]
        )
        if failed_lookups >= 2:
            return {
                "needed": True,
                "reason": "Multiple failed customer lookups — may need manual verification",
            }

        return {"needed": False, "reason": None}

    def mark_resolved(self, resolution_type: str = "auto") -> None:
        """Mark the conversation as resolved."""
        self.resolved = True
        self.resolution_type = resolution_type
        self.resolution_time = time.time() - self.start_time

    def get_metrics(self) -> dict:
        """Return resolution stats for evaluation."""
        elapsed = self.resolution_time or (time.time() - self.start_time)
        return {
            "customer_id": self.customer_id,
            "customer_name": self.customer_name,
            "customer_plan": self.customer_plan,
            "intent": self.intent,
            "resolved": self.resolved,
            "resolution_type": self.resolution_type,
            "resolution_time_seconds": round(elapsed, 2),
            "turn_count": self.turn_count,
            "tools_used": self.tools_used,
            "unique_tools": list(set(self.tools_used)),
            "total_tool_calls": len(self.tool_calls),
            "actions_taken": len(self.actions_taken),
            "escalated": self.needs_escalation,
            "escalation_reason": self.escalation_reason,
        }

    def get_state_display(self) -> dict:
        """Return current state for UI display (Streamlit bottom panel)."""
        return {
            "Customer": self.customer_name or "Not identified",
            "Customer ID": self.customer_id or "—",
            "Plan": self.customer_plan or "—",
            "Intent": self.intent or "Pending",
            "Confidence": f"{self.confidence:.0%}" if self.confidence else "—",
            "Tools Used": ", ".join(set(self.tools_used)) or "None",
            "Actions": len(self.actions_taken),
            "Status": (
                f"Escalated ({self.escalation_reason})" if self.needs_escalation
                else "Resolved" if self.resolved
                else "In Progress"
            ),
        }
