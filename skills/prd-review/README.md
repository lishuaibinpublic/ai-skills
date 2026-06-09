<p align="center">
  <img src="https://img.shields.io/badge/version-2.2.0-blue?style=flat-square" alt="version">
  <img src="https://img.shields.io/badge/license-MIT-green?style=flat-square" alt="license">
  <img src="https://img.shields.io/badge/platform-Claude%20Code%20%7C%20Copilot%20CLI%20%7C%20Gemini-lightgrey?style=flat-square" alt="platform">
</p>

<h1 align="center">📋 prd-review</h1>

<p align="center">
  <strong>PRD 文档结构化审查技能</strong> · Structured PRD Document Review Skill<br>
  8 维度 × 70+ 检查项 × 4 级严重度，从元数据到可读性的全量扫描审查。
</p>

---

## Overview · 概述

`prd-review` 是一个 AI Agent 技能，用于对 PRD（产品需求文档）进行**系统化、可复现**的质量审查。它覆盖文档结构、ID 一致性、图表代码、跨章节逻辑、占位符填充率等 8 个维度，输出带优先级排序的审查报告。

| 文档规模 | 支持方式 |
|---------|---------|
| 标准文档 (< 2000 行) | 全量内联审查 |
| 大型文档 (2000–20000 行) | 分块扫描 + 交叉验证 |
| 超大文档 (> 20000 行) | 脚本预处理流水线 + 增量审查 |

## Features · 功能特性

| 维度 | 权重 | 说明 |
|------|------|------|
| ① 文档元数据与结构 | 8.3% | 版本号、修订历史、目录完整性 |
| ② ID 体系交叉验证 | 15% | 需求 ID 全局唯一、跨章节引用一致 |
| ③ 图表代码与一致性 | 15% | Mermaid/PlantUML 语法正确、与正文匹配 |
| ④ 跨章节逻辑闭环 | 15% | 需求 → 设计 → 验收 逻辑链路完整 |
| ⑤ 填写规范合规 | 15% | 模板必填项、字段格式规范 |
| ⑥ 信息填充率 | 15% | 占位符 / TBD / TODO 扫描计数 |
| ⑦ 附录 II 质量清单 | 8.3% | 清单逐项核查 |
| ⑧ 可读性与专业性 | 8.3% | 术语一致性、排版规范 |

**严重度分级：**

| 等级 | 含义 |
|------|------|
| 🔴 P0 Blocker | 阻断性问题，必须修复后方可评审通过 |
| 🟠 P1 Major | 重大缺陷，影响需求可执行性 |
| 🟡 P2 Suggestion | 改进建议，提升文档质量 |
| 🔵 P3 Tip | 优化提示，锦上添花 |

**核心原则：**

- 全量扫描 > 抽样检查
- 交叉验证 > 孤立检测
- ID 追溯 > 语义猜测

## Quick Start · 快速开始

在已安装此技能的 AI Agent 中，直接使用以下触发方式：

```
# 中文触发
审查PRD
评审PRD
PRD质量检查

# English triggers
/review PRD
PRD预审
```

**示例：**

```
> 审查PRD ./docs/user-auth-prd.md
> PRD质量检查 https://example.com/wiki/xxx
> /review PRD ./specs/payment-module.md
```

## Architecture · 架构

```
┌─────────────────────────────────────────────────┐
│                  User / Agent                   │
└──────────────────────┬──────────────────────────┘
                       │ trigger: 审查PRD
                       ▼
┌─────────────────────────────────────────────────┐
│              SKILL.md (Orchestration)            │
│  ┌───────────┐  ┌────────────┐  ┌────────────┐ │
│  │ size-check│→ │ id-extract │→ │ structure- │ │
│  │   .sh     │  │   or.py    │  │ checker.py │ │
│  └───────────┘  └────────────┘  └────────────┘ │
│  ┌────────────┐  ┌───────────┐                 │
│  │placeholder-│→ │risk-scorer│                 │
│  │counter.py  │  │   .py     │                 │
│  └────────────┘  └───────────┘                 │
└──────────────────────┬──────────────────────────┘
                       ▼
┌─────────────────────────────────────────────────┐
│           8-Dimension Review Engine              │
│  metadata │ IDs │ diagrams │ logic │ spec │     │
│  fill-rate│ checklist     │ readability         │
└──────────────────────┬──────────────────────────┘
                       ▼
┌─────────────────────────────────────────────────┐
│         Structured Report (by severity)          │
│  🔴 P0  🟠 P1  🟡 P2  🔵 P3                    │
└─────────────────────────────────────────────────┘
```

## Directory Structure · 目录结构

```
prd-review/
├── SKILL.md                          # 技能主文件
├── REFERENCE.md                      # 参考索引
├── checklists/
│   └── review-checklist.md           # 审查清单
├── prompts/
│   └── reviewer-prompt.md            # Agent 提示词
├── references/
│   ├── review-methodology.md         # 审查方法论
│   ├── review-checklist.md           # 完整检查项
│   ├── reviewer-prompt.md            # 提示词模板
│   ├── report-template.md            # 报告输出模板
│   └── large-doc-protocol.md         # 大文档处理协议
└── scripts/
    ├── size-check.sh                 # 文档规模检测
    ├── id-extractor.py               # ID 提取与交叉验证
    ├── structure-checker.py          # 结构完整性检查
    ├── placeholder-counter.py        # 占位符计数统计
    └── risk-scorer.py                # 风险评分计算
```

## Usage · 使用方式

| 场景 | 触发命令 |
|------|---------|
| 审查本地文件 | `审查PRD ./docs/prd-v2.md` |
| 审查飞书文档 | `评审PRD <飞书文档URL>` |
| 预审待评审文档 | `PRD预审 ./specs/new-feature.md` |
| 英文环境 | `/review PRD ./docs/prd.md` |

审查完成后输出结构化报告，按 🔴 P0 → 🔵 P3 分级列出所有问题及修复建议。

## Integration · 协同技能

| 技能 | 关系 | 说明 |
|------|------|------|
| `design-review` | 下游 | PRD 审查通过后，移交设计方案进行设计评审 |
| `ubiquitous-language` | 辅助 | 提取领域术语，辅助 ② ID 一致性和 ⑧ 可读性维度 |
| `feishu-integration` | 数据源 | 从飞书文档拉取 PRD 内容，支持在线文档审查 |

## Contributing · 贡献

欢迎提交 Issue 和 Pull Request。修改检查项或新增维度时请同步更新：

1. `checklists/review-checklist.md` — 检查清单
2. `references/report-template.md` — 报告模板
3. `scripts/` — 相关脚本逻辑

## License · 许可证

[MIT](https://opensource.org/licenses/MIT)
