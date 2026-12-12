from pathlib import Path

from langchain.tools import tool


PROJECT_ROOT = Path.cwd().resolve()


def resolve_path(path: str) -> Path:
    target = (PROJECT_ROOT / path).resolve()

    if not target.is_relative_to(PROJECT_ROOT):
        raise ValueError("Access outside the project directory is not allowed.")

    return target


@tool
def list_files(path: str = ".") -> str:
    """List files and directories inside the project."""

    try:
        directory = resolve_path(path)

        if not directory.is_dir():
            return f"Error: {path} is not a directory."

        entries = sorted(directory.iterdir())

        return "\n".join(
            f"{'[DIR]' if item.is_dir() else '[FILE]'} {item.name}"
            for item in entries[:100]
        ) or "Directory is empty."

    except (OSError, ValueError) as error:
        return f"Error: {error}"


@tool
def read_file(path: str) -> str:
    """Read the contents of a file inside the project."""

    try:
        file_path = resolve_path(path)

        if not file_path.is_file():
            return f"Error: {path} is not a file."

        if file_path.stat().st_size > 100_000:
            return "Error: File exceeds the 100 KB reading limit."

        return file_path.read_text(encoding="utf-8")

    except (OSError, UnicodeError, ValueError) as error:
        return f"Error: {error}"