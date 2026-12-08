# PyNetwork

[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=ffdd54)](https://www.python.org/)
[![PySide6](https://img.shields.io/badge/UI-PySide6-41CD52?style=for-the-badge&logo=qt&logoColor=white)](https://doc.qt.io/qtforpython-6/)
[![Protocol](https://img.shields.io/badge/transport-P2P%20%2F%20TCP-0A66C2?style=for-the-badge)](#binary-wire-protocol)
[![Status](https://img.shields.io/badge/status-active%20pivot-brightgreen?style=for-the-badge)](#development-progression)

A high-speed, serverless peer-to-peer (P2P) local file transfer engine written in Python with a decoupled `PySide6` desktop interface. Built for transferring large files directly between machines over a local area network (LAN) or direct TCP connections with low memory overhead, chunk-level integrity verification, multi-stream throughput optimization, and automated testing.

---

## Table of Contents

- [Overview & Design Philosophy](#overview--design-philosophy)
- [Key Features](#key-features)
- [Architecture & Module Boundaries](#architecture--module-boundaries)
- [Binary Wire Protocol](#binary-wire-protocol)
- [Transfer & Integrity Pipeline](#transfer--integrity-pipeline)
- [Repository Layout](#repository-layout)
- [Getting Started](#getting-started)
- [Benchmarking Methodology](#benchmarking-methodology)
- [Development Progression](#development-progression)
- [Roadmap](#roadmap)

---

## Overview & Design Philosophy

`PyNetwork` is engineered around a simple principle: **move bytes directly between peers at high speed without loading entire files into RAM or routing traffic through a cloud relay.**

Rather than treating every payload as a small text string buffered completely in memory, the engine treats files as ordered byte streams broken into chunks, framed with explicit binary headers, and verified via SHA-256 digests.

### Core Engineering Priorities
1. **Low Memory Footprint:** Stream file slices from disk to sockets and from sockets directly to disk using bounded buffers—avoiding multi-gigabyte RAM spikes.
2. **Throughput Over Boilerplate:** Optimize chunk sizing, socket buffer behavior, and parallel stream workers, then measure real MB/s instead of guessing.
3. **Strict Layer Separation:** Keep low-level socket framing, transfer coordination, session/invite encoding, and `PySide6` UI code cleanly separated so core modules can be tested headlessly.
4. **Verifiable Integrity:** Detect corrupted or truncated transfers before marking a file complete.

---

## Key Features

- **Streaming Chunk I/O:** Reads and writes files in configurable blocks rather than buffering whole files in memory.
- **Multi-Stream Parallel Transfers:** Splits large files into byte ranges across concurrent TCP worker streams to keep network buffers saturated.
- **SHA-256 Integrity Checks:** Verifies file and/or chunk digests to catch bit flips, partial writes, or wrong-session mismatches.
- **Explicit Binary Wire Framing:** Uses fixed-size `struct` headers (`!Q` 64-bit unsigned lengths) so transfers easily exceed 4 GB without integer overflow.
- **Decoupled `PySide6` Desktop UI:** Connects background transfer threads to Qt widgets via signals/slots while keeping core networking pure Python.
- **Automated Test Suite:** Supports unit and localhost (`127.0.0.1`) loopback tests, including ephemeral port binding (`port=0`) and offscreen Qt runs (`QT_QPA_PLATFORM=offscreen`).

---

## Architecture & Module Boundaries

The project separates low-level transport, transfer coordination, cryptographic/session helpers, and UI presentation:

- **`netcode.py` (Transport & Framing Layer):** Handles exact byte reads/writes (`recv` / `sendall` loops), length-prefixed binary framing, and socket lifecycle helpers. Pure Python standard library only; no Qt imports.
- **`server.py` (Listener & Receiver Engine):** Binds to a host and port (supporting explicit ports or ephemeral port `0`), accepts peer/worker connections, receives metadata and chunk frames, writes byte ranges to disk, and verifies integrity. Pure Python only; no Qt widgets or dialogs.
- **`client.py` (Sender & Peer Dispatcher):** Connects to target peers, dispatches file offers and chunk ranges across single or parallel streams, reports progress via callbacks (`on_progress`, `on_complete`, `on_error`, `on_disconnect`), and remains usable from CLI scripts or GUIs. Pure Python only; no Qt imports.
- **`encrypter.py` (Session & Invite Encoding):** Handles invite/endpoint encoding and optional packet/session authentication or encryption boundaries without leaking UI or socket loop logic.
- **`gui.py` (Desktop Interface & Signal Bridge):** Provides the `PySide6` interface (file/folder selection, host/join controls, progress bars, speed/ETA readouts) and bridges background callbacks into Qt signals safely on the main thread.

---

## Binary Wire Protocol

TCP is a byte stream—it does not preserve message boundaries. Every frame sent over a connection begins with a fixed binary header so the receiver knows the frame type and exact byte count before reading the payload.

### Header Layout (9 Bytes Total)

| Offset | Field | Format | Size | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| `0` | **Message Type** | `uint8` (`!B`) | `1 byte` | Identifies frame role (`0x01` = Metadata Offer, `0x02` = Binary Chunk, `0x03` = Ack / Status / Complete) |
| `1..8` | **Payload Length** | `uint64` (`!Q`) | `8 bytes` | Exact byte length of the following payload (supports payloads > 4 GB) |
| `9..N` | **Payload** | `bytes` | `N bytes` | UTF-8 JSON control metadata or raw binary file chunk |

### Protocol Invariants
- Validate `payload_length` against a sane maximum frame cap before allocating buffers.
- Always loop `recv` until `remaining == 0` or the peer cleanly closes (`b""`), raising a transport error on unexpected EOF or reset.
- Never embed raw file bytes inside JSON strings; send control headers separately from binary chunk payloads.

---

## Transfer & Integrity Pipeline

1. **Handshake
