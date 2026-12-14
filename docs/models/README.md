# Models

**English** | [简体中文](./README.zh-CN.md)

Every checkpoint in the hiLLM registry. Each page lists the flags `hillm serve` passes to vLLM; the YAML in `src/hillm/configs/` is the source.

| Family | Name | Weights | Output | hiAgent recipe |
|---|---|---|---|---|
| [CaP-RL](./cap-rl.md) | `cap-rl` | unreleased | `code` | `cap_x` |
| [ETA0](./eta0.md) | `eta0-preview-27b` | [`OpenMOSS-Team/ETA0-preview-27B`](https://huggingface.co/OpenMOSS-Team/ETA0-preview-27B) | `json_action` | `eta0` |
| [ETA0](./eta0.md) | `eta0-preview-27b-1204` | [`OpenMOSS-Team/ETA0-preview-27B-1204`](https://huggingface.co/OpenMOSS-Team/ETA0-preview-27B-1204) | `xml_tool_call` | `eta0` |
| [RoboCoder](./robocoder.md) | `robocoder-27b` | [`BinceQu/robocoder-27b`](https://huggingface.co/BinceQu/robocoder-27b) | `tool_call` | `roboharness` |
| [PyRUA-Lean-Coder](./pyrua-lean-coder.md) | `pyrua-lean-coder-4b` | [`DAGroup-PKU/PyRUA-Lean-Coder-v0.1-4B`](https://huggingface.co/DAGroup-PKU/PyRUA-Lean-Coder-v0.1-4B) | `tool_call` | `pyrua_lean` |
| [SenseNova-RoboRSI](./roborsi.md) | `sensenova-roborsi-27b` | [`sensenova/SenseNova-RoboRSI-27B`](https://huggingface.co/sensenova/SenseNova-RoboRSI-27B) | `tool_call` | `roborsi` |
| [HexaModel](./hexamodel.md) | `hexamodel-27b` | unreleased | `tool_call` | `hexashell` |
| [CaPtain](./captain.md) | `captain-4b` | [`YijiaFan/CaPtain-4B`](https://huggingface.co/YijiaFan/CaPtain-4B) | `tool_call` | (none yet) |
| [Fast-RUA](./fast-rua.md) | `fast-rua-27b-real` | [`Haodong082399/Fast-RUA-27B-Real`](https://huggingface.co/Haodong082399/Fast-RUA-27B-Real) | `tool_call` | `fast_rua` |
| [Fast-RUA](./fast-rua.md) | `fast-rua-27b-rl` | [`Haodong082399/Fast-RUA-27B-RL`](https://huggingface.co/Haodong082399/Fast-RUA-27B-RL) | `tool_call` | `fast_rua` |
| [Fast-RUA](./fast-rua.md) | `fast-rua-27b-sft` | [`Haodong082399/Fast-RUA-27B-SFT`](https://huggingface.co/Haodong082399/Fast-RUA-27B-SFT) | `tool_call` | `fast_rua` |
| [Fast-RUA](./fast-rua.md) | `fast-rua-4b-sft` | [`Haodong082399/Fast-RUA-4B-SFT`](https://huggingface.co/Haodong082399/Fast-RUA-4B-SFT) | `tool_call` | `fast_rua` |
| [Fast-RUA](./fast-rua.md) | `fast-rua-9b-sft` | [`Haodong082399/Fast-RUA-9B-SFT`](https://huggingface.co/Haodong082399/Fast-RUA-9B-SFT) | `tool_call` | `fast_rua` |
| [Fast-RUA](./fast-rua.md) | `fast-rua-qwen4-35b-a3b-sft` | [`zhide730/Fast-RUA-Qwen4-35B-A3B-SFT`](https://huggingface.co/zhide730/Fast-RUA-Qwen4-35B-A3B-SFT) | `tool_call` | `fast_rua` |
