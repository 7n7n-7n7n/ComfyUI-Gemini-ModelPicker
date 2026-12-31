"""Fallback Python node: fetch available model names via API key.

Based on ComfyUI-Yvtou-Gemini (node "ComfyUI-Nanobanana") by yvtouyvtou (MIT License):
https://github.com/yvtouyvtou/ComfyUI-Yvtou-Gemini
"""

from .api import fetch_models, PRESET_MODELS


class GeminiListModels:
    CATEGORY = "api/Gemini"
    OUTPUT_NODE = True
    DESCRIPTION = (
        "基于 yvtouyvtou 的 ComfyUI-Yvtou-Gemini (ComfyUI-Nanobanana) 扩展开发。"
        "原作: https://github.com/yvtouyvtou/ComfyUI-Yvtou-Gemini (MIT License)"
    )

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "base_url": ("STRING", {"default": ""}),
                "api_key": ("STRING", {"default": ""}),
                "auth_mode": (
                    ["auto", "query_key", "bearer", "x_goog_api_key"],
                    {"default": "auto"},
                ),
            }
        }

    RETURN_TYPES = ("STRING", "INT")
    RETURN_NAMES = ("模型列表", "数量")
    FUNCTION = "list_models"

    def list_models(self, base_url, api_key, auth_mode="auto"):
        try:
            models, debug = fetch_models(base_url, api_key, auth_mode)
        except Exception as exc:
            models = list(PRESET_MODELS)
            debug = "Preset fallback: " + str(exc)
            if (api_key or "").strip():
                debug = debug.replace(api_key.strip(), "***")
        print("[GeminiModelPicker]", debug)
        return ("\n".join(models), len(models))


NODE_CLASS_MAPPINGS = {
    "GeminiListModels": GeminiListModels,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "GeminiListModels": "Gemini 模型列表 (API)",
}
