# netcode.md — Wire Framing & Transport Primitives

## Purpose
Provide low-level, stateless socket framing and byte-level transport helpers shared by `server.py` and `client.py`.

## Boundaries & Dependencies
- **Pure Python only:** Standard library (`socket`, `struct`) and `encrypter.py` if needed.
- **No Qt imports** (`PySide6` is strictly forbidden).
- **No UI state or user prompts.**

## Core Responsibilities
- Length-prefixed message framing (`send_frame` / `recv_frame`) to prevent TCP stream fragmentation and coalescing bugs.
- Clean handling of partial reads (`recv` loops until exact byte count is read).
- Returning `None` or raising a clear transport error on peer disconnect or socket reset.

## Edge Cases & Invariants
- Empty payloads (`b""`) must be handled predictably without hanging `recv_frame`.
- Oversized length headers must be validated before allocating buffers.
- Sockets must not leak on partial write/read failures.
