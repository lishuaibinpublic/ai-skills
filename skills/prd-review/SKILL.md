---
name: prd-review
version: 2.2.0
author: Hermes Agent
license: MIT
emoji: 🔍
description: |
  对基于七层架构模板的 PRD 文档执行 8 维度 70+ 项结构化审查，输出含加权评分和四级严重度的问题清单。
  支持标准文档（Agent 直接审查）、大文档（分层协议）、超大文档（脚本+LLM 混合流水线，零质量损失）。
  审查通过后可联动 design-review 进行概要设计审查，形成文档链质量守护闭环。
  Use when user asks to review/check/audit a PRD, 审查PRD, 评审PRD, PRD质量检查, 产品文档评审, /review PRD, PRD预审, 需求文档完整性检查.
  Do NOT use for writing PRDs, reviewing code, or documents not based on the 7-layer PRD template.
trigger_keywords: [审查PRD, 评审PRD, PRD质量检查, 产品文档评审, 检测PRD漏洞, /review PRD, PRD预审, 需求文档完整性检查, PRD review, review PRD, PRD审查, 检查需求文档]
metadata:
  tags: [prd, review, document-review, quality-check, product, chinese]
  related_skills: [ubiquitous-language, feishu-integration, design-review]
---

# PRD 文档审查 Skill (v2.2)

## 快速开始

**触发条件**：用户要求审查/检查/评审 PRD 文档，或说"帮我看下这个 PRD"、"检查一下需求文档"、"/review PRD"。

**输入要求**：PRD 文档内容（文件路径或飞书链接）。若未提供，提示"请提供 PRD 文档链接或文件路径"。

**不要使用**：编写 PRD（用 `prd-write`）、审查代码/技术方案（用 `design-review`）、非七层架构 PRD 模板。

**核心原则**：全量扫描 > 抽样检查、交叉验证 > 孤立检查、ID 追溯 > 语义猜测。

---

## 审查流程

### Step 0: 判定文档规模 → 选协议

运行 `scripts/size-check.sh <prd_path>`：

| 文档规模 | 协议 | 方式 |
|---|---|---|
| < 2000 行 | **标准流程** | 全文加载 → Agent 直接审查 |
| 2000-20000 行 | **v2 分层** | Phase -1 预提取 → Tier 0-3 分层审查 |
| > 20000 行 / > 10MB | **v3 混合** | 先跑脚本流水线（0 token）→ 再跑 LLM 语义审查 |

**v3 脚本流水线（超大文档专用）**：
```bash
python3 scripts/id-extractor.py doc.md --json > /tmp/layer1-ids.json
python3 scripts/structure-checker.py doc.md --json > /tmp/layer1-struct.json
python3 scripts/placeholder-counter.py doc.md --json > /tmp/layer1-placeholders.json
python3 scripts/risk-scorer.py /tmp/layer1-ids.json --top 10 --json > /tmp/layer1-risks.json
```

### Step 1: 执行 8 维度审查

对照 `references/review-checklist.md` 逐项检查。

| 维度 | 检查要点 | 权重 |
|------|---------|------|
| ① 文档元数据与结构 | 版本格式、状态合法、作者≠审核人、BRD 关联、修订记录 | 8.3% |
| ② ID 体系交叉验证 | 12 种 ID + E-XXX 引用标签 + 17 条跨章节引用 + 悬空引用 | 15% |
| ③ 图表代码化与一致性 | 图片占位符、mxGraphModel XML/Mermaid 校验、泳道图↔描述表 | 15% |
| ④ 跨章节逻辑闭环 | 痛点→目标→验收、场景→功能→设计、角色一致性、范围冲突 | 15% |
| ⑤ 填写规范符合性 | SMART、P0/P1/P2 优先级、9 列字段表、ERR 格式、23 条规范 | 15% |
| ⑥ 信息填充度 | 5 类占位符统计、核心章节填充率、空白模板检测 | 15% |
| ⑦ 附录二质量清单 | 22 项自动化（BRD 映射 8 + 结构 9 + 规范 5） | 8.3% |
| ⑧ 可读性与专业度 | 模糊表述检测、不可验证需求检测、术语一致性 | 8.3% |

**详细方法论** → `references/review-methodology.md`

### Step 2: 输出审查报告

严格按 `references/report-template.md` 格式输出。精简版内联模板：

```markdown
# PRD 审查报告
**文档**：《{prd_title}》 | **审查引擎**：Hermes Agent PRD 审查引擎 v2.2 | **日期**：{review_date}

## 📊 综合评分：{overall_score} / 10
| 维度 | 分数 | 权重 | 加权 | 状态 |
|:---|---:|---:|---:|:---|
| ①~⑧ | {s1}~{s8} | ... | ... | ✅/⚠️/❌ |

## 📋 填充度统计
- 【待补充】：{n} 处 | 【待业务确认】：{n} 处 | 核心章节填充率：{rate}%

## 🔴 P0 阻断级问题（必须修复）
> **[{维度}-{检查项}] 问题描述** — 位置：第X章第Y节 — 影响：{影响} — 建议：{修复}

## 🟠 P1 重要问题（强烈建议修复）
> **[{维度}-{检查项}] 问题描述** — 位置：第X章第Y节 — 建议：{修复}

## 🟡 P2 建议修复
> **[{维度}-{检查项}] 问题描述** — 位置：第X章第Y节 — 建议：{修复}

## 🔵 P3 改进提示
> **[{维度}-{检查项}] 问题描述** — 位置：第X章第Y节

## 📋 附录二质量检查 | 一、BRD 映射 X/8 | 二、PRD 结构 X/9 | 三、规范 X/5

## 📌 审查摘要
**一句话总结**：{summary}
**最关键的 3 个问题**：1. {issue1} 2. {issue2} 3. {issue3}
**评审建议**：✅ 可直接提交 | ⚠️ 修复 P0/P1 后提交 | ❌ 需大幅修改
```

---

## 严重度定义（4 级体系）

| 等级 | 标识 | 触发条件 | 动作 |
|------|------|---------|------|
| 阻断 | 🔴 P0 | P0 功能无验收 / ID 悬空引用 / 状态非法 / 1.2 无可量化目标 | 必须修复 |
| 重要 | 🟠 P1 | 泳道图步骤与描述不匹配 / 角色集合不一致 / 核心章节 >30% 待补充 | 强烈建议修复 |
| 建议 | 🟡 P2 | 图片占位符 / 优先级用"高/中/低"代替 P0/P1/P2 / 术语混用 | 建议修复 |
| 提示 | 🔵 P3 | 标题信息量不足 / 模糊表述（适当/合理/必要时）/ 测试步骤不完整 | 可选改进 |

## 评分锚点

```
9-10  无该维度任何问题
7-8   有少量 🟡/🔵，无 🔴/🟠
5-6   有 1-2 个 🔴 或 ≥5 个 🟡
3-4   有 3+ 个 🔴
1-2   维度几乎完全缺失

综合评分 = ②③④⑤⑥ ×15% + ①⑦⑧ ×8.3%
```

## 大文档处理协议

| 规模 | 协议 | Token | 质量 |
|------|------|-------|------|
| < 2000 行 | 标准加载 | ~30K | 100% |
| 2000-20000 行 | v2 五层+Tier 4 | ~50K | ~95% |
| > 20000 行/>10MB | v3 脚本+LLM | ~30K | 结构 100% + 语义 ~80% |

v3 关键：Layer 1 脚本 0 token 做完所有机械检查（ID 格式/悬空引用/占位符/空白模板），Layer 2 LLM 只做语义审查，按 risk-scorer 产出的高风险区域智能采样。

## Skill 联动

| Skill | 联动方式 |
|-------|---------|
| **design-review** | PRD 审查通过 → 概要设计审查（文档链质量守护） |
| **ubiquitous-language** | 审查发现术语不一致 → 提取统一语言词汇表 |
| **to-issues** | 审查报告的 🔴 阻断项 → 自动转为 issue |
| **feishu-integration** | 审查报告推送至飞书 |

## 参考文件

| 文件 | 内容 |
|------|------|
| `references/review-methodology.md` | 8 维度审查方法论详解 |
| `references/review-checklist.md` | 70+ 项审查检查清单（含 E-XXX 检查） |
| `references/reviewer-prompt.md` | Reviewer 子 Agent 提示词模板 |
| `references/report-template.md` | 审查报告输出模板（权威版本） |
| `scripts/size-check.sh` | 文档大小检测 → 自动选协议 |
| `scripts/id-extractor.py` | 12 种 ID + E-XXX 提取 + 17 条引用规则 |
| `scripts/structure-checker.py` | 章节结构 + 图表代码块 + 空白模板 |
| `scripts/placeholder-counter.py` | 占位符统计 + 填充率 |
| `scripts/risk-scorer.py` | 高风险区域评分 |

## Common Pitfalls

| 错误 | 正确做法 |
|------|---------| 
| 跳过大文档协议，直接加载 5000 行 PRD | 必须先跑 `size-check.sh`，> 2000 行自动启用分层协议 |
| 在审查报告中写"看起来不错""应该是没问题的" | 每个结论必须有证据（第 X 章第 Y 节 + 原文引用） |
| 对 v3 超大文档也尝试全文加载 | v3 必须先跑脚本流水线，脚本失败再回退 |
| 只标注问题不给出具体修复建议 | 每个 🔴/🟠 必须包含"建议：..." |
| 把模糊表述检测当可选项跳过 | 维度⑧ 是必审维度，"适当/合理/必要时"必须检测 |
| 子 Agent 分派后不验证报告完整性 | 主 Agent 必须检查：8 维度全有评分？填充度有数字？附录二有结果？ |
| 忽略 Step 0 的文档大小检测 | 跳过 Step 0 = 可能上下文超限 = 审查失败 |
| 把 E-XXX 当第 13 种正式 ID 处理 | E-XXX 是引用标签，仅在 1.3↔7.1↔7.2 间做一致性校验 |

## Verification Checklist

- [ ] Step 0 已执行：`size-check.sh` 已运行，协议已选定
- [ ] v3 超大文档：4 个脚本已全部执行且输出 JSON
- [ ] 8 维度全部有评分（无空值）
- [ ] 每个 🔴 问题有位置引用（第 X 章第 Y 节）+ 原文证据
- [ ] 填充度统计有具体数字
- [ ] 附录二质量检查结果有通过/总数统计
- [ ] 审查摘要含"是否可提交评审"明确建议
- [ ] 审查报告已按 `references/report-template.md` 格式输出
- [ ] 子 Agent 分派时：T1-T4 铁律未违反
