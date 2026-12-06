import socket
import threading

from encrypter import Encrypter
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

    def connect(self) -> None:
        """Connects to the server and starts the input/send loop."""
        try:
            self.sock.connect((self.host, self.port))

            self.running = True
            print(f"[*] Connected to {self.host}:{self.port} as {self.username}")
            print("[*] Type /quit to disconnect.")
            
            recv_thread = threading.Thread(target=self._receive_loop, daemon=True)
            recv_thread.start()
            
            try:
                while self.running:
                    text = input("> ")
                    if not self.running:
                        break
                    if text.strip().lower() == "/quit":
                                break
                    if not text.strip():
                        continue
            
                    raw_message = f"[{self.username}] {text}".encode("utf-8")
                    encrypted = self.encrypter.encrypt(raw_message)
                    send_frame(self.sock, encrypted)
            except (KeyboardInterrupt, EOFError, OSError):
                pass
            finally:
                self.close()
        except ConnectionRefusedError:
            print("No connection could be made because the target machine actively refused it")
            self.running = False
            client.close()
            return None
        

    def close(self) -> None:
        self.running = False
        self.sock.close()
        print("[*] Disconnected.")


if __name__ == "__main__":
    name = input("Username: ").strip() or "User"
    client = ChatClient(host="127.0.0.1", port=5555, username=name)
    client.connect()