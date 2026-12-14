"""Registry + launcher core, independent of the shipped model configs."""

import json

import pytest

from hillm.cli import main
from hillm.launcher import ServeOptions, build_command, format_command
from hillm.registry import ModelEntry, load_registry

ENTRY = {
    "name": "toy-4b",
    "family": "toy",
    "weights": {"hf": "org/Toy-4B"},
    "thinking": False,
    "vllm": {
        "tool_call_parser": "qwen3_xml",
        "enable_auto_tool_choice": True,
        "max_model_len": 32768,
        "tensor_parallel_size": 2,
        "limit_mm_per_prompt": {"image": 4},
        "extra_args": ["--enforce-eager"],
    },
}


def test_build_command_maps_fields():
    e = ModelEntry.model_validate(ENTRY)
    cmd = build_command(e, ServeOptions(port=9000))
    assert cmd[:3] == ["vllm", "serve", "org/Toy-4B"]
    s = " ".join(cmd)
    assert "--port 9000" in s
    assert "--served-model-name toy-4b" in s
    assert "--tool-call-parser qwen3_xml" in s
    assert "--enable-auto-tool-choice" in cmd
    assert "--tensor-parallel-size 2" in s
    assert "--max-model-len 32768" in s
    i = cmd.index("--default-chat-template-kwargs")
    assert json.loads(cmd[i + 1]) == {"enable_thinking": False}
    i = cmd.index("--limit-mm-per-prompt")
    assert json.loads(cmd[i + 1]) == {"image": 4}
    assert cmd[-1] == "--enforce-eager"


def test_overrides_and_redaction():
    e = ModelEntry.model_validate(ENTRY)
    cmd = build_command(
        e, ServeOptions(model_path="/w/toy", tensor_parallel_size=1, api_key="sekret")
    )
    assert cmd[2] == "/w/toy"
    assert "--tensor-parallel-size" not in cmd
    assert "sekret" not in format_command(cmd)


def test_missing_weights_requires_model_path():
    e = ModelEntry.model_validate({**ENTRY, "weights": {"hf": None, "status": "unreleased"}})
    with pytest.raises(ValueError):
        build_command(e, ServeOptions())
    assert build_command(e, ServeOptions(model_path="/w"))[2] == "/w"


def test_unknown_field_rejected():
    with pytest.raises(Exception):
        ModelEntry.model_validate({**ENTRY, "tool_parser": "x"})


def test_extra_config_dir_and_cli(tmp_path, capsys):
    import yaml

    (tmp_path / "toy.yaml").write_text(yaml.safe_dump(ENTRY))
    assert "toy-4b" in load_registry([tmp_path])
    assert main(["--config-dir", str(tmp_path), "list"]) == 0
    assert "toy-4b" in capsys.readouterr().out
    assert main(["--config-dir", str(tmp_path), "serve", "toy-4b", "--dry-run"]) == 0
    assert "--tool-call-parser qwen3_xml" in capsys.readouterr().err
    assert main(["serve", "no-such-model", "--dry-run"]) == 2


def test_builtin_configs_all_valid():
    reg = load_registry()
    for entry in reg.values():
        if entry.weights.hf or entry.weights.status == "released":
            build_command(entry, ServeOptions(model_path="/w"))
