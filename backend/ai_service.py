import os
from dotenv import load_dotenv

load_dotenv()

def ask_groq(prompt: str) -> str:
    api_key = os.getenv("GROQ_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("Groq API key is not configured. Add GROQ_API_KEY to your .env file and restart the backend.")
    from groq import Groq
    client = Groq(api_key=api_key)
    response = client.chat.completions.create(
        model=os.getenv("GROQ_MODEL", "openai/gpt-oss-120b"),
        messages=[
            {"role": "system", "content": "You are HireMe AI, a practical career assistant. Be accurate, supportive, and do not invent experience or qualifications."},
            {"role": "user", "content": prompt},
        ],
        temperature=0.3,
        max_completion_tokens=1200,
    )
    return response.choices[0].message.content or "No response was generated."
