import importlib.util
import unittest
import sys
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("gret_compiler", Path(__file__).parents[1] / "compiler" / "gret.py")
gret = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = gret
SPEC.loader.exec_module(gret)


class GretCompilerTests(unittest.TestCase):
    def test_creator_approved_example(self):
        self.assertEqual(gret.parse('void { gret.use("hii") }'), [gret.Output("hii")])

    def test_escaped_string(self):
        self.assertEqual(gret.parse(r'void { gret.use("a\nb") }'), [gret.Output("a\nb")])

    def test_rejects_unapproved_command(self):
        with self.assertRaisesRegex(ValueError, "unknown command"):
            gret.parse('void { print("hii") }')

    def test_bytecode_round_trip(self):
        program = [gret.Output("hii"), gret.Output("नमस्ते")]
        self.assertEqual(gret.decode(gret.encode(program)), program)

    def test_rejects_bad_header(self):
        with self.assertRaisesRegex(ValueError, "header"):
            gret.decode(b"NOTGRET")


if __name__ == "__main__":
    unittest.main()
