import socket
import struct
import threading
import time

class UploadingServer:
    def __init__(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    def connect(self):
        self.sock.connect("localhost", 9999)
        self.sock.listen(1)
        

    def send_file(self, msg):
        totalsent = 0
        while totalsent < len(msg):
            sent = self.sock.send(msg[totalsent:])
            if sent == 0:
                raise RuntimeError("Socket connection broken")
            totalsent = totalsent + sent

    def recv_file(self):
        conn, _ = self.sock.accept()
        with open("recieved.txt", "wb") as f:
            total_received = 0
            while True:
                data = conn.recv(1024)
                if not data:
                    break
                f.write(data)
                total_received += len(data)

                if total_received >= 1024*1024:
                    print(f"{total_received // 1024*1024} MB received ")
                    time.sleep(0.3)

        conn.close()


    """def receive_file(self):
        chunks = []
        bytes_recd = 0
        while bytes_recd < MSGLEN:
            chunk = self.sock.recv(min())"""

sock = socket.socket()

def connect():
        #sock.connect(("localhost", 9999))
        sock.bind(("localhost", 9999))
        sock.listen(1)

def recv_file():
        conn, _ = sock.accept()
        with open("recieved.txt", "wb") as f:
            total_received = 0
            while True:
                data = conn.recv(1024)
                if not data:
                    break
                f.write(data)
                total_received += len(data)

                if total_received >= 1024*1024:
                    print(f"{total_received // 1024*1024} MB received ")
                    time.sleep(0.3)

        conn.close()

if __name__ == "__main__":
    ip = "127.0.0.1"
    port = 5555
    connect()
    recv_file()
    