
import re
from functools import lru_cache

from currency_api import get_supported_currencies


# Common alternative names and aliases
# These are added only when their currency exists in the API catalogue.
CURRENCY_ALIASES = {

    # US Dollar
    "dollar": "USD",
    "dollars": "USD",
    "us dollar": "USD",
    "us dollars": "USD",
    "american dollar": "USD",
    "american dollars": "USD",

    # Indian Rupee
    "rupee": "INR",
    "rupees": "INR",
    "rs": "INR",
    "indian rupee": "INR",
    "indian rupees": "INR",

    # Euro
    "euro": "EUR",
    "euros": "EUR",

    # Japanese Yen
    "yen": "JPY",
    "japanese yen": "JPY",

    # British Pound
    "pound": "GBP",
    "pounds": "GBP",
    "british pound": "GBP",
    "british pounds": "GBP",

    # Chinese Yuan
    "yuan": "CNY",
    "renminbi": "CNY",
    "chinese yuan": "CNY",
    "chinese renminbi": "CNY",

    # UAE Dirham
    "dirham": "AED",
    "dirhams": "AED",
}


@lru_cache(maxsize=1)
def create_currency_lookup():

    # Fetch dynamically supported currencies
    supported_currencies = get_supported_currencies()

    currency_lookup = {}

    for code, name in supported_currencies.items():

        code = code.upper()
        name = name.lower().strip()

        # Add ISO currency code
        currency_lookup[code.lower()] = code

        # Add official currency name
        currency_lookup[name] = code

        # Generate a simple plural form
        words = name.split()

        last_word = words[-1]

        if last_word.endswith("y") and len(last_word) > 1:
            plural_last_word = last_word[:-1] + "ies"

        elif last_word.endswith(("s", "x", "z", "ch", "sh")):
            plural_last_word = last_word + "es"

        else:
            plural_last_word = last_word + "s"

        plural_name = " ".join(words[:-1] + [plural_last_word])

        currency_lookup[plural_name] = code

    # Add common aliases when their currencies are supported
    for alias, code in CURRENCY_ALIASES.items():

        if code in supported_currencies:
            currency_lookup[alias] = code

    return currency_lookup


def parse_currency_request(user_input):

    # Step 1: Validate input
    if not isinstance(user_input, str) or not user_input.strip():
        raise ValueError(
            "Please enter a valid currency conversion request."
        )

    # Step 2: Normalize input
    text = user_input.lower().strip()
    text = re.sub(r"\s+", " ", text)
    text = text.rstrip("?.!")

    # Step 3: Build dynamic currency lookup
    currency_lookup = create_currency_lookup()

    # Step 4: Prepare recognized currency names
    currency_names = sorted(
        currency_lookup.keys(),
        key=len,
        reverse=True
    )

    currency_pattern = "|".join(
        re.escape(name) for name in currency_names
    )

    # Also allow unknown three-letter codes
    currency_token_pattern = (
        r"(?:" + currency_pattern + r"|[a-z]{3})"
    )

    # Step 5: Define supported sentence structures
    amount_pattern = r"(-?\d+(?:\.\d+)?)"

    # Structure 1:
    # 100 USD to INR
    # Convert 100 dollars into rupees
    # 100 Australian dollars to Indian rupees
    # 500 Chinese yuan to Japanese yen

    pattern1 = (
        r"^(?:(?:please\s+)?(?:convert|exchange|what\s+is|calculate)\s+)?"
        + amount_pattern
        + r"\s+("
        + currency_token_pattern
        + r")\s+(?:to|into|in)\s+("
        + currency_token_pattern
        + r")$"
    )

    # Structure 2:
    # How much INR will I get for 100 USD?

    pattern2 = (
        r"^(?:how\s+much\s+)?("
        + currency_token_pattern
        + r")\s+(?:will\s+i\s+get\s+)?for\s+"
        + amount_pattern
        + r"\s+("
        + currency_token_pattern
        + r")$"
    )

    # Step 6: Match user request
    match = re.fullmatch(pattern1, text)

    if match:

        amount = float(match.group(1))
        source = match.group(2)
        target = match.group(3)

    else:

        match = re.fullmatch(pattern2, text)

        if not match:
            raise ValueError(
                "Please enter a request like "
                "'100 USD to INR' or "
                "'Convert 100 dollars into rupees'."
            )

        target = match.group(1)
        amount = float(match.group(2))
        source = match.group(3)

    # Step 7: Convert recognized names into ISO codes
    source = currency_lookup.get(source, source.upper())
    target = currency_lookup.get(target, target.upper())

    # Step 8: Validate amount
    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")

    # Step 9: Return structured request
    return {
        "amount": amount,
        "from_currency": source,
        "to_currency": target
    }
