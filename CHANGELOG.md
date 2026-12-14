# Changelog

User-facing changes in each hiLLM release, newest first. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Before 0.1.0, any
release may change the registry schema or the CLI incompatibly; such changes are
listed under "Removed" or "Changed" and marked **breaking**.

## [0.0.1] - 2026-12-14

### Added

- Registry: one YAML per checkpoint in `src/hillm/configs/` (schema
  `hillm.registry.ModelEntry`), with the vLLM flags each checkpoint needs
  (tool-call parser, reasoning parser, chat template, thinking default, context
  length, tensor parallel size, image limit) and the hiAgent recipe it was
  trained for. 14 checkpoints in 8 families: RoboCoder, HexaModel,
  PyRUA-Lean-Coder, CaP-RL, CaPtain, SenseNova-RoboRSI, Fast-RUA (6
  checkpoints) and ETA0 (2 checkpoints).
- CLI: `hillm list`, `hillm show NAME`, `hillm serve NAME [--dry-run] [-- vllm args]`
  (builds the `vllm serve` command and replaces itself with vLLM) and
  `hillm check NAME --base-url URL` (probes `GET /v1/models`).
  `--config-dir` / `HILLM_CONFIG_DIR` add host-specific entries;
  `HILLM_API_KEY` is passed as `--api-key` and redacted when printed.
- SGLang as a second serving engine: `hillm serve NAME --engine sglang` (or
  `HILLM_ENGINE=sglang`) builds a `sglang serve` command from the entry's
  optional `sglang:` block; vLLM stays the default and its commands are
  unchanged. Flags are not translated between engines, so only entries with a
  checked `sglang:` block can use it (for now `pyrua-lean-coder-4b`, from
  upstream's own SGLang command). `hillm list` gains an ENGINES column, and
  `pip install 'hillm[serve-sglang]'` installs SGLang.
- `max_num_seqs` (vLLM `--max-num-seqs`, SGLang `max_running_requests`) in the registry and
  `hillm serve --max-num-seqs`, for hybrid models that run out of Mamba cache blocks at
  vLLM's default of 256 concurrent sequences on a 24 GB GPU.
- `examples/`: a host-specific config loaded with `--config-dir`, and a
  stdlib-only client that sends one tool-call request.
- Docs: getting started, architecture, registry format, API reference, adding
  a model, and one page per model family, in English and Chinese.

[0.0.1]: https://github.com/humanoidintelligence/hiLLM/releases/tag/v0.0.1
