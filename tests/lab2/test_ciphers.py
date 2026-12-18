import unittest
from unittest.mock import patch

from src.lab2 import rsa
from src.lab2.caesar import decrypt_caesar, encrypt_caesar
from src.lab2.vigenere import decrypt_vigenere, encrypt_vigenere
from src.lab2.vigenre import encrypt_vigenere as legacy_encrypt_vigenere


class CaesarTestCase(unittest.TestCase):
    def test_examples(self):
        self.assertEqual(encrypt_caesar("Python3.6"), "Sbwkrq3.6")
        self.assertEqual(decrypt_caesar("SBWKRQ"), "PYTHON")

    def test_wrap_and_leave_non_latin_characters(self):
        self.assertEqual(encrypt_caesar("XyZ, Ё9!"), "AbC, Ё9!")
        self.assertEqual(decrypt_caesar("AbC, Ё9!"), "XyZ, Ё9!")

    def test_other_shifts(self):
        self.assertEqual(encrypt_caesar("AbZ", 0), "AbZ")
        self.assertEqual(encrypt_caesar("AbZ", -27), "ZaY")
        self.assertEqual(decrypt_caesar("ZaY", -27), "AbZ")
        self.assertEqual(encrypt_caesar("", 12), "")


class VigenereTestCase(unittest.TestCase):
    def test_repeated_key(self):
        self.assertEqual(encrypt_vigenere("ATTACKATDAWN", "LEMON"), "LXFOPVEFRNHR")
        self.assertEqual(decrypt_vigenere("LXFOPVEFRNHR", "LEMON"), "ATTACKATDAWN")

    def test_keep_case_and_skip_punctuation(self):
        self.assertEqual(encrypt_vigenere("Attack, at dawn! 2", "LeMoN"), "Lxfopv, ef rnhr! 2")
        self.assertEqual(decrypt_vigenere("Lxfopv, ef rnhr! 2", "LeMoN"), "Attack, at dawn! 2")
        self.assertEqual(encrypt_vigenere("éXyZ", "d"), "éAbC")

    def test_empty_text_and_identity_key(self):
        self.assertEqual(encrypt_vigenere("", "A"), "")
        self.assertEqual(legacy_encrypt_vigenere("Python", "a"), "Python")

    def test_bad_key(self):
        for keyword in ("", "b2", "ключ"):
            with self.subTest(keyword=keyword), self.assertRaises(ValueError):
                encrypt_vigenere("abc", keyword)


class RSATestCase(unittest.TestCase):
    def test_prime_numbers(self):
        for number in (2, 11, 97):
            self.assertTrue(rsa.is_prime(number))
        for number in (-3, 0, 1, 8, 49):
            self.assertFalse(rsa.is_prime(number))

    def test_gcd(self):
        self.assertEqual(rsa.gcd(12, 15), 3)
        self.assertEqual(rsa.gcd(-12, 0), 12)
        self.assertEqual(rsa.gcd(0, 0), 0)

    def test_modular_inverse(self):
        self.assertEqual(rsa.multiplicative_inverse(7, 40), 23)
        self.assertEqual(rsa.multiplicative_inverse(-3, 11), 7)
        with self.assertRaises(ValueError):
            rsa.multiplicative_inverse(6, 9)
        with self.assertRaises(ValueError):
            rsa.multiplicative_inverse(2, 1)

    def test_keypair_and_round_trip(self):
        with patch("src.lab2.rsa.random.randrange", side_effect=[2, 25, 7]):
            public, private = rsa.generate_keypair(17, 19)
        self.assertEqual(public, (7, 323))
        self.assertEqual(private[1], 323)
        self.assertEqual((public[0] * private[0]) % 288, 1)
        self.assertEqual(rsa.decrypt(private, rsa.encrypt(public, "Hello!")), "Hello!")

    def test_smallest_keypair(self):
        self.assertEqual(rsa.generate_keypair(2, 3), ((1, 6), (1, 6)))

    def test_bad_primes(self):
        for numbers in ((1, 11), (11, 11), (11, 12)):
            with self.subTest(numbers=numbers), self.assertRaises(ValueError):
                rsa.generate_keypair(*numbers)
