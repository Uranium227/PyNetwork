import hashlib
import hmac
import os
import struct


class ScratchEncrypter:
    """
    Scratch prototype for testing symmetric encryption + integrity verification.
    Packet format: [16-byte nonce][ciphertext][32-byte HMAC-SHA256]
    """

    NONCE_SIZE = 16
    TAG_SIZE = 32

    def __init__(self, passphrase: str):
        if not passphrase:
            raise ValueError("Passphrase cannot be empty.")
        # Derive two separate 32-byte keys (one for encryption, one for authentication)
        master = hashlib.sha256(passphrase.encode("utf-8")).digest()
        self.enc_key = hashlib.sha256(b"enc:" + master).digest()
        self.mac_key = hashlib.sha256(b"mac:" + master).digest()

    def _keystream(self, nonce: bytes, length: int) -> bytes:
        """Generates a deterministic keystream of `length` bytes using SHA-256 in counter mode."""
        chunks = []
        counter = 0
        generated = 0
        while generated < length:
            block = hashlib.sha256(
                self.enc_key + nonce + struct.pack(">Q", counter)
            ).digest()
            chunks.append(block)
            generated += len(block)
            counter += 1
        return b"".join(chunks)[:length]

    def encrypt(self, plaintext: bytes) -> bytes:
        nonce = os.urandom(self.NONCE_SIZE)
        stream = self._keystream(nonce, len(plaintext))
        ciphertext = bytes(p ^ k for p, k in zip(plaintext, stream))

        # Authenticate nonce + ciphertext so tampered packets are rejected
        tag = hmac.new(self.mac_key, nonce + ciphertext, hashlib.sha256).digest()
        return nonce + ciphertext + tag

    def decrypt(self, packet: bytes) -> bytes:
        min_len = self.NONCE_SIZE + self.TAG_SIZE
        if len(packet) < min_len:
            raise ValueError("Packet too short to be valid.")

        nonce = packet[: self.NONCE_SIZE]
        tag = packet[-self.TAG_SIZE :]
        ciphertext = packet[self.NONCE_SIZE : -self.TAG_SIZE]

        expected_tag = hmac.new(
            self.mac_key, nonce + ciphertext, hashlib.sha256
        ).digest()
        if not hmac.compare_digest(tag, expected_tag):
            raise ValueError("Integrity check failed: wrong key or corrupted packet.")

        stream = self._keystream(nonce, len(ciphertext))
        return bytes(c ^ k for c, k in zip(ciphertext, stream))


# ==========================================
# Scratch Test Runner
# ==========================================
if __name__ == "__main__":
    enc = ScratchEncrypter("pynetwork-secret-key")

    # 1. Basic UTF-8 roundtrip
    msg = "Hello from PyNetwork!"
    encrypted = enc.encrypt(msg.encode("utf-8"))
    decrypted = enc.decrypt(encrypted).decode("utf-8")
    assert decrypted == msg
    print(f"[PASS] Roundtrip OK | Cipher length: {len(encrypted)} bytes")

    # 2. Nonce uniqueness (encrypting same message twice produces different bytes)
    encrypted_2 = enc.encrypt(msg.encode("utf-8"))
    assert encrypted != encrypted_2
    print("[PASS] Random nonce verified (identical plaintexts -> different ciphertexts)")

    # 3. Empty payload edge case
    assert enc.decrypt(enc.encrypt(b"")) == b""
    print("[PASS] Empty payload OK")

    # 4. Tamper detection (flipping 1 byte in ciphertext must raise ValueError)
    tampered = bytearray(encrypted)
    tampered[20] ^= 0xFF
    try:
        enc.decrypt(bytes(tampered))
        assert False, "Tampered packet should have failed!"
    except ValueError as e:
        print(f"[PASS] Tamper rejected -> {e}")

    # 5. Wrong passphrase detection
    wrong_enc = ScratchEncrypter("wrong-key")
    try:
        wrong_enc.decrypt(encrypted)
        assert False, "Wrong key should have failed!"
    except ValueError as e:
        print(f"[PASS] Wrong passphrase rejected -> {e}")