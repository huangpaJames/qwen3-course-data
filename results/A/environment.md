# A01：M1 本机环境与试跑记录

| 项目 | 环境 |
| --- | --- |
| 操作系统 | Windows 11，10.0.26300 |
| 处理器 | Intel Core i7-13650HX，14 核 20 线程 |
| 内存 | 16 GiB |
| 显卡及驱动 | NVIDIA GeForce RTX 4060 Laptop GPU，8188 MiB，驱动 566.07 |
| 软件基线 | llama.cpp b13361，提交 `96ffc6887ffc1661383339799b5ec9133230cc09` |
| CPU 构建 | MSVC 19.44.35223，Release，GGML_CUDA=OFF |
| CUDA 验证 | 本机 CUDA Toolkit 13.0.88 能构建但初始化失败；成功试跑使用官方 b13361 Windows x64 CUDA 12.4 程序及配套运行库，不改系统驱动和全局配置 |
| 模型 | Qwen3-1.7B Q8_0 GGUF；SHA-256：`061b54daade076b5d3362dac252678d17da8c68f07560be70818cace6590cb1a` |

| 运行 | 结论 | 证据 |
| --- | --- | --- |
| A01-001 | CPU 试跑成功。首次调试与编译重叠、电源模式未确认，只验证流程。 | [命令与原始记录](../../raw/A01-001/) |
| A01-002 | 本机 CUDA 13 版初始化失败；回退输出不算 GPU 数据，未执行 GPU PG。 | [失败记录](../../raw/A01-002/) |
| A01-003 | CUDA 12.4 版使用 RTX 4060，实际卸载 29/29 层；PP、TG、PG 各 5 个样本。 | [命令、日志和版本校验](../../raw/A01-003/) |

数值汇总见 [performance.csv](performance.csv)。三条均为 `pilot`，不做正式加速比或跨设备比较。成功试跑的可执行文件及运行库校验见 [A01-003/provenance.json](../../raw/A01-003/provenance.json)。从代码仓库的 A 开发分支查看 `scripts/M1.md` 复现实验。
