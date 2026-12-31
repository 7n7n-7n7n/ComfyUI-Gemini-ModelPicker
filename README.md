# ComfyUI-Gemini-ModelPicker

给 `ComfyUI-Nanobanana`（`ComfyUI-Yvtou-Gemini`）节点补上**模型下拉框**和**「刷新模型」按钮**，不再手填模型名。

> **致谢 / 原作者**
>
> 本插件是独立附加组件，**基于 [yvtouyvtou](https://github.com/yvtouyvtou) 的原作 [ComfyUI-Yvtou-Gemini](https://github.com/yvtouyvtou/ComfyUI-Yvtou-Gemini)（节点显示名 `ComfyUI-Nanobanana`）扩展开发**，未修改原插件代码。
> 原作协议：MIT License，Copyright (c) 2026 yvtouyvtou。详见 [LICENSE](LICENSE)。
> 使用前请先安装原插件，否则本插件没有作用对象。

## 解决什么问题

`ComfyUI-Nanobanana` 的 `model` 是自由文本框，填错就报：

```
Model 'gemini-3.1-flash-image' is not available for this group.
```

本插件不改动原插件，独立挂载：

- 新建 `ComfyUI-Nanobanana` 节点时，自动把 `model` 文本框替换为下拉框，默认选中 `nano-banana-3`。
- 节点上多出「刷新模型」按钮：填好 `base_url` 和 `api_key` 后点击，尝试从接口实时拉取模型列表；失败则回退到 12 个常用预设模型，按钮不会报错卡死。
- 节点底部标注原作者信息，点击可跳转到原作仓库。
- 额外提供纯 Python 兜底节点 `Gemini 模型列表 (API)`，不依赖前端也能输出可用模型清单。

## 安装

前提：已安装 `ComfyUI-Yvtou-Gemini`（`ComfyUI-Nanobanana`）。

**方式一：ComfyUI Manager**

`Install via Git URL` → 填入本仓库地址 → 重启 ComfyUI。

**方式二：手动**

```bash
cd <ComfyUI>/custom_nodes
git clone <本仓库地址>
```

重启 ComfyUI，然后在浏览器按 `Ctrl + F5` 强制刷新（清前端缓存）。

## 使用

1. 添加 `ComfyUI-Nanobanana` 节点，`model` 已是下拉框，先选一个模型。
2. 填 `base_url`（Gemini 兼容中转站根地址，例如 `https://your-provider.example.com`）和 `api_key`。
3. 可选：点「刷新模型」尝试从 `/v1beta/models` 或 `/v1/models` 拉取实时列表。中转站若不开放列表接口，会自动载入内置 12 个预设模型。
4. 鉴权方式可在 `auth_mode` 选择 `auto`（依次尝试 `x-goog-api-key`、`?key=`、`Bearer`）、`query_key`、`bearer`、`x_goog_api_key`。

### 预设模型

```
gemini-2.5-flash-image
gemini-3.1-flash-image-preview
gemini-3.1-flash-lite-image
gemini-3-pro-image
gemini-3-pro-image-preview
gemini-nano-banana-2.1
nano-banana-2
nano-banana-2.1
nano-banana-pro
gemini-nano-banana-3
nano-banana-3
nano-banana-2-1
```

预设仅作兜底，具体可用模型以你的服务商为准。

## 兼容性与安全

- 已在 ComfyUI 0.42.1 验证（`server.PromptServer.instance` 路由注册）。
- 依赖：`requests>=2.28.0`（原插件已带）、`aiohttp`（ComfyUI 自带）。
- 不会把 `api_key` 写入仓库或 workflow JSON；拉取失败的错误信息会自动对 key 脱敏。
- 提醒：不要把填了 `api_key` 的 workflow JSON 公开分享。

## License

MIT，见 [LICENSE](LICENSE)。本插件保留上游 `ComfyUI-Yvtou-Gemini` 的 MIT 版权声明。
