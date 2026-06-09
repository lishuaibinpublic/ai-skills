# 大文档审查分层协议

参见 prd-review Skill 的同名参考文件。本协议为 prd-review 和 design-review 两个 Skill 共享。

## 概要

PRD/概要设计文档 > 2000 行时，启用 4 层分块审查：

| Tier | 依赖 | Token | 执行方式 |
|------|------|-------|---------|
| Tier 0 元数据层 | 仅需文档元数据 | < 50 | 主 Agent 直接判定 |
| Tier 1 索引层 | 仅需章节索引+ID清单 | < 500 | 主 Agent 直接判定 |
| Tier 2 章节层 | 逐章加载原文 | ~300/章 | dispatch Chapter Reviewer (可并行) |
| Tier 3 交叉验证层 | 仅需断言集 | ~8K | dispatch Cross-Validator |

核心创新：**断言集**——从各章提取可验证陈述，在断言层做交叉比对，不需要加载全文。只在发现冲突时按行号回溯原文片段。

## Phase -1 预提取 (Extractor Agent)

产出 `deliverables/design-index.md` (≤ 500 行):
- A. 文档元数据 (版本/状态/关联PRD/ADR状态)
- B. ID 全量清单 (7种ID + PRD引用ID)
- C. 章节索引 (14章的章节号→标题→行号)
- D. **断言集** — 关键。提取示例: "SD-001 目标 P99≤200ms", "ADR-001 选 OceanBase", "4.5 定义 3 个限界上下文", "4.4.2 定义 SVC-001/SVC-002/SVC-003"
- E. 图表位置 (9类架构图 + 补充图表)
- F. 占位符统计

## 设计文档特有断言簇

| 断言簇 | 检查内容 |
|--------|---------|
| PRD 追溯 | D-XXX/B-XXX/INT-XXX/EX-XXX/R-XXX/G-XXX 覆盖断言 vs 附录一追溯矩阵 |
| 服务闭环 | 4.4.2 SVC 断言 vs 5.2 建模断言 |
| 接口闭环 | 5.2.1.2 接口断言 vs 6.1 API 断言 |
| ADR 落地 | ADR 决策断言 vs 技术实现断言 |
| STRIDE | STRIDE 表断言 (逐一检查 6 维) |
| 迁移可执行 | 迁移阶段 ≥ 2、回滚有 RTO |
| 架构图一致 | 架构图实体断言 vs 清单表实体断言 |

Token 节省: 5000 行文档全文加载 ~80K → 分层方案 ~43K (节省 46%)
