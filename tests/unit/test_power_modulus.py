import pytest
from app.operations import power, modulus

def test_power_basic():
    assert power(2, 3) == 8

def test_power_negative_exponent():
    assert power(2, -1) == 0.5

def test_power_zero_to_negative():
    with pytest.raises(ValueError):
        power(0, -1)

def test_power_not_real():
    with pytest.raises(ValueError):
        power(-8, 0.5)

def test_modulus_basic():
    assert modulus(10, 3) == 1

def test_modulus_by_zero():
    with pytest.raises(ValueError, match="modulus by zero"):
        modulus(5, 0)