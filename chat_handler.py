import streamlit as st
from utils import extract_text, encode_image, get_web_context

# Number of recent text messages (excluding current prompt) sent to the model.
API_CONTEXT_LIMIT = 10


def _build_text_history(messages: list[dict], limit: int) -> list[dict]:
    """Return the last `limit` plain-text chat messages for model context."""
    cleaned = []
    for msg in messages:
        role = msg.get("role")
        content = msg.get("content")
        if role not in {"user", "assistant"}:
            continue
        if not isinstance(content, str):
            continue
        if not content.strip():
            continue
        if msg.get("kind") == "image":
            if content:
                cleaned.append({"role": role, "content": content})
            continue
        cleaned.append({"role": role, "content": content})
    return cleaned[-limit:]


def handle_text_chat(prompt, client, uploaded_file, messages):
    file_txt, is_img, b64_img = "", False, None

    # --- File processing ---
    if uploaded_file is not None:
        file_type = (getattr(uploaded_file, "type", "") or "").lower()
        file_name = (getattr(uploaded_file, "name", "") or "").lower()
        if file_type.startswith("image") or file_name.endswith((".jpg", ".jpeg", ".png")):
            is_img = True
            b64_img = encode_image(uploaded_file)
        else:
            file_txt = extract_text(uploaded_file)

    # Skip web search when summarizing/answering strictly about an attached document.
    if file_txt:
        web_info = ""
    else:
        with st.status("Researching...", expanded=False):
            web_info = get_web_context(prompt)

    # Use history excluding the just-appended current user message (app appends before calling).
    prior_messages = messages[:-1] if messages else []
    api_history = _build_text_history(prior_messages, API_CONTEXT_LIMIT)

    # --- Append current user message ---
    if is_img and b64_img:
        # Groq vision expects OpenAI-compatible image_url content parts.
        text_part = f"Question: {prompt}"
        if web_info:
            text_part = f"Web context:\n{web_info}\n\n{text_part}"

        api_history.append(
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": text_part},
                    {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64_img}"}},
                ],
            }
        )
        model = "meta-llama/llama-4-scout-17b-16e-instruct"
    else:
        user_message = f"Question: {prompt}"
        if file_txt:
            user_message = (
                "Use ONLY the attached document below to answer. "
                "If the answer is not in the document, say so clearly.\n\n"
                f"Attached document ({getattr(uploaded_file, 'name', 'file')}):\n"
                f"{file_txt}\n\n"
                f"{user_message}"
            )
        elif uploaded_file is not None and not file_txt:
            # Unsupported document or unreadable PDF/image: explain instead of ignoring it.
            user_message = (
                f"The user attached '{getattr(uploaded_file, 'name', 'a file')}' "
                f"but no text could be extracted from it.\n\n{user_message}"
            )
        if web_info:
            user_message = f"Web context:\n{web_info}\n\n{user_message}"
        api_history.append({"role": "user", "content": user_message})
        model = "openai/gpt-oss-120b"

    # --- Stream response ---
    resp_placeholder = st.empty()
    full_response = "Sorry, I ran into an issue. Please try again."

    try:
        stream = client.chat.completions.create(
            model=model,
            messages=api_history,
            stream=True,
            max_tokens=2048,
        )
        full_response = ""
        for chunk in stream:
            delta = chunk.choices[0].delta.content
            if delta:
                full_response += delta
                resp_placeholder.markdown(full_response + "▌")
        if not full_response.strip():
            full_response = "I couldn't generate a response. Please try again."
        resp_placeholder.markdown(full_response)
    except Exception as e:
        resp_placeholder.markdown(full_response)
        st.error(f"Error: {e}")

    return full_response
