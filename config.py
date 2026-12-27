import os
import streamlit as st
import groq


def setup_client():
    """
    Loads the Groq API key from environment variables or Streamlit secrets.

    Priority:
      1. OS environment variable  (Railway / Render / local shell)
      2. Streamlit secrets        (Streamlit Cloud / local .streamlit/secrets.toml)
    """
    api_key = os.environ.get("GROQ_API_KEY")

    if not api_key:
        try:
            api_key = st.secrets.get("GROQ_API_KEY", "")
        except Exception:
            api_key = ""

    if not api_key or not str(api_key).strip():
        st.error(
            "GROQ_API_KEY not found.\n\n"
            "**Local/Streamlit Cloud:** add it to `.streamlit/secrets.toml` as `GROQ_API_KEY = \"...\"`.\n\n"
            "**Railway/Render:** set `GROQ_API_KEY` in your service environment variables."
        )
        st.stop()

    try:
        return groq.Groq(api_key=str(api_key).strip())
    except Exception as e:
        st.error(f"Could not initialize Groq client: {e}")
        st.stop()
