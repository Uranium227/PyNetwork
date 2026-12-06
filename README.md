# PyNetwork

A local-network communication app in Python built around a single Host/Join architecture. Instead of typing raw IP addresses and ports, the host generates a compact 8-character join code that clients decode to connect.

## Current Progress

- [x] **Part 1 — Network Code (`netcode.py`):** Local LAN IP discovery and 6-byte (IPv4 + port) to 8-character Base64 join code encoding/decoding.
- [x] **Custom Encryption:** Byte-level custom cipher layer.
- [x] **Part 2 — Server:** Multi-client connection handling and message broadcasting.
- [x] **Part 3 — Client:** Connection handler for sending and receiving messages.
- [ ] **Part 4 — Entry Point:** Unified CLI to launch in Host or Join mode.

# Encrypter Module

`encrypter.py` is a lightweight, plug-and-play encryption template built for **PyNetwork**.

Because PyNetwork is open source, this module is intentionally kept simple and modular—it acts as a working placeholder so anyone can drop in their own encryption algorithm or a production library without modifying the server or client networking code.

## Default Implementation (Placeholder)

Out of the box, `Encrypter` uses a basic static byte-shift cipher:
1. Both sides initialize with the same numeric `key`.
2. `encrypt()` shifts every byte forward by `key` (modulo 256).
3. `decrypt()` shifts every byte back by `key` (modulo 256).

> **Security Note:** The default cipher is for demonstration and learning only—it is **not** cryptographically secure. Do not rely on it for sensitive data.

## How to Customize

Because the server only relays raw `bytes`, you can swap in any encryption scheme (such as AES-GCM, ChaCha20, or `cryptography.fernet`) as long as you keep the same interface:

```python
class Encrypter:
    def encrypt(self, data: bytes) -> bytes:
        # Your encryption logic here
        ...

    def decrypt(self, data: bytes) -> bytes:
        # Your decryption logic here
        ...

## Requirements

- Python 3.10+ (standard library only, no external dependencies)

## Usage

Test the join code encoder/decoder:

```bash
python netcode.py