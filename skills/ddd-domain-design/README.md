# DDD 领域驱动设计 — 闭环 Skill

将 PRD 文档转化为 DDD 领域设计文档。**采用"输入→处理→输出→验证→反馈"闭环逻辑**，通过两个独立子 Agent（Generator + Validator）和阶段门控确保质量。

## 适用场景

- 从 PRD 输出限界上下文图、聚合设计、领域模型、服务分层和 MySQL DDL
- PRD 文档 > 50KB 或 > 2000 行时自动启用大文档处理协议

## 工作流

| 阶段 | 角色 | 交付物 | 门控 |
|------|------|--------|------|
| Phase 0 — PRD 验证 | Generator | PRD 质量报告 | PRD 质量清单 PASS |
| Phase 1 — 业务建模 | Generator | 业务建模文档 | 业务建模清单 PASS |
| Phase 2 — 技术建模 | Generator | 技术建模文档 | 技术建模清单 PASS |
| Phase 3 — 最终交付 | Generator | 完整 DDD 设计文档 | 最终清单 PASS |
| 全流程 | Validator | 验证报告 | 无门控，全程并行 |

## 触发

在 AGENTS.md 中添加：

```yaml
- name: ddd-domain-design
  description: DDD 领域驱动设计闭环
  path: ./skills/ddd-domain-design/SKILL.md
  applies_to: [agent: Qoder Desktop]
```

或复制到 `~/.qoder/skills/ddd-domain-design/`。
