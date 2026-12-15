import json
import os
import socket
import struct
import tempfile
import zipfile

sock = socket.socket()

def recv_exact(sock, n):
     data = bytearray()
     while len(data) < n:
          chunk = sock.recv(n - len(data))
          if not chunk:
            raise ConnectionError("Connection closed early")
          data.extend(chunk)
          print(chunk)
     return (bytes(data))

def recv_file(sock, dest_path, size):
        remaining = size
        package_counter = 0 # counts packages in case something unexpected happens
        with open(dest_path, "wb") as f:
            total_received = 0
            while remaining > 0:
                chunk = sock.recv(min(65536, remaining)) # get the data (i don't know if it is correct but i assume if this function returns true that means data is safely transferred from beginning to end)
                if not chunk:
                    with open("log.txt", "wb") as log:
                        log_data = f"{package_counter} is package count"
                        log.write(log_data.encode()) 
                    raise ConnectionError("Connection closed early")
                f.write(chunk)
                remaining -= len(chunk)
                package_counter += 1
                total_received += len(chunk)
                print(f"{total_received / (1024*1024)} MB received ")
                print(f"{package_counter} is the package count")

def receive_loop(host="0.0.0.0", port=9999, save_dir="Downloads"):
    os.makedirs(save_dir, exist_ok=True)

    with socket.create_server((host, port)) as server:
        print(f"Listening on {host}:{port}...")
        while True:
            conn, _ = server.accept()
            with conn:
                (header_len,) = struct.unpack("!I", recv_exact(conn, 4))
                meta = json.loads(recv_exact(conn, header_len).decode("utf-8"))

                name = os.path.basename(meta["name"])
                size = meta["size"]
                dest = os.path.join(save_dir, name)

                if meta["is_dir"]:
                    fd, temp_zip = tempfile.mkstemp(suffix=".zip")
                    os.close(fd)
                    try:
                        recv_file(conn, temp_zip, size)
                        os.makedirs(dest, exist_ok=True)
                        with zipfile.ZipFile(temp_zip, "r") as zf:
                            zf.extractall(dest)
                        print(f"Received folder: {dest}")
                    finally:
                        if os.path.exists(temp_zip):
                            os.remove(temp_zip)

                else:
                    recv_file(conn, dest, size)
                    print(f"Received File: {dest}")
    conn.close()
    print("Closed")
    

if __name__ == "__main__":
    receive_loop()
    