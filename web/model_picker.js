// Based on ComfyUI-Yvtou-Gemini ("ComfyUI-Nanobanana") by yvtouyvtou (MIT License):
// https://github.com/yvtouyvtou/ComfyUI-Yvtou-Gemini
import { app } from "../../scripts/app.js";

const TARGET_CLASSES = ["LinkAPIGeminiImage"];
const TARGET_TYPES = ["ComfyUI-Nanobanana"];

const PRESET_MODELS = [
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
];
const DEFAULT_MODEL = "nano-banana-3";

function getWidget(node, name) {
  return node.widgets ? node.widgets.find((w) => w.name === name) : null;
}

async function requestModels(baseUrl, apiKey, authMode) {
  const res = await fetch("/gemini-model-picker/models", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      base_url: baseUrl,
      api_key: apiKey,
      auth_mode: authMode,
    }),
  });
  const text = await res.text();
  let data = {};
  try {
    data = JSON.parse(text);
  } catch (e) {
    throw new Error("HTTP " + res.status + " (endpoint not available)");
  }
  if (!res.ok) {
    throw new Error(data.error || ("HTTP " + res.status));
  }
  return { models: data.models || [], fallback: !!data.fallback, debug: data.debug || "" };
}

function replaceModelWidget(node, models) {
  const oldWidget = getWidget(node, "model");
  const index = oldWidget ? node.widgets.indexOf(oldWidget) : -1;
  const previous = oldWidget ? oldWidget.value : null;
  const selected = models.includes(previous)
    ? previous
    : models.includes(DEFAULT_MODEL)
      ? DEFAULT_MODEL
      : models[0];

  if (oldWidget) {
    if (typeof oldWidget.onRemoved === "function") {
      oldWidget.onRemoved();
    }
    node.widgets.splice(index, 1);
  }

  const combo = node.addWidget(
    "combo",
    "model",
    selected,
    function () {},
    { values: models, serialize: true }
  );

  const addedAt = node.widgets.indexOf(combo);
  if (addedAt >= 0) {
    node.widgets.splice(addedAt, 1);
    node.widgets.splice(index >= 0 ? index : node.widgets.length, 0, combo);
  }
  return combo;
}

function setupNode(node) {
  if (getWidget(node, "gemini_model_picker_refresh")) {
    return;
  }

  // Turn the free-text model widget into a dropdown immediately on node creation.
  const modelWidget = getWidget(node, "model");
  if (modelWidget && modelWidget.type !== "combo") {
    replaceModelWidget(node, PRESET_MODELS);
  }

  const button = node.addWidget(
    "button",
    "gemini_model_picker_refresh",
    null,
    async function () {
      const baseUrl = (getWidget(node, "base_url")?.value || "").trim();
      const apiKey = (getWidget(node, "api_key")?.value || "").trim();
      const authMode = getWidget(node, "auth_mode")?.value || "auto";

      if (!baseUrl || !apiKey) {
        replaceModelWidget(node, PRESET_MODELS);
        button.name = "已载入 " + PRESET_MODELS.length + " 个预设模型";
        node.graph?.setDirtyCanvas?.(true, true);
        return;
      }

      button.name = "正在拉取模型...";
      node.graph?.setDirtyCanvas?.(true, true);

      try {
        const result = await requestModels(baseUrl, apiKey, authMode);
        const models = result.models;
        if (!models.length) {
          button.name = "未获取到模型";
        } else {
          replaceModelWidget(node, models);
          button.name = result.fallback
            ? "已载入 " + models.length + " 个预设模型"
            : "刷新模型 (" + models.length + " 个)";
          console.log("[GeminiModelPicker]", result.debug, models);
        }
      } catch (err) {
        console.error("[GeminiModelPicker] Failed:", err);
        button.name = "失败: " + (err.message || String(err)).slice(0, 40);
      }

      node.graph?.setDirtyCanvas?.(true, true);
    },
    { serialize: false }
  );

  button.name = "刷新模型";

  // Credit line at the bottom of the node, linking to the original author.
  if (!getWidget(node, "gemini_model_picker_credit")) {
    const credit = node.addWidget(
      "button",
      "gemini_model_picker_credit",
      null,
      function () {
        window.open("https://github.com/yvtouyvtou/ComfyUI-Yvtou-Gemini", "_blank");
      },
      { serialize: false }
    );
    credit.name = "原作者: yvtouyvtou · ComfyUI-Yvtou-Gemini";
  }

  node.graph?.setDirtyCanvas?.(true, true);
}

app.registerExtension({
  name: "ComfyUI.GeminiModelPicker",

  async nodeCreated(node) {
    const isTarget =
      TARGET_CLASSES.includes(node.comfyClass) || TARGET_TYPES.includes(node.type);
    if (!isTarget) {
      return;
    }

    if (getWidget(node, "model")) {
      setupNode(node);
      return;
    }

    // Some frontend builds create widgets after nodeCreated; retry a few ticks.
    let tries = 0;
    const timer = setInterval(() => {
      tries += 1;
      if (getWidget(node, "model")) {
        clearInterval(timer);
        setupNode(node);
      } else if (tries > 20) {
        clearInterval(timer);
        console.warn("[GeminiModelPicker] model widget not found on", node.comfyClass);
      }
    }, 50);
  },
});
