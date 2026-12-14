# CaPtain

**English** | [简体中文](./captain.zh-CN.md) · [All models](./README.md)

Qwen3.5-4B after SFT and RL with a simulator critic on LIBERO. It drives a Codex-CLI-style shell harness through `exec_command` / `write_stdin` tool calls, with thinking on.

Upstream: <https://github.com/waltstephen/CaPtain>

## Checkpoints

| Name | Weights | Output | hiAgent recipe | TP (default) | Context |
|---|---|---|---|---|---|
| `captain-4b` | [`YijiaFan/CaPtain-4B`](https://huggingface.co/YijiaFan/CaPtain-4B) | `tool_call` | (none yet) | 1 | 65536 |

### `captain-4b`

CaPtain-4B: Qwen3.5-4B after SFT + RL with a simulator critic on LIBERO; drives a Codex-CLI-style shell harness.

vLLM flags:

```bash
vllm serve YijiaFan/CaPtain-4B --host 0.0.0.0 --port 8000 --served-model-name captain-4b --tool-call-parser qwen3_xml --enable-auto-tool-choice --reasoning-parser qwen3 --default-chat-template-kwargs '{"enable_thinking": true}' --max-model-len 65536 --dtype bfloat16 --limit-mm-per-prompt '{"image": 12}' --enable-prefix-caching
```

Serve:

```bash
hillm serve captain-4b --port 8000
hillm check captain-4b --base-url http://127.0.0.1:8000/v1
```

Notes: No hiAgent recipe drives this checkpoint yet: it was trained on a captured Codex-CLI code-mode request (system prompt + exec_command/write_stdin tool schemas, kept verbatim upstream), which is the CaPtain-Harness client's job. The harness also needs SAM 3 and Molmo2-8B perception services; those are not this endpoint. Upstream evaluates with vLLM 0.29. CaPtain-4B-SFT (YijiaFan/CaPtain-4B-SFT) is the pre-RL checkpoint and serves with the same flags via --model-path.
