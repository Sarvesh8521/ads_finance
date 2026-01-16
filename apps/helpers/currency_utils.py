from babel.numbers import get_currency_precision
from server.settings import MICRO_SCALE

SCALE = MICRO_SCALE


def micros(value: float) -> int:
    """
    Convert a float currency value to micros (int).
    Example: 1500.75 → 1500750000
    """
    return int(round(value * SCALE))


def de_micros(value: int, currency: str = "INR") -> float:
    """
    Convert a micros value back to float, rounded based on currency rules using Babel.
    """
    if not isinstance(value, int):
        raise TypeError(f"de_micros() expected int, got {type(value).__name__}")
    decimals = get_currency_decimals(currency)
    return round(value / SCALE, decimals)


def get_currency_decimals(currency: str) -> int:
    """
    Get official decimal precision for a given currency using Babel.
    Raises an exception if currency is unknown.
    """
    try:
        return get_currency_precision(currency.upper())
    except:
        raise ValueError(f"Unsupported or invalid currency code: {currency}")


def de_scale(value: int):
    return int(value / SCALE)
