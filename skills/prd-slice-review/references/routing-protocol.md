# 路由决策协议 v2.0 — 模板检测 + 切片决策 → 审查路径选择

> 在 size-check 判定文档规模后，template-detect v2 判定模板类型，slice-builder 决定是否需要切片，本文件定义 v4.0 的完整路由决策逻辑、用户对话模板和各审查模式的执行规范。

---

## 1. v4.0 决策流程概览

```
Step 0: size-check.sh → 判定规模
   │
   ▼
Step 0.5: template-detect.py v2 → 判定模板类型 + 置信度
   │
   ▼
Step 0.6: 模板路由决策
   │
   ├── template == "seven_layer" AND confidence >= 0.7
   │   └──→ Layer 1 + Layer 2 完整审查
   │
   ├── template == "enterprise" AND confidence >= 0.7
   │   └──→ Layer 1 + Layer 2 Enterprise (E01-E17)
   │
   ├── template == "light" / confidence < 0.7
   │   └──→ 暂停 → 向用户展示检测结果 → 用户选择审查模式
   │
   └── template == "unknown"
       └──→ 同"非标准"分支（用户对话）
   │
   ▼
Step 0.8: 切片决策（新增）
   │
   ├── line_count < 5000
   │   └──→ 不切片，进入标准审查（Mode A）
   │
   └── line_count >= 5000
       └──→ 运行 slice-builder.py → 生成 5-15 个切片
           │
           ▼
           Step 0.85: risk-scorer + cross-ref-checker
           │
           ▼
           进入切片级审查（Mode B）
   │
   ▼
Step 1: 审查执行
   │
   ├── Mode A: 标准全文审查（v3.1 兼容）
   └── Mode B: 切片级并行审查（每个切片 Layer 1 + Layer 2）
   │
   ▼
Step 1.5: 跨切片验证（仅 Mode B）
   │
   ├── 跨切片闭环矩阵（N×M）
   ├── 跨切片引用验证
   └── 跨切片共性问题识别
   │
   ▼
Step 2: 报告输出
   ├── Mode A: v3.1 报告结构（16 文件）
   └── Mode B: 切片级 + 原则级双维度报告（25+ 文件）
```

---

## 2. 模板路由判定规则（Step 0.6）

### 2.1 七层模板直接审查（无需用户交互）

```
IF template_type == "seven_layer" AND confidence >= 0.7 THEN
    review_mode = "full_review"
    L2_weight = 0.7
    进入 Step 0.8 切片决策
END
```

### 2.2 企业模板审查（新增，v4.0）

```
IF template_type == "enterprise" AND confidence >= 0.7 THEN
    review_mode = "enterprise_review"
    L2_layer2 = "enterprise"  // 启用 E01-E17 检查
    L2_weight = 0.7
    进入 Step 0.8 切片决策
END
```

### 2.3 需要用户交互

```
IF (template_type == "light" OR confidence < 0.7 OR template_type == "unknown") THEN
    review_mode = "user_choice"
    暂停向用户展示检测结果（见 §3 对话模板）
    等待用户选择后进入对应审查模式
    用户选择通用审查后再进入 Step 0.8 切片决策
END
```

---

## 3. 切片决策规则（Step 0.8，v4.0 核心）

### 3.1 单一切片阈值

```
IF line_count >= 5000 THEN
    启用功能切片
    运行: python3 scripts/slice-builder.py <prd_path> <output_dir>
    目标切片数: 5-15（算法自动调节）
    进入切片审查模式（Mode B）
ELSE
    不切片
    进入标准审查模式（Mode A）
END
```

### 3.2 切片质量约束

| 约束 | 值 |
|------|-----|
| 目标切片数 | 5-15 |
| 单切片最小行数 | 2000 |
| 单切片最大行数 | 12000 |
| 超大模块拆分阈值 | max_lines × 1.5 |

### 3.3 切片边界情况

| 情况 | 处理 |
|------|------|
| 文档 < 5000 行 | 不切片，Mode A |
| 文档 5000-50000 行 | 切片，全覆盖审查 |
| 文档 > 50000 行 | 切片 + 智能采样 |
| 切片算法失败 | 降级到 Mode A，记录错误 |
| 用户明确要求不切片 | Mode A（尊重用户选择） |

### 3.4 切片后流水线（Step 0.85）

切片生成后执行：
1. `risk-scorer.py` 对每个切片评分 → 确定审查优先级
2. `cross-ref-checker.py` 构建跨切片引用图 → 提前识别悬空/冲突
3. 根据风险等级选择智能采样比例

---

## 4. 用户交互对话模板

当检测到非标模板或低置信度时，Agent 向用户展示：

```markdown
## 文档检测结果

我检测到这份文档使用 **{template_type}** 模板。

**文档特征摘要**：
| 特征 | 值 |
|------|-----|
| 模板类型 | {template_type} |
| 置信度 | {confidence}% |
| ID 体系 | {id_system_desc}（动态发现） |
| 文档规模 | {line_count} 行 | {size_kb} KB |
| 检测到的模块数 | {module_count} |

**检测到的结构**：
```
{detected_top_sections}
```

**切片决策**：
{slice_decision} // "将自动拆分为 N 个功能切片" 或 "不需要切片"

**请选择审查方式**：

**1. 通用审查（推荐）** — 使用 19 条通用原则，适用于任何产品文档。
   - 如文档 ≥ 5000 行，自动启用功能切片
   - 输出：切片级报告 + 跨切片闭环矩阵

**2. 适配审查** — 提供该文档的模板规范，我将据此定制额外的 Layer 2 规则。

**3. 仅结构审查** — 只做基础的结构完整性和一致性检查。

**4. 取消** — 不执行审查。
```

---

## 5. 各审查模式的执行规范

### 5.1 标准审查（Mode A：无切片）

**激活条件**：文档 < 5000 行，或用户明确要求不切片。

**执行范围**：19 条 Layer 1 原则全量执行

**报告格式**：`references/report-template-universal.md`

**评分**：
- 仅 Layer 1：`综合评分 = A 类 × 30% + B 类 × 45% + C 类 × 25%`
- Layer 1 + Layer 2：`综合评分 = Layer 1 × 30% + Layer 2 × 70%`

**输出结构**：v3.1 兼容的 16 文件报告

### 5.2 切片级审查（Mode B：有切片）

**激活条件**：文档 ≥ 5000 行。

**执行模式**：
- D01（文档身份）+ D02（文档结构）仅在 `type=overview` 切片执行
- B01-B07（业务域）仅在 `type=functional` 切片执行
- D03-D06 + L01-L06 在所有切片执行

**Sub-agent 并行**：使用 `prompts/slice-reviewer-prompt.md` 启动切片级子 Agent

**评分聚合**：按切片 lineCount 加权平均

**输出结构**：v4.0 双维度报告（切片级 + 原则级 + 跨切片分析）

### 5.3 适配审查 / 仅结构审查

同 v3.1 规范，但如文档 ≥ 5000 行也支持切片。

---

## 6. Layer 1 + Layer 2 双模式

### 6.1 Layer 2 权重条件化（v4.0 改进）

| 模板类型 | Layer 2 可用性 | 评分公式 |
|---------|---------------|---------|
| seven_layer | ✅ 70+ 项 | Layer 1 × 30% + Layer 2 × 70% |
| enterprise | ✅ 17 项（E01-E17） | Layer 1 × 30% + Layer 2 × 70% |
| light | ❌ | Layer 1 × 100% |
| unknown | ❌（除非用户选择适配） | Layer 1 × 100% |

### 6.2 避免重复报告

同 v3.1：同一问题只在 Layer 2 详述，Layer 1 中标注"已纳入 Layer 2"。

---

## 7. 大文档 + 非标准模板的复合处理（统一为切片模式）

当文档 ≥ 5000 行时，无论模板类型，均使用切片模式处理：

### 7.1 v4.0 脚本流水线（6 个脚本，全部有效）

| 脚本 | 作用 | v4.0 改进 |
|---|---|---|
| size-check.sh | 规模检测 | 保留 |
| template-detect.py v2 | 模板检测 | 支持企业模板 |
| id-extractor.py v2 | ID 提取 | 动态发现模式（非硬编码） |
| structure-checker.py v2 | 结构检测 | 模块层级理解 |
| slice-builder.py（新） | 切片构建 | 核心新增 |
| risk-scorer.py v2 | 风险评分 | 切片级评分 |
| cross-ref-checker.py（新） | 引用验证 | 图算法 |
| placeholder-counter.py | 占位符统计 | 保留 |

### 7.2 智能采样策略（Smart Sampling，v4.0）

文档 > 50000 行时启用：
1. **域多样性保证**：每种切片类型至少选 1 个
2. **高风险切片全覆盖**：risk_score ≥ 50
3. **中风险切片 50% 采样**：risk_score ∈ [20, 50)
4. **低风险切片 20% 采样**：risk_score < 20

**目标覆盖率**：≥ 60%

---

## 8. 决策边界情况处理

| 情况 | 处理方式 |
|---|---|
| template-detect 执行失败 | 输出 "unknown"，进入用户对话流程 |
| confidence 在 0.5-0.7 之间 | 向用户展示检测结果，让用户判断 |
| slice-builder 失败 | 降级到 Mode A，记录错误到日志 |
| 文档是七层模板但有章节缺失 | 仍走 Layer 1 + Layer 2，缺失项标记"未找到" |
| 多文档拼接 | D02.3 检测到 → 建议用户拆分后重新审查 |
| 用户选择"适配审查"但未提供规范 | 默认降级为"通用审查" |
| 文档是概设文档而非 PRD | 建议用户切换到 `design-review` skill |
| 切片数超出目标范围 | slice-builder 自动合并相邻切片 |
| 单切片仍 > 12000 行 | 按 H2 边界拆分为子切片 |

---

## 9. Skill 联动建议

审查完成后，根据结果推荐后续动作：

| 触发条件 | 推荐 Skill | 联动动作 |
|---|---|---|
| PRD 审查通过（无 P0） | `design-review` | "建议进入概要设计审查" |
| 角色命名不一致 | `ubiquitous-language` | "建议提取统一语言词汇表" |
| P0 阻断问题 ≥ 3 | `to-issues` | "建议将阻断项转为 issue 跟踪" |
| 飞书环境已配置 | `feishu-integration` | "可将报告推送至飞书群" |
| 存在跨切片闭环断裂 | 内部建议 | "优先修复跨切片引用和闭环问题" |
| 切片报告中发现共性问题 | 内部建议 | "识别 {N} 个跨切片共性问题，优先在根切片修复" |
