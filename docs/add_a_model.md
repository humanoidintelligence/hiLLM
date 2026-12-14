# Add a new model

**English** | [简体中文](./add_a_model.zh-CN.md)

1. **Find the upstream serving flags.** Read the checkpoint's serve script or model
   card: the tool-call parser, the reasoning parser, the chat template, whether thinking
   is on, the context length, the tensor parallel size and the image limit. Note the file
   and line for each one; the registry entry cites them in comments.
2. **Check the output contract.** Send the upstream prompt to the upstream server, or
   read the client code, and see where the action comes back: structured `tool_calls`
   (`output: tool_call`, needs a `tool_call_parser`), or code, XML or JSON in
   `message.content` (`code`, `xml_tool_call` or `json_action`, no parser). Set `recipe`
   to the hiAgent agent whose prompt and tools the checkpoint was trained on.
3. **Write the entry** as `src/hillm/configs/<name>.yaml`, starting from one in the
   same family or from the template in [Registry format](registry.md). Name weights by
   Hugging Face repo id; never put a local path, host or key in it.
   `hillm show <name>` validates it and `hillm serve <name> --dry-run` prints the
   command.
4. **Add a test** in `tests/test_configs_*.py` that pins the flags you traced.
5. **Run it once** on a GPU: `hillm serve`, `hillm check`, then one real request
   (`examples/tool_call.py` for a `tool_call` entry). Record the GPU, vLLM version and
   result in the pull request.

To try a checkpoint on your own host without changing the package, put the YAML in a
directory of your own and load it with `--config-dir DIR` (see
[`examples/configs/`](../examples/README.md)).

Before opening a pull request, read [CONTRIBUTING.md](../CONTRIBUTING.md): what each
kind of change needs and how to report what you ran.
