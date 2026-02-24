"""Калькулятор."""
def add(a, b):
    """Вернуть сумму двух чисел."""
    return a + b


def subtract(a, b):
    """Вернуть разность двух чисел."""
    return a - b


def multiply(a, b):
    """Вернуть произведение двух чисел."""
    return a * b


def divide(a, b):
    """Вернуть частное двух чисел."""
    if b == 0:
        return "Ошибка, деление на 0"
    return a / b
