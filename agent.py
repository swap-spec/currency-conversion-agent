
from currency_parser import parse_currency_request
from currency_api import get_exchange_rate


def run_currency_agent(user_input):

    try:
        # Step 1: Parse the user's request
        request = parse_currency_request(user_input)

        amount = request["amount"]
        from_currency = request["from_currency"]
        to_currency = request["to_currency"]

        # Step 2: Validate currency codes
        supported_currencies = {
            "USD", "INR", "EUR", "JPY", "GBP",
            "AUD", "CAD", "CHF", "CNY", "SGD",
            "NZD", "AED", "SAR", "KRW", "THB"
        }

        if from_currency not in supported_currencies:
            return {
                "success": False,
                "error": f"Unsupported currency: {from_currency}. "
                         "Please enter a valid currency."
            }

        if to_currency not in supported_currencies:
            return {
                "success": False,
                "error": f"Unsupported currency: {to_currency}. "
                         "Please enter a valid currency."
            }

        # Step 3: Fetch exchange rate
        try:
            exchange_data = get_exchange_rate(
                from_currency,
                to_currency
            )

            rate = exchange_data["rate"]
            rate_date = exchange_data["date"]

        except Exception:
            return {
                "success": False,
                "error": "Unable to fetch live exchange rates. "
                         "Please check your internet connection "
                         "and try again."
            }

        # Step 4: Calculate using Python
        converted_amount = amount * rate

        # Step 5: Return result
        return {
            "success": True,
            "amount": amount,
            "from_currency": from_currency,
            "to_currency": to_currency,
            "converted_amount": round(converted_amount, 2),
            "exchange_rate": rate,
            "rate_date": rate_date
        }

    except Exception as error:

        return {
            "success": False,
            "error": str(error)
        }
