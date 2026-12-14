"""Serving engines: one small command builder per engine behind a common interface.

``hillm serve NAME`` uses vLLM unless ``--engine`` (or ``HILLM_ENGINE``) picks another. Each
builder reads only its own registry block (``entry.vllm``, ``entry.sglang``); flags are never
translated between engines, because parser names and memory semantics differ. All engines
serve the same OpenAI-compatible ``/v1/chat/completions`` endpoint, so clients do not change.
"""

from __future__ import annotations

import json
import os
import shutil
import sys
from dataclasses import dataclass
from typing import Callable, Dict, List

from hillm.launcher import ServeOptions, build_command, model_source
from hillm.registry import ENGINES, ModelEntry, resolve_template

DEFAULT_ENGINE = "vllm"


def build_sglang_command(
    entry: ModelEntry, opts: ServeOptions, sglang_bin: str = "sglang"
) -> List[str]:
    """``sglang serve`` flags (names checked against sglang 1.0.0 server args)."""
    s = entry.sglang
    if s is None:
        raise ValueError(
            f"{entry.name}: no sglang block in the registry entry; it is served on vLLM only "
            "(add a verified sglang: block, or use --engine vllm)"
        )
    cmd = [sglang_bin, "serve", "--model-path", model_source(entry, opts)]
    cmd += ["--host", opts.host, "--port", str(opts.port)]
    cmd += ["--served-model-name", opts.served_model_name or entry.name]

    if s.tool_call_parser:
        cmd += ["--tool-call-parser", s.tool_call_parser]
    if s.reasoning_parser:
        cmd += ["--reasoning-parser", s.reasoning_parser]
    if s.chat_template:
        cmd += ["--chat-template", resolve_template(s.chat_template)]

    kwargs = entry.default_chat_template_kwargs()
    if kwargs:
        cmd += ["--default-chat-template-kwargs", json.dumps(kwargs, sort_keys=True)]

    tp = opts.tensor_parallel_size or s.tp_size
    if tp and tp > 1:
        cmd += ["--tp-size", str(tp)]
    ctx = opts.max_model_len or s.context_length
    if ctx:
        cmd += ["--context-length", str(ctx)]
    # --gpu-memory-utilization (vLLM: whole-GPU budget) and --mem-fraction-static (SGLang:
    # weights + KV cache) are close but not the same knob; the CLI override maps to the latter.
    mem = opts.gpu_memory_utilization or s.mem_fraction_static
    if mem:
        cmd += ["--mem-fraction-static", str(mem)]
    reqs = opts.max_num_seqs or s.max_running_requests
    if reqs:
        cmd += ["--max-running-requests", str(reqs)]
    if s.dtype:
        cmd += ["--dtype", s.dtype]
    if s.trust_remote_code:
        cmd.append("--trust-remote-code")
    if s.limit_mm_data_per_request:
        cmd += [
            "--limit-mm-data-per-request",
            json.dumps(s.limit_mm_data_per_request, sort_keys=True),
        ]
    if entry.weights.revision and not opts.model_path:
        cmd += ["--revision", entry.weights.revision]
    if opts.api_key:
        cmd += ["--api-key", opts.api_key]

    cmd += list(s.extra_args)
    cmd += list(opts.extra_args)
    return cmd


@dataclass(frozen=True)
class Engine:
    name: str
    build: Callable[[ModelEntry, ServeOptions], List[str]]
    install_hint: str


ENGINE_TABLE: Dict[str, Engine] = {
    "vllm": Engine("vllm", build_command, "pip install 'hillm[serve]'"),
    "sglang": Engine("sglang", build_sglang_command, "pip install 'hillm[serve-sglang]'"),
}
assert tuple(ENGINE_TABLE) == ENGINES


def resolve_engine(name: str | None) -> str:
    """CLI flag, then ``HILLM_ENGINE``, then vLLM."""
    engine = (name or os.environ.get("HILLM_ENGINE") or DEFAULT_ENGINE).strip().lower()
    if engine not in ENGINE_TABLE:
        raise ValueError(f"unknown engine {engine!r}; known: {', '.join(ENGINE_TABLE)}")
    return engine


def build_engine_command(entry: ModelEntry, opts: ServeOptions, engine: str) -> List[str]:
    return ENGINE_TABLE[resolve_engine(engine)].build(entry, opts)


def exec_engine(cmd: List[str], engine: str) -> None:
    """Replace the current process with the engine. Raises if it is not installed."""
    if shutil.which(cmd[0]) is None:
        hint = ENGINE_TABLE[resolve_engine(engine)].install_hint
        raise FileNotFoundError(f"{cmd[0]!r} not found on PATH; install it: {hint}")
    sys.stdout.flush()
    os.execvp(cmd[0], cmd)
