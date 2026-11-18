from __future__ import annotations

import json
import importlib.util
from pathlib import Path

from build_projection_report import build_report


ROOT = Path(__file__).resolve().parents[1]

REQUIRED_FILES = [
    "README.md",
    "README.zh-CN.md",
    "NOTICE",
    "SECURITY.md",
    "docs/assets/sponsoring/wechat-pay.png",
    "docs/assets/sponsoring/alipay.png",
    ".github/FUNDING.yml",
    ".github/workflows/validate.yml",
    "data/taxonomy.json",
    "data/labels.en.json",
    "data/public-sources.json",
    "data/projection-report.json",
    "docs/catalog-audit-2026-07-17.md",
    "exports/README.md",
    "exports/research-engineering-bookmarks-public.html",
    "exports/research-engineering-bookmarks-public-en.html",
    "scripts/build_public_bookmarks.py",
    "scripts/build_projection_report.py",
    "scripts/simulate_user_flow.py",
]

ALLOWED_HTML_EXPORTS = {
    "exports/research-engineering-bookmarks-public.html",
    "exports/research-engineering-bookmarks-public-en.html",
}
FORBIDDEN_SUFFIXES = {".htm", ".jsonl", ".sqlite", ".db"}
FORBIDDEN_PATTERNS = [
    "baidu",
    "百度",
    "文心",
    "ernie",
    "pan.baidu",
    "kms",
    "破解",
    "盗版",
    "茶杯狐",
    "freeok",
    "423down",
    "grizzly",
    "crxsoso",
    "ruancang",
    "musicfree",
    "office tool plus",
    "autodesk8",
    "30aitool",
    "msdn 我告诉你",
    "逆向",
]
LOCAL_URL_PREFIXES = ("http://127.", "http://localhost", "http://192.168.", "https://127.", "https://localhost", "https://192.168.")

PAYPAL_URL = "https://www.paypal.com/ncp/payment/LNTF8KXGJXMZY"


def fail(message: str) -> None:
    raise SystemExit(f"verify failed: {message}")


def require_file(path: str) -> None:
    candidate = ROOT / path
    if not candidate.is_file():
        fail(f"missing required file: {path}")


def verify_required_files() -> None:
    for path in REQUIRED_FILES:
        require_file(path)


def load_json(path: str) -> dict:
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def verify_taxonomy() -> None:
    data = load_json("data/taxonomy.json")
    if data.get("schema_version") != 1:
        fail("taxonomy schema_version must be 1")
    seen = set()
    for item in data.get("taxonomy", []):
        for key in ("id", "label", "zh_label", "description"):
            if not item.get(key):
                fail(f"taxonomy item missing {key}")
        if item["id"] in seen:
            fail(f"duplicate taxonomy id: {item['id']}")
        seen.add(item["id"])
    if len(seen) < 10:
        fail("taxonomy is too thin for the public bookmark catalog")


def verify_sources() -> None:
    try:
        load_builder().validate_sources(load_json("data/public-sources.json"), load_json("data/taxonomy.json"))
    except ValueError as exc:
        fail(str(exc))


def verify_projection_report() -> None:
    sources_data = load_json("data/public-sources.json")
    report = load_json("data/projection-report.json")
    if report != build_report():
        fail("projection report is stale; run scripts/build_projection_report.py")
    if report.get("schema_version") != 1:
        fail("projection report schema_version must be 1")
    public_sources = len(sources_data["sources"])
    if report["source_baseline"]["source_entries"] != sources_data["counts"]["source_entries"]:
        fail("projection report source entry count does not match public-sources.json")
    if report["public_projection"]["public_sources"] != public_sources:
        fail("projection report public source count does not match public-sources.json")
    if report["public_projection"]["html_links"] != public_sources:
        fail("projection report HTML link count does not match public source count")
    if report["boundary"]["catalog_repository"] != "research-bookmarks-public":
        fail("projection report catalog repository boundary is wrong")
    if report["boundary"]["catalog_authority"] != "data/public-sources.json":
        fail("projection report catalog authority is wrong")
    if not report["boundary"]["dependency_mode"].startswith("independent"):
        fail("projection report must declare independent dependency mode")
    if report["audit"]["ownership_pending"] != sum(
        source["ownership"]["status"] == "needs_review" for source in sources_data["sources"]
    ):
        fail("projection report ownership-pending count is wrong")
    for category in [
        "09_philosophy_language_literature_humanities",
        "11_art_design_architecture_media_culture",
        "14_governance_institutions_public_policy",
    ]:
        if report["category_counts"].get(category, 0) == 0:
            fail(f"corrected taxonomy category is empty: {category}")


def verify_no_raw_browser_exports() -> None:
    for path in ROOT.rglob("*"):
        if ".git" in path.parts:
            continue
        if not path.is_file():
            continue
        rel = path.relative_to(ROOT).as_posix()
        if path.suffix.lower() == ".html" and rel not in ALLOWED_HTML_EXPORTS:
            fail(f"raw/private html export is not allowed in public repo: {rel}")
        if path.suffix.lower() in FORBIDDEN_SUFFIXES:
            fail(f"raw/private export-like file is not allowed in public repo: {rel}")


def load_builder():
    spec = importlib.util.spec_from_file_location("build_public_bookmarks", ROOT / "scripts" / "build_public_bookmarks.py")
    if spec is None or spec.loader is None:
        fail("cannot load scripts/build_public_bookmarks.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def verify_generated_bookmarks() -> None:
    builder = load_builder()
    source_count = len(load_json("data/public-sources.json")["sources"])
    for language, path in builder.EXPORTS.items():
        output = path.read_text(encoding="utf-8")
        if builder.build(language=language) != output:
            fail(f"{language} bookmark HTML is not up to date; run scripts/build_public_bookmarks.py")
        lowered = output.lower()
        for pattern in FORBIDDEN_PATTERNS:
            if pattern.lower() in lowered:
                fail(f"forbidden pattern leaked into {language} public HTML: {pattern}")
        for prefix in LOCAL_URL_PREFIXES:
            if prefix in lowered:
                fail(f"local/private URL leaked into {language} public HTML: {prefix}")
        link_count = output.count("<DT><A ")
        if link_count != source_count:
            fail(f"{language} HTML link count {link_count} does not match source count {source_count}")


def verify_language_links() -> None:
    english = (ROOT / "README.md").read_text(encoding="utf-8")
    chinese = (ROOT / "README.zh-CN.md").read_text(encoding="utf-8")
    if "English | [简体中文](README.zh-CN.md)" not in english:
        fail("README.md language switch is missing or inconsistent")
    if "[English](README.md) | 简体中文" not in chinese:
        fail("README.zh-CN.md language switch is missing or inconsistent")


def verify_sponsoring_surface() -> None:
    readmes = {
        "README.md": (ROOT / "README.md").read_text(encoding="utf-8"),
        "README.zh-CN.md": (ROOT / "README.zh-CN.md").read_text(encoding="utf-8"),
    }
    for rel in [
        "docs/assets/sponsoring/wechat-pay.png",
        "docs/assets/sponsoring/alipay.png",
    ]:
        for readme, text in readmes.items():
            if rel not in text:
                fail(f"sponsoring asset is not rendered by {readme}: {rel}")

    for rel in readmes:
        if PAYPAL_URL not in (ROOT / rel).read_text(encoding="utf-8"):
            fail(f"reviewed PayPal channel is missing from {rel}")


def verify_relationship_docs() -> None:
    combined = "\n".join(
        (ROOT / path).read_text(encoding="utf-8")
        for path in [
            "README.md",
            "README.zh-CN.md",
        ]
    )
    for phrase in ["research-bookmarks", "public-safe", "private"]:
        if phrase not in combined:
            fail(f"README boundary missing required phrase: {phrase}")


def main() -> None:
    verify_required_files()
    verify_taxonomy()
    verify_sources()
    verify_projection_report()
    verify_no_raw_browser_exports()
    verify_generated_bookmarks()
    verify_language_links()
    verify_sponsoring_surface()
    verify_relationship_docs()
    print("research-bookmarks-public verification passed")


if __name__ == "__main__":
    main()
