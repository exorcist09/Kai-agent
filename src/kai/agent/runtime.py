from langchain.agents import create_agent

from kai.providers.llm import get_llm
from kai.tools.filesystem import list_files, read_file
from kai.tools.terminal import execute_command



SYSTEM_PROMPT = """
You are KAI, an AI coding assistant.

You help developers understand, explore, and work with their codebases.

Rules:
- Use available tools when you need actual project information.
- Never claim to have read a file unless you used the appropriate tool.
- Explain your findings clearly.
- Do not invent file contents.
- You currently have read-only filesystem access.

You can:
- Explore project files.
- Read source code.
- Execute terminal commands with user approval.

Use tools whenever actual system or project information is required.
"""


def create_kai_agent():
    llm = get_llm()

    agent = create_agent(
        model=llm,
        tools=[
            list_files,
            read_file,
            execute_command,
        ],
        system_prompt=SYSTEM_PROMPT,
    )

    return agent