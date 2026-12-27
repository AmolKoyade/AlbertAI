# Albert AI (Streamlit + Groq)

A simple Streamlit AI assistant with:
- Chat (Groq Llama 3.3 70B)
- Web search context (DuckDuckGo)
- File upload support (PDF, DOCX, images)
- Image generation (Hugging Face / Stable Horde / Pollinations fallbacks)

No login is required.

## Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Add your API key
Create `.streamlit/secrets.toml` (or copy from `.streamlit/secrets.example.toml`):

```toml
GROQ_API_KEY = "your_groq_api_key_here"
# Optional: improves image generation reliability
HF_TOKEN = "your_huggingface_token_here"
```

You can also set environment variables instead:
- `GROQ_API_KEY`
- `HF_TOKEN` (optional)

### 3. Run
```bash
streamlit run app.py
```

## Notes
- Image generation uses free/community providers and may occasionally be slow or unavailable.
- If image generation fails often, add an `HF_TOKEN`.
- Uploaded files are processed in-memory for the current session.

## Deploy
- **Railway / Render:** set `GROQ_API_KEY` (and optional `HF_TOKEN`) in environment variables.
- **Streamlit Cloud:** add the same keys in app Secrets.
