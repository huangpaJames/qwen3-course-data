# 课程设计资料来源与版本

## 软件及代码

| 资料 | 精确版本/链接 | 许可与用途 |
|---|---|---|
| llama.cpp | [b13361](https://github.com/ggml-org/llama.cpp/releases/tag/b13361)，原提交 [96ffc6887](https://github.com/ggml-org/llama.cpp/commit/96ffc6887ffc1661383339799b5ec9133230cc09) | [MIT 许可证](https://github.com/ggml-org/llama.cpp/blob/96ffc6887ffc1661383339799b5ec9133230cc09/LICENSE)。本课程在 fork 上扩展；实际测试程序固定基线 |
| 课程整合 | [course b68307447](https://github.com/huangpaJames/llama.cpp/commit/b68307447c20010ac9287bbc9415e4e173274f06) | A、B、C开发提交与历史全量保留；组员脚本及AI辅助说明见 [贡献记录](contributions.md) |
| Windows CUDA 12.4 预编译包与运行库 | [上游 b13361 发布资产](https://github.com/ggml-org/llama.cpp/releases/tag/b13361)，[A01-003 校验](raw/A01-003/provenance.json) | A 的 GPU 实测；本地 Toolkit 13 初始化失败未计入 GPU 性能。CPU 构建与 C 环境见各自记录 |
| C CPU 预测函数 | [9382e7b1f](https://github.com/huangpaJames/llama.cpp/commit/9382e7b1f812650a6b8e54f447a884981a40d86f) | C 对自己数据的线程实验及 A 的同配置 PP/TG 预测 |

## 模型和数据

- [Qwen/Qwen3-1.7B 固定 revision](https://huggingface.co/Qwen/Qwen3-1.7B/tree/70d244cc86ccca08cf5af4e1e306ecf908b1ad5e)，Apache-2.0（版本页面核验）。F16 转换和 GGUF 量化按 [B 的脚本及说明](https://github.com/huangpaJames/llama.cpp/blob/course/README-B.md)，课程 b13361。
- [最终三档权重清单](delivery/A01-014/models.csv) 与 [B A006 清单](https://github.com/huangpaJames/qwen3-course-data/blob/data/b/delivery/B01-20261220-A006/performance/results/B/models.csv) 匹配；C 的 Q4 与该清单同 SHA256。三档权重不随代码库上传。旧 B 批次模型不同，仅保存历史。
- M1 早期试跑另用 [Qwen 官方 ModelScope Q8 GGUF](https://modelscope.cn/models/Qwen/Qwen3-1.7B-GGUF/resolve/master/Qwen3-1.7B-Q8_0.gguf)，SHA256 `061b54daade076b5d3362dac252678d17da8c68f07560be70818cace6590cb1a`；仅 pilot，区别于上述统一权重。
- A 方质量补测：最高人民检察院网站刊载 [《中华人民共和国民法典》](https://www.spp.gov.cn/spp/zdgz/202006/t20200602_463886.shtml) 第一至二百条，2020 年 5 月 28 日通过，保留法律正文，非原约定团队自写语料。权利依据：[《中华人民共和国著作权法》第五条](https://wb.flk.npc.gov.cn/flfg/PDF/3d00c03d87cf4863878081a3e1b54638.pdf#page=2) 法律正文不属于该法适用范围。原文来源与选段规则、文本 SHA256、程序 SHA256 见 [source.json](delivery/A01-014/inputs/source.json)，本次版本以冻结原文为准，2026-12-22 组内确认采用该样本作为课程正式质量评测；[认可记录](docs/质量评测验收.md)。报告不得将其 PPL 外推为普遍问答正确率。
- B 历史质量输入与 AI pilot 见相应资料分支，不能当成正式质量结果。当前选择的是上述 A 方已补测、组内已认可的冻结样本；不改写 B 的历史交付。

## 其他材料及限制

A/B/C 的测试日志、原始 JSON、CSV 和图表是项目实测及其计算衍生材料，按各批 README、哈希及代码溯源。旧分支/历史文件含局部本机路径和设备标识，不代表已获成员公开许可。公开前核验历史、许可及个人信息；无需上传模型/二进制。报告也应注明 AI 辅助范围和实际运行证据。组成与体系结构术语与评分标准以教师课件第8讲第63、68—70页和学习通提交模板为依据，不擅自公开课程原稿。
