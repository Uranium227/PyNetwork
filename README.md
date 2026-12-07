# PyNetwork

![Python](https://img.shields.io/badge/Python-3.11%2B-blue?logo=python&logoColor=white)
![GUI](https://img.shields.io/badge/GUI-PySide6%20(Qt6)-41CD52?logo=qt&logoColor=white)
![Architecture](https://img.shields.io/badge/Architecture-Serverless%20TCP-orange)
![Tests](https://img.shields.io/badge/Tests-unittest-brightgreen)

**PyNetwork** is a fast, lightweight, serverless desktop communication application built in Python. Designed for low-latency messaging without central cloud servers, databases, or user accounts, PyNetwork lets any user spin up a private chat room directly from their machine and invite others to connect.

Under the hood, it combines raw TCP sockets, custom length-prefixed binary framing, multithreaded connection handling, a plug-and-play encryption layer, and a native **PySide6 (Qt 6)** desktop interface.

---

## Table of Contents

- [Key Features](#key-features)
- [Architecture Overview](#architecture-overview)
- [Getting Started (Local Network / LAN)](#getting-started-local-network--lan)
- [Connecting Outside Your Local Network (Over the Internet)](#connecting-outside-your-local-network-over-the-internet)
- [Customizing the Encryption Layer](#customizing-the-encryption-layer)
- [Running the Test Suite](#running-the-test-suite)
- [Roadmap](#roadmap)
- [Security Disclaimer](#security-disclaimer)
- [License](#license)

---

## Key Features

* **Serverless Host/Join Model:** No external servers, sign-ups, or subscriptions. One participant clicks **Host Room** to run the server locally, and others connect directly via `IP:Port`.
* **Low-Latency Direct TCP:** Built directly on Python's `socket` and `threading` modules for instant message delivery without third-party relay overhead.
* **Length-Prefixed Binary Framing:** Uses Python's `struct` module to prepend a fixed-size length header to every packet, preventing TCP stream fragmentation and merged-message bugs.
* **Modular Encryption (`encrypter.py`):** Clean, swappable encryption interface. Ships with a lightweight template cipher for learning and testing, and can be swapped for production-grade cryptography (e.g., `AES-GCM` or `Fernet`) without touching the network code.
* **Native Desktop GUI (`PySide6`):** Responsive Qt 6 interface using thread-safe signals to decouple background socket loops from UI rendering.
* **Graceful Error Handling:** Handles offline hosts, refused connections, and unexpected disconnects cleanly without crashing the client.
* **Automated Unit Tests:** Includes a `unittest` suite and a portable batch runner (`run_tests.bat`) to verify core components.

---

## Architecture Overview

PyNetwork is separated into three independent layers so each part can be tested, upgraded, or replaced without rewriting the rest of the application:

1. **Transport & Framing Layer (`server.py`, `client.py`, `netcode.py`):**
   * Manages raw TCP socket connections and background receive threads.
   * Wraps every outgoing byte payload with a 4-byte unsigned integer length prefix (`send_frame`) and reads exact byte counts on the receiving end (`recv_frame`). This guarantees that every message arrives intact, regardless of how the OS splits TCP packets.
2. **Encryption Layer (`encrypter.py`):**
   * Sits directly between the message text and the socket framing layer.
   * Exposes a simple `encrypt(data: bytes) -> bytes` and `decrypt(data: bytes) -> bytes` contract.
3. **Presentation Layer (`gui.py`):**
   * Provides the **Launcher** (Create a Chat / Join a Chat) and **Chat Window**.
   * Bridges background socket threads to the Qt event loop via signals so incoming messages update the screen safely without freezing the UI.

---

## Getting Started (Local Network / LAN)

Out of the box, PyNetwork works immediately on your local machine (`127.0.0.1`) or between any devices connected to the same Wi-Fi or local network (LAN).

### 1. Prerequisites
* Python 3.11 or higher (tested on Python 3.13)
* `pip` package manager

### 2. Installation
Clone the repository and install the GUI dependency:

```bash
git clone [https://github.com/Uranium227/PyNetwork.git](https://github.com/Uranium227/PyNetwork.git)
cd PyNetwork
pip install PySide6
```

### 3. Running Locally

**To Host a Room:**
1. Run the application:
   ```bash
   python gui.py
   ```
2. Enter your display name and click **Host Room**.
3. The server binds to `0.0.0.0:5555` and waits for incoming connections.
4. Find your local IPv4 address to share with devices on the same Wi-Fi:
   * **Windows:** Run `ipconfig` in Command Prompt and look for `IPv4 Address` (e.g., `192.168.1.15`).
   * **macOS / Linux:** Run `ip a` or `ifconfig`.

**To Join a Room:**
1. Run `python gui.py` on another device (or open a second window on the same PC to test with `127.0.0.1`).
2. Enter your display name, the Host's IP address, and port `5555`.
3. Click **Connect**.

---

## Connecting Outside Your Local Network (Over the Internet)

Because PyNetwork is serverless, home routers and firewalls (**NAT**) block unsolicited incoming connections by default. For that reason, **PyNetwork works on a local network out of the box**, and requires a one-time networking step on the **Host's side only** to accept connections over the internet.

Guests do not need to configure anything—they simply enter the Host's external address and port. **No code changes are required** for any of the three methods below:

### Method 1: Virtual LAN via Tailscale (Easiest & Recommended)
A mesh VPN like **Tailscale** or **ZeroTier** creates a private, encrypted virtual LAN between you and your friends across the internet.

1. Both the Host and Guest install [Tailscale](https://tailscale.com/) and sign into the same network (or share a machine).
2. The Host launches PyNetwork and clicks **Host Room**.
3. The Guest enters the Host's Tailscale IP (`100.x.x.x`) and port `5555`, then clicks **Connect**.

* **Pros:** Works behind strict dorm/university Wi-Fi and CGNAT ISPs, requires zero router configuration, and adds WireGuard encryption automatically.

### Method 2: Router Port Forwarding (Direct Public IP)
If the Host has admin access to their home router and their ISP does not use CGNAT:

1. Log into your router's admin panel (typically `http://192.168.1.1` or `http://192.168.0.1`).
2. Navigate to **Port Forwarding** (sometimes under *NAT* or *Virtual Servers*).
3. Add a new rule:
   * **Protocol:** TCP
   * **External Port:** `5555`
   * **Internal IP:** Your PC's local IPv4 address (e.g., `192.168.1.15`)
   * **Internal Port:** `5555`
4. Allow Python / TCP port `5555` through Windows Firewall (or your OS firewall).
5. Look up your public IP address (e.g., via `curl ifconfig.me`) and share `YOUR_PUBLIC_IP:5555` with Guests.

* **Note:** This method will not work on restricted networks (university dorms, corporate Wi-Fi) or ISPs behind Carrier-Grade NAT (CGNAT).

### Method 3: TCP Tunneling (No Router Access Needed)
If you cannot access router settings and don't want Guests to install a VPN, use a TCP tunneling tool like **ngrok** or **playit.gg**.

1. Start hosting a room in PyNetwork on port `5555`.
2. Open a terminal and start a TCP tunnel:
   ```bash
   ngrok tcp 5555
   ```
3. Share the generated forwarding host and port (for example, `0.tcp.ngrok.io` and port `14321`) with Guests to connect.

---

## Customizing the Encryption Layer

PyNetwork is designed so you can drop in your own encryption algorithm without modifying `server.py`, `client.py`, or `gui.py`. Any custom class simply needs to implement two methods:

```python
class CustomEncrypter:
    def encrypt(self, data: bytes) -> bytes:
        # Return encrypted bytes
        ...

    def decrypt(self, data: bytes) -> bytes:
        # Return original plaintext bytes
        ...
```

Pass your custom instance into `ChatClient(..., encrypter=CustomEncrypter())` to activate it across the session.

---

## Running the Test Suite

To verify that framing and encryption pass all checks, run the test suite from the project root:

**Windows:**
```cmd
run_tests.bat
```

**macOS / Linux / Cross-platform:**
```bash
python -m unittest discover tests
```

---

## Roadmap

- [x] Length-prefixed TCP framing (`netcode.py`)
- [x] Multithreaded server and client engine (`server.py`, `client.py`)
- [x] Modular encryption interface and unit tests (`encrypter.py`, `tests/`)
- [x] Native `PySide6` desktop GUI (`gui.py`)
- [ ] Structured packet protocol (`JOIN`, `LEAVE`, `MSG`, `DM`, `PING`)
- [ ] Production E2EE backend (X25519 key exchange + AES-GCM / ChaCha20-Poly1305)
- [ ] Optional automatic router port forwarding via UPnP (`miniupnpc`)
- [ ] Chunked file transfers with SHA-256 integrity verification
- [ ] Standalone `.exe` release packaged with PyInstaller

---

## Security Disclaimer

The default `encrypter.py` included in this repository is a lightweight, educational template meant for learning and customization—**it is not cryptographically secure**. If you expose your host directly to the public internet (via Port Forwarding or a TCP tunnel), either swap in an authenticated cipher (such as `cryptography.fernet` or `AES-GCM`) or run your connection over an encrypted tunnel like Tailscale.

---

## License

This project is open-source and available under the [MIT License](LICENSE).
