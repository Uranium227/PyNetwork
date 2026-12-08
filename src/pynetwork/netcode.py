import base64
import socket
import struct

def encode_code(ip: str, port: str) -> str:
     #Packs IPv4 + port into 8-character code
    try:
        packed = socket.inet_aton(ip) + struct.pack("!H", port)
    except OSError:
         print("OSError packing problem netcode.py")
    return base64.urlsafe_b64encode(packed).decode("ascii")

def decode_code(code: str) -> tuple[str, int]:
    #Unpacks 8-character code into ip and port
    raw = base64.urlsafe_b64decode(code.strip().encode("ascii"))
    if len(raw) != 6:
         raise ValueError("Invalid code length")
    ip = socket.inet_ntoa(raw[:4])
    port = struct.unpack("!H", raw[4:])[0]
    return ip, port

if __name__ == "__main__":
     ip = "127.0.0.1"
     port = 5555
     code = encode_code(ip, port)
     print(f"IP: {ip} -> Code: {code}")
     print(f"{code} -> Decoded: {decode_code(code)}")
