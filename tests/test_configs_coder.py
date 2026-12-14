"""Registry entries for RoboCoder-27B, HexaModel-27B and CaP-RL."""

import json

import pytest

from hillm.launcher import ServeOptions, build_command
from hillm.registry import get_entry


def _kwargs(cmd):
    i = cmd.index("--default-chat-template-kwargs")
    return json.loads(cmd[i + 1])


def test_robocoder_27b():
    e = get_entry("robocoder-27b")
    assert e.recipe == "roboharness" and e.weights.status == "released"
    cmd = build_command(e, ServeOptions())
    s = " ".join(cmd)
    assert cmd[:3] == ["vllm", "serve", "BinceQu/robocoder-27b"]
    assert "--tool-call-parser qwen3_xml" in s
    assert "--enable-auto-tool-choice" in cmd
    assert "--reasoning-parser qwen3" in s
    assert "--max-model-len 262144" in s
    assert "--tensor-parallel-size 2" in s
    assert _kwargs(cmd) == {"enable_thinking": True}


def test_hexamodel_27b_unreleased():
    e = get_entry("hexamodel-27b")
    assert e.recipe == "hexashell" and e.weights.status == "unreleased"
    with pytest.raises(ValueError):
        build_command(e, ServeOptions())
    cmd = build_command(e, ServeOptions(model_path="/w/hexamodel"))
    s = " ".join(cmd)
    assert cmd[2] == "/w/hexamodel"
    assert "--tool-call-parser qwen3_xml" in s
    assert "--reasoning-parser qwen3" in s
    assert json.loads(cmd[cmd.index("--limit-mm-per-prompt") + 1]) == {"image": 90}
    assert _kwargs(cmd) == {"enable_thinking": True}


def test_cap_rl_code_output_no_tool_parser():
    e = get_entry("cap-rl")
    assert e.recipe == "cap_x" and e.output == "code" and e.modality == "text"
    assert e.weights.status == "unreleased"
    cmd = build_command(e, ServeOptions(model_path="/w/cap-rl", served_model_name="cap-rl-lift"))
    assert "--tool-call-parser" not in cmd
    assert "--enable-auto-tool-choice" not in cmd
    assert "--default-chat-template-kwargs" not in cmd
    assert "--served-model-name cap-rl-lift" in " ".join(cmd)
    assert "--dtype bfloat16" in " ".join(cmd)


def test_captain_4b():
    e = get_entry("captain-4b")
    assert e.family == "captain" and e.recipe is None
    assert e.weights.hf == "YijiaFan/CaPtain-4B" and e.weights.status == "released"
    assert e.output == "tool_call" and e.modality == "vision"
    cmd = build_command(e, ServeOptions())
    s = " ".join(cmd)
    assert cmd[:3] == ["vllm", "serve", "YijiaFan/CaPtain-4B"]
    assert "--tool-call-parser qwen3_xml" in s
    assert "--enable-auto-tool-choice" in cmd
    assert "--reasoning-parser qwen3" in s
    assert "--enable-prefix-caching" in cmd
    assert _kwargs(cmd) == {"enable_thinking": True}
    # RL-only flags must not leak into serving
    assert "--weight-transfer-config" not in cmd and "--worker-extension-cls" not in cmd
