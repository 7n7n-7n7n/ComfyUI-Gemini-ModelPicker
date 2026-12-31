"""Shared Gemini-compatible model listing logic.

Based on ComfyUI-Yvtou-Gemini by yvtouyvtou (MIT License):
https://github.com/yvtouyvtou/ComfyUI-Yvtou-Gemini
"""

import json
import requests

PRESET_MODELS = [
    "gemini-2.5-flash-image",
    "gemini-3.1-flash-image-preview",
    "gemini-3.1-flash-lite-image",
    "gemini-3-pro-image",
    "gemini-3-pro-image-preview",
    "gemini-nano-banana-2.1",
    "nano-banana-2",
    "nano-banana-2.1",
    "nano-banana-pro",
    "gemini-nano-banana-3",
    "nano-banana-3",
    "nano-banana-2-1",
]


def normalize_base_url(base_url: str) -> str:
    url = (base_url or "").strip().rstrip("/")
    if not url:
        raise ValueError("base_url is required")
    if not url.startswith(("http://", "https://")):
        raise ValueError("base_url must start with http:// or https://")
    return url


def build_candidates(base_url: str) -> list[str]:
    url = normalize_base_url(base_url)
    out = []
    if url.endswith("/v1beta") or url.endswith("/v1"):
        out.append(url + "/models")
    else:
        out.append(url + "/v1beta/models")
        out.append(url + "/v1/models")
    return out


def auth_variants(api_key: str, auth_mode: str) -> list[tuple[str, dict, str]]:
    """Return (mode, headers, query_suffix) attempts."""
    key = (api_key or "").strip()
    modes = {
        "auto": ["x_goog_api_key", "query_key", "bearer"],
        "x_goog_api_key": ["x_goog_api_key"],
        "query_key": ["query_key"],
        "bearer": ["bearer"],
    }.get(auth_mode, ["x_goog_api_key", "query_key", "bearer"])

    variants = []
    for mode in modes:
        headers = {"Accept": "application/json"}
        suffix = ""
        if mode == "x_goog_api_key":
            headers["x-goog-api-key"] = key
        elif mode == "query_key":
            suffix = "?key=" + requests.utils.quote(key, safe="")
        elif mode == "bearer":
            headers["Authorization"] = "Bearer " + key
        variants.append((mode, headers, suffix))
    return variants


def parse_model_names(payload) -> list[str]:
    names = []
    if isinstance(payload, dict):
        items = payload.get("models") or payload.get("data") or []
    elif isinstance(payload, list):
        items = payload
    else:
        items = []

    for item in items:
        if isinstance(item, str):
            name = item
        elif isinstance(item, dict):
            name = item.get("name") or item.get("id") or item.get("model") or ""
        else:
            continue
        name = str(name).strip()
        if name.startswith("models/"):
            name = name[len("models/"):]
        if name and name not in names:
            names.append(name)
    return names


def fetch_models(base_url: str, api_key: str, auth_mode: str = "auto", timeout: int = 20) -> tuple[list[str], str]:
    """Return (model_names, debug_info). Raises RuntimeError on failure."""
    key = (api_key or "").strip()
    if not key:
        raise ValueError("api_key is required")

    def redact(text: str) -> str:
        return text.replace(key, "***") if key else text

    errors = []
    for url in build_candidates(base_url):
        for mode, headers, suffix in auth_variants(key, auth_mode):
            target = url + suffix
            try:
                resp = requests.get(target, headers=headers, timeout=timeout)
            except requests.exceptions.RequestException as exc:
                errors.append(redact(f"{mode} {target}: {type(exc).__name__}"))
                continue
            if resp.status_code != 200:
                errors.append(redact(f"{mode} {target}: HTTP {resp.status_code}"))
                continue
            try:
                payload = resp.json()
            except ValueError:
                errors.append(redact(f"{mode} {target}: non-JSON response"))
                continue
            names = parse_model_names(payload)
            if names:
                return names, redact(f"{mode} {target} -> {len(names)} models")
            errors.append(redact(f"{mode} {target}: empty model list"))

    raise RuntimeError("Failed to list models. " + " | ".join(errors[-6:]))
