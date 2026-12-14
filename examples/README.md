# Examples

Files to copy and edit. They are loaded by path and are not installed with the package; the
built-in registry entries are in `src/hillm/configs/`.

```bash
hillm --config-dir examples/configs serve pyrua-lean-coder-4b-local --dry-run
python examples/tool_call.py --base-url http://127.0.0.1:8000/v1 --model pyrua-lean-coder-4b
```

| File | What it shows |
|---|---|
| `configs/pyrua-lean-coder-4b-local.yaml` | A host-specific registry entry loaded with `--config-dir`: a built-in checkpoint with a shorter context for a 24 GB GPU |
| `tool_call.py` | One chat/tool-call request to a running endpoint (stdlib only); prints the tool call the model returned |

Local weight paths and ports belong on the command line (`--model-path`, `--port`) or in your
own copy of a config, not in these files.
