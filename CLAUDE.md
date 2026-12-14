# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

hiLLM is a **thin serving layer for robot LLM agents**: models that take a robot
observation and return code or tool calls, not numeric action chunks. Each
checkpoint has one registry entry with the vLLM flags it needs; `hillm serve`
turns the entry into a `vllm serve` command and execs it, exposing a plain
OpenAI-compatible chat/tool-call endpoint. hiLLM writes no serving code, runs no
agent loop and supervises no process.

Sibling repos that matter (expected under `../`):

- **hiAgent**: holds the recipes (prompt, tool schemas, output parsing, harness
  loop) that drive these checkpoints. It reaches a hiLLM endpoint through its
  generic `api` backend; each registry entry's `recipe` names the hiAgent agent
  the checkpoint was trained for.
- **hiVLA**: serves the action-chunk contract (`predict_actions`). The split is
  by output contract, not modality: a vision model that outputs code (Fast-RUA)
  belongs here; one whose client turns text into an action chunk
  (show-harness, pear) stays in hiVLA.

## Commands

```bash
pip install -e '.[dev]'                  # registry + CLI + pytest, ruff (no vLLM)
pip install -e '.[serve]'                # + vLLM, on a GPU host
python -m pytest -q                      # full suite, no GPU or vLLM
ruff check .                             # lint; rules in pyproject.toml [tool.ruff]

hillm list                               # registered checkpoints
hillm show NAME                          # one entry as YAML
hillm serve NAME --dry-run               # print the vllm serve command
hillm check NAME --base-url http://127.0.0.1:8000/v1
```

## Architecture

- `src/hillm/registry.py`: `ModelEntry` (pydantic, `extra="forbid"`), `load_registry`,
  `get_entry`, `resolve_template`. Built-in entries are `src/hillm/configs/*.yaml`;
  `--config-dir` / `HILLM_CONFIG_DIR` add more, and a same-named entry overrides.
- `src/hillm/launcher.py`: `ServeOptions` and `build_command` (pure, tested without
  vLLM), `format_command` (redacts `--api-key`), `exec_vllm` (`os.execvp`).
- `src/hillm/cli.py`: the `hillm` console script.
- `src/hillm/templates/`: chat templates an entry can name by file name.
- `docs/models/*.md` are generated from the registry; regenerate them after
  changing an entry instead of editing them by hand.

## Non-obvious contracts

- `output` (`tool_call`, `code`, `xml_tool_call`, `json_action`) is a declaration
  for clients; hiLLM does not change behavior on it. Only `tool_call` needs a
  server-side `--tool-call-parser`. The other three are parsed by the client recipe
  from `message.content`, so those entries set no tool-call parser.
- `thinking` becomes the default chat-template kwarg `enable_thinking`; `null`
  leaves the checkpoint's template default.
- Every flag in an entry should trace to the upstream serve script or model card;
  the YAML comments cite the file and line. Don't guess a parser without saying so
  in `notes`.
- Host-only values (local weight paths, a smaller context for a small GPU, an
  environment workaround) do not go into `src/hillm/configs/`; they go on the command
  line or in a `--config-dir` file (see `examples/configs/`).
- `weights.status: unreleased` entries are written ahead of the upstream release;
  `hillm serve` needs `--model-path` for them.
