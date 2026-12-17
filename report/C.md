# C · CPU 线程优化与耗时预测（C01）

> 状态：**正式 C1/C2 已完成**（2026-12-17 20:20–20:30，Q4_K_M）。A 的正式数据尚未交付，三人汇总与 `recheck-A.md` 已写明缺口。数据来源与重建 Q4 的说明见 §3.1，务必先读。

## 1. 任务与交付

- 设备：C01（轻薄本，AMD Ryzen 7 8840HS，8 物理核 / 16 逻辑线程，16 GB 内存，Radeon 780M 核显，仅用 CPU）。
- 交付：
  1. `predict_time(input_len, output_len, pp_tps, tg_tps)`（`predict.py`，返回秒，无效返回 `None`），供 A 在 A01 上计算耗时；
  2. 本机 C1 线程扫描与 C2 连续实测：`results/C/performance.csv`（9 行正式/复测记录）、`results/C/validation-C01-C1-20261217-202037-911612.csv`、`raw/C01-C1-*`、`raw/C01-C2-*`；
  3. 三人汇总 `results/C/summary.csv`（当前只含 C；A、B 正式表到位后再跑 `summarize.py A B C`）、`results/C/recheck-A.md`（已写明 A 数据缺口）与本报告/图表。

## 2. 环境与软件基线

完整记录见 [`results/C/environment.txt`](../environment.txt)。要点：

| 项目 | 值 |
| --- | --- |
| 代码基线 | llama.cpp `b13361`（`96ffc6887ffc1661383339799b5ec9133230cc09`），与 `course` 一致 |
| 运行脚本提交 | `feat/cpu` @ `9382e7b1f`（PR #1） |
| 构建 | Ninja + MSYS2 UCRT64 GCC 15.2.0，`Release`，`GGML_CUDA=OFF`，`GGML_NATIVE=ON` |
| 测速程序 | `build-cpu/bin/Release/llama-bench.exe`（b13361，`-t / -pg / -ub / -o json` 可用） |
| 硬件 | AMD Ryzen 7 8840HS（8C/16T），15.3 GiB 内存，Radeon 780M 核显；`-ngl 0` |
| 正式运行条件（2026-12-17 20:20 前复核） | 插电充电中（98%）；电源方案 高性能；Windows 电源模式叠加 AC/DC 均为“最佳性能”（`ded574b5…`）；单任务运行（QQ/微信/WorkBuddy 保持开启，与 pilot 同一桌面占用水平） |

## 3. 方法与参数

- 统一参数：`-ngl 0 -b 512 -ub 512 -r 5`、初始上下文深度 0，其余默认；每次只改线程数。每项保留预热，重复 5 次，表中给出均值 ± 标准差（来自 `bench.json` 的 `avg_ts/stddev_ts` 与 `avg_ns/stddev_ns`）。
- **C1（参数搜索）**：先不传 `-t` 跑默认组，从 JSON 的 `n_threads` 读到本机默认线程为 **8**；再测 1、2、4、16（8 与默认重复已去重，16 未超过逻辑线程数），共 5 行 `formal`。随后对 PP 最快的 16 线程、TG 最快的 2 线程各做一次分段复测（`phase=verify`，共 2 行，**不与 formal 合并平均**）。
- **C2（预测验证）**：对默认配置（8 线程）与按 `512/pp_tps + 128/tg_tps` 预计耗时最短的配置（4 线程），各用 `-p 0 -n 0 -pg 512,128` 做一次连续实测（`phase=verify`，5 次重复，共 2 行）。`validation-*.csv` 把 `source_id`（C1 正式分段行）与 `pg_id`（C2 连续实测行）配对，并写出 `pred_ms`、`actual_ms`、`error_pct`。
- 长输入 2048 为手册“有余力再做”项，本轮**未执行**；不与 512 数据混算。

### 3.1 正式模型来源与数据完整性说明（重要）

截至 2026-12-17 20:15 对团队仓库与资料库的检查：

- B 已推送 `feat/quant`（提交 `a26c714e7`，PR #2）包含 `README-B.md`、`prepare_model.ps1`、`sweep_batch.py`、`eval_quality.py`、`test_b.py`，**但不包含 `q4.gguf` 或 `results/B/models.csv`**（资料库 `main @ 7a0b147` 的 `results/` 下只有 `A/`）。B 的 README 也写明模型与日志留在代码仓库之外、清单由 `prepare_model.ps1` 生成后放在 `course-data/results/B/models.csv`。
- 为不空等，C **严格按 B 的固定流程**在本机重建 Q4_K_M：从官方 ModelScope 镜像下载 Qwen/Qwen3-1.7B（revision `70d244cc86ccca08cf5af4e1e306ecf908b1ad5e`）全部 9 个文件（两份 safetensors 的 SHA256 与 HF 仓库 lfs oid 一致）；`convert_hf_to_gguf.py --outtype f16` 转 F16；`llama-quantize.exe f16.gguf q4.gguf Q4_K_M`（b13361，与测速程序同构建）。日志与命令在 `raw/C01-regen-20261217-201903/`。
- 本机产物：`D:\weights\q4.gguf`，1,282,444,928 字节，**SHA256 `02bbad2b0e0841fdec6af84d55bc96f76ea1bd567e907eb619b2717836c01a40`**；F16 为 `ad480941…b419`。
- `sweep_cpu.py` 强校验 `results/B/models.csv` 的唯一 `Q4_K_M` 行与文件哈希一致。因 B 的清单尚未见到，C 依据 B 的 `prepare_model.ps1` 字段格式生成了**本地临时清单** `results/B/models.csv`（未提交进资料库，非 B 的交付物，仅用于触发与校验本次运行）。
- **待 B 正式交付后必须做**：用 B 自己的 `results/B/models.csv` 核对 `Q4_K_M` 行 `model_sha256` 是否等于 `02bbad2b…1a40`。若一致，本轮数据直接有效并请 B 提交正式清单与 `results/B/performance.csv`；若不一致，以 B 的文件与本机重跑结果为准并更新本报告与表中全部 `model_sha256`——**不得手工修改清单或哈希**。

## 4. C1 结果：线程数与速度

数据：`results/C/performance.csv` 中 `experiment=C1, phase=formal, status=ok` 的 5 行（均为 Q4_K_M、CPU、`-ngl 0`、`-b 512 -ub 512`、5 次重复）。

| threads | pp_tps (±sd) | tg_tps (±sd) | 预计整题耗时 s = 512/pp + 128/tg | PP 加速比 / 并行效率 | TG 加速比 / 并行效率 |
| --- | --- | --- | --- | --- | --- |
| 1 | 62.51 ± 2.36 | 22.33 ± 1.33 | 13.922 | 1.000 / 100.0% | 1.000 / 100.0% |
| 2 | 124.94 ± 2.37 | 22.44 ± 0.37 | 9.803 | 1.999 / 99.9% | 1.005 / 50.2% |
| 4 | 183.67 ± 2.78 | 21.77 ± 0.37 | **8.668（最快）** | 2.938 / 73.5% | 0.975 / 24.4% |
| 默认 8 | 278.15 ± 8.48 | 16.30 ± 0.27 | 9.694 | 4.450 / 55.6% | 0.730 / 9.1% |
| 16 | 293.14 ± 3.68 | 10.60 ± 0.10 | 13.821 | 4.689 / 29.3% | 0.475 / 3.0% |

- **读入最快**：16 线程（293.14 tok/s；verify 复测 302.19 tok/s，仍在 16 线程最高）。
- **生成最快**：2 线程（22.44 tok/s；verify 复测 21.64 tok/s，与 formal 差距在标准差附近）；1 线程仅低 0.5%。
- **预计整题最快**：**4 线程**（8.668 s），其次是默认 8 线程（9.694 s）与 2 线程（9.803 s）。读入与生成的最优线程数不同，因此按总耗时选档不能只看任一单项。
- 分段复测（`verify`）只用于确认最快档，未与 formal 平均：2 线程 PP 120.22 / TG 21.64；16 线程 PP 302.19 / TG 10.23。

**观察与解释（仅为与数据一致的候选解释，本机未采集带宽/频率/温度计数器，未作因果断言）：**
- 读入（PP）随线程增加持续上升但边际收益明显递减：2 线程接近线性（99.9% 效率），4 线程 73.5%，8 线程 55.6%，16 线程仅 29.3%，且 16 线程相对 8 线程只多出约 5.4% 的速度。
- 生成（TG）在 1–4 线程几乎持平（22.33 → 21.77 tok/s），超过 4 线程后明显下滑（8 线程 16.30，16 线程 10.60），呈负扩展。该形状与“解码受内存带宽约束、线程增多后同步/缓存争用与 SMT 共享影响超过并行收益”的常见解释一致；也可能与 8 核混合/同构调度及高线程下的功耗/频率管理有关，需另行测量才能区分。
- 本机为核显轻薄本（15.3 GiB 共享内存），C 组固定 `-ngl 0`，以上结论仅适用于 C01 的 CPU 路径。

![C01 线程数与推理速度](../figures/C/threads_vs_speed.png)

## 5. C2 预测与连续实测对照

配对关系来自 `results/C/validation-C01-C1-20261217-202037-911612.csv`（`source_id` → `pg_id`）：

| 角色 | 线程 | source_id（C1 分段） | pg_id（C2 连续 PG512,128） | 预测 ms | 实测 ms（±sd） | 绝对百分比误差 |
| --- | --- | --- | --- | --- | --- | --- |
| baseline（默认） | 8 | `C01-C1-20261217-202037-911612` | `C01-C2-20261217-202758-829935` | 9693.72 | 10628.74 ± 156.72 | 8.797% |
| selected（预计最快） | 4 | `C01-C1-20261217-202345-888603` | `C01-C2-20261217-202856-113780` | 8668.08 | 9328.73 ± 140.42 | 7.082% |

- 预测公式：`T_pred = 512 / pp_tps + 128 / tg_tps`，取同一线程档位 C1 正式行的两种速度；误差 = `|pred_ms − actual_ms| / actual_ms × 100`。
- **PG 加速比** = 默认实测 ÷ 推荐实测 = 10628.74 / 9328.73 = **1.1394**，即推荐 4 线程相对默认 8 线程整题耗时下降约 **12.2%**。
- 两次预测都**低估了实测耗时 7%–9%**，但**排序与选档正确**（预测 4 线程优于默认 8 线程，实测同向）。低估的候选原因：线性公式只累加纯读入与纯生成两段，PG 连续运行还包含采样、KV cache 逐步增长对注意力的额外开销以及两阶段切换等；separate PP/TG 在固定 512/128 下测得，未覆盖这些成分，且 PG 的 512,128 任务在生成阶段上下文更长。此解释未在本轮单独量化，属于后续可验证项（例如加测 `-d 2048` 或剖面）。
- 分段复测与 formal 的差异（16 线程 PP 302.19 vs 293.14；2 线程 PP 120.22 vs 124.94）提示单档噪声约 3%–4%，与 7%–9% 的预测偏差不是同一量级，故误差主要来自模型形式而非单次噪声。

![C2 预测与实测对照](../figures/C/prediction_vs_measured.png)

## 6. 汇总与 A 的复核

- `python .\summarize.py C` → `results/C/summary.csv`：保留 C 的 9 行（C1 formal 5 + verify 2，C2 2），`pred_ms` 由脚本生成。
- **未执行 `python .\summarize.py A B C`**：运行时 `results/A/performance.csv` 仅含 5 行 pilot（A01-001…A01-005，覆盖 A1 Q8 CPU/CUDA 试跑），没有正式 A01/A2/A3 行；`results/B/` 没有任何 B 的正式表（B 的 `feat/quant` 也没有实验数据文件）。`summarize.py` 会排除 pilot，当前只能汇总 C。
- **`recheck-A.md` 已写明缺项**：A 尚未提供本轮 A01 分段正式行、A3 默认复测与推荐复测编号/数据、选择器调用命令、门槛与 B 的质量表，无法计算预测/实测误差与加速比；详见 `results/C/recheck-A.md`。待 A 提供后按手册 §5.2 的代码复核并更新该文件。

## 7. 预实验与演练（不作为正式结果）

- 2026-12-16 未插电 pilot（官方 Q8，默认 8 线程）：PP 168.92 tok/s、TG 10.53 tok/s，仅证明流程/字段，原始记录 `raw/C01-pilot-20261216-211023/`。
- 2026-12-16 插电 + 高性能 + 最佳性能模式下的 Q8 沙箱演练（`D:\scratch\C-dryrun`，非正式）：验证 `sweep_cpu.py`→`validation`→`summarize.py` 全链路，数值不进入正式表。

## 8. 辅助工具使用说明

- 四个脚本（`predict.py`、`sweep_cpu.py`、`summarize.py`、`test_c.py`）来自 A 发布的操作手册附录，由成员 C 在 WorkBuddy 协助下提取为文件、构建与核对 JSON 字段、采集环境与整理文档；所有性能数字均为本机实测，未人工修改。
- `python -m unittest -v test_c`：3 个用例 OK；`predict_time(512,128,512,32)=5.0`、`predict_time(512,128,0,32)=None`。
- 模型重建与作图使用本机脚本（`D:\scratch\download_qwen3_1p7b.py`、`resume_qwen3_1p7b.py`、`plot_c_formal.py`，非交付代码）与 matplotlib；数据核对均读取原始 JSON/CSV。
- 参考资料与版本记录见资料库 `sources.md`。

## 9. 复现命令

```powershell
cd D:\llama.cpp
python -m unittest -v test_c
python .\sweep_cpu.py 8 16
python .\summarize.py C
# 待 A、B 正式 performance.csv 入资料库后：
python .\summarize.py A B C
```

关键文件位置：正式表 `results/C/performance.csv`；配对表 `results/C/validation-C01-C1-20261217-202037-911612.csv`；原始 JSON/命令/错误日志/退出码 `raw/C01-C1-*`、`raw/C01-C2-*`；模型重建证据 `raw/C01-regen-20261217-201903/`；图 `figures/C/threads_vs_speed.png`、`figures/C/prediction_vs_measured.png`。
