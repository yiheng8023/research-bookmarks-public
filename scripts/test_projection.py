"""Regression checks for public bookmark exports using only public catalogue data."""
import copy
from unittest.mock import patch

import build_public_bookmarks as builder
import verify


def main() -> None:
    data = builder.load_json(builder.DEFAULT_SOURCES)
    taxonomy = builder.load_json(builder.DEFAULT_TAXONOMY)
    sources = builder.validate_sources(data, taxonomy)
    rendered = builder.render_bookmarks(taxonomy, sources)
    for product in ["WorkBuddy", "Qoder", "TRAE"]:
        assert product + "（国内版）" in rendered and product + "（国际版）" in rendered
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
