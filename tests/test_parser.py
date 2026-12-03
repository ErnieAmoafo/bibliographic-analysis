import pytest
from src.clean_data import normalize_place, normalize_publisher, parse_year_008


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("Accra, Ghana", "Accra"),
        ("Accra-North, Ghana", "Accra"),
        ("Accra?", "Accra"),
        ("Legon [Ghana", "Legon"),
        ("Kumasi, Ghana", "Kumasi"),
        ("Ghana", "Ghana (Unspecified City)"),
        ("[S.l.]", "Unknown (s.l.)"),
        ("Aboso, Ghana", "Aboso"),
        (None, None),
    ],
)
def test_normalize_place(raw, expected):
    assert normalize_place(raw) == expected


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("Ghana Universities Press,", "Ghana Universities Press"),
        ("s.n.,", "Unknown (s.n.)"),
        ("[s.n.]", "Unknown (s.n.)"),
        ("Sedco, ", "Sedco"),
        (None, None),
    ],
)
def test_normalize_publisher(raw, expected):
    assert normalize_publisher(raw) == expected


def test_parse_year_008_exact():
    raw_008 = "000131s1925    gh abf       f000 0 eng  "
    assert parse_year_008(raw_008) == (1925, "exact")


def test_parse_year_008_uncertain():
    raw_008 = "000131s19uu    gh abf       f000 0 eng  "
    assert parse_year_008(raw_008) == (None, "uncertain")


def test_parse_year_008_missing():
    assert parse_year_008(None) == (None, "missing")