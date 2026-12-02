"""
My cipher workstation. It can encrypt, decrypt, and crack Caesar and Vigenere.
To run it just do:
    python3 cipher_workstation.py
"""

import string

ALPHABET_SIZE = 26
LETTER_A = ord("A")

ENGLISH_FREQ = {
    "A": 0.08167,
    "B": 0.01492,
    "C": 0.02782,
    "D": 0.04253,
    "E": 0.12702,
    "F": 0.02228,
    "G": 0.02015,
    "H": 0.06094,
    "I": 0.06966,
    "J": 0.00153,
    "K": 0.00772,
    "L": 0.04025,
    "M": 0.02406,
    "N": 0.06749,
    "O": 0.07507,
    "P": 0.01929,
    "Q": 0.00095,
    "R": 0.05987,
    "S": 0.06327,
    "T": 0.09056,
    "U": 0.02758,
    "V": 0.00978,
    "W": 0.02360,
    "X": 0.00150,
    "Y": 0.01974,
    "Z": 0.00074,
}


def shift_letter(char: str, amount: int) -> str:
    """
    Shifts one letter by amount and wraps around from Z back to A.
    Anything that isn't a letter just comes back the same.
    """
    if char in string.ascii_letters:
        position = (ord(char.upper()) - LETTER_A + amount) % ALPHABET_SIZE
        return chr(position + LETTER_A)
    else:
        return char


def caesar_shift(text: str, shift: int) -> str:
    """Shifts every letter in text by shift and returns it."""
    return "".join(shift_letter(char, shift) for char in text)


def vigenere_shift(text: str, key: str, direction: int) -> str:
    """Shifts text using a repeating key. Use 1 to encrypt and -1 to decrypt."""
    result = []
    key = "".join(char for char in key.upper() if char in string.ascii_letters)
    if not key:
        return text
    key_index = 0
    for char in text:
        if char in string.ascii_letters:
            amount = ord(key[key_index % len(key)]) - LETTER_A
            result.append(shift_letter(char, direction * amount))
            key_index += 1
        else:
            result.append(char)
    return "".join(result)


# Cracking logic: score text against English and search for the key


def english_score(text: str) -> float:
    """
    Gives text a score for how close its letters are to normal English
    (this is the chi-squared test). Lower score means more like English.
    I use it to pick which decryption is most likely the right one.
    """
    letters = [char for char in text.upper() if char in string.ascii_letters]
    score = 0.0
    for letter, freq in ENGLISH_FREQ.items():
        observed = letters.count(letter)
        expected = len(letters) * freq
        score += ((observed - expected) ** 2) / expected
    return score


def best_caesar_shifts(text: str) -> list[tuple[float, int, str]]:
    """
    Tries all 26 Caesar shifts on text and scores each one.
    Gives back a list of (score, shift, decrypted_text) sorted best first.
    """
    candidates = []
    for shift in range(ALPHABET_SIZE):
        decrypted = caesar_shift(text, shift)
        candidates.append((english_score(decrypted), shift, decrypted))
    candidates.sort()
    return candidates


def index_of_coincidence(text: str) -> float:
    """
    The chance that if you pick two letters out of text at random they match.
    English is about 0.067 and random letters are about 0.038, so this is
    how I figure out how long a Vigenere key is.
    """
    counts = [text.count(letter) for letter in string.ascii_uppercase]
    total = sum(counts)
    if total <= 1:
        return 0.0
    return sum(count * (count - 1) for count in counts) / (total * (total - 1))


def guess_key_length(cipher_text: str, max_length: int) -> int:
    """
    Guesses how long the Vigenere key is using the Index of Coincidence.
    For each length I split the text into that many columns. If the length
    is right then each column is just a Caesar shift of English, so the
    columns score close to English.
    It returns the shortest length that looks like English, because
    otherwise it can end up picking a multiple of the real key length.
    """
    random_ic = 1 / ALPHABET_SIZE
    english_ic = 0.0667
    threshold = random_ic + 0.6 * (english_ic - random_ic)

    scored = []
    for length in range(1, max_length + 1):
        columns = [cipher_text[start::length] for start in range(length)]
        ics = [index_of_coincidence(col) for col in columns if len(col) > 1]
        scored.append((sum(ics) / len(ics), length))
    for ic, length in scored:
        if ic >= threshold:
            return length
    return max(scored)[1]


def crack_vigenere_key(cipher_text: str) -> str:
    """Figures out the most likely key from Vigenere ciphertext (letters only)."""
    max_length = min(15, len(cipher_text) // 2)
    key_length = guess_key_length(cipher_text, max_length)
    key = ""
    for start in range(key_length):
        column = cipher_text[start::key_length]
        best_shift = best_caesar_shifts(column)[0][1]
        key += chr((-best_shift) % ALPHABET_SIZE + LETTER_A)
    return key


# Input/output: everything that talks to the user is below here


def read_int(prompt: str) -> int:
    """Asks for a whole number and keeps asking until it gets one."""
    while True:
        try:
            return int(input(prompt))
        except ValueError:
            print("Invalid input. Please enter a whole number.")


def read_nonempty(prompt: str) -> str:
    """Asks for text and keeps asking if it's blank."""
    while True:
        text = input(prompt)
        if text.strip():
            return text
        print("Input cannot be empty. Please try again.")


def read_key(prompt: str) -> str:
    """Asks for a key and keeps asking until it has at least one letter in it."""
    while True:
        key = input(prompt)
        if any(char in string.ascii_letters for char in key):
            return key
        print("Key must contain at least one letter (A-Z). Please try again.")


def get_cipher_choice() -> str:
    """Asks which cipher to use (or exit) and returns what they picked."""
    print("You may choose between the Caesar and Vigenere ciphers.")
    # Pseudocode: prompt for input until user selects a valid option
    while True:
        print("\t[1] Caesar\n\t[2] Vigenere\n\t[3] Exit this program")
        choice = input("Select: ").strip().lower()
        # Pseudocode: if the choice is Caesar, return Caesar; elif Vigenere, return
        # Vigenere; elif exit, say goodbye and return Exit; else warn and ask again.
        if choice in ("1", "caesar"):
            print("You selected the Caesar cipher.")
            return "Caesar"
        elif choice in ("2", "vigenere"):
            print("You selected the Vigenere cipher.")
            return "Vigenere"
        elif choice in ("3", "exit"):
            print("Thank you for stopping by!")
            return "Exit"
        else:
            print("Invalid selection. Please enter 1, 2, or 3.")


def get_mode_choice() -> str:
    """Asks if they want to encrypt, decrypt, or crack and returns the mode."""
    print("Please select what mode you would like to use.")
    # Pseudocode: prompt for input until user selects a valid option
    while True:
        print("\t[1] Encrypt\n\t[2] Decrypt\n\t[3] Crack")
        choice = input("Select: ").strip().lower()
        # Pseudocode: if the choice is encrypt, decrypt, or crack, return that mode;
        # else warn the user and ask again.
        if choice in ("1", "encrypt"):
            print("You selected encryption mode.")
            return "Encrypt"
        elif choice in ("2", "decrypt"):
            print("You selected decryption mode.")
            return "Decrypt"
        elif choice in ("3", "crack"):
            print("You selected cracking mode.")
            return "Crack"
        else:
            print("Invalid selection. Please enter 1, 2, or 3.")


def run_caesar_encrypt() -> str:
    """Asks for text and a shift and returns the encrypted message."""
    text = read_nonempty("Please input the string you would like encrypted: ")
    shift = read_int("Please input the shift key you would like applied: ")
    # An f-string (f"...") places the value of whatever is inside {} into the text.
    # Source: https://www.w3schools.com/python/python_string_formatting.asp
    return f"Here is your encrypted text: {caesar_shift(text, shift)}"


def run_caesar_decrypt() -> str:
    """Asks for text and a shift and returns the decrypted message."""
    text = read_nonempty("Please input the string you would like decrypted: ")
    shift = read_int("Please input the shift key: ")
    # Decrypting is just encrypting with the opposite shift.
    return f"Here is your decrypted text: {caesar_shift(text, -shift)}"


def run_caesar_crack() -> str:
    """Asks for ciphertext and returns the best Caesar guess."""
    text = input("Please input the string you would like cracked: ")
    has_letters = any(char in string.ascii_letters for char in text)
    if not has_letters:
        return "Input has no letters to crack."
    _score, decrypt_shift, decrypted = best_caesar_shifts(text)[0]
    shift = (-decrypt_shift) % ALPHABET_SIZE
    return f"Your best candidate is:\nShift: {shift}\nDecrypted text: {decrypted}"


def run_vigenere_encrypt() -> str:
    """Asks for text and a key and returns the encrypted message."""
    text = read_nonempty("Please input the string you would like encrypted: ")
    key = read_key("Please input the key you would like applied: ")
    return f"Here is your encrypted text: {vigenere_shift(text, key, 1)}"


def run_vigenere_decrypt() -> str:
    """Asks for text and a key and returns the decrypted message."""
    text = read_nonempty("Please input the string you would like decrypted: ")
    key = read_key("Please input the key used: ")
    return f"Here is your decrypted text: {vigenere_shift(text, key, -1)}"


def run_vigenere_crack() -> str:
    """Asks for ciphertext and returns the best Vigenere guess."""
    prompt = (
        "Note: Reliably cracking Vigenere ciphertext usually requires roughly "
        "40 characters per character in the key. Results may be inaccurate.\n"
        "Please input the string you would like cracked: "
    )
    raw_text = input(prompt)
    cipher_text = "".join(
        char.upper() for char in raw_text if char in string.ascii_letters
    )
    if len(cipher_text) < 4:
        return "Input is too short to reliably determine a key length."
    key = crack_vigenere_key(cipher_text)
    decrypted = vigenere_shift(raw_text, key, -1)
    return f"Your best candidate is:\nKey: {key}\nDecrypted text: {decrypted}"


def main() -> None:
    """Runs the main menu over and over until the user picks exit."""
    print("Welcome to the cipher workstation!")
    try:
        while True:
            cipher_choice = get_cipher_choice()
            if cipher_choice == "Exit":
                break
            mode_choice = get_mode_choice()
            match [cipher_choice, mode_choice]:
                case ["Caesar", "Encrypt"]:
                    result = run_caesar_encrypt()
                case ["Caesar", "Decrypt"]:
                    result = run_caesar_decrypt()
                case ["Caesar", "Crack"]:
                    result = run_caesar_crack()
                case ["Vigenere", "Encrypt"]:
                    result = run_vigenere_encrypt()
                case ["Vigenere", "Decrypt"]:
                    result = run_vigenere_decrypt()
                case ["Vigenere", "Crack"]:
                    result = run_vigenere_crack()
            print(result)
    except (EOFError, KeyboardInterrupt):
        print("\nThank you for stopping by!")


if __name__ == "__main__":
    main()
