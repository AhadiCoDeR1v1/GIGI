"""
GIGI Main Runner Script & Interactive CLI.
Supports both interactive REPL and single-shot command line arguments.
"""

import sys
import time
import argparse
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.table import Table
from rich import box

from gigi.config import DEFAULT_MODEL
from gigi.core.agent import GigiAgent

console = Console()

def display_banner(agent: GigiAgent) -> None:
    banner = Text()
    banner.append("⚡ PROJECT GIGI ", style="bold cyan")
    banner.append("(General Intelligent GUI & Infrastructure Orchestrator)\n", style="bold white")
    banner.append("OS Target: ", style="dim")
    banner.append("Linux Mint / POSIX  ", style="green")
    banner.append("| Model: ", style="dim")
    banner.append(f"{agent.model}  ", style="yellow")
    banner.append("| Active Tools: ", style="dim")
    banner.append(f"{list(agent.registry._tools.keys())}\n", style="magenta")
    banner.append("Type your command or query. Special commands: /tools, /clear, /exit", style="dim italic")

    console.print(Panel(banner, border_style="cyan", box=box.ROUNDED))

def execute_turn(agent: GigiAgent, user_prompt: str) -> None:
    if not user_prompt.strip():
        return

    console.print(f"\n[bold green]User:[/bold green] {user_prompt}")
    
    start_time = time.time()
    with console.status("[bold cyan]GIGI is thinking & inspecting OS...[/bold cyan]", spinner="dots"):
        result = agent.run(user_prompt)
    elapsed = time.time() - start_time

    # Display Security Guardrail Block if triggered
    if result["blocked_by_guardrail"]:
        console.print(Panel(
            f"[bold red]🚫 GUARDRAIL INTERCEPTED:[/bold red] {result['response']}",
            title="[bold red]Layer 3 Security Violation[/bold red]",
            border_style="red",
            box=box.ROUNDED
        ))
        return

    # Display Tool Invocation if executed
    if result["tool_called"]:
        tool_table = Table(title=f"🔧 Native Tool Executed: {result['tool_called']}", box=box.SIMPLE_HEAD)
        tool_table.add_column("Input Arguments", style="cyan")
        tool_table.add_column("OS Observation Summary", style="green")
        
        args_str = str(result["tool_args"])
        res_str = str(result["tool_result"])
        if len(res_str) > 120:
            res_str = res_str[:120] + "..."
        tool_table.add_row(args_str, res_str)
        console.print(tool_table)

    # Display Errors if any
    if result["error"]:
        console.print(Panel(
            f"[bold yellow]Notice / Error:[/bold yellow] {result['error']}",
            border_style="yellow",
            box=box.ROUNDED
        ))

    # Display GIGI Ambient Response
    console.print(Panel(
        f"[bold white]{result['response']}[/bold white]",
        title=f"🎙️ GIGI Ambient Response ({elapsed:.2f}s)",
        border_style="bright_blue",
        box=box.ROUNDED
    ))

def interactive_loop(agent: GigiAgent) -> None:
    display_banner(agent)
    while True:
        try:
            user_input = console.input("\n[bold cyan]GIGI ❯ [/bold cyan]").strip()
            if not user_input:
                continue

            if user_input.lower() in ("/exit", "exit", "quit", ":q"):
                console.print("[dim]Shutting down GIGI daemon. Goodbye![/dim]")
                break
            elif user_input.lower() == "/clear":
                agent.reset_history()
                console.print("[green]Context memory cleared.[/green]")
                continue
            elif user_input.lower() == "/tools":
                console.print(f"[magenta]Registered Tools:[/magenta] {list(agent.registry._tools.keys())}")
                continue
            elif user_input.lower() == "/help":
                console.print("Commands: /tools (list tools), /clear (reset context), /exit (quit)")
                continue

            execute_turn(agent, user_input)

        except (KeyboardInterrupt, EOFError):
            console.print("\n[dim]Session interrupted. Goodbye![/dim]")
            break

def main():
    parser = argparse.ArgumentParser(description="GIGI Desktop Companion Orchestrator")
    parser.add_argument("--prompt", "-p", type=str, help="Execute a single command and exit")
    parser.add_argument("--model", "-m", type=str, default=DEFAULT_MODEL, help="LLM Model to use (default from config)")
    args = parser.parse_args()

    agent = GigiAgent(model=args.model)

    if args.prompt:
        execute_turn(agent, args.prompt)
    else:
        interactive_loop(agent)

if __name__ == "__main__":
    main()
