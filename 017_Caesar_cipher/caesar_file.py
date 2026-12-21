from curses.ascii import isalpha


def caesar_decrypt(text, shift):
    for letter in text:

        result = ""
        for letter in text:
            if letter.isalpha():
                if letter.isupper():
                    new_letter = chr((ord(letter) - ord('A') - shift) % 26 + ord('A'))
                else:
                    new_letter = chr((ord(letter) - ord('a') - shift) % 26 + ord('a'))
                result += new_letter
            else:
                result += letter

    return result

def brute_force(text):
    for key in range(1, 26):
        print("Key:", key, "Message:", caesar_decrypt(text, key))