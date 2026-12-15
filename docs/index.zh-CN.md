# hiLLM：面向机器人 Agent 的统一 LLM 服务层

[English](./index.md) | **简体中文** · [GitHub](https://github.com/humanoidintelligence/hiLLM) · [更新日志](../CHANGELOG.zh-CN.md) · [PyPI](https://pypi.org/project/hillm/)

hiLLM 为机器人 LLM agent 提供 serving：这类模型输入机器人观测，输出代码或工具调用，而不是
数值动作块。每个 checkpoint 在注册表里有一项，记录它的 serving 参数（tool-call parser、chat template、
thinking 默认值、上下文长度、图像数上限）。`hillm serve NAME` 把这一项起成原味 OpenAI 兼容端点，默认用 vLLM，加 `--engine sglang` 用 SGLang。

| 想做什么 | 看哪里 |
|---|---|
| 安装、列出 checkpoint、启动和检查端点 | [入门](./getting_started.zh-CN.md) |
| 查看所有已注册的 checkpoint、对应 recipe 和 serving 说明 | [模型](./models/README.zh-CN.md) |
| 了解注册表、launcher 和输出契约 | [架构](./architecture.zh-CN.md) |
| 写或覆盖一个注册表条目 | [注册表格式](./registry.zh-CN.md) |
| 查端点、CLI 和 Python API | [API 参考](./api.zh-CN.md) |
| 添加一个 checkpoint | [添加新模型](./add_a_model.zh-CN.md)、[贡献指南](../CONTRIBUTING.md) |

hiLLM 不跑 agent loop，也不跑 harness。驱动模型的 recipe（prompt、工具、输出解析、ETA0 的 harness）
在 [hiAgent](https://github.com/humanoidintelligence/hiAgent) 里，hiAgent 通过通用 `api` backend
连接端点。
