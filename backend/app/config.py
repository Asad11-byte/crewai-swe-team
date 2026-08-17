import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
DEFAULT_MODEL = os.getenv("GROQ_MODEL", "groq/openai/gpt-oss-120b")

if GROQ_API_KEY:
    os.environ["GROQ_API_KEY"] = GROQ_API_KEY

# Prevents LiteLLM from sending cache_breakpoint to Groq
os.environ["LITELLM_DISABLE_PROMPT_CACHING"] = "true"