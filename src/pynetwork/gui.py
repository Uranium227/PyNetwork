import socket
import sys
import threading

from PySide6.QtCore import QObject, Signal
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QStackedWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from encrypter import Encrypter, decode_invite, encode_invite
from server import ChatServer, recv_frame, send_frame


def get_local_ip() -> str:
    #Best-effort lookup of this machine's LAN IPv4 address
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"


class NetworkBridge(QObject):
    #Thread-safe bridge between background TCP sockets and the Qt UI

    message_received = Signal(str)
    connected = Signal(str)
    error_occurred = Signal(str)
    disconnected = Signal()

    def __init__(self, encrypter: Encrypter | None = None):
        super().__init__()
        self.encrypter = encrypter or Encrypter(key=73)
        self.sock: socket.socket | None = None
        self.running = False
        self.username = "User"

    def connect_to_server(self, host: str, port: int, username: str) -> None:
        self.username = username
        threading.Thread(
            target=self._connect_worker,
            args=(host, port),
            daemon=True,
        ).start()

    def _connect_worker(self, host: str, port: int) -> None:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        #sock.settimeout(1.0) # Server gets affected, can create problems 
        try:
            sock.connect((host, port))
        except ConnectionRefusedError:
            sock.close()
            self.error_occurred.emit(
                f"Connection refused by Host. Is the host running?"
            )
            print("ConnectionRefusedError")
            return
        except TimeoutError:
            sock.close()
            self.error_occurred.emit(
            f"Connection refused by Host. Is the host running?"
            )
            print("TimeoutError")
        except OSError as exc:
            sock.close()
            self.error_occurred.emit(f"Network error: {exc}")
            return

        self.sock = sock
        self.running = True
        self.connected.emit(f"{host}:{port}")
        self._receive_loop()

    def _receive_loop(self) -> None:
        try:
            while self.running and self.sock is not None:
                payload = recv_frame(self.sock)
                if payload is None:
                    self.message_received.emit("[*] Server closed the connection.")
                    break
                decrypted = self.encrypter.decrypt(payload).decode("utf-8", errors="replace")
                self.message_received.emit(decrypted)
        except OSError:
            pass
        finally:
            self.disconnect()

    def send_message(self, text: str) -> None:
        if not self.running or self.sock is None:
            return
        try:
            raw = f"{self.username}: {text}".encode("utf-8")
            encrypted = self.encrypter.encrypt(raw)
            send_frame(self.sock, encrypted)
        except OSError as exc:
            self.error_occurred.emit(f"Failed to send message: {exc}")
            self.disconnect()

    def disconnect(self) -> None:
        was_running = self.running
        self.running = False
        if self.sock is not None:
            try:
                self.sock.close()
            except OSError:
                pass
            self.sock = None
        if was_running:
            self.disconnected.emit()


class PyNetworkWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PyNetwork")
        self.resize(620, 520)
        #self.setMaximumSize(620, 520)
        #self.setMinimumSize(620, 520)  #Need fix

        self.bridge = NetworkBridge()
        self.server: ChatServer | None = None
        self.invite_code = ""

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        self._build_launcher_page()
        self._build_chat_page()
        self._connect_signals()
        self._apply_styles()

        self.mode: str = None

    def _build_launcher_page(self) -> None:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(40, 32, 40, 32)
        layout.setSpacing(14)

        title = QLabel("PyNetwork")
        title.setObjectName("title")
        subtitle = QLabel("Low-latency serverless desktop chat")
        subtitle.setObjectName("subtitle")

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Display name (e.g. Tommy)")

        # Host section
        host_label = QLabel("Create a Chat")
        host_label.setObjectName("section")
        host_row = QHBoxLayout()
        self.host_port_input = QLineEdit("5555")
        self.host_port_input.setPlaceholderText("Port")
        self.host_btn = QPushButton("Host Room")
        self.host_btn.setObjectName("primary")
        host_row.addWidget(self.host_port_input, 1)
        host_row.addWidget(self.host_btn, 2)

        # Join section
        join_label = QLabel("Join a Chat")
        join_label.setObjectName("section")
        self.join_code_input = QLineEdit()
        self.join_code_input.setPlaceholderText("Invite Code (PYN-XXXXX-XXXXX) or IP:Port")
        self.join_btn = QPushButton("Connect")
        self.join_btn.setObjectName("primary")

        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(8)
        layout.addWidget(QLabel("Username"))
        layout.addWidget(self.username_input)
        layout.addSpacing(10)
        layout.addWidget(host_label)
        layout.addLayout(host_row)
        layout.addSpacing(10)
        layout.addWidget(join_label)
        layout.addWidget(self.join_code_input)
        layout.addWidget(self.join_btn)
        layout.addStretch()

        self.stack.addWidget(page)

    def _build_chat_page(self) -> None:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(10)

        top_bar = QHBoxLayout()
        self.status_label = QLabel("Connected")
        self.status_label.setObjectName("status")
        self.copy_btn = QPushButton("Copy Invite Code")
        self.disconnect_btn = QPushButton("Disconnect")
        self.disconnect_btn.setObjectName("danger")
        top_bar.addWidget(self.status_label, 1)
        top_bar.addWidget(self.copy_btn)
        top_bar.addWidget(self.disconnect_btn)

        self.chat_feed = QTextEdit()
        self.chat_feed.setReadOnly(True)

        bottom_bar = QHBoxLayout()
        self.msg_input = QLineEdit()
        self.msg_input.setPlaceholderText("Type a message and press Enter...")
        self.send_btn = QPushButton("Send")
        self.send_btn.setObjectName("primary")
        bottom_bar.addWidget(self.msg_input, 1)
        bottom_bar.addWidget(self.send_btn)

        layout.addLayout(top_bar)
        layout.addWidget(self.chat_feed, 1)
        layout.addLayout(bottom_bar)

        self.stack.addWidget(page)

    def _connect_signals(self) -> None:
        self.host_btn.clicked.connect(self.on_host_clicked)
        self.join_btn.clicked.connect(self.on_join_clicked)
        self.send_btn.clicked.connect(self.on_send_clicked)
        self.msg_input.returnPressed.connect(self.on_send_clicked)
        self.copy_btn.clicked.connect(self.on_copy_invite)
        self.disconnect_btn.clicked.connect(self.on_disconnect_clicked)

        self.bridge.connected.connect(self.on_connected)
        self.bridge.message_received.connect(self.on_message_received)
        self.bridge.error_occurred.connect(self.on_error)
        self.bridge.disconnected.connect(self.on_disconnected)

    def _parse_port(self, text: str) -> int | None:
        try:
            port = int(text.strip())
            if 1 <= port <= 65535:
                return port
        except ValueError:
            pass
        QMessageBox.warning(self, "Invalid Port", "Port must be a number between 1 and 65535.")
        return None

    def on_host_clicked(self) -> None:
        port = self._parse_port(self.host_port_input.text())
        self.mode = "Host"
        if port is None:
            return
        username = self.username_input.text().strip() or "Host"

        try:
            self.server = ChatServer(host="0.0.0.0", port=port)
            threading.Thread(target=self.server.start, daemon=True).start()
            """self.setMaximumSize(9999, 9999)
                self.setMinimumSize(9999, 9999) # minumum size should be set and resoulution should be the resize
                self.resize(1600, 900)"""
        except OSError as exc:
            QMessageBox.critical(self, "Host Error", f"Could not start server: {exc}")
            return

        self.invite_code = encode_invite(get_local_ip(), port)
        self.bridge.connect_to_server("127.0.0.1", port, username)

    def on_join_clicked(self) -> None:
        raw_input = self.join_code_input.text().strip()
        self.mode = "Connected"
        if not raw_input:
            return
        try:
            host, port = decode_invite(raw_input)
        except (ValueError, OSError):
            QMessageBox.warning(
                self,
                "Invalid Invite",
                "Enter a valid invite code (PYN-XXXXX-XXXXX) or host:port.",
            )
            return

        username = self.username_input.text().strip() or "User"
        self.invite_code = raw_input.upper() if raw_input.upper().startswith("PYN-") else f"{host}:{port}"
        self.bridge.connect_to_server(host, port, username)

    def on_connected(self, target: str) -> None:
        self.chat_feed.clear()
        self.status_label.setText(f"{self.mode} — {self.invite_code}")
        self.chat_feed.append(f"[*] Connected to {target} as {self.bridge.username}")
        self.stack.setCurrentIndex(1)
        self.msg_input.setFocus()

    def on_send_clicked(self) -> None:
        
        text = self.msg_input.text().strip()
        if not text:
            return
        self.chat_feed.append(f"You: {text}")
        self.msg_input.clear()
        self.bridge.send_message(text)

    def on_message_received(self, message: str) -> None:
        self.chat_feed.append(message)

    def on_copy_invite(self) -> None:
        QApplication.clipboard().setText(self.invite_code)
        self.chat_feed.append(f"[*] Copied {self.invite_code} to clipboard.")

    def on_disconnect_clicked(self) -> None:
        self.send_message("Disconnected")
        self.bridge.disconnect()

    def on_disconnected(self) -> None:
        self.stack.setCurrentIndex(0)

    def on_error(self, error_msg: str) -> None:
        QMessageBox.critical(self, "Connection Error", error_msg)

    def closeEvent(self, event) -> None:
        self.bridge.disconnect()
        event.accept()

    def _apply_styles(self) -> None:
        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #121417;
                color: #E6EDF3;
                font-family: "Segoe UI", sans-serif;
                font-size: 14px;
            }
            QLabel#title { font-size: 26px; font-weight: bold; }
            QLabel#subtitle { color: #8B949E; margin-bottom: 8px; }
            QLabel#section { font-weight: bold; color: #58A6FF; }
            QLabel#status { font-weight: bold; color: #3FB950; }
            QLineEdit, QTextEdit {
                background-color: #1C2128;
                border: 1px solid #30363D;
                border-radius: 6px;
                padding: 8px;
                color: #E6EDF3;
            }
            QLineEdit:focus { border-color: #58A6FF; }
            QPushButton {
                background-color: #21262D;
                border: 1px solid #30363D;
                border-radius: 6px;
                padding: 8px 14px;
            }
            QPushButton:hover { background-color: #30363D; }
            QPushButton#primary {
                background-color: #238636;
                border-color: #2EA043;
                font-weight: bold;
            }
            QPushButton#primary:hover { background-color: #2EA043; }
            QPushButton#danger {
                background-color: #DA3633;
                border-color: #F85149;
            }
            QPushButton#danger:hover { background-color: #F85149; }
        """)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = PyNetworkWindow()
    window.show()
    sys.exit(app.exec())