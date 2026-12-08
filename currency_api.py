
import requests
import time
import math

from datetime import date
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


BASE_URL = "https://api.frankfurter.dev/v2"

# --------------------------------------------------
# 1. Currency catalogue cache
# --------------------------------------------------

CURRENCY_CACHE = None
CURRENCY_CACHE_EXPIRY = 0

# Catalogue cache: 24 hours
CURRENCY_CACHE_DURATION = 24 * 60 * 60


# --------------------------------------------------
# 2. Exchange rate cache
# --------------------------------------------------

EXCHANGE_RATE_CACHE = {}

# Exchange rate cache: 15 minutes
EXCHANGE_RATE_CACHE_DURATION = 15 * 60


# --------------------------------------------------
# 3. Configure API retry mechanism
# --------------------------------------------------

session = requests.Session()

retry_strategy = Retry(
    total=3,
    connect=3,
    read=3,
    status=3,
    backoff_factor=0.5,
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=["GET"],
    respect_retry_after_header=True,
    raise_on_status=False
)

adapter = HTTPAdapter(max_retries=retry_strategy)

session.mount("https://", adapter)
session.mount("http://", adapter)


# --------------------------------------------------
# 4. Common API request function
# --------------------------------------------------

def make_api_request(url):

    try:
        response = session.get(
            url,
            timeout=(5, 10)
        )

        response.raise_for_status()

        return response.json()

    except requests.exceptions.Timeout:
        raise Exception(
            "Currency API request timed out. Please try again."
        )

    except requests.exceptions.ConnectionError:
        raise Exception(
            "Unable to connect to the currency API. "
            "Please check your internet connection."
        )

    except requests.exceptions.HTTPError as error:

        status_code = error.response.status_code

        if status_code == 429:
            raise Exception(
                "Currency API request limit reached. "
                "Please try again later."
            )

        if status_code == 404:
            raise Exception(
                "Unsupported currency or exchange rate unavailable."
            )

        raise Exception(
            "Currency API is temporarily unavailable. "
            "Please try again later."
        )

    except ValueError:
        raise Exception(
            "Invalid response received from currency API."
        )


# --------------------------------------------------
# 5. Get supported currencies
# --------------------------------------------------

def get_supported_currencies():

    global CURRENCY_CACHE, CURRENCY_CACHE_EXPIRY

    # Return cached catalogue if still valid
    if (
        CURRENCY_CACHE is not None
        and time.time() < CURRENCY_CACHE_EXPIRY
    ):
        return CURRENCY_CACHE

    url = f"{BASE_URL}/currencies"

    data = make_api_request(url)

    if not isinstance(data, list):
        raise Exception(
            "Invalid currency catalogue received from API."
        )

    currencies = {}

    for item in data:

        if not isinstance(item, dict):
            continue

        code = item.get("iso_code")
        name = item.get("name")
        currency_type = item.get("type", "currency")

        # Include actual currencies only
        if (
            code
            and name
            and currency_type == "currency"
        ):
            currencies[code.upper()] = name

    if not currencies:
        raise Exception(
            "No supported currencies were returned."
        )

    # Save catalogue in cache
    CURRENCY_CACHE = currencies

    CURRENCY_CACHE_EXPIRY = (
        time.time() + CURRENCY_CACHE_DURATION
    )

    return currencies


# --------------------------------------------------
# 6. Get exchange rate
# --------------------------------------------------

def get_exchange_rate(from_currency, to_currency):

    from_currency = from_currency.upper().strip()
    to_currency = to_currency.upper().strip()

    # Same currency means rate is always 1
    if from_currency == to_currency:

        return {
            "rate": 1.0,
            "date": date.today().isoformat()
        }

    # Create unique cache key
    cache_key = (from_currency, to_currency)

    current_time = time.time()

    # Check whether cached rate is still valid
    cached_data = EXCHANGE_RATE_CACHE.get(cache_key)

    if (
        cached_data is not None
        and current_time < cached_data["expiry"]
    ):
        return cached_data["data"]

    # Fetch rate from API
    url = (
        f"{BASE_URL}/rate/"
        f"{from_currency}/{to_currency}"
    )

    data = make_api_request(url)

    if not isinstance(data, dict):
        raise Exception(
            "Invalid exchange rate response received from API."
        )

    try:

        rate = float(data["rate"])
        rate_date = data["date"]

        if not math.isfinite(rate) or rate <= 0:
            raise ValueError("Invalid exchange rate.")

        if not rate_date:
            raise ValueError("Missing exchange rate date.")

        exchange_data = {
            "rate": rate,
            "date": rate_date
        }

    except (KeyError, TypeError, ValueError):
        raise Exception(
            "Invalid exchange rate response received from API."
        )

    # Store successful result in cache
    EXCHANGE_RATE_CACHE[cache_key] = {
        "data": exchange_data,
        "expiry": (
            time.time() + EXCHANGE_RATE_CACHE_DURATION
        )
    }

    return exchange_data
