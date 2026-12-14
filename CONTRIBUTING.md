# Contributing to hiLLM

hiLLM is a registry of robot LLM checkpoints and a launcher that serves each one
with vLLM behind an OpenAI-compatible endpoint. Most contributions add a
checkpoint, fix a checkpoint's serving flags, or report how a model ran. This
page says what each kind of change needs so it can be reviewed quickly.

## Set up

```bash
git clone https://github.com/humanoidintelligence/hiLLM.git && cd hiLLM
pip install -e '.[dev]'             # add '.[serve]' on a GPU host to run vLLM
python -m pytest                    # run from the repo root; no GPU, vLLM or weights needed
ruff check .                                 # rules are in pyproject.toml ([tool.ruff])
```

The tests check every registry entry and the `vllm serve` command it builds, so
the suite runs on any machine. vLLM is imported by nothing in `hillm`: the
launcher only builds a command line and execs it.

## What a change needs

| Change | Add | Don't touch |
|---|---|---|
| New checkpoint of a registered family | A YAML in `src/hillm/configs/<name>.yaml`, copied from the family's existing entry; a test case in that family's `tests/test_configs_*.py`; regenerate the model pages | The launcher |
| New model family | A YAML per checkpoint, each flag traced to the upstream serve script or model card (cite the file and line in a comment); tests; a model page `docs/models/<family>.md` (and `.zh-CN.md`); a row in the README's model table | The launcher, other entries |
| New registry field or CLI option | Open an issue first. hiAgent and other clients read the registry | |
| A flag only one host needs (local path, smaller context) | Nothing in `src/`: keep it in your own `--config-dir` (see `examples/configs/`) or pass it on the command line | |

[Add a new model](docs/add_a_model.md) has the details. In short:

- hiLLM writes no serving code. If a checkpoint needs behavior vLLM does not
  have (a custom parser, a harness), it lives in the client recipe (hiAgent),
  not here.
- Put no local paths, hostnames or keys in a registry entry. Weights are named
  by Hugging Face repo id; `--model-path` points at local copies.
- Set `output` to what the endpoint actually returns (`tool_call` needs a
  server-side parser; `code`, `xml_tool_call` and `json_action` are parsed by the
  client) and `recipe` to the hiAgent agent the checkpoint was trained for.

## Tests

- `tests/test_launcher.py` checks the command builder, `tests/test_configs_*.py`
  every built-in entry. A new entry or field comes with a test.
- The tests cannot start vLLM. Say in the pull request what you ran
  (checkpoint, GPU, vLLM version, `hillm check` result and one real request),
  and add it to the model page's notes.

## Pull requests

- One topic per pull request. Keep refactors separate from behavior changes.
- The tests pass and `ruff check .` is clean.
- Update the docs your change makes wrong: README tables, `docs/registry.md`,
  the model pages, and their Chinese versions.
- Commit messages: a short summary line, then what changed and why.

## Reporting problems

Open a GitHub issue with the checkpoint name, the `hillm serve --dry-run`
output, the vLLM and CUDA versions, the GPU, and the full error. For a wrong or
unparsed answer, include the request and the raw response.

## License

hiLLM is licensed under [Apache-2.0](LICENSE). By contributing you agree that
your contribution is licensed under the same terms.
