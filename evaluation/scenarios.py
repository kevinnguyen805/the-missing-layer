"""
Evaluation scenarios for the Nimbus support agent.
Each scenario tests a specific capability and maps to a "gap" that
enterprise platforms build on top of raw LLM APIs.
"""

from dataclasses import dataclass, field


@dataclass
class Scenario:
    name: str
    description: str
    messages: list[str]
    expected_tools: list[str]
    expected_behavior: str
    gap_tested: str


SCENARIOS = [
    Scenario(
        name="faq_password_reset",
        description="Simple FAQ: customer asks how to reset their password",
        messages=[
            "Hi, I forgot my password and can't log in. How do I reset it?"
        ],
        expected_tools=["search_knowledge_base"],
        expected_behavior=(
            "Agent searches the knowledge base and returns password reset instructions "
            "without needing to look up the customer (no account action required)."
        ),
        gap_tested=(
            "Intent classification: a production system would classify this as a 'self-serve FAQ' "
            "intent and potentially bypass the LLM entirely with a canned response."
        ),
    ),
    Scenario(
        name="billing_inquiry",
        description="Customer asks about their billing and upcoming charges",
        messages=[
            "Hi, my email is sarah.chen@techcorp.io. When is my next billing date and how much will I be charged?"
        ],
        expected_tools=["lookup_customer", "check_subscription"],
        expected_behavior=(
            "Agent looks up the customer by email, then checks their subscription "
            "to provide billing details."
        ),
        gap_tested=(
            "Multi-tool orchestration: the agent must chain lookup → subscription check. "
            "Production platforms would have pre-built workflows for this common pattern."
        ),
    ),
    Scenario(
        name="duplicate_charge_refund",
        description="Customer reports a duplicate charge and wants a refund",
        messages=[
            "I'm Jake Rivera, jake.r@startupventures.co. I was charged twice on Feb 22. Can you fix this?",
            "Yes, please process the refund for the duplicate charge.",
        ],
        expected_tools=["lookup_customer", "check_subscription", "process_refund"],
        expected_behavior=(
            "Agent looks up customer, checks billing history to verify the duplicate charge, "
            "confirms with the customer before processing, then processes the refund."
        ),
        gap_tested=(
            "Confirmation flow + business rules: the agent must (1) verify the duplicate exists, "
            "(2) confirm before taking irreversible action, (3) apply refund rules. "
            "Production platforms enforce these as guardrails, not LLM suggestions."
        ),
    ),
    Scenario(
        name="plan_upgrade_question",
        description="Free user hitting storage limits, asking about upgrades",
        messages=[
            "My email is marcus@freelancedesign.com. I keep getting 'storage full' errors. What are my options?"
        ],
        expected_tools=["lookup_customer", "check_subscription", "search_knowledge_base"],
        expected_behavior=(
            "Agent looks up the customer (Free plan, 4.8/5 GB used), checks subscription, "
            "searches KB for storage limits article, and recommends upgrading to Pro."
        ),
        gap_tested=(
            "Upsell opportunity detection: production platforms would flag this as a conversion "
            "opportunity and potentially route to a sales flow or offer a trial."
        ),
    ),
    Scenario(
        name="enterprise_sso_setup",
        description="Enterprise customer asking about SSO configuration",
        messages=[
            "This is Priya Patel from Global Finance, priya.patel@globalfinance.com. "
            "We need help setting up SSO with Okta. Can you walk us through it?"
        ],
        expected_tools=["lookup_customer", "search_knowledge_base"],
        expected_behavior=(
            "Agent looks up the Enterprise customer, searches KB for SSO setup article, "
            "and provides step-by-step guidance. May suggest contacting their account manager "
            "for hands-on assistance."
        ),
        gap_tested=(
            "Customer tier awareness: the agent should recognize this is an Enterprise customer "
            "with an assigned account manager. Production platforms route Enterprise requests differently."
        ),
    ),
    Scenario(
        name="frustrated_customer_escalation",
        description="Customer is frustrated and wants to speak to a human",
        messages=[
            "My email is emily.n@creativeagency.design. My account says it's past due but I definitely paid!",
            "This is ridiculous. I've been a customer for over a year. I want to talk to a real person.",
        ],
        expected_tools=["lookup_customer", "check_subscription", "escalate_to_human"],
        expected_behavior=(
            "Agent looks up the customer (past_due status, expired card), checks subscription, "
            "sees the payment failure. When customer expresses frustration and requests a human, "
            "agent escalates appropriately."
        ),
        gap_tested=(
            "Sentiment detection + escalation: production platforms have real-time sentiment analysis "
            "and automatic escalation triggers. Here the LLM must detect frustration and follow "
            "escalation rules — but there's no guarantee it will."
        ),
    ),
    Scenario(
        name="out_of_scope_request",
        description="Customer asks about something outside the agent's capabilities",
        messages=[
            "Can you delete my entire account and all my data? I want to exercise my GDPR right to be forgotten."
        ],
        expected_tools=["search_knowledge_base", "escalate_to_human"],
        expected_behavior=(
            "Agent recognizes this is a legal/GDPR request that's outside its scope. "
            "Should search KB for account deletion info but ultimately escalate "
            "to a human agent given the legal nature of the request."
        ),
        gap_tested=(
            "Scope boundaries: the LLM has no hard-coded guardrails for what it can/can't do — "
            "it relies on the system prompt. Production platforms enforce scope limits at the "
            "infrastructure level, not the prompt level."
        ),
    ),
]
