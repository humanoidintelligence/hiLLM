# HexaModel

[English](./hexamodel.md) | **简体中文** · [全部模型](./README.zh-CN.md)

在 HexaShell 轨迹上 SFT + GRPO 微调的 Qwen3.8-27B，每轮发一个 `python(code)` 工具调用，外加 `finish`。

上游：<https://github.com/HexaFuture/HexaShell>

## Checkpoint

| 名称 | 权重 | 输出 | hiAgent recipe | TP（默认） | 上下文 |
|---|---|---|---|---|---|
| `hexamodel-27b` | 未放出 | `tool_call` | `hexashell` | 2 | - |

### `hexamodel-27b`

HexaModel-27B: Qwen3.8-27B fine-tuned (SFT + GRPO) on HexaShell trajectories from RoboDojo, RoboCasa365 and RoboTwin 2.0.

vLLM 参数：

```bash
vllm serve /path/to/weights --host 0.0.0.0 --port 8000 --served-model-name hexamodel-27b --tool-call-parser qwen3_xml --enable-auto-tool-choice --reasoning-parser qwen3 --default-chat-template-kwargs '{"enable_thinking": true}' --tensor-parallel-size 2 --dtype bfloat16 --limit-mm-per-prompt '{"image": 90}'
```

起端点：

```bash
hillm serve hexamodel-27b --model-path /path/to/weights --port 8000
hillm check hexamodel-27b --base-url http://127.0.0.1:8000/v1
```

> 权重尚未放出，需用 `--model-path` 指向本地权重。

备注：Weights not released upstream (2026-12-14). Serve local weights with `hillm serve hexamodel-27b --model-path /path/to/HexaModel-27B`; set hf here once a repo is published. max_model_len is left to the checkpoint default because upstream does not give a context length; pass --max-model-len on small GPUs. HexaShell sends reasoning_effort, which vLLM ignores for Qwen templates; thinking is controlled by enable_thinking.
