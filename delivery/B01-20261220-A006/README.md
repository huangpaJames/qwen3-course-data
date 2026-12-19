# B01 统一权重性能复测

2026-12-20 · [A01-006 模型清单](https://github.com/huangpaJames/qwen3-course-data/blob/4d5e202c259af135078b8bcd1f8e90ad147f0b60/delivery/A01-006/results/A/models-A01-006.csv) · [B 实验脚本](https://github.com/huangpaJames/llama.cpp/tree/aea5ed464612be558a18d827cbe7b6340f413701)

三份 GGUF 由 B 提供。原件及隔离副本均已核验，测试后副本再次校验通过。三档 SHA256 与 A 一致，Q4_K_M 也与 C 的 [实测记录](https://github.com/huangpaJames/qwen3-course-data/blob/c919ad89291416c028f30eb2d14ebcb5274a0005/results/C/performance.csv) 一致。上游版本沿用 A 清单。旧 B01 批次的模型不同，原记录单独保留。

|档位|文件|字节数|SHA256|
|---|---|---:|---|
|F16|f16.gguf|4069679008|ad4809418de4794408937852adda7ae284d569c87ae5df1a4836aa63cb88b419|
|Q4_K_M|q4.gguf|1282444928|02bbad2b0e0841fdec6af84d55bc96f76ea1bd567e907eb619b2717836c01a40|
|Q8_0|q8.gguf|2165044864|75c80d89efa5f432166f51228e1d6854377de30a86032e1842b284becf8d4932|

## B1 量化对照

固定批和微批 512。PP512 为提示处理，TG128 为逐词生成，单位均为 token/s。每项测量五次，表中为均值。

|阶段|模型|PP512|TG128|显存增量 MiB|
|---|---|---:|---:|---:|
|formal|F16|10841.83|68.21|3777.0|
|formal|Q8_0|11051.18|122.61|2221.0|
|formal|Q4_K_M|10406.82|189.41|1529.0|
|verify|F16|10495.84|69.01|3777.0|
|verify|Q8_0|10607.96|121.66|2221.0|
|verify|Q4_K_M|10247.67|187.23|1529.0|

独立复测中 Q4_K_M 的生成速度为 F16 的 2.71 倍，显存增量减少 59.5%。该结论限于本机本负载。

## B2 微批扫描

Q4_K_M，批 2048，仅测提示处理。默认组省略 -ub，实际值由 JSON 回读。

|阶段|角色|微批|PP2048 token/s|显存增量 MiB|
|---|---|---:|---:|---:|
|formal|baseline|512|11209.47|1699.0|
|formal|candidate|128|8662.10|1469.0|
|formal|candidate|256|10188.19|1539.0|
|formal|candidate|512|11137.27|1699.0|
|formal|candidate|1024|11261.82|2025.0|
|verify|baseline|512|11231.89|1699.0|
|verify|selected|1024|11221.02|2025.0|

初扫最快为微批 1024。独立复测中该档速度为默认档的 0.9990 倍，显存增量差为 +326.0 MiB。复测未超过默认档，差值小于各档样本标准差，建议本机保留默认 512。

## 核验与复现

Windows，i7-14650HX，RTX 4060 Laptop GPU，驱动 616.56，平衡计划。power.csv 中 179 次供电采样均为插电。混合供电试跑已隔离。使用 llama-bench b13361（96ffc6887），4 线程、CUDA、请求 99 层，实际 29/29。整卡显存增量取 200 ms 采样运行峰值减前 5 秒均值，可能受桌面应用影响。

按 README-B 配置独立目录，将本批 models.csv 放在 ../course-data/results/B，三档模型放在 ../weights。运行 python sweep_batch.py B1 CUDA 和 python sweep_batch.py B2。初扫候选胜出时执行 python sweep_batch.py verify 加所选微批整数。独立 B1 复测沿用首轮三档参数，阶段标为 verify。详见 performance/results/B/B01-raw.zip 内 raw/运行号/command.txt。

13 次运行均退出 0，已从 95 个纳秒计时样本复算均值和标准差，并核对显存差值。audit.csv 按运行号索引，SHA256.csv 覆盖除自身外的交付文件。

## 正式质量评测待补

尚缺团队批准的人写中文及作者、来源、版本与授权。正式语料须达到 4096 token，逐档验证相同且至少 8 个完整块。未生成正式 quality.csv、eval-notes.md 或 PPL 结论。交付日志仅将 stderr.log 中 DLL 的绝对工作区前缀改为相对路径，原件本地保留。性能表的 formal 只表示性能初测阶段。
