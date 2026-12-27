#!/usr/bin/env python3
"""Zero-dependency SuperAI Plugin Registry validator & intent-based router.

Standard library only (Python 3.11+). Validates registry/registry.json against
SuperAI Plugin Manifest v2 (23 Official Categories), permissive license allowlist,
compliance policy (#28 hard exclusion), and zero-trust secret/path/IP leak detection.
Also provides a CLI `--match <query>` demo for 2-step dynamic cloud tool routing.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_REGISTRY_PATH = REPO_ROOT / "registry" / "registry.json"
DEFAULT_SCHEMA_PATH = REPO_ROOT / "schema" / "superai-plugin.schema.json"

OFFICIAL_CATEGORIES: tuple[dict[str, str], ...] = (
    {"id": "security-permissions", "name_zh": "安全与权限", "name_en": "Security & Permissions"},
    {"id": "plugin-marketplace", "name_zh": "插件市场与管理", "name_en": "Plugin Marketplace & Management"},
    {"id": "tools-capabilities", "name_zh": "工具与能力", "name_en": "Tools & Capabilities"},
    {"id": "workflow-automation", "name_zh": "工作流与自动化", "name_en": "Workflow & Automation"},
    {"id": "sessions-messaging", "name_zh": "会话与消息", "name_en": "Sessions & Messaging"},
    {"id": "memory", "name_zh": "记忆", "name_en": "Memory"},
    {"id": "skill-packs", "name_zh": "技能包", "name_en": "Skill Packs"},
    {"id": "dev-runtime", "name_zh": "开发与运行时", "name_en": "Development & Runtime"},
    {"id": "browser-web", "name_zh": "浏览器与网页", "name_en": "Browser & Web"},
    {"id": "models-accounts", "name_zh": "模型与账号接入", "name_en": "Models & Account Access"},
    {"id": "identity-comms", "name_zh": "身份与通信", "name_en": "Identity & Communications"},
    {"id": "vision-multimodal", "name_zh": "视觉与多模态", "name_en": "Vision & Multimodal"},
    {"id": "notifications-integrations", "name_zh": "通知与集成", "name_en": "Notifications & Integrations"},
    {"id": "docs-rendering", "name_zh": "文档与渲染", "name_en": "Docs & Rendering"},
    {"id": "usage-billing", "name_zh": "用量与计费", "name_en": "Usage & Billing"},
    {"id": "entertainment", "name_zh": "娱乐", "name_en": "Entertainment"},
    {"id": "voice-audio", "name_zh": "语音与音频", "name_en": "Voice & Audio"},
    {"id": "remote-mobile", "name_zh": "远程与移动端", "name_en": "Remote & Mobile"},
    {"id": "themes-appearance", "name_zh": "主题与外观", "name_en": "Themes & Appearance"},
    {"id": "agi-architecture", "name_zh": "AGI 架构探索", "name_en": "AGI Architecture Exploration"},
    {"id": "git-code-review", "name_zh": "Git 与代码评审", "name_en": "Git & Code Review"},
    {"id": "ui-enhancements", "name_zh": "UI 增强", "name_en": "UI Enhancements"},
    {"id": "wsl-windows-interop", "name_zh": "WSL 与 Windows 互操作", "name_en": "WSL & Windows Interop"},
)

ALLOWED_CATEGORIES = frozenset(c["id"] for c in OFFICIAL_CATEGORIES)

ALLOWED_EXECUTION_MODES = frozenset({
    "cloud_mcp",
    "local_bridge",
    "hybrid",
    "skill_md",
})

ALLOWED_COMPAT = frozenset({
    "superai",
    "mcp",
    "skill_md",
    "dsh",
})

ALLOWED_LICENSES = frozenset({
    "MIT",
    "Apache-2.0",
    "BSD-3-Clause",
    "BSD-2-Clause",
    "ISC",
    "Unlicense",
})

REQUIRED_TOP_LEVEL_FIELDS = frozenset({
    "schema_version",
    "registry_name",
    "homepage",
    "updated_at",
    "categories",
    "plugins",
})

REQUIRED_PLUGIN_FIELDS = frozenset({
    "id",
    "slug",
    "name_en",
    "name_zh",
    "version",
    "category",
    "execution_mode",
    "compat",
    "license",
    "intent_tags",
    "summary_en",
    "summary_zh",
    "homepage",
    "repository",
    "zero_trust_verified",
})

ID_PATTERN = re.compile(r"^superai-([0-9]{2}|[a-z][a-z0-9-]{1,30})$")
SLUG_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
SEMVER_PATTERN = re.compile(
    r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)(?:-[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*)?$"
)
DATE_PATTERN = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
HTTPS_URL_PATTERN = re.compile(r"^https://[A-Za-z0-9.-]+(?:/[^\s]*)?$")
GITHUB_REPO_PATTERN = re.compile(
    r"^https://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+(?:/tree/main/[A-Za-z0-9_./-]+)?$"
)

# Compliance & security blocklist (personal-only / excluded / malicious entries)
FORBIDDEN_PLUGIN_IDS = frozenset({"superai-28"})

FORBIDDEN_POLICY_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("excluded_personal_only_flag", re.compile(r"\bpersonal_fun_only\b", re.IGNORECASE)),
    ("excluded_idphoto_plugin", re.compile(r"\bhivision[-_ ]?idphoto\b|\bid[-_]?photo\b|证件照", re.IGNORECASE)),
    (
        "forbidden_security_risk_keyword",
        re.compile(
            r"\b(?:keylogger|ransomware|trojan|credential[-_ ]?stealer|reverse[-_ ]?shell|crypto[-_ ]?miner|crack[-_ ]?license|bypass[-_ ]?paywall)\b",
            re.IGNORECASE,
        ),
    ),
]

# Zero-trust secret, internal infrastructure & host-path leak patterns
LEAK_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        "api_key_or_token",
        re.compile(
            r"(?:sk-[A-Za-z0-9_-]{16,}|AIza[0-9A-Za-z_-]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}|xox[baprs]-[A-Za-z0-9-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)"
        ),
    ),
    (
        "hardcoded_secret_assignment",
        re.compile(r"\b(?:api_key|secret_key|access_token|private_key|password)\s*[:=]\s*['\"]?[A-Za-z0-9_./+-]{8,}", re.IGNORECASE),
    ),
    (
        "windows_local_path",
        re.compile(r"(?<![A-Za-z])[A-Za-z]:\\[^\s\"']+"),
    ),
    (
        "unix_local_path",
        re.compile(r"(?:^|[\s\"'])/(?:Users|home|opt/superai|root)/[^\s\"']+"),
    ),
    (
        "private_or_raw_ipv4",
        re.compile(
            r"\b(?:10\.\d{1,3}\.\d{1,3}\.\d{1,3}|192\.168\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3}|127\.0\.0\.1)\b|https?://\d{1,3}(?:\.\d{1,3}){3}\b"
        ),
    ),
    (
        "internal_non_public_domain",
        re.compile(r"\b(?:[a-z0-9-]+\.)+(?:sd\.cn|local|internal|lan|corp)\b|localhost(?::\d+)?", re.IGNORECASE),
    ),
]

# Bilingual intent synonym expansion for crisp dynamic routing
INTENT_SYNONYMS: dict[str, tuple[str, ...]] = {
    "电商": ("ecommerce", "product-photo", "带货", "商品修图", "电商种草", "电商对账", "矩阵运营", "直播"),
    "ecommerce": ("电商", "product-photo", "marketing", "matrix", "带货", "商品修图"),
    "video": ("视频", "短视频", "剪辑", "editing", "subtitle", "dubbing", "漫剧", "影评"),
    "视频": ("video", "short-video", "editing", "智能剪辑", "短视频", "影评", "字幕翻译"),
    "写作": ("writing", "novel", "copywriting", "office", "爆款文案", "长篇小说", "论文翻译"),
    "writing": ("写作", "copywriting", "novel", "office", "爆文", "网文创作"),
    "学习": ("study", "exam", "tutor", "podcast", "公考", "组卷", "口语练习", "知识库"),
    "study": ("学习", "exam", "tutor", "education", "公考", "题库"),
    "音频": ("audio", "tts", "music", "voice", "podcast", "配音", "配乐", "扒谱", "降噪"),
    "audio": ("音频", "tts", "music", "voice", "podcast", "midi", "denoise"),
    "3d": ("三维", "mesh", "modeling", "webgl", "3dgs", "三维建模", "三维导览"),
    "办公": ("office", "ppt", "pdf", "meeting", "finance", "resume", "会议纪要", "记账"),
    "office": ("办公", "ppt", "pdf", "meeting", "finance", "resume"),
    "记忆": ("memory", "rag", "flashcards", "fsrs", "knowledge-graph", "知识库", "闪卡"),
    "工作流": ("workflow", "automation", "rpa", "xyflow", "流程编排", "自动化"),
    "代码": ("code", "git", "dev", "api", "frontend", "deepwiki", "代码评审", "前端开发"),
}


def scan_text_for_leaks(text: str, context: str = "registry") -> list[str]:
    """Scan arbitrary text for secrets, local paths, private IPs, or internal domains."""
    errors: list[str] = []
    for label, pattern in LEAK_PATTERNS:
        if pattern.search(text):
            errors.append(f"[{context}] Zero-trust leak violation detected ({label})")
    return errors


def validate_plugin_entry(entry: Any, index: int) -> list[str]:
    """Validate a single plugin manifest object."""
    errors: list[str] = []
    prefix = f"plugins[{index}]"

    if not isinstance(entry, dict):
        return [f"{prefix}: entry must be a JSON object"]

    keys = set(entry.keys())
    missing = sorted(REQUIRED_PLUGIN_FIELDS - keys)
    extra = sorted(keys - REQUIRED_PLUGIN_FIELDS)
    if missing:
        errors.append(f"{prefix}: missing required fields: {', '.join(missing)}")
    if extra:
        errors.append(f"{prefix}: unexpected extra fields: {', '.join(extra)}")

    plugin_id = entry.get("id")
    slug = entry.get("slug")
    if isinstance(plugin_id, str):
        if not ID_PATTERN.match(plugin_id):
            errors.append(f"{prefix}: invalid id format '{plugin_id}'")
        if plugin_id.lower() in FORBIDDEN_PLUGIN_IDS:
            errors.append(f"{prefix}: forbidden excluded plugin id '{plugin_id}'")
    else:
        errors.append(f"{prefix}: id must be a string")

    if isinstance(slug, str):
        if not SLUG_PATTERN.match(slug) or not (2 <= len(slug) <= 64):
            errors.append(f"{prefix}: invalid slug '{slug}'")
    else:
        errors.append(f"{prefix}: slug must be a string")

    for field, min_len, max_len in (
        ("name_en", 2, 80),
        ("name_zh", 2, 80),
        ("summary_en", 12, 280),
        ("summary_zh", 8, 200),
    ):
        val = entry.get(field)
        if not isinstance(val, str) or not (min_len <= len(val.strip()) <= max_len):
            errors.append(f"{prefix}: {field} must be a string of length {min_len}..{max_len}")

    version = entry.get("version")
    if not isinstance(version, str) or not SEMVER_PATTERN.match(version):
        errors.append(f"{prefix}: version must be valid SemVer (got {version!r})")

    category = entry.get("category")
    if category not in ALLOWED_CATEGORIES:
        errors.append(f"{prefix}: category must be one of {sorted(ALLOWED_CATEGORIES)} (got {category!r})")

    execution_mode = entry.get("execution_mode")
    if execution_mode not in ALLOWED_EXECUTION_MODES:
        errors.append(
            f"{prefix}: execution_mode must be one of {sorted(ALLOWED_EXECUTION_MODES)} (got {execution_mode!r})"
        )

    compat = entry.get("compat")
    if not isinstance(compat, list) or not (1 <= len(compat) <= 4):
        errors.append(f"{prefix}: compat must be a non-empty list of 1..4 strings")
    else:
        if len(set(compat)) != len(compat):
            errors.append(f"{prefix}: compat contains duplicate entries")
        invalid_compat = [c for c in compat if not isinstance(c, str) or c not in ALLOWED_COMPAT]
        if invalid_compat:
            errors.append(f"{prefix}: invalid compat entries {invalid_compat}")
        if "superai" not in compat:
            errors.append(f"{prefix}: compat must include 'superai'")

    lic = entry.get("license")
    if lic not in ALLOWED_LICENSES:
        errors.append(
            f"{prefix}: license '{lic}' is not in strictly permissive allowlist {sorted(ALLOWED_LICENSES)}"
        )

    intent_tags = entry.get("intent_tags")
    if not isinstance(intent_tags, list) or not (2 <= len(intent_tags) <= 15):
        errors.append(f"{prefix}: intent_tags must be a list of 2..15 non-empty strings")
    else:
        normalized_tags: list[str] = []
        for tag in intent_tags:
            if not isinstance(tag, str) or not (1 <= len(tag.strip()) <= 40):
                errors.append(f"{prefix}: invalid intent_tag {tag!r}")
            else:
                normalized_tags.append(tag.strip().lower())
        if len(set(normalized_tags)) != len(normalized_tags):
            errors.append(f"{prefix}: intent_tags contains duplicates")

    homepage = entry.get("homepage")
    if not isinstance(homepage, str) or not HTTPS_URL_PATTERN.match(homepage):
        errors.append(f"{prefix}: homepage must be a valid public https:// URL (got {homepage!r})")

    repository = entry.get("repository")
    if not isinstance(repository, str) or not GITHUB_REPO_PATTERN.match(repository):
        errors.append(f"{prefix}: repository must be a valid https://github.com/<owner>/<repo> URL (got {repository!r})")

    verified = entry.get("zero_trust_verified")
    if not isinstance(verified, bool):
        errors.append(f"{prefix}: zero_trust_verified must be a boolean")
    elif not verified:
        errors.append(f"{prefix}: zero_trust_verified must be true for published registry entries")

    serialized = json.dumps(entry, ensure_ascii=False)
    for policy_name, pattern in FORBIDDEN_POLICY_PATTERNS:
        if pattern.search(serialized):
            errors.append(f"{prefix}: policy gate blocked entry ({policy_name})")

    errors.extend(scan_text_for_leaks(serialized, context=f"{prefix}({slug or 'unknown'})"))
    return errors


def validate_registry_data(data: Any) -> list[str]:
    """Validate an entire parsed registry.json structure."""
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["registry root must be a JSON object"]

    root_keys = set(data.keys())
    missing = sorted(REQUIRED_TOP_LEVEL_FIELDS - root_keys)
    extra = sorted(root_keys - REQUIRED_TOP_LEVEL_FIELDS)
    if missing:
        errors.append(f"registry root missing fields: {', '.join(missing)}")
    if extra:
        errors.append(f"registry root has unexpected fields: {', '.join(extra)}")

    if data.get("schema_version") != "2.0":
        errors.append(f"schema_version must be '2.0' (got {data.get('schema_version')!r})")

    homepage = data.get("homepage")
    if not isinstance(homepage, str) or not HTTPS_URL_PATTERN.match(homepage):
        errors.append(f"root homepage must be a valid https:// URL (got {homepage!r})")

    updated_at = data.get("updated_at")
    if not isinstance(updated_at, str) or not DATE_PATTERN.match(updated_at):
        errors.append(f"updated_at must be YYYY-MM-DD (got {updated_at!r})")

    categories = data.get("categories")
    if not isinstance(categories, list) or len(categories) != 23:
        errors.append(f"categories must declare all 23 official categories (got {len(categories) if isinstance(categories, list) else type(categories).__name__})")
    else:
        cat_ids = {c.get("id") for c in categories if isinstance(c, dict)}
        if cat_ids != ALLOWED_CATEGORIES:
            errors.append(f"categories set mismatch: missing={sorted(ALLOWED_CATEGORIES - cat_ids)}, extra={sorted(cat_ids - ALLOWED_CATEGORIES)}")

    plugins = data.get("plugins")
    if not isinstance(plugins, list) or len(plugins) == 0:
        errors.append("plugins must be a non-empty JSON array")
        return errors

    seen_ids: set[str] = set()
    seen_slugs: set[str] = set()
    seen_repos: set[str] = set()

    for idx, entry in enumerate(plugins):
        errors.extend(validate_plugin_entry(entry, idx))
        if isinstance(entry, dict):
            pid = entry.get("id")
            slug = entry.get("slug")
            repo = entry.get("repository")
            if isinstance(pid, str):
                if pid in seen_ids:
                    errors.append(f"plugins[{idx}]: duplicate plugin id '{pid}'")
                seen_ids.add(pid)
            if isinstance(slug, str):
                if slug in seen_slugs:
                    errors.append(f"plugins[{idx}]: duplicate plugin slug '{slug}'")
                seen_slugs.add(slug)
            if isinstance(repo, str):
                if repo in seen_repos:
                    errors.append(f"plugins[{idx}]: duplicate repository URL '{repo}'")
                seen_repos.add(repo)

    raw_text = json.dumps(data, ensure_ascii=False)
    errors.extend(scan_text_for_leaks(raw_text, context="registry_root"))
    return sorted(set(errors))


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def validate_registry_file(registry_path: Path = DEFAULT_REGISTRY_PATH) -> tuple[bool, list[str], dict[str, Any] | None]:
    """Load and validate a registry JSON file from disk."""
    if not registry_path.exists():
        return False, [f"Registry file not found: {registry_path}"], None
    try:
        data = load_json(registry_path)
    except json.JSONDecodeError as exc:
        return False, [f"Invalid JSON syntax: {exc}"], None

    errors = validate_registry_data(data)
    return len(errors) == 0, errors, data


def _tokenize_query(query: str) -> list[str]:
    cleaned = query.strip().lower()
    if not cleaned:
        return []
    parts = [p for p in re.split(r"[\s,，、/+|]+", cleaned) if p]
    tokens: list[str] = []
    for part in parts:
        if part not in tokens:
            tokens.append(part)
        for syn in INTENT_SYNONYMS.get(part, ()):
            if syn.lower() not in tokens:
                tokens.append(syn.lower())
    return tokens


def match_plugins(data: dict[str, Any], query: str, top_k: int = 5) -> list[dict[str, Any]]:
    """Score and rank plugins for a bilingual natural-language scene query."""
    raw_query = query.strip().lower()
    if not raw_query:
        return []

    tokens = _tokenize_query(raw_query)
    primary_terms = [p for p in re.split(r"[\s,，、/+|]+", raw_query) if p]
    ranked: list[tuple[float, dict[str, Any]]] = []

    for plugin in data.get("plugins", []):
        score = 0.0
        tags = [t.lower() for t in plugin.get("intent_tags", [])]
        slug = plugin.get("slug", "").lower()
        category = plugin.get("category", "").lower()
        name_en = plugin.get("name_en", "").lower()
        name_zh = plugin.get("name_zh", "").lower()
        summary_en = plugin.get("summary_en", "").lower()
        summary_zh = plugin.get("summary_zh", "").lower()

        if raw_query == slug:
            score += 20.0
        if raw_query in tags:
            score += 12.0

        for idx, tok in enumerate(tokens):
            weight = 1.0 if tok in primary_terms else 0.55
            if tok in tags:
                score += 6.0 * weight
            elif any(tok in t or t in tok for t in tags if len(t) >= 2):
                score += 3.5 * weight
            if tok in category:
                score += 4.0 * weight
            if tok in slug:
                score += 4.0 * weight
            if tok in name_zh or tok in name_en:
                score += 3.5 * weight
            if tok in summary_zh or tok in summary_en:
                score += 2.0 * weight
            if idx == 0 and tok in category:
                score += 1.5

        if score > 0:
            ranked.append((
                round(score, 2),
                {
                    "id": plugin["id"],
                    "slug": plugin["slug"],
                    "name_en": plugin["name_en"],
                    "name_zh": plugin["name_zh"],
                    "category": plugin["category"],
                    "execution_mode": plugin["execution_mode"],
                    "compat": plugin["compat"],
                    "license": plugin["license"],
                    "repository": plugin["repository"],
                    "score": round(score, 2),
                    "summary_zh": plugin["summary_zh"],
                    "summary_en": plugin["summary_en"],
                    "invoke_hint": {
                        "endpoint": "POST /v1/cloud-tools/invoke",
                        "slug": plugin["slug"],
                        "execution_mode": plugin["execution_mode"],
                    },
                },
            ))

    ranked.sort(key=lambda item: (-item[0], item[1]["id"]))
    return [item[1] for item in ranked[:top_k]]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="SuperAI Plugin Registry zero-trust validator & dynamic intent router."
    )
    parser.add_argument(
        "--registry",
        type=Path,
        default=DEFAULT_REGISTRY_PATH,
        help="Path to registry JSON file (default: registry/registry.json)",
    )
    parser.add_argument(
        "--schema",
        type=Path,
        default=DEFAULT_SCHEMA_PATH,
        help="Path to JSON Schema file to verify JSON validity (default: schema/superai-plugin.schema.json)",
    )
    parser.add_argument(
        "--match",
        type=str,
        default=None,
        help="Run intent-based dynamic cloud tool routing for a bilingual scene query (e.g. '电商' or 'video')",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=5,
        help="Maximum number of matched plugins to return with --match (default: 5)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Output --match results as machine-readable JSON",
    )
    args = parser.parse_args(argv)

    if args.schema.exists():
        try:
            schema_obj = load_json(args.schema)
            if schema_obj.get("$schema") != "https://json-schema.org/draft/2020-12/schema":
                print("ERROR: schema must declare JSON Schema Draft 2020-12", file=sys.stderr)
                return 1
        except json.JSONDecodeError as exc:
            print(f"ERROR: invalid schema JSON: {exc}", file=sys.stderr)
            return 1

    ok, errors, data = validate_registry_file(args.registry)
    if not ok or data is None:
        print(f"VALIDATION FAILED ({len(errors)} error(s)):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    if args.match is not None:
        matches = match_plugins(data, args.match, top_k=args.top)
        if args.as_json:
            print(json.dumps({"scene": args.match, "count": len(matches), "matches": matches}, ensure_ascii=False, indent=2))
        else:
            print(f"Dynamic Cloud Tool Match | scene={args.match!r} | hits={len(matches)}")
            for rank, item in enumerate(matches, 1):
                print(
                    f"  {rank}. [{item['score']:>5.2f}] {item['id']} | {item['slug']} "
                    f"({item['name_zh']} / {item['name_en']}) "
                    f"[{item['category']} | {item['execution_mode']} | {item['license']}] -> {item['repository']}"
                )
        return 0

    plugin_count = len(data["plugins"])
    cat_count = len(data["categories"])
    active_cats = sorted({p["category"] for p in data["plugins"]})
    print(
        f"VALIDATION PASSED: {plugin_count} zero-trust verified plugins across "
        f"{cat_count} official categories ({len(active_cats)} active)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
