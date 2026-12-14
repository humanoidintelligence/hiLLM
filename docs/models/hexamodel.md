# HexaModel

**English** | [简体中文](./hexamodel.zh-CN.md) · [All models](./README.md)

Qwen3.8-27B fine-tuned (SFT + GRPO) on HexaShell trajectories. It issues a single `python(code)` tool call per turn, plus `finish`.

Upstream: <https://github.com/HexaFuture/HexaShell>

## Checkpoints

| Name | Weights | Output | hiAgent recipe | TP (default) | Context |
|---|---|---|---|---|---|
| `hexamodel-27b` | unreleased | `tool_call` | `hexashell` | 2 | - |

### `hexamodel-27b`

HexaModel-27B: Qwen3.8-27B fine-tuned (SFT + GRPO) on HexaShell trajectories from RoboDojo, RoboCasa365 and RoboTwin 2.0.

vLLM flags:

```bash
vllm serve /path/to/weights --host 0.0.0.0 --port 8000 --served-model-name hexamodel-27b --tool-call-parser qwen3_xml --enable-auto-tool-choice --reasoning-parser qwen3 --default-chat-template-kwargs '{"enable_thinking": true}' --tensor-parallel-size 2 --dtype bfloat16 --limit-mm-per-prompt '{"image": 90}'
```

Serve:

```bash
hillm serve hexamodel-27b --model-path /path/to/weights --port 8000
hillm check hexamodel-27b --base-url http://127.0.0.1:8000/v1
```

> Weights are not published yet; pass `--model-path` to local weights.

Notes: Weights not released upstream (2026-12-14). Serve local weights with `hillm serve hexamodel-27b --model-path /path/to/HexaModel-27B`; set hf here once a repo is published. max_model_len is left to the checkpoint default because upstream does not give a context length; pass --max-model-len on small GPUs. HexaShell sends reasoning_effort, which vLLM ignores for Qwen templates; thinking is controlled by enable_thinking.
