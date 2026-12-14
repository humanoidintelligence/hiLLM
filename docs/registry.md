# Registry format

**English** | [简体中文](./registry.zh-CN.md)

Each checkpoint is one YAML file in `src/hillm/configs/`. The schema is
`hillm.registry.ModelEntry`; unknown keys are rejected.

```yaml
name: pyrua-lean-coder-4b        # registry key and default served model name
family: pyrua-lean               # groups checkpoints of one upstream model
description: ...
upstream: https://github.com/...
recipe: pyrua_lean               # hiAgent agent this checkpoint was trained for
output: tool_call                # tool_call | code | xml_tool_call | json_action
modality: text                   # text | vision
weights:
  hf: org/Model-4B               # Hugging Face repo id (null if not published)
  modelscope: null
  revision: null
  status: released               # released | unreleased
  size_gb: 8
thinking: false                  # default enable_thinking chat-template kwarg; omit = template default
chat_template_kwargs: {}         # other default chat-template kwargs
vllm:
  tool_call_parser: qwen3_xml    # --tool-call-parser
  enable_auto_tool_choice: true  # --enable-auto-tool-choice
  reasoning_parser: null         # --reasoning-parser
  chat_template: null            # null = checkpoint's own; "x.jinja" = hillm/templates/x.jinja; else a path
  max_model_len: 32768
  tensor_parallel_size: 1
  gpu_memory_utilization: null
  max_num_seqs: null             # --max-num-seqs; vLLM default 256
  dtype: null
  trust_remote_code: false
  limit_mm_per_prompt: null      # e.g. {image: 4} for vision models
  extra_args: []                 # passed to vllm verbatim
sglang:                          # optional; omit = not served on SGLang
  tool_call_parser: qwen3_coder  # --tool-call-parser (SGLang's names, e.g. qwen3_coder, hermes)
  reasoning_parser: qwen3        # --reasoning-parser
  chat_template: null            # same rules as vllm.chat_template
  context_length: 32768          # --context-length
  tp_size: 1                     # --tp-size
  mem_fraction_static: null      # --mem-fraction-static (weights + KV cache share)
  max_running_requests: null     # --max-running-requests (vLLM's max_num_seqs)
  dtype: null
  trust_remote_code: false
  limit_mm_data_per_request: null  # e.g. {image: 4}
  extra_args: []                 # passed to sglang verbatim
notes: ...
```

The `sglang:` block is written out, not derived from `vllm:`. The engines name the same
parser differently (vLLM's `qwen3_xml` is SGLang's `qwen3_coder`), SGLang has no
`--enable-auto-tool-choice`, and `--gpu-memory-utilization` (vLLM, whole GPU) is not the
same knob as `--mem-fraction-static` (SGLang, weights plus KV cache). Add the block only
after checking the flags against the upstream serve script or SGLang's own arguments.
`hillm serve NAME --engine sglang` on an entry without it is an error.

`max_num_seqs` caps concurrent sequences. Hybrid models such as Qwen3.5 need one Mamba
cache block per sequence, and on a 24 GB GPU vLLM's default of 256 can exceed the blocks
left after the weights, so the server fails at startup. Lower it in a host override
(`--config-dir`) or with `hillm serve NAME --max-num-seqs 16`.

## Output contracts

| `output` | What the endpoint returns | Server-side parsing |
|---|---|---|
| `tool_call` | Structured `tool_calls` in the OpenAI response | The engine's `--tool-call-parser` |
| `code` | Code in `message.content` | none; the recipe extracts it |
| `xml_tool_call` | XML tool calls in `message.content` | none; the recipe (harness) parses it |
| `json_action` | One JSON action object in `message.content` | none; the recipe (harness) parses it |

## Unreleased weights

Entries with `weights.status: unreleased` are written ahead of the upstream release.
`hillm serve` warns and needs `--model-path` until a repo id is filled in.
