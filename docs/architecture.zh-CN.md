# 架构

[English](./architecture.md) | **简体中文**

hiLLM 是搭在 serving 引擎之上的一张注册表和一个 launcher：默认是 [vLLM](https://github.com/vllm-project/vllm)，
加 `--engine sglang` 是 [SGLang](https://github.com/sgl-project/sglang)。它不写 serving 代码：客户端连的端点就是
引擎自带的 OpenAI 兼容服务，只是按 checkpoint 训练时的参数启动。

![hiLLM 架构图。左边虚线框里是 hiLLM：注册表（随包发布的 src/hillm/configs/<name>.yaml，加上 --config-dir 或 HILLM_CONFIG_DIR 给的本机条目，同名覆盖内置）经 load_registry 变成每个 checkpoint 一个校验过的 ModelEntry：weights、recipe、output、modality，以及每个 serving 引擎一节参数 vllm: 和 sglang:（tool_call_parser、reasoning_parser、chat_template、thinking、extra_args，外加上下文长度、TP、显存和图像数上限，用各引擎自己的参数名）；某一节只在参数核对过之后才加。下面是 hillm CLI（list、show、serve NAME 加 --engine vllm 或 sglang、check），它驱动 launcher：按引擎拼命令、format_command、exec_engine，打印引擎命令（API key 打码）后把自己的进程换成该引擎。右边是 serving 引擎，上游、独立进程，每次启动只跑一个：vllm serve（默认，参数来自 vllm: 一节）或 sglang serve（--engine sglang，参数来自 sglang: 一节），加载 checkpoint（Hugging Face repo id 或本地权重），提供 OpenAI 兼容端点 POST /v1/chat/completions 和 GET /v1/models，动作以结构化 tool_calls 或在 message.content 里返回；hillm check 探测 /v1/models。端点下方经 HTTP 连着 hiAgent（它的 recipe：prompt、工具、输出解析、harness 循环，通过 api backend 连接，再经 hiRobot 在机器人上执行）和任意 OpenAI 客户端。左下是 hi 系列按输出契约而不是输入模态的分工：hiVLA 出数值动作块（predict_actions；π₀.₅、GR00T、show-harness、pear），hiLLM 出 OpenAI chat 和工具调用（RoboCoder、PyRUA-Lean-Coder、ETA0，以及输入图像、输出代码的 Fast-RUA）；条目的 output 字段为 tool_call（引擎的 tool-call parser 解析），或 code、xml_tool_call、json_action（在 message.content 里，客户端解析）。](../assets/architecture.png)

1. **注册表。** 每个 checkpoint 一个 YAML，按 `ModelEntry` 校验（[注册表格式](registry.zh-CN.md)）。
   里面写 Hugging Face repo id、训练时对应的 hiAgent recipe、输出契约，以及每个引擎一节参数
   （`vllm:`，核对过的再加 `sglang:`）：tool-call parser、reasoning parser、chat template、上下文长度、
   张量并行数、图像数上限和其他透传参数。两个引擎的 parser 名和显存参数不同，所以参数不在引擎之间互相换算。
   内置条目随包安装；`--config-dir` 叠加本机条目，同名的覆盖内置的。
2. **launcher。** `build_command(entry, options)` 把一个条目拼成 `vllm serve` 命令行，`build_sglang_command`
   拼成 `sglang serve` 命令行。两者都是纯函数，测试不装引擎也能检查每个条目的命令。`hillm serve` 先选引擎
   （`--engine`，其次 `HILLM_ENGINE`，默认 vLLM），打印命令（`--api-key` 打码），然后把自己的进程换成该引擎。
   它不守护、不重启、不路由。
3. **端点。** 引擎提供 `/v1/chat/completions` 和 `/v1/models`，两个引擎一样，客户端不用改。`hillm check` 探 `/v1/models`，
   看期望的模型名在不在。
4. **客户端。** 驱动模型的 recipe（prompt、工具 schema、输出解析、harness 循环）跑在客户端。
   在 hi 系列里就是 [hiAgent](https://github.com/humanoidintelligence/hiAgent) 的一个 agent，
   通过它的 `api` backend 连上来。

## 输出契约

hi 系列按模型返回什么来分 serving，不按输入模态分。

| 契约 | 由谁 serve | 例子 |
|---|---|---|
| 数值动作块（`predict_actions`） | [hiVLA](https://github.com/humanoidintelligence/hiVLA) | π₀.₅、GR00T；还有 show-harness 和 pear，它们的客户端把文本转成动作块 |
| OpenAI chat / 工具调用 | hiLLM | RoboCoder、PyRUA-Lean-Coder、Fast-RUA（输入图像、输出代码）、ETA0（由 harness 驱动） |

在 hiLLM 内部，条目的 `output` 字段说明动作在回复的哪里：`tool_call`（结构化 `tool_calls`，
由引擎的 `--tool-call-parser` 解析），或者 `code`、`xml_tool_call`、`json_action`
（在 `message.content` 里，由客户端解析）。

## 仓库结构

```
hiLLM/
├── src/hillm/
│   ├── registry.py      # ModelEntry schema、load_registry、get_entry、resolve_template
│   ├── launcher.py      # ServeOptions、build_command（纯函数，vLLM）、format_command、exec_vllm
│   ├── engines.py       # 选引擎；build_sglang_command、exec_engine
│   ├── cli.py           # `hillm list` / `show` / `serve` / `check`
│   ├── configs/         # 每个内置 checkpoint 一个 YAML
│   └── templates/       # 条目可以按文件名引用的 chat template
├── tests/               # 每个条目和它拼出的命令；不需要 GPU 或引擎
├── examples/            # 一份 --config-dir 配置和一个只用标准库的工具调用客户端
├── docs/                # 本文档；docs/models/ 每个家族一页
└── assets/              # README 和文档用的图
```
