import socket
import struct
import threading
import time

sock = socket.socket()

def connect():
        sock.bind(("0.0.0.0", 9999))
        sock.listen(1)

def recv_file():
        package_counter = 0
        conn, _ = sock.accept()
        with open("recieved.txt", "wb") as f:
            total_received = 0
            while True:
                package_counter += 1
                raw_data = conn.recv(1024)
                if not raw_data:
                    break
                write_data = raw_data
                f.write(write_data)
                print(raw_data)
                print(f"{len(raw_data)} is the length of raw data")
                total_received += len(raw_data)

                if total_received >= 1024*1024:
                    print(f"{total_received} is the total received")
                    print(f"{total_received / (1024*1024)} MB received ")
                    print(f"{package_counter} is the package count")
                    #time.sleep(0.3)

        conn.close()

if __name__ == "__main__":
    connect()
    recv_file()
    