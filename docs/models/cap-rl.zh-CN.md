# CaP-RL

[English](./cap-rl.md) | **简体中文** · [全部模型](./README.zh-CN.md)

在 CaP-Gym 任务上用 GRPO 后训练的 Qwen2.5-Coder-7B-Instruct，每个任务一个 checkpoint，在 message content 里返回一个 python 代码块。

上游：<https://github.com/capgym/cap-x>

## Checkpoint

| 名称 | 权重 | 输出 | hiAgent recipe | TP（默认） | 上下文 |
|---|---|---|---|---|---|
| `cap-rl` | 未放出 | `code` | `cap_x` | 1 | - |

### `cap-rl`

CaP-RL: Qwen2.5-Coder-7B-Instruct post-trained with GRPO on CaP-Gym tasks (one checkpoint per task).

vLLM 参数：

```bash
vllm serve /path/to/weights --host 0.0.0.0 --port 8000 --served-model-name cap-rl --gpu-memory-utilization 0.9 --dtype bfloat16
```

起端点：

```bash
hillm serve cap-rl --model-path /path/to/weights --port 8000
hillm check cap-rl --base-url http://127.0.0.1:8000/v1
```

> 权重尚未放出，需用 `--model-path` 指向本地权重。

备注：Upstream releases training code, not weights (2026-12-14). Train/merge a checkpoint per docs/rl-training.md and serve it with `hillm serve cap-rl --model-path <hf_checkpoint dir>`; use --served-model-name to tell per-task checkpoints apart. No tool parser: CaP-X parses the code block from content. hiAgent's cap_x recipe uses a python tool call instead, so pairing this checkpoint with cap_x needs a content-code fallback on the hiAgent side (or retraining). Not to be confused with CaPtain-4B (github.com/waltstephen/CaPtain), a separate Qwen3.5-4B model that reports CaP-RL as a baseline.
