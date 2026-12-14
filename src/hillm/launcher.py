"""Launcher: turn a registry entry into a ``vllm serve`` OpenAI-compatible endpoint.

Thin by design. It builds the command line and ``exec``s vLLM; it does not supervise,
route, or restart. ``build_command`` is pure so it can be tested without vLLM installed.
"""

from __future__ import annotations

import json
import os
import shlex
import shutil
import sys
from dataclasses import dataclass, field
from typing import List, Optional

from hillm.registry import ModelEntry, resolve_template


@dataclass
class ServeOptions:
    host: str = "0.0.0.0"
    port: int = 8000
    model_path: Optional[str] = None  # local weights dir; default = weights.hf repo id
    served_model_name: Optional[str] = None  # default = entry.name
    tensor_parallel_size: Optional[int] = None  # override entry value
    max_model_len: Optional[int] = None
    gpu_memory_utilization: Optional[float] = None
    max_num_seqs: Optional[int] = None  # max concurrent sequences (SGLang: max running requests)
    api_key: Optional[str] = None  # forwarded as --api-key; read from env by the CLI
    extra_args: List[str] = field(default_factory=list)


def model_source(entry: ModelEntry, opts: ServeOptions) -> str:
    if opts.model_path:
        return opts.model_path
    if entry.weights.hf:
        return entry.weights.hf
    raise ValueError(
        f"{entry.name}: no Hugging Face repo in the registry; pass --model-path to local weights"
    )


def build_command(entry: ModelEntry, opts: ServeOptions, vllm_bin: str = "vllm") -> List[str]:
    v = entry.vllm
    cmd = [vllm_bin, "serve", model_source(entry, opts)]
    cmd += ["--host", opts.host, "--port", str(opts.port)]
    cmd += ["--served-model-name", opts.served_model_name or entry.name]

    if v.tool_call_parser:
        cmd += ["--tool-call-parser", v.tool_call_parser]
    if v.enable_auto_tool_choice:
        cmd.append("--enable-auto-tool-choice")
    if v.reasoning_parser:
        cmd += ["--reasoning-parser", v.reasoning_parser]
    if v.chat_template:
        cmd += ["--chat-template", resolve_template(v.chat_template)]

    kwargs = entry.default_chat_template_kwargs()
    if kwargs:
        cmd += ["--default-chat-template-kwargs", json.dumps(kwargs, sort_keys=True)]

    tp = opts.tensor_parallel_size or v.tensor_parallel_size
    if tp and tp > 1:
        cmd += ["--tensor-parallel-size", str(tp)]
    max_len = opts.max_model_len or v.max_model_len
    if max_len:
        cmd += ["--max-model-len", str(max_len)]
    gmu = opts.gpu_memory_utilization or v.gpu_memory_utilization
    if gmu:
        cmd += ["--gpu-memory-utilization", str(gmu)]
    seqs = opts.max_num_seqs or v.max_num_seqs
    if seqs:
        cmd += ["--max-num-seqs", str(seqs)]
    if v.dtype:
        cmd += ["--dtype", v.dtype]
    if v.trust_remote_code:
        cmd.append("--trust-remote-code")
    if v.limit_mm_per_prompt:
        cmd += ["--limit-mm-per-prompt", json.dumps(v.limit_mm_per_prompt, sort_keys=True)]
    if entry.weights.revision and not opts.model_path:
        cmd += ["--revision", entry.weights.revision]
    if opts.api_key:
        cmd += ["--api-key", opts.api_key]

    cmd += list(v.extra_args)
    cmd += list(opts.extra_args)
    return cmd


def format_command(cmd: List[str], redact_api_key: bool = True) -> str:
    shown = list(cmd)
    if redact_api_key and "--api-key" in shown:
        i = shown.index("--api-key")
        if i + 1 < len(shown):
            shown[i + 1] = "***"
    return " ".join(shlex.quote(c) for c in shown)


def exec_vllm(cmd: List[str]) -> None:
    """Replace the current process with vLLM. Raises if vLLM is not installed."""
    if shutil.which(cmd[0]) is None:
        raise FileNotFoundError(
            f"{cmd[0]!r} not found on PATH; install the serve extra: pip install 'hillm[serve]'"
        )
    sys.stdout.flush()
    os.execvp(cmd[0], cmd)
