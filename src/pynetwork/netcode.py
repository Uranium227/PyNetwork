import socket
import time

CHUNK = 128 * 1024
IDLE_TIMEOUT = 30.0             # seconds of silence before a transfer is aborted
ACK_OK, ACK_FAIL = b"\x01", b"\x00"


class TransferCancelled(Exception):
    pass


def fmt_size(n):
    n = float(n)
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024


def local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))   # no packet is actually sent
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


class Progress:
    """Throttled progress callback: emit(phase, done, total, bytes_per_second)."""

    def __init__(self, emit, phase, interval=0.1):
        self.emit, self.phase, self.interval = emit, phase, interval
        self.start = time.monotonic()
        self.last = float("-inf")

    def __call__(self, done, total):
        now = time.monotonic()
        if done >= total or now - self.last >= self.interval:
            self.last = now
            speed = done / max(now - self.start, 1e-6)
            self.emit(self.phase, done, total, speed)