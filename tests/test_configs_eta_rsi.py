"""Registry entries for SenseNova-RoboRSI-27B and ETA0-preview-27B / -1204."""

import json

import pytest

from hillm.launcher import ServeOptions, build_command
from hillm.registry import get_entry

ETA0 = ["eta0-preview-27b", "eta0-preview-27b-1204"]


def _flag(cmd, name):
    return cmd[cmd.index(name) + 1]


def test_roborsi_entry_and_command():
    e = get_entry("sensenova-roborsi-27b")
    assert e.family == "sensenova-roborsi"
    assert e.recipe == "roborsi"
    assert e.output == "tool_call"
    assert e.weights.hf == "sensenova/SenseNova-RoboRSI-27B"
    cmd = build_command(e, ServeOptions())
    assert cmd[:3] == ["vllm", "serve", "sensenova/SenseNova-RoboRSI-27B"]
    assert _flag(cmd, "--tool-call-parser") == "qwen3_coder"
    assert "--enable-auto-tool-choice" in cmd
    assert _flag(cmd, "--reasoning-parser") == "qwen3"
    assert _flag(cmd, "--tensor-parallel-size") == "4"
    assert _flag(cmd, "--max-model-len") == "262144"
    assert "--chat-template" not in cmd  # checkpoint's own template
    assert "--default-chat-template-kwargs" not in cmd
    so = json.loads(_flag(cmd, "--structured-outputs-config"))
    assert so == {"backend": "xgrammar", "disable_any_whitespace": True}


@pytest.mark.parametrize("name", ETA0)
def test_eta0_no_server_side_tool_parser(name):
    # The ETA0 harness parses actions from message content itself; a server-side tool-call
    # parser would interfere, so neither checkpoint registers one.
    e = get_entry(name)
    cmd = build_command(e, ServeOptions())
    assert "--tool-call-parser" not in cmd
    assert "--enable-auto-tool-choice" not in cmd
    assert _flag(cmd, "--reasoning-parser") == "qwen3"
    assert json.loads(_flag(cmd, "--limit-mm-per-prompt")) == {"image": 96, "video": 0}
    assert json.loads(_flag(cmd, "--mm-processor-kwargs")) == {"max_pixels": 262144}
    assert "--no-enable-prefix-caching" in cmd
    assert _flag(cmd, "--chat-template-content-format") == "string"
    assert e.modality == "vision"
    assert e.family == "eta0"


def test_eta0_output_contracts():
    assert get_entry("eta0-preview-27b").output == "json_action"
    assert get_entry("eta0-preview-27b-1204").output == "xml_tool_call"
    # one hiAgent recipe drives both; it picks the action parser from `output`
    assert {get_entry(n).recipe for n in ETA0} == {"eta0"}
    assert get_entry("eta0-preview-27b").weights.hf == "OpenMOSS-Team/ETA0-preview-27B"
    assert get_entry("eta0-preview-27b-1204").weights.hf == "OpenMOSS-Team/ETA0-preview-27B-1204"


def test_eta0_cli_overrides_for_small_hosts():
    e = get_entry("eta0-preview-27b")
    cmd = build_command(
        e,
        ServeOptions(tensor_parallel_size=1, max_model_len=65536, model_path="/w/eta0"),
    )
    assert cmd[2] == "/w/eta0"
    assert "--tensor-parallel-size" not in cmd  # TP=1 is vLLM's default
    assert _flag(cmd, "--max-model-len") == "65536"
