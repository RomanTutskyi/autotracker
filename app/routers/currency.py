
from decimal import Decimal, ROUND_HALF_UP

from fastapi import APIRouter, Depends, HTTPException, Query

from app.security import verify_api_key
from app.services.nbu import (
    NBUServiceError,
    SUPPORTED_CURRENCIES,
    get_exchange_rates,
)


router = APIRouter(
    prefix="/currency",
    tags=["Currency"],
    dependencies=[Depends(verify_api_key)],
    responses={
        401: {"description": "Unauthorized"},
        503: {"description": "External service unavailable"},
    },
)


async def load_rates():
    try:
        return await get_exchange_rates()

    except NBUServiceError as exc:
        raise HTTPException(
            status_code=503,
            detail=str(exc),
        ) from exc


@router.get("/rates")
async def get_rates():
    rates = await load_rates()

    return {
        "source": "National Bank of Ukraine",
        "base_currency": "UAH",
        "rates": rates,
    }


@router.get("/convert")
async def convert_currency(
    amount: Decimal = Query(
        ..., ge=0, le=1000000000, decimal_places=2
    ),
    currency: str = Query(
        "USD", min_length=3, max_length=3
    ),
):
    currency = currency.upper()

    if currency not in SUPPORTED_CURRENCIES:
        raise HTTPException(
            status_code=400,
            detail="Supported currencies: USD, EUR",
        )

    rates = await load_rates()
    selected_rate = rates[currency]

    rate = selected_rate["rate"]

    converted_amount = (amount / rate).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP,
    )

    return {
        "source": "National Bank of Ukraine",
        "original_amount": amount,
        "original_currency": "UAH",
        "converted_amount": converted_amount,
        "target_currency": currency,
        "exchange_rate": rate,
        "exchange_date": selected_rate["date"],
    }
