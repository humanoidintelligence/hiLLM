# hiLLM API reference

**English** | [简体中文](./api.zh-CN.md)

hiLLM's interfaces: the endpoint a client calls, the CLI, environment variables, and the
Python API. The registry YAML schema is in [Registry format](registry.md).

## Endpoint

`hillm serve` starts the engine's OpenAI-compatible server (vLLM, or SGLang with
`--engine sglang`); hiLLM adds no routes. A client
uses:

| Route | Use |
|---|---|
| `POST /v1/chat/completions` | Chat with tools. The reply carries `tool_calls` for `output: tool_call` entries, or the action in `content` for the others |
| `GET /v1/models` | The served model name (the registry name unless `--served-model-name` is set) |

Send the recipe's own prompt and tool schemas; a checkpoint expects the ones it was trained
on. Per-request chat-template kwargs go in `chat_template_kwargs`, e.g.
`{"enable_thinking": false}`; the entry's `thinking` only sets the default. With
`HILLM_API_KEY` set, every request needs `Authorization: Bearer <key>`.

## CLI

```
hillm [--config-dir DIR]... list
hillm [--config-dir DIR]... show NAME
hillm [--config-dir DIR]... serve NAME [--engine vllm|sglang] [options] [-- ENGINE_ARGS...]
hillm [--config-dir DIR]... check NAME [--base-url URL] [--served-model-name N] [--timeout S]
```

| Command | What it does |
|---|---|
| `list` | One row per entry: name, family, output, weights status, engines it has flags for, recipe |
| `show NAME` | The entry as YAML, after validation; unset (`null`) fields are left out |
| `serve NAME` | Builds the engine command (`vllm serve` by default, `sglang serve` with `--engine sglang`), prints it to stderr and execs the engine. Options: `--engine`, `--host` (default `0.0.0.0`), `--port` (`8000`), `--model-path`, `--served-model-name`, `--tensor-parallel-size`, `--max-model-len`, `--gpu-memory-utilization`, `--max-num-seqs`, `--dry-run`; arguments after `--` go to the engine unchanged. On SGLang, `--max-model-len` sets `--context-length`, `--tensor-parallel-size` sets `--tp-size`, `--gpu-memory-utilization` sets `--mem-fraction-static`, and `--max-num-seqs` sets `--max-running-requests`. Warns when the weights are `unreleased` and no `--model-path` is given |
| `check NAME` | `GET {base-url}/models` (default `http://127.0.0.1:8000/v1`); prints `OK` and exits 0 if the expected name is served, else `FAIL` and exits 1 |

## Environment variables

| Variable | Effect |
|---|---|
| `HILLM_CONFIG_DIR` | Extra config directories, separated like `PATH`; read after any `--config-dir`, so its entries win a name clash |
| `HILLM_ENGINE` | Default engine for `serve` when `--engine` is not given (`vllm` or `sglang`; default `vllm`) |
| `HILLM_API_KEY` | `serve` passes it as `--api-key` (redacted in the printed command); `check` sends it as a bearer token |

## Python API

### `hillm.registry`

| Name | What it is |
|---|---|
| `ModelEntry` | One checkpoint (pydantic model, unknown keys rejected). Fields as in [Registry format](registry.md); `default_chat_template_kwargs()` merges `thinking` into `chat_template_kwargs` as `enable_thinking` |
| `Weights`, `VLLMConfig`, `SGLangConfig` | The `weights`, `vllm` and `sglang` sections of an entry; `entry.engines()` lists the engines it has flags for |
| `load_entry(path)` | Read and validate one YAML file |
| `load_registry(extra_dirs=None)` | All built-in entries plus `*.yaml` in `extra_dirs`, as `{name: ModelEntry}`; a later file with the same name wins |
| `get_entry(name, extra_dirs=None)` | One entry; `KeyError` listing the known names if absent |
| `resolve_template(template)` | A chat-template path: an existing path as is, else a file in `hillm/templates/` |

### `hillm.launcher`

| Name | What it is |
|---|---|
| `ServeOptions` | Per-launch values: `host`, `port`, `model_path`, `served_model_name`, `tensor_parallel_size`, `max_model_len`, `gpu_memory_utilization`, `max_num_seqs`, `api_key`, `extra_args`. A set value overrides the entry's |
| `build_command(entry, opts, vllm_bin="vllm")` | The `vllm serve` argument list. Pure: reads no environment and starts nothing |
| `format_command(cmd, redact_api_key=True)` | The command as one shell-quoted string, with the key replaced by `***` |
| `exec_vllm(cmd)` | Replace the current process with `cmd`; `FileNotFoundError` if vLLM is not on `PATH` |

### `hillm.engines`

| Name | What it is |
|---|---|
| `resolve_engine(name)` | `name`, else `HILLM_ENGINE`, else `"vllm"`; `ValueError` for an unknown engine |
| `build_engine_command(entry, opts, engine)` | The command for the chosen engine; the same list as `build_command` for vLLM |
| `build_sglang_command(entry, opts, sglang_bin="sglang")` | The `sglang serve` argument list from the entry's `sglang:` block. Pure; `ValueError` if the entry has no such block |
| `exec_engine(cmd, engine)` | Replace the current process with `cmd`; `FileNotFoundError` with the install hint if the engine is not on `PATH` |

```python
from hillm.registry import get_entry
from hillm.launcher import ServeOptions, build_command, format_command

entry = get_entry("pyrua-lean-coder-4b")
print(format_command(build_command(entry, ServeOptions(port=8001, max_model_len=32768))))
```
