import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("gret_compiler", Path(__file__).parents[1] / "compiler" / "gret.py")
gret = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = gret
SPEC.loader.exec_module(gret)


class GretCompilerTests(unittest.TestCase):
    def test_repl_help_is_a_builtin_command(self):
        compiler = Path(__file__).parents[1] / "compiler" / "gret.py"
        result = subprocess.run(
            [sys.executable, str(compiler)],
            input="help\\nexit\\n",
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Gret REPL commands:", result.stdout)
        self.assertIn('void { gret.use("Hello") }', result.stdout)
        self.assertNotIn("program must start with 'void'", result.stderr)

    def test_creator_approved_example(self):
        self.assertEqual(gret.parse('void { gret.use("hii") }'), [gret.Output("hii")])

    def test_tilde_comment_lines_and_trailing_comments(self):
        source = """~~~ full line comment
void {
    gret.use("hello") ~~~ trailing comment
    gret.use("'22/7'")
}
"""
        self.assertEqual(gret.parse(source), [gret.Output("hello"), gret.Calculate("22/7")])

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


    def test_creator_defined_input_syntax_is_parsed(self):
        source = """void {
    gret.input(take("take your first num"()))
    gret.input(take("your second num"()))
    gret.input(take("choose what do you want to do"()))
}"""
        self.assertEqual(gret.parse(source), [
            gret.Input("take your first num"),
            gret.Input("your second num"),
            gret.Input("choose what do you want to do"),
        ])

    def test_input_bytecode_round_trip(self):
        program = [gret.Input("Enter a value")]
        self.assertEqual(gret.decode(gret.encode(program)), program)

    def test_input_execution_reads_values_in_order(self):
        import io
        from contextlib import redirect_stdout
        from unittest.mock import patch
        program = [gret.Input("First: "), gret.Input("Second: "), gret.Output("done")]
        output = io.StringIO()
        with patch("sys.stdin", io.StringIO("12" + chr(10) + "8" + chr(10))), redirect_stdout(output):
            values = gret.execute(program)
        self.assertEqual(values, ["12", "8"])
        self.assertEqual(output.getvalue(), "First: Second: done" + chr(10))

    def test_button_click_syntax_is_parsed(self):
        self.assertEqual(gret.parse("void { button(input(click)) }"), [gret.ButtonClick()])

    def test_button_launches_android_native_runtime(self):
        from unittest.mock import patch
        program = [gret.Output("Ready"), gret.ButtonClick()]
        with patch.object(gret.shutil, "which", return_value="/system/bin/am"), \
             patch.object(gret.subprocess, "run") as run:
            run.return_value.returncode = 0
            gret.launch_android_native(program, "demo")
        args = run.call_args.args[0]
        self.assertEqual(args[:4], ["/system/bin/am", "start", "-n", "com.gret.runtime/.MainActivity"])
        self.assertIn("gret_program", args)
        self.assertIn('"type":"button"', args[args.index("gret_program") + 1])

    def test_button_native_runtime_requires_android(self):
        from unittest.mock import patch
        with patch.object(gret.shutil, "which", return_value=None):
            with self.assertRaisesRegex(ValueError, "Activity Manager"):
                gret.launch_android_native([gret.ButtonClick()], "demo")

    def test_button_bytecode_round_trip(self):
        program = [gret.ButtonClick()]
        self.assertEqual(gret.decode(gret.encode(program)), program)

    def test_rejects_bad_header(self):
        with self.assertRaisesRegex(ValueError, "header"):
            gret.decode(b"NOTGRET")


if __name__ == "__main__":
    unittest.main()
