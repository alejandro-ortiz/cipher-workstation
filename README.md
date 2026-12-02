# Cipher Workstation

CYS104 Final Project

This is a command line program with menus that lets you encrypt, decrypt, and
crack two old ciphers, Caesar and Vigenere. Cracking is when you get the key back
from the encrypted text without anyone telling you what the key was.

## Notes from me

In this program you will find much of what we taught in class. However, there is
also a lot that I learned before coming here and from self study, the book
"The Pragmatic Programmer", test driven development principles, Exercism's python
course, previous programming/python courses on Udemy, and the programming practices
I learned when I was first taught to program by my dad (a software engineer).

Please let me know if you have any questions or would like me to explain the
reasoning behind any of my decisions.

## Files

`cipher_workstation.py` - The program itself. Uses only the Python standard library.
`test_cipher_workstation.py` - Unit tests using pytest. Not needed to run the program.
`pyproject.toml` Settings - for pytest and ruff.

## Requirements

- Python 3.10 or newer (from vermin).
- No third-party modules are needed to run the program.
- To run the tests and linter: `pip install pytest ruff`

## How to run

`python3 cipher_workstation.py`

First you pick a cipher, then a mode, then just follow what it asks. The menus
take the number or the word (like `1` or `caesar`). After you get your result it
goes back to the main menu so you can keep going until you pick Exit. Ctrl-C or
Ctrl-D will also exit at any prompt without crashing.

## Some behavior worth knowing:

- Only the letters A-Z get shifted. Spaces, punctuation, numbers and accented
  letters stay the same.
- Everything comes out in uppercase.
- Vigenere keys only use the letters in them, so `CO-AST` is the same as `COAST`.
  The key also only moves forward on letters, so punctuation in the message
  doesn't mess it up.
- Bad input shouldn't crash it. If you give it a wrong menu choice, empty text, a
  shift that isn't a whole number, or a key with no letters it just asks again.

## How it works

**Caesar cipher:** Every letter gets moved the same number of spots down the
alphabet, and Z wraps back around to A. To decrypt you just shift the other way.

**Cracking Caesar:** The program tries all 26 shifts and gives each one a score
with a chi-squared test, which is basically how far off its letter counts are
from normal English. Lowest score wins.

**Vigenere cipher:** It's like Caesar except the shift changes every letter based
on a keyword that repeats (A = 0, B = 1, ... Z = 25). So with the key `COAST` the
first letter gets shifted by 2, the second by 14, and so on, and then it starts
over after the last letter of the key.

**Cracking Vigenere.**

1. **Find the key length.** For every length it could be, I split the text into
   that many columns (every Nth letter). If the length is right then each column
   was all shifted by the same key letter, so it still has English's letter
   patterns. I check this with the Index of Coincidence (the chance two random
   letters from a column are the same) and pick the shortest length that looks
   like English.
2. **Find each key letter.** Once you have the columns, each one is just a Caesar
   cipher, so I crack them the same way as above and the shifts spell out the key.

## Limitations

- Cracking is based on statistics so it needs enough text. Really short Caesar
  messages can come back wrong, and Vigenere needs about 40 letters of ciphertext
  for every letter in the key.
- It only checks key lengths up to 15.
- It assumes the original message was in English.
- Since everything comes out uppercase you lose the original capitalization.

## Testing and linting

```
python3 -m pytest -v
python3 -m ruff check .
```
