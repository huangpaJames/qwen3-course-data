# A01 独立性能交付索引

[精确拟提交清单](FILES.txt) 按两仓库根目录分别列出。代码基于 feat/runner 的 f241b1dd，资料基于 main 的 7a0b1474。资料只提交本目录。根目录下原始工作副本、本地模型、缓存、试跑及旧交接说明均不在清单内。

[性能表](results/A/standalone-performance.csv) · [模型清单](results/A/models-A01-006.csv) · [批次](results/A/m3-A01-006.json) · [预测](results/A/prediction-A01-006.json) · [原始记录](raw/) · [卸载图](figures/A/standalone-offload.png) · [精度图](figures/A/standalone-precision.png)

A1 为 006–010，A2 为 010、012、013，A3 为 011。Q4 手动全卸载 779.696 ms，默认 792.267 ms，按默认耗时计算差约 1.59%。两组参数不同，本批次差异不能当成最终提速。C 函数在八行的 MAPE 为 4.82%。未接入 B 正式质量，禁止用本批次做联合裁决。冻结正式候选后另取新编号，默认与候选各独立复测五次。

副本仅从日志与批次元数据中去掉工作区绝对前缀、将本机解释器路径简写为 python，预测文件按副本重新生成。样本和结果未改。manifest 字段记录构建来源，审计读取包内 models-A01-006.csv。.gitattributes 在本目录禁用换行转换以保持哈希。

## Windows PowerShell 复核

两仓库并列，在共同父目录执行，需 Python 3.11+、matplotlib。先按代码仓库 scripts/M3.md 和 M4.md 准备环境。缺 C 提交时从 huangpaJames/llama.cpp 获取，以下假定 origin 指向该仓库。无需合并。

    git -C llama.cpp fetch --no-tags origin refs/pull/1/head
    git -C llama.cpp cat-file -e 9382e7b1f812650a6b8e54f447a884981a40d86f:predict.py

若 PR 后续改写且上述检查失败，可尝试按提交获取。对象仍不可用时需取得原提交，禁止替换预测函数。

    git -C llama.cpp fetch --no-tags origin 9382e7b1f812650a6b8e54f447a884981a40d86f

复核无需模型。重绘会写回图表，建议在副本执行。

    $batch = 'qwen3-course-data/delivery/A01-006/results/A/m3-A01-006.json'
    python -B llama.cpp/scripts/audit_m3.py $batch
    python -B llama.cpp/scripts/main.py $batch
    python -B llama.cpp/scripts/plot_m3.py $batch
    python -B -m unittest discover -s llama.cpp/scripts -p 'test_*.py'
