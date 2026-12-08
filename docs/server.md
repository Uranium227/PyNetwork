# Host & Broadcast Server

## Purpose
Accept incoming peer connections, manage active client sockets, and relay/broadcast framed payloads.

## Boundaries & Dependencies
- **Pure Python only:** Uses `netcode.py` and standard library (`socket`, `threading`).
- **No Qt imports** (`PySide6` is strictly forbidden).
- **No GUI widgets or `QMessageBox` calls.**

## Core Responsibilities
- Bind to `(host, port)`, supporting explicit ports (e.g., `5555`) and ephemeral auto-assignment (`port=0` -> read actual port via `getsockname()[1]`).
- Run accept/client loops cleanly with thread-safe tracking of connected sockets.
- Broadcast incoming frames to active peers without crashing the server when a single client disconnects abruptly.

## Edge Cases & Invariants
- Sudden client drop mid-send or mid-recv must remove that client cleanly and keep other clients connected.
- Server startup/shutdown should be deterministic and testable on ephemeral ports (`127.0.0.1`, port `0`).
