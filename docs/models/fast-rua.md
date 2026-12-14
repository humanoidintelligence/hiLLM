# Fast-RUA

**English** | [简体中文](./fast-rua.zh-CN.md) · [All models](./README.md)

Every released Fast-RUA checkpoint: vision in, `python(code=...)` tool calls out, trained for the Fast-RUA prompt (robot.goto primitives, python cells, non-thinking).

Upstream: <https://github.com/roboterax/Fast-RUA>

## Checkpoints

| Name | Weights | Output | hiAgent recipe | TP (default) | Context |
|---|---|---|---|---|---|
| `fast-rua-27b-real` | [`Haodong082399/Fast-RUA-27B-Real`](https://huggingface.co/Haodong082399/Fast-RUA-27B-Real) | `tool_call` | `fast_rua` | 2 | 65536 |
| `fast-rua-27b-rl` | [`Haodong082399/Fast-RUA-27B-RL`](https://huggingface.co/Haodong082399/Fast-RUA-27B-RL) | `tool_call` | `fast_rua` | 2 | 65536 |
| `fast-rua-27b-sft` | [`Haodong082399/Fast-RUA-27B-SFT`](https://huggingface.co/Haodong082399/Fast-RUA-27B-SFT) | `tool_call` | `fast_rua` | 2 | 65536 |
| `fast-rua-4b-sft` | [`Haodong082399/Fast-RUA-4B-SFT`](https://huggingface.co/Haodong082399/Fast-RUA-4B-SFT) | `tool_call` | `fast_rua` | 1 | 65536 |
| `fast-rua-9b-sft` | [`Haodong082399/Fast-RUA-9B-SFT`](https://huggingface.co/Haodong082399/Fast-RUA-9B-SFT) | `tool_call` | `fast_rua` | 1 | 65536 |
| `fast-rua-qwen4-35b-a3b-sft` | [`zhide730/Fast-RUA-Qwen4-35B-A3B-SFT`](https://huggingface.co/zhide730/Fast-RUA-Qwen4-35B-A3B-SFT) | `tool_call` | `fast_rua` | 2 | 65536 |

### `fast-rua-27b-real`

Fast-RUA on Qwen3.8-27B. SFT extended with 11 FR3-aligned sim task families. Upstream's recommended checkpoint for the real Franka FR3.

vLLM flags:

```bash
vllm serve Haodong082399/Fast-RUA-27B-Real --host 0.0.0.0 --port 8000 --served-model-name fast-rua-27b-real --tool-call-parser qwen3_xml --enable-auto-tool-choice --reasoning-parser qwen3 --default-chat-template-kwargs '{"enable_thinking": false}' --tensor-parallel-size 2 --max-model-len 65536 --gpu-memory-utilization 0.85 --dtype bfloat16 --limit-mm-per-prompt '{"image": 100}' --skip-mm-profiling --generation-config vllm --override-generation-config '{"max_new_tokens": 8192, "temperature": 0.0, "top_p": 1.0}'
```

Serve:

```bash
hillm serve fast-rua-27b-real --port 8000
hillm check fast-rua-27b-real --base-url http://127.0.0.1:8000/v1
```

Notes: Upstream defaults to DFlash2 speculative decoding (SPEC_METHOD=dflash) with an external draft model (Qwen3.8-27B-DFlash2, path supplied by the user; source repo not named upstream for 27B). This entry is the SPEC_METHOD=none variant; add the speculative flags from serving/serve_vllm.sh after `--` to enable DFlash. Server-side default sampling is greedy as in serve_vllm.sh; the harness sends temperature 1.0 / top_p 0.95 for sim eval and 0.35 / 0.9 on the real FR3 (serving/README.md). Requests should also carry chat_template_kwargs.enable_thinking=false.

### `fast-rua-27b-rl`

Fast-RUA on Qwen3.8-27B. SFT + online GRPO RL on LIBERO. Upstream's recommended checkpoint for simulation.

vLLM flags:

```bash
vllm serve Haodong082399/Fast-RUA-27B-RL --host 0.0.0.0 --port 8000 --served-model-name fast-rua-27b-rl --tool-call-parser qwen3_xml --enable-auto-tool-choice --reasoning-parser qwen3 --default-chat-template-kwargs '{"enable_thinking": false}' --tensor-parallel-size 2 --max-model-len 65536 --gpu-memory-utilization 0.85 --dtype bfloat16 --limit-mm-per-prompt '{"image": 100}' --skip-mm-profiling --generation-config vllm --override-generation-config '{"max_new_tokens": 8192, "temperature": 0.0, "top_p": 1.0}'
```

Serve:

```bash
hillm serve fast-rua-27b-rl --port 8000
hillm check fast-rua-27b-rl --base-url http://127.0.0.1:8000/v1
```

Notes: Upstream defaults to DFlash2 speculative decoding (SPEC_METHOD=dflash) with an external draft model (Qwen3.8-27B-DFlash2, path supplied by the user; source repo not named upstream for 27B). This entry is the SPEC_METHOD=none variant; add the speculative flags from serving/serve_vllm.sh after `--` to enable DFlash. Server-side default sampling is greedy as in serve_vllm.sh; the harness sends temperature 1.0 / top_p 0.95 for sim eval and 0.35 / 0.9 on the real FR3 (serving/README.md). Requests should also carry chat_template_kwargs.enable_thinking=false.

### `fast-rua-27b-sft`

Fast-RUA on Qwen3.8-27B. Concise SFT + 50:50 VQA co-training.

vLLM flags:

```bash
vllm serve Haodong082399/Fast-RUA-27B-SFT --host 0.0.0.0 --port 8000 --served-model-name fast-rua-27b-sft --tool-call-parser qwen3_xml --enable-auto-tool-choice --reasoning-parser qwen3 --default-chat-template-kwargs '{"enable_thinking": false}' --tensor-parallel-size 2 --max-model-len 65536 --gpu-memory-utilization 0.85 --dtype bfloat16 --limit-mm-per-prompt '{"image": 100}' --skip-mm-profiling --generation-config vllm --override-generation-config '{"max_new_tokens": 8192, "temperature": 0.0, "top_p": 1.0}'
```

Serve:

```bash
hillm serve fast-rua-27b-sft --port 8000
hillm check fast-rua-27b-sft --base-url http://127.0.0.1:8000/v1
```

Notes: Upstream defaults to DFlash2 speculative decoding (SPEC_METHOD=dflash) with an external draft model (Qwen3.8-27B-DFlash2, path supplied by the user; source repo not named upstream for 27B). This entry is the SPEC_METHOD=none variant; add the speculative flags from serving/serve_vllm.sh after `--` to enable DFlash. Server-side default sampling is greedy as in serve_vllm.sh; the harness sends temperature 1.0 / top_p 0.95 for sim eval and 0.35 / 0.9 on the real FR3 (serving/README.md). Requests should also carry chat_template_kwargs.enable_thinking=false.

### `fast-rua-4b-sft`

Fast-RUA on Qwen3.5-4B. Concise SFT + 50:50 VQA co-training.

vLLM flags:

```bash
vllm serve Haodong082399/Fast-RUA-4B-SFT --host 0.0.0.0 --port 8000 --served-model-name fast-rua-4b-sft --tool-call-parser qwen3_xml --enable-auto-tool-choice --reasoning-parser qwen3 --default-chat-template-kwargs '{"enable_thinking": false}' --max-model-len 65536 --gpu-memory-utilization 0.85 --dtype bfloat16 --limit-mm-per-prompt '{"image": 100}' --skip-mm-profiling --generation-config vllm --override-generation-config '{"max_new_tokens": 8192, "temperature": 0.0, "top_p": 1.0}'
```

Serve:

```bash
hillm serve fast-rua-4b-sft --port 8000
hillm check fast-rua-4b-sft --base-url http://127.0.0.1:8000/v1
```

Notes: Upstream defaults to DFlash2 speculative decoding (SPEC_METHOD=dflash) with an external draft model (Qwen3.8-27B-DFlash2, path supplied by the user; source repo not named upstream for 27B). This entry is the SPEC_METHOD=none variant; add the speculative flags from serving/serve_vllm.sh after `--` to enable DFlash. Server-side default sampling is greedy as in serve_vllm.sh; the harness sends temperature 1.0 / top_p 0.95 for sim eval and 0.35 / 0.9 on the real FR3 (serving/README.md). Requests should also carry chat_template_kwargs.enable_thinking=false.

### `fast-rua-9b-sft`

Fast-RUA on Qwen3.5-9B. Concise SFT + 50:50 VQA co-training.

vLLM flags:

```bash
vllm serve Haodong082399/Fast-RUA-9B-SFT --host 0.0.0.0 --port 8000 --served-model-name fast-rua-9b-sft --tool-call-parser qwen3_xml --enable-auto-tool-choice --reasoning-parser qwen3 --default-chat-template-kwargs '{"enable_thinking": false}' --max-model-len 65536 --gpu-memory-utilization 0.85 --dtype bfloat16 --limit-mm-per-prompt '{"image": 100}' --skip-mm-profiling --generation-config vllm --override-generation-config '{"max_new_tokens": 8192, "temperature": 0.0, "top_p": 1.0}'
```

Serve:

```bash
hillm serve fast-rua-9b-sft --port 8000
hillm check fast-rua-9b-sft --base-url http://127.0.0.1:8000/v1
```

Notes: Upstream defaults to DFlash2 speculative decoding (SPEC_METHOD=dflash) with an external draft model (Qwen3.8-27B-DFlash2, path supplied by the user; source repo not named upstream for 27B). This entry is the SPEC_METHOD=none variant; add the speculative flags from serving/serve_vllm.sh after `--` to enable DFlash. Server-side default sampling is greedy as in serve_vllm.sh; the harness sends temperature 1.0 / top_p 0.95 for sim eval and 0.35 / 0.9 on the real FR3 (serving/README.md). Requests should also carry chat_template_kwargs.enable_thinking=false.

### `fast-rua-qwen4-35b-a3b-sft`

Fast-RUA on Qwen4-35B-A3B. Concise SFT + 50:50 VQA co-training on the MoE backbone; upstream reports under half the median latency of 27B-SFT.

vLLM flags:

```bash
vllm serve zhide730/Fast-RUA-Qwen4-35B-A3B-SFT --host 0.0.0.0 --port 8000 --served-model-name fast-rua-qwen4-35b-a3b-sft --tool-call-parser qwen3_xml --enable-auto-tool-choice --reasoning-parser qwen3 --default-chat-template-kwargs '{"enable_thinking": false}' --tensor-parallel-size 2 --max-model-len 65536 --gpu-memory-utilization 0.85 --dtype bfloat16 --limit-mm-per-prompt '{"image": 100}' --skip-mm-profiling --generation-config vllm --override-generation-config '{"max_new_tokens": 8192, "temperature": 0.0, "top_p": 1.0}'
```

Serve:

```bash
hillm serve fast-rua-qwen4-35b-a3b-sft --port 8000
hillm check fast-rua-qwen4-35b-a3b-sft --base-url http://127.0.0.1:8000/v1
```

Notes: Upstream defaults to DFlash2 speculative decoding (SPEC_METHOD=dflash) with an external draft model (Qwen3.8-27B-DFlash2, path supplied by the user; source repo not named upstream for 27B). This entry is the SPEC_METHOD=none variant; add the speculative flags from serving/serve_vllm.sh after `--` to enable DFlash. Server-side default sampling is greedy as in serve_vllm.sh; the harness sends temperature 1.0 / top_p 0.95 for sim eval and 0.35 / 0.9 on the real FR3 (serving/README.md). Requests should also carry chat_template_kwargs.enable_thinking=false.
