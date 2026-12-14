# ETA0

[English](./eta0.md) | **简体中文** · [全部模型](./README.zh-CN.md)

OpenETA 的 ETA0 System 执行模型。hiLLM 只负责端点；harness（视觉查询、动作被拒回发、上下文压缩、skill cards、-1204 的 dual-system v2）在客户端跑。服务端不挂 tool-call parser：harness 从 message content 里读动作（-27B 是一个 JSON 对象，-1204 是一个 `<action>` XML 元素）。

上游：<https://github.com/OpenMOSS/OpenETA>

## Checkpoint

| 名称 | 权重 | 输出 | hiAgent recipe | TP（默认） | 上下文 |
|---|---|---|---|---|---|
| `eta0-preview-27b` | [`OpenMOSS-Team/ETA0-preview-27B`](https://huggingface.co/OpenMOSS-Team/ETA0-preview-27B) | `json_action` | `eta0` | 2 | 131072 |
| `eta0-preview-27b-1204` | [`OpenMOSS-Team/ETA0-preview-27B-1204`](https://huggingface.co/OpenMOSS-Team/ETA0-preview-27B-1204) | `xml_tool_call` | `eta0` | 2 | 131072 |

### `eta0-preview-27b`

ETA0-preview-27B: OpenETA ETA0 System embodied executor (Qwen3.8-27B base); emits one JSON action per turn.

vLLM 参数：

```bash
vllm serve OpenMOSS-Team/ETA0-preview-27B --host 0.0.0.0 --port 8000 --served-model-name eta0-preview-27b --reasoning-parser qwen3 --tensor-parallel-size 2 --max-model-len 131072 --gpu-memory-utilization 0.8 --dtype bfloat16 --limit-mm-per-prompt '{"image": 96, "video": 0}' --max-num-seqs 2 --max-num-batched-tokens 8192 --no-enable-prefix-caching --mm-processor-kwargs '{"max_pixels":262144}' --generation-config vllm --chat-template-content-format string --mm-processor-cache-gb 0
```

起端点：

```bash
hillm serve eta0-preview-27b --port 8000
hillm check eta0-preview-27b --base-url http://127.0.0.1:8000/v1
```

备注：hiLLM only exposes the endpoint; the ETA0 harness (visual queries bbox/mark_point, check_task_completion, rejected-action feedback, context compaction, skill cards) is the client's job. Serve with --served-model-name eta0-27b to match upstream's default client.json (deploy/serve_vllm.py:26) if you drive it with OpenETA's own runner. Upstream also supports DFlash2 speculative decoding (draft OpenMOSS-Team/ETA0-preview-27B-DFlash2) via --speculative-config '{"method":"dflash","model":...,"num_speculative_tokens":7}' --block-size 128; pass that after `--` if your vLLM build supports method dflash. Upstream's 512x512 red-image canary and client.json writer are not reproduced; use `hillm check`. TP=2 / 131072 is a mid-size default; on one 32 GB card upstream suggests --quantization fp8 --max-model-len 65536 --max-num-seqs 1 (docs/serving.md:59). Needs a vLLM with Qwen3_5ForConditionalGeneration support.

### `eta0-preview-27b-1204`

ETA0-preview-27B-1204: ETA0 executor retrained for OpenETA dual-system v2; emits one <action> XML element per turn.

vLLM 参数：

```bash
vllm serve OpenMOSS-Team/ETA0-preview-27B-1204 --host 0.0.0.0 --port 8000 --served-model-name eta0-preview-27b-1204 --reasoning-parser qwen3 --tensor-parallel-size 2 --max-model-len 131072 --gpu-memory-utilization 0.8 --dtype bfloat16 --limit-mm-per-prompt '{"image": 96, "video": 0}' --max-num-seqs 2 --max-num-batched-tokens 8192 --no-enable-prefix-caching --mm-processor-kwargs '{"max_pixels":262144}' --generation-config vllm --chat-template-content-format string --mm-processor-cache-gb 0
```

起端点：

```bash
hillm serve eta0-preview-27b-1204 --port 8000
hillm check eta0-preview-27b-1204 --base-url http://127.0.0.1:8000/v1
```

备注：Same serving profile as eta0-preview-27b; only the weights and the client-side protocol differ. hiLLM exposes the endpoint only; the dual-system v2 harness (upper VLM routing, clarification, stall diagnosis, stage compaction, physical release audit) is the client's job. The 1204 training prompt disables check_task_completion. No DFlash2 draft is published for 1204 upstream.
