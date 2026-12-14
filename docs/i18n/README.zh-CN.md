# Duetomation (Duet2api) — 项目概览

[English](README.en.md) | [日本語](README.ja.md) | [한국어](README.ko.md) | **简体中文**

本页是项目概览，不是完整翻译。详细命令与当前行为请以链接的主要文档（`README.md`、`API.md`、`OPERATIONS.md`）为准。

Duetomation（Duet2api，韩文别名：`듓동화`、`듓쫀쿠`、`듓2api`）是一个适用于 macOS 和 Linux 的零外部 Python 依赖网关，将 Claude Duet 暴露为本地 OpenAI 兼容 HTTP API、CLI 和 stdio MCP 服务器。

## 主要内容

- **Duet2api 本地 HTTP 网关 (`python3 duet2api.py`)**：在回环地址 `http://127.0.0.1:8087/v1` 提供 `/v1/models`、`/v1/chat/completions` 和 `/v1/responses`，支持 `duet2api` 与 `duetomation` 模型 ID 及按账号隔离的浏览器池。
- **连接器、CLI 与 stdio MCP (`client.py`)**：支持多工作节点连接器调度、本地 stdio MCP 集成，以及按任务授权的受限工作区读取/搜索/编辑/命令执行工具（[WORKSPACE.md](../../WORKSPACE.md)）。

## 开始使用

需要 macOS 或 Linux 上的 Python 3.10+（服务端无需第三方 Python 包），浏览器模式另需 Node.js 22+ 与 Chrome/Chromium。在仓库根目录运行 `python3 duet2api.py` 进行交互式配置，或依次执行 `setup --url "https://claude.ai/duet/chan_YOUR_PRIVATE_CHANNEL"`、`login`、`allow-claude-plan`（在本地终端由所有者显式确认）与 `serve`。本地所有者认证密钥位于 `~/.duetomation/owner.key`。

## 支持范围与限制

- 仅支持 macOS 和 Linux（不支持 Windows）。
- 必须使用**仅本人参与的私有 Duet 频道**（共享频道或存在未发送草稿时拒绝发送），且共享订阅计费开关默认保持关闭，直到所有者在本地终端显式运行 `python3 -B duet2api.py allow-claude-plan` 确认。
- 浏览器模式使用独立隔离配置文件（不会导入个人浏览器 Cookie），且请求仅发送至 Claude Duet。
- 文本回复在完成后以 JSON 或 SSE 返回（非实时逐 token 流式输出）；工具调用、图像输入、token 用量统计和服务端 `previous_response_id` 串联会被提前拒绝。

## 常见问题

### 能否直接使用标准 OpenAI SDK 客户端？

可以。将 `base_url` 设为 `http://127.0.0.1:8087/v1`，使用 `~/.duetomation/owner.key` 中的密钥并指定模型 `duet2api` 或 `duetomation` 即可。`openai` 包仅作客户端侧可选依赖。

### 为什么启动前需要运行 `allow-claude-plan`？

按默认安全策略，共享订阅计费通道处于阻止状态。只有所有者本人在本地终端显式执行 `python3 -B duet2api.py allow-claude-plan` 授权后才会放行；HTTP 请求和连接器工具均无法修改该策略。

## 相关文档

- [README](../../README.md)
- [API contract and client examples](../../API.md)
- [Operations (install, restart, recovery)](../../OPERATIONS.md)
- [Workspace tools and permission levels](../../WORKSPACE.md)
- [Third-party notices](../../THIRD_PARTY_NOTICES.md)
- [License](../../LICENSE)
- [Musemation · Muse2api (뮺동화)](https://github.com/remorser58/Musemation) — Meta Muse 连接项目
- [Dotomation (닷동화)](https://github.com/remorser58/dotomation) — Dots 智能体协作工具
- [Gemination (제미네이션)](https://github.com/remorser58/gemination) — Gemini Web 与本地 MCP 连接器
