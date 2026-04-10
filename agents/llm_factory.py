import os
from langchain_groq import ChatGroq
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()

def get_llm(agent_name: str):
    """
    Returns a configured LLM based on the agent name.
    """
    if agent_name == "pm" or agent_name == "risk":
        # Use DeepSeek for PM and Risk, but fallback to Groq if DeepSeek has no balance!
        api_key = os.getenv("DEEPSEEK_API_KEY")
        fallback_key = os.getenv("GROQ_API_KEY")
        fallback_llm = ChatGroq(model="llama-3.3-70b-versatile", groq_api_key=fallback_key, max_retries=0) if fallback_key else None
        
        if api_key:
            deepseek_llm = ChatOpenAI(model="deepseek-chat", api_key=api_key, base_url="https://api.deepseek.com", max_retries=0)
            return deepseek_llm.with_fallbacks([fallback_llm], exceptions_to_handle=(Exception,)) if fallback_llm else deepseek_llm
            
    elif agent_name == "data":
        # Use Groq for data agent
        api_key = os.getenv("GROQ_API_KEY")
        if api_key:
            return ChatGroq(model="llama-3.3-70b-versatile", groq_api_key=api_key, max_retries=0)
            
    elif agent_name == "marketing" or agent_name == "orchestrator":
        # Use Gemini for marketing and orchestrator, fallback to Groq on rate limit
        api_key = os.getenv("GEMINI_API_KEY")
        fallback_key = os.getenv("GROQ_API_KEY")
        fallback_llm = ChatGroq(model="llama-3.3-70b-versatile", groq_api_key=fallback_key, max_retries=0) if fallback_key else None
        
        if api_key:
            gemini_llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", google_api_key=api_key, max_retries=0)
            return gemini_llm.with_fallbacks([fallback_llm], exceptions_to_handle=(Exception,)) if fallback_llm else gemini_llm

    # Fallback if specific agent key isn't provided but others are
    if os.getenv("GEMINI_API_KEY"):
        return ChatGoogleGenerativeAI(model="gemini-2.5-pro", google_api_key=os.getenv("GEMINI_API_KEY"))
    elif os.getenv("GROQ_API_KEY"):
        return ChatGroq(model="llama-3.3-70b-versatile", groq_api_key=os.getenv("GROQ_API_KEY"))
    elif os.getenv("DEEPSEEK_API_KEY"):
        return ChatOpenAI(model="deepseek-chat", api_key=os.getenv("DEEPSEEK_API_KEY"), base_url="https://api.deepseek.com")
        
    raise ValueError("No valid LLM API key found in your .env file.")
