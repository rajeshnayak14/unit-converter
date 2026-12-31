"""Unit-conversion domain logic.

Stateless unit registry, conversion math, absolute-zero thresholds,
half-up rounding, and validation helpers. Used by the Flask API and
mirrored by the frontend for instant local conversions.
"""

from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

PLACES = 4
QUANT = Decimal(1).scaleb(-PLACES)  # Decimal("0.0001")

# Internal unit keys are lowercase: the API accepts only lowercase
# parameter values. Length/weight use a factor against the base unit
# (meter / kilogram); temperature uses formula metadata because no
# single base factor works across its units.
UNITS = {
    "length": {
        "meter": {"factor": Decimal("1"), "label": "meter"},
        "kilometer": {"factor": Decimal("1000"), "label": "kilometer"},
        "centimeter": {"factor": Decimal("0.01"), "label": "centimeter"},
        "mile": {"factor": Decimal("1609.344"), "label": "mile"},
        "foot": {"factor": Decimal("0.3048"), "label": "foot"},
        "inch": {"factor": Decimal("0.0254"), "label": "inch"},
    },
    "weight": {
        "kilogram": {"factor": Decimal("1"), "label": "kilogram"},
        "gram": {"factor": Decimal("0.001"), "label": "gram"},
        "pound": {"factor": Decimal("0.45359237"), "label": "pound"},
        "ounce": {"factor": Decimal("0.028349523125"), "label": "ounce"},
    },
    "temperature": {
        "celsius": {"label": "Celsius", "absolute_zero": Decimal("-273.15")},
        "fahrenheit": {"label": "Fahrenheit", "absolute_zero": Decimal("-459.67")},
        "kelvin": {"label": "Kelvin", "absolute_zero": Decimal("0")},
    },
}

CATEGORIES = ("length", "weight", "temperature")


def category_units(category):
    """Ordered [(key, label), ...] of units for a category, or None."""
    units = UNITS.get(category)
    if units is None:
        return None
    return [(key, info["label"]) for key, info in units.items()]


def is_valid_unit(category, unit):
    return category in UNITS and unit in UNITS[category]


def absolute_zero(category, unit):
    """Absolute-zero threshold for a temperature unit, or None otherwise."""
    if category != "temperature":
        return None
    return UNITS["temperature"][unit]["absolute_zero"]


def to_celsius(value, unit):
    if unit == "celsius":
        return value
    if unit == "fahrenheit":
        return (value - Decimal("32")) * Decimal("5") / Decimal("9")
    if unit == "kelvin":
        return value - Decimal("273.15")
    raise ValueError("unknown temperature unit: %s" % unit)


def from_celsius(value, unit):
    if unit == "celsius":
        return value
    if unit == "fahrenheit":
        return value * Decimal("9") / Decimal("5") + Decimal("32")
    if unit == "kelvin":
        return value + Decimal("273.15")
    raise ValueError("unknown temperature unit: %s" % unit)


def convert_value(value, category, from_unit, to_unit):
    """Convert a numeric/Decimal value between units of one category."""
    value = Decimal(value)
    if category == "temperature":
        celsius = to_celsius(value, from_unit)
        return from_celsius(celsius, to_unit)
    from_factor = UNITS[category][from_unit]["factor"]
    to_factor = UNITS[category][to_unit]["factor"]
    return value * from_factor / to_factor


def round_half_up(value, places=PLACES):
    """Round half-up to `places` decimal places."""
    quant = Decimal(1).scaleb(-places)
    return Decimal(str(value)).quantize(quant, rounding=ROUND_HALF_UP)


def format_number(value):
    """Format a rounded Decimal for display, stripping trailing zeros."""
    text = str(Decimal(value))
    if "e" in text or "E" in text:
        text = format(Decimal(value), "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    if text == "" or text == "-0":
        text = "0"
    return text


def to_json_number(value):
    """Return int when integral else float, for JSON numeric serialization."""
    decimal = Decimal(value)
    if decimal == decimal.to_integral_value():
        return int(decimal)
    return float(decimal)
