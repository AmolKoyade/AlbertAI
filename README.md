# Albert AI (Streamlit + Groq)

A simple Streamlit AI assistant with:
- Chat (Groq GPT-OSS 120B)
- Web search context (DuckDuckGo)
- Document upload + summarization + Q&A (PDF, DOCX, CSV, XML, JSON, TXT, MD)
- Image upload/vision (JPG, JPEG, PNG)
- Image generation (Hugging Face / Stable Horde / Pollinations fallbacks)

No login is required.

## Setup

### 1. Install dependencies
```bash
pip install -r requirements.txt
```
Requires Streamlit >= 1.50 for the attachment button inside the chat input.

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

## Using documents
1. Tap the **paperclip** inside the chat input and choose a file (any file type can be selected; PDF, DOCX, CSV, XML, JSON, TXT, MD, JPG, PNG, WEBP, BMP, GIF are parsed).
2. Send with a question (e.g. "What are the main findings?") — or send with no text to auto-summarize.
3. You can also click **Summarize** on the active file chip, and the file stays active for follow-up questions until you click **Remove file** or **New Chat**.

## Notes
- Image generation uses free/community providers and may occasionally be slow or unavailable.
- If image generation fails often, add an `HF_TOKEN`.
- Uploaded files are processed in-memory for the current session (up to 20 MB).

## Deploy
- **Railway / Render:** set `GROQ_API_KEY` (and optional `HF_TOKEN`) in environment variables.
- **Streamlit Cloud:** add the same keys in app Secrets.
