from __future__ import annotations

import argparse
import html
import json
import re
import sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlparse

from bookmark_urls import validate_url

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TAXONOMY = ROOT / "data" / "taxonomy.json"
DEFAULT_SOURCES = ROOT / "data" / "public-sources.json"
DEFAULT_OUTPUT = ROOT / "exports" / "research-engineering-bookmarks-public.html"
DEFAULT_ENGLISH_LABELS = ROOT / "data" / "labels.en.json"
EXPORTS = {"zh-CN": DEFAULT_OUTPUT, "en": DEFAULT_OUTPUT.with_name("research-engineering-bookmarks-public-en.html")}
HAN_TEXT = re.compile(r"[\u3400-\u9fff\uf900-\ufaff\U00020000-\U0002fa1f]")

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

LOCAL_URL_PREFIXES = (
    "http://127.",
    "http://localhost",
    "http://192.168.",
    "https://127.",
    "https://localhost",
    "https://192.168.",
)

ADMISSION_BY_SOURCE_TYPE = {
    "official_product_site": "official_source",
    "official_documentation": "official_source",
    "canonical_repository": "canonical_project",
    "primary_institutional_source": "public_institution",
    "standards_body": "public_institution",
    "public_knowledge_resource": "reviewed_public_reference",
    "community_reference": "reviewed_public_reference",
    "secondary_reference": "reviewed_public_reference",
}
OFFICIAL_SOURCE_TYPES = {
    "official_product_site",
    "official_documentation",
    "canonical_repository",
    "primary_institutional_source",
    "standards_body",
}
ALLOWED_OWNERSHIP_STATUS = {"needs_review", "brand_verified", "legal_entity_verified"}
ALLOWED_HEALTH_STATUS = {"reachable", "automation_limited", "needs_follow_up", "not_checked"}


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def taxonomy_map(taxonomy: dict) -> dict[str, dict]:
    seen: set[str] = set()
    mapped: dict[str, dict] = {}
    for item in taxonomy.get("taxonomy", []):
        item_id = item.get("id")
        if not item_id:
            raise ValueError("taxonomy item missing id")
        if item_id in seen:
            raise ValueError(f"duplicate taxonomy id: {item_id}")
        seen.add(item_id)
        mapped[item_id] = item
    return mapped


def validate_source(source: dict, categories: dict[str, dict]) -> None:
    for key in (
        "id", "title", "url", "canonical_url", "canonical_host", "category", "subdomain",
        "product", "entry_role", "market_scope", "ownership", "review_status",
        "source_type", "admission_basis", "public_safe", "official_or_canonical",
        "last_checked_at", "url_health", "evidence_links",
    ):
        if key not in source:
            raise ValueError(f"source missing {key}: {source!r}")
    if source["category"] not in categories:
        raise ValueError(f"unknown category for {source['id']}: {source['category']}")
    if source["category"] == "00_workspace_common_entrypoints":
        raise ValueError(f"workspace is a private projection view: {source['id']}")
    if any(token in source["title"] for token in ["中国站", "国际站", "国内入口", "国际入口", "海外"]):
        raise ValueError(f"region label belongs in market_scope, not canonical title: {source['id']}")
    parsed = urlparse(source["url"])
    validate_url(source["url"], https_only=True)
    if parsed.scheme != "https" or not parsed.netloc:
        raise ValueError(f"public bookmark URL must be https: {source['id']}")
    if source["url"].lower().startswith(LOCAL_URL_PREFIXES):
        raise ValueError(f"local/private URL leaked: {source['id']}")
    if source["canonical_url"] != source["url"]:
        raise ValueError(f"url and canonical_url must match in public truth: {source['id']}")
    if source["canonical_host"] != parsed.netloc.lower():
        raise ValueError(f"canonical_host does not match URL: {source['id']}")
    if source["public_safe"] is not True:
        raise ValueError(f"source must be public_safe=true: {source['id']}")
    if source["source_type"] not in ADMISSION_BY_SOURCE_TYPE:
        raise ValueError(f"unsupported source_type for {source['id']}: {source['source_type']}")
    if source["admission_basis"] != ADMISSION_BY_SOURCE_TYPE[source["source_type"]]:
        raise ValueError(f"admission basis conflicts with source type: {source['id']}")
    expected_official = source["source_type"] in OFFICIAL_SOURCE_TYPES
    if source["official_or_canonical"] is not expected_official:
        raise ValueError(f"official_or_canonical conflicts with source_type: {source['id']}")
    ownership = source["ownership"]
    if ownership.get("status") not in ALLOWED_OWNERSHIP_STATUS:
        raise ValueError(f"invalid ownership status: {source['id']}")
    if ownership.get("status") != "needs_review" and not ownership.get("evidence_links"):
        raise ValueError(f"verified ownership lacks evidence: {source['id']}")
    if ownership.get("status") != "needs_review" and not ownership.get("operator"):
        raise ValueError(f"verified ownership lacks operator: {source['id']}")
    if ownership.get("status") == "legal_entity_verified" and not ownership.get("legal_entity"):
        raise ValueError(f"verified ownership lacks legal entity: {source['id']}")
    if source["url_health"].get("status") not in ALLOWED_HEALTH_STATUS:
        raise ValueError(f"invalid url health status: {source['id']}")
    evidence_links = source["evidence_links"]
    if not isinstance(evidence_links, list) or not evidence_links:
        raise ValueError(f"public admission requires an evidence link: {source['id']}")
    # Supporting links are published in the JSON even when omitted from the HTML.
    for links in (evidence_links, ownership.get("evidence_links", []), source.get("previous_urls", [])):
        if not isinstance(links, list) or not all(isinstance(url, str) for url in links):
            raise ValueError(f"invalid supporting URL list: {source['id']}")
        for url in links:
            validate_url(url, https_only=True)
    final_url = source["url_health"].get("final_url")
    if final_url is not None:
        validate_url(final_url, https_only=True)
    blob = " ".join(str(source.get(key, "")) for key in ("id", "title", "url", "source_type")).lower()
    for pattern in FORBIDDEN_PATTERNS:
        if pattern.lower() in blob:
            raise ValueError(f"forbidden pattern leaked into public source {source['id']}: {pattern}")


def validate_sources(data: dict, taxonomy: dict) -> list[dict]:
    if data.get("schema_version") != 2:
        raise ValueError("public sources schema_version must be 2")
    categories = taxonomy_map(taxonomy)
    seen_ids: set[str] = set()
    seen_urls: set[str] = set()
    sources = data.get("sources", [])
    if data.get("counts", {}).get("public_sources") != len(sources):
        raise ValueError("public source count does not match catalogue records")
    if len(sources) < 100:
        raise ValueError("public bookmark projection should contain at least 100 sources")
    for source in sources:
        validate_source(source, categories)
        if source["id"] in seen_ids:
            raise ValueError(f"duplicate source id: {source['id']}")
        if source["url"] in seen_urls:
            raise ValueError(f"duplicate source URL: {source['url']}")
        seen_ids.add(source["id"])
        seen_urls.add(source["url"])
    return sources


def english_label(value: str | None, context: str) -> str:
    if not isinstance(value, str) or not value.strip() or HAN_TEXT.search(value):
        raise ValueError(f"English label required for {context}")
    return value


def render_bookmarks(
    taxonomy: dict, sources: list[dict], *, language: str = "zh-CN", english_labels: dict | None = None,
) -> str:
    categories = taxonomy_map(taxonomy)
    use_english = language == "en"
    labels = (english_labels if english_labels is not None else load_json(DEFAULT_ENGLISH_LABELS)) if use_english else {}
    titles = {
        source["id"]: english_label(labels["titles"].get(source["id"], source["title"]), source["id"])
        if use_english else source["title"]
        for source in sources
    }
    subdomains = {source["subdomain"] for source in sources}
    folder_labels = {
        name: english_label(labels["subdomains"].get(name), f"folder {name!r}") if use_english else name
        for name in subdomains
    }
    scopes_by_title: dict[str, set[str]] = defaultdict(set)
    for source in sources:
        scopes_by_title[titles[source["id"]]].add(source["market_scope"])
    if use_english:
        region_labels = {"mainland_china": " (Mainland China)", "international": " (International)", "global": " (Global)"}
    else:
        region_labels = {"mainland_china": "（国内版）", "international": "（国际版）", "global": "（全球）"}
    by_category: dict[str, list[dict]] = defaultdict(list)
    for source in sources:
        by_category[source["category"]].append(source)

    root_title = "Research and Engineering Public Sources"
    if use_english:
        root_title += " (English)"
    lines = [
        "<!DOCTYPE NETSCAPE-Bookmark-file-1>",
        "<!-- Public-safe generated bookmark projection. Edit data/public-sources.json, then run scripts/build_public_bookmarks.py. -->",
        '<META HTTP-EQUIV="Content-Type" CONTENT="text/html; charset=UTF-8">',
        f"<TITLE>{root_title}</TITLE>",
        f"<H1>{root_title}</H1>",
        "<DL><p>",
        f'    <DT><H3 PERSONAL_TOOLBAR_FOLDER="true">{root_title}</H3>',
        "    <DL><p>",
    ]

    ordered = sorted(categories.values(), key=lambda item: (item.get("order", 999), item["id"]))
    for category in ordered:
        # Follow the same curated order in both languages, independent of spelling.
        bucket = by_category.get(category["id"], [])
        if not bucket:
            continue
        if use_english:
            label = english_label(category.get("label"), category["id"])
        else:
            label = category.get("zh_label") or category.get("label") or category["id"]
        lines.append(f"        <DT><H3>{html.escape(label, quote=False)}</H3>")
        lines.append("        <DL><p>")
        by_type: dict[str, list[dict]] = defaultdict(list)
        for source in bucket:
            by_type[source["subdomain"]].append(source)
        for subdomain in by_type:
            lines.append(f"            <DT><H3>{html.escape(folder_labels[subdomain], quote=False)}</H3>")
            lines.append("            <DL><p>")
            for source in by_type[subdomain]:
                label = titles[source["id"]]
                if len(scopes_by_title[label]) > 1:
                    scope = source["market_scope"]
                    separator = f" ({scope})" if use_english else f"（{scope}）"
                    label += region_labels.get(scope, separator)
                # Edge can import &#x27; literally in bookmark text. Keep quotes in text nodes.
                title = html.escape(label, quote=False)
                url = html.escape(source["url"], quote=True)
                lines.append(f'                <DT><A HREF="{url}">{title}</A>')
            lines.append("            </DL><p>")
        lines.append("        </DL><p>")
    lines.extend(["    </DL><p>", "</DL><p>", ""])
    return "\n".join(lines)


def build(
    taxonomy_path: Path = DEFAULT_TAXONOMY, sources_path: Path = DEFAULT_SOURCES, *, language: str = "zh-CN",
) -> str:
    taxonomy = load_json(taxonomy_path)
    sources_data = load_json(sources_path)
    sources = validate_sources(sources_data, taxonomy)
    return render_bookmarks(taxonomy, sources, language=language)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--taxonomy", type=Path, default=DEFAULT_TAXONOMY)
    parser.add_argument("--sources", type=Path, default=DEFAULT_SOURCES)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--language", choices=EXPORTS, help="Generate or check only the selected edition.")
    parser.add_argument("--check", action="store_true", help="Fail if the selected HTML export is not up to date.")
    args = parser.parse_args(argv)

    selected = (args.language,) if args.language else (("zh-CN",) if args.output else tuple(EXPORTS))
    artifacts = {
        args.output or EXPORTS[language]: build(args.taxonomy, args.sources, language=language)
        for language in selected
    }
    for output, rendered in artifacts.items():
        if args.check:
            existing = output.read_text(encoding="utf-8") if output.is_file() else None
            if existing != rendered:
                print(f"bookmark export is not up to date: {output}", file=sys.stderr)
                return 1
            print(f"public bookmark export is up to date: {output.name}")
        else:
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(rendered, encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
