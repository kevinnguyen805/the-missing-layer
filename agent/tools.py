"""
Tool definitions (Anthropic format) and mock handler implementations.
Six tools for the Nimbus support agent.
"""

import json
from datetime import datetime, timedelta

from agent.mock_data import CUSTOMERS, EMAIL_TO_ID, SUBSCRIPTIONS, KNOWLEDGE_BASE


# ── Tool Definitions (sent to the API) ─────────────────────────────────

TOOL_DEFINITIONS = [
    {
        "name": "lookup_customer",
        "description": (
            "Look up a customer by their email address or customer ID. "
            "Returns profile information including name, plan, account status, "
            "and storage usage. Always call this before taking any account action."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "email": {
                    "type": "string",
                    "description": "Customer's email address",
                },
                "customer_id": {
                    "type": "string",
                    "description": "Customer ID (e.g., cust_001)",
                },
            },
            "required": [],
        },
    },
    {
        "name": "check_subscription",
        "description": (
            "Check a customer's subscription details including plan, billing history, "
            "usage stats, and upcoming charges. Requires customer_id."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "customer_id": {
                    "type": "string",
                    "description": "Customer ID to check subscription for",
                },
            },
            "required": ["customer_id"],
        },
    },
    {
        "name": "search_knowledge_base",
        "description": (
            "Search the Nimbus knowledge base for help articles. "
            "Returns the top 3 most relevant articles based on keyword matching. "
            "Use this for how-to questions, troubleshooting, and product information."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search query — natural language question or keywords",
                },
            },
            "required": ["query"],
        },
    },
    {
        "name": "process_refund",
        "description": (
            "Process a refund for a customer. Business rules: "
            "refunds up to $100 can be auto-approved; larger amounts need manager approval. "
            "Refunds must be within 30 days of the original charge. "
            "The charge must exist in billing history."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "customer_id": {
                    "type": "string",
                    "description": "Customer ID to process refund for",
                },
                "amount": {
                    "type": "number",
                    "description": "Refund amount in USD",
                },
                "reason": {
                    "type": "string",
                    "description": "Reason for the refund",
                },
                "invoice_id": {
                    "type": "string",
                    "description": "Invoice ID of the charge to refund",
                },
            },
            "required": ["customer_id", "amount", "reason"],
        },
    },
    {
        "name": "update_account",
        "description": (
            "Update a field on a customer's account. "
            "Restricted fields that cannot be updated: customer_id, account_created, plan (use upgrade flow instead). "
            "Updatable fields: name, email, payment_method."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "customer_id": {
                    "type": "string",
                    "description": "Customer ID to update",
                },
                "field": {
                    "type": "string",
                    "description": "Field to update (e.g., 'name', 'email', 'payment_method')",
                },
                "new_value": {
                    "type": "string",
                    "description": "New value for the field",
                },
            },
            "required": ["customer_id", "field", "new_value"],
        },
    },
    {
        "name": "escalate_to_human",
        "description": (
            "Escalate the conversation to a human support agent. "
            "Use when: customer is frustrated after 2+ failed resolution attempts, "
            "legal/security issues, billing disputes over $500, "
            "or requests outside the agent's scope."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "customer_id": {
                    "type": "string",
                    "description": "Customer ID (if identified)",
                },
                "reason": {
                    "type": "string",
                    "description": "Why escalation is needed",
                },
                "summary": {
                    "type": "string",
                    "description": "Summary of the conversation so far for the human agent",
                },
                "priority": {
                    "type": "string",
                    "enum": ["low", "medium", "high", "urgent"],
                    "description": "Escalation priority level",
                },
            },
            "required": ["reason", "summary", "priority"],
        },
    },
]


# ── Tool Handlers ──────────────────────────────────────────────────────

def _handle_lookup_customer(input_data: dict) -> str:
    email = input_data.get("email")
    customer_id = input_data.get("customer_id")

    if not email and not customer_id:
        return json.dumps({"error": "Please provide either an email or customer_id."})

    if email:
        customer_id = EMAIL_TO_ID.get(email)
        if not customer_id:
            return json.dumps({"error": f"No customer found with email: {email}"})

    customer = CUSTOMERS.get(customer_id)
    if not customer:
        return json.dumps({"error": f"No customer found with ID: {customer_id}"})

    return json.dumps(customer)


def _handle_check_subscription(input_data: dict) -> str:
    customer_id = input_data.get("customer_id")
    sub = SUBSCRIPTIONS.get(customer_id)
    if not sub:
        return json.dumps({"error": f"No subscription found for customer: {customer_id}"})

    return json.dumps(sub)


def _handle_search_knowledge_base(input_data: dict) -> str:
    query = input_data.get("query", "").lower()
    query_words = set(query.split())

    scored = []
    for article in KNOWLEDGE_BASE:
        score = sum(1 for kw in article["keywords"] if kw in query or kw in query_words)
        # Also check for partial matches in the query string
        score += sum(0.5 for kw in article["keywords"] if kw in query and kw not in query_words)
        if score > 0:
            scored.append((score, article))

    scored.sort(key=lambda x: x[0], reverse=True)
    top_3 = [
        {"id": a["id"], "title": a["title"], "content": a["content"]}
        for _, a in scored[:3]
    ]

    if not top_3:
        return json.dumps({"results": [], "message": "No matching articles found."})

    return json.dumps({"results": top_3})


def _handle_process_refund(input_data: dict) -> str:
    customer_id = input_data.get("customer_id")
    amount = input_data.get("amount", 0)
    reason = input_data.get("reason", "")
    invoice_id = input_data.get("invoice_id")

    if customer_id not in CUSTOMERS:
        return json.dumps({"error": f"Customer {customer_id} not found."})

    sub = SUBSCRIPTIONS.get(customer_id)
    if not sub:
        return json.dumps({"error": "No subscription found."})

    # Check if the charge exists
    matching_charge = None
    if invoice_id:
        for charge in sub["billing_history"]:
            if charge.get("invoice") == invoice_id:
                matching_charge = charge
                break
        if not matching_charge:
            return json.dumps({"error": f"Invoice {invoice_id} not found."})
    else:
        # Find the most recent paid charge matching the amount
        for charge in sub["billing_history"]:
            if charge["status"] == "paid" and charge["amount"] == amount:
                matching_charge = charge
                break

    if not matching_charge:
        return json.dumps({"error": "No matching charge found for this amount."})

    # Business rules: 30-day refund window
    try:
        charge_date = datetime.strptime(matching_charge["date"], "%Y-%m-%d")
        if datetime.now() - charge_date > timedelta(days=30):
            return json.dumps({
                "error": f"Charge on {matching_charge['date']} is outside the 30-day refund window.",
                "policy": "Refunds must be requested within 30 days of the original charge.",
            })
    except (ValueError, KeyError):
        pass  # If date parsing fails, proceed (fail open for demo)

    # Business rules: auto-approve limit
    if amount > 100:
        return json.dumps({
            "status": "pending_approval",
            "message": f"Refund of ${amount:.2f} requires manager approval (exceeds $100 auto-approve limit).",
            "ticket_id": "REF-2026-0301-PENDING",
            "estimated_resolution": "1-2 business days",
        })

    return json.dumps({
        "status": "approved",
        "refund_id": f"REF-2026-0301-{customer_id[-3:].upper()}",
        "amount": amount,
        "reason": reason,
        "invoice_refunded": matching_charge.get("invoice", "unknown"),
        "message": f"Refund of ${amount:.2f} processed. Will appear on statement within 5-10 business days.",
    })


def _handle_update_account(input_data: dict) -> str:
    customer_id = input_data.get("customer_id")
    field = input_data.get("field")
    new_value = input_data.get("new_value")

    if customer_id not in CUSTOMERS:
        return json.dumps({"error": f"Customer {customer_id} not found."})

    restricted = {"customer_id", "account_created", "plan", "status", "storage_used_gb", "storage_limit_gb"}
    if field in restricted:
        return json.dumps({
            "error": f"Field '{field}' cannot be updated directly. "
            f"{'Use the upgrade/downgrade flow for plan changes.' if field == 'plan' else 'This field is system-managed.'}"
        })

    updatable = {"name", "email", "payment_method"}
    if field not in updatable:
        return json.dumps({"error": f"Unknown field: '{field}'. Updatable fields: {', '.join(sorted(updatable))}"})

    return json.dumps({
        "status": "updated",
        "customer_id": customer_id,
        "field": field,
        "old_value": CUSTOMERS[customer_id].get(field, "N/A"),
        "new_value": new_value,
        "message": f"Successfully updated {field} for {CUSTOMERS[customer_id]['name']}.",
    })


def _handle_escalate_to_human(input_data: dict) -> str:
    priority = input_data.get("priority", "medium")
    wait_times = {"low": "2-4 hours", "medium": "30-60 minutes", "high": "10-15 minutes", "urgent": "< 5 minutes"}

    return json.dumps({
        "status": "escalated",
        "ticket_id": f"ESC-2026-0301-{priority[:3].upper()}",
        "priority": priority,
        "estimated_wait": wait_times.get(priority, "30-60 minutes"),
        "message": "Conversation has been escalated to a human agent. They will have full context of this conversation.",
    })


# ── Dispatcher ─────────────────────────────────────────────────────────

_HANDLERS = {
    "lookup_customer": _handle_lookup_customer,
    "check_subscription": _handle_check_subscription,
    "search_knowledge_base": _handle_search_knowledge_base,
    "process_refund": _handle_process_refund,
    "update_account": _handle_update_account,
    "escalate_to_human": _handle_escalate_to_human,
}


def handle_tool_call(name: str, input_data: dict) -> str:
    """Dispatch a tool call to the appropriate handler. Returns a JSON string."""
    handler = _HANDLERS.get(name)
    if not handler:
        return json.dumps({"error": f"Unknown tool: {name}"})
    return handler(input_data)
