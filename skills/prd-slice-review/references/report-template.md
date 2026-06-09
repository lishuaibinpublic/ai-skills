# PRD 审查报告输出模板（v2.2 — Layer 2 专用）

> **v3.1 更新说明**：本文件现为 **Layer 2（七层模板精细化检查）** 的专用报告模板。
> v3.1 引入了双层审查架构，新的报告模板为：
> - `report-template-universal.md` — 通用审查报告（仅 Layer 1，适用任何 PRD）
> - `report-template-combined.md` — 完整审查报告（Layer 1 + Layer 2，七层模板时）
>
> 本文件保留作为 Layer 2 部分的参考格式，在 combined 报告中作为 Part 2 使用。

---

> **Layer 2 报告格式说明**：
> Layer 2 部分严格按以下模板输出。**不要添加问候语、前言、后记**——只输出报告本身。

---

```markdown
# PRD 审查报告

**文档**：《{prd_title}》
**审查时间**：{review_date}
**审查引擎**：AI Agent PRD 审查引擎 v2.2
**文档版本**：{prd_version}
**文档状态**：{prd_status}

---

## 📊 综合评分：{overall_score} / 10

| 维度 | 分数 | 权重 | 加权 | 状态 |
|:---|---:|---:|---:|:---|
| ① 文档元数据与结构完整性 | {s1} | 8.3% | {w1} | {status1} |
| ② ID 体系交叉验证 | {s2} | 15% | {w2} | {status2} |
| ③ 图表代码化与一致性 | {s3} | 15% | {w3} | {status3} |
| ④ 跨章节逻辑闭环 | {s4} | 15% | {w4} | {status4} |
| ⑤ 填写规范符合性 | {s5} | 15% | {w5} | {status5} |
| ⑥ 信息填充度 | {s6} | 15% | {w6} | {status6} |
| ⑦ 附录二质量清单 | {s7} | 8.3% | {w7} | {status7} |
| ⑧ 可读性与专业度 | {s8} | 8.3% | {w8} | {status8} |

---

## 📋 填充度统计

- 【待补充】：{n_pending} 处（其中核心章节 {n_core_pending} 处）
- 【待业务确认】：{n_biz_confirm} 处
- 【待产品经理补充】：{n_pm补充} 处
- 【待确认】：{n_confirm} 处
- 【待分配】：{n_assign} 处
- 核心章节填充率：{fill_rate}%（1.1 痛点: {rate_pain}%, 1.2 目标: {rate_goal}%, 5.x 功能: {rate_func}%）
- 空白模板检测：{blank_count} 个（泳道图: {blank_swimlane}, HTML原型: {blank_html}）

---

## 🔴 阻断级问题（P0 — 必须修复，否则评审不通过）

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

## 📋 附录二质量检查结果

| 类别 | 通过/总数 | 未通过项 |
|:---|:---|:---|
| 一、BRD 映射完整性检查 | {brd_pass}/{brd_total} | {brd_failed_items} |
| 二、PRD 结构完整性检查 | {struct_pass}/{struct_total} | {struct_failed_items} |
| 三、规范性检查 | {norm_pass}/{norm_total} | {norm_failed_items} |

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
<!-- 选项：✅ 可以直接提交评审 | ⚠️ 修复 P0/P1 问题后提交 | ❌ 不建议提交，需大幅修改 -->
```
