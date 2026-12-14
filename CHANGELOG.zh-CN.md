# 更新日志

每个 hiLLM 版本用户看得到的变化，新的在上面。格式参照
[Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)。0.1.0 之前任何版本都可能有不兼容的注册表 schema 或 CLI 改动，
这类改动列在"移除"或"变更"下，并标 **不兼容**。

## [0.0.1] - 2026-12-14

### 新增

- 注册表：`src/hillm/configs/` 里每个 checkpoint 一个 YAML（schema 是 `hillm.registry.ModelEntry`），
  写明它需要的 vLLM 参数（tool-call parser、reasoning parser、chat template、thinking 默认值、上下文长度、
  张量并行数、图像数上限）和它训练时对应的 hiAgent recipe。共 8 个家族 14 个 checkpoint：RoboCoder、
  HexaModel、PyRUA-Lean-Coder、CaP-RL、CaPtain、SenseNova-RoboRSI、Fast-RUA（6 个）和 ETA0（2 个）。
- CLI：`hillm list`、`hillm show NAME`、`hillm serve NAME [--dry-run] [-- vllm 参数]`（拼出
  `vllm serve` 命令后把自己换成 vLLM）和 `hillm check NAME --base-url URL`（探 `GET /v1/models`）。
  `--config-dir` / `HILLM_CONFIG_DIR` 叠加本机配置；`HILLM_API_KEY` 作为 `--api-key` 传给 vLLM，打印时打码。
- 第二个 serving 引擎 SGLang：`hillm serve NAME --engine sglang`（或 `HILLM_ENGINE=sglang`）从条目里
  可选的 `sglang:` 一节拼出 `sglang serve` 命令；默认仍是 vLLM，vLLM 命令不变。参数不在引擎之间换算，
  只有带核对过的 `sglang:` 一节的条目能用（目前是 `pyrua-lean-coder-4b`，取自上游自己的 SGLang 命令）。
  `hillm list` 多了 ENGINES 列；`pip install 'hillm[serve-sglang]'` 装 SGLang。
- 注册表加 `max_num_seqs`（vLLM `--max-num-seqs`，SGLang `max_running_requests`），`hillm serve` 加
  `--max-num-seqs`：混合架构模型在 24 GB 卡上用 vLLM 默认的 256 并发会超出 Mamba cache 块数。
- `examples/`：一份用 `--config-dir` 加载的本机配置，和一个只用标准库、发一次工具调用请求的客户端。
- 文档：入门、架构、注册表格式、API 参考、添加新模型，以及每个模型家族一页，中英两份。

[0.0.1]: https://github.com/humanoidintelligence/hiLLM/releases/tag/v0.0.1
