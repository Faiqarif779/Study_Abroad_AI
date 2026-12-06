import os
import time
import streamlit as st
from groq import Groq

try:
    API_KEY = st.secrets.get("Study_Abroad_API_KEY", "")
except Exception:
    API_KEY = ""

if not API_KEY:
    API_KEY = os.getenv("Study_Abroad_API_KEY", "")

MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b"
)

if not API_KEY:
    raise ValueError(
        "GROQ_API_KEY is missing. Check Streamlit Cloud Secrets."
    )

client = Groq(api_key=API_KEY)
