"""
Tests for CLI argument parsing and target command resolution.
"""

from __future__ import annotations

import unittest
from unittest.mock import patch

from agy_input_wrap.cli import build_parser, main, resolve_command


class TestCliTargets(unittest.TestCase):
    def test_default_target_is_agy(self) -> None:
        parser = build_parser()
        args = parser.parse_args(["/usr/bin/agy", "--help"])
        self.assertEqual(args.target, "agy")
        self.assertEqual(resolve_command(args.target, args.command), ["/usr/bin/agy", "--help"])

    def test_agy_passthrough_strips_double_dash(self) -> None:
        parser = build_parser()
        args = parser.parse_args(["--", "/usr/bin/agy", "--version"])
        self.assertEqual(args.target, "agy")
        self.assertEqual(resolve_command(args.target, args.command), ["/usr/bin/agy", "--version"])

    def test_hermes_target_command_resolution(self) -> None:
        parser = build_parser()
        args = parser.parse_args(["--target", "hermes"])
        self.assertEqual(args.target, "hermes")
        self.assertEqual(
            resolve_command(args.target, args.command),
            ["/home/v/.local/bin/hermes", "chat"],
        )

    def test_hermes_target_with_trailing_args(self) -> None:
        parser = build_parser()
        args = parser.parse_args(["--target", "hermes", "--", "--resume", "last"])
        self.assertEqual(
            resolve_command(args.target, args.command),
            ["/home/v/.local/bin/hermes", "chat", "--resume", "last"],
        )

    def test_main_launches_hermes_via_pty_proxy(self) -> None:
        with patch("agy_input_wrap.cli.run_pty_proxy", return_value=0) as mock_proxy:
            rc = main(["--target", "hermes"])

        self.assertEqual(rc, 0)
        mock_proxy.assert_called_once()
        cmd, _manager = mock_proxy.call_args[0]
        self.assertEqual(cmd, ["/home/v/.local/bin/hermes", "chat"])

    def test_main_no_command_for_default_target_returns_2(self) -> None:
        rc = main([])
        self.assertEqual(rc, 2)


if __name__ == "__main__":
    unittest.main()
