# PyRUA-Lean-Coder

**English** | [简体中文](./pyrua-lean-coder.zh-CN.md) · [All models](./README.md)

Qwen3.5-4B trained with GRPO as the PyRUA-Lean cell planner. It is the one model in the registry that fits a single 24 GB GPU.

Upstream: <https://github.com/DAGroup-PKU/PyRUA-Lean>

## Checkpoints

| Name | Weights | Output | hiAgent recipe | TP (default) | Context |
|---|---|---|---|---|---|
| `pyrua-lean-coder-4b` | [`DAGroup-PKU/PyRUA-Lean-Coder-v0.1-4B`](https://huggingface.co/DAGroup-PKU/PyRUA-Lean-Coder-v0.1-4B) | `tool_call` | `pyrua_lean` | 1 | 65536 |

### `pyrua-lean-coder-4b`

PyRUA-Lean Coder v0.1-4B: Qwen3.5-4B trained with GRPO as the PyRUA-Lean cell planner.

vLLM flags:

```bash
vllm serve DAGroup-PKU/PyRUA-Lean-Coder-v0.1-4B --host 0.0.0.0 --port 8000 --served-model-name pyrua-lean-coder-4b --tool-call-parser qwen3_coder --enable-auto-tool-choice --reasoning-parser qwen3 --max-model-len 65536 --dtype bfloat16
```

SGLang flags (`--engine sglang`):

```bash
sglang serve --model-path DAGroup-PKU/PyRUA-Lean-Coder-v0.1-4B --host 0.0.0.0 --port 8000 --served-model-name pyrua-lean-coder-4b --tool-call-parser qwen3_coder --reasoning-parser qwen3 --context-length 65536 --dtype bfloat16 --constrained-json-disable-any-whitespace
```

Serve:

```bash
hillm serve pyrua-lean-coder-4b --port 8000
hillm check pyrua-lean-coder-4b --base-url http://127.0.0.1:8000/v1
```

Notes: Upstream documents SGLang only; the sglang block is its serve command and the vLLM flags are the direct equivalents. --constrained-json-disable-any-whitespace has no vLLM counterpart, so it is kept on SGLang and dropped on vLLM. Clients should send tool_choice=required, temperature 1.0, top_p 0.95, top_k 20 (extra_body) as in the paper eval. No ModelScope mirror is named upstream.
