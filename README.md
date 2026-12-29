<div align="center">

# SuperAI Plugin Registry / SuperAI 官方开放插件注册中心

[![License: MIT](https://img.shields.io/badge/License-MIT-black.svg?style=flat-square)](./LICENSE)
[![Zero-Trust CI](https://img.shields.io/badge/CI-Zero--Trust%20Validated-111111.svg?style=flat-square)](./.github/workflows/ci-validate.yml)
[![Plugins: 1,916](https://img.shields.io/badge/Plugins-1%2C916%20Verified%20%7C%2023%20Categories-222222.svg?style=flat-square)](#live-registry-statistics--实时注册表统计)
[![Website](https://img.shields.io/badge/Website-superai.fan-000000.svg?style=flat-square)](https://superai.fan)

[Official Portal / 官网](https://superai.fan) · [Desktop Clients & SDK / 桌面客户端与 SDK](https://github.com/superai-fan/superai-desktop) · [Community Plugins Hub (1,821) / 社区插件总仓](https://github.com/superai-fan/superai-community-plugins) · [Flagship 40 Plugins / 旗舰 40 插件](https://github.com/superai-fan/superai-flagship-plugins)

</div>

---

Official open-source index, JSON Schema (Draft 2020-12) specification, and automated zero-trust validation gate for the **SuperAI**, **MCP**, and **SKILL.md** plugin ecosystem.

**SuperAI 官方开源插件注册中心**，提供统一的 `superai-plugin.json` 清单规范、两步式动态云端工具路由协议以及全自动零信任 CI 安全门禁，现已收录 **`1,916` 款零信任认证开源插件**，完整覆盖全部 **23 大官方分类**。

---

## 1. SuperAI Plugin Manifest v2 (`superai-plugin.json` · 23 Official Categories)

Every plugin entry in [`registry/registry.json`](./registry/registry.json) conforms to [`schema/superai-plugin.schema.json`](./schema/superai-plugin.schema.json) (JSON Schema Draft 2020-12) and points to a live, verified open-source repository under [`https://github.com/superai-fan`](https://github.com/superai-fan):

```json
{
  "id": "superai-01",
  "slug": "moneyprinter-turbo",
  "name_en": "SuperAI ClipForge (MoneyPrinter Turbo)",
  "name_zh": "SuperAI 爆款快剪",
  "version": "1.0.0",
  "category": "vision-multimodal",
  "execution_mode": "hybrid",
  "compat": ["superai", "mcp", "skill_md"],
  "license": "MIT",
  "intent_tags": ["video", "short-video", "ecommerce", "marketing", "subtitle", "短视频", "电商", "爆款快剪"],
  "summary_en": "Automated short-video production pipeline with script synthesis, voiceover, B-roll matching, and dynamic subtitles.",
  "summary_zh": "全自动短视频生成引擎，支持脚本创作、智能配音、素材自动混剪与动态字幕合成。",
  "homepage": "https://github.com/superai-fan/superai-01-moneyprinter-turbo",
  "repository": "https://github.com/superai-fan/superai-01-moneyprinter-turbo",
  "zero_trust_verified": true
}
```

### Field Reference / 核心字段说明

| Field / 字段 | Type | Constraints / 规范约束 |
| :--- | :--- | :--- |
| `id` | `string` | Unique identifier matching `^superai-([0-9]{2}\|[a-z][a-z0-9-]{1,30})$` |
| `slug` | `string` | Unique lowercase kebab-case slug (`^[a-z0-9]+(?:-[a-z0-9]+)*$`) |
| `name_en` / `name_zh` | `string` | Concise bilingual display names / 中英双语展示名称 |
| `version` | `string` | Semantic Version (`X.Y.Z`) |
| `category` | `enum` | One of the **23 official categories** listed below / 23 大官方分类 ID |
| `execution_mode` | `enum` | `cloud_mcp`, `local_bridge`, `hybrid`, `skill_md` |
| `compat` | `string[]` | Must include `superai`; supports `mcp`, `skill_md` |
| `license` | `enum` | Strictly permissive: `MIT`, `Apache-2.0`, `BSD-3-Clause`, `BSD-2-Clause`, `ISC`, `Unlicense` |
| `intent_tags` | `string[]` | 2–15 unique bilingual intent keywords for dynamic scene routing |
| `summary_en` / `summary_zh` | `string` | Bilingual capability descriptions / 中英双语能力简介 |
| `homepage` | `uri` | Verified public `https://` documentation or repository URL |
| `repository` | `uri` | Verified public `https://github.com/superai-fan/...` source repository URL |
| `zero_trust_verified` | `boolean` | Must be `true` after passing Zero-Trust CI & maintainer review |

---

## 2. Two-Step Dynamic Cloud Tool Routing Protocol / 两步式动态云端工具路由协议

Rather than injecting thousands of static plugin schemas into every agent prompt, **SuperAI HARNESS** and MCP clients resolve tools dynamically in two lightweight steps:

1. **Discover (`search_superai_tools`)**: Query matching plugins by bilingual intent (`python scripts/validate_registry.py --match "电商" --json` or `GET /v1/cloud-tools/match?scene=...`).
2. **Invoke (`invoke_superai_tool`)**: Dispatch only the top-ranked verified plugin inside a least-privilege sandbox (`POST /v1/cloud-tools/invoke`).

---

## 3. Submit a Plugin in 3 Minutes / 3 分钟提交流程

1. **Fork** [`superai-fan/superai-plugin-registry`](https://github.com/superai-fan/superai-plugin-registry) and create a feature branch.
2. **Add** your bilingual plugin metadata entry to [`registry/registry.json`](./registry/registry.json) with a permissive open-source license.
3. **Validate Locally** (Python 3.11+ standard library only):

```bash
python scripts/validate_registry.py
python scripts/validate_registry.py --match 电商
python scripts/validate_registry.py --match video
pytest -v
```

4. **Open a Pull Request** — GitHub Actions automatically runs [`.github/workflows/ci-validate.yml`](./.github/workflows/ci-validate.yml) on every push and PR.

---

## Repository Layout / 目录结构

```text
superai-plugin-registry/
├── .github/
│   ├── ISSUE_TEMPLATE/submit-plugin.yml
│   ├── PULL_REQUEST_TEMPLATE.md
│   └── workflows/ci-validate.yml
├── registry/
│   └── registry.json                # 1,916 zero-trust verified open plugins across 23 official categories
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

- **Total Verified Plugins / 认证插件总数**: **`1,916`** (`55` standalone workstations + `40` flagship curated plugins + `1,821` community hub & native-core plugins)
- **Official Categories Covered / 官方分类覆盖**: **`23 / 23` (100% Active)**
- **Community Hub / 社区总仓**: [`superai-fan/superai-community-plugins`](https://github.com/superai-fan/superai-community-plugins)

| # | Category ID | 中文分类 | English Category | Verified Plugins |
| :---: | :--- | :--- | :--- | :---: |
| 01 | [`security-permissions`](https://github.com/superai-fan/superai-community-plugins/tree/main/categories/01-security-permissions) | **安全与权限** | Security & Permissions | `79` |
| 02 | [`plugin-marketplace`](https://github.com/superai-fan/superai-community-plugins/tree/main/categories/02-plugin-marketplace) | **插件市场与管理** | Plugin Marketplace & Management | `79` |
| 03 | [`tools-capabilities`](https://github.com/superai-fan/superai-community-plugins/tree/main/categories/03-tools-capabilities) | **工具与能力** | Tools & Capabilities | `82` |
| 04 | [`workflow-automation`](https://github.com/superai-fan/superai-community-plugins/tree/main/categories/04-workflow-automation) | **工作流与自动化** | Workflow & Automation | `85` |
| 05 | [`sessions-messaging`](https://github.com/superai-fan/superai-community-plugins/tree/main/categories/05-sessions-messaging) | **会话与消息** | Sessions & Messaging | `81` |
| 06 | [`memory`](https://github.com/superai-fan/superai-community-plugins/tree/main/categories/06-memory) | **记忆** | Memory | `84` |
| 07 | [`skill-packs`](https://github.com/superai-fan/superai-community-plugins/tree/main/categories/07-skill-packs) | **技能包** | Skill Packs | `81` |
| 08 | [`dev-runtime`](https://github.com/superai-fan/superai-community-plugins/tree/main/categories/08-dev-runtime) | **开发与运行时** | Development & Runtime | `81` |
| 09 | [`browser-web`](https://github.com/superai-fan/superai-community-plugins/tree/main/categories/09-browser-web) | **浏览器与网页** | Browser & Web | `79` |
| 10 | [`models-accounts`](https://github.com/superai-fan/superai-community-plugins/tree/main/categories/10-models-accounts) | **模型与账号接入** | Models & Account Access | `80` |
| 11 | [`identity-comms`](https://github.com/superai-fan/superai-community-plugins/tree/main/categories/11-identity-comms) | **身份与通信** | Identity & Communications | `80` |
| 12 | [`vision-multimodal`](https://github.com/superai-fan/superai-community-plugins/tree/main/categories/12-vision-multimodal) | **视觉与多模态** | Vision & Multimodal | `92` |
| 13 | [`notifications-integrations`](https://github.com/superai-fan/superai-community-plugins/tree/main/categories/13-notifications-integrations) | **通知与集成** | Notifications & Integrations | `76` |
| 14 | [`docs-rendering`](https://github.com/superai-fan/superai-community-plugins/tree/main/categories/14-docs-rendering) | **文档与渲染** | Docs & Rendering | `108` |
| 15 | [`usage-billing`](https://github.com/superai-fan/superai-community-plugins/tree/main/categories/15-usage-billing) | **用量与计费** | Usage & Billing | `78` |
| 16 | [`entertainment`](https://github.com/superai-fan/superai-community-plugins/tree/main/categories/16-entertainment) | **娱乐** | Entertainment | `77` |
| 17 | [`voice-audio`](https://github.com/superai-fan/superai-community-plugins/tree/main/categories/17-voice-audio) | **语音与音频** | Voice & Audio | `88` |
| 18 | [`remote-mobile`](https://github.com/superai-fan/superai-community-plugins/tree/main/categories/18-remote-mobile) | **远程与移动端** | Remote & Mobile | `76` |
| 19 | [`themes-appearance`](https://github.com/superai-fan/superai-community-plugins/tree/main/categories/19-themes-appearance) | **主题与外观** | Themes & Appearance | `78` |
| 20 | [`agi-architecture`](https://github.com/superai-fan/superai-community-plugins/tree/main/categories/20-agi-architecture) | **AGI 架构探索** | AGI Architecture Exploration | `97` |
| 21 | [`git-code-review`](https://github.com/superai-fan/superai-community-plugins/tree/main/categories/21-git-code-review) | **Git 与代码评审** | Git & Code Review | `100` |
| 22 | [`ui-enhancements`](https://github.com/superai-fan/superai-community-plugins/tree/main/categories/22-ui-enhancements) | **UI 增强** | UI Enhancements | `77` |
| 23 | [`wsl-windows-interop`](https://github.com/superai-fan/superai-community-plugins/tree/main/categories/23-wsl-windows-interop) | **WSL 与 Windows 互操作** | WSL & Windows Interop | `78` |
