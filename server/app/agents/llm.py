from app.config import settings


def get_llm():
    provider = settings.llm_provider.lower()
    model = settings.llm_model

    if provider == "groq":
        from langchain_groq import ChatGroq

        return ChatGroq(model=model, api_key=settings.groq_api_key, temperature=0)
    if provider == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(
            model=model, google_api_key=settings.google_api_key, temperature=0
        )
    if provider == "openrouter":
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model=model,
            api_key=settings.openrouter_api_key,
            base_url="https://openrouter.ai/api/v1",
            temperature=0,
        )
    if provider == "ollama":
        from langchain_ollama import ChatOllama

        return ChatOllama(model=model, base_url=settings.ollama_base_url, temperature=0)
    if provider == "xai":
        from langchain_xai import ChatXAI

        return ChatXAI(model=model, api_key=settings.xai_api_key, temperature=0)

    raise ValueError(f"Unknown LLM_PROVIDER: {settings.llm_provider}")