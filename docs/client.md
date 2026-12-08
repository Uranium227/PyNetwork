# Peer Client & Callback Engine

## Purpose
Manage outbound connections, send/receive framed messages, apply encryption/decryption, and notify callers via callbacks.

## Boundaries & Dependencies
- **Pure Python only:** Uses `netcode.py`, `encrypter.py`, and standard library (`socket`, `threading`).
- **No Qt imports** (`PySide6` is strictly forbidden).
- **Callback-driven:** Accept optional callbacks (`on_message`, `on_error`, `on_disconnect`, `on_connected`) so CLI scripts and GUI adapters can both consume it.

## Core Responsibilities
- Connect to target `(host, port)` with reasonable timeouts.
- Run a background receive loop that decrypts incoming frames and invokes `on_message`.
- Send outgoing messages framed and encrypted without blocking the caller unnecessarily.
- Trigger `on_error` / `on_disconnect` cleanly on socket errors or remote close.

## Edge Cases & Invariants
- Thread-safe socket send/close operations so background receive threads and main/UI threads do not race.
- Default callbacks (e.g., `print` or no-op) must work when run standalone without a GUI.
