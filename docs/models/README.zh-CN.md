# 模型

[English](./README.md) | **简体中文**

描述与备注取自注册表（英文）。hiLLM 注册表里的全部 checkpoint。每页列出 `hillm serve` 传给 vLLM 的参数；以 `src/hillm/configs/` 里的 YAML 为准。

| 家族 | 名称 | 权重 | 输出 | hiAgent recipe |
|---|---|---|---|---|
| [CaP-RL](./cap-rl.zh-CN.md) | `cap-rl` | 未放出 | `code` | `cap_x` |
| [ETA0](./eta0.zh-CN.md) | `eta0-preview-27b` | [`OpenMOSS-Team/ETA0-preview-27B`](https://huggingface.co/OpenMOSS-Team/ETA0-preview-27B) | `json_action` | `eta0` |
| [ETA0](./eta0.zh-CN.md) | `eta0-preview-27b-1204` | [`OpenMOSS-Team/ETA0-preview-27B-1204`](https://huggingface.co/OpenMOSS-Team/ETA0-preview-27B-1204) | `xml_tool_call` | `eta0` |
| [RoboCoder](./robocoder.zh-CN.md) | `robocoder-27b` | [`BinceQu/robocoder-27b`](https://huggingface.co/BinceQu/robocoder-27b) | `tool_call` | `roboharness` |
| [PyRUA-Lean-Coder](./pyrua-lean-coder.zh-CN.md) | `pyrua-lean-coder-4b` | [`DAGroup-PKU/PyRUA-Lean-Coder-v0.1-4B`](https://huggingface.co/DAGroup-PKU/PyRUA-Lean-Coder-v0.1-4B) | `tool_call` | `pyrua_lean` |
| [SenseNova-RoboRSI](./roborsi.zh-CN.md) | `sensenova-roborsi-27b` | [`sensenova/SenseNova-RoboRSI-27B`](https://huggingface.co/sensenova/SenseNova-RoboRSI-27B) | `tool_call` | `roborsi` |
| [HexaModel](./hexamodel.zh-CN.md) | `hexamodel-27b` | 未放出 | `tool_call` | `hexashell` |
| [CaPtain](./captain.zh-CN.md) | `captain-4b` | [`YijiaFan/CaPtain-4B`](https://huggingface.co/YijiaFan/CaPtain-4B) | `tool_call` | （暂无） |
| [Fast-RUA](./fast-rua.zh-CN.md) | `fast-rua-27b-real` | [`Haodong082399/Fast-RUA-27B-Real`](https://huggingface.co/Haodong082399/Fast-RUA-27B-Real) | `tool_call` | `fast_rua` |
| [Fast-RUA](./fast-rua.zh-CN.md) | `fast-rua-27b-rl` | [`Haodong082399/Fast-RUA-27B-RL`](https://huggingface.co/Haodong082399/Fast-RUA-27B-RL) | `tool_call` | `fast_rua` |
| [Fast-RUA](./fast-rua.zh-CN.md) | `fast-rua-27b-sft` | [`Haodong082399/Fast-RUA-27B-SFT`](https://huggingface.co/Haodong082399/Fast-RUA-27B-SFT) | `tool_call` | `fast_rua` |
| [Fast-RUA](./fast-rua.zh-CN.md) | `fast-rua-4b-sft` | [`Haodong082399/Fast-RUA-4B-SFT`](https://huggingface.co/Haodong082399/Fast-RUA-4B-SFT) | `tool_call` | `fast_rua` |
| [Fast-RUA](./fast-rua.zh-CN.md) | `fast-rua-9b-sft` | [`Haodong082399/Fast-RUA-9B-SFT`](https://huggingface.co/Haodong082399/Fast-RUA-9B-SFT) | `tool_call` | `fast_rua` |
| [Fast-RUA](./fast-rua.zh-CN.md) | `fast-rua-qwen4-35b-a3b-sft` | [`zhide730/Fast-RUA-Qwen4-35B-A3B-SFT`](https://huggingface.co/zhide730/Fast-RUA-Qwen4-35B-A3B-SFT) | `tool_call` | `fast_rua` |
