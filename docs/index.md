# hiLLM: A Unified LLM Serving Layer for Robot Agents

**English** | [简体中文](./index.zh-CN.md) · [GitHub](https://github.com/humanoidintelligence/hiLLM) · [Changelog](../CHANGELOG.md) · [PyPI](https://pypi.org/project/hillm/)

hiLLM serves robot LLM agents: models that take a robot observation and return code or
tool calls instead of numeric action chunks. Each checkpoint gets one registry entry with
its serving flags (tool-call parser, chat template, thinking default, context length, image
limit). `hillm serve NAME` turns that entry into a plain OpenAI-compatible endpoint on vLLM,
or on SGLang with `--engine sglang`.

| To | Read |
|---|---|
| Install, list the checkpoints, start and check an endpoint | [Getting started](./getting_started.md) |
| See every registered checkpoint, its recipe and serving notes | [Models](./models/README.md) |
| Understand the registry, the launcher and the output contracts | [Architecture](./architecture.md) |
| Write or override a registry entry | [Registry format](./registry.md) |
| Look up the endpoint, the CLI and the Python API | [API reference](./api.md) |
| Add a checkpoint | [Add a new model](./add_a_model.md), [Contributing](../CONTRIBUTING.md) |

hiLLM does not run agent loops or harnesses. The recipe that drives a model (prompt,
tools, output parsing, ETA0's harness) lives in
[hiAgent](https://github.com/humanoidintelligence/hiAgent), which connects to the endpoint
through its generic `api` backend.
