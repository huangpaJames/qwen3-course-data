# Qwen3 课程设计｜统一测试与三人协作流程

**今天三人可以同时开工。** A 负责测试和选配置，B 负责制作模型和测质量，C 负责 CPU 调优和预测耗时。速度只用本机数据，跨机器共享模型、程序和测试方法。

## 1. 谁先做，哪一步要等

| 阶段 | A · 游戏本 1 | B · 游戏本 2 | C · 轻薄本 |
|---|---|---|---|
| ① 立即开工，互不等待 | 建两个 Git 仓库，发本规范和空表。先跑 CPU，再验证 CUDA。写读取 JSON 的程序 | 下载原始模型，做 F16，再优先做 Q4。准备质量测试文本 | 编译 CPU 版，查物理核与逻辑线程数。写线程扫描和耗时预测程序 |
| ② 各自试跑 | 用官方 Q8 试跑，检查能否保存速度和显存 | 将 Q4 生成命令、文件名和校验值写进 `models.csv` 及配套说明，先发给 A、C | 用官方 Q8 试跑，在自己的机器上检查预测公式。给 A 函数接口和调用示例 |
| ③ Q4 校验一致后 | 立即跑 A1 和 A3。其余模型到齐后再跑 A2 | 继续制作 Q8、补齐清单。做 B1、B2 和质量测试 | 立即跑 C1、C2。把 `predict.py` 和验证结果发给 A |
| ④ 合并与复测 | 接入质量表和预测程序，选出推荐配置。与默认配置重新对照 | 复核模型校验值、质量门槛和数据来源 | 汇总三份性能表，复算 A 的预测误差和加速比 |

**具体等待条件**

- A、C 做正式 Q4 测试只需拿到相同的 Q4 文件并核对 SHA256，无需等 B 的质量报告。B 交付生成脚本和命令，A、C 可在本地重建。模型大文件不提交 Git。
- B、C 无需等 A 写完 `runner.py`。可直接按第 3 节运行工具，保留 JSON，之后再转换成 CSV。只要版本、模型和参数一致，原始记录齐全，正式结果仍可用。
- A 在 B 的 `quality.csv` 到达前可以先做固定 Q4 的速度对照。C 的 `predict.py` 到达前可以先用公式调试。**正式跨精度推荐**需同时拿到 B 的质量表、C 的预测程序和 A 本机的候选配置数据。
- 三人从第一天起各写自己的实验方法、测试和报告。最后合并报告才需要等三人结果齐全。A 同时跟进上游 PR，B、C 协助复现。

## 2. 统一设置

以下是小组约定。每次只改变研究的参数，其余保持一致。软件版本固定后，全组一起决定是否切换。

| 项目 | 统一规定 |
|---|---|
| 工具 | [llama.cpp b13361](https://github.com/ggml-org/llama.cpp/releases/tag/b13361)，Release 构建。性能用 llama-bench，质量用 llama-perplexity |
| 模型 | [Qwen3-1.7B 固定版本](https://huggingface.co/Qwen/Qwen3-1.7B/commit/70d244cc86ccca08cf5af4e1e306ecf908b1ad5e)。同一份 F16 分别生成 Q8_0 和 Q4_K_M |
| 试跑 | [官方 GGUF](https://huggingface.co/Qwen/Qwen3-1.7B-GGUF/tree/main) 提供 Q8_0。仅用于调试，标为 pilot。正式测试核对 B 的模型清单 |
| 标准负载 | 单独测读入 512 个 token 的速度（PP），再单独测生成 128 个 token 的速度（TG）。验证总耗时另跑连续任务（PG） |
| 固定参数 | 4 个 CPU 线程，逻辑批大小 512，微批大小 512，初始上下文深度 0。其余选项保留同版默认值。专项实验按下表覆盖 |
| 测量环境 | 插电、固定性能模式、关闭高负载应用。保留预热，每个性能配置重复 5 次，记录均值、标准差和原始样本 |
| 设备 | A01、B01、C01 分别代表三台电脑。每台保存 CPU、核数、内存、显卡、驱动、系统及编译版本。换机就换编号 |

### 各自只跑下面这些组

| 编号 | 做法 | 比较什么 |
|---|---|---|
| A1 | 固定 Q4。CPU 版 0 层，CUDA 版分别申请 7、14、21、99 层 | 同机比较 CPU、混合计算、尽量全放 GPU 的速度和显存。99 是请求值，实际层数看日志 |
| A2 | 固定 CUDA、99 层，对比 F16、Q8_0、Q4_K_M | 看精度影响。与 A1 重合的配置可复用 |
| A3 | 单独跑 Q4 的 CUDA 默认配置，只指定模型、负载、重复次数和输出格式。选完配置后在同机交替复测默认和推荐配置 | 以连续任务 PG 的耗时算最终收益。若更换精度，同时报告质量变化 |
| B1 | 同机、同一后端、相同参数跑三种精度。优先 CUDA 99 层。若 F16 放不下，整组改同机 CPU | 以 F16 为基准，对比文件大小、速度、PPL 和可测的显存 |
| B2 | Q4、CUDA 99 层、只测读入 2048，逻辑批 2048。先省略微批参数，再测 128、256、512、1024 | 用默认微批作对照，比较读入速度和显存。默认与某档相同可复用 |
| C1 | CPU 版、Q4、0 层。先省略线程参数，再测 1、2、4、物理核数、逻辑线程数。去重并剔除超过本机逻辑线程数的值 | 单线程用于分析并行效率。默认线程用于比较调优收益 |
| C2 | 在 C1 的默认和预测最快配置下各测连续任务，比较预测与实测 | 先验证 512 输入、128 生成。有余力再测 2048 输入、128 生成 |

**别混用两台机器的速度。** C 提供的是计算方法。A 如果要推荐自己电脑上的 CPU 线程数，就要在 A01 也运行 C1。没有这组结果时，A 只在本机已测配置里选择，不能套用 C01 的最佳线程数。

## 3. 第一轮怎么跑

下面以 PowerShell 为例。在对应版本的程序目录中运行，把模型路径换成本机路径。每次换配置都改运行编号并保存输出。首次试跑可把模型路径换成官方 Q8 文件。

```powershell
# C 的标准 CPU 测试示例。在 CPU 版目录中执行
.\llama-bench.exe -m "D:\models\q4.gguf" -ngl 0 -t 4 -b 512 -ub 512 -p 512 -n 128 -r 5 -o json 2> C01-001.log | Set-Content -Encoding utf8 C01-001.json

# A 的 GPU 分段测速示例。在 CUDA 版目录中执行
.\llama-bench.exe -m "D:\models\q4.gguf" -ngl 99 -t 4 -b 512 -ub 512 -p 512 -n 128 -r 5 -o json 2> A01-001.log | Set-Content -Encoding utf8 A01-001.json

# 同配置单独测连续任务。只取 n_prompt=512 且 n_gen=128 的结果
.\llama-bench.exe -m "D:\models\q4.gguf" -ngl 99 -t 4 -b 512 -ub 512 -p 0 -n 0 -pg 512,128 -r 5 -o json 2> A01-001-pg.log | Set-Content -Encoding utf8 A01-001-pg.json
```

B2 的负载用 `-p 2048 -n 0 -b 2048`，逐次改 `-ub`。C1 的默认组删除 `-t 4`。A3 的默认组删除 `-ngl 99 -t 4 -b 512 -ub 512`，分段和连续两条命令都要删。默认组照样记录 JSON 里实际采用的参数。

B1 的质量测试用同一份团队自写的 UTF-8 中文文本，至少 4096 token，固定上下文 512、同一后端。三种精度各测一次，保留完整日志。记录作者、使用许可、文本哈希和实际 token 数。示例用 CUDA 版，另两次只换模型文件和输出名。

```powershell
.\llama-perplexity.exe -m "D:\models\f16.gguf" -f "D:\inputs\eval.txt" -c 512 -ngl 99 2>&1 | Set-Content -Encoding utf8 B01-ppl-f16.log
Get-FileHash -Algorithm SHA256 "D:\models\f16.gguf"
```

## 4. 数据怎么填

**每人复制一份 performance.csv**，保存为 `results/A/performance.csv`、`results/B/performance.csv` 或 `results/C/performance.csv`。B 另交 `results/B/models.csv` 和 `results/B/quality.csv`。原始命令、JSON、错误日志、显存采样放到 `raw/运行编号/`。CSV 统一 UTF-8、英文逗号、小数点用句点，数值不带单位。缺测留空，不写 0。

### 性能表 performance.csv

**同一台机器、同一轮、同一配置占一行。** 5 次重复填一组统计值。分段测试返回两条记录，按下面规则合并。需要验证耗时才补 PG 列。换配置或重新复测另起一行。

| CSV 列 | 填写方法 |
|---|---|
| run_id / phase | 唯一运行编号，如 A01-001。阶段填 pilot（调试）、formal（正式）或 verify（独立复测） |
| owner / device_id / experiment / role | 操作人 A、B 或 C，设备编号，实验编号 A1 至 C2，角色 baseline（基线）、candidate（候选）或 selected（推荐） |
| model_sha256 / quant / backend | 对照模型清单，填完整哈希、F16 / Q8_0 / Q4_K_M、CPU / CUDA。部分卸载也归 CUDA |
| threads / ngl / batch / ubatch | 从 JSON 的 n_threads、n_gpu_layers、n_batch、n_ubatch 读取。ngl 为工具记录的卸载设置，保留日志确认实际卸载 |
| prompt_tokens / gen_tokens / reps | 标准组填 512、128、5。B2 填 2048、0、5 |
| pp_tps / pp_sd | 找 n_prompt 大于 0 且 n_gen 为 0 的一条，取 avg_ts 和 stddev_ts，单位 token/s |
| tg_tps / tg_sd | 找 n_prompt 为 0 且 n_gen 大于 0 的一条，取 avg_ts 和 stddev_ts。B2 留空 |
| pg_ms / pg_sd_ms | 找两者都大于 0 的连续任务记录，avg_ns 和 stddev_ns 分别除以 1,000,000，得到毫秒。不能把分段结果当成连续实测 |
| vram_delta_mib | 每次只跑一个配置，用 nvidia-smi 每 200 毫秒采集整卡已用显存，运行期间采样最大值减去运行前 5 秒空闲均值。单位 MiB，属于估计值。CPU 留空 |
| status | ok、oom（内存或显存不足）、error。失败保留日志，不参与排名 |

### B 的模型清单与质量表

- **models.csv** 每个文件一行。写明精度、文件名、完整 SHA256、文件字节数除以 1,048,576 得到的 MiB、上游完整模型版本号。文件名统一为 `f16.gguf`、`q8.gguf`、`q4.gguf`。先交 Q4 行，随后补齐。
- **quality.csv** 每种精度一行。用模型哈希关联性能表。写运行编号、设备、模型哈希、精度、文件大小、测试文本哈希、上下文长度、PPL、相对变化百分数和状态。相对变化为 `(当前 PPL / F16 PPL - 1) × 100`，例如增加 2% 填 2。PPL 只反映这份文本上的预测表现。

## 5. 最后怎么验收

1. C 交付 `predict_time(input_len, output_len, pp_tps, tg_tps)`，返回**秒**。公式为输入长度除以 PP 速度，加上生成长度除以 TG 速度。速度缺失或为零时跳过该配置。预测秒数乘 1000 后再与 pg_ms 比较。
2. A 先固定演示条件。建议用新增显存预算 4096 MiB 和 PPL 相对 F16 增幅不超过 5% 作为小组测试场景。GPU 显存缺测、PPL 缺测、超限或运行失败的候选均排除。纯 CPU 方案无需独显预算。无解时报告无解。
3. A 只用 A01 正式数据排序，选预计总耗时最短的配置。独立复测默认组和推荐组，计算加速比 = 默认 pg_ms ÷ 推荐 pg_ms。若默认组超出预算，注明它不可行。若推荐更慢，照实报告。PG 不含分词和采样。
4. C 汇总时排除 pilot，分机器、负载和实验编号统计。三人分别提交自己的脚本、测试、复现说明、数据、图表和报告章节。报告中区分参数搜索和独立复测。

参考：[llama-bench 参数与 JSON 示例](https://github.com/ggml-org/llama.cpp/blob/master/tools/llama-bench/README.md) · [模型转换与量化](https://github.com/ggml-org/llama.cpp/blob/master/tools/quantize/README.md) · [质量评估](https://github.com/ggml-org/llama.cpp/blob/master/tools/perplexity/README.md)
