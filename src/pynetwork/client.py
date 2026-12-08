import socket
import threading

#from encrypter import Encrypter
#from server import TransferingServer

class DownloadingClient:
    def __init__(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    def listen_server(self, host, port):
        self.sock.connect()
        self.sock.listen()

    def receive_file(self) -> str:
        chunks = []
        bytes_recd = 0
        fullchunk: str = ""
        for ab in chunks:
            fullchunk += ab
        print(fullchunk)
        while bytes_recd < len(fullchunk):
            chunk = self.sock.recv(min(len(fullchunk)- bytes_recd, 2048))
            if chunk == "":
                raise RuntimeError("Socket connection broken")
            chunks.append(chunk)
            bytes_recd = bytes_recd + len(chunk)
        return "".join(chunks)

if __name__ == "__main__":
    ip = "127.0.0.1"
    port = 5555
    DownloadingClient.listen_server(ip, port)
    while True:
        print(DownloadingClient.receive_file(self=None))