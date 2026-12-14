# ETA0

**English** | [简体中文](./eta0.zh-CN.md) · [All models](./README.md)

OpenETA's ETA0 System executor. hiLLM serves the endpoint only; the harness (visual queries, rejected-action feedback, context compaction, skill cards, dual-system v2 for -1204) runs on the client. No tool-call parser is set: the harness reads the action from the message content (one JSON object for -27B, one `<action>` XML element for -1204).

Upstream: <https://github.com/OpenMOSS/OpenETA>

## Checkpoints

| Name | Weights | Output | hiAgent recipe | TP (default) | Context |
|---|---|---|---|---|---|
| `eta0-preview-27b` | [`OpenMOSS-Team/ETA0-preview-27B`](https://huggingface.co/OpenMOSS-Team/ETA0-preview-27B) | `json_action` | `eta0` | 2 | 131072 |
| `eta0-preview-27b-1204` | [`OpenMOSS-Team/ETA0-preview-27B-1204`](https://huggingface.co/OpenMOSS-Team/ETA0-preview-27B-1204) | `xml_tool_call` | `eta0` | 2 | 131072 |

### `eta0-preview-27b`

ETA0-preview-27B: OpenETA ETA0 System embodied executor (Qwen3.8-27B base); emits one JSON action per turn.

vLLM flags:

```bash
vllm serve OpenMOSS-Team/ETA0-preview-27B --host 0.0.0.0 --port 8000 --served-model-name eta0-preview-27b --reasoning-parser qwen3 --tensor-parallel-size 2 --max-model-len 131072 --gpu-memory-utilization 0.8 --dtype bfloat16 --limit-mm-per-prompt '{"image": 96, "video": 0}' --max-num-seqs 2 --max-num-batched-tokens 8192 --no-enable-prefix-caching --mm-processor-kwargs '{"max_pixels":262144}' --generation-config vllm --chat-template-content-format string --mm-processor-cache-gb 0
```

Serve:

```bash
hillm serve eta0-preview-27b --port 8000
hillm check eta0-preview-27b --base-url http://127.0.0.1:8000/v1
```

Notes: hiLLM only exposes the endpoint; the ETA0 harness (visual queries bbox/mark_point, check_task_completion, rejected-action feedback, context compaction, skill cards) is the client's job. Serve with --served-model-name eta0-27b to match upstream's default client.json (deploy/serve_vllm.py:26) if you drive it with OpenETA's own runner. Upstream also supports DFlash2 speculative decoding (draft OpenMOSS-Team/ETA0-preview-27B-DFlash2) via --speculative-config '{"method":"dflash","model":...,"num_speculative_tokens":7}' --block-size 128; pass that after `--` if your vLLM build supports method dflash. Upstream's 512x512 red-image canary and client.json writer are not reproduced; use `hillm check`. TP=2 / 131072 is a mid-size default; on one 32 GB card upstream suggests --quantization fp8 --max-model-len 65536 --max-num-seqs 1 (docs/serving.md:59). Needs a vLLM with Qwen3_5ForConditionalGeneration support.

### `eta0-preview-27b-1204`

ETA0-preview-27B-1204: ETA0 executor retrained for OpenETA dual-system v2; emits one <action> XML element per turn.

vLLM flags:

```bash
vllm serve OpenMOSS-Team/ETA0-preview-27B-1204 --host 0.0.0.0 --port 8000 --served-model-name eta0-preview-27b-1204 --reasoning-parser qwen3 --tensor-parallel-size 2 --max-model-len 131072 --gpu-memory-utilization 0.8 --dtype bfloat16 --limit-mm-per-prompt '{"image": 96, "video": 0}' --max-num-seqs 2 --max-num-batched-tokens 8192 --no-enable-prefix-caching --mm-processor-kwargs '{"max_pixels":262144}' --generation-config vllm --chat-template-content-format string --mm-processor-cache-gb 0
```

Serve:

```bash
hillm serve eta0-preview-27b-1204 --port 8000
hillm check eta0-preview-27b-1204 --base-url http://127.0.0.1:8000/v1
```

Notes: Same serving profile as eta0-preview-27b; only the weights and the client-side protocol differ. hiLLM exposes the endpoint only; the dual-system v2 harness (upper VLM routing, clarification, stall diagnosis, stage compaction, physical release audit) is the client's job. The 1204 training prompt disables check_task_completion. No DFlash2 draft is published for 1204 upstream.
