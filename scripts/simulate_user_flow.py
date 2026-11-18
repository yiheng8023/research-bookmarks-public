from __future__ import annotations

import re
import sys
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_public_bookmarks  # noqa: E402


class BookmarkHTMLParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[str] = []
        self.folders = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attrs_dict = dict(attrs)
        if tag.lower() == "a" and attrs_dict.get("href"):
            self.links.append(attrs_dict["href"] or "")
        if tag.lower() == "h3":
            self.folders += 1


def fail(message: str) -> None:
    print(f"USER FLOW FAILED: {message}", file=sys.stderr)
    raise SystemExit(1)


def verify_export(language: str, output: Path, expected_links: Counter) -> int:
    generated = build_public_bookmarks.build(language=language)
    if not output.is_file():
        fail("generated bookmark HTML is missing")
    existing = output.read_text(encoding="utf-8")
    if generated != existing:
        fail("generated bookmark HTML is not deterministic or not up to date")

    parser = BookmarkHTMLParser()
    parser.feed(existing)
    if Counter(parser.links) != expected_links:
        fail(f"{language} exported URLs do not match catalogue records")
    for url in parser.links:
        build_public_bookmarks.validate_url(url, https_only=True)
    if len(parser.links) < 100:
        fail("public projection is too thin to be useful")
    if parser.folders < 10:
        fail("public projection lacks a meaningful folder taxonomy")

    lowered = existing.lower()
    for pattern in build_public_bookmarks.FORBIDDEN_PATTERNS:
        if pattern.lower() in lowered:
            fail(f"forbidden public-safety pattern leaked: {pattern}")
    for prefix in build_public_bookmarks.LOCAL_URL_PREFIXES:
        if prefix in lowered:
            fail(f"local/private URL prefix leaked: {prefix}")
    if re.search(r"(?i)(password|secret|token|api[_-]?key|sessionid|cookie)\s*[:=]", existing):
        fail("credential-looking text leaked into exported bookmarks")

    print(f"USER FLOW OK ({language}): {len(parser.links)} public-safe links across {parser.folders} bookmark folders")
    return parser.folders


def main() -> None:
    sources = build_public_bookmarks.load_json(build_public_bookmarks.DEFAULT_SOURCES)["sources"]
    expected_links = Counter(source["url"] for source in sources)
    folder_counts = {
        verify_export(language, output, expected_links)
        for language, output in build_public_bookmarks.EXPORTS.items()
    }
    if len(folder_counts) != 1:
        fail("public bookmark editions have different folder counts")


if __name__ == "__main__":
    main()
