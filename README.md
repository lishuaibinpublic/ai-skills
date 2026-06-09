# AI Skills — Qoder Desktop 开发技能集

一套面向 AI Agent 的结构化开发技能，设计运行于 **Qoder Desktop**（也可适配其他 Agent 平台）。

## 技能清单

| 技能 | 版本 | 说明 |
|------|------|------|
| [prd-slice-review](skills/prd-slice-review/) | v4.0 | PRD 切片审查 — 任意模板格式，功能切片，跨切片验证 |
| [prd-review](skills/prd-review/) | v2.2 | PRD 文档 8 维度 70+ 项结构化审查（前代） |
| [design-review](skills/design-review/) | v2.2 | 概要设计/架构设计/技术方案审查 |
| [ddd-domain-design](skills/ddd-domain-design/) | — | DDD 领域驱动设计闭环工作流 |

## 安装

```bash
# 方法一：复制到用户级技能目录
cp -r skills/prd-slice-review ~/.qoder/skills/prd-slice-review
cp -r skills/prd-review ~/.qoder/skills/prd-review
cp -r skills/design-review ~/.qoder/skills/design-review
cp -r skills/ddd-domain-design ~/.qoder/skills/ddd-domain-design

# 方法二：使用 npx skills
npx skills add ./skills/prd-slice-review
npx skills add ./skills/prd-review
npx skills add ./skills/design-review
npx skills add ./skills/ddd-domain-design
```

详情见 [使用指南](docs/Qoder%20+%20AI%20Skills%20%E4%BD%BF%E7%94%A8%E6%8C%87%E5%8D%97.md)。

## 文档链工作流

```
PRD (输入) → [prd-review] → 通过 → [design-review] → 通过 → [ddd-domain-design]
              ↑                      ↑
           不通则回退            不通则回退
```

## 许可

MIT License
