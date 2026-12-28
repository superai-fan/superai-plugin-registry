# SuperAI Plugin Registry / SuperAI 开放插件注册中心

[![License: MIT](https://img.shields.io/badge/License-MIT-black.svg?style=flat-square)](./LICENSE)
[![Zero-Trust CI](https://img.shields.io/badge/CI-Zero--Trust%20Validated-111111.svg?style=flat-square)](./.github/workflows/ci-validate.yml)
[![Schema: Draft 2020-12](https://img.shields.io/badge/JSON%20Schema-Draft%202020--12-222222.svg?style=flat-square)](./schema/superai-plugin.schema.json)
[![Website](https://img.shields.io/badge/Website-superai.fan-000000.svg?style=flat-square)](https://superai.fan)

Official open-source index, JSON Schema specification, and zero-trust validation gate for **SuperAI**, **MCP**, **SKILL.md**, and **DSH-Compatible** plugins.

**SuperAI** 官方开源插件注册中心，提供统一的 `superai-plugin.json` 清单规范、两步式动态云端工具路由协议以及全自动零信任 CI 安全门禁。

---

## 1. SuperAI Plugin Manifest v2 (`superai-plugin.json` · 23 Official Categories)

Every plugin entry in [`registry/registry.json`](./registry/registry.json) conforms to [`schema/superai-plugin.schema.json`](./schema/superai-plugin.schema.json) (JSON Schema Draft 2020-12) and links directly to its verified open-source repository under `https://github.com/superai-fan/`:

```json
{
  "id": "superai-01",
  "slug": "moneyprinter-turbo",
  "name_en": "SuperAI ClipForge (MoneyPrinter Turbo)",
  "name_zh": "SuperAI 爆款快剪",
  "version": "1.0.0",
  "category": "vision-multimodal",
  "execution_mode": "hybrid",
  "compat": ["superai", "mcp", "dsh"],
  "license": "MIT",
  "intent_tags": ["video", "short-video", "ecommerce", "marketing", "subtitle", "短视频", "电商", "带货", "爆款快剪"],
  "summary_en": "Automated short-video production pipeline with script synthesis, voiceover, B-roll matching, and dynamic subtitles.",
  "summary_zh": "全自动短视频生成引擎，支持脚本创作、智能配音、素材自动混剪与动态字幕合成。",
  "homepage": "https://superai.fan/plugins/moneyprinter-turbo",
  "repository": "https://github.com/superai-fan/superai-01-moneyprinter-turbo",
  "zero_trust_verified": true
}
```

### 23 Official Categories / 23 大官方分类

`security-permissions` (安全与权限) · `plugin-marketplace` (插件市场与管理) · `tools-capabilities` (工具与能力) · `workflow-automation` (工作流与自动化) · `sessions-messaging` (会话与消息) · `memory` (记忆) · `skill-packs` (技能包) · `dev-runtime` (开发与运行时) · `browser-web` (浏览器与网页) · `models-accounts` (模型与账号接入) · `identity-comms` (身份与通信) · `vision-multimodal` (视觉与多模态) · `notifications-integrations` (通知与集成) · `docs-rendering` (文档与渲染) · `usage-billing` (用量与计费) · `entertainment` (娱乐) · `voice-audio` (语音与音频) · `remote-mobile` (远程与移动端) · `themes-appearance` (主题与外观) · `agi-architecture` (AGI 架构探索) · `git-code-review` (Git 与代码评审) · `ui-enhancements` (UI 增强) · `wsl-windows-interop` (WSL 与 Windows 互操作)

### Field Reference / 核心字段说明

| Field | Type | Constraints |
| :--- | :--- | :--- |
| `id` | `string` | Unique identifier matching `^superai-([0-9]{2}\|[a-z][a-z0-9-]{1,30})$` |
| `slug` | `string` | Unique lowercase kebab-case slug (`^[a-z0-9]+(?:-[a-z0-9]+)*$`) |
| `name_en` / `name_zh` | `string` | Concise bilingual display names |
| `version` | `string` | Semantic Version (`X.Y.Z`) |
| `category` | `enum` | One of the **23 official categories** above |
| `execution_mode` | `enum` | `cloud_mcp`, `local_bridge`, `hybrid`, `skill_md` |
| `compat` | `string[]` | Must include `superai`; may include `mcp`, `skill_md`, `dsh` |
| `license` | `enum` | Strictly permissive: `MIT`, `Apache-2.0`, `BSD-3-Clause`, `BSD-2-Clause`, `ISC`, `Unlicense` |
| `intent_tags` | `string[]` | 2–15 unique bilingual intent keywords for dynamic scene routing |
| `summary_en` / `summary_zh` | `string` | Bilingual capability descriptions |
| `homepage` | `uri` | Verified public `https://` URL |
| `repository` | `uri` | Verified public `https://github.com/superai-fan/<repo>` repository URL |
| `zero_trust_verified` | `boolean` | Must be `true` after passing Zero-Trust CI & maintainer review |

---

## 2. Two-Step Dynamic Cloud Tool Routing Protocol / 两步式动态云端工具路由协议

Rather than injecting every plugin schema into every LLM prompt, SuperAI clients and MCP agents resolve tools dynamically in **two lightweight calls**:

```mermaid
sequenceDiagram
    participant Agent as SuperAI / MCP Agent
    participant Hub as SuperAI Cloud Tool Hub
    participant Tool as Matched Plugin Runtime

    Agent->>Hub: 1. GET /v1/cloud-tools/match?scene=电商商品修图&top=3
    Hub-->>Agent: Ranked plugin candidates (slug, execution_mode, score, input_schema)
    Agent->>Hub: 2. POST /v1/cloud-tools/invoke { slug, action, arguments }
    Hub->>Tool: Dispatch (cloud_mcp / local_bridge / hybrid / skill_md)
    Tool-->>Hub: Structured result payload
    Hub-->>Agent: Normalized JSON response
```

### Step 1 — Discover Matching Tools (`search_superai_tools`)

```http
GET /v1/cloud-tools/match?scene=%E7%94%B5%E5%95%86&top=5 HTTP/1.1
Host: superai.fan
Accept: application/json
```

Example Response:

```json
{
  "scene": "电商",
  "matches": [
    {
      "id": "superai-04",
      "slug": "iopaint-studio",
      "name_zh": "SuperAI 魔术修图王",
      "execution_mode": "local_bridge",
      "compat": ["superai", "mcp", "dsh"],
      "score": 15.0
    }
  ]
}
```

### Step 2 — Invoke the Selected Tool (`invoke_superai_tool`)

```http
POST /v1/cloud-tools/invoke HTTP/1.1
Host: superai.fan
Content-Type: application/json

{
  "slug": "iopaint-studio",
  "execution_mode": "local_bridge",
  "arguments": {
    "task": "remove_background_clutter",
    "output_format": "png"
  }
}
```

---

## 3. Submit a Plugin in 3 Minutes / 3 分钟提交流程

1. **Fork** [`https://github.com/superai-fan/superai-plugin-registry`](https://github.com/superai-fan/superai-plugin-registry) and create a feature branch.
2. **Add** your plugin metadata entry to [`registry/registry.json`](./registry/registry.json) using a permissive license (`MIT`, `Apache-2.0`, `BSD-*`, `ISC`, or `Unlicense`).
3. **Verify Locally** with zero external dependencies (Python 3.11+ standard library only):

```bash
# Run full schema, license, policy & secret-leak validation
python scripts/validate_registry.py

# Test bilingual intent-based dynamic tool routing
python scripts/validate_registry.py --match 电商
python scripts/validate_registry.py --match video

# Run the automated pytest suite
pytest -v
```

4. **Open a Pull Request** — GitHub Actions automatically runs the **Zero-Trust Security Gate** (`.github/workflows/ci-validate.yml`) on every push and PR.

---

## Repository Layout / 目录结构

```text
superai-plugin-registry/
├── .github/
│   ├── ISSUE_TEMPLATE/submit-plugin.yml
│   ├── PULL_REQUEST_TEMPLATE.md
│   └── workflows/ci-validate.yml
├── registry/
│   └── registry.json                # 31 curated, zero-trust verified open plugins
├── schema/
│   └── superai-plugin.schema.json   # JSON Schema (Draft 2020-12)
├── scripts/
│   └── validate_registry.py         # Zero-dependency validator + --match CLI router
├── tests/
│   └── test_registry.py             # Pytest verification & negative security tests
├── LICENSE                          # MIT License
└── README.md
```

---

## Live Registry Statistics / 实时注册表统计

- **Total Verified Plugins**: **`1314`** (`55` standalone workstations + `40` flagship curated plugins + `1219` community hub & native-core plugins)
- **Official Categories Covered**: **`23 / 23` (100% Active)**
- **Community Hub**: [`superai-fan/superai-community-plugins`](https://github.com/superai-fan/superai-community-plugins)

| # | Category ID | 中文分类 | English Category | Verified Plugins |
| :---: | :--- | :--- | :--- | :---: |
| 01 | `security-permissions` | 安全与权限 | Security & Permissions | `53` |
| 02 | `plugin-marketplace` | 插件市场与管理 | Plugin Marketplace & Management | `53` |
| 03 | `tools-capabilities` | 工具与能力 | Tools & Capabilities | `56` |
| 04 | `workflow-automation` | 工作流与自动化 | Workflow & Automation | `59` |
| 05 | `sessions-messaging` | 会话与消息 | Sessions & Messaging | `55` |
| 06 | `memory` | 记忆 | Memory | `58` |
| 07 | `skill-packs` | 技能包 | Skill Packs | `56` |
| 08 | `dev-runtime` | 开发与运行时 | Development & Runtime | `56` |
| 09 | `browser-web` | 浏览器与网页 | Browser & Web | `54` |
| 10 | `models-accounts` | 模型与账号接入 | Models & Account Access | `54` |
| 11 | `identity-comms` | 身份与通信 | Identity & Communications | `55` |
| 12 | `vision-multimodal` | 视觉与多模态 | Vision & Multimodal | `67` |
| 13 | `notifications-integrations` | 通知与集成 | Notifications & Integrations | `52` |
| 14 | `docs-rendering` | 文档与渲染 | Docs & Rendering | `75` |
| 15 | `usage-billing` | 用量与计费 | Usage & Billing | `53` |
| 16 | `entertainment` | 娱乐 | Entertainment | `52` |
| 17 | `voice-audio` | 语音与音频 | Voice & Audio | `63` |
| 18 | `remote-mobile` | 远程与移动端 | Remote & Mobile | `52` |
| 19 | `themes-appearance` | 主题与外观 | Themes & Appearance | `53` |
| 20 | `agi-architecture` | AGI 架构探索 | AGI Architecture Exploration | `66` |
| 21 | `git-code-review` | Git 与代码评审 | Git & Code Review | `67` |
| 22 | `ui-enhancements` | UI 增强 | UI Enhancements | `52` |
| 23 | `wsl-windows-interop` | WSL 与 Windows 互操作 | WSL & Windows Interop | `53` |
