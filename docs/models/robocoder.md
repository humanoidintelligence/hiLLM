# RoboCoder

**English** | [简体中文](./robocoder.zh-CN.md) · [All models](./README.md)

Qwen3.8-27B co-trained with the RoboHarness workspace harness. It works through bash / read / grep / find / ls tool calls.

Upstream: <https://github.com/BinceQu/RoboHarness>

## Checkpoints

| Name | Weights | Output | hiAgent recipe | TP (default) | Context |
|---|---|---|---|---|---|
| `robocoder-27b` | [`BinceQu/robocoder-27b`](https://huggingface.co/BinceQu/robocoder-27b) | `tool_call` | `roboharness` | 2 | 262144 |

### `robocoder-27b`

RoboCoder-27B: Qwen3.8-27B co-trained with the RoboHarness workspace harness across five robot/harness splits.

vLLM flags:

```bash
vllm serve BinceQu/robocoder-27b --host 0.0.0.0 --port 8000 --served-model-name robocoder-27b --tool-call-parser qwen3_xml --enable-auto-tool-choice --reasoning-parser qwen3 --default-chat-template-kwargs '{"enable_thinking": true}' --tensor-parallel-size 2 --max-model-len 262144 --dtype bfloat16
```

Serve:

```bash
hillm serve robocoder-27b --port 8000
hillm check robocoder-27b --base-url http://127.0.0.1:8000/v1
```

Notes: 27B bf16 weights are ~54 GB, so TP=2 needs two 40/80 GB-class GPUs; on 24 GB cards use --tensor-parallel-size 4 and a smaller --max-model-len. RoboHarness pairs it with an optional summary endpoint (Qwen3.8-Flash-Next-FP8) for 256K compaction; that endpoint is not this entry. The parser choice is an inference and should be checked against the checkpoint's chat template once the weights are on a serving host.
