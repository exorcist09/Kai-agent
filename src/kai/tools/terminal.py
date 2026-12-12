import platform
import subprocess

from langchain.tools import tool
from rich.prompt import Confirm

from kai.tools.filesystem import PROJECT_ROOT


@tool
def execute_command(command: str) -> str:
    """Execute a shell command in the project workspace.
    Requires user approval before execution.
    """

    system = platform.system()

    if system == "Windows":
        shell = ["powershell.exe", "-NoProfile", "-Command", command]
    elif system in {"Linux", "Darwin"}:
        shell = ["bash", "-lc", command]
    else:
        return f"Unsupported operating system: {system}"

    approved = Confirm.ask(
        f"Allow KAI to execute:\n[cyan]{command}[/cyan]",
        default=False,
    )

    if not approved:
        return "Command execution denied by user."

    try:
        result = subprocess.run(
            shell,
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=30,
            check=False,
        )

        output = result.stdout + result.stderr

        return (
            f"Exit code: {result.returncode}\n"
            f"Output:\n{output[:10000]}"
        )

    except subprocess.TimeoutExpired:
        return "Error: Command timed out after 30 seconds."

    except OSError as error:
        return f"Execution error: {error}"