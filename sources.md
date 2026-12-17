# 课程设计资料来源

## llama.cpp 代码基线

| 项目 | 记录 |
| --- | --- |
| 官方仓库 | [ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp) |
| 课程 Fork | [huangpaJames/llama.cpp](https://github.com/huangpaJames/llama.cpp) |
| 上游版本标签 | [`b13361`](https://github.com/ggml-org/llama.cpp/releases/tag/b13361) |
| 课程基线分支 | `course` |
| 开发分支 | A：`feat/runner`；B：`feat/quant`；C：`feat/cpu` |
| 基线提交 | [96ffc6887ffc1661383339799b5ec9133230cc09](https://github.com/ggml-org/llama.cpp/commit/96ffc6887ffc1661383339799b5ec9133230cc09) |
| 核验日期 | 2026-12-16 |

## 后续资料

记录项目实际采用的模型、数据和参考文献，注明版本或修订号。

| 资料 | 来源链接 | 版本或修订号 | 用途 |
| --- | --- | --- | --- |
| Qwen3-1.7B-Q8_0.gguf | [Qwen 官方 ModelScope](https://modelscope.cn/models/Qwen/Qwen3-1.7B-GGUF/resolve/master/Qwen3-1.7B-Q8_0.gguf) | SHA-256：61b54daade076b5d3362dac252678d17da8c68f07560be70818cace6590cb1a | M1 试跑，不是 B 的正式 Q4 |
| CUDA 12.4 Windows x64 程序和配套运行库 | [llama.cpp 官方发布](https://github.com/ggml-org/llama.cpp/releases/tag/b13361) | 13361；[A01-003 校验记录](raw/A01-003/provenance.json) | RTX 4060 的 M1 GPU 试跑 |
| C 的 CPU 线程扫描与耗时预测脚本 | [PR #1](https://github.com/huangpaJames/llama.cpp/pull/1) | 提交 9382e7b1f（基线 b13361） | C1/C2 正式实验、predict_time 交接 |
| Qwen3-1.7B 源权重（HF） | [Qwen/Qwen3-1.7B](https://huggingface.co/Qwen/Qwen3-1.7B/tree/70d244cc86ccca08cf5af4e1e306ecf908b1ad5e)，官方 ModelScope 镜像下载 | revision `70d244cc86ccca08cf5af4e1e306ecf908b1ad5e`；9 个文件逐个按官方公布 SHA256 校验 | C 按 B 的 `prepare_model.ps1` 流程重建 Q4_K_M 的输入（B 的正式文件与清单尚未交付） |
| C 本机重建的 Qwen3-1.7B-Q4_K_M | 由上述源权重经 `convert_hf_to_gguf.py --outtype f16` 与 b13361 `llama-quantize Q4_K_M` 生成 | `D:\weights\q4.gguf`，1,282,444,928 字节，SHA256 `02bbad2b0e0841fdec6af84d55bc96f76ea1bd567e907eb619b2717836c01a40`；日志 `raw/C01-regen-20261217-201903/` | 用于 C1/C2；待 B 的 `results/B/models.csv` 正式核对哈希（本地临时清单未提交，非 B 交付物） |
