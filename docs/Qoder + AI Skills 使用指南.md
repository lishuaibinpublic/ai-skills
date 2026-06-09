# Qoder Desktop × AI Skills 使用指南

> **将 Qoder Desktop 与 prd-review、design-review、ddd-domain-design 三个 Skill 结合，构建完整的"需求→设计→建模"AI 辅助工作流**

---

## 目录

1. [概述](#1-概述)
2. [Qoder Desktop 与 Skill](#2-qoder-desktop-与-skill)
3. [环境安装与 Skill 导入](#3-环境安装与-skill-导入)
4. [Skill 详解](#4-skill-详解)
5. [组合工作流](#5-组合工作流)
6. [最佳实践](#6-最佳实践)
7. [常见问题](#7-常见问题)

---

## 1. 概述

### 1.1 三个 Skill 的关系

```
┌──────────────────────────────────────────────────────────────────┐
│                         产品研发全流程                              │
│                                                                   │
│  ┌──────────────┐    ┌────────────────┐    ┌──────────────────┐   │
│  │ prd-review   │──→ │ ddd-domain-    │──→ │ design-review    │   │
│  │ PRD 审查     │    │ design         │    │ 概要设计审查     │   │
│  │              │    │ DDD 领域建模    │    │                  │   │
│  │ 8 维度 70+项 │    │ 4 阶段闭环      │    │ 8 维度 110+项   │   │
│  │ 文档质量门禁  │    │ Generator+     │    │ +STRIDE 安全    │   │
│  │              │    │ Validator       │    │ +PRD 追溯       │   │
│  └──────────────┘    └────────────────┘    └──────────────────┘   │
│         ↑                    ↑                      ↑              │
│   产品经理写 PRD        架构师做建模           研发负责人写设计     │
└──────────────────────────────────────────────────────────────────┘
```

| Skill | 阶段 | 产出物 | 使用者 |
|-------|------|--------|--------|
| `prd-review` | 需求阶段 | PRD 审查报告（评分 + 问题清单） | 产品经理 |
| `ddd-domain-design` | 分析阶段 | 领域设计文档（限界上下文、聚合、DDL） | 架构师 |
| `design-review` | 设计阶段 | 概要设计审查报告（含 PRD 追溯 + 安全建模） | 研发负责人 |

---

## 2. Qoder Desktop 与 Skill

### 2.1 Qoder Desktop 是什么

[Qoder](https://qoder.com/) 是一款 AI 桌面 IDE，支持 Chat 对话、Quest 任务委托、Experts 多智能体协作。它内置 Skill 系统——Skill 就是装在 Qoder 中的"专用工具包"，让 AI 理解特定领域的专业工作流。

### 2.2 Skill 的加载机制

Skill 本质是一个目录，内含 `SKILL.md` 文件（YAML 元数据 + Markdown 指令）。Qoder Desktop 在启动时自动扫描 Skill 目录，根据对话内容**自动匹配**并激活对应 Skill。

触发方式有两种：

| 方式 | 说明 | 示例 |
|------|------|------|
| 自动匹配 | 根据你的问题描述，AI 自动决定使用哪个 Skill | 你说"审查这个 PRD"，AI 自动加载 `prd-review` |
| 手动触发 | 在聊天框输入 `/skill-name` 强制指定 Skill | 输入 `/prd-review` 直接触发 PRD 审查 |

### 2.3 两个 Skill 存放位置

| 位置 | 路径 | 作用域 | 适用场景 |
|------|------|--------|---------|
| 用户级 | `~/.qoder/skills/{skill-name}/SKILL.md` | 所有项目 | 个人使用、实验性 Skill |
| 项目级 | `.qoder/skills/{skill-name}/SKILL.md` | 当前项目 | 团队协作、可提交版本库 |

### 2.4 自定义 Agent（可选进阶）

除了 Skill，Qoder Desktop 还支持 **自定义 Agent**，可以为每个 Skill 创建一个专用 Agent，配置其工具权限和行为。配置方式：

| 位置 | 路径 | 优先级 |
|------|------|--------|
| 用户级 | `~/.qoder/agents/{name}.md` | 低 |
| 项目级 | `.qoder/agents/{name}.md` | 高 |

配置文件格式：

```markdown
---
name: prd-review
description: 对产品需求文档（PRD）执行 8 维度 70+ 项结构化质量审查
skills:
  - prd-review
tools: Read, Write, Grep, Glob, Bash
---
```

> 建议先从 Skill 开始，熟练后再创建自定义 Agent。

---

## 3. 环境安装与 Skill 导入

### 3.1 安装 Qoder Desktop

从 [Qoder 官网](https://qoder.com/en/ide) 下载 Qoder Desktop，安装并登录账号。

> 支持 macOS / Linux / Windows，需要 v0.12.2+ 版本。

### 3.2 导入 Skill 的四种方式

#### 方式一：手动复制（推荐，最直接）

将 Skill 目录复制到 Qoder 的 skills 目录：

```bash
# 用户级（所有项目可用）
cp -r prd-review ~/.qoder/skills/
cp -r design-review ~/.qoder/skills/
cp -r ddd-domain-design ~/.qoder/skills/

# 或项目级（仅当前项目，可提交版本库）
cp -r prd-review /your-project/.qoder/skills/
```

重启 Qoder Desktop，Skill 自动加载。

#### 方式二：在 Qoder Desktop 中生成

打开 Qoder Desktop，在聊天框输入：

```
/create-skill
```

Qoder 的 `/create-skill` 内置 Skill 会引导你一步步创建新的 SKILL.md 文件。完成后将生成的目录放入 `skills/` 位置即可。

#### 方式三：通过 npx skills 命令

在 Qoder Desktop 的终端面板或系统终端中执行：

```bash
# 从 GitHub 仓库安装
npx skills add https://github.com/lishuaibin/ai-skills --skill prd-review -a qoder
npx skills add https://github.com/lishuaibin/ai-skills --skill design-review -a qoder
npx skills add https://github.com/lishuaibin/ai-skills --skill ddd-domain-design -a qoder
```

#### 方式四：从 Qoder Marketplace 安装

Qoder Marketplace 提供一键安装（需要 v0.12.2+），点击"Install"后自动下载到对应目录。

### 3.3 验证 Skill 加载成功

重启 Qoder Desktop 后，在聊天框输入 `/` 查看已加载的 Skill 列表。如果看到 `prd-review`、`design-review`、`ddd-domain-design` 即导入成功。

### 3.4 验证文件完整性

每个 Skill 目录必须包含以下文件：

```
prd-review/
├── SKILL.md                     ← 技能入口（必需）
├── references/review-checklist.md
├── references/review-methodology.md
├── references/report-template.md
├── references/large-doc-protocol.md
├── scripts/size-check.sh
├── scripts/id-extractor.py
├── scripts/structure-checker.py
├── scripts/placeholder-counter.py
└── scripts/risk-scorer.py

design-review/
├── SKILL.md
├── references/...
└── scripts/...

ddd-domain-design/
├── SKILL.md
├── REFERENCE.md
├── checklists/phase-pre.md ~ phase3.md
├── prompts/generator-prompt.md
├── prompts/validator-prompt.md
├── prompts/extractor-prompt.md
└── scripts/checklist-validator.js
```

---

## 4. Skill 详解

### 4.1 prd-review — PRD 文档审查

#### 适用场景

- 产品经理写完 PRD 后做 **自检**，在提交评审前发现并修复问题
- 评审人在评审会前获取 **预审报告**，聚焦高价值决策

#### 在 Qoder 中使用

打开 Qoder Desktop，在聊天框输入：

```
审查PRD
帮我看下这个 PRD /path/to/prd.md
评审PRD /path/to/prd.md
/review PRD ./docs/auth-prd.md
```

AI 自动匹配 `prd-review` Skill，无需手动指定。

#### 文档规模与处理协议

| 文档规模 | 自动选择协议 | 处理方式 |
|----------|-------------|---------|
| < 2000 行 | 标准流程 | 全文加载 → AI 直接审查 |
| 2000–20000 行 | v2 分层 | 预提取 → 分层审查 |
| > 20000 行 | v3 混合 | 脚本流水线 0 token → LLM 语义审查 |

#### 审查维度（8 维度）

| 维度 | 权重 | 检查项示例 |
|------|------|-----------|
| ① 文档元数据与结构 | 8.3% | 版本格式、修订记录、作者≠审核人 |
| ② ID 体系交叉验证 | 15% | 12 种 ID 格式、17 条跨章节引用、悬空引用 |
| ③ 图表代码化与一致性 | 15% | Mermaid/mxGraphModel 校验、泳道图与描述一致 |
| ④ 跨章节逻辑闭环 | 15% | 痛点→目标→验收、角色一致性 |
| ⑤ 填写规范符合性 | 15% | SMART、P0/P1/P2 优先级、23 条规范 |
| ⑥ 信息填充度 | 15% | 5 类占位符统计、核心章节填充率 |
| ⑦ 附录二质量清单 | 8.3% | 22 项自动化（BRD 映射 8 + 结构 9 + 规范 5）|
| ⑧ 可读性与专业度 | 8.3% | 模糊表述检测、术语一致性 |

---

### 4.2 design-review — 概要设计审查

#### 适用场景

- 研发负责人写完概要设计后做 **自检**
- 架构师评审前获取 **预审报告**

#### 前置条件

> ⚠️ **必须先通过 prd-review 审查** — PRD 基线不可靠则设计审查不可信

#### 在 Qoder 中使用

```
审查概要设计 /path/to/design.md
架构评审 /path/to/design.md
/review design ./hlds/payment-hld.md

# 带上 PRD 文件
审查概要设计 /path/to/design.md /path/to/prd.md
```

#### 审查维度（8 维度）

| 维度 | 权重 | 关键检查项 |
|------|------|-----------|
| ① 文档元数据与合规性 | 8.3% | 关联 PRD 必填、ADR 状态一致性 |
| ② ID 与跨文档引用 | 15% | 7 种设计 ID + 17+ 内部引用 + 6 项跨文档 PRD 引用 |
| ③ 图表代码化与架构 | 15% | 9 类架构图齐全性 + Mermaid 校验 |
| ④ PRD 六维追溯 | 15% | D/B/INT/EX/R/G 全覆盖，P0 缺设计 = 🔴 |
| ⑤ ADR 质量审查 | 15% | 9 字段完整性 + 替代方案 ≥ 2 + 实质放弃原因 |
| ⑥ 规范与逻辑闭环 | 15% | 31 条规范 + 6 条黄金闭环链 |
| ⑦ 安全与可执行性 | 8.3% | STRIDE 6 维全量 + 4 层安全方案 + 迁移可执行性 |
| ⑧ 质量清单+填充率 | 8.3% | 附录三 27 项 + 9 类架构图填充率 |

#### 安全建模特色：STRIDE

```
S — Spoofing（欺骗）     防身份伪造
T — Tampering（篡改）    防数据篡改
R — Repudiation（抵赖）  防否认（最易遗漏！）
I — Info Disclosure（信息泄露）防数据泄露
D — Denial of Service（拒绝服务）防服务不可用
E — Elevation of Privilege（权限提升）防越权

缺任何一类 = 🔴 阻断
```

---

### 4.3 ddd-domain-design — DDD 领域驱动设计

#### 适用场景

- 架构师根据 PRD 进行 **领域建模**
- 在概要设计之前完成 **限界上下文划分** 和 **聚合设计**

#### 前置条件

- 输入文档为 PRD（产品需求文档）
- PRD 须包含：业务实体、业务场景、功能模块、业务流程、数据治理、角色

#### 在 Qoder 中使用

```
DDD 建模 /path/to/prd.md
领域驱动设计 /path/to/prd.md
领域建模 /path/to/prd.md
```

#### 核心架构：Generator + Validator 闭环

```
主 Agent（Qoder）
    │
    ├── 分派 Generator 子 Agent → 生成交付物
    │
    ├── 分派 Validator 子 Agent → 按 checklist 逐条验证
    │
    └── PASS? → 进入下一阶段
            FAIL → Generator 修复（最多 3 次重试）
```

#### 四阶段门控

| 阶段 | 名称 | 产出物 | 验证重点 |
|------|------|--------|---------|
| Phase -1 | PRD 预提取（可选） | `prd-index-FINAL.md` | 实体/场景/功能/流程/角色 清单 |
| Phase 0 | PRD 验证 | `prd-validation-FINAL.md` | PRD 完整性与一致性 |
| Phase 1 | 业务建模 | `01-business-modeling-FINAL.md` | 限界上下文 + 四色模型 + 聚合 |
| Phase 2 | 技术建模 | `02-technical-modeling-FINAL.md` | 领域模型 + 服务划分 + MySQL DDL |
| Phase 3 | 最终交付 | `ddd-domain-design.md` | 完整领域设计文档 |

#### 铁律（6 条）

| # | 规则 | 说明 |
|---|------|------|
| T1 | Generator ≠ Validator，两个独立子 Agent | 避免自审自批 |
| T2 | Generator 产出后立即验证 | 不可跳过验证阶段 |
| T3 | Validator 必须输出 ✅ PASS 或 ❌ FAIL | 判定必须明确 |
| T4 | BLOCKER ≥ 1 → 必须 FAIL | 不可降级放过 |
| T5 | feedback/ 每个阶段非空 | 验证必须有记录 |
| T6 | 上一阶段无 FINAL，禁止下一阶段 | 不漏级跳步 |

---

## 5. 组合工作流

### 5.1 标准全流程

在 Qoder Desktop 中依次执行：

**Step 1：PRD 审查（产品经理）**

```
在 Qoder 聊天框输入：
审查PRD /path/to/prd.md

# 按审查报告修复 P0/P1 问题后，再次审查
# 重复直到：P0/P1 清零 + 综合评分 ≥ 7
```

**Step 2：DDD 建模（架构师）**

```
在 Qoder 聊天框输入：
领域建模 /path/to/prd.md

# Qoder 自动执行 Generator → Validator 闭环四阶段
# 产出领域设计文档
```

**Step 3：概要设计审查（研发负责人）**

```
在 Qoder 聊天框输入：
审查概要设计 /path/to/design.md /path/to/prd.md

# Qoder 自动关联 PRD 做六维追溯
# STRIDE 安全建模 + ADR 质量审查
```

### 5.2 多轮自检迭代模式

核心理念：**AI 审查是作者的自检工具，不是评审人的替代品。**

```
写 PRD → [AI 自检] → 输出报告 → 按报告修复 → 再自检 → 通过!
  ↑                                                     │
  └────────────────── 多轮迭代 ──────────────────────────┘
                              ↓ (P0/P1 清零 + 评分 ≥ 7)
                   提交评审：PRD 文档 + AI 通过报告
```

`ddd-domain-design` 内置了更严格的自检闭环：

```
Generator → Validator → PASS? → 下一阶段
                          FAIL → 修复 → 再验证
                              ↻ 最多 3 次
```

### 5.3 文档链质量守护闭环

```
┌─────────────────────────────────────────────────────────────────┐
│                    Qoder Desktop 工作流                          │
│                                                                  │
│  聊天输入             自动匹配 Skill              产出            │
│  ──────────         ──────────────             ──────           │
│  "审查PRD"      →   prd-review        →  审查报告（评分+问题清单）│
│  "领域建模"     →   ddd-domain-design →  领域设计文档             │
│  "审查概要设计" →   design-review     →  审查报告（含PRD追溯）    │
│                                                                  │
│  关键原则：前一阶段未通过，不进入下一阶段                          │
│  门禁条件：P0/P1 清零 + 评分 ≥ 7                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 6. 最佳实践

### 6.1 文档模板准备

| Skill | 依赖模板 | 要求 |
|-------|---------|------|
| `prd-review` | 七层架构 PRD 模板（12 种 ID） | 模板对齐后方可准确审查 |
| `design-review` | 14 章 + 3 附录概要设计模板 | 同上 |
| `ddd-domain-design` | PRD 含实体/场景/功能/流程/角色 | — |

### 6.2 Qoder Desktop 配置建议

1. **在 AGENTS.md 中声明 Skill**：Qoder Desktop 支持 AGENTS.md 记忆文件，在其中写明 Skill 清单可帮助 AI 更准确匹配。

```markdown
## Agent Skills

### prd-review
PRD 文档结构化审查。8 维度 70+ 检查项。支持三重协议适配任何规模文档。
触发关键词：审查PRD、评审PRD、PRD质量检查、/review PRD

### design-review
概要设计文档结构化审查。8 维度 110+ 检查项。含 STRIDE 安全建模。
前置依赖：prd-review 必须通过。
触发关键词：审查概要设计、架构评审、技术方案审查、/review design

### ddd-domain-design
DDD 领域驱动设计闭环。四阶段门控，G-V 双子 Agent。
输入：PRD 文档。输出：领域设计文档。
触发关键词：DDD 建模、领域驱动设计、领域建模
```

2. **如需 Experts 模式**：在 Qoder Desktop 中切换到 Experts 模式，可以为每个 Skill 创建一个 Expert 角色，让他们并行工作。

3. **Skill 匹配不精准时**：在描述中加入 `trigger_keywords` 中的关键词可提高匹配率。

### 6.3 大文档处理策略

| 文档大小 | 处理方式 | 预期时间 |
|----------|---------|---------|
| < 2000 行 | AI 直接审查 | 3-5 分钟 |
| 2000–20000 行 | 分层协议（自动）| 5-10 分钟 |
| > 20000 行 | 脚本流水线 + 语义审查 | 10-15 分钟 |

超大文档的脚本流水线（ID 提取、结构检查、占位符统计、风险评分）是零 token 消耗的机械检查，AI 只做语义层面的审查。

---

## 7. 常见问题

**Q1：Skill 导入后 Qoder Desktop 无法识别？**
A：重启 Qoder Desktop 即可。Skill 在启动时自动加载。确认目录名称与 `SKILL.md` 中 frontmatter 的 `name` 字段一致。

**Q2：描述和 Skill 不匹配怎么办？**
A：在描述中加入 `trigger_keywords` 中的关键词（如"审查PRD"、"架构评审"）。也可以在 `SKILL.md` 的 `description` 字段中补充更多触发词。

**Q3：ddd-domain-design 的 DDD 建模要多久？**
A：标准 PRD（<2000 行）约 10-15 分钟完成 4 阶段。每阶段 Generator → Validator 闭环，需要多轮交互。

**Q4：三个 Skill 必须一起用吗？**
A：不是。可以独立使用 `prd-review` 进行 PRD 审查，这通常是最先落地的场景。`design-review` 依赖 `prd-review` 前置通过。

**Q5：Qoder Desktop 和 CLI 都用，Skill 要装两次吗？**
A：不需要。Qoder Desktop 和 Qoder CLI 共享同一套 Skill 目录 `~/.qoder/skills/`，安装一次两边都生效。

**Q6：审查报告能导出吗？**
A：可以。Skill 产出的审查报告是 Markdown 格式，AI 会通过 Write 工具写入文件。你也可以直接在 Qoder Desktop 中复制聊天内容。

**Q7：怎么用飞书文档？**
A：当前 Skill 假设文档是本地 Markdown 文件。飞书文档需要先导出为 Markdown 再审查。Qoder 未来可通过 MCP 协议集成飞书 API。
