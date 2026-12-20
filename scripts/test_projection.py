"""Regression checks for public bookmark exports using only public catalogue data."""
import copy
import re
from unittest.mock import patch

import build_public_bookmarks as builder
import verify


def main() -> None:
    data = builder.load_json(builder.DEFAULT_SOURCES)
    taxonomy = builder.load_json(builder.DEFAULT_TAXONOMY)
    sources = builder.validate_sources(data, taxonomy)
    rendered = builder.render_bookmarks(taxonomy, sources)
    english = builder.render_bookmarks(taxonomy, sources, language="en")
    for product in ["WorkBuddy", "Qoder", "TRAE"]:
        assert rendered.index(product + "（国内版）") < rendered.index(product + "（国际版）")
        assert english.index(product + " (Mainland China)") < english.index(product + " (International)")
    assert "<H3>Coding agents &amp; tools</H3>" in english and ">Tencent Hunyuan</A>" in english
    # Folder boundaries and link order must not depend on localized display text.
    structure = r'<H3\b|</DL>|<A HREF="[^"]+">'
    assert re.findall(structure, rendered) == re.findall(structure, english)
    for edition in (rendered, english):
        assert edition.count('<H3 PERSONAL_TOOLBAR_FOLDER="true">') == 1
        assert edition.count('<A HREF="https://pi.dev/">Pi Coding Agent</A>') == 1
        assert ">Oxford Learner's Dictionaries</A>" in edition
        assert ">Google Arts &amp; Culture</A>" in edition
    labels = builder.load_json(builder.DEFAULT_ENGLISH_LABELS)
    del labels["subdomains"]["AI 编程与工具"]
    try:
        builder.render_bookmarks(taxonomy, sources, language="en", english_labels=labels)
    except ValueError as exc:
        assert "English label required" in str(exc)
    else:
        raise AssertionError("English export accepted a missing folder translation")
    assert all("（国内版）" not in source["title"] for source in sources), "regional labels belong to the browser display"
    base = next(source for source in sources if source["url"] == "https://www.workbuddy.cn/")
    categories = builder.taxonomy_map(taxonomy)
    for url in ["https://10.1.2.3/", "https://172.31.0.1/", "https://[::1]/", "https://[fc00::1]/", "https://localhost./", "https://box.local/", "https://reader:example@example.org/"]:
        candidate = dict(base, url=url, canonical_url=url, canonical_host=builder.urlparse(url).netloc)
        try:
            builder.validate_source(candidate, categories)
        except ValueError:
            pass
        else:
            raise AssertionError("private or credential URL was admitted")
    builder.validate_url("https://localhost.example.org/", https_only=True)
    for candidate, expected_error in [
        (dict(base, admission_basis="pending"), "admission basis"),
        (dict(base, admission_basis="reviewed_public_reference"), "admission basis"),
        (dict(base, evidence_links=[]), "requires an evidence link"),
        (dict(base, ownership=dict(base["ownership"], evidence_links=["https://localhost/"])), "local"),
        (dict(base, previous_urls=["https://localhost/"]), "local"),
        (dict(base, url_health=dict(base["url_health"], final_url="https://localhost/")), "local"),
    ]:
        try:
            builder.validate_source(candidate, categories)
        except ValueError as exc:
            assert expected_error in str(exc)
        else:
            raise AssertionError("unreviewed source was admitted")
    wrong_count = dict(data, counts=dict(data["counts"], public_sources=len(sources) + 1))
    try:
        builder.validate_sources(wrong_count, taxonomy)
    except ValueError:
        pass
    else:
        raise AssertionError("stale catalogue count was accepted")
    wrong_owner = copy.deepcopy(base)
    wrong_owner["ownership"]["status"] = "legal_entity_verified"
    wrong_owner["ownership"]["legal_entity"] = None
    try:
        builder.validate_source(wrong_owner, categories)
    except ValueError:
        pass
    else:
        raise AssertionError("empty verified legal entity was accepted")
    report = verify.load_json("data/projection-report.json")
    report["source_type_counts"]["official_product_site"] += 1
    real_load = verify.load_json
    with patch.object(verify, "load_json", side_effect=lambda path: report if path == "data/projection-report.json" else real_load(path)):
        try:
            verify.verify_projection_report()
        except SystemExit as exc:
            assert "report is stale" in str(exc)
        else:
            raise AssertionError("stale aggregate report was accepted")
    print("public projection regression checks: PASS")


if __name__ == "__main__":
    main()
