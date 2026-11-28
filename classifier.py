
from collections import Counter
import json
import os

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()  # reads .env into environment variables, so the key never goes in your code

MODEL = "claude-haiku-5-5"  # a small, fast, cheap model. Check docs.claude.com for current names.
CATEGORIES = ["complaint", "question", "praise"]


SYSTEM_PROMPT = f"""You classify customer messages for an online store.
Reply with only a JSON object in this exact shape, with no other text and no markdown:
{{"category": "...", "urgency": "...", "summary": "..."}}

- category: one of {", ".join(CATEGORIES)}
- urgency: one of low, medium, high
- summary: one short sentence describing the message"""



def classify(client: Anthropic, message: str) -> dict:
    response = client.messages.create(
        model=MODEL,
        max_tokens=256,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": message}],
        output_config={"effort": "low"},
    )
    try:
        text = next(b.text for b in response.content if b.type == "text")
        result = json.loads(text)
    except (json.JSONDecodeError, StopIteration):
        print("Error occurred while decoding the response.")
        result = {"category": "unknown", "urgency": "low", "summary": "Unable to classify."}
    if result.get("category") not in CATEGORIES:
        result = {"category": "unknown", "urgency": "low", "summary": "Unable to classify."}
    return result


