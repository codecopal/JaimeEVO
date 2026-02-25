import os

GOOGLE_GENAI_API_KEY = os.environ.get("GOOGLE_GENAI_API_KEY", "")
GPT_API_KEY = os.environ.get("GPT_API_KEY", "") or os.environ.get("OPENAI_API_KEY", "")
