# PRD 切片审查 Skill (prd-slice-review v4.0)

对任意模板格式的产品需求文档执行结构化审查。双层架构 + 功能切片 + 跨切片验证，零质量损失处理 100MB+ 超大 PRD。

> **定位**：prd-review v3.1 的继任者。新增功能切片（Functional Slicing）层，将 ≥5000 行的 PRD 按业务模块拆分为可并行审查的逻辑单元，审查覆盖率从 ~8% 提升至 60%+。

## 核心架构

```
┌──────────────────────────────────────────────────────────┐
│                   产品文档审查引擎 v4.0                    │
├──────────────────────────────────────────────────────────┤
│  Step 0:     size-check      判定文档规模                  │
│  Step 0.5:   template-detect 判定文档模板类型              │
│  Step 0.8:   slice-builder   构建功能切片（≥5000行时激活） │
│  Step 0.85:  risk-scorer + cross-ref-checker              │
├──────────────────────────────────────────────────────────┤
│  Step 1:     审查执行                                     │
│    ├─ 无切片：标准 Layer 1 + Layer 2（v3.1 兼容）          │
│    └─ 有切片：按切片并行 Layer 1 + Layer 2                 │
├──────────────────────────────────────────────────────────┤
│  Step 1.5:   跨切片验证（闭环矩阵 + 引用图 + 共性问题）    │
│  Step 2:     输出报告（切片级 + 原则级双维度）             │
└──────────────────────────────────────────────────────────┘
```

### 双层审查

| 层级 | 适用场景 | 审查项数 |
|------|---------|---------|
| **Layer 1** — 通用 19 原则 | 任何格式的产品文档 | 19 条（D01-D06 / B01-B07 / L01-L06） |
| **Layer 2** — 模板精细检查 | 标准七层模板 / 企业模板 | 70+ 项 / 17 项（E01-E17） |

### 功能切片机制

| 文档规模 | 协议 | 方式 |
|---------|------|------|
| < 5000 行 | 标准流程 | 全文加载，不生成切片 |
| 5000-20000 行 | 功能切片全覆盖 | slice-builder → 切片审查 |
| > 20000 行 | 功能切片 + 智能采样 | slice-builder + smart_sampling（≥60%） |

切片阈值统一为 **5000 行**，切片数控制在 **5-15 个**，单切片 **2000-12000 行**。

## 文件清单

### 核心文件

| 文件 | 说明 |
|------|------|
| `SKILL.md` | **主 Skill 文件** — 完整决策流程 + 审查规则 + 严重度定义 + 评分公式 + Sub-agent 防幻觉规范 |
| `README.md` | 本文档 — 架构说明 + 使用指南 + 最佳实践 |
| `TODO.md` | v3.1 → v4.0 迁移记录与待办事项 |
| `REFERENCE.md` | Layer 2 参考文档（8 维度方法论、评分规则、检查清单） |

### 脚本流水线（8 个）

| 脚本 | 版本 | 用途 |
|------|------|------|
| `size-check.sh` | v4.0 | 文档行数统计 → 选规模协议 |
| `template-detect.py` | v2 | 模板类型检测（支持企业模板） |
| `id-extractor.py` | v2 | 12 种 ID + E-XXX 提取 + 17 条引用规则 |
| `structure-checker.py` | v2 | 章节结构 + 图表代码块 + 空白模板 |
| `placeholder-counter.py` | v1 | 5 类占位符统计 + 填充率 |
| `slice-builder.py` | ⭐ v4.0 | **功能切片构建**（模块识别 + 智能合并） |
| `risk-scorer.py` | v2 | 切片级风险评分 + 高风险区域评分 |
| `cross-ref-checker.py` | ⭐ v4.0 | **跨切片引用验证**（悬空/循环/孤立） |
| `run-validation.sh` | ⭐ v4.0 | 全流程端到端验证 |

### 提示词文件

| 文件 | 用途 |
|------|------|
| `prompts/reviewer-prompt.md` | v3.1 原版 Reviewer 子 Agent 提示词 |
| `prompts/slice-reviewer-prompt.md` | ⭐ v4.0 切片级审查子 Agent 提示词（含 JSON Schema 输出） |

### 参考文档

| 文件 | 内容 |
|------|------|
| `references/universal-principles.md` | **Layer 1 核心** — 19 条通用审查原则完整定义 |
| `references/business-domain-guide.md` | B 类业务域四步执行指南（识别→提取→评估→闭环） |
| `references/business-rules-guide.md` | B07 业务规则深度指南（R1-R6 质量 / C1-C7 闭环） |
| `references/routing-protocol.md` | 路由决策协议 v2 + 切片决策分支 + 用户交互对话模板 |
| `references/functional-slice-protocol.md` | ⭐ 功能切片协议（切片生成算法 + 边界情况处理） |
| `references/enterprise-prd-patterns.md` | ⭐ 企业模板模式库（识别算法 + Layer 2 Enterprise E01-E17） |
| `references/large-doc-protocol.md` | 大文档分层协议 v2（统一阈值 5000 行） |
| `references/review-methodology.md` | 8 维度审查方法论详解（Layer 2） |
| `references/review-checklist.md` | 70+ 项七层模板检查清单（Layer 2） |
| `references/report-template-universal.md` | 通用审查报告模板（仅 Layer 1） |
| `references/report-template-combined.md` | 完整审查报告模板（Layer 1 + Layer 2） |
| `references/report-template.md` | v2.2 报告模板（保留兼容） |

### 报告子模板

| 文件 | 用途 |
|------|------|
| `references/templates/00-切片导航-template.md` | ⭐ 切片导航文件模板 |
| `references/templates/slice-report-template.md` | ⭐ 切片级审查报告模板 |
| `references/templates/cross-slice-matrix-template.md` | ⭐ 跨切片闭环矩阵模板 |
| `references/templates/01-综合评分-template.md` | 综合评分 |
| `references/templates/02-A类-文档质量-template.md` | A 类 D01-D06 |
| `references/templates/03-09 B类业务域模板（7个）` | B 类 B01-B07 |
| `references/templates/10-C类-逻辑闭环-template.md` | C 类 L01-L06 |
| `references/templates/11-14 问题清单模板（P0-P3）` | 问题清单 |
| `references/templates/15-修复建议-template.md` | 修复建议与路线图 |
| `references/templates/README-template.md` | 主索引 |

## 安装

```bash
# 复制到用户级技能目录
cp -r prd-slice-review ~/.qoder/skills/prd-slice-review

# 或使用 npx skills
npx skills add ./prd-slice-review
```

在 AGENTS.md 中注册：

```yaml
- name: prd-slice-review
  description: 对 PRD 文档执行结构化审查，支持任意模板格式和功能切片
  path: ./skills/prd-slice-review/SKILL.md
  applies_to: [agent: Qoder Desktop]
```

## 触发

SKILL.md 的 `trigger_keywords` 配置支持以下触发词：

```
审查PRD, 评审PRD, PRD质量检查, 产品文档评审,
检测PRD漏洞, /review PRD, PRD预审, 需求文档完整性检查,
PRD review, review PRD, PRD审查, 检查需求文档,
需求审查, prd-slice-review, 切片审查PRD
```

## 审查流程详解

### Step 0 — 判定文档规模

运行 `scripts/size-check.sh <prd_path>`，输出行数，选择协议。

### Step 0.5 — 判定文档模板

运行 `scripts/template-detect.py <prd_path> --json`，输出：
- `template_type`: `seven_layer` / `enterprise` / `light` / `unknown`
- `confidence`: 0.0 - 1.0
- `recommended_action`: `direct_review` / `user_dialog`

### Step 0.6 — 路由决策

| 检测结果 | 置信度 | 处理方式 |
|---------|--------|---------|
| 七层模板 | ≥ 0.7 | 直接执行 Layer 1 + Layer 2 完整审查 |
| 非七层模板 | < 0.7 | 暂停，展示检测结果，让用户选择审查模式 |
| 未知模板 | any | 同非七层分支 |

非七层模板的 4 种用户选择：通用审查（推荐）/ 适配审查 / 仅结构审查 / 取消。

### Step 0.8 — 功能切片构建

```bash
python3 scripts/slice-builder.py <prd_path> <output_dir>
```

算法要点：
1. 解析 H1/H2 标题，识别功能模块边界
2. 从文档标题聚类动态提取分类关键词（不硬编码）
3. 大模块独立切片，小模块按类型合并，超大模块按 H2 递归拆分
4. 切片数 5-15，单切片 2000-12000 行

边界处理：无 H1 → 按 H2 分组；无标题 → 按行数均匀分割；解析失败 → 降级标准流程。

### Step 0.85 — 切片级风险评分与跨切片引用验证

```bash
python3 scripts/risk-scorer.py prd/index.json /tmp/id-report.json
python3 scripts/cross-ref-checker.py <prd_path> prd/index.json
```

输出：切片风险等级（高/中/低）、跨切片引用图（悬空节点 + 循环引用 + 孤立 ID）。

### Step 1 — 执行审查

**切片执行模式**：
- `type=overview`：仅执行 D01/D02（文档级原则），B 类标记 `skipped`
- `type=functional`：执行 B01-B07（业务域原则）
- 所有切片：执行 L01-L06（逻辑闭环原则）

**Layer 2**：
- `enterprise`：E01-E17（17 项）
- `seven_layer`：70+ 项
- `light`/`unknown`：不执行

**智能采样**（> 20000 行）：
- 高风险切片全覆盖
- 中风险 50% 采样
- 低风险 20% 采样
- 目标覆盖率 ≥ 60%

### Step 1.5 — 跨切片验证

1. N×M 闭环矩阵（行=切片，列=业务域，lineCount 加权平均）
2. 跨切片引用验证（汇总 cross-ref-checker.py 输出）
3. 跨切片共性问题识别（模式提取 + 特别标注）

### Step 2 — 输出审查报告

**Mode A**（无切片，< 5000 行）：16 个文件（README + 01-综合 + 02-10 原则 + 11-14 问题 + 15 修复 + 附录）

**Mode B**（切片，≥ 5000 行）：双维度结构（切片级报告 + 原则级报告 + 跨切片分析）

## 综合评分公式

**仅 Layer 1**（light/unknown 模板）：
```
综合评分 = A类 × 30% + B类 × 45% + C类 × 25%
```

**Layer 1 + Layer 2**（seven_layer / enterprise 模板）：
```
综合评分 = Layer 1 × 30% + Layer 2 × 70%
```

切片模式：各切片评分按 lineCount 加权平均。

## 严重度体系

| 等级 | 标识 | 触发条件 | 动作 |
|------|------|---------|------|
| 阻断 | P0 | 核心功能无验收 / ID 悬空引用 / 状态非法 / 文档拼接 | 必须修复 |
| 重要 | P1 | 泳道图与描述不匹配 / 角色集合不一致 / 核心章节 >30% 待补充 | 强烈建议修复 |
| 建议 | P2 | 图片占位符 / 优先级用"高/中/低" / 术语混用 | 建议修复 |
| 提示 | P3 | 标题信息量不足 / 模糊表述 / 测试步骤不完整 | 可选改进 |

## Sub-agent 防幻觉规范

SKILL.md 定义了严格的 sub-agent 约束和主 agent 三重验证机制：

1. **数据真实性验证** — 抽查 5 个数据点验证行号准确性
2. **计算逻辑验证** — 手动复算所有评分
3. **文件一致性验证** — README 与各章节文件数据一致

完整规范见 SKILL.md 第 671-970 行。

## Skill 联动

| Skill | 联动方式 |
|-------|---------|
| **design-review** | PRD 审查通过 → 概要设计审查（文档链质量守护） |
| **ubiquitous-language** | 审查发现术语不一致 → 提取统一语言词汇表 |
| **to-issues** | 审查报告的 P0 阻断项 → 自动转为 issue |
| **feishu-integration** | 审查报告推送至飞书 |

## 配置选项

支持自然语言指令控制：
- 报告格式：多文件（默认）/ 单文件 / 精简
- 切片控制：自动（默认）/ 强制 / 禁用 / 自定义参数
- 审查深度：通用 / 完整 / 自适应
- 业务域分析：完整提取 / 抽样 / 重点
- 问题阈值：仅 P0 / P0+P1 / 自定义严重度
- 评分权重：默认 / 自定义

完整示例见 SKILL.md 第 974-1122 行。

## 高级功能

- 批量审查 — 自动生成多 PRD 评分对比表 + 共性问题分析
- 审查历史对比 — 评分变化趋势 + 改进进度报告
- 模板适配审查 — 用户提供模板结构说明
- 问题自动分类 — 按修复责任分组（产品/开发/设计）
- CI/CD 集成 — JSON 格式输出 + 质量门禁

## 与 prd-review v3.1 对比

| 维度 | v3.1 | v4.0 |
|------|------|------|
| 上下文管理 | 全文加载（易溢出） | 切片加载（2K-12K 行） |
| 审查覆盖率 | ~8%（随机采样） | 60%+（智能分层采样） |
| 闭环验证 | 抽象 7×7 矩阵 | 具体 N×M（切片 × 业务域） |
| 报告组织 | 按 19 原则（16 文件） | 双维度（切片级 + 原则级） |
| 企业模板 | 仅识别为 unknown | 完整识别 + Layer 2 Enterprise |
| 切片阈值 | 2000/20000 双阈值 | 5000 统一阈值 |
| 脚本数量 | 4 个 | 8 个（+4 新增） |
| 跨切片分析 | 无 | 引用图 + DFS 循环检测 |

## 版本历史

| 版本 | 日期 | 主要变更 |
|------|------|---------|
| v4.0.0 | 2026-Q2 | 功能切片、企业模板、智能采样、跨切片验证 |
| v3.1.0 | 2025-Q1 | 多文件报告、业务域完整提取、Sub-agent 防幻觉 |
| v3.0.0 | 2025-Q1 | 双层架构、19 条通用原则、自动模板识别 |

## 许可证

MIT License
