from src.media_library import _license_allowed


def test_commons_reuse_licenses_are_allowed():
    assert _license_allowed("CC BY 4.0")
    assert _license_allowed("CC BY-SA 4.0")
    assert _license_allowed("Public domain")
    assert _license_allowed("CC0")


def test_noncommercial_and_unknown_licenses_are_not_allowed():
    assert not _license_allowed("CC BY-NC 4.0")
    assert not _license_allowed("All rights reserved")
    assert not _license_allowed("")
