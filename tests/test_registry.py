"""Automated test suite for SuperAI Plugin Registry v2 (23 Official Categories) and dynamic routing."""

from __future__ import annotations

import copy
import json
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import validate_registry as vr  # noqa: E402


@pytest.fixture()
def valid_registry() -> dict:
    return vr.load_json(vr.DEFAULT_REGISTRY_PATH)


def _sample_plugin(**overrides) -> dict:
    base = {
        "id": "superai-demo",
        "slug": "sample-open-tool",
        "name_en": "SuperAI Sample Open Tool",
        "name_zh": "SuperAI 示例开放工具",
        "version": "1.0.0",
        "category": "dev-runtime",
        "execution_mode": "cloud_mcp",
        "compat": ["superai", "mcp"],
        "license": "MIT",
        "intent_tags": ["developer", "sample", "开发工具"],
        "summary_en": "Clean sample plugin manifest used to verify zero-trust registry validation.",
        "summary_zh": "用于测试零信任注册表校验逻辑的标准示例插件清单。",
        "homepage": "https://superai.fan/plugins/sample-open-tool",
        "repository": "https://github.com/superai-fan/sample-open-tool",
        "zero_trust_verified": True,
    }
    base.update(overrides)
    return base


def test_official_registry_passes_with_23_categories_and_1314_live_plugins(valid_registry: dict) -> None:
    ok, errors, data = vr.validate_registry_file(vr.DEFAULT_REGISTRY_PATH)
    assert ok, f"Official registry failed validation: {errors}"
    assert errors == []
    assert data is not None
    assert len(data["categories"]) == 23
    assert len(data["plugins"]) == 1314

    ids = {p["id"] for p in data["plugins"]}
    assert "superai-28" not in ids
    assert "superai-cut" in ids
    assert "superai-matrix-global" in ids
    assert all(f"superai-{i:02d}" in ids for i in range(1, 17))
    assert all(f"superai-{i:02d}" in ids for i in range(18, 28))
    assert all(f"superai-{i:02d}" in ids for i in range(29, 56))
    assert all(p["repository"].startswith("https://github.com/superai-fan/") for p in data["plugins"])
    flagship_entries = [p for p in data["plugins"] if "/superai-flagship-plugins/tree/main/" in p["repository"]]
    assert len(flagship_entries) == 40


def test_schema_is_valid_draft_2020_12() -> None:
    schema = vr.load_json(vr.DEFAULT_SCHEMA_PATH)
    assert schema["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    assert set(schema["required"]) == vr.REQUIRED_PLUGIN_FIELDS
    assert set(schema["properties"]["category"]["enum"]) == vr.ALLOWED_CATEGORIES
    assert len(schema["properties"]["category"]["enum"]) == 23
    assert set(schema["properties"]["license"]["enum"]) == vr.ALLOWED_LICENSES
    assert set(schema["properties"]["execution_mode"]["enum"]) == vr.ALLOWED_EXECUTION_MODES


@pytest.mark.parametrize(
    "bad_overrides",
    [
        {"id": "superai-28", "slug": "personal-photo-tool"},
        {"id": "superai-99", "slug": "hivision" + "-idphoto"},
        {"id": "superai-99", "summary_en": "Marked personal_fun_only for private testing only."},
        {"id": "superai-99", "name_zh": "SuperAI 智能" + "证件照"},
    ],
)
def test_rejects_excluded_28_and_personal_only_entries(valid_registry: dict, bad_overrides: dict) -> None:
    mutated = copy.deepcopy(valid_registry)
    mutated["plugins"].append(_sample_plugin(**bad_overrides))
    errors = vr.validate_registry_data(mutated)
    assert errors, f"Expected policy rejection for {bad_overrides}"


@pytest.mark.parametrize("bad_license", ["GPL-3.0", "AGPL-3.0", "SSPL-1.0", "Proprietary", "CC-BY-NC-4.0"])
def test_rejects_non_permissive_licenses(valid_registry: dict, bad_license: str) -> None:
    mutated = copy.deepcopy(valid_registry)
    mutated["plugins"].append(_sample_plugin(license=bad_license))
    errors = vr.validate_registry_data(mutated)
    assert any("license" in err for err in errors)


def test_rejects_secret_local_path_and_private_ip_leaks(valid_registry: dict) -> None:
    fake_api_key = "sk-" + "a1b2c3d4e5f6g7h8i9j0"
    fake_win_path = "Z:" + "\\" + "workspace" + "\\secret_tool"
    fake_private_ip = "192.168." + "10.42"

    for leaked_value in (fake_api_key, fake_win_path, fake_private_ip):
        mutated = copy.deepcopy(valid_registry)
        mutated["plugins"].append(
            _sample_plugin(summary_en=f"Plugin diagnostic reference containing {leaked_value} in text.")
        )
        errors = vr.validate_registry_data(mutated)
        assert any("Zero-trust leak violation" in err for err in errors), (
            f"Expected zero-trust leak error for {leaked_value}"
        )


def test_rejects_duplicate_slug_and_duplicate_id(valid_registry: dict) -> None:
    mutated_slug = copy.deepcopy(valid_registry)
    mutated_slug["plugins"].append(_sample_plugin(id="superai-dup", slug="moneyprinter-turbo"))
    errors_slug = vr.validate_registry_data(mutated_slug)
    assert any("duplicate plugin slug" in err for err in errors_slug)

    mutated_id = copy.deepcopy(valid_registry)
    mutated_id["plugins"].append(_sample_plugin(id="superai-01", slug="unique-alt-slug"))
    errors_id = vr.validate_registry_data(mutated_id)
    assert any("duplicate plugin id" in err for err in errors_id)


def test_dynamic_intent_routing_ecommerce_and_video(valid_registry: dict) -> None:
    ecom_hits = vr.match_plugins(valid_registry, "电商", top_k=5)
    assert len(ecom_hits) >= 3
    ecom_slugs = {item["slug"] for item in ecom_hits}
    assert ecom_slugs & {
        "iopaint-studio", "livetalking-studio", "superai-matrix-pro",
        "superai-matrix-global", "style-distiller", "moneyprinter-turbo", "rapidocr-ecom",
    }
    assert all(ecom_hits[i]["score"] >= ecom_hits[i + 1]["score"] for i in range(len(ecom_hits) - 1))

    video_hits = vr.match_plugins(valid_registry, "video", top_k=5)
    assert len(video_hits) >= 3
    video_slugs = {item["slug"] for item in video_hits}
    assert video_slugs & {
        "superai-cut", "moneyprinter-turbo", "narrato-ai",
        "video-lingo", "storydiffusion-comic", "rife-videofix",
    }


def test_cli_validation_and_match_json_output() -> None:
    res_validate = subprocess.run(
        [sys.executable, str(REPO_ROOT / "scripts" / "validate_registry.py")],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert res_validate.returncode == 0, res_validate.stderr
    assert "VALIDATION PASSED: 1314" in res_validate.stdout

    res_match = subprocess.run(
        [sys.executable, str(REPO_ROOT / "scripts" / "validate_registry.py"), "--match", "电商", "--json"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    assert res_match.returncode == 0, res_match.stderr
    payload = json.loads(res_match.stdout)
    assert payload["scene"] == "电商"
    assert payload["count"] >= 3
    assert payload["matches"][0]["invoke_hint"]["endpoint"] == "POST /v1/cloud-tools/invoke"
    assert payload["matches"][0]["repository"].startswith("https://github.com/superai-fan/")
