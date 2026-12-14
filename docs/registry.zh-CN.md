# 注册表格式

[English](./registry.md) | **简体中文**

每个 checkpoint 对应 `src/hillm/configs/` 下的一个 YAML 文件。schema 是
`hillm.registry.ModelEntry`，出现未知字段会报错。

```yaml
name: pyrua-lean-coder-4b        # 注册表 key，也是默认的 served model name
family: pyrua-lean               # 同一上游模型的 checkpoint 归为一组
description: ...
upstream: https://github.com/...
recipe: pyrua_lean               # 该 checkpoint 训练时对应的 hiAgent agent
output: tool_call                # tool_call | code | xml_tool_call | json_action
modality: text                   # text | vision
weights:
  hf: org/Model-4B               # Hugging Face repo id（未放出则为 null）
  modelscope: null
  revision: null
  status: released               # released | unreleased
  size_gb: 8
thinking: false                  # chat template 的默认 enable_thinking；不写 = 用模板默认值
chat_template_kwargs: {}         # 其他默认 chat template 参数
vllm:
  tool_call_parser: qwen3_xml    # --tool-call-parser
  enable_auto_tool_choice: true  # --enable-auto-tool-choice
  reasoning_parser: null         # --reasoning-parser
  chat_template: null            # null = 用 checkpoint 自带的；"x.jinja" = hillm/templates/x.jinja；否则按路径
  max_model_len: 32768
  tensor_parallel_size: 1
  gpu_memory_utilization: null
  max_num_seqs: null             # --max-num-seqs; vLLM default 256
  dtype: null
  trust_remote_code: false
  limit_mm_per_prompt: null      # 视觉模型如 {image: 4}
  extra_args: []                 # 原样传给 vllm
sglang:                          # 可选；不写 = 不在 SGLang 上跑
  tool_call_parser: qwen3_coder  # --tool-call-parser（用 SGLang 的名字，如 qwen3_coder、hermes）
  reasoning_parser: qwen3        # --reasoning-parser
  chat_template: null            # 规则同 vllm.chat_template
  context_length: 32768          # --context-length
  tp_size: 1                     # --tp-size
  mem_fraction_static: null      # --mem-fraction-static（权重 + KV cache 占的比例）
  max_running_requests: null     # --max-running-requests（对应 vLLM 的 max_num_seqs）
  dtype: null
  trust_remote_code: false
  limit_mm_data_per_request: null  # 如 {image: 4}
  extra_args: []                 # 原样传给 sglang
notes: ...
```

`sglang:` 一节要单独写，不从 `vllm:` 推出来。两个引擎对同一个 parser 叫法不同（vLLM 的 `qwen3_xml`
在 SGLang 里叫 `qwen3_coder`），SGLang 没有 `--enable-auto-tool-choice`，而 `--gpu-memory-utilization`
（vLLM，整张卡）和 `--mem-fraction-static`（SGLang，权重加 KV cache）也不是同一个旋钮。先对照上游的
serve 脚本或 SGLang 自己的参数核对，再加这一节。条目没有这一节时，`hillm serve NAME --engine sglang` 报错。

`max_num_seqs` 限制并发序列数。Qwen3.5 这类混合架构每个序列要占一个 Mamba cache 块，24 GB 显卡上放下权重后
剩的块数可能少于 vLLM 默认的 256，服务起不来。可在本机覆盖配置（`--config-dir`）里调低，或用
`hillm serve NAME --max-num-seqs 16`。

## 输出契约

| `output` | 端点返回什么 | 服务端解析 |
|---|---|---|
| `tool_call` | OpenAI 响应里的结构化 `tool_calls` | 引擎的 `--tool-call-parser` |
| `code` | `message.content` 里的代码 | 无，由 recipe 提取 |
| `xml_tool_call` | `message.content` 里的 XML 工具调用 | 无，由 recipe（harness）解析 |
| `json_action` | `message.content` 里的单个 JSON 动作对象 | 无，由 recipe（harness）解析 |

## 未放出的权重

`weights.status: unreleased` 的条目是在上游放权重前写好的。`hillm serve` 会给出警告，
在填上 repo id 之前需要传 `--model-path`。
