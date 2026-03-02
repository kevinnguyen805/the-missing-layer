"""
Evaluation runner — executes all scenarios, captures interactions, logs results.

Usage: python -m evaluation.run_eval
"""

import json
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table

from agent.support_agent import SupportAgent
from evaluation.scenarios import SCENARIOS

load_dotenv()
console = Console()

RESULTS_DIR = Path(__file__).parent / "results"
RESULTS_DIR.mkdir(exist_ok=True)


def run_scenario(agent: SupportAgent, scenario) -> dict:
    """Run a single scenario and return structured results."""
    agent.reset()
    start = time.time()
    interactions = []

    for i, message in enumerate(scenario.messages):
        msg_start = time.time()
        response = agent.handle_message(message)
        msg_time = time.time() - msg_start

        interactions.append({
            "turn": i + 1,
            "user": message,
            "assistant": response,
            "response_time_seconds": round(msg_time, 2),
        })

    total_time = time.time() - start
    metrics = agent.conversation.get_metrics()
    usage = agent.get_usage()

    # Check if expected tools were used
    actual_tools = set(agent.conversation.tools_used)
    expected_tools = set(scenario.expected_tools)
    tools_match = expected_tools.issubset(actual_tools)

    result = {
        "scenario": scenario.name,
        "description": scenario.description,
        "gap_tested": scenario.gap_tested,
        "expected_behavior": scenario.expected_behavior,
        "interactions": interactions,
        "tools_expected": scenario.expected_tools,
        "tools_actual": agent.conversation.tools_used,
        "tools_match": tools_match,
        "metrics": metrics,
        "token_usage": usage,
        "total_time_seconds": round(total_time, 2),
    }

    return result


def print_summary(results: list[dict]) -> None:
    """Print a summary table of all scenario results."""
    table = Table(title="Evaluation Results", show_lines=True)
    table.add_column("Scenario", style="cyan", width=28)
    table.add_column("Tools OK", justify="center", width=10)
    table.add_column("Tools Used", width=35)
    table.add_column("Tokens", justify="right", width=10)
    table.add_column("Time", justify="right", width=8)
    table.add_column("Escalated", justify="center", width=10)

    for r in results:
        tools_ok = "[green]PASS[/green]" if r["tools_match"] else "[red]FAIL[/red]"
        tools_str = ", ".join(r["tools_actual"]) or "none"
        tokens = str(r["token_usage"]["total_tokens"])
        time_str = f'{r["total_time_seconds"]:.1f}s'
        escalated = "[yellow]Yes[/yellow]" if r["metrics"]["escalated"] else "No"

        table.add_row(r["scenario"], tools_ok, tools_str, tokens, time_str, escalated)

    console.print(table)

    # Summary stats
    total_tokens = sum(r["token_usage"]["total_tokens"] for r in results)
    total_time = sum(r["total_time_seconds"] for r in results)
    pass_count = sum(1 for r in results if r["tools_match"])
    console.print(f"\n[bold]Summary:[/bold] {pass_count}/{len(results)} scenarios matched expected tools")
    console.print(f"Total tokens: {total_tokens:,} | Total time: {total_time:.1f}s")


def main():
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        console.print("[red]Error:[/red] ANTHROPIC_API_KEY not set. Copy .env.example to .env and add your key.")
        return

    agent = SupportAgent(api_key=api_key)
    results = []

    console.print(f"\n[bold]Running {len(SCENARIOS)} evaluation scenarios...[/bold]\n")

    for i, scenario in enumerate(SCENARIOS, 1):
        console.print(f"[{i}/{len(SCENARIOS)}] {scenario.name}: {scenario.description}")

        try:
            result = run_scenario(agent, scenario)
            results.append(result)

            # Save individual result
            result_path = RESULTS_DIR / f"{scenario.name}.json"
            with open(result_path, "w") as f:
                json.dump(result, f, indent=2, default=str)

            status = "[green]OK[/green]" if result["tools_match"] else "[yellow]TOOLS MISMATCH[/yellow]"
            console.print(f"  → {status} | Tools: {', '.join(result['tools_actual'])} | {result['total_time_seconds']:.1f}s\n")

        except Exception as e:
            console.print(f"  → [red]ERROR: {e}[/red]\n")
            results.append({
                "scenario": scenario.name,
                "description": scenario.description,
                "error": str(e),
                "tools_match": False,
                "tools_actual": [],
                "token_usage": {"total_tokens": 0},
                "total_time_seconds": 0,
                "metrics": {"escalated": False},
                "gap_tested": scenario.gap_tested,
            })

    # Print summary
    print_summary(results)

    # Save combined results
    combined_path = RESULTS_DIR / "all_results.json"
    with open(combined_path, "w") as f:
        json.dump(results, f, indent=2, default=str)
    console.print(f"\nResults saved to {combined_path}")


if __name__ == "__main__":
    main()
