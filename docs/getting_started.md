# Getting started

**English** | [简体中文](./getting_started.zh-CN.md)

## Install

```bash
pip install hillm                    # registry + CLI only (no GPU needed)
pip install 'hillm[serve]'           # add vLLM on the serving host
pip install 'hillm[serve-sglang]'    # or SGLang, for entries that have SGLang flags
```

To work on hiLLM itself, install from source instead: clone the repository and run
`pip install -e '.[dev]'` (see [CONTRIBUTING](https://github.com/humanoidintelligence/hiLLM/blob/main/CONTRIBUTING.md)).

vLLM and SGLang are heavy and pin their own torch, so install each in its own
environment on the GPU host. `hillm list`, `hillm show`, and `hillm serve --dry-run`
work without them.

## See what is registered

```bash
hillm list
hillm show pyrua-lean-coder-4b
```

`hillm list` prints each checkpoint's family, output contract (`tool_call`, `code`,
`xml_tool_call`), weights status (`released` / `unreleased`), the engines it has flags
for, and the hiAgent recipe it was trained for.

## Start an endpoint

```bash
hillm serve pyrua-lean-coder-4b --port 8000 --dry-run   # print the vllm command
hillm serve pyrua-lean-coder-4b --port 8000             # exec vllm serve
```

`hillm serve` builds a `vllm serve` command from the registry entry (tool-call parser,
reasoning parser, chat template, thinking default, context length, tensor parallel size,
image limit) and replaces itself with vLLM. It does not supervise or restart the process.

To serve on SGLang instead, add `--engine sglang` (or set `HILLM_ENGINE=sglang`). Only
entries with a checked `sglang:` block support it; `hillm list` shows them in the
ENGINES column. The endpoint and the client request are the same on both engines.

```bash
hillm serve pyrua-lean-coder-4b --engine sglang --port 30000 --dry-run
```

Options:

| Option | Meaning |
|---|---|
| `--model-path DIR` | Serve local weights instead of the Hugging Face repo id. Required for entries whose weights are `unreleased`. |
| `--port`, `--host` | Where the endpoint listens (default `0.0.0.0:8000`). |
| `--served-model-name` | Model name on the endpoint (default: the registry name). |
| `--tensor-parallel-size`, `--max-model-len`, `--gpu-memory-utilization`, `--max-num-seqs` | Override the entry's values for this host. |
| `--engine vllm\|sglang` | Which engine to start (default `vllm`, or `HILLM_ENGINE`). |
| `--dry-run` | Print the command and exit. |
| `-- ARGS...` | Everything after `--` is passed to the engine unchanged. |

If vLLM fails at startup with `nvcc fatal: Unknown option '--compress-mode=size'`, the
system CUDA toolkit is too old for FlashInfer's JIT kernels. Set
`VLLM_USE_FLASHINFER_SAMPLER=0` or install a newer CUDA toolkit.

Set `HILLM_API_KEY` to require a bearer token; it is passed as `--api-key` and is
redacted from the printed command.

## Check a running endpoint

```bash
hillm check pyrua-lean-coder-4b --base-url http://127.0.0.1:8000/v1
```

This calls `GET /v1/models` and fails unless the expected model name is served.

## Connect from hiAgent

The endpoint is plain OpenAI. Point hiAgent's `api` backend (or any OpenAI client) at
`http://HOST:PORT/v1` with the registry name as the model, and pick the recipe listed in
`hillm list`. A recipe expects the checkpoint it was trained for; pairing a recipe with
another model's endpoint usually produces unparseable output.

## Add your own configs

`--config-dir DIR` (repeatable) or `HILLM_CONFIG_DIR` (path-separated) loads extra
`*.yaml` entries on top of the built-in ones; a same-named entry overrides the built-in.
Keep host-specific values (local weight paths, ports) there, not in the package. See
[Registry format](./registry.md).
