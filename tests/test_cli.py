"""CLI views must preserve computed results and safe noninteractive execution."""

from contextlib import redirect_stdout
from importlib.util import find_spec
import io
import json
from unittest import TestCase, skipUnless
from unittest.mock import patch

from yubi_challenge.cli import main
from yubi_challenge.presentation import choose_action


class InteractiveMenuTests(TestCase):
    def test_invalid_choice_retries_and_eof_exits(self):
        output = io.StringIO()
        with patch("builtins.input", side_effect=["bad", EOFError]), redirect_stdout(output):
            self.assertIsNone(choose_action())
        self.assertIn("Enter 1, 2, 3, or q.", output.getvalue())

    def test_menu_status_never_launches_a_market_run(self):
        output = io.StringIO()
        with patch("builtins.input", return_value="2"), redirect_stdout(output):
            self.assertEqual(main(["--interactive"]), 0)
        self.assertIn('"valuation_implemented": true', output.getvalue())


@skipUnless(find_spec("sklearn") and find_spec("pyarrow"), "Experiment dependencies not installed")
class DemoViewTests(TestCase):
    def test_json_and_terminal_views_describe_the_same_computed_prediction(self):
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(main(["--demo", "--json"]), 0)
        report = json.loads(output.getvalue())
        terminal = io.StringIO()
        with redirect_stdout(terminal):
            self.assertEqual(main(["--demo", "--pretty"]), 0)
        self.assertIn(f"{report['example']['peer_ridge']:.5f}", terminal.getvalue())
        self.assertIn("Synthetic fixture", terminal.getvalue())
        self.assertNotIn("\x1b[", terminal.getvalue())
