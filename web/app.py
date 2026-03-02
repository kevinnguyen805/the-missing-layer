"""
Streamlit UI for the Nimbus support agent.

Usage: streamlit run web/app.py
"""

import os
import sys
import json

import streamlit as st
from dotenv import load_dotenv

# Add project root to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from agent.support_agent import SupportAgent
from evaluation.scenarios import SCENARIOS

load_dotenv()

st.set_page_config(page_title="The Missing Layer — Nimbus Support Agent", layout="wide")


def init_agent():
    """Initialize or retrieve the support agent from session state."""
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        st.error("ANTHROPIC_API_KEY not set. Copy `.env.example` to `.env` and add your key.")
        st.stop()

    if "agent" not in st.session_state:
        st.session_state.agent = SupportAgent(api_key=api_key)
        st.session_state.chat_history = []
        st.session_state.tool_events = []

    return st.session_state.agent


def reset_agent():
    """Reset the agent for a new conversation."""
    agent = st.session_state.agent
    agent.reset()
    st.session_state.chat_history = []
    st.session_state.tool_events = []


def _tool_summary(tc: dict) -> str:
    """One-line summary of a tool call result."""
    try:
        output = json.loads(tc["output"])
        if "error" in output:
            return f"error: {output['error'][:50]}"
        if "name" in output:
            return output["name"]
        if "status" in output:
            return output["status"]
        if "results" in output:
            return f"{len(output['results'])} results"
        return "ok"
    except (json.JSONDecodeError, TypeError):
        return "ok"


# ── Sidebar ────────────────────────────────────────────────────────────

with st.sidebar:
    st.title("The Missing Layer")
    st.caption("Claude-powered support agent for Nimbus")

    st.divider()

    mode = st.radio("Mode", ["Free Chat", "Run Scenario"], index=0)

    if mode == "Run Scenario":
        scenario_names = [s.name for s in SCENARIOS]
        selected = st.selectbox("Scenario", scenario_names)
        scenario = next(s for s in SCENARIOS if s.name == selected)

        st.markdown(f"**Description:** {scenario.description}")
        st.markdown(f"**Expected tools:** `{'`, `'.join(scenario.expected_tools)}`")
        st.markdown(f"**Gap tested:** {scenario.gap_tested}")

        if st.button("Run Scenario", type="primary"):
            reset_agent()
            agent = st.session_state.agent
            for msg in scenario.messages:
                st.session_state.chat_history.append({"role": "user", "content": msg})
                response = agent.handle_message(msg)
                # Capture tool calls from this turn
                for tc in agent.conversation.tool_calls:
                    if tc not in st.session_state.tool_events:
                        st.session_state.tool_events.append(tc)
                st.session_state.chat_history.append({"role": "assistant", "content": response})
            st.rerun()

    if st.button("New Conversation"):
        reset_agent()
        st.rerun()

    st.divider()
    st.markdown("**Model:** `claude-sonnet-4-6`")


# ── Main Chat Area ─────────────────────────────────────────────────────

agent = init_agent()

st.header("Nimbus Support Chat")

# Display chat history
for msg in st.session_state.get("chat_history", []):
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Chat input (free chat mode)
if prompt := st.chat_input("Type your message..."):
    st.session_state.chat_history.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = agent.handle_message(prompt)
            for tc in agent.conversation.tool_calls:
                if tc not in st.session_state.tool_events:
                    st.session_state.tool_events.append(tc)
        st.markdown(response)

    st.session_state.chat_history.append({"role": "assistant", "content": response})


# ── Bottom Panel: ConversationManager State ────────────────────────────

st.divider()

col1, col2 = st.columns(2)

with col1:
    st.subheader("Conversation State")
    state = agent.conversation.get_state_display()
    for key, value in state.items():
        st.markdown(f"**{key}:** {value}")

    metrics = agent.conversation.get_metrics()
    usage = agent.get_usage()
    if usage["total_tokens"] > 0:
        st.markdown(f"**Tokens:** {usage['total_tokens']:,} (in: {usage['input_tokens']:,}, out: {usage['output_tokens']:,})")

with col2:
    st.subheader("Tool Calls")
    tool_events = st.session_state.get("tool_events", [])
    if tool_events:
        for tc in tool_events:
            with st.expander(f"`{tc['tool']}` → {_tool_summary(tc)}", expanded=False):
                st.markdown("**Input:**")
                st.code(json.dumps(tc["input"], indent=2), language="json")
                st.markdown("**Output:**")
                try:
                    output = json.loads(tc["output"])
                    st.code(json.dumps(output, indent=2), language="json")
                except (json.JSONDecodeError, TypeError):
                    st.code(str(tc["output"]))
    else:
        st.caption("No tool calls yet.")
