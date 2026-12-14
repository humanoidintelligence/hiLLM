# RoboCoder

[English](./robocoder.md) | **简体中文** · [全部模型](./README.zh-CN.md)

在 RoboHarness 工作区 harness 上联合训练的 Qwen3.8-27B，通过 bash / read / grep / find / ls 工具调用工作。

上游：<https://github.com/BinceQu/RoboHarness>

## Checkpoint

| 名称 | 权重 | 输出 | hiAgent recipe | TP（默认） | 上下文 |
|---|---|---|---|---|---|
| `robocoder-27b` | [`BinceQu/robocoder-27b`](https://huggingface.co/BinceQu/robocoder-27b) | `tool_call` | `roboharness` | 2 | 262144 |

### `robocoder-27b`

RoboCoder-27B: Qwen3.8-27B co-trained with the RoboHarness workspace harness across five robot/harness splits.

vLLM 参数：

```bash
vllm serve BinceQu/robocoder-27b --host 0.0.0.0 --port 8000 --served-model-name robocoder-27b --tool-call-parser qwen3_xml --enable-auto-tool-choice --reasoning-parser qwen3 --default-chat-template-kwargs '{"enable_thinking": true}' --tensor-parallel-size 2 --max-model-len 262144 --dtype bfloat16
```

起端点：

```bash
hillm serve robocoder-27b --port 8000
hillm check robocoder-27b --base-url http://127.0.0.1:8000/v1
```

备注：27B bf16 weights are ~54 GB, so TP=2 needs two 40/80 GB-class GPUs; on 24 GB cards use --tensor-parallel-size 4 and a smaller --max-model-len. RoboHarness pairs it with an optional summary endpoint (Qwen3.8-Flash-Next-FP8) for 256K compaction; that endpoint is not this entry. The parser choice is an inference and should be checked against the checkpoint's chat template once the weights are on a serving host.
