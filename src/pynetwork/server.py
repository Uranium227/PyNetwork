import socket
import struct
import threading

"""
Important*

Now server does not stop and probably does not work either (probably something keeps server  busy)

probably the bug is in the lines that i marked

"""

def send_frame(sock: socket.socket, payload: bytes) -> None:
    #Sends a 4-byte length header
    header = struct.pack("!I", len(payload))
    sock.sendall(header + payload)

def recv_exact(sock: socket.socket, n: int) -> bytes | None:
    #Reads exactly n bytes from the socket, or returns None if disconnected
    buf = bytearray()
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            return None
        buf.extend(chunk)
    return bytes(buf)

def recv_frame(sock: socket.socket) -> bytes | None:
    #Reads one complete length-prefixed frame
    header = recv_exact(sock, 4)
    if not header:
        return None
    length = struct.unpack("!I", header)[0]
    return recv_exact(sock, length)

class ChatServer:
    def __init__(self, host: str = "0.0.0.0", port: int = 5555):
        self.host = host
        self.port = port
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.clients: list[socket.socket] = []
        self.lock = threading.Lock()
        self.running = False

    def broadcast(self, payload: bytes, sender:socket.socket |  None = None) -> None:
        #Relays a payload to every connected client except the sender
        dead: list[socket.socket] = []
        with self.lock:
            for client in self.clients:
                if client is sender:
                    continue
                try:
                    send_frame(client, payload)
                except OSError:
                    dead.append(client)
            for client in dead:
                self.clients.remove(client)
                client.close

    def _handle_client(self, client:socket.socket, addr: tuple[str, int]) -> None:
        print(f"[+] Connected: {addr[0]}:{addr[1]}")
        try:
            while self.running:
                payload = recv_frame(client)
                if payload is None:
                    break
                self.broadcast(payload, sender=client)
        except OSError:
            pass
        finally:
            with self.lock:
                if client in self.clients:
                    self.clients.remove(client)
            client.close()
            print(f"[-] Disconnected: {addr[0]:{addr[1]}}")

    def start(self) -> None:
        #Binds the socket and loops to accept incoming clients
        self.sock.bind((self.host, self.port))
        self.sock.listen()
        self.running = True
        print(f"[*] Server listening on {self.host}:{self.port}")

        """try:
            while self.running:
                try:
                    client, addr = self.sock.accept()
                except:
                    continue
                with self.lock:                             //This lines have to be fixed,
                    self.clients.append(client)             //Something keeps server from stopping or running not full tested
                thread = threading.Thread(
                    target=self._handle_client,
                    args=(client, addr),
                    daemon=True
                )
                thread.start()
        except OSError:
            pass
        finally:
            self.stop()"""

    def stop(self) -> None:
        #Shuts down the server and closes all active client sockets
        self.running = False
        with self.lock:
            for client in self.clients:
                client.close()
            self.clients.clear()
        self.sock.close()


if __name__ == "__main__":
    server = ChatServer(port=5555)
    try:
        server.start()
    except KeyboardInterrupt:
        print("\n[*] Shutting down the server")
        server.stop()



