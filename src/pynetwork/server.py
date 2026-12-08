import socket
import struct
import threading
import time

sock = socket.socket()

def connect():
        sock.bind(("localhost", 9999))
        sock.listen(1)

def recv_file():
        conn, _ = sock.accept()
        with open("recieved.txt", "wb") as f:
            total_received = 0
            while True:
                data = conn.recv(1024)
                print(data)
                if not data:
                    break
                f.write(data)
                total_received += len(data)

                if total_received >= 1024*1024:
                    print(f"{total_received // 1024*1024} MB received ")
                    time.sleep(0.3)

        conn.close()

if __name__ == "__main__":
    connect()
    recv_file()
    