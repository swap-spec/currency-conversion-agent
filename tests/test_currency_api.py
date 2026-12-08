
import pytest
import requests

import currency_api

from currency_api import (
    get_supported_currencies,
    get_exchange_rate
)


# Reset caches before every test
@pytest.fixture(autouse=True)
def clear_caches():

    currency_api.CURRENCY_CACHE = None
    currency_api.CURRENCY_CACHE_EXPIRY = 0
    currency_api.EXCHANGE_RATE_CACHE.clear()


# Test 1: Successfully retrieve supported currencies
def test_get_supported_currencies(monkeypatch):

    class MockResponse:

        def raise_for_status(self):
            pass

        def json(self):
            return [
                {
                    "iso_code": "USD",
                    "name": "United States Dollar",
                    "type": "currency"
                },
                {
                    "iso_code": "INR",
                    "name": "Indian Rupee",
                    "type": "currency"
                }
            ]

    monkeypatch.setattr(
        currency_api.session,
        "get",
        lambda *args, **kwargs: MockResponse()
    )

    result = get_supported_currencies()

    assert result["USD"] == "United States Dollar"
    assert result["INR"] == "Indian Rupee"


# Test 2: Successfully retrieve exchange rate
def test_get_exchange_rate(monkeypatch):

    class MockResponse:

        def raise_for_status(self):
            pass

        def json(self):
            return {
                "rate": 92.8,
                "date": "2026-12-05"
            }

    monkeypatch.setattr(
        currency_api.session,
        "get",
        lambda *args, **kwargs: MockResponse()
    )

    result = get_exchange_rate("USD", "INR")

    assert result["rate"] == 92.8
    assert result["date"] == "2026-12-05"


# Test 3: Same currency should return rate 1
def test_same_currency_conversion():

    result = get_exchange_rate("USD", "USD")

    assert result["rate"] == 1.0


# Test 4: API timeout handling
def test_api_timeout(monkeypatch):

    def mock_get(*args, **kwargs):
        raise requests.exceptions.Timeout()

    monkeypatch.setattr(
        currency_api.session,
        "get",
        mock_get
    )

    with pytest.raises(Exception, match="timed out"):
        get_supported_currencies()


# Test 5: API connection failure
def test_api_connection_failure(monkeypatch):

    def mock_get(*args, **kwargs):
        raise requests.exceptions.ConnectionError()

    monkeypatch.setattr(
        currency_api.session,
        "get",
        mock_get
    )

    with pytest.raises(Exception, match="Unable to connect"):
        get_supported_currencies()


# Test 6: Unsupported currency / HTTP 404
def test_unsupported_currency(monkeypatch):

    class MockResponse:

        def raise_for_status(self):

            response = requests.Response()
            response.status_code = 404

            raise requests.exceptions.HTTPError(
                response=response
            )

    monkeypatch.setattr(
        currency_api.session,
        "get",
        lambda *args, **kwargs: MockResponse()
    )

    with pytest.raises(
        Exception,
        match="Unsupported currency"
    ):
        get_exchange_rate("USD", "ABC")


# Test 7: Invalid API response
def test_invalid_api_response(monkeypatch):

    class MockResponse:

        def raise_for_status(self):
            pass

        def json(self):
            return {
                "invalid": "response"
            }

    monkeypatch.setattr(
        currency_api.session,
        "get",
        lambda *args, **kwargs: MockResponse()
    )

    with pytest.raises(
        Exception,
        match="Invalid exchange rate response"
    ):
        get_exchange_rate("USD", "INR")
