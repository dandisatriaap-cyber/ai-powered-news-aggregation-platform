from __future__ import annotations
import os
import re

def summarize_text(text: str) -> str:
    cleaned = re.sub(r"<[^>]+>", " ", text)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    if not cleaned:
        return "No article summary is available from this feed."
    api_key = os.getenv("OPENAI_API_KEY")
    if api_key:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=api_key, base_url=os.getenv("OPENAI_BASE_URL") or None)
            response = client.chat.completions.create(
                model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
                messages=[
                    {"role": "system", "content": "Summarize this news excerpt in 2-3 neutral sentences. Do not add facts absent from the text."},
                    {"role": "user", "content": cleaned[:12000]},
                ],
                temperature=0.2,
            )
            return response.choices[0].message.content or "The model returned an empty summary."
        except Exception as exc:
            return f"AI summary unavailable ({exc}). Excerpt: {cleaned[:500]}"
    sentences = re.split(r"(?<=[.!?])\s+", cleaned)
    return " ".join(sentences[:2])[:600] or cleaned[:600]
