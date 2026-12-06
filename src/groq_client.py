
import os
import time
import streamlit as st
from groq import Groq

# Read the API key using either supported name
API_KEY = os.getenv("GROQ_API_KEY")

if not API_KEY:
    API_KEY = os.getenv("Study_Abroad_API_KEY")

if not API_KEY:
    API_KEY = st.secrets.get("Study_Abroad_API_KEY", "")

if not API_KEY:
    API_KEY = st.secrets.get("GROQ_API_KEY", "")

MODEL = os.getenv(
    "GROQ_MODEL",
    st.secrets.get("GROQ_MODEL", "openai/gpt-oss-120b")
)

if not API_KEY:
    raise ValueError(
        "API key missing. Check Study_Abroad_API_KEY "
        "in Streamlit Cloud Secrets."
    )

client = Groq(api_key=API_KEY)
