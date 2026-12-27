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
html, body,
[data-testid="stApp"],
[data-testid="stAppViewContainer"] {
    background: var(--bg) !important;
    color: var(--text) !important;
    font-family: 'Inter', -apple-system, sans-serif !important;
    font-size: 15px !important;
}
[data-testid="stMain"],
.block-container,
[data-testid="block-container"] {
    background: var(--bg) !important;
    padding: 0 !important;
    max-width: 100% !important;
}
#MainMenu, footer, header,
[data-testid="stToolbar"],
[data-testid="stDecoration"],
[data-testid="stStatusWidget"],
[data-testid="stHeader"],
[data-testid="stAppDeployButton"],
.stAppDeployButton { display: none !important; }

/* Best-effort hide for Streamlit Cloud floating badge/profile (may vary by Streamlit version) */
div[class*="viewerBadge"],
a[class*="viewerBadge"],
section[class*="viewerBadge"],
button[title*="Profile"],
button[aria-label*="Profile"],
[data-testid*="profile"] { display: none !important; }

[data-testid="stSidebarCollapsedControl"] {
    background: var(--bg3) !important;
    border: 1px solid var(--border2) !important;
    border-radius: 10px !important;
    top: 14px !important;
    left: 12px !important;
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

[data-testid="stSidebar"] {
    background: var(--bg2) !important;
    border-right: 1px solid var(--border) !important;
    min-width: 240px !important;
    max-width: 280px !important;
}
[data-testid="stSidebar"] > div:first-child {
    padding: 18px 14px 16px !important;
    display: flex !important;
    flex-direction: column !important;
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
    font-weight: 400 !important;
    padding: 9px 12px !important;
    transition: all 0.15s !important;
    text-align: left !important;
}
[data-testid="stSidebar"] .stButton button:hover {
    background: var(--bg4) !important;
    border-color: var(--border2) !important;
    color: var(--text) !important;
}

[data-testid="stChatMessage"] {
    background: var(--bg3) !important;
    border: 1px solid var(--border) !important;
    border-radius: 14px !important;
    padding: 14px 18px !important;
    margin-bottom: 8px !important;
    max-width: 82% !important;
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

[data-testid="stBottom"],
[data-testid="stChatInput"] {
    background: var(--bg) !important;
    border-top: 1px solid var(--border) !important;
    padding: 12px 18px !important;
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
[data-testid="stDownloadButton"] button:hover { background: var(--bg4) !important; color: var(--text) !important; }

[data-testid="stMarkdownContainer"] p   { color: var(--text)  !important; font-size: 15px !important; line-height: 1.7 !important; }
[data-testid="stMarkdownContainer"] h1  { color: var(--white) !important; font-size: 20px !important; font-weight: 600 !important; }
[data-testid="stMarkdownContainer"] h2  { color: var(--text)  !important; font-size: 17px !important; font-weight: 500 !important; }
[data-testid="stMarkdownContainer"] h3  { color: var(--text2) !important; font-size: 15px !important; font-weight: 500 !important; }
[data-testid="stMarkdownContainer"] li  { color: var(--text)  !important; font-size: 15px !important; margin-bottom: 4px !important; }
[data-testid="stMarkdownContainer"] strong { color: var(--white) !important; font-weight: 500 !important; }
[data-testid="stMarkdownContainer"] a   { color: var(--accent) !important; text-decoration: underline; text-underline-offset: 3px; }
[data-testid="stMarkdownContainer"] code {
    background: var(--bg4) !important;
    color: var(--accent) !important;
    border: 1px solid var(--border2) !important;
    border-radius: 5px !important;
    padding: 2px 7px !important;
    font-size: 13px !important;
}
[data-testid="stFileUploaderDropzone"] {
    background: var(--bg3) !important;
    border: 1px dashed var(--border2) !important;
    border-radius: 10px !important;
}
[data-testid="stFileUploaderDropzone"] * { color: var(--muted) !important; font-size: 12px !important; }
[data-testid="stFileUploaderDropzone"] button {
    background: var(--bg4) !important;
    border: 1px solid var(--border2) !important;
    color: var(--text2) !important;
    border-radius: 7px !important;
    font-size: 12px !important;
}
::-webkit-scrollbar { width: 4px; height: 4px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: var(--bg4); border-radius: 4px; }

@media (max-width: 768px) {
    [data-testid="stChatMessage"] { max-width: 92% !important; padding: 12px 14px !important; }
    [data-testid="stChatInput"] textarea { font-size: 16px !important; }
    [data-testid="stSidebar"] { min-width: 80vw !important; max-width: 85vw !important; }
    [data-testid="stSidebarCollapsedControl"] { width: 44px !important; height: 44px !important; top: 10px !important; left: 8px !important; }
}
</style>
""",
    unsafe_allow_html=True,
)

client = setup_client()

if "messages" not in st.session_state:
    st.session_state.messages = []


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
        # Some models may include punctuation/newlines; be permissive.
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


with st.sidebar:
    st.markdown(
        """
        <div style="display:flex;align-items:center;gap:10px;margin-bottom:6px;">
            <div style="width:32px;height:32px;
                        background:rgba(77,159,255,0.12);
                        border:1px solid rgba(77,159,255,0.28);
                        border-radius:9px;display:flex;
                        align-items:center;justify-content:center;flex-shrink:0;">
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
        """,
        unsafe_allow_html=True,
    )

    # Keep the active uploaded file across "Summarize document" reruns.
    if "active_upload" not in st.session_state:
        st.session_state.active_upload = None

    if st.button("New Chat", use_container_width=True):
        st.session_state.active_upload = None
        st.session_state.messages = []
        st.rerun()

    st.markdown(
        '<div style="height:1px;background:rgba(77,159,255,0.1);margin:14px 0;"></div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<p style="font-size:11px;color:rgba(168,184,208,0.4);letter-spacing:0.09em;text-transform:uppercase;font-weight:500;margin-bottom:8px;">Upload source</p>',
        unsafe_allow_html=True,
    )

    uploaded_file = st.file_uploader(
        "Upload",
        type=["pdf", "docx", "csv", "xml", "json", "txt", "md", "jpg", "jpeg", "png"],
        label_visibility="collapsed",
        key="doc_uploader",
    )
    if uploaded_file:
        ext = uploaded_file.name.rsplit(".", 1)[-1].upper() if "." in uploaded_file.name else "FILE"
        size_kb = round(uploaded_file.size / 1024)
        size_str = f"{size_kb} KB" if size_kb < 1024 else f"{round(size_kb / 1024, 1)} MB"
        st.markdown(
            f"""
            <div style="background:rgba(77,159,255,0.06);
                        border:1px solid rgba(77,159,255,0.18);
                        border-radius:9px;padding:10px 12px;margin-top:8px;">
                <div style="font-size:13px;font-weight:500;color:#e2eaf5;
                            white-space:nowrap;overflow:hidden;
                            text-overflow:ellipsis;margin-bottom:2px;">
                    {uploaded_file.name}
                </div>
                <div style="font-size:11px;color:rgba(168,184,208,0.45);">
                    {ext} • {size_str} • Ready
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Keep uploaded file for follow-up questions even after a rerun.
    if uploaded_file is not None:
        st.session_state.active_upload = uploaded_file
    active_upload = st.session_state.active_upload

    if active_upload is not None:
        name_low = (active_upload.name or "").lower()
        is_image_file = name_low.endswith((".jpg", ".jpeg", ".png"))
        if not is_image_file and st.button("Summarize Document", use_container_width=True):
            st.session_state.pending_prompt = (
                "Summarize the attached document. Give the key points, main findings, "
                "and any important numbers or dates in clear bullet points."
            )
            st.rerun()

    st.markdown(
        """
        <div style="background:rgba(77,159,255,0.06);
                    border:1px solid rgba(77,159,255,0.12);
                    border-radius:9px;padding:10px 12px;margin-top:14px;">
            <div style="font-size:11px;color:rgba(168,184,208,0.35);margin-bottom:2px;">Model</div>
            <div style="font-size:13px;font-weight:500;color:#a8b8d0;">Groq GPT-OSS 120B</div>
            <div style="font-size:11px;color:rgba(168,184,208,0.35);margin-top:6px;">Vision: Llama 4 Scout (when image uploaded)</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# Top bar
st.markdown(
    """
    <div style="display:flex;align-items:center;justify-content:space-between;
                padding:12px 24px 12px 58px;
                border-bottom:1px solid rgba(77,159,255,0.1);
                background:var(--bg);">
        <span style="font-size:14px;font-weight:500;color:#e2eaf5;">Albert AI</span>
        <div style="display:flex;align-items:center;gap:7px;flex-shrink:0;">
            <div style="background:rgba(77,159,255,0.08);
                        border:1px solid rgba(77,159,255,0.18);
                        border-radius:20px;padding:5px 12px;
                        font-size:12px;color:rgba(168,184,208,0.6);
                        display:flex;align-items:center;gap:5px;">
                <div style="width:5px;height:5px;border-radius:50%;background:#22c55e;flex-shrink:0;"></div>
                Ready
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Empty state
if not st.session_state.messages:
    st.markdown(
        """
        <div style="display:flex;flex-direction:column;align-items:center;
                    justify-content:center;padding:64px 24px 40px;text-align:center;">
            <div style="width:56px;height:56px;
                        background:rgba(77,159,255,0.1);
                        border:1px solid rgba(77,159,255,0.25);
                        border-radius:16px;display:flex;
                        align-items:center;justify-content:center;
                        margin-bottom:20px;">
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
                    margin-bottom:32px;line-height:1.6;">
                Ask anything • Upload a document • Generate an image
            </div>
            <div style="display:flex;gap:10px;flex-wrap:wrap;justify-content:center;">
                <div style="background:rgba(77,159,255,0.07);
                            border:1px solid rgba(77,159,255,0.18);
                            border-radius:10px;padding:12px 16px;
                            font-size:13px;color:rgba(168,184,208,0.7);">
                    Summarize a document
                </div>
                <div style="background:rgba(77,159,255,0.07);
                            border:1px solid rgba(77,159,255,0.18);
                            border-radius:10px;padding:12px 16px;
                            font-size:13px;color:rgba(168,184,208,0.7);">
                    Research a topic
                </div>
                <div style="background:rgba(77,159,255,0.07);
                            border:1px solid rgba(77,159,255,0.18);
                            border-radius:10px;padding:12px 16px;
                            font-size:13px;color:rgba(168,184,208,0.7);">
                    Generate an image
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# Render history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg.get("kind") == "image" and msg.get("image_bytes"):
            st.image(msg["image_bytes"], caption=msg.get("caption", ""), use_container_width=True)
            if msg.get("content"):
                st.caption(msg["content"])
        else:
            st.markdown(msg.get("content", ""))

# Chat input (also handles the "Summarize Document" button via pending_prompt)
pending = st.session_state.pop("pending_prompt", None)
prompt = pending or st.chat_input("Ask Albert anything...")

if prompt:
    user_msg = {"role": "user", "content": prompt}
    st.session_state.messages.append(user_msg)

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        if is_image_request(prompt, client):
            result = handle_image_generation(prompt, client)
            # handle_image_generation displays the image and returns dict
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
            full_response = handle_text_chat(prompt, client, active_upload, st.session_state.messages)
            assistant_msg = {"role": "assistant", "content": full_response}

    st.session_state.messages.append(assistant_msg)






