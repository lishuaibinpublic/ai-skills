# 概要设计审查报告输出模板 v2.2

> **本文件为审查报告格式的唯一权威源。** 所有其他文件（review-methodology.md、reviewer-prompt.md）中的报告格式引用本文件，不得重复定义。

审查完成后，严格按照以下模板输出报告。不要添加问候语、前言、后记。

---

```markdown
# 概要设计审查报告

**文档**：《{design_doc_title}》
**关联 PRD**：《{prd_title}》V{prd_version}
**审查时间**：{review_date}
**审查引擎**：Hermes Agent Design Review v2.2
**文档版本**：{doc_version}
**文档状态**：{doc_status}

---

## 📊 综合评分：{overall_score} / 10

| 维度 | 分数 | 权重 | 加权 | 状态 |
|:---|---:|---:|---:|:---|
| ① 文档元数据与合规性 | {s1} | 8.3% | {w1} | {status1} |
| ② ID 体系与跨文档引用 | {s2} | 15% | {w2} | {status2} |
| ③ 图表代码化与架构完整性 | {s3} | 15% | {w3} | {status3} |
| ④ PRD 追溯完整性 | {s4} | 15% | {w4} | {status4} |
| ⑤ ADR 质量审查 | {s5} | 15% | {w5} | {status5} |
| ⑥ 填写规范与逻辑闭环 | {s6} | 15% | {w6} | {status6} |
| ⑦ 安全与可执行性验证 | {s7} | 8.3% | {w7} | {status7} |
| ⑧ 附录三质量清单+填充度 | {s8} | 8.3% | {w8} | {status8} |

---

## 📋 PRD 追溯统计

| 追溯维度 | 覆盖/总数 | 未覆盖项 |
|:---|:---|:---|
| 功能 D-XXX | {d_covered}/{d_total} | {d_missing} |
| 场景 B-XXX | {b_covered}/{b_total} | {b_missing} |
| 集成 INT-XXX | {int_covered}/{int_total} | {int_missing} |
| 异常 EX-XXX | {ex_covered}/{ex_total} | {ex_missing} |
| 规则 R-XXX | {r_covered}/{r_total} | {r_missing} |
| 目标 G-XXX | {g_covered}/{g_total} | {g_missing} |

---

## 📋 填充度统计

- 【待补充】：{n_pending} 处（其中核心章节 {n_core_pending} 处）
- 9 类架构图：{n_arch_diagrams}/9 已填充（{n_blank_templates} 个为空白模板）
- ADR：已填写 {n_adr} 条
- 核心章节填充率：{fill_rate}%

---

## 🔴 阻断级问题（P0 — 必须修复，否则架构评审不通过）

> **[{dimension}-{check_id}] {issue_title}**
> - **位置**：第 {chapter} 章第 {section} 节
> - **影响**：{impact_description}
> - **建议**：{fix_suggestion}

---

## 🟠 重要问题（P1 — 强烈建议修复）

> **[{dimension}-{check_id}] {issue_title}**
> - **位置**：第 {chapter} 章第 {section} 节
> - **建议**：{fix_suggestion}

---

## 🟡 建议修复（P2）

> **[{dimension}-{check_id}] {issue_title}**
> - **位置**：第 {chapter} 章第 {section} 节
> - **建议**：{fix_suggestion}

---

## 🔵 改进提示（P3）

> **[{dimension}-{check_id}] {issue_title}**
> - **位置**：第 {chapter} 章第 {section} 节

---

## 📋 附录三质量检查结果

| 类别 | 通过/总数 | 未通过项 |
|:---|:---|:---|
| 一、PRD 覆盖完整性检查 | {brd_pass}/{brd_total} | {brd_failed} |
| 二、设计文档结构完整性检查 | {struct_pass}/{struct_total} | {struct_failed} |
| 三、规范性检查 | {norm_pass}/{norm_total} | {norm_failed} |

---

## 📌 审查摘要

### 一句话总结
{one_line_summary}

### 最关键的 3 个问题
1. **{top_issue_1}** — {top_issue_1_impact}
2. **{top_issue_2}** — {top_issue_2_impact}
3. **{top_issue_3}** — {top_issue_3_impact}

### 评审建议
{review_recommendation}
<!-- ✅ 可提交架构师评审 | ⚠️ 修复 P0/P1 问题后提交 | ❌ 不建议提交，需大幅修改 -->
```
