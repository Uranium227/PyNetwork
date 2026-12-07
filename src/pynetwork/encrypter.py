"""
Modular Encryption Template for PyNetwork.

This default implementation is a lightweight placeholder meant for
demonstration and customization. To use your own encryption algorithm
(e.g., AES, ChaCha20, or a custom cipher), replace the logic inside
`encrypt()` and `decrypt()` while keeping the `bytes -> bytes` interface.
"""

import socket
import struct
import base64

class Encrypter:
    def __init__(self, key: int = 73):
        self.key = key

    def encrypt(self, data: bytes) -> bytes:
        """Encrypts raw bytes. Replace this method with your own algorithm."""
        return bytes((b + self.key) % 256 for b in data)

    def decrypt(self, data: bytes) -> bytes:
        """Decrypts raw bytes. Must match the logic in `encrypt()`."""
        return bytes((b - self.key) % 256 for b in data)

    
def encode_invite(ip: str, port: int) -> str:
    """Packs an IPv4 address + port into a short invite code (e.g. PYN-XXXXX-XXXXX)."""
    raw = socket.inet_aton(ip) + struct.pack("!H", port)
    token = base64.b32encode(raw).decode("ascii").rstrip("=")
    return f"PYN-{token[:5]}-{token[5:]}"


def decode_invite(text: str) -> tuple[str, int]:
    """Decodes a PYN invite code OR parses a raw 'host:port' string."""
    cleaned = text.strip()

    if ":" in cleaned and not cleaned.upper().startswith("PYN-"):
        host, port_str = cleaned.rsplit(":", 1)
        return host.strip(), int(port_str.strip())

    token = cleaned.upper().removeprefix("PYN-").replace("-", "")
    padding = "=" * (-len(token) % 8)
    raw = base64.b32decode(token + padding)
    if len(raw) != 6:
        raise ValueError("Invalid invite code length.")

    ip = socket.inet_ntoa(raw[:4])
    (port,) = struct.unpack("!H", raw[4:])
    return ip, port


if __name__ == "__main__":
    cipher = Encrypter(key=73)
    original = b"Hello, PyNetwork!"
    encrypted = cipher.encrypt(original)
    decrypted = cipher.decrypt(encrypted)

    print("Original :", original)
    print("Encrypted:", encrypted)
    print("Decrypted:", decrypted)
    assert original == decrypted