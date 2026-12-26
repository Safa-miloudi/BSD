from ciphers.caesar import decrypt as caesar_decrypt
from ciphers.substitution import decrypt as substitution_decrypt
from ciphers.transposition import decrypt as transposition_decrypt

CIPHERTEXT = "RLQLOLCLZSQB"

SUBSTITUTION_KEY = "QVKUHWSFERBGJACTPONLDMIZXY"

TRANSPOSITION_KEYWORD = "ORANGE"


def solve_challenge():

    print("\n========== CHALLENGE 33 ==========")

    print("\nGiven ciphertext:", CIPHERTEXT)
    print("Substitution key:", SUBSTITUTION_KEY)
    print("Transposition keyword:", TRANSPOSITION_KEYWORD)

    # STEP 1: Find Caesar key

    print("\n========== STEP 1: CAESAR BRUTE FORCE ==========")

    print("Testing all possible Caesar keys...\n")

    for k in range(26):

        step1 = caesar_decrypt(CIPHERTEXT, k)

        step2 = transposition_decrypt(
            step1, TRANSPOSITION_KEYWORD
        )

        step2 = step2.rstrip("X")

        candidate = substitution_decrypt(
            step2, SUBSTITUTION_KEY
        )

        print(f"Key {k:2} -> {candidate}")

    k = int(input("\nEnter the correct Caesar key: "))

    # STEP 2: Caesar decryption

    print("\n========== STEP 2: CAESAR DECRYPTION ==========")

    step1 = caesar_decrypt(CIPHERTEXT, k)

    print("Input:", CIPHERTEXT)
    print("Key:", k)
    print("Output:", step1)

    # STEP 3: Transposition decryption

    print("\n========== STEP 3: TRANSPOSITION DECRYPTION ==========")

    print("Input:", step1)
    print("Keyword:", TRANSPOSITION_KEYWORD)

    step2 = transposition_decrypt(
        step1, TRANSPOSITION_KEYWORD
    )

    print("Output with padding:", step2)

    step2 = step2.rstrip("X")

    print("Output without padding:", step2)

    # STEP 4: Substitution decryption

    print("\n========== STEP 4: SUBSTITUTION DECRYPTION ==========")

    print("Input:", step2)
    print("Key:", SUBSTITUTION_KEY)

    plaintext = substitution_decrypt(
        step2, SUBSTITUTION_KEY
    )

    print("Recovered plaintext:", plaintext)

    # STEP 5: Generate flag

    print("\n========== FINAL RESULT ==========")

    flag = "BSD{" + plaintext[:8] + "}"

    print("Plaintext:", plaintext)
    print("Flag:", flag)


if __name__ == "__main__":
    solve_challenge()