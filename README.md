# Qwen3-1.7B 量化与推理优化｜资料仓库

课程设计题目（一）第4项。核心代码已整合到 [course](https://github.com/huangpaJames/llama.cpp/tree/course)，整合提交 [b68307447](https://github.com/huangpaJames/llama.cpp/commit/b68307447c20010ac9287bbc9415e4e173274f06)。从 [课程验收指引](https://github.com/huangpaJames/llama.cpp/blob/course/COURSE.md) 开始复现，再看下列原始材料及真实结果。

## 关键结论

| 方向 | 有效对照 | 实测结论 | 证据 |
|---|---|---|---|
| A GPU 卸载 | 同机同 Q4、CPU 与全 GPU | PG 9179.38 → 779.70 ms（后端迁移） | [A01-006](delivery/A01-006/README.md) |
| B 量化 | B01 同机 F16 与 Q4 | 独立复测 TG 约 2.71 倍、显存增量减少 59.5%；质量代价需另外评测 | [B 对齐批次](https://github.com/huangpaJames/qwen3-course-data/tree/data/b/delivery/B01-20261220-A006) |
| C CPU | C01 默认 8 线程与推荐 4 线程 | PG 10628.74 → 9328.73 ms，减少 12.2% | [C 报告](https://github.com/huangpaJames/qwen3-course-data/blob/data/c/report/C.md) |
| A 质量筛选 | F16 参考、Q8/Q4 相同语料 | PPL 增幅 Q8 0.95%、Q4 22.40%；5% 门槛下 Q8 通过但仍比默认 Q4 慢 44.96% | [A01-014](delivery/A01-014/README.md)、[A01-023](delivery/A01-023/README.md) |
| A 同精度配置 | 同 Q8、同机、512/2048+128 | 新参数未达到 1.01 倍门槛，保留默认 | [A01-033](delivery/A01-033/README.md) |
| 统一工具 GPU/CPU | 默认与 4 线程，新独立运行 | GPU 512+128：1146.03 vs 1141.34 ms；CPU 64+8：1122.80 vs 1151.67 ms；两者都保留默认 | [A01-065](delivery/A01-065/README.md)、[A01-067](delivery/A01-067/README.md) |

质量采用 A 方《民法典》第一至二百条补测；2026-12-22 组长确认组员同意作为正式课程质量样本，替代原团队自写语料约定。[组内认可记录](docs/质量评测验收.md)，保留冻结实验的历史表述及 A 方贡献。C CPU 轻量试验不可与 512+128 排名。B 微批 1024 的独立复测未超过默认；旧权重批次及 pilot 不参与正式结论。不能将多个设备的速度直接相除。完整溯源见 [sources.md](sources.md)。

## 按成员查资料

- A： [环境与试跑](results/A/environment.md)；[独立性能](delivery/A01-006/)；[质量与筛选](delivery/A01-014/)；[交替复测](delivery/A01-023/)；[同精度扫描](delivery/A01-033/)；[统一工具 GPU](delivery/A01-065/) 与 [CPU](delivery/A01-067/)。每批按自己的 README、日志和校验表阅读。
- B： [统一权重批次和模型清单](https://github.com/huangpaJames/qwen3-course-data/tree/data/b/delivery/B01-20261220-A006)（13 条性能记录；同权重版本）；[data/b](https://github.com/huangpaJames/qwen3-course-data/tree/data/b) 另保留旧批次和 AI pilot，未提供原约定正式质量表。
- C： [data/c](https://github.com/huangpaJames/qwen3-course-data/tree/data/c)；[线程实验性能](https://github.com/huangpaJames/qwen3-course-data/blob/data/c/results/C/performance.csv)、[图表](https://github.com/huangpaJames/qwen3-course-data/tree/data/c/figures/C)、[报告](https://github.com/huangpaJames/qwen3-course-data/blob/data/c/report/C.md)。C 原报告的待 A/B 交付描述是历史快照；A 最新联合复核见 A01-006 与 A01-014。

## 规范、贡献及复现

- [统一测试参数与协作流程](docs/Qwen3统一测试参数与协作流程.md)
- [三人分工](docs/三人分工.md)
- [实际贡献及 AI 协助披露](contributions.md)
- [模型、软件与输入来源许可](sources.md)
- [代码使用说明与复现](https://github.com/huangpaJames/llama.cpp/blob/course/COURSE.md)

在仓库根目录运行 `python -B delivery/A01-023/recompute.py`，在 delivery/A01-033 目录运行 `python -B verify.py`。保留原始字节。代码与资料库分开，B/C 原资料分支未删除、未改写。本库的报告目录暂未放最终 PDF，报告需按老师模板定稿后交付；不以历史或 pilot 数据冒充新正式数据。
