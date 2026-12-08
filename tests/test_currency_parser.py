
import pytest

import currency_parser

# Mock currency catalogue so tests don't depend on the live API
@pytest.fixture
def mock_currencies(monkeypatch):

    currencies = {
        "USD": "US Dollar",
        "INR": "Indian Rupee",
        "EUR": "Euro",
        "JPY": "Japanese Yen",
        "GBP": "British Pound",
        "AUD": "Australian Dollar",
        "CNY": "Chinese Yuan",
        "SGD": "Singapore Dollar",
        "AED": "United Arab Emirates Dirham"
    }

    monkeypatch.setattr(
        currency_parser,
        "get_supported_currencies",
        lambda: currencies
    )

def test_currency_codes(mock_currencies):

    result = currency_parser.parse_currency_request(
        "100 USD to INR"
    )

    assert result["amount"] == 100
    assert result["from_currency"] == "USD"
    assert result["to_currency"] == "INR"

def test_currency_names(mock_currencies):

    result = currency_parser.parse_currency_request(
        "50 euros to Japanese yen"
    )

    assert result["from_currency"] == "EUR"
    assert result["to_currency"] == "JPY"

def test_plural_currency_names(mock_currencies):

    result = currency_parser.parse_currency_request(
        "100 Australian dollars to Indian rupees"
    )

    assert result["from_currency"] == "AUD"
    assert result["to_currency"] == "INR"

def test_chinese_yuan(mock_currencies):

    result = currency_parser.parse_currency_request(
        "500 Chinese yuan to Japanese yen"
    )

    assert result["from_currency"] == "CNY"
    assert result["to_currency"] == "JPY"

def test_currency_aliases(mock_currencies):

    result = currency_parser.parse_currency_request(
        "200 dollars into rupees"
    )

    assert result["from_currency"] == "USD"
    assert result["to_currency"] == "INR"

def test_invalid_amount(mock_currencies):

    with pytest.raises(ValueError):
        currency_parser.parse_currency_request(
            "0 USD to INR"
        )

def test_invalid_sentence(mock_currencies):

    with pytest.raises(ValueError):
        currency_parser.parse_currency_request(
            "Convert money"
        )