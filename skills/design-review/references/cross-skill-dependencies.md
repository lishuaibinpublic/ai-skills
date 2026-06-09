# 跨 Skill 依赖与同步规范

本文件记录 `design-review` 与 `prd-review` 之间的依赖关系和同步要求。

## 依赖关系

```
prd-review (前置) → design-review (后续)
```

- **design-review 必须在 prd-review 通过后执行**：PRD 基线不可靠则设计审查结果不可信
- 审查报告中须引用关联 PRD 的审查结果（如有）

## 同步清单

两个 Skill 必须在以下维度保持一致：

| 维度 | 当前值 | 检查方式 |
|------|--------|---------|
| 版本号 | v2.2.0 | frontmatter `version` 字段 |
| 严重度体系 | 4 级（🔴P0/🟠P1/🟡P2/🔵P3） | SKILL.md + review-methodology.md |
| 报告模板 | 唯一权威源 `references/report-template.md` | 两个 Skill 的 report-template.md 格式一致 |
| ID 引用模式 | 设计文档引用 PRD 的 D/G/B/INT/EX/R/E-XXX | id-extractor.py 的 PRD_REF_PATTERNS |
| 填写规范编号 | PRD: F01-F17+6条新规则; Design: F01-F31 | review-checklist.md |

## 同步触发场景

当以下变更发生时，须检查另一个 Skill 是否需要同步更新：

1. **严重度定义变更**：任一 Skill 修改了 P0/P1/P2/P3 的触发条件
2. **报告模板结构调整**：新增/删除/重排报告章节
3. **ID 格式变更**：新增 ID 类型或修改正则
4. **评分权重调整**：修改维度权重或评分锚点
5. **新增黄金闭环链**：跨文档的闭环链可能影响两个 Skill

## 常见不一致陷阱

| 陷阱 | 后果 | 预防 |
|------|------|------|
| 版本号不同步 | 用户困惑哪个版本是最新的 | 每次优化时检查两个 Skill 的版本号 |
| 严重度体系不一致 | 同一个问题在两个报告中严重度不同 | 严重度定义只在 review-methodology.md 中定义一次 |
| 报告模板重复定义 | 修改时漏改另一处 | report-template.md 为唯一权威源，其他文件只引用 |
| ID 引用正则不匹配 | id-extractor.py 无法提取跨文档引用 | PRD_REF_PATTERNS 须覆盖 PRD 模板中所有 ID 类型 |

## 验证脚本

```bash
# 检查两个 Skill 版本号是否一致
grep -h "^version:" ~/.qoder/skills/prd-review/SKILL.md ~/.qoder/skills/design-review/SKILL.md

# 检查严重度定义是否一致
grep -A5 "严重程度：" ~/.qoder/skills/*/references/review-methodology.md

# 检查报告模板版本号
grep "v2\." ~/.qoder/skills/*/references/report-template.md
```
