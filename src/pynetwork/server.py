import socket
import struct
import threading
import time

sock = socket.socket()

def connect():
        sock.bind(("0.0.0.0", 9999))
        sock.listen(1)

def recv_file():
        package_counter = 0 # counts packages in case something unexpected happens
        conn, _ = sock.accept()
        with open("recieved.txt", "wb") as f:
            total_received = 0
            while True:
                raw_data = conn.recv(1024) # get the data (i don't know if it is correct but i assume if this function returns true that means data is safely transferred from beginning to end)
                if not raw_data: 
                    break                    
                write_data = raw_data
                f.write(write_data)
                package_counter += 1
                total_received += len(raw_data)
                print(f"{total_received / (1024*1024)} MB received ")
                print(f"{package_counter} is the package count")
                
        with open("log.txt", "wb") as log:
            log_data = f"{package_counter} is package count"
            log.write(log_data.encode())
        conn.close()

if __name__ == "__main__":
    connect()
    recv_file()
    