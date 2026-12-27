import html

import streamlit as st

from chat_handler import handle_text_chat
from config import setup_client
from image_handler import handle_image_generation

st.set_page_config(
    page_title="Albert AI",
    page_icon="A",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap');

:root {
    --bg:       #0b1120;
    --bg2:      #0f1729;
    --bg3:      #162038;
    --bg4:      #1c2a47;
    --accent:   #4d9fff;
    --accentlo: rgba(77,159,255,0.12);
    --accentbrd:rgba(77,159,255,0.25);
    --text:     #e2eaf5;
    --text2:    #a8b8d0;
    --muted:    rgba(168,184,208,0.45);
    --border:   rgba(77,159,255,0.12);
    --border2:  rgba(77,159,255,0.22);
    --white:    #ffffff;
}

*, *::before, *::after { box-sizing: border-box; }
* { overscroll-behavior-y: none; }

html, body,
[data-testid="stApp"],
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {
    background: var(--bg) !important;
    color: var(--text) !important;
    font-family: 'Inter', -apple-system, sans-serif !important;
    font-size: 15px !important;
    margin: 0 !important;
}

/* Full-width, flush-left layout with balanced horizontal gutters */
[data-testid="stAppViewContainer"],
[data-testid="stMain"] {
    width: 100% !important;
    margin-left: 0 !important;
    margin-right: 0 !important;
    padding: 0 !important;
}
[data-testid="stMainBlockContainer"],
.block-container {
    background: var(--bg) !important;
    max-width: 100% !important;
    width: 100% !important;
    margin: 0 !important;
    padding: 0 24px !important;
}

/* Hide Streamlit chrome */
#MainMenu, footer, header,
[data-testid="stToolbar"],
[data-testid="stDecoration"],
[data-testid="stStatusWidget"],
[data-testid="stHeader"],
[data-testid="stAppDeployButton"],
.stAppDeployButton { display: none !important; }

/* Best-effort hide for Streamlit Cloud floating badge/profile */
div[class*="viewerBadge"],
a[class*="viewerBadge"],
section[class*="viewerBadge"],
button[title*="Profile"],
button[aria-label*="Profile"],
[data-testid*="profile"] { display: none !important; }

/* Put the sidebar toggle on the RIGHT so main content is never shifted right */
[data-testid="stSidebarCollapsedControl"] {
    background: var(--bg3) !important;
    border: 1px solid var(--border2) !important;
    border-radius: 10px !important;
    top: 12px !important;
    right: 14px !important;
    left: auto !important;
    width: 38px !important;
    height: 38px !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    box-shadow: 0 2px 12px rgba(0,0,0,0.4) !important;
    z-index: 999 !important;
}
[data-testid="stSidebarCollapsedControl"]:hover {
    background: var(--bg4) !important;
    border-color: var(--accent) !important;
}
[data-testid="stSidebarCollapsedControl"] svg { fill: var(--text2) !important; }
[data-testid="stSidebarCollapseButton"] svg { fill: var(--text2) !important; }

/* Sidebar (drawer) styling */
[data-testid="stSidebar"] {
    background: var(--bg2) !important;
    border-right: 1px solid var(--border) !important;
    min-width: 240px !important;
    max-width: 280px !important;
}
[data-testid="stSidebar"] > div:first-child {
    padding: 18px 14px 16px !important;
    min-height: 100vh !important;
}
[data-testid="stSidebar"] * { font-family: 'Inter', sans-serif !important; }
[data-testid="stSidebar"] .stButton button {
    width: 100% !important;
    background: var(--bg3) !important;
    color: var(--text2) !important;
    border: 1px solid var(--border) !important;
    border-radius: 9px !important;
    font-size: 13px !important;
    padding: 9px 12px !important;
    text-align: left !important;
}
[data-testid="stSidebar"] .stButton button:hover {
    background: var(--bg4) !important;
    border-color: var(--border2) !important;
    color: var(--text) !important;
}

/* Main action buttons (Attach / Summarize / New Chat) */
[data-testid="stMain"] .stButton button {
    background: var(--bg3) !important;
    color: var(--text2) !important;
    border: 1px solid var(--border2) !important;
    border-radius: 10px !important;
    font-size: 13px !important;
    font-weight: 500 !important;
    padding: 8px 12px !important;
    width: 100% !important;
    transition: all 0.15s !important;
}
[data-testid="stMain"] .stButton button:hover {
    background: var(--bg4) !important;
    color: var(--text) !important;
    border-color: var(--accent) !important;
}
[data-testid="stMain"] .stButton button[kind="primary"] {
    background: var(--accent) !important;
    color: var(--white) !important;
    border: 1px solid var(--accent) !important;
}
[data-testid="stMain"] .stButton button[kind="primary"]:hover { opacity: 0.9 !important; }

/* Chat messages */
[data-testid="stChatMessage"] {
    background: var(--bg3) !important;
    border: 1px solid var(--border) !important;
    border-radius: 14px !important;
    padding: 14px 18px !important;
    margin-bottom: 10px !important;
    max-width: 85% !important;
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
    background: var(--bg4) !important;
    border-color: var(--border2) !important;
    margin-left: auto !important;
    border-radius: 14px 3px 14px 14px !important;
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) {
    margin-right: auto !important;
    border-radius: 3px 14px 14px 14px !important;
}
[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] span,
[data-testid="stChatMessage"] li {
    color: var(--text) !important;
    font-size: 15px !important;
    line-height: 1.7 !important;
}
[data-testid="stChatMessageAvatarAssistant"] {
    background: var(--accentlo) !important;
    border: 1px solid var(--accentbrd) !important;
    border-radius: 9px !important;
    color: var(--accent) !important;
    font-size: 12px !important;
    font-weight: 600 !important;
}
[data-testid="stChatMessageAvatarUser"] {
    background: var(--bg4) !important;
    border: 1px solid var(--border2) !important;
    border-radius: 9px !important;
    color: var(--text2) !important;
    font-size: 12px !important;
    font-weight: 600 !important;
}

/* Chat input: full width, no 46rem centered narrow column */
[data-testid="stBottom"],
[data-testid="stBottomBlockContainer"] {
    background: var(--bg) !important;
    border-top: 1px solid var(--border) !important;
    max-width: 100% !important;
    padding: 12px 24px !important;
    margin: 0 !important;
}
[data-testid="stChatInput"] {
    max-width: 100% !important;
}
[data-testid="stChatInput"] textarea {
    background: var(--bg3) !important;
    color: var(--text) !important;
    border: 1px solid var(--border2) !important;
    border-radius: 12px !important;
    font-size: 15px !important;
    font-family: 'Inter', sans-serif !important;
    caret-color: var(--accent) !important;
    padding: 12px 16px !important;
    min-height: 48px !important;
}
[data-testid="stChatInput"] textarea::placeholder { color: var(--muted) !important; }
[data-testid="stChatInput"] textarea:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px rgba(77,159,255,0.1) !important;
    outline: none !important;
}
[data-testid="stChatInputSubmitButton"] button {
    background: var(--accent) !important;
    border: none !important;
    border-radius: 10px !important;
    min-width: 40px !important;
    min-height: 40px !important;
}
[data-testid="stChatInputSubmitButton"] svg path { stroke: #fff !important; fill: none !important; }

/* Status, alerts, images, download */
[data-testid="stStatus"],
[data-testid="stStatusContainer"] {
    background: var(--bg3) !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
}
[data-testid="stStatus"] *,
[data-testid="stStatusContainer"] * { color: var(--text2) !important; font-size: 13px !important; }
[data-testid="stAlert"] {
    background: var(--bg3) !important;
    border: 1px solid var(--border2) !important;
    border-radius: 10px !important;
    color: var(--text2) !important;
    font-size: 13px !important;
}
[data-testid="stImage"] img {
    border-radius: 14px !important;
    border: 1px solid var(--border2) !important;
    width: 100% !important;
}
[data-testid="stDownloadButton"] button {
    background: var(--bg3) !important;
    color: var(--text2) !important;
    border: 1px solid var(--border) !important;
    border-radius: 9px !important;
    font-size: 13px !important;
    width: 100% !important;
    padding: 9px !important;
}

/* Markdown */
[data-testid="stMarkdownContainer"] p   { color: var(--text)  !important; font-size: 15px !important; line-height: 1.7 !important; }
[data-testid="stMarkdownContainer"] h1  { color: var(--white) !important; font-size: 20px !important; font-weight: 600 !important; }
[data-testid="stMarkdownContainer"] h2  { color: var(--text)  !important; font-size: 17px !important; font-weight: 500 !important; }
[data-testid="stMarkdownContainer"] li  { color: var(--text)  !important; font-size: 15px !important; margin-bottom: 4px !important; }
[data-testid="stMarkdownContainer"] strong { color: var(--white) !important; font-weight: 500 !important; }
[data-testid="stMarkdownContainer"] a   { color: var(--accent) !important; }
[data-testid="stMarkdownContainer"] code {
    background: var(--bg4) !important;
    color: var(--accent) !important;
    border: 1px solid var(--border2) !important;
    border-radius: 5px !important;
    padding: 2px 7px !important;
    font-size: 13px !important;
}

/* File uploader */
[data-testid="stFileUploaderDropzone"] {
    background: var(--bg3) !important;
    border: 1px dashed var(--border2) !important;
    border-radius: 10px !important;
}
[data-testid="stFileUploaderDropzone"] * { color: var(--text2) !important; font-size: 12px !important; }
[data-testid="stFileUploaderDropzone"] button {
    background: var(--bg4) !important;
    border: 1px solid var(--border2) !important;
    color: var(--text2) !important;
    border-radius: 7px !important;
    font-size: 12px !important;
}
[data-testid="stFileUploaderDeleteBtn"] button { background: transparent !important; border: none !important; }

::-webkit-scrollbar { width: 4px; height: 4px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: var(--bg4); border-radius: 4px; }

@media (max-width: 768px) {
    [data-testid="stMainBlockContainer"],
    .block-container { padding: 0 12px !important; }
    [data-testid="stBottom"],
    [data-testid="stBottomBlockContainer"] { padding: 10px 12px !important; }
    [data-testid="stChatMessage"] { max-width: 94% !important; padding: 12px 14px !important; }
    [data-testid="stChatInput"] textarea { font-size: 16px !important; }
    [data-testid="stSidebar"] { min-width: 82vw !important; max-width: 88vw !important; }
    [data-testid="stSidebarCollapsedControl"] { width: 44px !important; height: 44px !important; top: 10px !important; right: 10px !important; }
    .topbar { padding-right: 56px !important; }
}
</style>
""",
    unsafe_allow_html=True,
)

client = setup_client()

for key, default in {
    "messages": [],
    "active_upload": None,
    "show_uploader": False,
    "pending_prompt": None,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default


def is_image_request(prompt: str, groq_client) -> bool:
    """Classify whether the user is asking to generate an image."""
    try:
        resp = groq_client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=[
                {
                    "role": "user",
                    "content": (
                        "Does this message ask to generate, draw, create, or show an image?\n"
                        f'Message: "{prompt}"\n'
                        "Reply with one word only: IMAGE or TEXT"
                    ),
                }
            ],
            temperature=0,
            max_tokens=80,
        )
        answer = (resp.choices[0].message.content or "").strip().upper()
        return "IMAGE" in answer and "TEXT" not in answer
    except Exception:
        fallback = [
            "draw",
            "generate image",
            "create image",
            "make an image",
            "paint",
            "show me a picture",
            "generate a picture",
            "create a picture",
        ]
        p = prompt.lower()
        return any(token in p for token in fallback)


# ---------------------------------------------------------------------------
# TOP BAR
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div class="topbar" style="display:flex;align-items:center;justify-content:space-between;
                padding:12px 56px 12px 0;
                border-bottom:1px solid rgba(77,159,255,0.1);">
        <div style="display:flex;align-items:center;gap:12px;">
            <span style="font-size:16px;font-weight:600;color:#e2eaf5;">Albert AI</span>
            <span style="background:rgba(77,159,255,0.08);
                        border:1px solid rgba(77,159,255,0.18);
                        border-radius:20px;padding:4px 11px;
                        font-size:12px;color:rgba(168,184,208,0.65);
                        display:inline-flex;align-items:center;gap:6px;">
                <span style="width:5px;height:5px;border-radius:50%;background:#22c55e;"></span>
                Ready
            </span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# ACTION BAR (visible on desktop & mobile; upload lives here, not hidden away)
# ---------------------------------------------------------------------------
col_attach, col_summary, col_new, col_spacer = st.columns([1.2, 1.2, 1, 2.6], gap="small")

with col_attach:
    if st.button("Attach Document", use_container_width=True, type="primary"):
        st.session_state.show_uploader = not st.session_state.show_uploader
        st.rerun()

active_upload = st.session_state.active_upload
is_document_active = (
    active_upload is not None
    and not (active_upload.name or "").lower().endswith((".jpg", ".jpeg", ".png"))
)

with col_summary:
    if is_document_active:
        if st.button("Summarize Document", use_container_width=True):
            st.session_state.pending_prompt = (
                "Summarize the attached document. Give the key points, main findings, "
                "and any important numbers or dates in clear bullet points."
            )
            st.rerun()

with col_new:
    if st.button("New Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.active_upload = None
        st.session_state.show_uploader = False
        try:
            st.session_state["doc_uploader"] = None
        except Exception:
            pass
        st.rerun()

# Upload panel (opens when "Attach Document" is clicked)
if st.session_state.show_uploader:
    with st.container(border=True):
        st.markdown(
            '<div style="font-size:13px;font-weight:500;color:#e2eaf5;margin-bottom:8px;">'
            "Upload a document or image</div>",
            unsafe_allow_html=True,
        )
        new_upload = st.file_uploader(
            "Upload PDF, DOCX, CSV, XML, JSON, TXT, MD, JPG, PNG",
            type=["pdf", "docx", "csv", "xml", "json", "txt", "md", "jpg", "jpeg", "png"],
            label_visibility="collapsed",
            key="doc_uploader",
        )
        st.caption("PDF, DOCX, CSV, XML, JSON, TXT, MD, JPG, PNG • max 10 MB")
        if new_upload is not None:
            st.session_state.active_upload = new_upload
            active_upload = new_upload

# Active file chip
if active_upload is not None:
    safe_name = html.escape(active_upload.name or "file")
    ext = (
        active_upload.name.rsplit(".", 1)[-1].upper()
        if "." in (active_upload.name or "")
        else "FILE"
    )
    size_kb = round((active_upload.size or 0) / 1024)
    size_str = f"{size_kb} KB" if size_kb < 1024 else f"{round(size_kb / 1024, 1)} MB"
    st.markdown(
        f"""
        <div style="display:flex;align-items:center;justify-content:space-between;
                    background:rgba(77,159,255,0.06);
                    border:1px solid rgba(77,159,255,0.18);
                    border-radius:9px;padding:9px 12px;margin:8px 0 4px;">
            <div style="min-width:0;">
                <div style="font-size:13px;font-weight:500;color:#e2eaf5;
                            white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">
                    {safe_name}
                </div>
                <div style="font-size:11px;color:rgba(168,184,208,0.45);">
                    {ext} &bull; {size_str} &bull; Ready for questions
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("Remove uploaded file", key="remove_upload"):
        st.session_state.active_upload = None
        try:
            st.session_state["doc_uploader"] = None
        except Exception:
            pass
        st.rerun()

# ---------------------------------------------------------------------------
# SIDEBAR (optional drawer: model info + quick actions)
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown(
        """
        <div style="display:flex;align-items:center;gap:10px;margin-bottom:6px;">
            <div style="width:32px;height:32px;background:rgba(77,159,255,0.12);
                        border:1px solid rgba(77,159,255,0.28);border-radius:9px;
                        display:flex;align-items:center;justify-content:center;flex-shrink:0;">
                <svg width="15" height="15" viewBox="0 0 15 15" fill="none">
                    <rect x="1" y="1" width="5.5" height="5.5" rx="1.2" fill="#4d9fff"/>
                    <rect x="8.5" y="1" width="5.5" height="5.5" rx="1.2" fill="#4d9fff"/>
                    <rect x="1" y="8.5" width="5.5" height="5.5" rx="1.2" fill="#4d9fff"/>
                    <rect x="8.5" y="8.5" width="5.5" height="5.5" rx="1.2" fill="#4d9fff" opacity="0.35"/>
                </svg>
            </div>
            <span style="font-size:15px;font-weight:600;color:#e2eaf5;">Albert AI</span>
        </div>
        <div style="font-size:12px;color:rgba(168,184,208,0.45);margin-bottom:18px;line-height:1.5;">
            Chat, research, analyze files, and generate images.
        </div>
        <div style="background:rgba(77,159,255,0.06);
                    border:1px solid rgba(77,159,255,0.12);
                    border-radius:9px;padding:10px 12px;margin-top:10px;">
            <div style="font-size:11px;color:rgba(168,184,208,0.35);margin-bottom:2px;">Model</div>
            <div style="font-size:13px;font-weight:500;color:#a8b8d0;">Groq GPT-OSS 120B</div>
            <div style="font-size:11px;color:rgba(168,184,208,0.35);margin-top:6px;">
                Vision: Llama 4 Scout (image uploads)
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# EMPTY STATE
# ---------------------------------------------------------------------------
if not st.session_state.messages:
    st.markdown(
        """
        <div style="display:flex;flex-direction:column;align-items:center;
                    justify-content:center;padding:56px 16px 36px;text-align:center;">
            <div style="width:56px;height:56px;background:rgba(77,159,255,0.1);
                        border:1px solid rgba(77,159,255,0.25);border-radius:16px;
                        display:flex;align-items:center;justify-content:center;margin-bottom:20px;">
                <svg width="26" height="26" viewBox="0 0 26 26" fill="none">
                    <rect x="2" y="2" width="9" height="9" rx="2.5" fill="#4d9fff"/>
                    <rect x="15" y="2" width="9" height="9" rx="2.5" fill="#4d9fff"/>
                    <rect x="2" y="15" width="9" height="9" rx="2.5" fill="#4d9fff"/>
                    <rect x="15" y="15" width="9" height="9" rx="2.5" fill="#4d9fff" opacity="0.35"/>
                </svg>
            </div>
            <div style="font-size:22px;font-weight:600;color:#e2eaf5;
                        margin-bottom:8px;letter-spacing:-0.02em;">
                How can I help you?
            </div>
            <div style="font-size:13px;color:rgba(168,184,208,0.4);
                        margin-bottom:28px;line-height:1.6;">
                Ask anything &bull; Upload a document &bull; Generate an image
            </div>
            <div style="display:flex;gap:10px;flex-wrap:wrap;justify-content:center;">
                <div style="background:rgba(77,159,255,0.07);border:1px solid rgba(77,159,255,0.18);
                            border-radius:10px;padding:12px 16px;font-size:13px;color:rgba(168,184,208,0.7);">
                    Summarize a document
                </div>
                <div style="background:rgba(77,159,255,0.07);border:1px solid rgba(77,159,255,0.18);
                            border-radius:10px;padding:12px 16px;font-size:13px;color:rgba(168,184,208,0.7);">
                    Research a topic
                </div>
                <div style="background:rgba(77,159,255,0.07);border:1px solid rgba(77,159,255,0.18);
                            border-radius:10px;padding:12px 16px;font-size:13px;color:rgba(168,184,208,0.7);">
                    Generate an image
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# CHAT HISTORY
# ---------------------------------------------------------------------------
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg.get("kind") == "image" and msg.get("image_bytes"):
            st.image(msg["image_bytes"], caption=msg.get("caption", ""), use_container_width=True)
            if msg.get("content"):
                st.caption(msg["content"])
        else:
            st.markdown(msg.get("content", ""))

# ---------------------------------------------------------------------------
# CHAT INPUT (also processes "Summarize Document")
# ---------------------------------------------------------------------------
pending = st.session_state.pop("pending_prompt", None)
prompt = pending or st.chat_input("Ask Albert anything...")

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        if is_image_request(prompt, client):
            result = handle_image_generation(prompt, client)
            if isinstance(result, dict):
                assistant_msg = {
                    "role": "assistant",
                    "content": result.get("text", ""),
                    "kind": "image",
                    "image_bytes": result.get("image_bytes"),
                    "caption": result.get("caption", ""),
                }
            else:
                assistant_msg = {"role": "assistant", "content": str(result)}
        else:
            full_response = handle_text_chat(
                prompt, client, st.session_state.active_upload, st.session_state.messages
            )
            assistant_msg = {"role": "assistant", "content": full_response}

    st.session_state.messages.append(assistant_msg)
