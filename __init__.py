"""ComfyUI-Gemini-ModelPicker: model dropdown for ComfyUI-Nanobanana.

Based on ComfyUI-Yvtou-Gemini (node "ComfyUI-Nanobanana") by yvtouyvtou:
https://github.com/yvtouyvtou/ComfyUI-Yvtou-Gemini (MIT License).
This is an independent companion plugin; upstream code is not modified.
"""

import asyncio
from aiohttp import web
from server import PromptServer

from .api import fetch_models, PRESET_MODELS

WEB_DIRECTORY = "./web"


async def list_models_route(request):
    try:
        body = await request.json()
    except Exception:
        return web.json_response({"error": "Invalid JSON body", "models": []}, status=400)

    base_url = str(body.get("base_url") or "").strip()
    api_key = str(body.get("api_key") or "").strip()
    auth_mode = str(body.get("auth_mode") or "auto").strip()

    try:
        models, debug = await asyncio.to_thread(fetch_models, base_url, api_key, auth_mode)
        fallback = False
    except Exception as exc:
        msg = str(exc)
        if api_key:
            msg = msg.replace(api_key, "***")
        models = list(PRESET_MODELS)
        debug = "Preset fallback: " + msg
        fallback = True

    return web.json_response({"models": models, "debug": debug, "fallback": fallback})


try:
    PromptServer.instance.routes.post("/gemini-model-picker/models")(list_models_route)
except Exception:
    try:
        PromptServer.instance.app.router.add_post("/gemini-model-picker/models", list_models_route)
    except Exception as exc:
        print("[GeminiModelPicker] Failed to register route:", exc)

from .nodes import NODE_CLASS_MAPPINGS, NODE_DISPLAY_NAME_MAPPINGS

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY"]
