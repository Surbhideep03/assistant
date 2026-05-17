import unittest

from app import generate_response


class TestGenerateResponse(unittest.TestCase):
    def test_empty_message(self):
        self.assertIn("Please type", generate_response("   "))

    def test_greeting(self):
        self.assertIn("Hello", generate_response("hello assistant"))

    def test_fallback_echo(self):
        reply = generate_response("What can you do?")
        self.assertIn("You said", reply)
        self.assertIn("simple assistant", reply)


if __name__ == "__main__":
    unittest.main()
