from src.ingest import classify

def test_classify_technology():
    assert classify("New artificial intelligence research", "") == "Technology"

def test_classify_fallback():
    assert classify("A local community event", "") == "Other"
