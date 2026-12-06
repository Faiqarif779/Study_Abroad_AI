
import os
import time
import streamlit as st
from groq import Groq

# Read API key from environment or Streamlit Secrets
try:
    secrets = st.secrets
except Exception:
    secrets = {}

API_KEY = (
    os.getenv("GROQ_API_KEY")
    or os.getenv("Study_Abroad_API_KEY")
    or secrets.get("Study_Abroad_API_KEY", "")
    or secrets.get("GROQ_API_KEY", "")
)

MODEL = (
    os.getenv("GROQ_MODEL")
    or secrets.get("GROQ_MODEL", "openai/gpt-oss-120b")
)

if not API_KEY:
    raise ValueError(
        "API key missing. Check Study_Abroad_API_KEY "
        "in Streamlit Cloud Secrets."
    )

client = Groq(api_key=API_KEY)


def ask_ai(messages, temperature=0.2, max_tokens=6000,
           retries=3, json_mode=False):

    for attempt in range(retries):
        try:
            kwargs = {
                "model": MODEL,
                "messages": messages,
                "temperature": temperature,
                "max_completion_tokens": max_tokens
            }

            if json_mode:
                kwargs["response_format"] = {"type": "json_object"}

            response = client.chat.completions.create(**kwargs)
            content = response.choices[0].message.content

            if not content:
                raise ValueError("AI returned an empty response.")

            return content

        except Exception:
            if attempt == retries - 1:
                raise

            time.sleep(2 ** attempt)

if not API_KEY:
    raise ValueError(
        "API key missing. Check Study_Abroad_API_KEY "
        "in Streamlit Cloud Secrets."
    )

client = Groq(api_key=API_KEY)
