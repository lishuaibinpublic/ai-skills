---
name: design-review
version: 2.2.0
author: Hermes Agent
license: MIT
homepage: https://github.com/lishuaibin/ai-skills/tree/main/skills/design-review
emoji: 🏗️
description: |
  Use when user asks to review, check, audit, or assess a design document
  (概要设计/架构设计/技术方案). Also use when user mentions 审查概要设计,
  评审设计文档, 架构评审, 技术方案审查, design review, /review design,
  or asks '这个设计文档有什么问题'. Should be used AFTER prd-review passes.
  Do NOT use for reviewing PRDs, for reviewing code, or when the document
  is not based on the 14-chapter design template.
trigger_keywords:
  - 审查概要设计
  - 评审设计文档
  - 架构评审
  - 技术方案审查
  - design review
  - /review design
metadata:
  tags: [design-review, architecture-review, document-review, quality-check, chinese]
  related_skills: [prd-review, ubiquitous-language, feishu-integration]
---

# 概要设计文档审查 Skill v2.2

## Overview

对基于 14 章+3 附录模板的概要设计文档执行 **8 维度结构化审查**，涵盖 PRD 六维追溯、ADR 质量审查、STRIDE 安全建模、9 类架构图完整性、迁移/监控可执行性。输出含加权评分和四级严重度的问题清单。

核心原则：**PRD 追溯 > 架构自洽、ADR 诚实度 > ADR 数量、可执行性 > 完整性。**

## 快速开始

```
触发条件：用户要求审查概要设计/架构设计/技术方案文档
前置条件：关联 PRD 已通过 prd-review 审查（PRD 基线不可靠则设计审查不可信）
输入要求：概要设计文档全文 + 关联 PRD 文档（用于跨文档引用验证）
```

**不要使用**：
- 审查 PRD 需求文档（用 `prd-review` Skill）
- 审查代码（用 code review 流程）
- 文档不基于 14 章模板时（先确认文档结构）

---

## 审查流程

### Step 0: 判定文档规模 → 选协议

运行 `scripts/size-check.sh <design_doc>`：

| 文档规模 | 协议 | 方式 |
|---|---|---|
| < 2000 行 | **标准流程** | 全文加载 → Agent 直接审查 |
| 2000-20000 行 | **v2 分层** | Phase -1 预提取 → Tier 0-3 + 质量门 |
| > 20000 行 / > 10MB | **v3 混合** | 先跑脚本流水线（0 token）→ 再跑 LLM 语义审查 |

**v3 脚本流水线（超大文档专用）**：
```bash
python3 scripts/id-extractor.py design.md --json > /tmp/layer1-ids.json
python3 scripts/structure-checker.py design.md --json > /tmp/layer1-struct.json
python3 scripts/placeholder-counter.py design.md --json > /tmp/layer1-placeholders.json
python3 scripts/risk-scorer.py /tmp/layer1-ids.json --top 10 --json > /tmp/layer1-risks.json
```

### Step 1: 执行 8 维度审查

对照 `references/review-checklist.md`（110+ 项）逐项检查。

| 维度 | 检查要点 | 权重 |
|------|---------|------|
| ① 文档元数据与合规性 | 版本格式、关联 PRD 必填、ADR 状态一致性 | 8.3% |
| ② ID 与跨文档引用 | 7 种设计 ID + 17+ 条内部引用 + 6 项跨文档 PRD 引用验证 | 15% |
| ③ 图表代码化与架构 | 9 类架构图齐全性 + 纯图片检测 + Mermaid/mxGraphModel 校验 | 15% |
| ④ PRD 六维追溯 | D/B/INT/EX/R/G 全覆盖，P0 功能缺失 = 🔴 | 15% |
| ⑤ ADR 质量审查 | 9 字段完整性 + 替代方案 ≥2 + 实质性放弃原因 + 决策落地 | 15% |
| ⑥ 规范与逻辑闭环 | 31 条填写规范 + 6 条黄金闭环链 | 15% |
| ⑦ 安全与可执行性 | STRIDE 6 维全量 + 4 层安全方案 + 迁移/监控/幂等可执行性 | 8.3% |
| ⑧ 质量清单+填充度 | 附录三 27 项自动化 + 9 类架构图填充率 | 8.3% |

**详细方法论** → `references/review-methodology.md`

### Step 2: 输出审查报告

严格按 `references/report-template.md` 格式输出。**报告模板为全局唯一权威源。**

**严重度定义**：

| 等级 | 标识 | 触发条件 |
|------|------|---------|
| 阻断 🔴 P0 | 必须修复 | P0 功能无设计 / STRIDE 缺维 / ADR 缺关键字段 / 9 类架构图缺 3+ |
| 重要 🟠 P1 | 强烈建议 | 迁移方案不可执行 / 安全方案不完整 / 图表交叉不一致 / ADR 负面后果缺失 |
| 建议 🟡 P2 | 建议修复 | 图表占位符 / 接口幂等性未标注 / ADR 必要性缺失 / 架构图节点 < 5 |
| 提示 🔵 P3 | 可选 | Mermaid 节点命名 / 术语可完善 / 阅读指南可细化 |

---

## 内联精简版报告模板

完整模板见 `references/report-template.md`，以下为关键结构参考：

```markdown
# 概要设计审查报告 v2.2

**文档**：《{title}》  **关联 PRD**：《{prd}》V{ver}
**审查时间**：{date}  **审查引擎**：Hermes Agent Design Review v2.2

## 📊 综合评分：{score} / 10
| 维度 | 分数 | 权重 | 加权 | 状态 |
|:---|---:|---:|---:|:---|
| ①-⑧ | ... | 8.3%/15% | ... | ✅/⚠️/🔴 |

综合评分 = ②③④⑤⑥ ×15% + ①⑦⑧ ×8.3%

## 📋 PRD 追溯统计
| 维度 | 覆盖/总数 | 未覆盖项 |
|:---|:---|:---|
| D/B/INT/EX/R/G | ... | ... |

## 📋 填充度统计
- 【待补充】N 处 | 9类架构图 X/9 | ADR N 条

## 🔴 P0 阻断 | 🟠 P1 重要 | 🟡 P2 建议 | 🔵 P3 提示
> **[维度-编号] 标题**
> - 位置 / 影响 / 建议

## 📋 附录三质量检查结果
| 类别 | 通过/总数 |
|:---|:---|
| PRD覆盖 | X/6 |
| 结构完整性 | X/12 |
| 规范性 | X/9 |

## 📌 审查摘要
{总结 + Top3问题 + 评审建议}
<!-- ✅可提交 | ⚠️修复P0/P1后提交 | ❌不建议提交 -->
```

---

## 评分锚点

```
9-10  无任何问题
7-8   有少量 🟡/🔵，无 🔴/🟠
5-6   有 1-2 个 🔴 或 ≥5 个 🟡
3-4   有 3+ 个 🔴
1-2   维度几乎缺失

综合评分 = ②③④⑤⑥ ×15% + ①⑦⑧ ×8.3%
```

---

## Skill 联动

| Skill | 联动方式 |
|-------|---------|
| **prd-review** | 前置依赖：PRD 先通过审查 → 本 Skill 再审查设计文档 |
| **ubiquitous-language** | 设计术语 (1.5) 与 PRD 不一致 → 提取统一语言词汇表 |
| **to-issues** | 🔴 阻断项 → 自动转为架构评审 issue |

---

## Common Pitfalls

| 错误 | 正确做法 |
|------|---------|
| PRD 未通过审查就审查设计文档 | 先跑 `prd-review`，确认无阻断项 |
| 跳过大文档协议直接加载 5000 行文档 | 必须先跑 `size-check.sh` |
| ADR 替代方案"不考虑"被放过 | "不考虑" = 🔴 阻断，必须实质性放弃原因 |
| STRIDE 只检查 5 维漏了"抵赖" | 抵赖(Repudiation)最易遗漏，必须 6 维全量 |
| 9 类架构图有缺失只标记 🟡 | 缺任何一类 = 🔴（4.2-4.10 全必备） |
| 迁移方案只看回滚不看可执行性 | 回滚须有触发条件+具体操作+RTO 数值 |
| 不验证 ADR 决策是否落地 | ADR-001 选 OceanBase → 8.1 是否真的用 OceanBase |
| 只读设计文档不读关联 PRD | 维度④需跨文档验证 D/G/INT/EX/R 真实存在 |
| 子 Agent 分派后不验证报告完整性 | 主 Agent 必须检查 8 维度全有评分 |

---

## Verification Checklist

- [ ] Step 0 已执行：协议已选定
- [ ] PRD 文档已加载（跨文档引用验证）
- [ ] v3 超大文档：4 个脚本已全部执行
- [ ] 8 维度全部有评分
- [ ] 每个 🔴 问题有位置引用 + 原文证据
- [ ] PRD 追溯统计有六维数据（D/B/INT/EX/R/G）
- [ ] 填充度统计有 9 类架构图填充数 + ADR 条数
- [ ] 附录三质量检查结果有通过/总数
- [ ] ADR 审查：每个 ADR 替代方案质量已判断
- [ ] STRIDE 审查：6 维已逐项检查无遗漏
- [ ] 迁移审查：回滚方案可执行性已验证
- [ ] 审查摘要含"是否可提交架构师评审"明确建议

---

## 参考文件

| 文件 | 内容 |
|------|------|
| `references/review-methodology.md` | 8 维度审查方法论详解 |
| `references/review-checklist.md` | 110+ 项审查检查清单 |
| `references/reviewer-prompt.md` | Reviewer 子 Agent 提示词模板 |
| `references/report-template.md` | 审查报告输出模板（唯一权威源） |
| `scripts/size-check.sh` | 文档大小检测 → 自动选协议 |
| `scripts/id-extractor.py` | v3：7 种设计 ID + PRD 引用 ID 提取 |
| `scripts/structure-checker.py` | v3：14 章结构 + 9 类架构图 |
| `scripts/placeholder-counter.py` | v3：占位符统计 + 填充率 |
| `scripts/risk-scorer.py` | v3：高风险区域评分 |
