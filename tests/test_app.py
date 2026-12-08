
import app as app_module


def test_home_page_loads():
    """Check that the homepage opens successfully."""

    client = app_module.app.test_client()

    response = client.get("/")

    assert response.status_code == 200
    assert b"Currency Converter Agent" in response.data


def test_successful_currency_conversion(monkeypatch):
    """Check that the conversion endpoint returns a successful result."""

    def mock_agent(user_input):
        return {
            "success": True,
            "amount": 100.0,
            "from_currency": "USD",
            "to_currency": "INR",
            "converted_amount": 9280.0,
            "exchange_rate": 92.8,
            "rate_date": "2026-12-05"
        }

    monkeypatch.setattr(
        app_module,
        "run_currency_agent",
        mock_agent
    )

    client = app_module.app.test_client()

    response = client.post(
        "/convert",
        json={"user_input": "100 USD to INR"}
    )

    assert response.status_code == 200

    result = response.get_json()

    assert result["success"] is True
    assert result["converted_amount"] == 9280.0
    assert result["from_currency"] == "USD"
    assert result["to_currency"] == "INR"


def test_empty_request():
    """Check that an empty request is rejected."""

    client = app_module.app.test_client()

    response = client.post(
        "/convert",
        json={"user_input": ""}
    )

    assert response.status_code == 400
    assert response.get_json()["success"] is False


def test_invalid_conversion(monkeypatch):
    """Check that an invalid conversion returns an error."""

    def mock_agent(user_input):
        return {
            "success": False,
            "error": "Unsupported currency: ABC."
        }

    monkeypatch.setattr(
        app_module,
        "run_currency_agent",
        mock_agent
    )

    client = app_module.app.test_client()

    response = client.post(
        "/convert",
        json={"user_input": "100 ABC to USD"}
    )

    assert response.status_code == 400

    result = response.get_json()

    assert result["success"] is False
    assert "Unsupported currency" in result["error"]


def test_missing_request_data():
    """Check that a request without JSON data is rejected."""

    client = app_module.app.test_client()

    response = client.post("/convert")

    assert response.status_code == 400
    assert response.get_json()["success"] is False
