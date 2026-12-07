import unittest


from pynetwork.encrypter import Encrypter, decode_invite, encode_invite

class TestEncrypter(unittest.TestCase):
    def test_round_trip(self):
        cipher = Encrypter(key=42)
        original = b"Hello, PyNetwork!"
        encrypted = cipher.encrypt(original)

        self.assertNotEqual(encrypted, original)
        self.assertEqual(cipher.decrypt(encrypted), original)

    def test_empty_bytes(self):
        cipher = Encrypter(key=42)
        self.assertEqual(cipher.encrypt(b""), b"")
        self.assertEqual(cipher.decrypt(b""), b"")

    def test_all_byte_values_wrap_around(self):
        # Verifies 0..255 wrap cleanly with % 256
        cipher = Encrypter(key=200)
        all_bytes = bytes(range(256))
        encrypted = cipher.encrypt(all_bytes)

        self.assertEqual(cipher.decrypt(encrypted), all_bytes)

    def test_wrong_key_fails(self):
        sender = Encrypter(key=42)
        wrong_receiver = Encrypter(key=99)
        original = b"Secret message"

        encrypted = sender.encrypt(original)
        self.assertNotEqual(wrong_receiver.decrypt(encrypted), original)

    def test_invite_roundtrip(self):
        code = encode_invite("192.168.1.15", 5555)
        self.assertTrue(code.startswith("PYN-"))
        ip, port = decode_invite(code)
        self.assertEqual((ip, port), ("192.168.1.15", 5555))

    def test_invite_raw_fallback(self):
        self.assertEqual(decode_invite("127.0.0.1:5555"), ("127.0.0.1", 5555))

if __name__ == "__main__":
    unittest.main()