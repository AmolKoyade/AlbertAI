import html

import streamlit as st

from chat_handler import handle_text_chat
from config import setup_client
from image_handler import handle_image_generation
from utils import is_image_upload

st.set_page_config(
    page_title="Albert AI",
    page_icon="A",
    layout="wide",
    initial_sidebar_state="collapsed",
    menu_items={
        "Get Help": None,
        "Report a bug": None,
        "About": None,
    },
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
[data-testid="stMain"],
[data-testid="stAppScrollToBottomContainer"] {
    background: var(--bg) !important;
    color: var(--text) !important;
    font-family: 'Inter', -apple-system, sans-serif !important;
    font-size: 15px !important;
    margin: 0 !important;
    padding: 0 !important;
    width: 100% !important;
    max-width: 100% !important;
    min-width: 0 !important;
}

/* Symmetrical, centered chat column on desktop; full width on mobile */
[data-testid="stMain"] {
    display: flex !important;
    flex-direction: column !important;
    align-items: center !important;
}
[data-testid="stMainBlockContainer"],
.block-container,
[data-testid="stBottom"],
[data-testid="stBottomBlockContainer"] {
    background: var(--bg) !important;
    width: 100% !important;
    max-width: 920px !important;
    min-width: 0 !important;
    margin: 0 auto !important;
    padding: 0 20px !important;
    box-sizing: border-box !important;
}
[data-testid="stMainBlockContainer"],
.block-container { padding-top: 8px !important; padding-bottom: 28px !important; }
[data-testid="stBottom"],
[data-testid="stBottomBlockContainer"] {
    border-top: 1px solid var(--border) !important;
    padding-top: 10px !important;
    padding-bottom: 12px !important;
}

/* Hide ALL Streamlit chrome, sidebar, toggle and logos */
#MainMenu, footer, header,
[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="stDecoration"],
[data-testid="stStatusWidget"],
[data-testid="stAppDeployButton"],
.stAppDeployButton,
[data-testid="stLogo"],
[data-testid="stHeaderLogo"],
[data-testid="stSidebar"],
[data-testid="stExpandSidebarButton"],
[data-testid="stCollapseSidebarButton"],
[data-testid="stSidebarCollapsedControl"],
[data-testid="stSidebarContent"],
section[data-testid="stSidebar"] { display: none !important; }

/* Best-effort hide for Streamlit Cloud floating badge/profile */
div[class*="viewerBadge"],
a[class*="viewerBadge"],
section[class*="viewerBadge"],
[class*="streamlit-badge"],
[class*="manage-app"],
button[title*="Profile"],
button[aria-label*="Profile"],
[data-testid*="profile"],
a[href*="streamlit.io"] { display: none !important; }

/* Buttons */
[data-testid="stMain"] .stButton button,
[data-testid="stBottom"] .stButton button {
    background: var(--bg3) !important;
    color: var(--text2) !important;
    border: 1px solid var(--border2) !important;
    border-radius: 9px !important;
    font-size: 13px !important;
    font-weight: 500 !important;
    font-family: 'Inter', sans-serif !important;
    padding: 7px 12px !important;
    transition: all 0.15s !important;
}
[data-testid="stMain"] .stButton button:hover,
[data-testid="stBottom"] .stButton button:hover {
    background: var(--bg4) !important;
    color: var(--text) !important;
    border-color: var(--accent) !important;
}
[data-testid="stMain"] .stButton button[kind="primary"] {
    background: var(--accent) !important;
    color: var(--white) !important;
    border-color: var(--accent) !important;
}
[data-testid="stMain"] .stButton button[kind="primary"]:hover { opacity: 0.9 !important; }

/* Chat messages */
[data-testid="stChatMessage"] {
    background: var(--bg3) !important;
    border: 1px solid var(--border) !important;
    border-radius: 14px !important;
    padding: 12px 16px !important;
    margin-bottom: 10px !important;
    max-width: 88% !important;
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
    background: var(--bg4) !important;
    border-color: var(--border2) !important;
    margin-left: auto !important;
    border-radius: 14px 4px 14px 14px !important;
}
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"]) {
    margin-right: auto !important;
    border-radius: 4px 14px 14px 14px !important;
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

/* Chat input with built-in paperclip */
[data-testid="stChatInput"] { max-width: 100% !important; }
[data-testid="stChatInput"] textarea,
[data-testid="stChatInput"] [contenteditable] {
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
[data-testid="stChatInputFileUploadButton"] {
    background: transparent !important;
    border: none !important;
}
[data-testid="stChatInputFileUploadButton"] button,
[data-testid="stChatInputAttachFileButton"] {
    background: transparent !important;
    border: none !important;
    color: var(--text2) !important;
    padding: 6px !important;
}
[data-testid="stChatInputFileUploadButton"] button:hover { color: var(--accent) !important; }
[data-testid="stChatInputFileList"],
[data-testid="stChatInputFileList"] * {
    color: var(--text2) !important;
}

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

::-webkit-scrollbar { width: 4px; height: 4px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: var(--bg4); border-radius: 4px; }

@media (max-width: 768px) {
    [data-testid="stMainBlockContainer"],
    .block-container,
    [data-testid="stBottom"],
    [data-testid="stBottomBlockContainer"] { padding-left: 12px !important; padding-right: 12px !important; }
    [data-testid="stChatMessage"] { max-width: 96% !important; padding: 11px 13px !important; }
    [data-testid="stChatInput"] textarea { font-size: 16px !important; }
    .topbar { padding: 10px 0 !important; }
}
</style>
""",
    unsafe_allow_html=True,
)

client = setup_client()

for key, default in {
    "messages": [],
    "active_upload": None,
    "pending_prompt": None,
    "input_gen": 0,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

# Clear any leftover image from an older session/code so it cannot be reused
# on unrelated follow-up messages.
if (
    is_image_upload(st.session_state.active_upload)
    and st.session_state.messages
):
    st.session_state.active_upload = None

MAX_UPLOAD_BYTES = 20 * 1024 * 1024
SUMMARY_PROMPT = (
    "Summarize the attached document. Give the key points, main findings, "
    "and any important numbers or dates in clear bullet points."
)
IMAGE_PROMPT = "What's in this image? Describe it in detail."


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


def run_prompt(prompt: str, upload=None, attachment_note: str = ""):
    """Display user message, generate assistant reply, store both in history."""
    visible_prompt = f"{attachment_note}\n\n{prompt}" if attachment_note else prompt
    st.session_state.messages.append({"role": "user", "content": visible_prompt})
    with st.chat_message("user"):
        st.markdown(visible_prompt)

    with st.chat_message("assistant"):
        if upload is None and is_image_request(prompt, client):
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
                prompt, client, upload, st.session_state.messages
            )
            assistant_msg = {"role": "assistant", "content": full_response}

    st.session_state.messages.append(assistant_msg)

    # Images are one-shot: clear after answering so normal follow-up chat uses
    # the text model instead of repeatedly re-sending the image to vision.
    if is_image_upload(upload):
        st.session_state.active_upload = None


# ---------------------------------------------------------------------------
# TOP BAR
# ---------------------------------------------------------------------------
top_left, top_right = st.columns([3, 1], vertical_alignment="center")
with top_left:
    st.markdown(
        """
        <div style="display:flex;align-items:center;gap:10px;padding:4px 0;">
            <div style="width:30px;height:30px;background:rgba(77,159,255,0.12);
                        border:1px solid rgba(77,159,255,0.28);border-radius:9px;
                        display:flex;align-items:center;justify-content:center;flex-shrink:0;">
                <svg width="15" height="15" viewBox="0 0 15 15" fill="none">
                    <rect x="1" y="1" width="5.5" height="5.5" rx="1.2" fill="#4d9fff"/>
                    <rect x="8.5" y="1" width="5.5" height="5.5" rx="1.2" fill="#4d9fff"/>
                    <rect x="1" y="8.5" width="5.5" height="5.5" rx="1.2" fill="#4d9fff"/>
                    <rect x="8.5" y="8.5" width="5.5" height="5.5" rx="1.2" fill="#4d9fff" opacity="0.35"/>
                </svg>
            </div>
            <span style="font-size:16px;font-weight:600;color:#e2eaf5;">Albert AI</span>
            <span style="width:6px;height:6px;border-radius:50%;background:#22c55e;"></span>
        </div>
        """,
        unsafe_allow_html=True,
    )
with top_right:
    if st.button("New Chat", use_container_width=True, key="new_chat_btn"):
        st.session_state.messages = []
        st.session_state.active_upload = None
        st.session_state.pending_prompt = None
        st.session_state.input_gen += 1  # remount chat input to clear its file state
        st.rerun()

# ---------------------------------------------------------------------------
# ACTIVE FILE CHIP (with Summarize / Remove)
# ---------------------------------------------------------------------------
active_upload = st.session_state.active_upload
if active_upload is not None:
    safe_name = html.escape(active_upload.name or "file")
    ext = (
        (active_upload.name or "").rsplit(".", 1)[-1].upper()
        if "." in (active_upload.name or "")
        else "FILE"
    )
    size_kb = round((active_upload.size or 0) / 1024)
    size_str = f"{size_kb} KB" if size_kb < 1024 else f"{round(size_kb / 1024, 1)} MB"
    is_image_file = is_image_upload(active_upload)

    st.markdown(
        f"""
        <div style="display:flex;align-items:center;justify-content:space-between;
                    background:rgba(77,159,255,0.06);
                    border:1px solid rgba(77,159,255,0.18);
                    border-radius:10px;padding:9px 12px;margin:6px 0 10px;">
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
    chip_left, chip_right, _ = st.columns([1, 1, 1.6], gap="small")
    if not is_image_file:
        with chip_left:
            if st.button("Summarize", use_container_width=True, key="summarize_btn"):
                st.session_state.pending_prompt = SUMMARY_PROMPT
                st.rerun()
    with chip_right:
        if st.button("Remove file", use_container_width=True, key="remove_upload"):
            st.session_state.active_upload = None
            st.session_state.input_gen += 1  # remount chat input to clear its file state
            st.rerun()

# ---------------------------------------------------------------------------
# EMPTY STATE
# ---------------------------------------------------------------------------
if not st.session_state.messages:
    st.markdown(
        """
        <div style="display:flex;flex-direction:column;align-items:center;
                    justify-content:center;padding:56px 12px 32px;text-align:center;">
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
                        margin-bottom:26px;line-height:1.6;">
                Ask anything &bull; Tap the paperclip to attach a document &bull; Generate an image
            </div>
            <div style="display:flex;gap:10px;flex-wrap:wrap;justify-content:center;">
                <div style="background:rgba(77,159,255,0.07);border:1px solid rgba(77,159,255,0.18);
                            border-radius:10px;padding:11px 14px;font-size:13px;color:rgba(168,184,208,0.7);">
                    Summarize a document
                </div>
                <div style="background:rgba(77,159,255,0.07);border:1px solid rgba(77,159,255,0.18);
                            border-radius:10px;padding:11px 14px;font-size:13px;color:rgba(168,184,208,0.7);">
                    Research a topic
                </div>
                <div style="background:rgba(77,159,255,0.07);border:1px solid rgba(77,159,255,0.18);
                            border-radius:10px;padding:11px 14px;font-size:13px;color:rgba(168,184,208,0.7);">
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
# CHAT INPUT (paperclip attachment built into the search bar)
# ---------------------------------------------------------------------------
pending = st.session_state.pop("pending_prompt", None)
if pending:
    run_prompt(pending, st.session_state.active_upload)
    st.session_state.input_gen += 1
    st.rerun()
else:
    # Dynamic key remounts the widget so a submitted/removed file is never left
    # stuck in Streamlit's internal chat-input file state.
    chat_value = st.chat_input(
        "Ask Albert anything...",
        accept_file=True,
        max_upload_size=MAX_UPLOAD_BYTES,
        key=f"albert_chat_input_{st.session_state.input_gen}",
    )
    if chat_value:
        prompt_text = getattr(chat_value, "text", "") or ""
        files = getattr(chat_value, "files", []) or []
        # Ignore DeletedFile entries (user removed an attachment before sending).
        new_upload = next(
            (f for f in files if hasattr(f, "name") and hasattr(f, "getvalue")), None
        )
        if new_upload is not None:
            st.session_state.active_upload = new_upload

        note = ""
        if new_upload is not None:
            note = f"📎 *{html.escape(new_upload.name or 'attachment')}*"
            if not prompt_text.strip():
                prompt_text = (
                    IMAGE_PROMPT if is_image_upload(new_upload) else SUMMARY_PROMPT
                )

        if prompt_text.strip():
            run_prompt(prompt_text.strip(), st.session_state.active_upload, note)
            st.session_state.input_gen += 1
            st.rerun()
