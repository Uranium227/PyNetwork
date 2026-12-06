class Encrypter:
    def __init__(self, start_number: int = 0):
        self.encrypter_number = start_number
        self.decrypter_number = start_number

    def encrypt_code(self, data: bytes) -> bytes:
        self.encrypter_number += 1
        return bytes((b + self.encrypter_number) % 256 for b in data)

    def decrypt_code(self, data: bytes) -> bytes:
        self.decrypter_number += 1
        return bytes((b - self.decrypter_number) % 256 for b in data)