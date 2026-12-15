# 👋 hiLLM：面向机器人 Agent 的统一 LLM 服务层

<div align="center">

**作者：**[人形智能小组](https://humanoidintelligence.github.io)

[OpenMOSS](https://openmoss.ai) / [上海创智学院](https://www.sii.edu.cn/) / [复旦大学](https://www.fudan.edu.cn/)

[English](./README.md) | **简体中文** · **文档：** [模型](docs/models/README.zh-CN.md) · [入门](docs/getting_started.zh-CN.md) · [架构](docs/architecture.zh-CN.md) · [注册表格式](docs/registry.zh-CN.md) · [API 参考](docs/api.zh-CN.md) · [更新日志](CHANGELOG.zh-CN.md) · [贡献指南](CONTRIBUTING.md) · [PyPI](https://pypi.org/project/hillm/)

**配套项目：** [hiRobot](https://github.com/humanoidintelligence/hiRobot) · [hiWBC](https://github.com/humanoidintelligence/hiWBC) · [hiVLA](https://github.com/humanoidintelligence/hiVLA) · [hiTool](https://github.com/humanoidintelligence/hiTool) · [hiAgent](https://github.com/humanoidintelligence/hiAgent) · [hiUI](https://github.com/humanoidintelligence/hiUI)

<!-- models-gallery:start -->

<table>
<tr><td align="center"><a href="docs/models/cap-rl.zh-CN.md"><img src="assets/models/cap-rl.png" width="120" alt="CaP-RL"></a><br><sub>CaP-RL</sub></td><td align="center"><a href="docs/models/eta0.zh-CN.md"><img src="assets/models/eta0.png" width="120" alt="ETA0"></a><br><sub>ETA0</sub></td><td align="center"><a href="docs/models/robocoder.zh-CN.md"><img src="assets/models/robocoder.png" width="120" alt="RoboCoder"></a><br><sub>RoboCoder</sub></td><td align="center"><a href="docs/models/pyrua-lean-coder.zh-CN.md"><img src="assets/models/pyrua-lean-coder.png" width="120" alt="PyRUA-Lean-Coder"></a><br><sub>PyRUA-Lean-Coder</sub></td></tr>
<tr><td align="center"><a href="docs/models/roborsi.zh-CN.md"><img src="assets/models/roborsi.png" width="120" alt="SenseNova-RoboRSI"></a><br><sub>SenseNova-RoboRSI</sub></td><td align="center"><a href="docs/models/hexamodel.zh-CN.md"><img src="assets/models/hexamodel.png" width="120" alt="HexaModel"></a><br><sub>HexaModel</sub></td><td align="center"><a href="docs/models/fast-rua.zh-CN.md"><img src="assets/models/fast-rua.png" width="120" alt="Fast-RUA"></a><br><sub>Fast-RUA</sub></td><td align="center"><a href="docs/models/README.zh-CN.md"><img src="assets/models/more.png" width="120" alt="查看全部 →"></a><br><sub>查看全部 →</sub></td></tr>
</table>

<!-- models-gallery:end -->

</div>

<!-- toc -->

<details>
<summary><b>目录</b></summary>

- [简介](#简介)
- [架构](#架构)
- [统一接口](#统一接口)
- [支持的模型](#支持的模型)
- [仓库结构](#仓库结构)
- [快速开始](#快速开始)
- [下一步](#下一步)
- [联系方式](#联系方式)
- [引用](#引用)
- [许可证](#许可证)

</details>

<!-- /toc -->

## 简介

hiLLM 为**机器人 LLM agent** 提供 serving：这类模型输入机器人观测，输出**代码或工具调用**，而不是数值动作块。
每个模型都跑在一个标准的 **OpenAI 兼容 chat/tool-call 端点**后面。

- **每个 checkpoint 一个注册表条目**：checkpoint 训练时用的 serving 参数（tool-call parser、reasoning parser、
  chat template、thinking 默认值、上下文长度、图像数上限）写在一个 YAML 里，每一项都对到上游的 serve 脚本，
  不用再手抄。
- **原味 OpenAI 端点**：`hillm serve NAME` 用这些参数启动 [vLLM](https://github.com/vllm-project/vllm)；
  条目有核对过的 `sglang:` 一节时，加 `--engine sglang` 改用 [SGLang](https://github.com/sgl-project/sglang)。
  hiLLM 不写 serving 代码，任何 OpenAI 客户端都能连。
- **和 recipe 配对**：每个条目写明 checkpoint 训练时对应的 [hiAgent](https://github.com/humanoidintelligence/hiAgent)
  agent，以及动作从哪里回来（`tool_calls` 还是 `message.content`），因为这些模型不是可以互换的通用 chat 模型。
- **按输出契约分工**：[hiVLA](https://github.com/humanoidintelligence/hiVLA) serve 数值动作块；hiLLM serve
  输出代码或工具调用的模型，不管输入是什么模态。Fast-RUA 输入图像、输出代码，所以在这里；show-harness 和 pear
  由客户端把文本转成动作块，留在 hiVLA。

> [!WARNING]
> **状态：早期开发。** 注册表 schema 和 CLI 都可能改动。
>
> **真机安全。** 这些模型返回的代码和工具调用经 hiAgent 和 hiRobot 到达机器人，软件控制下的机器人可能伤人，
> 也可能损坏自己。上真机之前，先读 hiRobot 对应机器人的[设置指南](https://github.com/humanoidintelligence/hiRobot/tree/main/docs/setup)。
> 先在仿真里调通，急停放在手边。

## 架构

![hiLLM 架构图。左边虚线框里是 hiLLM：注册表（随包发布的 src/hillm/configs/<name>.yaml，加上 --config-dir 或 HILLM_CONFIG_DIR 给的本机条目，同名覆盖内置）经 load_registry 变成每个 checkpoint 一个校验过的 ModelEntry：weights、recipe、output、modality，以及每个 serving 引擎一节参数 vllm: 和 sglang:（tool_call_parser、reasoning_parser、chat_template、thinking、extra_args，外加上下文长度、TP、显存和图像数上限，用各引擎自己的参数名）；某一节只在参数核对过之后才加。下面是 hillm CLI（list、show、serve NAME 加 --engine vllm 或 sglang、check），它驱动 launcher：按引擎拼命令、format_command、exec_engine，打印引擎命令（API key 打码）后把自己的进程换成该引擎。右边是 serving 引擎，上游、独立进程，每次启动只跑一个：vllm serve（默认，参数来自 vllm: 一节）或 sglang serve（--engine sglang，参数来自 sglang: 一节），加载 checkpoint（Hugging Face repo id 或本地权重），提供 OpenAI 兼容端点 POST /v1/chat/completions 和 GET /v1/models，动作以结构化 tool_calls 或在 message.content 里返回；hillm check 探测 /v1/models。端点下方经 HTTP 连着 hiAgent（它的 recipe：prompt、工具、输出解析、harness 循环，通过 api backend 连接，再经 hiRobot 在机器人上执行）和任意 OpenAI 客户端。左下是 hi 系列按输出契约而不是输入模态的分工：hiVLA 出数值动作块（predict_actions；π₀.₅、GR00T、show-harness、pear），hiLLM 出 OpenAI chat 和工具调用（RoboCoder、PyRUA-Lean-Coder、ETA0，以及输入图像、输出代码的 Fast-RUA）；条目的 output 字段为 tool_call（引擎的 tool-call parser 解析），或 code、xml_tool_call、json_action（在 message.content 里，客户端解析）。](assets/architecture.png)

注册表把 checkpoint 名变成校验过的 `ModelEntry`，launcher 把条目拼成 `vllm serve` 命令（`--engine sglang` 时是 `sglang serve`）并把自己换成该引擎，
剩下的（prompt、工具、输出解析、harness）由客户端的 recipe 负责。各步骤和输出契约见[架构](docs/architecture.zh-CN.md)。

## 统一接口

每个 checkpoint 起法相同、连法相同；换模型只换名字。

| 部件 | 是什么 |
|---|---|
| [`hillm serve NAME`](docs/api.zh-CN.md#cli) | 用条目里的参数启动 vLLM（默认）或 SGLang（`--engine sglang`）；`--dry-run` 打印命令，`-- ARGS` 把更多参数交给引擎 |
| [端点](docs/api.zh-CN.md#端点) | 引擎自带的 `POST /v1/chat/completions` 和 `GET /v1/models`，不加别的；两个引擎一样 |
| [`hillm list` / `show` / `check`](docs/api.zh-CN.md#cli) | 列出条目、打印一个条目、探一个运行中的端点 |
| [注册表条目](docs/registry.zh-CN.md) | 每个 checkpoint 一个 YAML；`--config-dir` 叠加本机条目 |
| [`hillm.launcher.build_command`](docs/api.zh-CN.md#hillmlauncher) | 在 Python 里拼出同样的命令，不启动任何东西 |

## 支持的模型

| 家族 | Checkpoint | 输出 | hiAgent recipe | 权重 |
|---|---|---|---|---|
| [RoboCoder](docs/models/robocoder.zh-CN.md) | `robocoder-27b` | 工具调用 | `roboharness` | 已放出 |
| [HexaModel](docs/models/hexamodel.zh-CN.md) | `hexamodel-27b` | 工具调用 | `hexashell` | 尚未放出 |
| [PyRUA-Lean-Coder](docs/models/pyrua-lean-coder.zh-CN.md) | `pyrua-lean-coder-4b` | 工具调用 | `pyrua_lean` | 已放出 |
| [CaP-RL](docs/models/cap-rl.zh-CN.md) | `cap-rl` | content 中的代码 | `cap_x` | 尚未放出 |
| [CaPtain](docs/models/captain.zh-CN.md) | `captain-4b` | 工具调用 | 暂无 | 已放出 |
| [SenseNova-RoboRSI](docs/models/roborsi.zh-CN.md) | `sensenova-roborsi-27b` | 工具调用 | `roborsi` | 已放出 |
| [Fast-RUA](docs/models/fast-rua.zh-CN.md) | 4B / 9B / 27B SFT、27B RL、27B Real、Qwen4-35B-A3B SFT | 工具调用 | `fast_rua` | 已放出 |
| [ETA0](docs/models/eta0.zh-CN.md) | `eta0-preview-27b`、`eta0-preview-27b-1204` | content 中的 JSON / `<action>` XML | `eta0` | 已放出 |

`pyrua-lean-coder-4b` 已在一张 RTX 4090 上起过端点，并回答了一次真实的工具调用请求；其余的目前只核对过生成的命令
（详见各模型页）。

## 仓库结构

<details>
<summary><b>展开目录树</b></summary>

```
hiLLM/
├── src/hillm/
│   ├── registry.py      # ModelEntry schema、load_registry、get_entry
│   ├── launcher.py      # build_command（纯函数，vLLM）、format_command、exec_vllm
│   ├── engines.py       # 选引擎；build_sglang_command、exec_engine
│   ├── cli.py           # `hillm list` / `show` / `serve` / `check`
│   ├── configs/         # 每个内置 checkpoint 一个 YAML
│   └── templates/       # 条目可以引用的 chat template
├── tests/               # 每个条目和它拼出的命令；不需要 GPU 或引擎
├── examples/            # 一份 --config-dir 配置和一个只用标准库的工具调用客户端
├── docs/                # 入门、架构、注册表、API、models/
└── assets/              # README 和文档用的图
```

</details>

## 快速开始

```bash
pip install hillm                            # 注册表 + CLI，不需要 GPU
# 源码安装：git clone https://github.com/humanoidintelligence/hiLLM.git && cd hiLLM && pip install -e .
hillm list                                   # 已注册的 checkpoint
hillm serve pyrua-lean-coder-4b --dry-run    # 打印 vllm serve 命令
```

在 GPU 机器上，把 vLLM 装进单独的环境（`pip install 'hillm[serve]'`），然后启动端点、发一次请求。
用 SGLang 时，在另一个环境里装 `pip install 'hillm[serve-sglang]'` 并加 `--engine sglang`；
`hillm list` 会列出哪些条目有 SGLang 参数。

```bash
hillm serve pyrua-lean-coder-4b --host 127.0.0.1 --port 8000
hillm check pyrua-lean-coder-4b --base-url http://127.0.0.1:8000/v1   # 在另一个 shell 里
python examples/tool_call.py --base-url http://127.0.0.1:8000/v1 --model pyrua-lean-coder-4b
```

## 下一步

| 想要 | 看 |
|---|---|
| 装 vLLM、按自己的 GPU 覆盖参数、接 hiAgent | [入门](docs/getting_started.zh-CN.md) |
| 选一个 checkpoint 和它的 recipe | [模型](docs/models/README.zh-CN.md) |
| 写或覆盖一个注册表条目 | [注册表格式](docs/registry.zh-CN.md) |
| 查端点、CLI 和 Python API | [API 参考](docs/api.zh-CN.md) |
| 添加一个 checkpoint | [添加新模型](docs/add_a_model.zh-CN.md)、[贡献指南](CONTRIBUTING.md) |

## 联系方式

- [Peng Li](https://artpli.github.io)：pengli.ds [at] gmail.com
- [Xipeng Qiu](https://xpqiu.github.io)：xpqiu [at] fudan.edu.cn

## 引用

如果你在研究中用到了 hiLLM，请引用：

```bibtex
@misc{hillm,
  title  = {hiLLM: A Unified LLM Serving Layer for Robot Agents},
  author = {Li, Peng and Zhang, Yifei and Qiu, Xipeng},
  year   = {2026},
  url    = {https://github.com/humanoidintelligence/hiLLM}
}
```

## 许可证

[Apache License 2.0](LICENSE)。
