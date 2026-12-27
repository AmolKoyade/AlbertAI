import base64
import hashlib
import os
import time
import urllib.parse
from io import BytesIO

import requests
import streamlit as st
from PIL import Image


FETCH_TIMEOUT = 90


def _enhance_prompt(raw_prompt: str, client) -> str:
    """Use Groq to rewrite the prompt into a clearer image prompt."""
    enhance_cmd = (
        f"Rewrite as a vivid, detailed image generation prompt for: '{raw_prompt}'. "
        "Include subject, style, lighting, mood, and composition. "
        "MAXIMUM 30 words. Return only the prompt."
    )
    try:
        resp = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": enhance_cmd}],
            temperature=0.4,
            max_tokens=70,
        )
        enhanced = (resp.choices[0].message.content or "").strip().strip('"')
        return enhanced or raw_prompt
    except Exception:
        return raw_prompt


def _get_hf_token() -> str:
    token = os.environ.get("HF_TOKEN", "")
    if not token:
        try:
            token = st.secrets.get("HF_TOKEN", "")
        except Exception:
            token = ""
    return str(token).strip()


def _get_seed(art_prompt: str) -> int:
    return int(hashlib.md5(art_prompt.lower().encode("utf-8")).hexdigest(), 16) % 999999


def _image_from_bytes(content: bytes) -> Image.Image | None:
    try:
        img = Image.open(BytesIO(content))
        img.load()
        return img
    except Exception:
        return None


def _try_huggingface(art_prompt: str, seed: int) -> Image.Image | None:
    """Try Hugging Face Inference API (requires HF_TOKEN for reliability)."""
    token = _get_hf_token()
    if not token:
        return None

    headers = {"Authorization": f"Bearer {token}"}
    payload = {
        "inputs": art_prompt,
        "parameters": {"seed": seed, "num_inference_steps": 25},
    }
    models = [
        "stabilityai/stable-diffusion-xl-base-1.0",
        "stabilityai/stable-diffusion-2-1",
        "runwayml/stable-diffusion-v1-5",
    ]

    for model in models:
        url = f"https://api-inference.huggingface.co/models/{model}"
        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=FETCH_TIMEOUT)
            if resp.status_code == 503:
                # Model loading; wait briefly then retry once.
                wait = 20
                try:
                    wait = min(int(resp.json().get("estimated_time", 20)), 30)
                except Exception:
                    pass
                time.sleep(wait)
                resp = requests.post(url, headers=headers, json=payload, timeout=FETCH_TIMEOUT)

            if resp.status_code == 200 and resp.content:
                img = _image_from_bytes(resp.content)
                if img is not None:
                    return img
        except Exception:
            continue
    return None


def _try_stable_horde(art_prompt: str, seed: int) -> Image.Image | None:
    """Try Stable Horde anonymous community generation."""
    try:
        headers = {"apikey": "0000000000", "Content-Type": "application/json"}
        payload = {
            "prompt": art_prompt,
            "params": {
                "seed": str(seed),
                "steps": 25,
                "width": 512,
                "height": 512,
                "cfg_scale": 7.5,
                "sampler_name": "k_euler",
            },
            "models": ["stable_diffusion"],
            "r2": False,
            "nsfw": False,
            "censor_nsfw": True,
        }
        submit = requests.post(
            "https://stablehorde.net/api/v2/generate/async",
            headers=headers,
            json=payload,
            timeout=30,
        )
        if submit.status_code != 202:
            return None

        job_id = submit.json().get("id")
        if not job_id:
            return None

        # Poll for completion (up to ~90s).
        for _ in range(18):
            time.sleep(5)
            check = requests.get(
                f"https://stablehorde.net/api/v2/generate/check/{job_id}",
                headers={"apikey": "0000000000"},
                timeout=15,
            )
            if check.status_code != 200:
                continue
            data = check.json()
            if data.get("faulted"):
                return None
            if data.get("done"):
                break

        result = requests.get(
            f"https://stablehorde.net/api/v2/generate/status/{job_id}",
            headers={"apikey": "0000000000"},
            timeout=20,
        )
        if result.status_code != 200:
            return None
        generations = result.json().get("generations", [])
        if not generations:
            return None

        img_b64 = generations[0].get("img")
        if not img_b64:
            return None
        # Stable Horde may return base64 or URL depending on settings/model.
        if str(img_b64).startswith("http"):
            img_resp = requests.get(img_b64, timeout=FETCH_TIMEOUT)
            if img_resp.status_code != 200:
                return None
            return _image_from_bytes(img_resp.content)
        return _image_from_bytes(base64.b64decode(img_b64))
    except Exception:
        return None


def _try_pollinations(art_prompt: str, seed: int) -> Image.Image | None:
    """Fallback to Pollinations image endpoint."""
    try:
        encoded = urllib.parse.quote(art_prompt, safe="")
        urls = [
            f"https://image.pollinations.ai/prompt/{encoded}?width=1024&height=1024&nologo=true&seed={seed}",
            f"https://image.pollinations.ai/prompt/{encoded}?width=768&height=768&nologo=true&seed={seed}",
        ]
        for url in urls:
            resp = requests.get(url, timeout=FETCH_TIMEOUT)
            content_type = resp.headers.get("Content-Type", "")
            if resp.status_code == 200 and "image" in content_type:
                img = _image_from_bytes(resp.content)
                if img is not None:
                    return img
        return None
    except Exception:
        return None


def handle_image_generation(prompt: str, client):
    """Generate an image and return a dict with image bytes for chat history."""
    with st.status("Crafting your image prompt...", expanded=False) as status:
        art_prompt = _enhance_prompt(prompt, client)
        status.update(label="Prompt ready", state="complete")

    seed = _get_seed(art_prompt)
    img = None

    with st.status("Generating your image...", expanded=True) as status:
        st.caption(f"Prompt: {art_prompt}")

        st.caption("Trying Hugging Face...")
        img = _try_huggingface(art_prompt, seed)

        if img is None:
            st.caption("Trying Stable Horde (free community GPUs)...")
            img = _try_stable_horde(art_prompt, seed)

        if img is None:
            st.caption("Trying Pollinations fallback...")
            img = _try_pollinations(art_prompt, seed)

        if img is None:
            status.update(label="Image generation failed", state="error")
            msg = (
                f"Image generation failed for: {art_prompt}\n\n"
                "Tips:\n"
                "- Add `HF_TOKEN` in secrets for more reliable generation.\n"
                "- Try again in a moment (free image providers can be busy)."
            )
            st.error(msg)
            return {"text": msg, "image_bytes": None, "caption": art_prompt}

        status.update(label="Image ready!", state="complete")

    buf = BytesIO()
    img.save(buf, format="PNG")
    img_bytes = buf.getvalue()

    st.image(img_bytes, caption=art_prompt, use_container_width=True)
    st.download_button(
        label="Download Image",
        data=img_bytes,
        file_name=f"albert_{seed}.png",
        mime="image/png",
        use_container_width=True,
    )

    return {
        "text": f"Generated image: {art_prompt}",
        "image_bytes": img_bytes,
        "caption": art_prompt,
    }
