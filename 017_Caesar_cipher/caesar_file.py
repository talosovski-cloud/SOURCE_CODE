def caesar_decrypt(text, key):
    """
    Decrypts a Caesar cipher message by shifting letters backward.
    Keeps spaces, digits, punctuation, and other non-letters unchanged.
    """
    result = ""

    # Go through every character in the encrypted message.
    for letter in text:
        # Check whether the character is an English letter.
        if letter.isalpha():
            # Use a different starting code for uppercase and lowercase letters.
            if letter.isupper():
                start = ord('A')
            else:
                start = ord('a')

            # Find the letter's position, shift backward, and wrap around the alphabet.
            position = (ord(letter) - start - key) % 26

            # Convert the new position back into a character.
            new_letter = chr(start + position)
            result += new_letter
        else:
            # Keep non-letter characters exactly as they are.
            result += letter

    # Return the decrypted message without printing it.
    return result


def brute_force(text):
    """
    Tries every possible Caesar key from 1 to 25 and prints each result.
    This function does not return a value.
    """
    # Try all possible keys.
    for key in range(1, 26):
        # Decrypt the message with the current key.
        decrypted_message = caesar_decrypt(text, key)

        # Print the key and its decrypted message.
        print("Key:", key, "| Message:", decrypted_message)


# Check Task 1 using the example from the assignment.
print("Task 1 check:")
print(caesar_decrypt("KHOOR ZRUOG", 3))

# Check Task 2 using the same example.
# The meaningful result is "HELLO WORLD", which is produced by key 3.
print("\nTask 2 brute force results:")
brute_force("KHOOR ZRUOG")
