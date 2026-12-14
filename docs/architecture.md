# Architecture

**English** | [简体中文](./architecture.zh-CN.md)

hiLLM is a registry and a launcher on top of a serving engine:
[vLLM](https://github.com/vllm-project/vllm) by default, or
[SGLang](https://github.com/sgl-project/sglang) with `--engine sglang`. It writes no
serving code: the endpoint a client talks to is the engine's own OpenAI-compatible
server, started with the flags the checkpoint was trained for.

![hiLLM architecture. Left, inside the dashed hiLLM box: the Registry (built-in src/hillm/configs/<name>.yaml entries, plus host-specific ones from --config-dir or HILLM_CONFIG_DIR that override a same-named entry) feeds load_registry, which yields a validated ModelEntry per checkpoint: weights, recipe, output and modality, and one flag block per serving engine, vllm: and sglang: (tool_call_parser, reasoning_parser, chat_template, thinking, extra_args, plus context length, TP, memory and image limits under each engine's names); a block is added only when its flags are checked. Under it, the hillm CLI (list, show, serve NAME with --engine vllm or sglang, check) drives the Launcher: a per-engine build of the command, format_command and exec_engine, which prints the engine command with the API key redacted and replaces its own process with the engine. Right, the serving engines, upstream in their own process, one per launch: vllm serve (the default, flags from the vllm: block) or sglang serve (--engine sglang, flags from the sglang: block) loads the checkpoint (a Hugging Face repo id or local weights) and serves an OpenAI-compatible endpoint, POST /v1/chat/completions and GET /v1/models, where the action comes back as structured tool_calls or inside message.content; hillm check probes /v1/models. Below the endpoint, over HTTP: hiAgent, whose recipe (prompt, tools, output parsing, harness loop) connects through its api backend and runs the result on the robot through hiRobot, and any other OpenAI client. Bottom left, the hi stack split by output contract, not input modality: hiVLA serves numeric action chunks (predict_actions; π₀.₅, GR00T, show-harness, pear), hiLLM serves OpenAI chat and tool calls (RoboCoder, PyRUA-Lean-Coder, ETA0, and Fast-RUA, which takes images and outputs code); the entry's output field is tool_call, parsed by the engine's tool-call parser, or code, xml_tool_call or json_action in message.content, parsed by the client.](../assets/architecture.png)

1. **Registry.** Each checkpoint is one YAML file, validated as a `ModelEntry`
   ([Registry format](registry.md)). It records the Hugging Face repo id, the hiAgent
   recipe the checkpoint was trained for, the output contract, and one flag block per
   engine (`vllm:`, and `sglang:` where it has been checked): tool-call parser, reasoning
   parser, chat template, context length, tensor parallel size, image limit, and any
   extra arguments. Flags are never translated between engines, because parser names
   and memory settings differ. Built-in entries ship in
   the package; `--config-dir` adds host-specific ones, and a same-named entry overrides
   a built-in one.
2. **Launcher.** `build_command(entry, options)` turns an entry into a `vllm serve`
   command line, and `build_sglang_command` into a `sglang serve` one. Both are pure
   functions, so the tests check every entry's command without an engine installed.
   `hillm serve` picks the engine (`--engine`, then `HILLM_ENGINE`, then vLLM), prints
   the command (with `--api-key` redacted) and replaces its own process with the engine.
   It does not supervise, restart or route.
3. **Endpoint.** The engine serves `/v1/chat/completions` and `/v1/models`, the same on
   both engines, so clients do not change. `hillm check`
   probes `/v1/models` for the expected model name.
4. **Client.** The recipe that drives the model (prompt, tool schemas, output parsing,
   a harness loop) runs on the client. In the hi stack that is a
   [hiAgent](https://github.com/humanoidintelligence/hiAgent) agent connected through
   its `api` backend.

## Output contracts

The hi stack splits model serving by what the model returns, not by its input
modality.

| Contract | Served by | Examples |
|---|---|---|
| Numeric action chunks (`predict_actions`) | [hiVLA](https://github.com/humanoidintelligence/hiVLA) | π₀.₅, GR00T; also show-harness and pear, whose client turns text into an action chunk |
| OpenAI chat / tool calls | hiLLM | RoboCoder, PyRUA-Lean-Coder, Fast-RUA (a vision model that outputs code), ETA0 (driven by a harness) |

Within hiLLM, the entry's `output` field says where the action is in the response:
`tool_call` (structured `tool_calls`, parsed by the engine's `--tool-call-parser`), or
`code`, `xml_tool_call` and `json_action` (in `message.content`, parsed by the client).

## Repository structure

```
hiLLM/
├── src/hillm/
│   ├── registry.py      # ModelEntry schema, load_registry, get_entry, resolve_template
│   ├── launcher.py      # ServeOptions, build_command (pure, vLLM), format_command, exec_vllm
│   ├── engines.py       # engine selection; build_sglang_command, exec_engine
│   ├── cli.py           # `hillm list` / `show` / `serve` / `check`
│   ├── configs/         # one YAML per built-in checkpoint
│   └── templates/       # chat templates an entry can name by file name
├── tests/               # every entry and the command it builds; no GPU or engine
├── examples/            # a --config-dir config and a stdlib tool-call client
├── docs/                # this documentation; docs/models/ is one page per family
└── assets/              # README and docs images
```
