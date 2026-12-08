# PyNetwork

A high-speed, serverless peer-to-peer (P2P) local file transfer engine built in Python with a decoupled `PySide6` desktop interface. Designed for moving large files directly between machines over LAN or direct TCP connections with minimal memory overhead, chunk-level integrity verification, and multi-stream throughput optimization.

---

## Key Features

- **Streaming Chunk Architecture:** Transfers multi-gigabyte files in fixed-size blocks without loading entire files into RAM.
- **Multi-Stream Parallel Transfers:** Splits large files into byte ranges across parallel TCP worker streams to maximize link utilization.
- **End-to-End Integrity Verification:** Computes and validates SHA-256 digests to guarantee zero silent corruption during transit.
- **Custom Binary Wire Protocol:** Length-prefixed framing (`struct`) separating control metadata (filename, file size, chunk offsets, hashes) from raw binary payloads.
- **Modular & Testable Design:** Core networking, framing, and transfer logic are completely decoupled from the `PySide6` GUI and verified with automated unit and loopback integration tests.

---

## Architecture

```text
PyNetwork/
├── src/pynetwork/
│   ├── netcode.py       # Length-prefixed binary framing & socket stream primitives
│   ├── server.py        # Multi-client / parallel stream listener & receiver engine
│   ├── client.py        # Outbound peer connector, chunk dispatcher & callbacks
│   ├── encrypter.py     # Invite/endpoint encoding & session authentication
│   └── gui.py           # PySide6 desktop interface & Qt signal bridge
├── tests/               # Unit & localhost loopback integration tests
└── scratch/             # Experimental protocol & throughput benchmarks