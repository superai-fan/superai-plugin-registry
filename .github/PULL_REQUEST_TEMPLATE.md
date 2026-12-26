## Plugin Submission Summary / 插件提交说明

- **Plugin ID & Slug**: `superai-XX` / `your-plugin-slug`
- **Bilingual Name**: English Name / 中文名称
- **Category**: `video-media` | `ecommerce-growth` | `writing-office` | `study-exams` | `audio-3d` | `developer-rpa`
- **Execution Mode**: `cloud_mcp` | `local_bridge` | `hybrid` | `skill_md`
- **SPDX License**: `MIT` | `Apache-2.0` | `BSD-3-Clause` | `BSD-2-Clause` | `ISC` | `Unlicense`
- **Public Homepage**: `https://...`

### Description / 功能简介

Briefly describe what scene this plugin solves and how agents invoke it.

---

## Zero-Trust Checklist / 零信任自检清单

- [ ] Entry strictly validates against `schema/superai-plugin.schema.json`
- [ ] License is strictly permissive (`MIT`, `Apache-2.0`, `BSD-3-Clause`, `BSD-2-Clause`, `ISC`, or `Unlicense`)
- [ ] Zero API keys, tokens, credentials, private IPs, or local machine paths included
- [ ] Tested locally with `python scripts/validate_registry.py`
- [ ] Tested intent matching with `python scripts/validate_registry.py --match "<keyword>"`
- [ ] All tests pass via `pytest -v`
