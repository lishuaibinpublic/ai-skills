# 大文档审查分层协议

详细协议内容见：`~/.qoder/skills/large-doc-review-protocol.md`

本 Skill 支持三层协议，按文档大小自动选择：

| 文档规模 | 协议 | Token | 语义质量 |
|---|---|---|---|
| < 2000 行 | 标准流程 — 全文加载 + 1 Agent | ~30K | 100% |
| 2000-20000 行 | v2 分层 — Phase -1 提取 + 5 Tier + 3 质量门 | ~50K | ~95% |
| > 20000 行 / > 10MB | v3 混合 — Layer 1 脚本(0 token) + Layer 2 LLM 采样(~30K) | ~30K | 结构 100% + 语义 ~80% |

v3 脚本工具集位于 `scripts/` 目录：`id-extractor.py`, `structure-checker.py`, `placeholder-counter.py`, `risk-scorer.py`。
所有脚本零 LLM token 消耗，可处理 100MB+ 文档。
