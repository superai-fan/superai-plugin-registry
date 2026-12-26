# SuperAI Plugin Registry / SuperAI 开放插件注册中心

[![License: MIT](https://img.shields.io/badge/License-MIT-black.svg?style=flat-square)](./LICENSE)
[![Zero-Trust CI](https://img.shields.io/badge/CI-Zero--Trust%20Validated-111111.svg?style=flat-square)](./.github/workflows/ci-validate.yml)
[![Schema: Draft 2020-12](https://img.shields.io/badge/JSON%20Schema-Draft%202020--12-222222.svg?style=flat-square)](./schema/superai-plugin.schema.json)
[![Website](https://img.shields.io/badge/Website-superai.fan-000000.svg?style=flat-square)](https://superai.fan)

Official open-source index, JSON Schema specification, and zero-trust validation gate for **SuperAI**, **MCP**, **SKILL.md**, and **DSH-Compatible** plugins.

**SuperAI** 官方开源插件注册中心，提供统一的 `superai-plugin.json` 清单规范、两步式动态云端工具路由协议以及全自动零信任 CI 安全门禁。

---

## 1. SuperAI Plugin Manifest v1 (`superai-plugin.json`)

Every plugin entry in [`registry/registry.json`](./registry/registry.json) conforms to [`schema/superai-plugin.schema.json`](./schema/superai-plugin.schema.json) (JSON Schema Draft 2020-12):

```json
{
  "id": "superai-01",
  "slug": "moneyprinter-turbo",
  "name_en": "SuperAI ClipForge (MoneyPrinter Turbo)",
  "name_zh": "SuperAI 爆款快剪",
  "version": "1.0.0",
  "category": "video-media",
  "execution_mode": "hybrid",
  "compat": ["superai", "mcp", "dsh"],
  "license": "MIT",
  "intent_tags": ["video", "short-video", "ecommerce", "marketing", "短视频", "电商", "爆款快剪"],
  "summary_en": "Automated short-video assembly with script synthesis, voiceover, beat-synced B-roll, and dynamic subtitles.",
  "summary_zh": "全自动短视频生成引擎，支持脚本创作、配音、素材智能混剪与动态字幕合成。",
  "homepage": "https://superai.fan/plugins/moneyprinter-turbo",
  "zero_trust_verified": true
}
```

### Field Reference / 核心字段说明

| Field | Type | Constraints |
| :--- | :--- | :--- |
| `id` | `string` | Unique identifier matching `^superai-([0-9]{2}\|[a-z][a-z0-9-]{1,30})$` |
| `slug` | `string` | Unique lowercase kebab-case slug (`^[a-z0-9]+(?:-[a-z0-9]+)*$`) |
| `name_en` / `name_zh` | `string` | Concise bilingual display names |
| `version` | `string` | Semantic Version (`X.Y.Z`) |
| `category` | `enum` | `video-media`, `ecommerce-growth`, `writing-office`, `study-exams`, `audio-3d`, `developer-rpa` |
| `execution_mode` | `enum` | `cloud_mcp`, `local_bridge`, `hybrid`, `skill_md` |
| `compat` | `string[]` | Must include `superai`; may include `mcp`, `skill_md`, `dsh` |
| `license` | `enum` | Strictly permissive: `MIT`, `Apache-2.0`, `BSD-3-Clause`, `BSD-2-Clause`, `ISC`, `Unlicense` |
| `intent_tags` | `string[]` | 2–15 unique bilingual intent keywords for dynamic scene routing |
| `summary_en` / `summary_zh` | `string` | Bilingual capability descriptions |
| `homepage` | `uri` | Verified public `https://` URL |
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
