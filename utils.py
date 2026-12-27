import base64
import io

import docx
import streamlit as st
from PIL import Image
from PyPDF2 import PdfReader
from duckduckgo_search import DDGS

MAX_FILE_SIZE_MB = 10
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024


def _check_file_size(uploaded_file) -> bool:
    """Return True if the uploaded file is within the allowed size limit."""
    try:
        current = uploaded_file.tell()
        uploaded_file.seek(0, 2)
        file_size = uploaded_file.tell()
        uploaded_file.seek(current)
    except Exception:
        # If we can't measure, let the normal read path handle it.
        return True

    if file_size > MAX_FILE_SIZE_BYTES:
        st.warning(
            f"File is too large ({file_size // (1024 * 1024)} MB). "
            f"Maximum allowed size is {MAX_FILE_SIZE_MB} MB."
        )
        return False
    return True


def extract_text(uploaded_file) -> str:
    """Extract plain text from an uploaded PDF or DOCX file."""
    text = ""
    if not uploaded_file or not hasattr(uploaded_file, "type"):
        return text
    if not _check_file_size(uploaded_file):
        return text

    try:
        if uploaded_file.type == "application/pdf":
            reader = PdfReader(uploaded_file)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
        elif "wordprocessingml.document" in (uploaded_file.type or ""):
            doc = docx.Document(uploaded_file)
            text = "\n".join(para.text for para in doc.paragraphs)
    except Exception as e:
        st.warning(f"Could not read file: {e}")
        return ""

    return text.strip()


def encode_image(uploaded_file):
    """Resize and base64-encode an uploaded image for API submission."""
    if not uploaded_file:
        return None
    if not _check_file_size(uploaded_file):
        return None

    try:
        img = Image.open(uploaded_file)
        img.thumbnail((1024, 1024))
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")
        buffer = io.BytesIO()
        img.save(buffer, format="JPEG", quality=85)
        return base64.b64encode(buffer.getvalue()).decode("utf-8")
    except Exception as e:
        st.warning(f"Could not process image: {e}")
        return None


def get_web_context(query: str) -> str:
    """Fetch a brief web summary for the query using DuckDuckGo."""
    if not query or not str(query).strip():
        return ""
    try:
        with DDGS() as ddgs:
            # ddgs.text() returns an iterator of dicts with keys like title/body/href.
            results = ddgs.text(str(query), max_results=3)
            snippets = []
            for r in results:
                body = (r or {}).get("body") or (r or {}).get("snippet") or ""
                body = str(body).strip()
                if body:
                    snippets.append(body)
                if len(snippets) >= 2:
                    break
            return "\n".join(snippets)
    except Exception as e:
        st.warning(f"Web search unavailable: {e}")
        return ""
