from apps.patient.application.sanitizer import mask_ssn


def test_mask_ssn_last_four():
    assert mask_ssn("000-12-3456") == "***-**-3456"


def test_mask_ssn_digits_only():
    assert mask_ssn("000123456") == "***-**-3456"


def test_mask_ssn_none():
    assert mask_ssn(None) is None
