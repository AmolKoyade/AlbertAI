import streamlit as st

from utils import extract_text, encode_image, get_web_context, is_image_upload

# Keep enough history for long conversations (Groq models support 131K tokens).
API_CONTEXT_LIMIT = 80
MAX_HISTORY_CHARS = 80000
ERROR_PLACEHOLDER = "Sorry, I ran into an issue. Please try again."
TEXT_MODEL = "openai/gpt-oss-120b"
# Groq retired meta-llama/llama-4-scout-17b-16e-instruct on 2026-07-17.
# qwen/qwen3.8-27b is Groq's current multimodal (vision + text) model.
VISION_MODELS = ["qwen/qwen3.8-27b", "qwen/qwen3.6-27b"]
SYSTEM_PROMPT = {
    "role": "system",
    "content": (
        "You are Albert AI, a helpful assistant. You receive the conversation "
        "history with each request. When the user asks about something they said "
        "earlier in this chat (such as their first question), answer from the "
        "actual history and quote or refer to their earlier message accurately. "
        "If it is genuinely not in the provided history, say so."
    ),
}


def _build_text_history(messages: list[dict], limit: int = API_CONTEXT_LIMIT) -> list[dict]:
    """Return up to `limit` plain-text chat messages for model context."""
    cleaned = []
    for msg in messages:
        role = msg.get("role")
        content = msg.get("content")
        if role not in {"user", "assistant"}:
            continue
        if not isinstance(content, str):
            continue
        content = content.strip()
        if not content or content == ERROR_PLACEHOLDER:
            continue
        if msg.get("kind") == "image" and not content:
            continue
        cleaned.append({"role": role, "content": content})

    cleaned = cleaned[-limit:]

    # Safety trim for unusually long histories; normally never hit with 80 messages.
    total_chars = sum(len(m["content"]) for m in cleaned)
    while len(cleaned) > 2 and total_chars > MAX_HISTORY_CHARS:
        removed = cleaned.pop(0)
        total_chars -= len(removed["content"])

    return [SYSTEM_PROMPT] + cleaned


def _is_model_not_found(error: Exception) -> bool:
    text = str(error).lower()
    return (
        "model_not_found" in text
        or "does not exist" in text
        or "do not have access to it" in text
        or "404" in text
    )


def _stream_reply(client, model: str, api_history: list[dict], resp_placeholder):
    """Stream a completion; return the full text or raise the API exception."""
    stream = client.chat.completions.create(
        model=model,
        messages=api_history,
        stream=True,
        max_completion_tokens=4096,
    )
    full_response = ""
    for chunk in stream:
        choices = getattr(chunk, "choices", None) or []
        if not choices:
            continue
        delta = choices[0].delta
        content = getattr(delta, "content", None) if delta else None
        if content:
            full_response += content
            resp_placeholder.markdown(full_response + "▌")
    if not full_response.strip():
        raise ValueError("Empty response from model")
    resp_placeholder.markdown(full_response)
    return full_response


def handle_text_chat(prompt, client, uploaded_file, messages):
    file_txt, is_img, b64_img = "", False, None

    # --- File processing ---
    if uploaded_file is not None:
        if is_image_upload(uploaded_file):
            is_img = True
            b64_img = encode_image(uploaded_file)
        else:
            file_txt = extract_text(uploaded_file)

    # Skip web search when answering about an attached file or image.
    web_info = ""
    if uploaded_file is None:
        with st.status("Researching...", expanded=False):
            web_info = get_web_context(prompt)

    # Use history excluding the just-appended current user message (app appends before calling).
    prior_messages = messages[:-1] if messages else []
    api_history = _build_text_history(prior_messages, API_CONTEXT_LIMIT)

    resp_placeholder = st.empty()
    full_response = "Sorry, I ran into an issue. Please try again."

    if is_img and b64_img:
        text_part = f"Question: {prompt}"
        if web_info:
            text_part = f"Web context:\n{web_info}\n\n{text_part}"

        vision_history = api_history + [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": text_part},
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:image/jpeg;base64,{b64_img}"},
                    },
                ],
            }
        ]

        last_error = None
        for model in VISION_MODELS:
            try:
                full_response = _stream_reply(client, model, vision_history, resp_placeholder)
                return full_response
            except Exception as e:
                last_error = e
                if not _is_model_not_found(e):
                    break

        # All vision models unavailable: fall back to text chat instead of breaking
        # the entire conversation for this and every subsequent message.
        st.warning(
            "Image analysis is temporarily unavailable on this Groq account "
            f"({last_error}). I answered without the image."
        )
        fallback_history = api_history + [{"role": "user", "content": prompt}]
        try:
            full_response = _stream_reply(client, TEXT_MODEL, fallback_history, resp_placeholder)
        except Exception as e:
            resp_placeholder.markdown(full_response)
            st.error(f"Error: {e}")
        return full_response

    # --- Text / document chat ---
    user_message = f"Question: {prompt}"
    if file_txt:
        user_message = (
            "Use the attached document below (and the conversation history when "
            "the user asks about earlier messages) to answer. "
            "For questions about the document's contents, use ONLY the document "
            "and say clearly if the answer is not in it.\n\n"
            f"Attached document ({getattr(uploaded_file, 'name', 'file')}):\n"
            f"{file_txt}\n\n"
            f"{user_message}"
        )
    elif uploaded_file is not None and not file_txt:
        user_message = (
            f"The user attached '{getattr(uploaded_file, 'name', 'a file')}' "
            f"but no text could be extracted from it.\n\n{user_message}"
        )
    if web_info:
        user_message = f"Web context:\n{web_info}\n\n{user_message}"
    api_history.append({"role": "user", "content": user_message})

    try:
        full_response = _stream_reply(client, TEXT_MODEL, api_history, resp_placeholder)
    except Exception as e:
        resp_placeholder.markdown(full_response)
        st.error(f"Error: {e}")

    return full_response
