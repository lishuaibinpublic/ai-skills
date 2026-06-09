# 📐 design-review

**概要设计文档结构化审查 Skill / Structured Design Document Review Skill**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-2.2.0-green.svg)](SKILL.md)

> 基于 8 大维度、110+ 检查项、4 级严重程度的概要设计文档审查框架，覆盖 PRD 追溯性、ADR 质量、STRIDE 安全建模与 9 类架构图可执行性审查。

---

## 概述 / Overview

`design-review` 是一款专为 **概要设计文档（High-Level Design / HLD）** 提供结构化质量审查的 AI Skill。它通过 8 个核心维度、110+ 项规则化检查与 4 级问题严重程度分级，系统性识别设计文档在追溯性、架构一致性、安全合规与落地可执行性上的缺陷。

**核心原则 / Core Principles**

| 原则 | Principle |
|------|-----------|
| PRD 追溯性 > 架构自洽 | PRD traceability > Architecture self-consistency |
| ADR 诚实度 > ADR 数量 | ADR honesty > ADR count |
| 落地可执行性 > 文档完整性 | Executability > Completeness |

---

## 功能特性 / Features

### 八大审查维度 / 8 Review Dimensions

| # | 维度 | 权重 | 关键检查项 |
|---|------|------|-----------|
| ① | 文档元信息与合规性 | 8.3% | 基础字段完整性、版本规范 |
| ② | ID 与跨文档引用 | 15% | 7 类设计 ID + 17+ 内部引用 + 6 项跨文档 PRD 引用验证 |
| ③ | 图表代码化与架构 | 15% | 9 类架构图（Mermaid/mxGraphModel）+ 纯图片检测 |
| ④ | PRD 六维追溯性 | 15% | D / B / INT / EX / R / G 全维度覆盖 |
| ⑤ | ADR 质量审查 | 15% | 9 字段完整性、≥2 方案对比、驳回理由实质性 |
| ⑥ | 规范与逻辑闭环 | 15% | 31 项填写规则 + 6 条黄金闭环链路 |
| ⑦ | 安全与可执行性 | 8.3% | STRIDE 六维建模 + 4 层安全方案 |
| ⑧ | 质量清单与填充率 | 8.3% | 附录 III 的 27 项清单 + 9 类架构图填充率 |

### 4 级严重程度 / Severity Levels

| 级别 | 标识 | 含义 |
|------|------|------|
| P0 | 🔴 | Blocker — 必须修复，阻断合入 |
| P1 | 🟠 | Major — 重大风险，需优先处理 |
| P2 | 🟡 | Suggestion — 改进建议 |
| P3 | 🔵 | Tip — 优化提示 |

### 大文档支持 / Large Document Support

| 文档规模 | 处理方式 |
|----------|---------|
| 标准文档（< 2,000 行） | 单次完整审查 |
| 大文档（2,000 – 20,000 行） | 分块审查 + 汇总 |
| 超大文档（> 20,000 行） | 脚本流水线（5 个辅助脚本） |

---

## 快速开始 / Quick Start

### 触发方式 / Triggers

直接对 AI 助手说出以下任一指令即可启动：

```
审查概要设计
评审设计文档
架构评审
技术方案审查
design review
/review design
```

### 前置要求 / Prerequisites

> ⚠️ **请先完成 `prd-review` 审查**，确认 PRD 质量达标后再启动设计文档审查。

```
# Step 1: PRD 审查（前置）
> prd-review

# Step 2: 概要设计审查
> design-review
> 请审查这份概要设计文档：[粘贴文档或提供文件路径]
```

---

## 架构关系 / Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   design-review Skill                   │
│                                                         │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐   │
│  │ 元信息  │  │ID & 引用│  │ 架构图  │  │PRD 追溯│   │
│  │  ①     │  │  ②     │  │  ③     │  │  ④     │   │
│  └─────────┘  └─────────┘  └─────────┘  └─────────┘   │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐   │
│  │ADR 质量 │  │逻辑闭环 │  │安全建模 │  │质量清单│   │
│  │  ⑤     │  │  ⑥     │  │  ⑦     │  │  ⑧     │   │
│  └─────────┘  └─────────┘  └─────────┘  └─────────┘   │
│                                                         │
│  scripts/ ──────────────────────────────────────────►   │
│  size-check.sh · id-extractor.py · structure-checker.py │
│  placeholder-counter.py · risk-scorer.py                │
└──────────────────────┬──────────────────────────────────┘
                       │
           ┌───────────┼───────────┐
           ▼                       ▼
 ┌─────────────────┐    ┌──────────────────┐
 │  prd-review ★   │    │ubiquitous-language│
 │  (上游依赖)      │    │  (领域术语)       │
 └─────────────────┘    └──────────────────┘
```

> ★ `prd-review` 为前置依赖，`design-review` 假设 PRD 已通过审查。

---

## 目录结构 / Directory Structure

```
design-review/
├── SKILL.md                       # 核心 Skill 定义文件
├── README.md                      # 本文档
├── references/
│   ├── review-methodology.md      # 审查方法论
│   ├── review-checklist.md        # 完整检查清单
│   ├── reviewer-prompt.md         # 审查 Prompt 模板
│   ├── report-template.md         # 审查报告模板
│   ├── cross-skill-dependencies.md# 跨 Skill 依赖说明
│   └── large-doc-protocol.md      # 大文档分审查协议
└── scripts/
    ├── size-check.sh              # 文档规模检测
    ├── id-extractor.py            # 设计 ID 提取器
    ├── structure-checker.py       # 文档结构检查
    ├── placeholder-counter.py     # 占位符计数器
    └── risk-scorer.py             # 风险评分器
```

---

## 使用示例 / Usage Examples

### 基础审查 / Basic Review

```
> design-review
> 请审查概要设计文档：docs/design/auth-service-hld.md
```

### 指定重点维度 / Focus Dimensions

```
> 请重点审查 ADR 质量（维度⑤）和安全建模（维度⑦）
```

### 大文档流水线审查 / Large Doc Pipeline

```
> 这份概要设计超过 2 万行，请使用脚本流水线模式审查
```

脚本执行顺序：

```bash
bash scripts/size-check.sh docs/design.md        # 1. 检测规模
python scripts/id-extractor.py docs/design.md    # 2. 提取 ID
python scripts/structure-checker.py docs/design.md # 3. 检查结构
python scripts/placeholder-counter.py docs/design.md # 4. 统计占位符
python scripts/risk-scorer.py docs/design.md     # 5. 输出风险评分
```

---

## Skill 集成 / Integration

| Skill | 关系 | 说明 |
|-------|------|------|
| `prd-review` | 上游依赖 | PRD 必须先通过审查 |
| `ubiquitous-language` | 术语参考 | 领域术语一致性校验 |
| `feishu-integration` | 可选输出 | 审查报告可推送至飞书 |

建议配合使用的工作流：

```
prd-review → ubiquitous-language → design-review → feishu-integration
 (PRD 审查)     (术语对齐)          (设计审查)       (飞书推送报告)
```

---

## 不适用于 / Not For

- ❌ 审查 PRD 文档 → 请使用 `prd-review`
- ❌ 代码审查 → 请使用对应 code review 工具
- ❌ 纯需求讨论或技术方案头脑风暴

---

## 贡献 / Contributing

欢迎提交 Issue 或 Pull Request。贡献前请阅读：

1. 检查 `references/review-checklist.md` 确认检查项是否与现有规则一致
2. 新增维度或检查项需在 `review-methodology.md` 中补充说明
3. 脚本修改请确保 Python 标准库即可运行，无需额外依赖

---

## 许可证 / License

[MIT](LICENSE)
