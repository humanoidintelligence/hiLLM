"""Smoke tests for the hiLLM skeleton."""

import hillm
from hillm.cli import build_parser


def test_version_present():
    assert hillm.__version__ == "0.0.1"


def test_cli_parser_builds():
    parser = build_parser()
    assert parser.prog == "hillm"
