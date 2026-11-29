# CryptoBox — Classical Cryptography Tool

A Python-based cryptography tool developed for the BSD (Basic Security and Data) practical assignments.

CryptoBox implements classical encryption and decryption algorithms, brute-force analysis, and automatic Vigenère key recovery.

## 1. Project Structure

```text
BSD/
│
├── README.md
├── .gitignore
├── main.py
│
├── ciphers/
│   ├── __init__.py
│   ├── caesar.py
│   ├── substitution.py
│   ├── transposition.py
│   └── vigenere.py
│
├── crackers/
│   ├── __init__.py
│   └── vigenere_cracker.py
│
├── challenges/
│   ├── __init__.py
│   ├── tp1_challenge.py
│   └── tp2_challenge.py
│
└── tests/
    ├── __init__.py
    ├── test_tp1.py
    └── test_tp2.py
```

## 2. Implemented Algorithms

### TP1 — Classical Ciphers

- **Caesar Cipher:** Encryption, decryption, and brute-force attack.
- **Substitution Cipher:** Encryption and decryption using a substitution key.
- **Columnar Transposition:** Encryption and decryption using a keyword.

### TP2 — Vigenère Cipher

- **Encryption:** Encrypts messages using a repeating keyword.
- **Decryption:** Recovers the original message using the same key.
- Spaces, numbers, and punctuation are preserved. The key advances only when processing letters.

### Vigenère Cracker

Two methods are implemented:

1. **Frequency Analysis:** Assumes that the most frequent letter in each column corresponds to the French letter E.
2. **Chi-Square Analysis:** Tests possible Caesar shifts in each column and selects the shift that best matches French letter frequencies.

The project also includes an automatic key-length testing function that evaluates key lengths from 2 to 10.

## 3. Requirements

- Python 3
- No external Python libraries are required.

## 4. How to Run

Clone the repository:

```bash
git clone <repository-url>
cd BSD
```

Launch the main interface:

```bash
python main.py
```

Run the TP1 challenge:

```bash
python -m challenges.tp1_challenge
```

Run the TP2 challenges:

```bash
python -m challenges.tp2_challenge
```

## 5. Run Tests

Execute all unit tests:

```bash
python -m unittest discover -v
```

The tests cover encryption, decryption, punctuation preservation, and Vigenère key recovery.

## 6. Challenge Results

### TP1

- Challenge 1: `BSD{TOURNOIS}`

### TP2

- Challenge 1: `BSD{SMJJPQJV}`
- Challenge 2: `BSD{LEMPCBVA}`
- Bonus: `ABCJ` (key length: 4)

## 7. Author

Developed as part of the BSD practical assignments.