# 课程设计贡献记录（截至 2026-12-22）

按已存在的代码、实验日志与提交记录归纳实际任务及证据。组内 A/B/C 是分工代号，不代填姓名学号，不分配或虚构贡献比例；个人得分由教师独立核定。AI 辅助参与过脚本实现、运行、资料整理及审计，保留真实作者和 Git 历史。

| 日期 | 负责人 | 实际工作 | 可核验证据 |
|---|---|---|---|
| 12-16 | A（组长，Dot 协助） | M0：统一协作规范、模板、基线与分支 | [e8145f1](https://github.com/huangpaJames/qwen3-course-data/commit/e8145f1fa74a093a5f68d3c5504f70520cb211d0)、[规范](docs/Qwen3统一测试参数与协作流程.md) |
| 12-16 | A（Dot/Codex 协助） | M1：runner 与 CPU/CUDA 试跑、失败记录 | [5c66d82](https://github.com/huangpaJames/llama.cpp/commit/5c66d8214e014a5d542cd39198ae3f22ce5b3a77)、[环境](results/A/environment.md) |
| 12-16 | A（Dot/Codex 协助） | M2：GPU监测、卸载层数扫描、配置选择基础 | [f241b1d](https://github.com/huangpaJames/llama.cpp/commit/f241b1dd1f8038365f68fff68a02efc37ea2670f) |
| 12-17 至 12-20 | B（其文档注明 Codex 辅助） | F16/Q8/Q4 制备、量化与微批性能测试、质量评测试跑；统一权重后复测 13 条性能；原约定正式语料质量尚待补 | [B 代码 c819694 对应 aea5ed4](https://github.com/huangpaJames/llama.cpp/commit/aea5ed464612be558a18d827cbe7b6340f413701)、[B 资料](https://github.com/huangpaJames/qwen3-course-data/tree/data/b/delivery/B01-20261220-A006)、[组内 PR #2](https://github.com/huangpaJames/llama.cpp/pull/2) |
| 12-16 至 12-17 | C（WorkBuddy 协助） | CPU 编译、环境核对、Q4重建、线程扫描和预测、连续 PG 独立复测、汇总和图表 | [9382e7b](https://github.com/huangpaJames/llama.cpp/commit/9382e7b1f812650a6b8e54f447a884981a40d86f)、[C 报告](https://github.com/huangpaJames/qwen3-course-data/blob/data/c/report/C.md)、[组内 PR #1](https://github.com/huangpaJames/llama.cpp/pull/1) |
| 12-17 至 12-20 | A（Dot/Codex 协助） | M3：GPU卸载、三档精度复测，接入 C 预测并复核数据 | [0dbd768](https://github.com/huangpaJames/llama.cpp/commit/0dbd768170a78cba0b48bc466d870d4170fb55e6)、[A01-006](delivery/A01-006/) |
| 12-20 | A（Dot/Codex 协助） | M4/M5：A方替代语料三档PPL、按条件筛选、同机五轮交替 PG 独立复测与审计；不冒充 B 正式质量 | [f3e3d2d](https://github.com/huangpaJames/llama.cpp/commit/f3e3d2d65792ee93e1f3c93154eb06968e7778bf)、[A01-014](delivery/A01-014/)、[A01-023](delivery/A01-023/) |
| 12-22 | A（Dot/Codex 协助） | 同Q8公平基线扫描、脱敏交付；统一CLI的 probe、plan、replay、calibrate、verify；GPU和CPU实测及测试 | [A01-033](delivery/A01-033/)、[a1dbd25](https://github.com/huangpaJames/llama.cpp/commit/a1dbd253e24eecacc7636f7d4e11af9549a050e4)、[A01-065](delivery/A01-065/)、[7ca31b9](https://github.com/huangpaJames/llama.cpp/commit/7ca31b98f1b7d5cce269dd7ce3aeddf970d6e98b)、[A01-067](delivery/A01-067/) |
| 12-22 | A（统筹，Dot 协助） | 三方无冲突合并 course、70项测试和远端树完整性核验；保留全部原文件及提交历史 | [b683074](https://github.com/huangpaJames/llama.cpp/commit/b68307447c20010ac9287bbc9415e4e173274f06) |

B、C的原始资料分别保留在 data/b 与 data/c；报告章节、证据和实际贡献以对应历史为准。原先 C 在资料分支的历史记录见 [data/c/contributions.md](https://github.com/huangpaJames/qwen3-course-data/blob/data/c/contributions.md)。上游 PR 与组内合并不同，必须提供实际公开 PR 链接和审查记录，不能推定已被合并。
