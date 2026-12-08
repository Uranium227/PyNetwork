import socket

sock = socket.socket()

def connect_server():
        sock.connect(("localhost", 9999))

def send_file():
        sock.send(b"START")
        with open("demo.txt", "rb") as f:
            while True:
                data = f.read(1024)
                if not data:
                     break
                sock.send(b"ST")
                sock.send(data)
                sock.send(b"FN")

        sock.send(b"END")
        print("File sent succesfully")
        sock.close()

if __name__ == "__main__":
    connect_server()
    send_file()