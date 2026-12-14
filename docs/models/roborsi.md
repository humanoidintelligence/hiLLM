# SenseNova-RoboRSI

**English** | [简体中文](./roborsi.zh-CN.md) · [All models](./README.md)

Qwen3.8-27B VLM refined with the RoboRSI harness. It reviews VLA proposals and writes code through tool calls.

Upstream: <https://github.com/OpenSenseNova/SenseNova-RoboRSI>

## Checkpoints

| Name | Weights | Output | hiAgent recipe | TP (default) | Context |
|---|---|---|---|---|---|
| `sensenova-roborsi-27b` | [`sensenova/SenseNova-RoboRSI-27B`](https://huggingface.co/sensenova/SenseNova-RoboRSI-27B) | `tool_call` | `roborsi` | 4 | 262144 |

### `sensenova-roborsi-27b`

SenseNova-RoboRSI-27B: Qwen3.8-27B VLM refined with the RoboRSI Harness; reviews VLA proposals and writes code via tool calls.

vLLM flags:

```bash
vllm serve sensenova/SenseNova-RoboRSI-27B --host 0.0.0.0 --port 8000 --served-model-name sensenova-roborsi-27b --tool-call-parser qwen3_coder --enable-auto-tool-choice --reasoning-parser qwen3 --tensor-parallel-size 4 --max-model-len 262144 --dtype bfloat16 --generation-config auto --structured-outputs-config '{"backend":"xgrammar","disable_any_whitespace":true}' --enable-prefix-caching --mamba-cache-mode align
```

Serve:

```bash
hillm serve sensenova-roborsi-27b --port 8000
hillm check sensenova-roborsi-27b --base-url http://127.0.0.1:8000/v1
```

Notes: Upstream reference deployment is 4 BF16 GPUs (TP=4, 262144 context) on vLLM 0.21.0. On smaller hosts lower --max-model-len and/or TP from the CLI. A 27B BF16 model does not fit a single 24 GB card; a GGUF build (sensenova/SenseNova-RoboRSI-27B-GGUF) exists for llama.cpp, outside hiLLM. --mamba-cache-mode is a vLLM 0.21-era flag; drop it via a local config if your vLLM rejects it. No ModelScope mirror is named upstream. The earlier Preview checkpoint (sensenova/sensenova-roborsi-27b-preview) uses the same flags but is not registered here.
