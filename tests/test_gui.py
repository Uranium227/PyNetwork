import os
import sys
from pathlib import Path
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "pynetwork"))

# Allows Qt tests to run cleanly without needing a visible display
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication

from pynetwork.gui import PyNetworkWindow

class TestPyNetworkGUI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Reuse existing QApplication if one is already running
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.window = PyNetworkWindow()

    def tearDown(self):
        self.window.close()

    def test_initial_page_is_launcher(self):
        self.assertEqual(self.window.stack.currentIndex(), 0)

    def test_parse_port_valid(self):
        self.assertEqual(self.window._parse_port("5555"), 5555)
        self.assertEqual(self.window._parse_port(" 8888 "), 8888)

    @patch("pynetwork.gui.QMessageBox.warning")
    def test_parse_port_invalid_shows_warning(self, mock_warning):
        self.assertIsNone(self.window._parse_port("99999"))
        self.assertIsNone(self.window._parse_port("abc"))
        self.assertEqual(mock_warning.call_count, 2)

    @patch("pynetwork.gui.QMessageBox.warning")
    def test_join_invalid_invite_shows_warning(self, mock_warning):
        self.window.join_code_input.setText("PYN-BADCODE")
        self.window.on_join_clicked()
        mock_warning.assert_called_once()
        self.assertEqual(self.window.stack.currentIndex(), 0)

    def test_connected_and_disconnected_switch_pages(self):
        self.window.invite_code = "PYN-TEST1-TEST2"
        self.window.on_connected("127.0.0.1:5555")
        self.assertEqual(self.window.stack.currentIndex(), 1)
        self.assertIn("PYN-TEST1-TEST2", self.window.status_label.text())

        self.window.on_message_received("[Arda] Ping")
        self.assertIn("[Arda] Ping", self.window.chat_feed.toPlainText())

        self.window.on_disconnected()
        self.assertEqual(self.window.stack.currentIndex(), 0)


if __name__ == "__main__":
    unittest.main()