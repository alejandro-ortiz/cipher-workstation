"""
Tests for cipher_workstation.

These tests use pytest.
cipher_workstation.py program still uses only the standard library.

Run the tests:
    python3 -m pytest -v

Lint the project:
    python3 -m ruff check
"""

import string

import pytest

import cipher_workstation as cw

# Long passage for testing. The Vigenere cracker relies on frequency statistics,
# so its tests need plenty of ciphertext.
PLAINTEXT = (
    "The mission of the United States Coast Guard Academy is to graduate "
    "young men and women with sound bodies, stout hearts, and alert minds, "
    "with a liking for the sea and its lore, and with that high sense of honor, "
    "loyalty, and obedience which goes with trained initiative and leadership; "
    "well-grounded in seamanship, the sciences, and the amenities, and strong in "
    "the resolve to be worthy of the traditions of commissioned officers in the "
    "United States Coast Guard in the service of their country and humanity."
)


def only_letters(text):
    """Strip text down to the A-Z letters the ciphers actually operate on."""
    return "".join(char for char in text.upper() if char in string.ascii_letters)


# This custom function is designed to work around input()
# so that I can run tests easily.
# https://docs.pytest.org/en/stable/how-to/monkeypatch.html
def feed(monkeypatch, responses):
    """Make builtins.input() return each item of responses in turn."""
    answers = iter(responses)
    # lambda is a way to create an inline (throwaway) function.
    # Source: https://www.w3schools.com/python/python_lambda.asp
    monkeypatch.setattr("builtins.input", lambda _: next(answers))


# shift_letter


@pytest.mark.parametrize(
    "char, amount, expected",
    [
        ("A", 1, "B"),  # basic shift
        ("Z", 1, "A"),  # wrap past Z
        ("a", 2, "C"),  # lowercase is upper-cased
        ("B", -1, "A"),  # negative shift
        ("A", 27, "B"),  # amount larger than the alphabet
        (" ", 5, " "),  # space is left alone
        ("5", 5, "5"),  # digit is left alone
        ("é", 1, "é"),  # accented letter passes through unchanged
        ("ß", 3, "ß"),  # special character passes through unchanged
    ],
)
def test_shift_letter(char, amount, expected):
    assert cw.shift_letter(char, amount) == expected


# Caesar


def test_caesar_known_answer():
    assert cw.caesar_shift("HELLO", 3) == "KHOOR"


def test_caesar_roundtrip_preserves():
    text = "Hello, World! 123"
    assert cw.caesar_shift(cw.caesar_shift(text, 7), -7) == text.upper()


def test_caesar_shift_zero_is_upper_identity():
    assert cw.caesar_shift("abcXYZ", 0) == "ABCXYZ"


def test_caesar_unicode_passes_through():
    assert cw.caesar_shift("straße", 3) == "VWUDßH"


# Vigenere


def test_vigenere_known_vector():
    assert cw.vigenere_shift("SEMPERPARATUS", "ACADEMY", 1) == "SGMSIDNATAWYE"


def test_vigenere_roundtrip():
    text = "Meet at dawn!"
    encrypted = cw.vigenere_shift(text, "ACADEMY", 1)
    assert cw.vigenere_shift(encrypted, "ACADEMY", -1) == text.upper()


def test_vigenere_lowercase_key_matches_upper():
    plain = "TO TAKE CHARGE OF THIS POST"
    assert cw.vigenere_shift(plain, "coast", 1) == cw.vigenere_shift(plain, "COAST", 1)


def test_vigenere_strips_non_alpha_key():
    plain = "TO TAKE CHARGE OF THIS POST"
    assert cw.vigenere_shift(plain, "CO-AST", 1) == cw.vigenere_shift(plain, "COAST", 1)


def test_vigenere_letterless_key():
    assert cw.vigenere_shift("HELLO", "---", 1) == "HELLO"


def test_vigenere_unicode_passes_through():
    out = cw.vigenere_shift("café", "KEY", 1)
    assert "é" in out


# english_score


def test_english_score_english_beats_gibberish():
    english = "the quick brown fox jumps over the lazy dog"
    gibberish = "fjeai jtehqt qop otoqtin tn iat nnanf"
    assert cw.english_score(english) < cw.english_score(gibberish)


# best_caesar_shifts


def test_best_caesar_shifts_returns_sorted_26():
    results = cw.best_caesar_shifts("KHOOR")
    assert len(results) == 26
    scores = [score for score, _, _ in results]
    assert scores == sorted(scores)


def test_best_caesar_shifts_top_candidate_is_plaintext():
    plain = "TO TAKE CHARGE OF THIS POST"
    cipher = cw.caesar_shift(plain, 5)
    assert cw.best_caesar_shifts(cipher)[0][2] == plain


# index_of_coincidence


def test_ioc_empty_and_single_are_zero():
    assert cw.index_of_coincidence("") == 0.0
    assert cw.index_of_coincidence("A") == 0.0


def test_ioc_all_same_letter_is_one():
    assert cw.index_of_coincidence("AAAA") == 1.0


def test_ioc_english_is_above_random():
    # English sits near 0.067, random letters near 0.038.
    assert cw.index_of_coincidence(only_letters(PLAINTEXT)) > 0.05


# Vigenere cracking (needs the long string)


@pytest.mark.parametrize("key", ["COAST", "GUARD", "ACADEMY"])
def test_crack_recovers_key(key):
    cipher = only_letters(cw.vigenere_shift(PLAINTEXT, key, 1))
    assert cw.crack_vigenere_key(cipher) == key


@pytest.mark.parametrize("key", ["COAST", "GUARD", "ACADEMY"])
def test_guess_key_length(key):
    cipher = only_letters(cw.vigenere_shift(PLAINTEXT, key, 1))
    max_length = min(15, len(cipher) // 2)
    assert cw.guess_key_length(cipher, max_length) == len(key)


@pytest.mark.parametrize("key", ["COAST", "GUARD", "ACADEMY"])
def test_crack_then_decrypt_recovers_plaintext(key):
    cipher = only_letters(cw.vigenere_shift(PLAINTEXT, key, 1))
    recovered = cw.crack_vigenere_key(cipher)
    assert cw.vigenere_shift(cipher, recovered, -1) == only_letters(PLAINTEXT)


# Input/output handlers (the feed() function allows handling of input())


def test_read_int_reprompts_until_valid(monkeypatch):
    feed(monkeypatch, ["abc", "", "42"])
    assert cw.read_int("number? ") == 42


def test_read_nonempty_reprompts_until_non_blank(monkeypatch):
    feed(monkeypatch, ["   ", "", "hello"])
    assert cw.read_nonempty("text? ") == "hello"


def test_read_key_rejects_letterless_input(monkeypatch):
    feed(monkeypatch, ["123", "!!!", "KEY"])
    assert cw.read_key("key? ") == "KEY"


def test_run_caesar_crack_reports_encryption_key(monkeypatch):
    cipher = cw.caesar_shift("TO TAKE CHARGE OF THIS POST", 3)
    feed(monkeypatch, [cipher])
    assert "Shift: 3" in cw.run_caesar_crack()


def test_run_caesar_crack_rejects_letterless(monkeypatch):
    feed(monkeypatch, ["1234 5678"])
    expected = "Input has no letters to crack."
    assert cw.run_caesar_crack() == expected


def test_run_vigenere_encrypt_decrypt_roundtrip(monkeypatch):
    feed(monkeypatch, ["SEMPER PARATUS!", "COAST"])
    encrypted = cw.run_vigenere_encrypt().split(": ", 1)[1]
    feed(monkeypatch, [encrypted, "COAST"])
    assert cw.run_vigenere_decrypt().endswith("SEMPER PARATUS!")


def test_run_vigenere_crack_rejects_short_input(monkeypatch):
    feed(monkeypatch, ["abc"])
    expected = "Input is too short to reliably determine a key length."
    assert cw.run_vigenere_crack() == expected
