from itertools import cycle
from string import ascii_letters

from .caesar import _shift_letter


def _transform(text: str, keyword: str, direction: int) -> str:
    if not keyword or any(letter not in ascii_letters for letter in keyword):
        raise ValueError("The keyword must contain only Latin letters.")
    shifts = cycle(ord(letter) - ord("A") for letter in keyword.upper())
    return "".join(
        _shift_letter(letter, direction * next(shifts)) if letter in ascii_letters else letter for letter in text
    )


def encrypt_vigenere(plaintext: str, keyword: str) -> str:
    """
    Encrypts plaintext using a Vigenere cipher.
    >>> encrypt_vigenere("PYTHON", "A")
    'PYTHON'
    >>> encrypt_vigenere("python", "a")
    'python'
    >>> encrypt_vigenere("ATTACKATDAWN", "LEMON")
    'LXFOPVEFRNHR'
    """
    ciphertext = _transform(plaintext, keyword, 1)
    return ciphertext


def decrypt_vigenere(ciphertext: str, keyword: str) -> str:
    """
    Decrypts a ciphertext using a Vigenere cipher.
    >>> decrypt_vigenere("PYTHON", "A")
    'PYTHON'
    >>> decrypt_vigenere("python", "a")
    'python'
    >>> decrypt_vigenere("LXFOPVEFRNHR", "LEMON")
    'ATTACKATDAWN'
    """
    plaintext = _transform(ciphertext, keyword, -1)
    return plaintext
