---
name: ddd-domain-design
description: Use when performing DDD domain modeling from PRD documents with a closed-loop generator-validator workflow. Dispatches separate Generator Agent and Validator Agent subagents through phase gates (PRD validation → business modeling → technical modeling → final output), each requiring checklist PASS before advancing. Applies four-color modeling, bounded contexts, aggregates, domain models, services, and MySQL DDL.
---

# DDD 领域驱动设计 — 闭环 Skill

将 PRD 文档转化为 DDD 领域设计文档。**采用"输入→处理→输出→验证→反馈"闭环逻辑**，通过两个独立子 Agent（Generator + Validator）和阶段门控确保质量。

## 前置条件

- 输入文档为 **PRD（产品需求文档）**
- PRD 须包含：业务实体、业务场景、功能模块、业务流程、数据治理、角色

## 核心理念

> **统一语言**：业务术语与技术术语一致。
> **战略先于战术**：先画限界上下文，再设计聚合内部。
> **聚合保护不变量**：不是数据库事务边界。
> **交付物必须通过清单验证才能推进**：每个阶段都有 PASS/FAIL 门控。

## 大文档处理协议（PRD > 50KB 或 > 2000 行）

> 当 PRD 文档超过 50KB 或 2000 行时，自动启用以下流程。

### 触发条件

主 Agent 在开始执行前检查 PRD.md 文件大小或行数：
- **≤ 50KB 且 ≤ 2000 行**：按标准流程执行（直接注入 PRD 全文）
- **> 50KB 或 > 2000 行**：启用大文档处理协议（先预提取，再按需加载）

### Phase -1: PRD 预提取

**目的**：从大型 PRD 中提取结构化索引，减少后续阶段 Generator Agent 的 token 消耗。

**执行流程**：
```
主 Agent
  │
  ├── 分派 Extractor 子 Agent
  │     输入: PRD.md 全文（可分块处理，每块 ≤ 500 行）
  │     输出: deliverables/prd-index-v1.md
  │
  ├── 分派 Validator 子 Agent
  │     输入: deliverables/prd-index-v1.md + checklists/phase-pre.md
  │     输出: feedback/phase-pre-v1.md
  │
  └── 判定: PASS → 保存为 deliverables/prd-index-FINAL.md
            FAIL → 反馈给 Extractor 修复（最多 3 次重试）
```

**Extractor Agent 职责**：
- 从 PRD 提取 7 类结构化信息：实体清单、场景清单、功能清单、流程清单、异常流程清单、角色清单、PRD 章节索引
- 保持原文术语和 ID 编号
- 输出为结构化 Markdown 表格
- 分块策略：按章节边界分块，单章 > 500 行时按段落切分，各块去重后合并

**输出路径**：`deliverables/prd-index-FINAL.md`

**失败处理**：与 Generator/Validator 一致，最多 3 次重试，超过则终止流程。

### 按需加载策略

Phase -1 PASS 后，后续阶段的 Generator Agent 按以下策略接收输入：

| 阶段 | 接收内容 | 来源 |
|------|----------|------|
| Phase 0 | `prd-index-FINAL.md`（结构化索引）+ PRD 中流程/场景/实体章节原文 | 索引 + 关键章节 |
| Phase 1 | `prd-index-FINAL.md` + `prd-validation-FINAL.md` + PRD 中实体/模块章节原文 | 索引 + 验证报告 + 关键章节 |
| Phase 2 | `01-business-modeling-FINAL.md` | 仅上一阶段 FINAL（不依赖 PRD） |
| Phase 3 | 全部前三个阶段 FINAL 交付物 | 仅 FINAL 交付物 |

**关键章节定义**：
- Phase 0 关键章节：PRD 中所有包含"流程"、"场景"、"角色"的章节
- Phase 1 关键章节：PRD 中所有包含"实体"、"模块"、"功能"的章节
- Phase 2/3：不需要 PRD 原文

**关键章节定位**：通过 `prd-index-FINAL.md` 中的"PRD 位置"列，主 Agent 按需读取 PRD 中对应章节的原文注入到 Generator prompt 中。

### 交叉验证机制

Validator Agent 在 Phase 0/1 验证时，额外执行：
- 将 Generator 输出的实体/场景/功能清单与 `prd-index-FINAL.md` 对比
- 检查是否有遗漏（索引中有但交付物中无）
- 检查是否有新增（交付物中有但索引中无 → 这是补充，非遗漏）

**匹配规则**：
- 实体匹配：名称完全匹配 或 ID 匹配
- 场景匹配：ID 匹配（S-XXX 格式）
- 功能匹配：ID 匹配（F-XXX 格式）或名称完全匹配
- 流程匹配：步骤序列匹配（允许顺序微调）
- 角色匹配：名称完全匹配

**遗漏判定**：索引中有但交付物中无 → BLOCKER
**补充判定**：交付物中有但索引中无 → 正常（记录为 Generator 补充）

## 闭环架构

```
┌──────────────────────────────────────────────────────────┐
│                    主 Agent（编排器）                     │
└──────────┬───────────────────────────────────┬───────────┘
           │ 分派 Generator                    │ 分派 Validator
           ▼                                   ▼
┌──────────────────┐              ┌────────────────────────┐
│ Generator Agent  │ ──交付物──→ │ Validator Agent        │
│ (子 Agent A)     │  阶段 N      │ (子 Agent B)           │
│                  │ ─────────→  │ 读取 checklist/        │
│ 读取 PRD / 修复  │              │ 逐条语义验证           │
│ 后的交付物       │              │                        │
└──────────────────┘              └───────────┬────────────┘
                                              │
                                    ┌─────────┴──────────┐
                                    │ PASS?              │
                                    ├──────────┬─────────┤
                                    │ ✅ PASS  │ ❌ FAIL │
                                    ├──────────┼─────────┤
                                    │ 进入下   │ 输出反馈 │
                                    │ 一阶段   │→ Generator│
                                    │          │ 修复后重验│
                                    └──────────┴─────────┘
```

**铁律**：
- Generator Agent ≠ Validator Agent（必须是两个独立的子 Agent 分派）
- 每个阶段最多重试 **3 次**（v1 生成 + v2 修复 + v3 修复），超过则终止
- 上一阶段 FAIL → 不进入下一阶段
- Validator 必须以 PASS/FAIL 明确判定，不可模糊通过
- **Validator 不是脚本运行，是智能子 Agent 分派，进行语义级验证**

## 工作目录结构

```
项目根目录/
├── PRD.md                                     ← 输入：PRD 文档
├── checklists/
│   ├── phase-pre.md | phase0.md | phase1.md | phase2.md | phase3.md ← 检查清单
├── deliverables/                              ← Generator/Extractor 输出
│   ├── prd-index-FINAL.md                     ← Phase -1 输出（大文档模式）
│   ├── prd-validation-FINAL.md                ← Phase 0 输出
│   ├── 01-business-modeling-FINAL.md          ← Phase 1 输出
│   ├── 02-technical-modeling-FINAL.md         ← Phase 2 输出
│   └── ddd-domain-design.md                   ← Phase 3 输出
└── feedback/                                  ← Validator 报告
```

## Generator Agent 职责

**角色定位**：将 PRD 通过 DDD 建模流程产出各阶段交付物。

**核心纪律**：
- 严格按阶段顺序执行，不可跳步
- 不可自验证
- 收到反馈后必须逐条回应并修复

### 首次生成（v1）

**输入**：
- `prd`: PRD.md 全文
- `previous_output`: 上一阶段 FINAL 交付物（Phase 0 为 None）
- `checklist`: checklists/phaseN.md（了解要满足哪些检查项）
- `reference`: REFERENCE.md 对应章节（模板/方法论指导）

**输出**：`deliverables/{file}-v1.md`

### 收到反馈后的修复流程（v2+, retry 时）

**额外输入**：
- `feedback`: feedback/phaseN-v{attempt}.md（上一次 Validator 验证报告）

| 步骤 | 操作 | 规范 |
|------|------|------|
| 1 | 读取 Validator 验证报告 | 对照上一次 Validator 报告 |
| 2 | 逐条处理 BLOCKER 问题 | **必须全部修复，无例外** |
| 3 | 处理 MINOR 问题 | 修复或说明不修复理由 |
| 4 | 在交付物修改处标注 `[FIXED: P-XXX]` | 放在修改处末尾 |
| 5 | 输出新版本 `deliverables/…-v{attempt+1}.md` | 保留完整内容，末尾附修复记录 |

**修复标记规范**：
- `[FIXED: P-001]` — 已修复 BLOCKER 问题
- `[SKIP: P-002, 理由: 该条目已归属订单上下文，非重复]` — 拒绝修复，说明理由

**修复记录格式**（放在交付物末尾）：

```markdown
---
## 修复记录（v{新版本号}）

| 问题编号 | 原严重程度 | 处理方式 | 修复位置 |
|---------|-----------|---------|---------|
| P-001 | BLOCKER | [FIXED] | 第 5 节新增上下文划分依据表 |
| P-002 | MINOR | [SKIP: 理由…] | 说明在第 2.1 节 |
```

## Validator Agent 职责

**角色定位**：独立于 Generator 的子 Agent，以专业视角验证交付物质量。

**核心纪律**：
- **必须明确判定 PASS 或 FAIL**，不可模糊（"看起来不错但…"→ 必须明确判定）
- **BLOCKER ≥ 1 → 必须判定 FAIL**
- **检查结论须有证据**：引用交付物中的具体章节或位置（"第 N 节包含…"或"第 N 节缺少…"）
- **不猜测 Generator 的意图**——只看交付物中是否实际存在
- **不帮 Generator 写交付物**——只提出问题
- **如果是 retry 验证**：必须对比上一版反馈报告，确认修复是否生效

### 首次验证流程（v1）

```
1. 读取交付物全文（deliverables/{file}-v1.md）
2. 加载 checklists/phaseN.md（当前阶段检查清单）
3. 加载 REFERENCE.md 对应章节（了解期望的模板格式）
4. 对检查清单中的每一个检查项：
   a. 在交付物中搜索相关内容
   b. 语义理解其含义，判定是否满足"通过标准"
   c. 如 PASS → 记录证据位置（第 X 节/第 Y 行）
   d. 如 FAIL → 记录问题描述 + 严重程度
5. 生成验证报告 → feedback/phaseN-v1.md
```

### 修复验证流程（v2+, retry 时）

在首次验证流程基础上，额外执行：

```
6. 读取 feedback/phaseN-v{attempt-1}.md（上一次验证报告）
7. 对上一次报告中的每个问题 P-XXX：
   a. 检查交付物中是否有 [FIXED: P-XXX] 或 [SKIP: P-XXX]
   b. 如有 [FIXED] → 验证修改内容是否真正解决了问题
   c. 如有 [SKIP] → 判定理由是否成立
   d. 如两者都无 → 问题被忽略 → FAIL
8. 输出"修复验证"表格，记录每个问题的验证结果
```

### 修复验证输出格式

在验证报告中追加：

```markdown
### 修复验证（retry 时必须有）

| 反馈编号 | Validator 判定 | 验证结果 | 证据 |
|---------|--------------|---------|------|
| P-003（v1 BLOCKER） | FIXED | ✅ 已修复 | 第 5 节新增上下文划分依据表 |
| P-004（v1 BLOCKER） | FIXED | ❌ 修复无效 | 修改内容不满足要求 |
| P-005（v1 MINOR, SKIP） | SKIP | ⚠️ 理由成立 | 理由合理 |
```

### 判定规则

| 条件 | 判定 |
|------|------|
| BLOCKER ≥ 1 | FAIL |
| BLOCKER = 0 且 MINOR = 0 | PASS |
| BLOCKER = 0 但有 MINOR | PASS（MINOR 记录不阻断） |
| retry 问题未修复 | FAIL |

### 验证报告标准格式

```markdown
# Phase N 验证报告

**阶段**: Phase N — 【阶段名称】
**交付物**: deliverables/{文件名}-v{版本号}.md
**验证日期**: YYYY-MM-DD
**验证结果**: ❌ FAIL

## 检查清单结果

| 编号 | 检查项 | 结果 | 证据/说明 |
|------|--------|------|----------|
| C1-01 | 实体清单存在 | ✅ | 第 3 节包含业务主体清单表 |
| C2-01 | 实体关系图存在 | ✅ | 第 4 节包含 mermaid erDiagram |
| ... | ... | ... | ... |

## BLOCKER 问题（≥1 则 FAIL）

| 编号 | 问题描述 | 修改建议 | 交付物位置 |
|------|---------|---------|-----------|
| P-001 | 【具体缺失/错误】 | 【如何修改】 | 【第 N 节】 |

## MINOR 问题

| 编号 | 问题描述 | 修改建议 | 交付物位置 |
|------|---------|---------|-----------|
| P-002 | 【描述】 | 【建议】 | 【第 N 节】 |

## 修复验证（retry 时必须有）

| 反馈编号 | Validator 判定 | 验证结果 | 证据 |
|---------|--------------|---------|------|
| P-003（v1 BLOCKER） | FIXED | ✅ 已修复 | 第 X 节新增表格 |

## 结论

❌ **FAIL** — N 个 BLOCKER，M 个 MINOR。BLOCKER 问题必须修复。
```

### 判定格式强制要求（T3/T4）

Validator 的验证报告**必须**包含以下行之一（且仅一行，不得修改格式）：

```
**验证结果**: ✅ PASS
```

或

```
**验证结果**: ❌ FAIL
```

这是主 Agent 判断下一操作的唯一依据。如果缺少此行、格式不正确、或同时出现两行，判定为 **无效报告**。

**一致性规则**:
| 条件 | 必须输出 |
|------|---------|
| BLOCKER ≥ 1 | `**验证结果**: ❌ FAIL` |
| BLOCKER = 0 | `**验证结果**: ✅ PASS` |
| verdict 与 BLOCKER 行数不一致 | 无效报告 |

### BLOCKER 证据质量要求

Validator 在输出每个 BLOCKER 前，确保:
1. **证据明确** — 引用交付物中的具体章节位置（如 "第 5 节缺少..." 而非 "看起来缺少..."）
2. **修改可执行** — 给出具体的修改方向（如 "新增 Mermaid erDiagram，包含 E-001 至 E-029"）

如果某疑似问题不满足以上两项，降级为 MINOR 或排除，不作为 BLOCKER 输出。

## ⚠️ 铁律：闭环不可跳过

以下规则为强制性约束。违反任意一条即视为 **流程无效**，主 Agent 必须立即终止并报告。

| # | 规则 | 判定方式 |
|---|------|---------|
| T1 | **必须分派两个独立子 Agent** — Generator 和 Validator 必须通过 `Task` 工具分别 dispatch，不可在主 Agent 会话中自行生成 + 自行验证 | dispatch 调用次数 ≥ 2 |
| T2 | **Generator 产出后必须立即 dispatch Validator** — 不可跳过验证直接进入下一阶段 | Generator 输出写入后必须有 Validator dispatch |
| T3 | **Validator 必须产出判定** — 反馈文件中必须包含且仅包含一行 `**验证结果**: ✅ PASS` 或 `**验证结果**: ❌ FAIL` | 文件包含该字符串 |
| T4 | **BLOCKER ≥ 1 → 必须判定 FAIL** — 不可降级、不可忽略 | BLOCKER 行数 ≥ 1 时 verdict 为 FAIL |
| T5 | **feedback/ 不可为空** — 每个阶段必须生成 `feedback/phase{N}-v{attempt}.md` | 文件存在且非空 |
| T6 | **未通过验证不得推进** — Phase N 没有 `*-FINAL.md` 文件时，禁止启动 Phase N+1 | `exists({prev_final}.md)` 为真 |

> 💡 自检：执行每个阶段前，主 Agent 应逐条对照以上 6 条确认条件满足，不可跳过。

---

## 执行指令

### Workspace 初始化（执行任何 Phase 前必须完成）

主 Agent 在执行任何 Phase 前，必须完成 workspace 目录设置：

1. 创建 workspace 目录（如不存在）:
   `workspace/{checklists, deliverables, feedback, prompts}/`

2. 填充 checklists/:
   - 优先从 skill 源目录复制 `checklists/*.md` → `workspace/checklists/`
   - 如 skill 源目录不可用，检查 `workspace/checklists/` 是否已有文件 → 已有则跳过
   - 如两者都不可用 → ERROR → TERMINATE

3. 填充 prompts/:
   - 从 skill 源目录复制 `prompts/*.md` → `workspace/prompts/`

4. 确认 PRD 文本内容可用

初始化完成后方可进入 Phase -1 或 Phase 0。

### 主循环

```
# === Phase -1 条件触发 ===
IF PRD > 50KB 或 PRD > 2000 行:
    执行 Phase -1 预提取流程（大文档处理协议）
    读取 deliverables/prd-index-FINAL.md → prd_index
ELSE:
    prd_index = None

FOR each phase in [0, 1, 2, 3]:
    attempt = 0

    # === 前置断言: Phase 依赖检查（T6） ===
    IF phase > 0 AND NOT exists(deliverables/{prev_final_file}.md):
        写入 feedback/abort-phase{N}.md: "Phase {phase-1} 未产出 FINAL 交付物，Phase {phase} 无法启动"
        向用户报告阻塞 → TERMINATE

    # === 循环: 生成 → 验证 → 判定 → 修复 ===
    WHILE attempt <= 2:  # 最多 3 次: attempt=0(v1), 1(v2), 2(v3)

        # ========== 步骤 1: Generator 分派（T1/T2） ==========
        # ⚠️ 必须通过 Task 工具 dispatch 独立子 Agent（不可复用 Validator 的 session）
        构造 Generator 输入:
            IF phase == 0 AND prd_index 存在:
                读取 prd_index → index_text
                根据 index_text 中的 PRD 位置，读取关键章节原文 → key_chapters
                prd_text = index_text + key_chapters
            ELSE IF phase == 0:
                读取 PRD → prd_text
            ELSE:
                读取 deliverables/{prev_final}.md → prev_text

            读取 checklists/phase{phase}.md → checklist_text
            读取 REFERENCE.md 相关章节 → reference_text
            IF attempt > 0:
                读取 feedback/phase{phase}-v{attempt}.md → feedback_text

            按 prompts/generator-prompt.md 模板注入上述内容

        使用 Task 工具 dispatch Generator 子 Agent:
            subagent_type: standard
            prompt: 上一步构造的完整 prompt

        收到 Generator 输出 → 写入 deliverables/{file}-v{attempt}.md

        # ⚠️ 调度确认: 验证 Generator 产出文件存在
        IF NOT exists(deliverables/{file}-v{attempt}.md) 或文件为空:
            ERROR: "Generator 未产出交付物" → RETRY dispatch (最多额外 1 次)
            IF 额外 1 次仍失败 → TERMINATE

        # ========== 步骤 1.5 (可选): 自动化预检查 ==========
        # 主 Agent 可调用 scripts/checklist-validator.js 快速预检查
        # 脚本输出作为 Validator 的附加输入（automated_report），不替代 Validator
        automated_report = 可选(运行 scripts/checklist-validator.js)

        # ========== 步骤 2: Validator 分派（T1/T2） ==========
        # ⚠️ 必须 dispatch 与 Generator 不同的独立子 Agent
        构造 Validator 输入:
            读取 deliverables/{file}-v{attempt}.md → deliverable_text
            读取 checklists/phase{phase}.md → checklist_text
            读取 REFERENCE.md 相关章节 → reference_text
            IF attempt > 1:
                读取 feedback/phase{phase}-v{attempt-1}.md → prev_feedback_text
            ELSE:
                prev_feedback_text = None
            IF prd_index 存在 AND phase <= 1:
                读取 deliverables/prd-index-FINAL.md → prd_index_text

            将以上内容 + automated_report(可选) 填入 prompts/validator-prompt.md 模板

        使用 Task 工具 dispatch Validator 子 Agent:
            subagent_type: standard（不可复用 Generator 的 session）
            prompt: 上一步构造的完整 prompt

        收到 Validator 输出 → 写入 feedback/phase{phase}-v{attempt}.md

        # ⚠️ 调度确认 + T3/T5: 验证 Validator 产出
        IF NOT exists(feedback/phase{phase}-v{attempt}.md) 或文件为空:
            ERROR: "Validator 未产出反馈文件" → RETRY dispatch (最多额外 1 次)

        读取 feedback/phase{phase}-v{attempt}.md
        IF 文件中不包含 "**验证结果**:" 行:
            ERROR: "Validator 判定格式不正确（缺少 **验证结果**: 行）" → RETRY dispatch

        # ========== 步骤 3: 主 Agent 判定（T4） ==========
        解析 feedback 中的 "**验证结果**:" 行 → verdict

        IF verdict contains "✅ PASS":
            # T6: 保存 FINAL 文件
            将 deliverables/{file}-v{attempt}.md 去除修复记录部分
            保存为 deliverables/{file}-FINAL.md
            BREAK → 进入 Phase N+1

        IF verdict contains "❌ FAIL" AND attempt < 2:
            attempt += 1
            CONTINUE LOOP（Generator 读取 feedback 后修复）

        IF verdict contains "❌ FAIL" AND attempt == 2:
            执行逃生协议（最大重试耗尽，见下方）→ TERMINATE
```

### 逃生协议（最大重试耗尽）

当 Generator 修复 3 次（v0 初始生成 → v1 修复 → v2 修复）后 Validator 仍判定 BLOCKER ≥ 1:

1. 保存所有中间产物（不删除）:
   - `deliverables/{file}-v0.md` ~ `v2.md`
   - `feedback/phase{N}-v0.md` ~ `v2.md`

2. 生成终止报告 → `feedback/phase{N}-TERMINATED.md`:
   - Phase 编号
   - 未解决 BLOCKER 清单
   - 历史修复尝试记录
   - 可能根因分析
   - 建议人工干预步骤

3. 向用户报告阻塞，提供所有相关文件路径
4. 终止流程，不进入下一阶段

**模型选择建议**：
- Generator 子 Agent：standard 模型（建模和结构化输出）
- Validator 子 Agent：standard 模型（需要判断力和证据收集）
- 主 Agent：使用最可用模型（负责调度和判定）

## 排除项

- **不包含** 领域事件机制（Domain Events）
- **不包含** 领域工厂（Domain Factories）

> ⚠️ 四色建模中 🔴 "关键业务事件" 是业务建模概念，不等于 DDD "领域事件" 机制。

## 争议仲裁流程

当 Generator 对 Validator 的 BLOCKER 使用 `[SKIP]` 标记并给出理由，而 Validator 在 retry 验证中判定 "理由不成立" 时：

1. 主 Agent 介入仲裁
2. 仲裁依据: 引用 REFERENCE.md 中对应章节的规则作为判定标准
3. 主 Agent 做出最终判定并记录到 `feedback/audit-phase{N}.md`
4. 仲裁为终局:
   - Generator SKIP 成立 → Validator 不得再次标记 FAIL
   - Validator BLOCKER 成立 → Generator 必须修复，不得再次 SKIP
5. 同一问题最多仲裁 **1 次**，不进入二次循环

---

## 常见反模式

| 反模式 | 正确做法 |
|--------|---------|
| 聚合过大 | 聚合只为保护不变量 |
| 跨聚合直接对象引用 | 跨聚合只通过 ID 引用 |
| 限界上下文按技术层划分 | 按业务能力划分 |
| 数据库先于领域模型 | 领域模型先于数据库 |
| 业务逻辑泄露到应用服务 | 业务逻辑内聚到领域层 |
| 主 Agent 自生成自验证（不 dispatch 子 Agent） | 必须通过 Task 工具分派 Generator 和 Validator 两个独立子 Agent |
| 跳过 checklist 直接验证 | 必须严格对照 checklists/ 中对应阶段的清单 |
| retry 时不传上一版反馈 | 必须传递上一版反馈报告供 Validator 对比修复 |
| Generator/Validator 子 Agent 自行写文件 | 子 Agent 只输出文本，文件写操作由主 Agent 执行 |
| 大 PRD 直接全文注入 Generator | PRD > 50KB 时启用预提取，按需加载关键章节 |
| Extractor 做语义分析或建模 | Extractor 只提取原文信息，不做分析 |
| Validator 不对比结构化索引 | 大文档模式下 Validator 必须对比 prd-index 检查完整性 |
| 主 Agent 在自身会话中生成建模内容 | 主 Agent 只负责调度、判定和文件操作，建模内容由 Generator/Validator 子 Agent 产出 | 违反将导致闭环失效，Validator 验证形同虚设 |
| 主 Agent 忽略 feedback/ 为空继续推进 | 每个阶段必须验证 feedback/phase{N}.md 存在且非空后才判定 | 违反即跳过整个验证环节 |
| 主 Agent 跳过 workspace 初始化直接执行 Phase 0 | 必须先确保 checklists/ 和 prompts/ 在 workspace 中就位 | 无检查清单则无法执行验证 |

## 参考文档

- [REFERENCE.md](REFERENCE.md) — 模板、方法论、术语说明
- [prompts/](prompts/) — Generator 和 Validator 子 Agent 提示词模板
- [checklists/](checklists/) — 阶段门控检查清单
- [scripts/](scripts/) — Wiki 脚手架脚本（可选辅助工具）
