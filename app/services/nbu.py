
from decimal import Decimal, InvalidOperation

import httpx


NBU_API_URL = (
    "https://bank.gov.ua/NBUStatService/"
    "v1/statdirectory/exchangenew"
)

SUPPORTED_CURRENCIES = {"USD", "EUR"}


class NBUServiceError(Exception):
    pass


async def get_exchange_rates() -> dict:
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(
                NBU_API_URL,
                params={"json": ""},
            )
            response.raise_for_status()

        data = response.json()

        if not isinstance(data, list):
            raise ValueError("Unexpected NBU response format")

        rates = {}

        for item in data:
            currency = item.get("cc")

            if currency not in SUPPORTED_CURRENCIES:
                continue

            rate = Decimal(str(item["rate"]))

            if not rate.is_finite() or rate <= 0:
                raise ValueError("Invalid exchange rate")

            rates[currency] = {
                "currency": currency,
                "name": item["txt"],
                "rate": rate,
                "date": item["exchangedate"],
            }

        if not SUPPORTED_CURRENCIES.issubset(rates):
            raise ValueError("Required currency rates are missing")

        return rates

    except httpx.TimeoutException as exc:
        raise NBUServiceError(
            "NBU API request timed out"
        ) from exc

    except httpx.HTTPError as exc:
        raise NBUServiceError(
            "NBU API is unavailable"
        ) from exc

    except (
        ValueError,
        KeyError,
        TypeError,
        AttributeError,
        InvalidOperation,
    ) as exc:
        raise NBUServiceError(
            "Invalid response from NBU API"
        ) from exc
