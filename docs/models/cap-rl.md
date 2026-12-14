# CaP-RL

**English** | [简体中文](./cap-rl.zh-CN.md) · [All models](./README.md)

Qwen2.5-Coder-7B-Instruct post-trained with GRPO on CaP-Gym tasks, one checkpoint per task. It returns one fenced python block in the message content.

Upstream: <https://github.com/capgym/cap-x>

## Checkpoints

| Name | Weights | Output | hiAgent recipe | TP (default) | Context |
|---|---|---|---|---|---|
| `cap-rl` | unreleased | `code` | `cap_x` | 1 | - |

### `cap-rl`

CaP-RL: Qwen2.5-Coder-7B-Instruct post-trained with GRPO on CaP-Gym tasks (one checkpoint per task).

vLLM flags:

```bash
vllm serve /path/to/weights --host 0.0.0.0 --port 8000 --served-model-name cap-rl --gpu-memory-utilization 0.9 --dtype bfloat16
```

Serve:

```bash
hillm serve cap-rl --model-path /path/to/weights --port 8000
hillm check cap-rl --base-url http://127.0.0.1:8000/v1
```

> Weights are not published yet; pass `--model-path` to local weights.

Notes: Upstream releases training code, not weights (2026-12-14). Train/merge a checkpoint per docs/rl-training.md and serve it with `hillm serve cap-rl --model-path <hf_checkpoint dir>`; use --served-model-name to tell per-task checkpoints apart. No tool parser: CaP-X parses the code block from content. hiAgent's cap_x recipe uses a python tool call instead, so pairing this checkpoint with cap_x needs a content-code fallback on the hiAgent side (or retraining). Not to be confused with CaPtain-4B (github.com/waltstephen/CaPtain), a separate Qwen3.5-4B model that reports CaP-RL as a baseline.
