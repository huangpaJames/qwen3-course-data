# C 对 A01 结果的复核记录（recheck-A）

> 状态：**待补数据，暂无法复算**（检查时间 2026-12-17 20:40，资料库 `main @ 7a0b147`）

## 1. 检查到的事实

| 项目 | 现状 |
| --- | --- |
| 资料库 `results/A/performance.csv` | 仅 5 行，全部 `phase=pilot`、`experiment=A1`（`A01-001`～`A01-005`）：Q8_0 的 CPU 4 线程与 CUDA 14/99 层试跑；其中 `A01-002` 为 CUDA 初始化失败（`status=error`） |
| A 的正式实验行（A1/A2/A3） | **不存在**（表中没有任何 `phase=formal` 或 `phase=verify` 的 A 行） |
| A 选择器/脚本 | `feat/runner` 分支已有 `runner.py`、`gpu_sweep.py`、`select_config.py`、`test_runner.py`、`test_selector.py`（提交 `f241b1dd1`，未合并入 `course`；`course` 仍为 `96ffc6887`） |
| A 指定的编号与参数 | 未提供：本轮 A01 分段测速编号、A3 默认复测编号、A3 推荐复测编号；选择器调用命令、筛选门槛；B 的质量表（PPL 变化） |
| B 的正式表与模型清单 | `results/B/` 在仓库中不存在；`feat/quant`（`a26c714e7`）只有脚本与 README；B 的 `models.csv`、`q4.gguf`、`performance.csv` 均未见正式交付 |

按手册 §5.2，没有 A 的正式分段行与独立 PG 复测行，无法计算 `predict_time` 预测、误差与最终加速比；按手册规定**不能拿另一台设备或 pilot 值代替**，因此本文件只记录缺项与复算步骤，不填写任何推测数字。

## 2. 缺的具体项（请 A 补齐）

1. `results/A/performance.csv` 中本轮 **A01 分段测速的正式行**（手册的 A01 / A1 类，至少含推荐候选配置的 `prompt_tokens`、`gen_tokens`、`pp_tps`、`tg_tps`，且 `phase=formal`、`status=ok`）。
2. **A3 默认复测**与 **A3 推荐复测**两行独立 PG 记录（`role=baseline` / `role=selected`，`phase=verify`，含 `pg_ms`、`pg_sd_ms`），供 `compare(base, new)` 计算加速比。
3. A 的**选择器调用命令、筛选门槛**（例如显存增量上限、PPL 增幅门槛）与 **B 的 `results/B/models.csv`、质量/PPL 结果**，用于核对候选资格（显存 ≤ 4096 MiB、PPL 增幅 ≤ 5%、无缺测；CPU 候选无需独显预算）。
4. 若 A 在 A01 使用了不同的设备编号/模型哈希，需一并指明；若 A 想把 C01 的最佳线程数搬到 A01，须用 `sweep_cpu.py` 在 A01 本机另跑（改 `DEV`、owner 与输出目录），不能直接套用 C01 的结论。

## 3. 数据到位后的复算步骤（手册 §5.2 原样）

```python
from summarize import collect, compare, DATA
from predict import predict_time
rows = {r["run_id"]: r for r in collect([DATA / "results/A/performance.csv"])}
s = rows[input("推荐配置的分段编号 ")]
base = rows[input("A3 默认 PG 编号 ")]
new = rows[input("A3 推荐 PG 编号 ")]
for k in "device_id model_sha256 backend threads ngl batch ubatch prompt_tokens gen_tokens".split():
    if s[k] != new[k]:
        raise ValueError("预测来源与实测不匹配 " + k)
sec = predict_time(s["prompt_tokens"], s["gen_tokens"], s["pp_tps"], s["tg_tps"])
if sec is None or s["phase"] != "formal":
    raise ValueError("缺少正式分段速度")
print("PG 加速比", compare(base, new))
print("预测误差 %", abs(1000 * sec - float(new["pg_ms"])) / float(new["pg_ms"]) * 100)
```

复核完成后在本文件追加：来源编号、预测值、实测值、绝对百分比误差、PG 加速比（默认毫秒 ÷ 推荐毫秒，低于 1 表示变慢）、是否与 A 的程序一致，以及如有精度变化时附 B 的 PPL 变化；若仍缺配对，则明确写出缺哪一个编号。

## 4. 给 A 的提示

- 先补交正式数据与编号，并说明候选资格依据；C 收到后可直接复算并回填本文件。
- A 的 `course` 分支目前未包含 `feat/runner` 与 `feat/quant`；建议按分工将已完成的 M1/M2 内容与数据分别合入，以便 C 的复核与三人汇总有稳定基准。
