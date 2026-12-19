# B01 量化与微批实验核验记录

2026-12-19 核验 2026-12-17 的历史实验。仅用于 B01 同机性能比较。缺少团队批准的人写中文语料及共同权重验证时，不能由本包推断质量损失或用于 M4 质量约束。历史表 phase 列的 formal 指当日性能测试阶段。

## 证据来源

[代码与复现说明](https://github.com/huangpaJames/llama.cpp/blob/aea5ed464612be558a18d827cbe7b6340f413701/README-B.md) · [PR #2](https://github.com/huangpaJames/llama.cpp/pull/2) · [历史目录](https://github.com/huangpaJames/llama.cpp/tree/e74adfcf6717e9903753aa25c2944c729206bb05/results/B)

history/results/B 下三件文件与历史提交 e74adfcf6717e9903753aa25c2944c729206bb05 及 feat/quant 核验头 aea5ed464612be558a18d827cbe7b6340f413701 对应 Git 内容逐字节一致。原有相对路径保留，未改写日志。解压 B01-raw.zip 后通过 raw/运行号/ 定位命令、JSON、stderr、监控及退出码。环境和工具信息在压缩包内 results/B/。audit.csv 逐行记录核验结果。SHA256.csv 覆盖除自身外的交付文件。

## 模型来源与实物

[Qwen3-1.7B 固定版本](https://huggingface.co/Qwen/Qwen3-1.7B/tree/70d244cc86ccca08cf5af4e1e306ecf908b1ad5e)。F16 转换自原始权重，Q8_0、Q4_K_M 从 F16 量化。B01 原件、隔离副本与历史清单一致。

|档位|文件|字节数|SHA256|
|---|---|---:|---|
|Q4_K_M|q4.gguf|1282445376|abfba545b9650358bf1ebce47530ad4b5bbb58a9acdb027beee9d8b79d6542f1|
|F16|f16.gguf|4069679456|8642649953415f27f101ca0e68a54dadbd56b110ac7d9e3ad76dd069966bc4ab|
|Q8_0|q8.gguf|2165045312|cb9aac76715a2c16e8d660d5e744ed846d34592fa4ea95ee822b4d47448a8223|

## 与团队权重的比对

2026-12-19 查阅 [A01-006 清单](https://github.com/huangpaJames/qwen3-course-data/blob/4d5e202c259af135078b8bcd1f8e90ad147f0b60/delivery/A01-006/results/A/models-A01-006.csv) 和 [A 的性能表](https://github.com/huangpaJames/qwen3-course-data/blob/4d5e202c259af135078b8bcd1f8e90ad147f0b60/delivery/A01-006/results/A/standalone-performance.csv)，8 条运行记录使用清单中的三档哈希。[C 的性能表](https://github.com/huangpaJames/qwen3-course-data/blob/c919ad89291416c028f30eb2d14ebcb5274a0005/results/C/performance.csv) 中 9 条记录使用与 A 相同的 Q4_K_M。

|档位|A 清单 SHA256|与 B01 历史实物比较|
|---|---|---|
|F16|ad4809418de4794408937852adda7ae284d569c87ae5df1a4836aa63cb88b419|不同|
|Q8_0|75c80d89efa5f432166f51228e1d6854377de30a86032e1842b284becf8d4932|不同|
|Q4_K_M|02bbad2b0e0841fdec6af84d55bc96f76ea1bd567e907eb619b2717836c01a40|不同|

A 和 B 使用相同上游 revision，三档 GGUF 文件均不同。哈希差异本身无法说明张量或精度差异。此包仅适用于 B01 历史实验，不能与 A/C 直接拼成同权重对照。main 与 data/c 的 inputs 目录均只有 .gitkeep。正式 PPL 已跳过，未生成正式 quality.csv。恢复联合实验需要取得与 A 清单一致的三份 GGUF 或可复现的转换流程，并取得获批中文及来源许可。

## 核验结果与可比范围

Windows，i7-14650HX，RTX 4060 Laptop GPU，驱动 616.56，平衡电源计划，llama-bench b13361（96ffc6887），CUDA 4 线程，-ngl 99，实际卸载 29/29 层。13 次运行全部退出 0，未发现缺件。6 次 B1 各测两项，7 次 B2 各测一项，每项五次，共 95 个计时样本。逐项对照 JSON 均值、标准差和性能表。每 200 ms 采样整卡显存，运行峰值减去前 5 秒均值，13 行均与表中一致。桌面负载可能影响该差值。

|B1 档位|首次 TG128（token/s）|复测 TG128（token/s）|复测显存增量（MiB）|
|---|---:|---:|---:|
|F16|65.81|65.42|3777|
|Q8_0|107.37|106.84|2221|
|Q4_K_M|127.22|126.75|1529|

B1 固定批和微批为 512。Q4_K_M 在独立复测的生成速度约为 F16 的 1.94 倍，显存增量降低约 59.5%。首次 F16 的提示处理速度波动大，均值 3481.10，标准差 1440.45 token/s，保留原值。

B2 仅测 Q4_K_M 的 PP2048，批为 2048。初扫默认 512 为 4668.81，微批 1024 为 4739.56 token/s。独立复测分别为 4687.15 与 4625.47 token/s，后者速度为默认的 0.987 倍，显存增量从 1699 增至 2025 MiB。建议本机保持默认微批 512。不同提示长度的 B1 与 B2 不作直接速度比较。

## 复现

按上述 README-B 在独立目录准备权重、CUDA 构建与空白输出目录，先比对三档哈希。依次运行以下命令。仅在新一轮初扫仍选出 1024 时沿用示例复测参数，否则以新一轮实际结果为准。默认参数省略 -ub。B1 独立复测的具体参数见对应 command.txt。

```powershell
python sweep_batch.py B1 CUDA
python sweep_batch.py B2
python sweep_batch.py verify 1024
```

未包含 GGUF、评测正文、预实验质量结果或正式 PPL。正式评测须先核对 A01-006 和 C 的三档实物，再冻结不少于 4096 token 的获批正文。历史数据保留原运行号，不能移作其他模型的实测数据。
