# hiLLM API 参考

[English](./api.md) | **简体中文**

hiLLM 对外的接口：客户端调用的端点、CLI、环境变量和 Python API。注册表 YAML 的 schema 见
[注册表格式](registry.zh-CN.md)。

## 端点

`hillm serve` 启动的是引擎自带的 OpenAI 兼容服务（vLLM，或加 `--engine sglang` 用 SGLang），hiLLM 不加路由。客户端用到：

| 路由 | 用途 |
|---|---|
| `POST /v1/chat/completions` | 带工具的对话。`output: tool_call` 的条目在回复的 `tool_calls` 里给动作，其他条目在 `content` 里给 |
| `GET /v1/models` | 服务的模型名（默认是注册名，除非设了 `--served-model-name`） |

请求要带 recipe 自己的 prompt 和工具 schema；checkpoint 只认它训练时用的那套。单次请求的 chat-template 参数放在
`chat_template_kwargs` 里，例如 `{"enable_thinking": false}`；条目里的 `thinking` 只设默认值。设了
`HILLM_API_KEY` 时，每个请求都要带 `Authorization: Bearer <key>`。

## CLI

```
hillm [--config-dir DIR]... list
hillm [--config-dir DIR]... show NAME
hillm [--config-dir DIR]... serve NAME [--engine vllm|sglang] [选项] [-- 引擎参数...]
hillm [--config-dir DIR]... check NAME [--base-url URL] [--served-model-name N] [--timeout S]
```

| 命令 | 做什么 |
|---|---|
| `list` | 每个条目一行：名称、家族、输出、权重状态、有参数的引擎、recipe |
| `show NAME` | 以 YAML 打印校验后的条目；未设（`null`）的字段不打印 |
| `serve NAME` | 拼出引擎命令（默认 `vllm serve`，`--engine sglang` 时是 `sglang serve`），打印到 stderr，然后 exec 该引擎。选项：`--engine`、`--host`（默认 `0.0.0.0`）、`--port`（`8000`）、`--model-path`、`--served-model-name`、`--tensor-parallel-size`、`--max-model-len`、`--gpu-memory-utilization`、`--max-num-seqs`、`--dry-run`；`--` 之后的参数原样交给引擎。在 SGLang 上，`--max-model-len` 对应 `--context-length`，`--tensor-parallel-size` 对应 `--tp-size`，`--gpu-memory-utilization` 对应 `--mem-fraction-static`，`--max-num-seqs` 对应 `--max-running-requests`。权重标 `unreleased` 又没给 `--model-path` 时会警告 |
| `check NAME` | 请求 `GET {base-url}/models`（默认 `http://127.0.0.1:8000/v1`）；期望的模型名在就打印 `OK`、退出码 0，否则打印 `FAIL`、退出码 1 |

## 环境变量

| 变量 | 作用 |
|---|---|
| `HILLM_CONFIG_DIR` | 额外的配置目录，分隔符同 `PATH`；排在所有 `--config-dir` 之后读，同名时它的条目生效 |
| `HILLM_ENGINE` | 没给 `--engine` 时 `serve` 用的引擎（`vllm` 或 `sglang`；默认 `vllm`） |
| `HILLM_API_KEY` | `serve` 把它作为 `--api-key` 传给引擎（打印的命令里打码）；`check` 把它作为 bearer token 发送 |

## Python API

### `hillm.registry`

| 名称 | 是什么 |
|---|---|
| `ModelEntry` | 一个 checkpoint（pydantic 模型，未知字段报错）。字段见[注册表格式](registry.zh-CN.md)；`default_chat_template_kwargs()` 把 `thinking` 作为 `enable_thinking` 并进 `chat_template_kwargs` |
| `Weights`、`VLLMConfig`、`SGLangConfig` | 条目里的 `weights`、`vllm`、`sglang` 三节；`entry.engines()` 列出它有参数的引擎 |
| `load_entry(path)` | 读一个 YAML 并校验 |
| `load_registry(extra_dirs=None)` | 所有内置条目加上 `extra_dirs` 里的 `*.yaml`，返回 `{name: ModelEntry}`；同名的后读的覆盖先读的 |
| `get_entry(name, extra_dirs=None)` | 取一个条目；不存在时抛 `KeyError`，列出已知名称 |
| `resolve_template(template)` | chat template 的路径：已存在的路径原样返回，否则找 `hillm/templates/` 里的文件 |

### `hillm.launcher`

| 名称 | 是什么 |
|---|---|
| `ServeOptions` | 单次启动的取值：`host`、`port`、`model_path`、`served_model_name`、`tensor_parallel_size`、`max_model_len`、`gpu_memory_utilization`、`max_num_seqs`、`api_key`、`extra_args`。设了值的覆盖条目里的 |
| `build_command(entry, opts, vllm_bin="vllm")` | `vllm serve` 的参数列表。纯函数：不读环境变量，也不启动任何东西 |
| `format_command(cmd, redact_api_key=True)` | 把命令拼成一行 shell 转义过的字符串，密钥换成 `***` |
| `exec_vllm(cmd)` | 用 `cmd` 替换当前进程；vLLM 不在 `PATH` 上时抛 `FileNotFoundError` |

### `hillm.engines`

| 名称 | 是什么 |
|---|---|
| `resolve_engine(name)` | 先用 `name`，其次 `HILLM_ENGINE`，默认 `"vllm"`；未知引擎抛 `ValueError` |
| `build_engine_command(entry, opts, engine)` | 所选引擎的命令；vLLM 时与 `build_command` 的结果相同 |
| `build_sglang_command(entry, opts, sglang_bin="sglang")` | 从条目的 `sglang:` 一节拼出 `sglang serve` 参数列表。纯函数；条目没有这一节时抛 `ValueError` |
| `exec_engine(cmd, engine)` | 用 `cmd` 替换当前进程；引擎不在 `PATH` 上时抛 `FileNotFoundError` 并给出安装提示 |

```python
from hillm.registry import get_entry
from hillm.launcher import ServeOptions, build_command, format_command

entry = get_entry("pyrua-lean-coder-4b")
print(format_command(build_command(entry, ServeOptions(port=8001, max_model_len=32768))))
```
