from src.intelligence import analyze_sector_impact, build_watchlist


def test_sector_scan_detects_energy_and_automotive():
    result = analyze_sector_impact(
        "Canada-US tariffs on crude oil and automotive imports",
        [],
    )
    sectors = {item["sector"] for item in result["sector_impacts"]}
    assert "Energy & Oil" in sectors
    assert "Automotive & Transport" in sectors


def test_watchlist_matches_canada_us_trade():
    articles = [{
        "title": "Canada and United States discuss new trade tariffs",
        "summary": "CUSMA negotiations focus on cross-border trade.",
        "publisher": "Test",
        "url": "https://example.com/story",
    }]
    rows = build_watchlist(articles)
    canada = next(row for row in rows if row["topic"] == "Canada-US trade & CUSMA")
    assert canada["count"] == 1
    assert canada["latest"]["publisher"] == "Test"


def test_watchlist_empty_dataset():
    assert all(row["count"] == 0 for row in build_watchlist([]))
