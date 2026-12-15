# 入门

[English](./getting_started.md) | **简体中文**

## 安装

```bash
pip install hillm                    # 只装注册表 + CLI（不需要 GPU）
pip install 'hillm[serve]'           # 在 serving 机器上加装 vLLM
pip install 'hillm[serve-sglang]'    # 或装 SGLang，给有 SGLang 参数的条目用
```

要改 hiLLM 本身时用源码安装：克隆仓库后 `pip install -e '.[dev]'`（见
[CONTRIBUTING](https://github.com/humanoidintelligence/hiLLM/blob/main/CONTRIBUTING.md)）。

vLLM 依赖重、自带固定版本的 torch，建议在 GPU 机器上单独建环境装。`hillm list`、`hillm show`、
`hillm serve --dry-run` 不装 vLLM 也能用。

## 查看已注册的模型

```bash
hillm list
hillm show pyrua-lean-coder-4b
```

`hillm list` 列出每个 checkpoint 的 family、输出契约（`tool_call`、`code`、`xml_tool_call`）、
权重状态（`released` / `unreleased`）、它有参数的引擎，以及它对应训练的 hiAgent recipe。

## 起端点

```bash
hillm serve pyrua-lean-coder-4b --port 8000 --dry-run   # 只打印 vllm 命令
hillm serve pyrua-lean-coder-4b --port 8000             # exec vllm serve
```

`hillm serve` 根据注册表项拼出 `vllm serve` 命令（tool-call parser、reasoning parser、chat template、
thinking 默认值、上下文长度、张量并行数、图像数上限），然后用 vLLM 替换当前进程。它不做进程守护，
也不负责重启。

要改用 SGLang，加 `--engine sglang`（或设 `HILLM_ENGINE=sglang`）。只有带核对过的 `sglang:` 一节的条目
支持；`hillm list` 的 ENGINES 列会列出来。两个引擎的端点和客户端请求一样。

```bash
hillm serve pyrua-lean-coder-4b --engine sglang --port 30000 --dry-run
```

选项：

| 选项 | 含义 |
|---|---|
| `--model-path DIR` | 用本地权重代替 Hugging Face repo id。权重为 `unreleased` 的条目必须给。 |
| `--port`、`--host` | 监听地址（默认 `0.0.0.0:8000`）。 |
| `--served-model-name` | 端点上的模型名（默认用注册表名）。 |
| `--tensor-parallel-size`、`--max-model-len`、`--gpu-memory-utilization`、`--max-num-seqs` | 按本机覆盖条目里的值。 |
| `--engine vllm\|sglang` | 启动哪个引擎（默认 `vllm`，或取 `HILLM_ENGINE`）。 |
| `--dry-run` | 打印命令后退出。 |
| `-- ARGS...` | `--` 之后的参数原样传给引擎。 |

如果 vLLM 启动时报 `nvcc fatal: Unknown option '--compress-mode=size'`，说明系统 CUDA toolkit 太旧，
编不了 FlashInfer 的 JIT 核。设 `VLLM_USE_FLASHINFER_SAMPLER=0`，或装新版 CUDA toolkit。

设置 `HILLM_API_KEY` 可要求 bearer token：它作为 `--api-key` 传给引擎，打印命令时会被打码。

## 检查运行中的端点

```bash
hillm check pyrua-lean-coder-4b --base-url http://127.0.0.1:8000/v1
```

调用 `GET /v1/models`，若没有预期的模型名则失败。

## 从 hiAgent 连接

端点是原味 OpenAI。把 hiAgent 的 `api` backend（或任意 OpenAI 客户端）指到 `http://HOST:PORT/v1`，
模型名用注册表名，recipe 选 `hillm list` 里列的那个。recipe 只适配它训练时对应的 checkpoint，
把 recipe 指到别的模型的端点通常会得到解析不了的输出。

## 加自己的配置

`--config-dir DIR`（可重复）或 `HILLM_CONFIG_DIR`（按路径分隔符分隔）会在内置配置之上再加载
`*.yaml`；同名条目覆盖内置条目。本机相关的值（本地权重路径、端口）放这里，不要放进包里。
见[注册表格式](./registry.zh-CN.md)。
