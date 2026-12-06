"""
Modular Encryption Template for PyNetwork.

This default implementation is a lightweight placeholder meant for
demonstration and customization. To use your own encryption algorithm
(e.g., AES, ChaCha20, or a custom cipher), replace the logic inside
`encrypt()` and `decrypt()` while keeping the `bytes -> bytes` interface.
"""


class Encrypter:
    def __init__(self, key: int = 73):
        self.key = key

    def encrypt(self, data: bytes) -> bytes:
        """Encrypts raw bytes. Replace this method with your own algorithm."""
        return bytes((b + self.key) % 256 for b in data)

    def decrypt(self, data: bytes) -> bytes:
        """Decrypts raw bytes. Must match the logic in `encrypt()`."""
        return bytes((b - self.key) % 256 for b in data)


if __name__ == "__main__":
    cipher = Encrypter(key=73)
    original = b"Hello, PyNetwork!"
    encrypted = cipher.encrypt(original)
    decrypted = cipher.decrypt(encrypted)

    print("Original :", original)
    print("Encrypted:", encrypted)
    print("Decrypted:", decrypted)
    assert original == decrypted