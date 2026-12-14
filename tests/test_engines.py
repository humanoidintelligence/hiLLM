"""Engine selection and per-engine command building (vLLM default, SGLang opt-in)."""

import json

import pytest

from hillm.cli import main
from hillm.engines import build_engine_command, build_sglang_command, exec_engine, resolve_engine
from hillm.launcher import ServeOptions, build_command, format_command
from hillm.registry import ModelEntry, load_registry

BASE = {
    "name": "toy-4b",
    "family": "toy",
    "weights": {"hf": "org/Toy-4B", "revision": "abc123"},
    "thinking": False,
    "vllm": {"tool_call_parser": "qwen3_xml", "enable_auto_tool_choice": True},
}
SGL = {
    "tool_call_parser": "qwen3_coder",
    "reasoning_parser": "qwen3",
    "context_length": 32768,
    "tp_size": 2,
    "mem_fraction_static": 0.8,
    "dtype": "bfloat16",
    "limit_mm_data_per_request": {"image": 4},
    "extra_args": ["--constrained-json-disable-any-whitespace"],
}


def entry(sglang=None):
    data = dict(BASE)
    if sglang is not None:
        data["sglang"] = sglang
    return ModelEntry.model_validate(data)


def flag(cmd, name):
    return cmd[cmd.index(name) + 1]


def test_existing_yaml_without_sglang_block_is_vllm_only():
    e = entry()
    assert e.sglang is None
    assert e.engines() == ["vllm"]


def test_default_engine_is_vllm_and_matches_build_command(monkeypatch):
    monkeypatch.delenv("HILLM_ENGINE", raising=False)
    assert resolve_engine(None) == "vllm"
    e = entry(SGL)
    opts = ServeOptions(port=9000)
    assert build_engine_command(e, opts, None) == build_command(e, opts)


def test_env_and_flag_select_engine(monkeypatch):
    monkeypatch.setenv("HILLM_ENGINE", "SGLang")
    assert resolve_engine(None) == "sglang"
    assert resolve_engine("vllm") == "vllm"  # explicit flag wins over the env var
    with pytest.raises(ValueError, match="unknown engine"):
        resolve_engine("tgi")


def test_sglang_command_maps_fields():
    e = entry(SGL)
    assert e.engines() == ["vllm", "sglang"]
    cmd = build_sglang_command(e, ServeOptions(port=9000))
    assert cmd[:4] == ["sglang", "serve", "--model-path", "org/Toy-4B"]
    assert flag(cmd, "--port") == "9000"
    assert flag(cmd, "--served-model-name") == "toy-4b"
    assert flag(cmd, "--tool-call-parser") == "qwen3_coder"
    assert flag(cmd, "--reasoning-parser") == "qwen3"
    assert flag(cmd, "--context-length") == "32768"
    assert flag(cmd, "--tp-size") == "2"
    assert flag(cmd, "--mem-fraction-static") == "0.8"
    assert flag(cmd, "--dtype") == "bfloat16"
    assert flag(cmd, "--revision") == "abc123"
    assert json.loads(flag(cmd, "--limit-mm-data-per-request")) == {"image": 4}
    assert json.loads(flag(cmd, "--default-chat-template-kwargs")) == {"enable_thinking": False}
    assert cmd[-1] == "--constrained-json-disable-any-whitespace"
    # vLLM-only flag names never leak into the SGLang command
    for vllm_only in ("--enable-auto-tool-choice", "--max-model-len", "--tensor-parallel-size",
                      "--gpu-memory-utilization", "--limit-mm-per-prompt"):
        assert vllm_only not in cmd


def test_sglang_cli_overrides_and_passthrough():
    e = entry(SGL)
    opts = ServeOptions(
        model_path="/w", tensor_parallel_size=4, max_model_len=8192,
        gpu_memory_utilization=0.7, extra_args=["--log-level", "debug"],
    )
    cmd = build_sglang_command(e, opts)
    assert flag(cmd, "--model-path") == "/w"
    assert "--revision" not in cmd  # local weights: no hub revision
    assert flag(cmd, "--tp-size") == "4"
    assert flag(cmd, "--context-length") == "8192"
    assert flag(cmd, "--mem-fraction-static") == "0.7"
    assert cmd[-2:] == ["--log-level", "debug"]


def test_sglang_missing_block_is_a_clear_error():
    with pytest.raises(ValueError, match="no sglang block"):
        build_engine_command(entry(), ServeOptions(), "sglang")


@pytest.mark.parametrize("engine", ["vllm", "sglang"])
def test_api_key_is_redacted_for_every_engine(engine):
    cmd = build_engine_command(entry(SGL), ServeOptions(api_key="s3cret"), engine)
    assert flag(cmd, "--api-key") == "s3cret"
    shown = format_command(cmd)
    assert "s3cret" not in shown and "--api-key '***'" in shown


def test_exec_engine_reports_missing_binary(monkeypatch):
    monkeypatch.setattr("hillm.engines.shutil.which", lambda _: None)
    with pytest.raises(FileNotFoundError, match=r"hillm\[serve-sglang\]"):
        exec_engine(["sglang", "serve"], "sglang")


def test_cli_engine_flag(tmp_path, capsys, monkeypatch):
    monkeypatch.delenv("HILLM_ENGINE", raising=False)
    import yaml

    (tmp_path / "toy.yaml").write_text(yaml.safe_dump({**BASE, "sglang": SGL}))
    (tmp_path / "plain.yaml").write_text(yaml.safe_dump({**BASE, "name": "plain-4b"}))
    d = ["--config-dir", str(tmp_path)]
    assert main(d + ["serve", "toy-4b", "--dry-run"]) == 0
    assert capsys.readouterr().err.startswith("vllm serve ")
    assert main(d + ["serve", "toy-4b", "--engine", "sglang", "--dry-run"]) == 0
    assert capsys.readouterr().err.startswith("sglang serve --model-path ")
    assert main(d + ["serve", "plain-4b", "--engine", "sglang", "--dry-run"]) == 2
    assert "no sglang block" in capsys.readouterr().err
    assert main(d + ["serve", "toy-4b", "--engine", "nope", "--dry-run"]) == 2
    assert main(d + ["list"]) == 0
    out = capsys.readouterr().out
    assert "ENGINES" in out and "vllm,sglang" in out


def test_shipped_sglang_blocks_follow_upstream():
    reg = load_registry()
    with_sglang = sorted(n for n, e in reg.items() if e.sglang is not None)
    assert with_sglang == ["pyrua-lean-coder-4b"]
    # PyRUA-Lean docs/models/coder.md:28-30 (SGLang serve command, verbatim)
    cmd = build_sglang_command(reg["pyrua-lean-coder-4b"], ServeOptions(port=30000))
    shown = " ".join(cmd)
    for part in ("--context-length 65536", "--tool-call-parser qwen3_coder",
                 "--reasoning-parser qwen3", "--constrained-json-disable-any-whitespace"):
        assert part in shown


def test_max_num_seqs_per_engine():
    vllm_entry = ModelEntry.model_validate({**BASE, "vllm": {**BASE["vllm"], "max_num_seqs": 16}})
    cmd = build_command(vllm_entry, ServeOptions())
    assert cmd[cmd.index("--max-num-seqs") + 1] == "16"
    cmd = build_command(vllm_entry, ServeOptions(max_num_seqs=8))
    assert cmd[cmd.index("--max-num-seqs") + 1] == "8"
    assert "--max-num-seqs" not in build_command(ModelEntry.model_validate(BASE), ServeOptions())

    sgl_entry = ModelEntry.model_validate({**BASE, "sglang": {**SGL, "max_running_requests": 16}})
    cmd = build_sglang_command(sgl_entry, ServeOptions())
    assert cmd[cmd.index("--max-running-requests") + 1] == "16"
    cmd = build_sglang_command(sgl_entry, ServeOptions(max_num_seqs=4))
    assert cmd[cmd.index("--max-running-requests") + 1] == "4"
    assert "--max-num-seqs" not in cmd
