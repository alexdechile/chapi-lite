import pytest

from src.utils.rut import compute_dv, is_valid_rut, normalize_rut, sanitize_filename_part, validate_rut


def test_normalize_rut():
    assert normalize_rut(" 12.345.678-5 ") == "12345678-5"
    assert normalize_rut("11111111k") == "11111111-K"
    assert normalize_rut("76.543.210-k") == "76543210-K"


def test_compute_dv_and_validation():
    assert compute_dv("12345678") == "5"
    assert compute_dv("11111111") == "1"
    assert is_valid_rut("12.345.678-5")
    assert is_valid_rut("11111111-1")
    assert not is_valid_rut("12345678-9")
    assert not is_valid_rut("abc-1")
    assert not is_valid_rut("")


def test_validate_rut_raises_on_invalid():
    assert validate_rut("12.345.678-5") == "12345678-5"
    with pytest.raises(ValueError):
        validate_rut("12345678-0")


def test_sanitize_filename_part_prevents_traversal():
    assert sanitize_filename_part("../../etc/passwd") == "etc_passwd"
    assert sanitize_filename_part("12345678-5") == "12345678-5"
    assert sanitize_filename_part("///") == "unknown"
