import base64
import csv
import io
import json
import xml.etree.ElementTree as ET

import docx
import streamlit as st
from PIL import Image
from PyPDF2 import PdfReader
from duckduckgo_search import DDGS

MAX_FILE_SIZE_MB = 20
MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024
MAX_DOC_CHARS = 30000


def _check_file_size(uploaded_file) -> bool:
    """Return True if the uploaded file is within the allowed size limit."""
    try:
        current = uploaded_file.tell()
        uploaded_file.seek(0, 2)
        file_size = uploaded_file.tell()
        uploaded_file.seek(current)
    except Exception:
        return True

    if file_size > MAX_FILE_SIZE_BYTES:
        st.warning(
            f"File is too large ({file_size // (1024 * 1024)} MB). "
            f"Maximum allowed size is {MAX_FILE_SIZE_MB} MB."
        )
        return False
    return True


def extract_text(uploaded_file) -> str:
    """Extract text from PDF, DOCX, CSV, XML, JSON, TXT, or MD files."""
    text = ""
    if not uploaded_file or not hasattr(uploaded_file, "type"):
        return text
    if not _check_file_size(uploaded_file):
        return text

    name = (uploaded_file.name or "").lower()
    mime = (uploaded_file.type or "").lower()

    try:
        if mime == "application/pdf" or name.endswith(".pdf"):
            reader = PdfReader(uploaded_file)
            parts = []
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    parts.append(page_text)
            text = "\n".join(parts)

        elif "wordprocessingml.document" in mime or name.endswith(".docx"):
            doc = docx.Document(uploaded_file)
            parts = [para.text for para in doc.paragraphs]
            # Also include table text so DOCX tables aren't missed.
            for table in doc.tables:
                for row in table.rows:
                    parts.append(" | ".join(cell.text.strip() for cell in row.cells))
            text = "\n".join(parts)

        elif mime == "text/csv" or name.endswith(".csv"):
            raw = uploaded_file.read()
            try:
                decoded = raw.decode("utf-8-sig")
            except UnicodeDecodeError:
                decoded = raw.decode("latin-1", errors="replace")
            reader = csv.reader(io.StringIO(decoded))
            rows = []
            for index, row in enumerate(reader):
                if index >= 500:
                    rows.append("... (truncated: showing first 500 rows)")
                    break
                rows.append(", ".join(cell.strip() for cell in row))
            text = "\n".join(rows)

        elif mime in ("application/xml", "text/xml") or name.endswith(".xml"):
            raw = uploaded_file.read()
            try:
                decoded = raw.decode("utf-8-sig")
            except UnicodeDecodeError:
                decoded = raw.decode("latin-1", errors="replace")
            root = ET.fromstring(decoded)
            parts = []
            for elem in root.iter():
                if elem.text and elem.text.strip():
                    label = elem.tag.split("}")[-1]
                    parts.append(f"{label}: {elem.text.strip()}")
            text = "\n".join(parts)

        elif mime == "application/json" or name.endswith(".json"):
            raw = uploaded_file.read()
            try:
                decoded = raw.decode("utf-8-sig")
            except UnicodeDecodeError:
                decoded = raw.decode("latin-1", errors="replace")
            parsed = json.loads(decoded)
            text = json.dumps(parsed, indent=2, ensure_ascii=False)

        elif mime.startswith("text/") or name.endswith((".txt", ".md", ".log")):
            raw = uploaded_file.read()
            try:
                text = raw.decode("utf-8-sig")
            except UnicodeDecodeError:
                text = raw.decode("latin-1", errors="replace")

        else:
            st.warning(f"Unsupported document type: {uploaded_file.name}")
            return ""
    except ET.ParseError as e:
        st.warning(f"Could not parse XML file: {e}")
        return ""
    except json.JSONDecodeError as e:
        st.warning(f"Could not parse JSON file: {e}")
        return ""
    except Exception as e:
        st.warning(f"Could not read file: {e}")
        return ""

    # Trim very large documents before sending to the model.
    if len(text) > MAX_DOC_CHARS:
        text = text[:MAX_DOC_CHARS] + "\n\n... (document truncated for length)"
    return text.strip()


IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp", ".bmp", ".gif", ".tif", ".tiff")


def is_image_upload(uploaded_file) -> bool:
    """Return True if the uploaded file is an image we can send to vision."""
    if uploaded_file is None:
        return False
    mime = (getattr(uploaded_file, "type", "") or "").lower()
    name = (getattr(uploaded_file, "name", "") or "").lower()
    return mime.startswith("image/") or name.endswith(IMAGE_EXTENSIONS)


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
