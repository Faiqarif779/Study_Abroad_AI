
import os
import streamlit as st
from groq import Groq

MODEL = os.getenv(
    "GROQ_MODEL",
    st.secrets.get("GROQ_MODEL", "openai/gpt-oss-120b")
)

API_KEY = os.getenv("GROQ_API_KEY")

if not API_KEY:
    try:
        API_KEY = st.secrets["GROQ_API_KEY"]
    except Exception:
        API_KEY = None

if not API_KEY:
    raise ValueError("GROQ_API_KEY is missing.")

client = Groq(api_key=API_KEY)
