# 课程设计贡献记录

A 的远端开发分支是 `feat/runner`。B、C 的分支及各自交付见 [三人分工](docs/三人分工.md)。

完成一项工作后，在下表登记负责人、工作内容和对应证据。代码工作可链接提交或 PR，实验及文档可填写资料仓库中的相对路径。

| 日期 | 贡献者 | 工作内容 | 证据 |
| --- | --- | --- | --- |
| 2026-12-16 | A 负责（Dot 协助仓库操作与入库） | M0：统一协作规范与模板入库、确认课程基线及三人分支 | [资料提交 e8145f1](https://github.com/huangpaJames/qwen3-course-data/commit/e8145f1fa74a093a5f68d3c5504f70520cb211d0)；[基线和分支](sources.md) |
| 2026-12-16 | A 负责（Dot/Codex 协助实现与试跑） | M1：统一 runner、自动化测试、Q8 CPU/CUDA 试跑以及失败记录 | [环境与证据索引](results/A/environment.md)；代码提交及 PR 链接待实际提交后补录 |
| 2026-12-16 | C 负责（WorkBuddy 协助脚本落地、构建、环境检查与试跑） | C 预实验（B 的 Q4 交付前）：线程扫描/耗时预测/汇总脚本与自测、b13361 CPU 版编译、环境与供电记录、官方 Q8 pilot（仅调试） | [PR #1](https://github.com/huangpaJames/llama.cpp/pull/1)；[环境记录](results/C/environment.txt)；[报告](report/C.md)；pilot 原始记录 `raw/C01-pilot-20261216-211023`；C1/C2 正式数据与 A 的复核待 B 的 Q4 交付后补录 |

| 2026-12-17 | C 负责（WorkBuddy 协助模型重建、运行、作图与文档） | C 正式 C1/C2：Q4_K_M 下 5 档线程扫描（默认 8/1/2/4/16）、分段复测、默认与推荐(4 线程) PG 连续实测、预测误差与加速比、图表；A 复核待 A 正式数据 | [PR #1](https://github.com/huangpaJames/llama.cpp/pull/1)；[资料 PR #1](https://github.com/huangpaJames/qwen3-course-data/pull/1)；[报告](report/C.md)；[环境记录](results/C/environment.txt)；[复核记录](results/C/recheck-A.md)；`results/C/performance.csv`、`results/C/validation-C01-C1-20261217-202037-911612.csv`、`figures/C/`；原始记录 `raw/C01-C1-*`、`raw/C01-C2-*`、`raw/C01-regen-20261217-201903` |
