import importlib.util
import sys
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("gret_compiler", Path(__file__).parents[1] / "compiler" / "gret.py")
gret = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = gret
SPEC.loader.exec_module(gret)


class GretCompilerTests(unittest.TestCase):
    def test_creator_approved_example(self):
        self.assertEqual(gret.parse('void { gret.use("hii") }'), [gret.Output("hii")])

    def test_escaped_string(self):
        source = 'void { gret.use("a\\nb") }'
        self.assertEqual(gret.parse(source), [gret.Output("a\nb")])

    def test_calculation_command(self):
        self.assertEqual(gret.parse("""void { gret.use("'22+3'") }"""), [gret.Calculate("22+3")])
        self.assertEqual(gret.calculate("22+3"), 25)

    def test_python_operator_precedence_and_all_operators(self):
        self.assertEqual(gret.calculate("2+3*4"), 14)
        self.assertEqual(gret.calculate("(20-5)/3"), 5.0)
        self.assertEqual(gret.calculate("22%5"), 2)
        self.assertEqual(gret.calculate("-(2+3)*4"), -20)

    def test_rejects_unsafe_or_unsupported_expression(self):
        for expression in ("__import__('os')", "2**8", "x+1"):
            with self.subTest(expression=expression), self.assertRaises(ValueError):
                gret.calculate(expression)

    def test_rejects_division_by_zero(self):
        with self.assertRaisesRegex(ValueError, "zero"):
            gret.calculate("5/0")

    def test_bytecode_round_trip(self):
        program = [gret.Output("hii"), gret.Calculate("22+3"), gret.Output("नमस्ते")]
        self.assertEqual(gret.decode(gret.encode(program)), program)

    def test_rejects_bad_header(self):
        with self.assertRaisesRegex(ValueError, "header"):
            gret.decode(b"NOTGRET")


if __name__ == "__main__":
    unittest.main()
