"""Unit tests for the currency parsing helper in slc_bot.

Run with: pytest test_parse_currency.py
These tests do not touch Playwright or the SLC portal — they exercise
the small pure-Python helper that normalises the scraped text values.
"""

import pytest

from slc_bot import parse_currency


@pytest.mark.parametrize(
    "raw,expected",
    [
        ("£1,234.56", 1234.56),
        ("£0.00", 0.0),
        ("1234.5", 1234.5),
        ("  £ 99.99  ", 99.99),
        ("-£10", -10.0),
        ("£1,000,000", 1_000_000.0),
    ],
)
def test_parse_currency_valid(raw, expected):
    assert parse_currency(raw) == pytest.approx(expected)


@pytest.mark.parametrize("raw", ["", "   ", "not a number", "£abc", None])
def test_parse_currency_invalid_returns_none(raw):
    assert parse_currency(raw) is None
