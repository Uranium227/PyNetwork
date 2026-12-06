import base64
import socket
import struct

def get_local_ip():
    #Returns this machine's LAN IP
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except OSError:
            return "127.0.0.1"
    finally:
         s.close()

def encode_code(ip: str, port: str) -> str:
     #Packs IPv4 + port into 8-character code
    packed = socket.inet_aton(ip) + struct.pack("!H", port)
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
     ip = get_local_ip()
     code = encode_code(ip, 5555)
     print(f"IP: {ip} -> Code: {code}")
<<<<<<< HEAD
     print(f"Decoded: {decode_code(code)}")
=======
     print(f"Decoded: {decode_code(code)}")
>>>>>>> e10eec32956f311a1c28ab79c691e36e53af2a5b
