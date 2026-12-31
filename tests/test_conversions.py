from decimal import Decimal

from backend.conversions import (
    UNITS,
    absolute_zero,
    category_units,
    convert_value,
    format_number,
    is_valid_unit,
    round_half_up,
    to_celsius,
    from_celsius,
)


def test_length_units():
    assert category_units("length") == [
        ("meter", "meter"),
        ("kilometer", "kilometer"),
        ("centimeter", "centimeter"),
        ("mile", "mile"),
        ("foot", "foot"),
        ("inch", "inch"),
    ]


def test_weight_units():
    assert category_units("weight") == [
        ("kilogram", "kilogram"),
        ("gram", "gram"),
        ("pound", "pound"),
        ("ounce", "ounce"),
    ]


def test_temperature_units():
    assert category_units("temperature") == [
        ("celsius", "Celsius"),
        ("fahrenheit", "Fahrenheit"),
        ("kelvin", "Kelvin"),
    ]


def test_unknown_category_has_no_units():
    assert category_units("magic") is None
    assert is_valid_unit("magic", "meter") is False


def test_kilometer_to_mile():
    assert round_half_up(convert_value(Decimal("1"), "length", "kilometer", "mile")) == Decimal("0.6214")


def test_celsius_to_fahrenheit():
    assert convert_value(Decimal("100"), "temperature", "celsius", "fahrenheit") == Decimal("212")


def test_kelvin_to_celsius():
    assert convert_value(Decimal("0"), "temperature", "kelvin", "celsius") == Decimal("-273.15")


def test_kilogram_to_pound():
    assert round_half_up(convert_value(Decimal("2.5"), "weight", "kilogram", "pound")) == Decimal("5.5116")


def test_round_half_up_fifth_decimal_exactly_five():
    assert round_half_up(Decimal("1.00005")) == Decimal("1.0001")
    assert round_half_up(Decimal("2.50005")) == Decimal("2.5001")
    assert round_half_up(Decimal("1.00004")) == Decimal("1.0000")
    assert round_half_up(Decimal("-1.00005")) == Decimal("-1.0001")


def test_absolute_zero_thresholds():
    assert absolute_zero("temperature", "celsius") == Decimal("-273.15")
    assert absolute_zero("temperature", "fahrenheit") == Decimal("-459.67")
    assert absolute_zero("temperature", "kelvin") == Decimal("0")
    assert absolute_zero("length", "meter") is None


def test_below_absolute_zero_detection():
    assert Decimal("-300") < absolute_zero("temperature", "celsius")
    assert Decimal("-460") < absolute_zero("temperature", "fahrenheit")
    assert Decimal("-1") < absolute_zero("temperature", "kelvin")
    assert Decimal("0") == absolute_zero("temperature", "kelvin")


def test_format_number_strips_trailing_zeros():
    assert format_number(Decimal("0.6214")) == "0.6214"
    assert format_number(Decimal("212.0000")) == "212"
    assert format_number(Decimal("-273.1500")) == "-273.15"
    assert format_number(Decimal("0.0000")) == "0"


def test_to_celsius_and_from_celsius_roundtrip():
    assert from_celsius(to_celsius(Decimal("100"), "fahrenheit"), "fahrenheit") == Decimal("100")
