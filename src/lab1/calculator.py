"""Калькулятор."""

from typing import Union


def add(left: float, right: float) -> float:
    """Вернуть сумму двух чисел."""
    return left + right


def subtract(left: float, right: float) -> float:
    """Вернуть разность двух чисел."""
    return left - right


def multiply(left: float, right: float) -> float:
    """Вернуть произведение двух чисел."""
    return left * right


def divide(dividend: float, divisor: float) -> Union[float, str]:
    """Вернуть частное двух чисел."""
    if divisor == 0:
        return "Ошибка, деление на 0"
    return dividend / divisor
