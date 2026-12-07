import socket
import threading
import time
import unittest

from pynetwork.encrypter import Encrypter
from pynetwork.server import ChatServer, recv_frame, send_frame


def get_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class TestFraming(unittest.TestCase):
    def test_send_and_recv_frame_roundtrip(self):
        client_sock, server_sock = socket.socketpair()
        try:
            payload = b"PyNetwork length-prefixed packet"
            send_frame(client_sock, payload)
            received = recv_frame(server_sock)
            self.assertEqual(received, payload)
        finally:
            client_sock.close()
            server_sock.close()

    def test_recv_frame_returns_none_on_disconnect(self):
        client_sock, server_sock = socket.socketpair()
        client_sock.close()
        try:
            self.assertIsNone(recv_frame(server_sock))
        finally:
            server_sock.close()


class TestServerClientBroadcast(unittest.TestCase):
    def setUp(self):
        self.port = get_free_port()
        self.encrypter = Encrypter(key=73)
        self.server = ChatServer(host="127.0.0.1", port=self.port)
        self.server_thread = threading.Thread(target=self.server.start, daemon=True)
        self.server_thread.start()
        time.sleep(0.1)  # Give server socket a moment to bind and listen

    def test_two_clients_exchange_encrypted_message(self):
        c1 = socket.create_connection(("127.0.0.1", self.port), timeout=2)
        c2 = socket.create_connection(("127.0.0.1", self.port), timeout=2)
        try:
            c1.settimeout(2)
            c2.settimeout(2)

            original = b"[Alice] Hello Bob!"
            send_frame(c1, self.encrypter.encrypt(original))

            received_raw = recv_frame(c2)
            self.assertIsNotNone(received_raw)
            self.assertEqual(self.encrypter.decrypt(received_raw), original)
        finally:
            c1.close()
            c2.close()


if __name__ == "__main__":
    unittest.main()