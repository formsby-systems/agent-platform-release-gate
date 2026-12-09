import unittest


class DemoTests(unittest.TestCase):
    def test_works(self):
        self.assertEqual(2 + 2, 4)

    def test_new_regression(self):
        self.fail("a real regression")

    def test_known_gap(self):
        """Stands in for a failure caused by the environment (say, a library missing on this machine)."""
        self.fail('expected: this environment lacks something')


if __name__ == '__main__':
    unittest.main()
