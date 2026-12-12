import os

from langchain_google_genai import ChatGoogleGenerativeAI


def get_llm() -> ChatGoogleGenerativeAI:
    model = os.getenv("KAI_MODEL", "gemini-3.5-flash")

    return ChatGoogleGenerativeAI(
        model=model,
        temperature=0,
    )