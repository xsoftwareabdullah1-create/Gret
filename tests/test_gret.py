import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from gret import GretError, Parser, lex

class GretTests(unittest.TestCase):
    def parse(self, source):
        return Parser(lex(source)).parse()
    def test_example(self):
        self.assertEqual(self.parse('void { gret.use("hii") }'), [('use', 'hii', 1)])
    def test_multiple_outputs(self):
        self.assertEqual(len(self.parse('void { gret.use("a") gret.use("b") }')), 2)
    def test_unknown_command_rejected(self):
        with self.assertRaises(GretError):
            self.parse('void { print("hii") }')
    def test_missing_brace_rejected(self):
        with self.assertRaises(GretError):
            self.parse('void { gret.use("hii")')

if __name__ == "__main__":
    unittest.main()
