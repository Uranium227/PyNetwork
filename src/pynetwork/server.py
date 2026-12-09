import socket
import struct
import threading
import time

sock = socket.socket()

def connect():
        sock.bind(("localhost", 9999))
        sock.listen(1)

def recv_file():
        package_counter = 0
        conn, _ = sock.accept()
        with open("recieved.txt", "wb") as f:
            total_received = 0
            while True:
                package_counter += 1
                raw_data = conn.recv(1024)
                data = raw_data.decode()
                if data[0:2] == "ST" and data[len(data)-2:len(data)] == "FN":
                    outpackage_data = data[2:len(data)-2]
                    print(outpackage_data)
                    print("Package is ready")
                if not raw_data:
                    break
                write_data = outpackage_data.encode()
                f.write(write_data)
                total_received += len(raw_data)

                if total_received >= 1024*1024:
                    print(f"{total_received // 1024*1024} MB received ")
                    time.sleep(0.3)

        conn.close()

if __name__ == "__main__":
    connect()
    recv_file()
    