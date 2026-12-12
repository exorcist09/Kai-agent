
import typer

from pathlib import Path
from dotenv import load_dotenv

from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.text import Text
from rich.rule import Rule
from rich.padding import Padding
from rich.table import Table

from pyfiglet import Figlet

from kai.agent.runtime import create_kai_agent


load_dotenv()

app = typer.Typer(
    invoke_without_command=False,
    no_args_is_help=True,
)

console = Console()


# --------------------------------------------------
# Configuration
# --------------------------------------------------

KAI_NAME = "KAI"
KAI_VERSION = "0.1.0"
KAI_TAGLINE = "Your AI Coding Agent"


# --------------------------------------------------
# UI Components
# --------------------------------------------------



def print_header():
    """Display KAI branding and workspace information."""

    console.print()

    figlet = Figlet(font="ansi_regular")
    ascii_art = "\n".join(
        line.rstrip() for line in figlet.renderText(KAI_NAME).splitlines()
    ).strip("\n")
    logo = Text(
        ascii_art,
        style="bold white",
    )

    details = Text()
    details.append(KAI_TAGLINE, style="bold white")
    details.append(f"  v{KAI_VERSION}\n", style="dim cyan")
    details.append(f"~{Path.cwd()}", style="dim")

    header = Table.grid(padding=(0, 3))
    header.add_column(no_wrap=True, vertical="middle")
    header.add_column(vertical="middle")
    header.add_row(logo, details)

    console.print(header)
    console.print()
    print_separator()

def print_separator():
    """Display a subtle terminal separator."""

    console.print(
        Rule(style="dim cyan")
    )


def print_status():
    """Display the current agent status."""

    status = Text()


    console.print(
        Padding(status, (0, 1))
    )


def print_response(content: str):
    """Render the agent response as Markdown."""

    console.print()
    console.print(
        Markdown(content)
    )
    console.print()


def extract_response(content) -> str:
    """Extract readable text from LangChain message content."""

    if isinstance(content, str):
        return content

    if isinstance(content, list):
        parts = []

        for block in content:
            if isinstance(block, dict):
                if block.get("type") == "text":
                    parts.append(block.get("text", ""))

            elif isinstance(block, str):
                parts.append(block)

        return "\n".join(parts)

    if isinstance(content, dict):
        return content.get("text", str(content))

    return str(content)


# --------------------------------------------------
# Agent Interaction
# --------------------------------------------------

def run_agent(agent, messages: list):
    """Execute the agent and return its response."""

    with console.status(
        "[cyan]KAI is thinking...[/cyan]",
        spinner="dots",
    ):
        result = agent.invoke({
            "messages": messages,
        })

    return result["messages"]


# --------------------------------------------------
# CLI Commands
# --------------------------------------------------

@app.command()
def run():
    """Start the KAI coding agent."""

    print_header()

    try:
        agent = create_kai_agent()
    except Exception as error:
        console.print(
            f"\n[bold red]Failed to initialize KAI:[/bold red] {error}"
        )
        raise typer.Exit(code=1)

    messages = []

    console.print(
        "[dim]KAI is ready. What are we building today?[/dim]"
    )

    print_status()
    console.print()

    while True:
        try:
            user_input = console.input(
                "[bold cyan]›[/bold cyan] "
            ).strip()

            if not user_input:
                continue

            if user_input.lower() in {"exit", "quit"}:
                console.print(
                    "\n[dim]KAI session ended.[/dim]"
                )
                break

            if user_input.lower() == "clear":
                console.clear()
                print_header()
                print_status()
                continue

            messages.append({
                "role": "user",
                "content": user_input,
            })

            print_separator()

            try:
                messages = run_agent(
                    agent,
                    messages,
                )

                response = extract_response(
                    messages[-1].content
                )

                print_response(response)

            except Exception as error:
                console.print(
                    f"\n[bold red]Error:[/bold red] {error}\n"
                )

            print_separator()

        except KeyboardInterrupt:
            console.print(
                "\n\n[dim]KAI session interrupted.[/dim]"
            )
            break

        except EOFError:
            break


if __name__ == "__main__":
    app()
