"""Registry entries for Fast-RUA (all released checkpoints) and PyRUA-Lean Coder 4B."""

import json

import pytest

from hillm.launcher import ServeOptions, build_command
from hillm.registry import load_registry

FAST_RUA = [
    "fast-rua-27b-rl",
    "fast-rua-27b-real",
    "fast-rua-27b-sft",
    "fast-rua-qwen4-35b-a3b-sft",
    "fast-rua-9b-sft",
    "fast-rua-4b-sft",
]


@pytest.fixture(scope="module")
def registry():
    return load_registry()


def _flag(cmd, name):
    return cmd[cmd.index(name) + 1]


@pytest.mark.parametrize("name", FAST_RUA)
def test_fast_rua_entry(registry, name):
    e = registry[name]
    assert e.family == "fast-rua"
    assert e.recipe == "fast_rua"
    assert e.modality == "vision"
    assert e.weights.status == "released" and e.weights.hf and e.weights.modelscope
    cmd = build_command(e, ServeOptions())
    assert cmd[:3] == ["vllm", "serve", e.weights.hf]
    assert _flag(cmd, "--tool-call-parser") == "qwen3_xml"
    assert _flag(cmd, "--reasoning-parser") == "qwen3"
    assert "--enable-auto-tool-choice" in cmd
    assert json.loads(_flag(cmd, "--default-chat-template-kwargs")) == {"enable_thinking": False}
    assert _flag(cmd, "--max-model-len") == "65536"
    assert json.loads(_flag(cmd, "--limit-mm-per-prompt")) == {"image": 100}


@pytest.mark.parametrize("name", ["fast-rua-27b-rl", "fast-rua-qwen4-35b-a3b-sft"])
def test_fast_rua_large_uses_tp2(registry, name):
    cmd = build_command(registry[name], ServeOptions())
    assert _flag(cmd, "--tensor-parallel-size") == "2"


def test_pyrua_lean_coder_4b(registry):
    e = registry["pyrua-lean-coder-4b"]
    assert e.recipe == "pyrua_lean"
    assert e.weights.hf == "DAGroup-PKU/PyRUA-Lean-Coder-v0.1-4B"
    cmd = build_command(e, ServeOptions())
    assert _flag(cmd, "--tool-call-parser") == "qwen3_coder"
    assert _flag(cmd, "--reasoning-parser") == "qwen3"
    assert "--enable-auto-tool-choice" in cmd
    assert "--tensor-parallel-size" not in cmd  # TP=1
    assert "--default-chat-template-kwargs" not in cmd  # thinking left to template default
