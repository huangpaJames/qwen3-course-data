# A01 独立 M3 检查点

2026-12-17 22:39–22:45 本机完成。仅 A 性能，禁止跨组质量联评。未启动 M4。
本地清单 models-A01-006.csv 记录完整 SHA256，源为 Qwen/Qwen3-1.7B 70d244cc86ccca08cf5af4e1e306ecf908b1ad5e。b13361 本地 CPU Release 与官方 CUDA 12.4，RTX 4060 Laptop，566.07。

- raw/A01-006 至 010 为 Q4 CPU、CUDA 7/14/21/29 层，010 兼作 A2 Q4。
- 011 为默认 CUDA，14 线程，batch 2048，ubatch 512，独立 probe 验证 29/29 层。
- 012、013 为 A2 F16、Q8_0 全卸载。固定组 4 线程，batch 与 ubatch 均 512。
- PP512、TG128、实测 PG512+128 各 5 次，共 120 样本。probe 不计。8 组审计及 27 项测试通过，旧 performance.csv 未改。
- 汇总见 standalone-performance.csv，图见 figures/A/standalone-*.png。下一候选编号 014，运行前再查冲突。

在课程根目录复核

    python -B llama.cpp/scripts/audit_m3.py qwen3-course-data/delivery/A01-006/results/A/m3-A01-006.json
    python -B -m unittest discover -s llama.cpp/scripts -p 'test_*.py'

原始入口为 python -B llama.cpp/scripts/m3.py --standalone --start 6。编号已占用。
联评前须核验 B 统一模型、正式 eval.txt、quality.csv 及原始 PPL 日志，不能按量化名称直接关联。
