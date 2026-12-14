# CaPtain

[English](./captain.md) | **简体中文** · [全部模型](./README.zh-CN.md)

Qwen3.5-4B 经 SFT 和带仿真 critic 的 RL（LIBERO）训练，通过 `exec_command` / `write_stdin` 工具调用驱动一个 Codex-CLI 风格的 shell harness，thinking 开启。

上游：<https://github.com/waltstephen/CaPtain>

## Checkpoint

| 名称 | 权重 | 输出 | hiAgent recipe | TP（默认） | 上下文 |
|---|---|---|---|---|---|
| `captain-4b` | [`YijiaFan/CaPtain-4B`](https://huggingface.co/YijiaFan/CaPtain-4B) | `tool_call` | （暂无） | 1 | 65536 |

### `captain-4b`

CaPtain-4B: Qwen3.5-4B after SFT + RL with a simulator critic on LIBERO; drives a Codex-CLI-style shell harness.

vLLM 参数：

```bash
vllm serve YijiaFan/CaPtain-4B --host 0.0.0.0 --port 8000 --served-model-name captain-4b --tool-call-parser qwen3_xml --enable-auto-tool-choice --reasoning-parser qwen3 --default-chat-template-kwargs '{"enable_thinking": true}' --max-model-len 65536 --dtype bfloat16 --limit-mm-per-prompt '{"image": 12}' --enable-prefix-caching
```

起端点：

```bash
hillm serve captain-4b --port 8000
hillm check captain-4b --base-url http://127.0.0.1:8000/v1
```

备注：No hiAgent recipe drives this checkpoint yet: it was trained on a captured Codex-CLI code-mode request (system prompt + exec_command/write_stdin tool schemas, kept verbatim upstream), which is the CaPtain-Harness client's job. The harness also needs SAM 3 and Molmo2-8B perception services; those are not this endpoint. Upstream evaluates with vLLM 0.29. CaPtain-4B-SFT (YijiaFan/CaPtain-4B-SFT) is the pre-RL checkpoint and serves with the same flags via --model-path.
