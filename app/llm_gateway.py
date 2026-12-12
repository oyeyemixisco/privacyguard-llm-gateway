from groq import Groq
from .config import settings

SYSTEM_PROMPT = (
    "You are a helpful assistant. Some sensitive values in the user's prompt "
    "may have been replaced with typed placeholders such as [EMAIL_ADDRESS_1]. "
    "Treat placeholders as opaque identifiers. Do not guess their original values."
)

def generate_response(prompt: str) -> str:
    if not settings.groq_api_key:
        raise RuntimeError("GROQ_API_KEY is not configured. Add it to your .env file.")
    client = Groq(api_key=settings.groq_api_key, base_url=settings.groq_base_url)
    result = client.chat.completions.create(
        model=settings.groq_model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        temperature=0.2,
    )
    return result.choices[0].message.content or ""
