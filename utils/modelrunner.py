import re
from langchain_google_genai import ChatGoogleGenerativeAI
import json

def get_model_output(prompt, model):
    if model.startswith("gemini"):
        with open("../keys.json", "r") as f:
            keys = json.load(f)

        apikey = keys.get("google_api_key")
        if not apikey:
            raise ValueError("Google API key not found in keys.json")
        llm = ChatGoogleGenerativeAI(
            model=model, temperature=0, max_tokens=None, timeout=None, api_key=apikey
        )
        response = llm.invoke(prompt).content
        replace_patterns = {
            r"\'": "'",
            r"\"": '"',
            r"\n    ": " ",
            r"<START>": "",
            r"<END>": "",
        }

        for pattern, replacement in replace_patterns.items():
            response = re.sub(pattern, replacement, response)
        return response
