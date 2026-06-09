# 组合审查报告模板（Layer 1 + Layer 2 — v3.1）

> **本文件是完整审查模式（Layer 1 + Layer 2）的报告模板。**
> 当检测到七层架构 PRD 模板（confidence >= 0.7）时自动使用。
> 仅通用审查（Layer 1）模板见 `report-template-universal.md`。

---

```markdown
# PRD 审查报告

**文档**：《{prd_title}》
**审查时间**：{review_date}
**审查引擎**：产品文档审查引擎 v3.1（完整审查 Layer 1 + Layer 2）
**文档版本**：{prd_version}
**文档状态**：{prd_status}
**模板识别**：七层架构 PRD 模板（置信度 {confidence}%）
**审查层级**：Layer 1 通用审查（19 条原则）+ Layer 2 七层精细化检查（70+ 项）
**文档规模**：{line_count} 行 | {file_size_kb} KB

---

# Part 1: Layer 1 通用审查结果（19 条原则）

## 📊 Layer 1 评分：{layer1_score} / 10

### A 类 文档质量（权重 30%）

| 原则 | 分数 | 权重 | 加权 | 状态 |
|:---|---:|---:|---:|:---|
| D01 文档身份完整性 | {d01} | 5.0% | {w_d01} | {status_d01} |
| D02 文档结构完整性 | {d02} | 5.0% | {w_d02} | {status_d02} |
| D03 需求标识体系 | {d03} | 5.0% | {w_d03} | {status_d03} |
| D04 可视化设计完整性 | {d04} | 5.0% | {w_d04} | {status_d04} |
| D05 信息填充度 | {d05} | 5.0% | {w_d05} | {status_d05} |
| D06 可读性与专业度 | {d06} | 5.0% | {w_d06} | {status_d06} |

### B 类 业务域分析（权重 45%）

| 原则 | 分数 | 权重 | 加权 | 状态 |
|:---|---:|---:|---:|:---|
| B01 业务目标 | {b01} | 6.5% | {w_b01} | {status_b01} |
| B02 业务痛点 | {b02} | 5.5% | {w_b02} | {status_b02} |
| B03 业务场景 | {b03} | 6.5% | {w_b03} | {status_b03} |
| B04 业务流程 | {b04} | 5.5% | {w_b04} | {status_b04} |
| B05 业务功能 | {b05} | 6.5% | {w_b05} | {status_b05} |
| B06 角色定义 | {b06} | 5.5% | {w_b06} | {status_b06} |
| B07 业务规则 | {b07} | 9.0% | {w_b07} | {status_b07} |

### C 类 逻辑闭环与可执行性（权重 25%）

| 原则 | 分数 | 权重 | 加权 | 状态 |
|:---|---:|---:|---:|:---|
| L01 跨域逻辑闭环 | {l01} | 6.0% | {w_l01} | {status_l01} |
| L02 交叉引用有效性 | {l02} | 3.0% | {w_l02} | {status_l02} |
| L03 验收可测试性 | {l03} | 5.0% | {w_l03} | {status_l03} |
| L04 规范符合性 | {l04} | 3.0% | {w_l04} | {status_l04} |
| L05 文档一致性 | {l05} | 5.0% | {w_l05} | {status_l05} |
| L06 非功能需求完整性 | {l06} | 3.0% | {w_l06} | {status_l06} |

## 🏢 业务域分析摘要

### B 类实体提取汇总

| 业务域 | 提取数 | 覆盖率 | 主要问题 |
|:---|-----:|------:|:---|
| 业务目标 | {n_obj} | - | {obj_issue} |
| 业务痛点 | {n_pain} | - | {pain_issue} |
| 业务场景 | {n_scene} | {scene_coverage}% | {scene_issue} |
| 业务流程 | {n_proc} | - | {proc_issue} |
| 业务功能 | {n_func} | - | {func_issue} |
| 角色 | {n_role} | - | {role_issue} |
| 业务规则 | {n_rule} | {rule_coverage}% | {rule_issue} |

### 🔗 跨域闭环矩阵

| 域 | 目标 | 痛点 | 场景 | 流程 | 功能 | 规则 | 验收 |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **目标** | — | B01.C1 | B01.C2 | - | B01.C3 | - | L01.5 |
| **痛点** | B02.C1 | — | - | - | B02.C2 | - | - |
| **场景** | - | - | — | B03.C1 | B03.C1 | - | - |
| **流程** | - | - | - | — | B04.C1 | B07.C5 | - |
| **功能** | - | - | B05.C1 | - | — | B07.C1 | L01.6 |
| **规则** | - | - | - | B07.C5 | B07.C1 | — | B07.C7 |
| **验收** | L01.5 | - | - | - | L01.6 | B07.C7 | — |

---

## 🔴 Layer 1 阻断级问题（P0）

> **[{principle_id}] {issue_title}**
> - **位置**：{location}
> - **影响**：{impact_description}
> - **建议**：{fix_suggestion}

*（注：与 Layer 2 共同覆盖的问题仅在 Layer 2 详述，此处仅列 Layer 1 特有问题）*

---

# Part 2: Layer 2 七层模板精细化检查

## 📊 Layer 2 评分：{layer2_score} / 10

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

## 📋 填充度统计

- 【待补充】：{n_pending} 处（其中核心章节 {n_core_pending} 处）
- 【待业务确认】：{n_biz_confirm} 处
- 【待产品经理补充】：{n_pm_supplement} 处
- 【待确认】：{n_confirm} 处
- 【待分配】：{n_assign} 处
- 核心章节填充率：{fill_rate}%（1.1 痛点: {rate_pain}%, 1.2 目标: {rate_goal}%, 5.x 功能: {rate_func}%）
- 空白模板检测：{blank_count} 个（泳道图: {blank_swimlane}, HTML原型: {blank_html}）

## 🔴 Layer 2 阻断级问题（P0）

> **[{dimension}-{check_id}] {issue_title}**
> - **位置**：第 {chapter} 章第 {section} 节
> - **影响**：{impact_description}
> - **建议**：{fix_suggestion}

## 🟠 重要问题（P1）

> **[{dimension}-{check_id}] {issue_title}**
> - **位置**：第 {chapter} 章第 {section} 节
> - **建议**：{fix_suggestion}

## 🟡 建议修复（P2）

> **[{dimension}-{check_id}] {issue_title}**
> - **位置**：第 {chapter} 章第 {section} 节
> - **建议**：{fix_suggestion}

## 🔵 改进提示（P3）

> **[{dimension}-{check_id}] {issue_title}**
> - **位置**：第 {chapter} 章第 {section} 节

## 📋 附录二质量检查结果

| 类别 | 通过/总数 | 未通过项 |
|:---|:---|:---|
| 一、BRD 映射完整性检查 | {brd_pass}/{brd_total} | {brd_failed_items} |
| 二、PRD 结构完整性检查 | {struct_pass}/{struct_total} | {struct_failed_items} |
| 三、规范性检查 | {norm_pass}/{norm_total} | {norm_failed_items} |

---

# Part 3: 综合评估

## 📊 综合评分：{overall_score} / 10

```
综合评分 = Layer 1 × 30% + Layer 2 × 70%
         = {layer1_score} × 0.3 + {layer2_score} × 0.7
         = {overall_score}
```

## 📌 审查摘要

### 一句话总结
{one_line_summary}

### 最关键的 3 个问题
1. **{top_issue_1}**（来自 {layer}）— {top_issue_1_impact}
2. **{top_issue_2}**（来自 {layer}）— {top_issue_2_impact}
3. **{top_issue_3}**（来自 {layer}）— {top_issue_3_impact}

### 评审建议
{review_recommendation}
<!-- 选项：✅ 可以直接提交评审 | ⚠️ 修复 P0/P1 问题后提交 | ❌ 不建议提交，需大幅修改 -->

### 后续建议
{follow_up_suggestions}
<!-- 推荐联动：
  - PRD 审查通过 → design-review（概要设计审查）
  - 角色不一致 → ubiquitous-language（统一语言词汇表）
  - P0 问题多 → to-issues（自动转为 issue）
  - 飞书已配置 → feishu-integration（报告推送）
-->
```

---

## 评分公式

### Layer 1 内部评分

```
layer1_score = A类 × 30% + B类 × 45% + C类 × 25%
A类 = (D01+D02+D03+D04+D05+D06) / 6
B类 = weighted_avg(B01~B07, 权重=[6.5,5.5,6.5,5.5,6.5,5.5,9.0] / 45.0)
C类 = (L01+L02+L03+L04+L05+L06) / 6
```

### Layer 2 内部评分

同原 v2.2 评分系统：

```
layer2_score = 8维度加权平均
= (①×8.3% + ②③④⑤⑥×15% + ⑦⑧×8.3%)
```

### 总体评分

```
overall_score = layer1_score × 0.30 + layer2_score × 0.70
```

## 去重原则

同一问题同时被 Layer 1 和 Layer 2 检测到时：
- 在 Layer 2 详述（使用精细检查 ID 如 M01、ID01、C01）
- 在 Layer 1 简述："已纳入 Layer 2 [{id}] 详述"
- 仅在 Layer 2 的 P0/P1 清单中列出，不计入 Layer 1 的 P0/P1 清单
