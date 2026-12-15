import json
import os
import socket
import struct
import tempfile
import zipfile

sock = socket.socket()

def send_file(host="0.0.0.0", port=9999, path=""):
        path = os.path.normpath(path)
        name = os.path.basename(path)
        is_dir = os.path.isdir(path)
        temp_zip = None

        try:
                if is_dir:
                       fd, temp_zip = tempfile.mkstemp(suffix=".zip")
                       os.close(fd)
                       with zipfile.ZipFile(temp_zip, "w", zipfile.ZIP_DEFLATED) as zf:
                              for root, _, files in os.walk(path):
                                     for file in files:
                                            full_path = os.path.join(root, file)
                                            rel_path = os.path.relpath(full_path, path)
                                            zf.write(full_path, rel_path)
                       sending_target = temp_zip
                else:
                       sending_target = path

                filesize = os.path.getsize(sending_target)
                header = json.dumps({
                       "name": name,
                       "is_dir": is_dir,
                       "size": filesize
                }).encode("utf-8")

                with socket.create_connection((host, port)) as sock:
                       sock.sendall(struct.pack("!I", len(header)) + header)

                       with open(sending_target, "rb") as f:
                            sock.sendfile(f)
        finally:
               if temp_zip and os.path.exists(temp_zip):
                      os.remove(temp_zip)

        print("File sent succesfully")
        sock.close()

if __name__ == "__main__":
    send_file("localhost", 9999, input("What file do you want to send (Use location):"))