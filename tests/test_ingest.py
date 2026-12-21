from src.ingest import classify


def test_classify_canada_us_trade():
    assert classify("Canada-US trade talks focus on new tariffs", "") == "Canada-US Relations"


def test_classify_ukraine_conflict():
    assert classify("Russia launches new missile attacks in Ukraine", "") == "War & Defense"


def test_classify_macroeconomy():
    assert classify("Central bank holds interest rates as inflation slows", "") == "Macroeconomy"


def test_classify_energy():
    assert classify("Oil prices rise after OPEC production decision", "") == "Energy & Resources"


def test_classify_fallback():
    assert classify("A local community event", "") == "Other"
