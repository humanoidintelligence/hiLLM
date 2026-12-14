# 添加新模型

[English](./add_a_model.md) | **简体中文**

1. **找到上游的 serving 参数。** 读 checkpoint 的 serve 脚本或模型卡：tool-call parser、reasoning parser、
   chat template、是否开 thinking、上下文长度、张量并行数、图像数上限。每一项记下文件和行号，注册表条目在注释里引用。
2. **确认输出契约。** 用上游的 prompt 请求上游的服务，或者读客户端代码，看动作从哪里回来：结构化的
   `tool_calls`（`output: tool_call`，要设 `tool_call_parser`），还是 `message.content` 里的代码、XML 或 JSON
   （`code`、`xml_tool_call` 或 `json_action`，不设 parser）。`recipe` 填这个 checkpoint 训练时用的那个
   hiAgent agent（prompt 和工具都来自它）。
3. **写条目** `src/hillm/configs/<name>.yaml`，从同家族的条目或[注册表格式](registry.zh-CN.md)里的模板改起。
   权重用 Hugging Face repo id 指定，不写本机路径、主机名或密钥。`hillm show <name>` 校验它，
   `hillm serve <name> --dry-run` 打印命令。
4. **加测试**，在 `tests/test_configs_*.py` 里把你核过的参数固定下来。
5. **在 GPU 上跑一次**：`hillm serve`、`hillm check`，再发一次真实请求（`tool_call` 条目可以用
   `examples/tool_call.py`）。把 GPU、vLLM 版本和结果写进 pull request。

只想在自己的机器上试一个 checkpoint、不改包的话，把 YAML 放进自己的目录，用 `--config-dir DIR` 加载
（见 [`examples/configs/`](../examples/README.md)）。

提 pull request 之前先读 [CONTRIBUTING.md](../CONTRIBUTING.md)：每种改动需要什么，以及怎么报告你跑过的东西。
