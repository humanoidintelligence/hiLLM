"""Model registry: one YAML serving config per checkpoint.

Each file in ``hillm/configs/*.yaml`` describes one checkpoint: where the weights live,
which hiAgent recipe it was trained for, and the vLLM flags needed to expose it as an
OpenAI-compatible chat/tool-call endpoint. The registry is plain data; the launcher
(:mod:`hillm.launcher`) turns an entry into a ``vllm serve`` (default) or ``sglang serve``
command line. Engine flags live in per-engine blocks (``vllm:``, ``sglang:``).
"""

from __future__ import annotations

from importlib import resources
from pathlib import Path
from typing import Any, Dict, List, Literal, Optional

import yaml
from pydantic import BaseModel, ConfigDict, Field, field_validator

CONFIG_PACKAGE = "hillm.configs"
TEMPLATE_PACKAGE = "hillm.templates"


class Weights(BaseModel):
    """Where the checkpoint can be fetched from."""

    model_config = ConfigDict(extra="forbid")

    hf: Optional[str] = None  # Hugging Face repo id, e.g. "org/Model-4B"
    modelscope: Optional[str] = None  # ModelScope repo id
    revision: Optional[str] = None
    # released: weights are public; unreleased: upstream has not published them yet
    # (the config is written ahead so the model can be served as soon as they land).
    status: Literal["released", "unreleased"] = "released"
    size_gb: Optional[float] = None  # approximate download size, informational


class VLLMConfig(BaseModel):
    """vLLM ``serve`` flags for this checkpoint. Only what differs per model lives here."""

    model_config = ConfigDict(extra="forbid")

    tool_call_parser: Optional[str] = None  # --tool-call-parser, e.g. "qwen3_xml", "hermes"
    enable_auto_tool_choice: bool = False  # --enable-auto-tool-choice
    reasoning_parser: Optional[str] = None  # --reasoning-parser, e.g. "qwen3"
    # Chat template: None = the checkpoint's own; "name.jinja" = a template shipped in
    # hillm/templates/; any other path is used as-is.
    chat_template: Optional[str] = None
    max_model_len: Optional[int] = None
    tensor_parallel_size: int = 1
    gpu_memory_utilization: Optional[float] = None
    # --max-num-seqs. vLLM's default (256) can exceed the Mamba cache blocks a hybrid model
    # (Qwen3.5) gets on a small GPU, which fails at startup.
    max_num_seqs: Optional[int] = None
    dtype: Optional[str] = None
    trust_remote_code: bool = False
    limit_mm_per_prompt: Optional[Dict[str, int]] = None  # e.g. {"image": 4}
    extra_args: List[str] = Field(default_factory=list)  # passed through verbatim


class SGLangConfig(BaseModel):
    """SGLang ``sglang serve`` flags for this checkpoint (verified against sglang 1.0.0).

    Written out per engine, not translated from the ``vllm:`` block: parser names and memory
    semantics differ between engines, so each value here is checked against SGLang itself.
    An entry without this block is not served on SGLang.
    """

    model_config = ConfigDict(extra="forbid")

    tool_call_parser: Optional[str] = None  # --tool-call-parser, e.g. "qwen3_coder", "hermes"
    reasoning_parser: Optional[str] = None  # --reasoning-parser, e.g. "qwen3"
    chat_template: Optional[str] = None  # same resolution rules as vllm.chat_template
    context_length: Optional[int] = None  # --context-length
    tp_size: int = 1  # --tp-size
    mem_fraction_static: Optional[float] = None  # --mem-fraction-static (weights + KV cache)
    max_running_requests: Optional[int] = None  # --max-running-requests (vLLM max_num_seqs)
    dtype: Optional[str] = None
    trust_remote_code: bool = False
    limit_mm_data_per_request: Optional[Dict[str, int]] = None  # e.g. {"image": 4}
    extra_args: List[str] = Field(default_factory=list)  # passed through verbatim


ENGINES = ("vllm", "sglang")


class ModelEntry(BaseModel):
    """One checkpoint in the registry."""

    model_config = ConfigDict(extra="forbid")

    name: str  # registry key and default served model name
    family: str  # groups checkpoints of one upstream model, e.g. "fast-rua"
    description: str = ""
    upstream: Optional[str] = None  # upstream code / paper URL
    recipe: Optional[str] = None  # hiAgent agent this checkpoint was trained for
    # Output contract on the OpenAI endpoint: "tool_call" = structured tool calls,
    # "code" = code in message content, "xml_tool_call" = XML tool calls in content,
    # "json_action" = one JSON action object in content (parsed by the client harness).
    output: Literal["tool_call", "code", "xml_tool_call", "json_action"] = "tool_call"
    modality: Literal["text", "vision"] = "text"
    weights: Weights
    # Thinking toggle. None = leave to the chat template default; True/False is sent as
    # default chat-template kwarg ``enable_thinking``.
    thinking: Optional[bool] = None
    chat_template_kwargs: Dict[str, Any] = Field(default_factory=dict)
    vllm: VLLMConfig = Field(default_factory=VLLMConfig)
    sglang: Optional[SGLangConfig] = None  # None = not served on SGLang
    notes: str = ""

    @field_validator("name")
    @classmethod
    def _name_is_slug(cls, v: str) -> str:
        if not v or any(c.isspace() or c == "/" for c in v):
            raise ValueError(f"model name must be a slug without spaces or '/': {v!r}")
        return v

    def engines(self) -> List[str]:
        """Serving engines this entry has flags for. vLLM is always listed."""
        return ["vllm"] + (["sglang"] if self.sglang is not None else [])

    def default_chat_template_kwargs(self) -> Dict[str, Any]:
        kwargs = dict(self.chat_template_kwargs)
        if self.thinking is not None:
            kwargs.setdefault("enable_thinking", self.thinking)
        return kwargs


def load_entry(path: Path) -> ModelEntry:
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path}: expected a mapping at top level")
    return ModelEntry.model_validate(data)


def _builtin_config_files() -> List[Path]:
    root = resources.files(CONFIG_PACKAGE)
    return sorted(Path(str(p)) for p in root.iterdir() if str(p).endswith(".yaml"))


def load_registry(extra_dirs: Optional[List[Path]] = None) -> Dict[str, ModelEntry]:
    """Load built-in configs plus any ``*.yaml`` in ``extra_dirs`` (later wins)."""
    files = _builtin_config_files()
    for d in extra_dirs or []:
        files.extend(sorted(Path(d).glob("*.yaml")))
    registry: Dict[str, ModelEntry] = {}
    for f in files:
        entry = load_entry(f)
        registry[entry.name] = entry
    return registry


def get_entry(name: str, extra_dirs: Optional[List[Path]] = None) -> ModelEntry:
    registry = load_registry(extra_dirs)
    if name not in registry:
        known = ", ".join(sorted(registry)) or "(none)"
        raise KeyError(f"unknown model {name!r}; known: {known}")
    return registry[name]


def resolve_template(template: str) -> str:
    """Return a filesystem path for a chat template reference."""
    p = Path(template)
    if p.is_absolute() or p.exists():
        return str(p)
    builtin = resources.files(TEMPLATE_PACKAGE) / template
    if not builtin.is_file():
        raise FileNotFoundError(f"chat template not found: {template!r}")
    return str(builtin)
