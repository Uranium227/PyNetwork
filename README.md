# PyNetwork

A local-network communication app in Python built around a single Host/Join architecture. Instead of typing raw IP addresses and ports, the host generates a compact 8-character join code that clients decode to connect.

## Current Progress

- [x] **Part 1 — Network Code (`netcode.py`):** Local LAN IP discovery and 6-byte (IPv4 + port) to 8-character Base64 join code encoding/decoding.
- [ ] **Custom Encryption:** Byte-level custom cipher layer.
- [ ] **Part 2 — Server:** Multi-client connection handling and message broadcasting.
- [ ] **Part 3 — Client:** Connection handler for sending and receiving messages.
- [ ] **Part 4 — Entry Point:** Unified CLI to launch in Host or Join mode.

## Requirements

- Python 3.10+ (standard library only, no external dependencies)

## Usage

Test the join code encoder/decoder:

```bash
python netcode.py