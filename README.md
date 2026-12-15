# 👋 hiLLM: A Unified LLM Serving Layer for Robot Agents

<div align="center">

**Author:** [The Humanoid Intelligence Team](https://humanoidintelligence.github.io)

[OpenMOSS Group](https://openmoss.ai) / [Shanghai Innovation Institute](https://www.sii.edu.cn/) / [Fudan University](https://www.fudan.edu.cn/en/)

**English** | [简体中文](./README.zh-CN.md) · **Docs:** [Models](docs/models/README.md) · [Getting started](docs/getting_started.md) · [Architecture](docs/architecture.md) · [Registry format](docs/registry.md) · [API reference](docs/api.md) · [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [PyPI](https://pypi.org/project/hillm/)

**Companions:** [hiRobot](https://github.com/humanoidintelligence/hiRobot) · [hiWBC](https://github.com/humanoidintelligence/hiWBC) · [hiVLA](https://github.com/humanoidintelligence/hiVLA) · [hiTool](https://github.com/humanoidintelligence/hiTool) · [hiAgent](https://github.com/humanoidintelligence/hiAgent) · [hiUI](https://github.com/humanoidintelligence/hiUI)

<!-- models-gallery:start -->

<table>
<tr><td align="center"><a href="docs/models/cap-rl.md"><img src="assets/models/cap-rl.png" width="120" alt="CaP-RL"></a><br><sub>CaP-RL</sub></td><td align="center"><a href="docs/models/eta0.md"><img src="assets/models/eta0.png" width="120" alt="ETA0"></a><br><sub>ETA0</sub></td><td align="center"><a href="docs/models/robocoder.md"><img src="assets/models/robocoder.png" width="120" alt="RoboCoder"></a><br><sub>RoboCoder</sub></td><td align="center"><a href="docs/models/pyrua-lean-coder.md"><img src="assets/models/pyrua-lean-coder.png" width="120" alt="PyRUA-Lean-Coder"></a><br><sub>PyRUA-Lean-Coder</sub></td></tr>
<tr><td align="center"><a href="docs/models/roborsi.md"><img src="assets/models/roborsi.png" width="120" alt="SenseNova-RoboRSI"></a><br><sub>SenseNova-RoboRSI</sub></td><td align="center"><a href="docs/models/hexamodel.md"><img src="assets/models/hexamodel.png" width="120" alt="HexaModel"></a><br><sub>HexaModel</sub></td><td align="center"><a href="docs/models/fast-rua.md"><img src="assets/models/fast-rua.png" width="120" alt="Fast-RUA"></a><br><sub>Fast-RUA</sub></td><td align="center"><a href="docs/models/README.md"><img src="assets/models/more.png" width="120" alt="See all →"></a><br><sub>See all →</sub></td></tr>
</table>

<!-- models-gallery:end -->

</div>

<!-- toc -->

<details>
<summary><b>Contents</b></summary>

- [Introduction](#introduction)
- [Architecture](#architecture)
- [Unified interface](#unified-interface)
- [Supported models](#supported-models)
- [Repository structure](#repository-structure)
- [Quick start](#quick-start)
- [Next steps](#next-steps)
- [Contact](#contact)
- [Citation](#citation)
- [License](#license)

</details>

<!-- /toc -->

## Introduction

hiLLM serves **robot LLM agents**: models that take a robot observation and return
**code or tool calls** instead of numeric action chunks. Each one runs behind a
standard **OpenAI-compatible chat/tool-call endpoint**.

- **One registry entry per checkpoint**: the serving flags a checkpoint was trained
  with (tool-call parser, reasoning parser, chat template, thinking default,
  context length, image limit) live in one YAML file, each traced to the upstream
  serve script, so nobody copies them by hand.
- **Plain OpenAI endpoint**: `hillm serve NAME` starts
  [vLLM](https://github.com/vllm-project/vllm) with those flags, or
  [SGLang](https://github.com/sgl-project/sglang) with `--engine sglang` for entries
  that have a checked `sglang:` block. hiLLM writes no serving code, so any OpenAI
  client can connect.
- **Paired with its recipe**: each entry names the
  [hiAgent](https://github.com/humanoidintelligence/hiAgent) agent the checkpoint
  was trained for and where the action comes back (`tool_calls` or
  `message.content`), since these models are not interchangeable chat models.
- **Split by output contract**: [hiVLA](https://github.com/humanoidintelligence/hiVLA)
  serves numeric action chunks; hiLLM serves models whose output is code or tool
  calls, whatever their input modality. Fast-RUA takes images and outputs code,
  so it is here; show-harness and pear, whose client turns text into an action
  chunk, stay in hiVLA.

> [!WARNING]
> **Status: early development.** The registry schema and the CLI may change.
>
> **Safety on real robots.** The code and tool calls these models return reach a
> robot through hiAgent and hiRobot, and a robot under software control can
> injure people and damage itself. Before running on hardware, read hiRobot's
> [setup guide](https://github.com/humanoidintelligence/hiRobot/tree/main/docs/setup)
> for your robot. Debug in simulation first, with an e-stop within reach.

## Architecture

![hiLLM architecture. Left, inside the dashed hiLLM box: the Registry (built-in src/hillm/configs/<name>.yaml entries, plus host-specific ones from --config-dir or HILLM_CONFIG_DIR that override a same-named entry) feeds load_registry, which yields a validated ModelEntry per checkpoint: weights, recipe, output and modality, and one flag block per serving engine, vllm: and sglang: (tool_call_parser, reasoning_parser, chat_template, thinking, extra_args, plus context length, TP, memory and image limits under each engine's names); a block is added only when its flags are checked. Under it, the hillm CLI (list, show, serve NAME with --engine vllm or sglang, check) drives the Launcher: a per-engine build of the command, format_command and exec_engine, which prints the engine command with the API key redacted and replaces its own process with the engine. Right, the serving engines, upstream in their own process, one per launch: vllm serve (the default, flags from the vllm: block) or sglang serve (--engine sglang, flags from the sglang: block) loads the checkpoint (a Hugging Face repo id or local weights) and serves an OpenAI-compatible endpoint, POST /v1/chat/completions and GET /v1/models, where the action comes back as structured tool_calls or inside message.content; hillm check probes /v1/models. Below the endpoint, over HTTP: hiAgent, whose recipe (prompt, tools, output parsing, harness loop) connects through its api backend and runs the result on the robot through hiRobot, and any other OpenAI client. Bottom left, the hi stack split by output contract, not input modality: hiVLA serves numeric action chunks (predict_actions; π₀.₅, GR00T, show-harness, pear), hiLLM serves OpenAI chat and tool calls (RoboCoder, PyRUA-Lean-Coder, ETA0, and Fast-RUA, which takes images and outputs code); the entry's output field is tool_call, parsed by the engine's tool-call parser, or code, xml_tool_call or json_action in message.content, parsed by the client.](assets/architecture.png)

The registry turns a checkpoint name into a validated `ModelEntry`, the launcher
turns the entry into a `vllm serve` command (or `sglang serve` with `--engine sglang`)
and replaces itself with the engine, and the
client's recipe (prompt, tools, output parsing, harness) does the rest. The steps and
the output contracts are in [Architecture](docs/architecture.md).

## Unified interface

Every checkpoint is served the same way and reached the same way; switching models
changes only the name.

| Piece | What it is |
|---|---|
| [`hillm serve NAME`](docs/api.md#cli) | Starts vLLM (default) or SGLang (`--engine sglang`) with the entry's flags; `--dry-run` prints the command, `-- ARGS` passes more to the engine |
| [Endpoint](docs/api.md#endpoint) | The engine's `POST /v1/chat/completions` and `GET /v1/models`, nothing added; the same on both engines |
| [`hillm list` / `show` / `check`](docs/api.md#cli) | List the entries, print one, probe a running endpoint |
| [Registry entry](docs/registry.md) | One YAML per checkpoint; `--config-dir` adds host-specific ones |
| [`hillm.launcher.build_command`](docs/api.md#hillmlauncher) | The same command from Python, without starting anything |

## Supported models

| Family | Checkpoints | Output | hiAgent recipe | Weights |
|---|---|---|---|---|
| [RoboCoder](docs/models/robocoder.md) | `robocoder-27b` | tool calls | `roboharness` | released |
| [HexaModel](docs/models/hexamodel.md) | `hexamodel-27b` | tool calls | `hexashell` | not yet released |
| [PyRUA-Lean-Coder](docs/models/pyrua-lean-coder.md) | `pyrua-lean-coder-4b` | tool calls | `pyrua_lean` | released |
| [CaP-RL](docs/models/cap-rl.md) | `cap-rl` | code in content | `cap_x` | not yet released |
| [CaPtain](docs/models/captain.md) | `captain-4b` | tool calls | none yet | released |
| [SenseNova-RoboRSI](docs/models/roborsi.md) | `sensenova-roborsi-27b` | tool calls | `roborsi` | released |
| [Fast-RUA](docs/models/fast-rua.md) | 4B / 9B / 27B SFT, 27B RL, 27B Real, Qwen4-35B-A3B SFT | tool calls | `fast_rua` | released |
| [ETA0](docs/models/eta0.md) | `eta0-preview-27b`, `eta0-preview-27b-1204` | JSON / `<action>` XML in content | `eta0` | released |

`pyrua-lean-coder-4b` has been served on one RTX 4090 and answered a real tool-call
request; the others have only their generated commands checked so far (details on
each model page).

## Repository structure

<details>
<summary><b>Show the tree</b></summary>

```
hiLLM/
├── src/hillm/
│   ├── registry.py      # ModelEntry schema, load_registry, get_entry
│   ├── launcher.py      # build_command (pure, vLLM), format_command, exec_vllm
│   ├── engines.py       # engine selection; build_sglang_command, exec_engine
│   ├── cli.py           # `hillm list` / `show` / `serve` / `check`
│   ├── configs/         # one YAML per built-in checkpoint
│   └── templates/       # chat templates an entry can name
├── tests/               # every entry and the command it builds; no GPU or engine
├── examples/            # a --config-dir config and a stdlib tool-call client
├── docs/                # getting started, architecture, registry, API, models/
└── assets/              # README and docs images
```

</details>

## Quick start

```bash
pip install hillm                            # registry + CLI, no GPU needed
# from source: git clone https://github.com/humanoidintelligence/hiLLM.git && cd hiLLM && pip install -e .
hillm list                                   # registered checkpoints
hillm serve pyrua-lean-coder-4b --dry-run    # print the vllm serve command
```

On a GPU host, install vLLM in its own environment (`pip install 'hillm[serve]'`),
then start the endpoint and send it one request. For SGLang, install
`pip install 'hillm[serve-sglang]'` in a separate environment and add `--engine sglang`;
`hillm list` shows which entries have SGLang flags.

```bash
hillm serve pyrua-lean-coder-4b --host 127.0.0.1 --port 8000
hillm check pyrua-lean-coder-4b --base-url http://127.0.0.1:8000/v1   # from another shell
python examples/tool_call.py --base-url http://127.0.0.1:8000/v1 --model pyrua-lean-coder-4b
```

## Next steps

| To | Read |
|---|---|
| Install vLLM, override flags for your GPU, connect hiAgent | [Getting started](docs/getting_started.md) |
| Pick a checkpoint and its recipe | [Models](docs/models/README.md) |
| Write or override a registry entry | [Registry format](docs/registry.md) |
| Look up the endpoint, CLI and Python API | [API reference](docs/api.md) |
| Add a checkpoint | [Add a new model](docs/add_a_model.md), [Contributing](CONTRIBUTING.md) |

## Contact

- [Peng Li](https://artpli.github.io): pengli.ds [at] gmail.com
- [Xipeng Qiu](https://xpqiu.github.io): xpqiu [at] fudan.edu.cn

## Citation

If you use hiLLM in your research, please cite it:

```bibtex
@misc{hillm,
  title  = {hiLLM: A Unified LLM Serving Layer for Robot Agents},
  author = {Li, Peng and Zhang, Yifei and Qiu, Xipeng},
  year   = {2026},
  url    = {https://github.com/humanoidintelligence/hiLLM}
}
```

## License

[Apache License 2.0](LICENSE).
