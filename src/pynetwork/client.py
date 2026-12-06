import socket
import threading

from pynetwork.encrypter import Encrypter
from server import recv_frame, send_frame

class ChatClient:
    def __init__(self, host:str, port: int = 5555, username: str = "User", encrypter: Encrypter | None = None):
        self.host = host
        self.port = port
        self.username = username
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.running = False
        self.encrypter = encrypter or Encrypter(key=73)

    def _receive_loop(self) -> None:
        #Runs in a backround thread to print incoming messages
        try:
            while self.running:
                payload = recv_frame(self.sock)
                if payload is None:
                    print("\n[*] Server closed the connection")
                    break
                #Plug another encrypter (if you need real security)
                decrypted = self.encrypter.decrypt(payload)
                print(f"\n{decrypted.decode('utf-8')}\n> ", end="", flush=True)
        except OSError:
            pass
        finally:
            self.running = False