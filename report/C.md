# C · CPU 线程优化与耗时预测（C01）

> 状态：**预实验完成，等待 B 的正式 Q4 与 `results/B/models.csv` 后执行 C1 / C2**。下表与图表在正式数据跑完后补齐，pilot 数据不进入正式结果。

## 1. 任务与交付

- 设备：C01（轻薄本，AMD Ryzen 7 8840HS，8 物理核 / 16 逻辑线程，16 GB 内存，Radeon 780M 核显，仅用 CPU）。
- 交付：
  1. `predict_time(input_len, output_len, pp_tps, tg_tps)`（`predict.py`，返回秒，无效返回 `None`），供 A 在 A01 上计算耗时；
  2. 本机 C1 线程扫描与 C2 连续实测（`results/C/performance.csv`、`results/C/validation-*.csv`）；
  3. 三人汇总（`results/C/summary.csv`）、A 的复核记录（`results/C/recheck-A.md`）与报告/图表。

## 2. 环境与软件基线

完整记录见 [`results/C/environment.txt`](../environment.txt)。要点：

| 项目 | 值 |
| --- | --- |
| 代码基线 | llama.cpp `b13361`（`96ffc6887ffc1661383339799b5ec9133230cc09`），与 `course` 一致 |
| 运行脚本提交 | `feat/cpu` @ `9382e7b1f`（PR #1） |
| 构建 | Ninja + MSYS2 UCRT64 GCC 15.2.0，`Release`，`GGML_CUDA=OFF`，`GGML_NATIVE=ON` |
| 测速工具 | `build-cpu/bin/Release/llama-bench.exe`（b13361，`-t / -pg / -ub / -o json` 可用） |
| 硬件 | AMD Ryzen 7 8840HS（8C/16T），15.3 GiB 内存，Radeon 780M 核显；`-ngl 0` |

## 3. 方法与参数

- 统一参数：`-ngl 0 -b 512 -ub 512 -r 5`，初始上下文深度 0，其余默认；每次仅改线程数。
- **C1（参数搜索）**：先不传 `-t` 跑默认组，从 JSON 的 `n_threads` 读取实际默认线程（本机为 8）；再测 1、2、4、8、16，去掉重复与超过逻辑线程数的档位，预计正式档位为 `默认(=8)、1、2、4、16` 共 5 行。对 PP 最快、TG 最快档位各做一次分段复测（`phase=verify`）。
- **C2（预测验证）**：对默认配置与按 `512/pp_tps + 128/tg_tps` 预计耗时最短的配置，各用 `-p 0 -n 0 -pg 512,128` 做一次连续实测（`phase=verify`），共 2 行；`validation-<默认C1编号>.csv` 记录 `source_id`、`pg_id`、`pred_ms`、`actual_ms`、`error_pct`。
- 正式模型：B 的 `q4.gguf`（Q4_K_M），SHA256 与 `results/B/models.csv` 唯一 `Q4_K_M` 行一致后才开跑；脚本内置校验，不一致直接拒绝。
- 测试条件：插电、固定性能模式、关闭高负载程序、单任务运行。

## 4. C1 结果（待填）

> 正式数据待 B 的 Q4 交付后运行 `python .\sweep_cpu.py 8 16` 生成。

| threads | pp_tps | pp_sd | tg_tps | tg_sd | 预计耗时 s = 512/pp + 128/tg | 并行效率 % |
| --- | --- | --- | --- | --- | --- | --- |
| 待填 | | | | | | |

- 读入最快：待填；生成最快：待填；预计整题最快：待填。
- 曲线：`figures/C/threads_vs_speed.png`（待生成）。

## 5. C2 预测与实测对照（待填）

> 由 `sweep_cpu.py` 生成的 `results/C/validation-*.csv` 填入。

| 角色 | 线程 | source_id | pg_id | 预测 ms | 实测 ms | 绝对百分比误差 % |
| --- | --- | --- | --- | --- | --- | --- |
| baseline（默认） | 待填 | | | | | |
| selected（预计最快） | 待填 | | | | | |

- PG 加速比（默认实测 ms ÷ 推荐实测 ms）：待填。
- 长输入 2048（有余力时另跑 `python .\sweep_cpu.py 8 16 2048`，单独分析，不与 512 混算）：待填。

## 6. 三人汇总与 A 的复核（待填）

- `python .\summarize.py C` → `results/C/summary.csv`（已可执行，当前仅含本机正式行）；A、B 的 `performance.csv` 到位后再跑 `python .\summarize.py A B C`。
- 复核 A：按手册 §5.2，用 A01 分段正式行预测、与 A3 独立 PG 复测比对，写入 `results/C/recheck-A.md`；若缺配对编号则明确写缺哪一项。

## 7. 预实验（pilot，不作为正式结果）

- 官方 `Qwen3-1.7B-Q8_0.gguf`（SHA256 `061b54da…cb1a`），默认 8 线程，`-ngl 0 -b 512 -ub 512 -p 512 -n 128 -r 5 -o json`：
  - PP512 `avg_ts = 168.919 tok/s`（sd 9.646），TG128 `avg_ts = 10.531 tok/s`（sd 0.152）；
  - 原始记录：`raw/C01-pilot-20261216-211023/`；
  - 限制：录制时**未插电**且 Windows 电源模式为节能叠加，仅证明流程与字段可用，正式数据不可引用。

## 8. 辅助工具使用说明

- 四个脚本（`predict.py`、`sweep_cpu.py`、`summarize.py`、`test_c.py`）来自 A 发布的操作手册附录，由成员 C 在 WorkBuddy 协助下提取为文件、构建 llama-bench、核对 JSON 字段、采集环境与整理文档；所有性能数字均为本机实测，未人工修改。
- 已按手册要求运行 `python -m unittest -v test_c`（3 个用例 OK）与算例 `predict_time(512,128,512,32)=5.0`、`predict_time(512,128,0,32)=None`。

## 9. 脚本全链路演练（非正式，Q8）

- 2026-12-16 23:05–23:17 在隔离沙箱 `D:\scratch\C-dryrun`，以官方 Q8 实跑 `python .\sweep_cpu.py 8 16`（插电、高性能、最佳性能模式）：退出码 0，约 720 s，写出 9 行与 `validation-*.csv`；`python .\summarize.py C` 保留 9 行并生成 `pred_ms`。
- 演练证明脚本在真实 llama-bench JSON 下端到端可用；沙箱数值（含临时把 Q8 登记为 Q4_K_M 以触发查找）**不进入本报告与正式表**。正式数据仍以 B 的 `q4.gguf` + `results/B/models.csv` 为准。
