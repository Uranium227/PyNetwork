import os
import sys
import threading
import time

from PySide6.QtCore import QObject, Signal
from PySide6.QtGui import QFontDatabase
from PySide6.QtWidgets import (
    QApplication, QFileDialog, QFormLayout, QHBoxLayout, QLabel, QLineEdit,
    QMainWindow, QMessageBox, QPlainTextEdit, QProgressBar, QPushButton,
    QSpinBox, QTabWidget, QVBoxLayout, QWidget,
)

import client
import server
from netcode import TransferCancelled, fmt_size, local_ip

DEFAULT_PORT=9999
BAR_STEPS = 1000                # progress bars use 0..1000 so >2 GB files don't overflow


class Bridge(QObject):
    """Worker threads call dispatch(); Qt delivers each signal on the GUI thread."""
    log = Signal(str)
    error = Signal(str, str)
    send_progress = Signal(str, object, object, float)
    send_finished = Signal(bool, str)
    recv_state = Signal(bool)
    recv_started = Signal(str)
    recv_progress = Signal(str, object, object, float)
    recv_done = Signal(bool, str)

    def dispatch(self, event):
        getattr(self, event[0]).emit(*event[1:])


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("File Transfer")
        self.resize(660, 640)
        self.setAcceptDrops(True)

        self.bridge = Bridge()
        self.receiver = None
        self.listening = False
        self.sending = False
        self.send_cancel = threading.Event()

        self._build()
        self._connect_signals()

    def _build(self):
        central = QWidget()
        root = QVBoxLayout(central)
        self.tabs = QTabWidget()
        self.tabs.addTab(self._build_send_tab(), "Send")
        self.tabs.addTab(self._build_receive_tab(), "Receive")
        root.addWidget(self.tabs)

        root.addWidget(QLabel("Log"))
        self.log_view = QPlainTextEdit()
        self.log_view.setReadOnly(True)
        self.log_view.setMaximumBlockCount(2000)
        self.log_view.setFont(QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont))
        root.addWidget(self.log_view, 1)
        self.setCentralWidget(central)

    @staticmethod
    def _make_bar():
        bar = QProgressBar()
        bar.setRange(0, BAR_STEPS)
        bar.setValue(0)
        return bar

    def _build_send_tab(self):
        tab = QWidget()
        form = QFormLayout()

        self.send_host = QLineEdit("127.0.0.1")
        self.send_port = QSpinBox()
        self.send_port.setRange(1, 65535)
        self.send_port.setValue(DEFAULT_PORT)
        self.send_port.setMaximumWidth(110)

        self.send_path = QLineEdit()
        self.send_path.setPlaceholderText("Drop a file or folder anywhere in this window, or use the buttons")
        self.send_path.setAcceptDrops(False)          # let the window handle drops
        file_btn = QPushButton("File...")
        folder_btn = QPushButton("Folder...")
        file_btn.clicked.connect(self._pick_file)
        folder_btn.clicked.connect(self._pick_folder)
        path_row = QHBoxLayout()
        path_row.addWidget(self.send_path, 1)
        path_row.addWidget(file_btn) #Need to merge these button into one button
        path_row.addWidget(folder_btn)

        form.addRow("Receiver address", self.send_host)
        form.addRow("Port", self.send_port)
        form.addRow("File or folder", path_row)

        self.send_bar = self._make_bar()
        self.send_status = QLabel("Idle")
        self.send_btn = QPushButton("Send")
        self.send_btn.setDefault(True)
        self.send_cancel_btn = QPushButton("Cancel")
        self.send_cancel_btn.setEnabled(False)
        self.send_btn.clicked.connect(self._start_send)
        self.send_cancel_btn.clicked.connect(self.send_cancel.set)
        buttons = QHBoxLayout()
        buttons.addStretch(1)
        buttons.addWidget(self.send_btn)
        buttons.addWidget(self.send_cancel_btn)

        layout = QVBoxLayout(tab)
        layout.addLayout(form)
        layout.addSpacing(8)
        layout.addWidget(self.send_bar)
        layout.addWidget(self.send_status)
        layout.addLayout(buttons)
        return tab

    def _build_receive_tab(self):
        tab = QWidget()
        form = QFormLayout()

        self.recv_ip = QLineEdit(local_ip())
        self.recv_ip.setReadOnly(True)
        self.recv_host = QLineEdit("0.0.0.0")
        self.recv_port = QSpinBox()
        self.recv_port.setRange(1, 65535)
        self.recv_port.setValue(DEFAULT_PORT)
        self.recv_port.setMaximumWidth(110)
        self.recv_dir = QLineEdit(os.path.join(os.path.expanduser("~"), "Downloads"))
        self.recv_browse = QPushButton("Browse...")
        self.recv_browse.clicked.connect(self._pick_save_dir)
        dir_row = QHBoxLayout()
        dir_row.addWidget(self.recv_dir, 1)
        dir_row.addWidget(self.recv_browse)
        self._recv_inputs = [self.recv_host, self.recv_port, self.recv_dir, self.recv_browse]

        form.addRow("Your IP address", self.recv_ip)
        form.addRow("Listen on", self.recv_host)
        form.addRow("Port", self.recv_port)
        form.addRow("Save to", dir_row)

        warning = QLabel("Anyone who can reach this port can send you files. Only listen "
                         "while you expect a transfer, and stop afterwards.")
        warning.setWordWrap(True)

        self.recv_bar = self._make_bar()
        self.recv_status = QLabel("Not listening")
        self.recv_btn = QPushButton("Start listening")
        self.recv_cancel_btn = QPushButton("Cancel current transfer")
        self.recv_cancel_btn.setEnabled(False)
        self.recv_btn.clicked.connect(self._toggle_receiver)
        self.recv_cancel_btn.clicked.connect(self._cancel_receive)
        buttons = QHBoxLayout()
        buttons.addStretch(1)
        buttons.addWidget(self.recv_btn)
        buttons.addWidget(self.recv_cancel_btn)

        layout = QVBoxLayout(tab)
        layout.addLayout(form)
        layout.addWidget(warning)
        layout.addSpacing(8)
        layout.addWidget(self.recv_bar)
        layout.addWidget(self.recv_status)
        layout.addLayout(buttons)
        return tab

    def _connect_signals(self):
        b = self.bridge
        b.log.connect(self._log)
        b.error.connect(self._show_error)
        b.send_progress.connect(self._on_send_progress)
        b.send_finished.connect(self._on_send_finished)
        b.recv_state.connect(self._on_recv_state)
        b.recv_started.connect(self._on_recv_started)
        b.recv_progress.connect(self._on_recv_progress)
        b.recv_done.connect(self._on_recv_done)

    # ---------- pickers and drag & drop ----------
    def _pick_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "Choose a file to send")
        if path:
            self.send_path.setText(path)

    def _pick_folder(self):
        path = QFileDialog.getExistingDirectory(self, "Choose a folder to send")
        if path:
            self.send_path.setText(path)

    def _pick_save_dir(self):
        path = QFileDialog.getExistingDirectory(self, "Choose where to save received files",
                                                self.recv_dir.text())
        if path:
            self.recv_dir.setText(path)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event):
        paths = [u.toLocalFile() for u in event.mimeData().urls() if u.isLocalFile()]
        self._use_dropped(paths)
        event.acceptProposedAction()

    def _use_dropped(self, paths):
        if not paths:
            return
        self.send_path.setText(os.path.normpath(paths[0]))
        self.tabs.setCurrentIndex(0)
        if len(paths) > 1:
            self._log("Several items dropped - only the first is used. "
                      "Put them in one folder to send them together.")

    def _start_send(self):
        if self.sending:
            return
        host = self.send_host.text().strip()
        path = self.send_path.text().strip().strip('"')
        if not host:
            QMessageBox.warning(self, "Missing address", "Enter the receiver's IP address or hostname.")
            return
        if not path or not os.path.exists(path):
            QMessageBox.warning(self, "Nothing to send", "Choose an existing file or folder first.")
            return
        port = self.send_port.value()

        self.sending = True
        self.send_cancel.clear()
        self.send_btn.setEnabled(False)
        self.send_cancel_btn.setEnabled(True)
        self.send_bar.setValue(0)
        self.send_status.setText("Connecting...")
        self._log(f"Sending {path} to {host}:{port}")
        threading.Thread(target=self._send_worker, args=(host, port, path), daemon=True).start()

    def _send_worker(self, host, port, path):
        try:
            msg = client.send_path(host, port, path, self.bridge.send_progress.emit,
                                   self.send_cancel.is_set)
            self.bridge.send_finished.emit(True, msg)
        except TransferCancelled:
            self.bridge.send_finished.emit(False, "Cancelled")
        except Exception as e:
            self.bridge.send_finished.emit(False, f"{type(e).__name__}: {e}")

    def _toggle_receiver(self):
        if self.listening:
            self.recv_btn.setEnabled(False)           # re-enabled by recv_state
            self.receiver.stop()
            return
        save_dir = self.recv_dir.text().strip()
        if not save_dir:
            QMessageBox.warning(self, "Missing folder", "Choose a folder to save received files in.")
            return
        host = self.recv_host.text().strip() or "0.0.0.0"
        self.recv_btn.setEnabled(False)               # re-enabled by recv_state
        self.receiver = server.Receiver(host, self.recv_port.value(), save_dir,
                                        self.bridge.dispatch)
        self.receiver.start()

    def _cancel_receive(self):
        if self.receiver:
            self.receiver.cancel_event.set()

    @staticmethod
    def _show_progress(bar, label, phase, done, total, speed):
        bar.setValue(int(done * BAR_STEPS / total) if total else BAR_STEPS)
        label.setText(f"{phase}: {fmt_size(done)} / {fmt_size(total)}  ({fmt_size(speed)}/s)")

    def _on_send_progress(self, phase, done, total, speed):
        self._show_progress(self.send_bar, self.send_status, phase, done, total, speed)

    def _on_send_finished(self, ok, msg):
        self.sending = False
        self.send_btn.setEnabled(True)
        self.send_cancel_btn.setEnabled(False)
        self.send_status.setText(msg)
        self.send_bar.setValue(BAR_STEPS if ok else 0)
        self._log(("Done: " if ok else "Send failed: ") + msg)

    def _on_recv_state(self, running):
        self.listening = running
        self.recv_btn.setEnabled(True)
        self.recv_btn.setText("Stop listening" if running else "Start listening")
        for w in self._recv_inputs:
            w.setEnabled(not running)
        self.recv_cancel_btn.setEnabled(False)
        self.recv_bar.setValue(0)
        self.recv_status.setText("Waiting for an incoming transfer..." if running else "Not listening")

    def _on_recv_started(self, name):
        self.recv_cancel_btn.setEnabled(True)
        self.recv_bar.setValue(0)
        self.recv_status.setText(f"Incoming: {name}")

    def _on_recv_progress(self, phase, done, total, speed):
        self._show_progress(self.recv_bar, self.recv_status, phase, done, total, speed)

    def _on_recv_done(self, ok, msg):
        self.recv_cancel_btn.setEnabled(False)
        self.recv_status.setText(msg)
        self.recv_bar.setValue(BAR_STEPS if ok else 0)

    def _show_error(self, title, text):
        QMessageBox.critical(self, title, text)

    def _log(self, msg):
        self.log_view.appendPlainText(f"[{time.strftime('%H:%M:%S')}] {msg}")

    def closeEvent(self, event):
        self.send_cancel.set()
        if self.receiver:
            self.receiver.stop()
            self.receiver.join(1.5)
        event.accept()


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()