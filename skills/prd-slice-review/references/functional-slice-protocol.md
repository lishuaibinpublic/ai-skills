# 功能切片协议 v4.0

## 1. 切片定义与核心原则

### 1.1 什么是功能切片

功能切片（Functional Slice）是将超大 PRD 按业务功能边界拆分成可独立审查、可独立验收、可独立追溯的逻辑单元。

### 1.2 核心原则

1. **切片是上下文单元，不是执行单元**
   - 切片的目的是让审查更聚焦，不是拆分开发任务

2. **切片必须保留原始证据**
   - 每个切片要能追溯到 PRD 原文片段

3. **切片连接验收、规则和代码**
   - 切片不只是标题，要关联验收项、业务规则、候选模块

4. **切片粒度面向业务验收，不是代码文件**
   - 一个切片对应一个业务方能理解的能力域

### 1.3 为什么需要功能切片

| 场景 | 不用切片 | 用切片 |
|------|---------|-------|
| **上下文管理** | 加载全文（可能溢出） | 加载当前切片（可控） |
| **审查聚焦** | 19 条原则串行扫描全文 | 每个切片独立审查 19 条原则 |
| **问题定位** | "第 X 行有个问题" | "{某模块/功能}有个问题" |
| **闭环验证** | 抽象的 7×7 矩阵 | 每个切片的 N×M 闭环矩阵 |
| **报告组织** | 按原则组织 16 个文件 | 按切片组织 + 聚合报告 |

---

## 2. 三层切片架构

```
┌─────────────────────────────────────────────────────────┐
│  Context Slice（上下文切片）                              │
│  - 作用：帮助 Agent 选择证据                              │
│  - 产物：prd/index.json + feature-*.md                  │
│  - 是否独立执行：否                                       │
├─────────────────────────────────────────────────────────┤
│  Delivery Support（交付支持）                             │
│  - 作用：冻结需求目标和验收边界                           │
│  - 产物：requirement-contract.json + slice-manifest.json │
│  - 是否独立执行：不一定                                   │
├─────────────────────────────────────────────────────────┤
│  Program Slice（执行切片）                                │
│  - 作用：围绕当前切片执行审查                             │
│  - 产物：slice-{id}/report.jsonl                        │
│  - 是否独立执行：是                                       │
└─────────────────────────────────────────────────────────┘
```

### 2.1 Context Slice（上下文切片）

- 解析 PRD 文档结构，生成切片索引
- 产物：`prd/index.json`（机器可读）+ `prd/feature-XX.md`（人类可读）
- 不独立执行审查，仅为后续审查提供上下文

### 2.2 Delivery Support（交付支持）

- 冻结每个切片的需求目标和验收边界
- 产物：`requirement-contract.json`（需求契约）+ `slice-manifest.json`（切片清单）
- 可选步骤，视审查深度需要

### 2.3 Program Slice（执行切片）

- 围绕当前切片独立执行 Layer 1 + Layer 2 审查
- 产物：`slice-{id}/report.json`（切片级审查报告）
- 可并行执行，支持 Sub-agent 模式

---

## 3. 切片生成算法（通用版）

### 3.1 算法流程

```
Step 1: 解析文档结构（H1/H2/H3）
Step 2: 识别业务模块边界（基于 H1）
Step 3: 动态识别模块关键词（从标题聚类提取，不硬编码）
Step 4: 合并模块为切片（智能合并算法）
Step 5: 处理超大模块（> max_slice_lines 时按 H2 拆分）
Step 6: 生成切片文件（feature-XX.md）
Step 7: 生成切片索引（index.json）
```

### 3.2 模块分类（动态关键词发现）

模块分类不依赖硬编码关键词，而是从文档 H1 标题聚类动态提取：

| 分类 | 推断模式（默认回退） | 说明 |
|------|---------------------|------|
| `overview` | 概述/介绍/背景/overview/intro | 独立切片 |
| `functional` | 功能/需求/feature/requirement | 合并相似模块 |
| `integration` | 集成/接口/integration/interface/api | 独立切片 |
| `non_functional` | 非功能/性能/安全/non-functional/nfr | 独立切片 |
| `appendix` | 附录/附件/appendix/attachment | 独立切片 |

### 3.3 智能合并算法

```python
for module in modules:
    module_type = classify_module(module['title'], keywords)

    if module_type in ['overview', 'appendix', 'non_functional']:
        # 独立切片
        emit_slice(module)
    elif module['line_count'] >= max_lines * 0.8:
        # 超大模块独立切片
        emit_slice(module)
    else:
        # 合并相似模块到当前切片
        if current_slice.line_count + module.line_count < max_lines:
            current_slice.merge(module)
        else:
            emit_slice(current_slice)
            current_slice = new_slice(module)
```

### 3.4 超大模块处理

当单模块行数 > `max_slice_lines × 1.5` 时，按 H2 边界拆分为多个子切片：

```
feature-XX  → feature-XX-1 (Part 1)
              feature-XX-2 (Part 2)
              feature-XX-3 (Part 3)
```

每 3 个 H2 为一组，每组生成一个子切片。

### 3.5 切片文件结构

```
{output_dir}/
├── prd/
│   ├── index.json                # 切片索引（机器可读）
│   ├── feature-01.md             # 切片 1
│   ├── feature-02.md             # 切片 2
│   └── ...
│   └── feature-N.md              # 切片 N
```

### 3.6 切片索引 Schema（index.json）

```json
{
  "taskId": "REQ-{project-id}",
  "title": "{project_name} PRD",
  "mode": "expanded",
  "totalLines": null,
  "sliceCount": null,
  "createdAt": null,
  "sliceAlgorithm": "v4.0",
  "features": [
    {
      "id": "feature-XX",
      "title": "{模块名称}",
      "path": "prd/feature-XX.md",
      "startLine": null,
      "endLine": null,
      "lineCount": null,
      "type": "{functional|integration|overview|non_functional|appendix}",
      "summary": "{功能摘要}",
      "acceptance": ["{验收项}"],
      "modules": ["{模块名}"],
      "roles": ["{角色名}"],
      "dependsOn": ["feature-YY"],
      "riskSignals": ["{风险信号}"]
    }
  ]
}
```

---

## 4. 粒度判定规则

| 条件 | 处理 |
|------|------|
| 模块 > `max_slice_lines × 0.8` 行 | 独立切片，可能拆分子切片 |
| 模块 `1000 - max_lines` 行 | 独立切片 |
| 模块 `< 1000` 行 | 合并到相似类型切片 |
| 总切片数 > `target_count × 1.5` | 合并相似切片 |
| 总切片数 < 5 | 拆分过大切片 |
| 无 H1 章节 | 按 H2 章节构建切片 |

### 4.1 默认参数

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `min_slice_lines` | 2000 | 切片最小行数 |
| `max_slice_lines` | 12000 | 切片最大行数 |
| `target_slice_count` | 10 | 目标切片数量（5-15） |

### 4.2 切片触发阈值

| 文档行数 | 行为 |
|---------|------|
| < 5000 行 | 不生成切片，使用标准流程 |
| ≥ 5000 行 | 生成功能切片 |
| > 20000 行 | 生成功能切片 + 启用智能采样 |

---

## 5. 边界情况处理表

| 场景 | 处理策略 |
|------|---------|
| 文档 < 5000 行 | 不生成切片，使用标准流程 |
| 文档只有一个 H1 章节 | 按 H2 章节构建切片 |
| 单个模块 > 20000 行 | 按 H2 边界拆分为多个子切片 |
| 文档为 H2/H3 扁平结构（无 H1） | 按连续 H2 分组构建切片 |
| 文档无标题标记 | 按行数均匀分割（如每 5000 行一个切片） |
| 切片算法失败（解析错误） | 降级到 v3.1 标准流程，记录错误 |
| 文档含大量代码块 | 代码块行数计入切片规模，但不影响边界识别 |
| 切片数量超过 `target_count × 1.5` | 合并相邻的相似类型切片 |
| 合并后切片仍然超过 `max_lines × 1.5` | 按 H2 边界进一步拆分 |

---

## 6. 智能采样策略

### 6.1 触发条件

文档 > 20000 行时启用智能采样（文档 ≤ 20000 行时全切片审查）。

### 6.2 采样算法

```
Step 1: 域多样性保证 - 每种 type 至少选 1 个切片
Step 2: 高风险切片全覆盖（100%）
Step 3: 中风险切片 50% 采样
Step 4: 低风险切片 20% 采样（至少 1 个）
```

### 6.3 采样参数

| 风险等级 | 采样策略 | 说明 |
|---------|---------|------|
| 高风险（risk_score ≥ 50） | 100% 全覆盖 | 优先审查 |
| 中风险（risk_score 20-49） | 50% 采样 | 随机选取一半 |
| 低风险（risk_score < 20） | 20% 采样（至少 1 个） | 抽检 |

### 6.4 覆盖率目标

- 总体覆盖率 ≥ 60%
- 高风险切片 100% 覆盖
- 每种模块类型至少 1 个切片被审查

### 6.5 风险评分规则

| 规则 | 风险分 | 触发条件 |
|------|--------|---------|
| 切片规模过大 | +30 | lineCount > 10000 |
| 切片规模中等 | +15 | lineCount > 5000 |
| 模块数量多 | +20 | moduleCount > 20 |
| 模块数量中等 | +10 | moduleCount > 10 |
| 悬空引用 | +25 | 切片内存在 dangling refs |
| 空白章节 | +15 | 切片内存在 empty chapters |

### 6.6 风险等级划分

| 风险分范围 | 风险等级 |
|-----------|---------|
| ≥ 50 | high |
| 20-49 | medium |
| < 20 | low |

---

## 7. 切片级审查执行

### 7.1 审查原则分配

| 原则类别 | 执行条件 |
|---------|---------|
| D01/D02（文档级） | 仅 `type=overview` 切片执行 |
| D03-D06（文档质量） | 所有切片执行 |
| B01-B07（业务域） | 仅 `type=functional` 切片执行 |
| L01-L06（逻辑闭环） | 所有切片执行 |
| Layer 2 | 按模板类型决定（enterprise: E01-E17） |

### 7.2 评分公式

**Layer 2 激活时**（seven_layer / enterprise 模板）：
```
综合评分 = Layer 1 × 30% + Layer 2 × 70%
```

**仅 Layer 1**（light / unknown 模板）：
```
综合评分 = Layer 1 × 100%
```

### 7.3 全局评分聚合

切片模式下，全局评分为各切片评分按 `lineCount` 加权平均。

---

## 8. 跨切片验证

### 8.1 引用验证（图算法）

- **悬空引用检测**：引用的目标 ID 在文档中不存在
- **循环引用检测**：A 引用 B，B 又引用 A 的闭环（DFS）
- **孤立 ID 检测**：已定义但从未被引用的 ID
- **跨切片引用矩阵**：哪些切片引用了哪些切片的 ID

### 8.2 跨切片闭环矩阵（N×M）

- **行**：功能切片（feature-01 至 feature-N）
- **列**：业务域（目标/痛点/场景/流程/功能/角色/规则）
- **单元格**：闭环完整度（百分比）
- **聚合方法**：按切片 lineCount 加权平均

---

## 9. 配置选项

```bash
python3 scripts/slice-builder.py <prd_path> <output_dir> [options]

Options:
  --min-lines N      切片最小行数（默认 2000）
  --max-lines N      切片最大行数（默认 12000）
  --target-count N   目标切片数量（默认 10）
```

也可通过用户指令控制：
- `审查 PRD [路径]` — 自动切片（≥ 5000 行时）
- `审查 PRD [路径]，强制使用功能切片` — 强制切片
- `审查 PRD [路径]，不使用功能切片` — 禁用切片
- `审查 PRD [路径]，使用 N 个切片` — 指定切片数
