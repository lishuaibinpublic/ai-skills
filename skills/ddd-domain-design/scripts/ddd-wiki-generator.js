#!/usr/bin/env node

/**
 * DDD Wiki Document Generator
 *
 * Scaffolds a DDD domain design wiki document from PRD input using
 * four-color modeling (🔴events, 🔵entities, 🟡rules, 🟢roles).
 *
 * This script generates the initial skeleton for the closed-loop
 * Generator Agent to fill in. It extracts all available data from
 * the PRD and creates structured placeholders for each phase output.
 *
 * Usage: node ddd-wiki-generator.js <prd-file-path> <output-file-path>
 */

const fs = require('fs');
const path = require('path');

const args = process.argv.slice(2);
if (args.length < 2) {
  console.error('Usage: node ddd-wiki-generator.js <prd-file-path> <output-file-path>');
  process.exit(1);
}

const prdPath = path.resolve(args[0]);
const outputPath = path.resolve(args[1]);

if (!fs.existsSync(prdPath)) {
  console.error(`Error: PRD file not found at ${prdPath}`);
  process.exit(1);
}

const prdContent = fs.readFileSync(prdPath, 'utf-8');

// === Content Extraction ===

function extractUnique(content, regex, idGroup, ...nameGroups) {
  const results = [];
  const seen = new Set();
  let match;
  while ((match = regex.exec(content)) !== null) {
    const id = match[idGroup].trim();
    if (!seen.has(id)) {
      seen.add(id);
      const item = { id };
      nameGroups.forEach((groupIdx, i) => {
        if (match[groupIdx]) item[`name${i}`] = match[groupIdx].trim();
      });
      results.push(item);
    }
  }
  return results;
}

function extractEntities(content) {
  const entities = [];
  const seen = new Set();

  const regex = /\|\s*(E-\d+)\s*\|\s*([^\|]+)\s*\|\s*([^\|]+)\s*\|/g;
  let match;
  while ((match = regex.exec(content)) !== null) {
    const id = match[1].trim();
    if (!seen.has(id)) {
      seen.add(id);
      entities.push({ id, name: match[2].trim(), attributes: match[3].trim() });
    }
  }

  const placeholder = /【实体[:：](E-\w+)[】\]]/g;
  while ((match = placeholder.exec(content)) !== null) {
    const id = match[1].trim();
    if (!seen.has(id)) {
      seen.add(id);
      entities.push({ id, name: '【待补充】', attributes: '【待补充】' });
    }
  }

  return entities;
}

function extractModules(content) {
  return [...new Set(content.match(/M\d+/g) || [])].map(m => ({ id: m, name: `【${m} 模块】` }));
}

function extractRoles(content) {
  return extractUnique(content, /\|\s*(C-\d+)\s*\|\s*([^\|]+)\s*\|/g, 1, 2);
}

function extractScenarios(content) {
  return extractUnique(content, /\|\s*(B-\d+)\s*\|\s*([^\|]+)\s*\|/g, 1, 2);
}

function extractRules(content) {
  return extractUnique(content, /\|\s*(R-\d+)\s*\|\s*([^\|]+)\s*\|/g, 1, 2);
}

function extractEvents(content) {
  const events = [];
  const seen = new Set();

  const beRegex = /\|\s*(BE-\d+)\s*\|\s*([^\|]+)\s*\|/g;
  let match;
  while ((match = beRegex.exec(content)) !== null) {
    const id = match[1].trim();
    if (!seen.has(id)) {
      seen.add(id);
      events.push({ id, name: match[2].trim() });
    }
  }

  const stateRegex = /从\s*(\S+)\s*变(?:为|成)\s*(\S+)/g;
  while ((match = stateRegex.exec(content)) !== null) {
    const key = `${match[1]}→${match[2]}`;
    if (!seen.has(key)) {
      seen.add(key);
      events.push({ id: `BE-${String(events.length + 1).padStart(3, '0')}`, name: `${match[1]}→${match[2]}` });
    }
  }

  return events;
}

const entities = extractEntities(prdContent);
const modules = extractModules(prdContent);
const roles = extractRoles(prdContent);
const scenarios = extractScenarios(prdContent);
const rules = extractRules(prdContent);
const events = extractEvents(prdContent);

console.log('🔍 Extracted from PRD:');
console.log(`  🔵 ${entities.length} entities`);
console.log(`  📦 ${modules.length} modules`);
console.log(`  🟢 ${roles.length} roles`);
console.log(`  📋 ${scenarios.length} scenarios`);
console.log(`  🟡 ${rules.length} business rules`);
console.log(`  🔴 ${events.length} business events`);

// === Helpers ===

function genTable(data, columns, fallback) {
  if (!data || data.length === 0) return fallback;
  return data.map(item => {
    return '| ' + columns.map(c => item[c.id] || c.fallback || '—').join(' | ') + ' |';
  }).join('\n');
}

const genEntityRows = (data) => genTable(data,
  [
    { id: 'id', fallback: 'E-001' },
    { id: 'name', fallback: '【实体名称】' },
    { id: 'attributes', fallback: '【核心属性】' },
    { fallback: '【待分析】' },
    { fallback: '【待分析】' },
    { fallback: '【待划分】' },
  ],
  '| E-001 | 【实体名称】 | 【核心属性】 | 【待分析】 | 【待分析】 | 【待划分】 |'
);

const genEventRows = (data) => genTable(data,
  [
    { id: 'id', fallback: 'BE-001' },
    { id: 'name', fallback: '【业务事件】' },
    { fallback: '【触发时机】' },
    { fallback: '【影响结果】' },
    { fallback: '【应用服务方法】' },
    { fallback: '【HTTP 接口】' },
  ],
  '| BE-001 | 【业务事件名称】 | 【触发时机】 | 【影响结果】 | 【服务方法】 | 【HTTP接口】 |'
);

const genRoleRows = (data) => genTable(data,
  [
    { id: 'id', fallback: 'C-001' },
    { id: 'name', fallback: '【角色名称】' },
    { fallback: '待绑定事件' },
    { fallback: '待补充行为' },
    { fallback: '待补充接口' },
  ],
  '| C-001 | 【角色名称】 | 【绑定事件】 | 【具体行为】 | 【HTTP接口】 |'
);

const genRuleRows = (data) => genTable(data,
  [
    { id: 'id', fallback: 'R-001' },
    { id: 'name', fallback: '【规则名称】' },
    { fallback: '🟡局部规则' },
    { fallback: '【触发条件】' },
    { fallback: '【实现方式】' },
    { fallback: '待归属' },
  ],
  '| R-001 | 【规则名称】 | 🟡局部规则 | 【触发条件】 | 【实现方式】 | 待归属 |'
);

const genScenarioRows = (data) => genTable(data,
  [
    { id: 'id', fallback: 'B-001' },
    { fallback: '【场景名称】' },
    { id: 'name', fallback: '【待验证】' },
  ],
  '| B-001 | 【场景名称】 | 【待验证】 |'
);

function genERDiagram(data) {
  if (data.length === 0) return '    【实体】 {\n        bigint id PK "唯一标识"\n    }';
  return data.map(e =>
    `    ${e.name.replace(/[\s【】]/g, '')} {\n        bigint id PK "唯一标识"\n    }`
  ).join('\n');
}

// === Phase 0 Skeleton ===

function genPhase0() {
  return `# Phase 0: PRD 验证报告

## 1. 流程覆盖验证

| 检查项 | 检查结果 | 问题说明 |
|--------|---------|---------|
| 主干流程是否覆盖所有功能 | ❌ 待分析 | 【对照 PRD 第五章逐一检查】 |
| 主干流程是否覆盖所有场景 | ❌ 待分析 | 【对照 PRD 第二章逐一检查】 |
| 业务闭环是否完整 | ❌ 待分析 | 【检查流程起止节点】 |
| 异常流程是否有出口 | ❌ 待分析 | 【检查异常处理路径】 |

## 2. 场景完整性

| 业务场景 | 状态 | 备注 |
|---------|------|------|
${genScenarioRows(scenarios)}

## 3. 风险与改进点

| 编号 | 风险/问题描述 | 影响范围 | 建议 |
|------|-------------|---------|------|
| RISK-001 | 【描述】 | 【影响】 | 【建议】 |
`;
}

// === Phase 1 Skeleton ===

function genPhase1() {
  return `# Phase 1: 业务建模（战略设计）

## 1. 统一语言词汇表

| 中文术语 | 英文术语 | 定义 | 所属上下文 |
|---------|---------|------|-----------|
| 【术语】 | 【English】 | 【定义】 | 【上下文】 |

## 2. 🔵 业务主体清单

从 PRD 数据治理章节提取：

| 实体ID | 实体名称（中） | 核心属性 | 生命周期 | 所属上下文 |
|--------|---------------|---------|---------|-----------|
${genEntityRows(entities)}

## 3. 实体关系图

\`\`\`mermaid
erDiagram
${genERDiagram(entities)}
\`\`\`

## 4. 实体依赖关系

| 依赖方向 | 依赖类型 | 依赖强度 | 说明 |
|---------|---------|---------|------|
| 【实体A】→【实体B】 | 关联依赖 | 强/弱 | 【说明依赖关系】 |

## 5. 限界上下文划分

### 5.1 划分依据

| 限界上下文 | 包含🔵实体 | 划分依据 | 上下文类型 |
|-----------|-----------|---------|-----------|
| 【上下文名称】 | 【实体列表】 | 【说明】 | 核心域/支撑域/通用域 |

### 5.2 上下文映射图

\`\`\`mermaid
graph LR
    subgraph 【上下文A】
        A1[实体A1]
    end
    A1 -->|ACL| B1
\`\`\`

### 5.3 上下文协作关系

| 上游 | 下游 | 协作模式 | ACL 组件 |
|------|------|---------|---------|
| 【上游】 | 【下游】 | ACL/OHS/PL | 【组件及转换逻辑】 |

## 6. 风险与改进点

| 编号 | 风险/问题 | 影响 | 建议 |
|------|---------|------|------|
| RISK-001 | 【描述】 | 【影响】 | 【建议】 |
`;
}

// === Phase 2 Skeleton ===

function genPhase2() {
  return `# Phase 2: 技术建模（战术设计 · 四色建模）

## 1. 🔴 关键业务事件清单

| 事件ID | 事件名称 | 触发时机 | 影响结果 | 服务方法 | HTTP 接口 |
|--------|---------|---------|---------|---------|----------|
${genEventRows(events)}

## 2. 🔵 实体对象清单

| 实体ID | 实体名称 | 唯一标识 | 归属上下文 | 聚合归属 | 聚合角色 |
|--------|---------|---------|-----------|---------|---------|
${entities.length > 0
  ? entities.map(e => `| ${e.id} | ${e.name} | 【待分析】 | 【待划分】 | 【待分析】 | 【待分析】 |`).join('\n')
  : '| E-001 | 【实体名称】 | 【业务主键】 | 【待划分】 | 【待分析】 | 【待分析】 |'}

## 3. 🟡 业务规则清单

| 规则ID | 规则名称 | 类型 | 触发条件 | 处理方式 | 归属 |
|--------|---------|------|---------|---------|------|
${genRuleRows(rules)}

## 4. 🟢 角色行为清单

| 角色 | 行为 | 对应🔴事件 | 对应接口 |
|------|------|-----------|---------|
${genRoleRows(roles)}

## 5. 事件流程图

\`\`\`
时间轴 →
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  🔴【事件1】    🔴【事件2】    🔴【事件3】
       │              │              │
      🔵【实体1】    🔵【实体2】    🔵【实体3】
      🟢【角色1】    🟢【角色2】
      🟡【规则1】    🟡【规则2】
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
\`\`\`

## 6. 聚合设计

| 聚合名称 | 聚合根 | 聚合内🔵实体 | 聚合内值对象 | 🟡 不变量约束 |
|---------|-------|-------------|-------------|-------------|
| 【聚合名称】 | 【聚合根】 | 【实体列表】 | 【值对象列表】 | 【约束规则】 |

## 7. 实体详细定义

### 🔵【实体名称】

| 字段名 | 类型 | 长度 | 必填 | 默认值 | 约束 | 说明 |
|--------|------|------|------|--------|------|------|
| id | bigint | — | 是 | 自增 | PK | 主键 |

### 值对象

| 值对象 | 属性 | 说明 | 是否可变 |
|--------|------|------|---------|
| Money | amount, currency | 金额 | 不可变 |

## 8. 领域服务（🟡 全局规则）

| 服务 | 对应🟡规则 | 输入 | 输出 | 涉及聚合 |
|------|-----------|------|------|---------|
| 【服务名称】 | R-XXX | 【参数】 | 【返回值】 | 【聚合列表】 |

## 9. 应用服务（🔴 业务事件）

| 服务方法 | 对应🔴事件 | 🟢角色 | 输入 DTO | 输出 DTO | 领域服务 | 事务范围 |
|---------|-----------|-------|---------|---------|---------|---------|
| 【方法名】 | BE-001 | 【角色】 | 【请求DTO】 | 【响应DTO】 | 【服务】 | 【聚合】 |

## 10. 接口清单

| 编号 | Method | 路径 | 功能 | 对应🔴事件 | 权限 |
|------|--------|------|------|-----------|------|
| API-001 | POST | /api/v1/【资源】 | 【功能名】 | BE-001 | 【角色】 |

## 11. 数据库设计

### 11.1 表概览

| 表名 | 所属上下文 | 🔵映射实体 | 聚合策略 | 说明 |
|------|-----------|-----------|---------|------|
| ${'【table_name】'} | 【上下文】 | 【实体】 | 主子表/单表 | 【说明】 |

### 11.2 DDL 语句

\`\`\`sql
CREATE TABLE \`orders\` (
    \`id\` bigint NOT NULL AUTO_INCREMENT COMMENT '主键ID',
    \`created_at\` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    \`updated_at\` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    \`deleted_at\` datetime DEFAULT NULL COMMENT '软删除',
    PRIMARY KEY (\`id\`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='【表说明】';
\`\`\`

### 11.3 索引设计

| 表名 | 索引名 | 字段 | 类型 | 说明 |
|------|--------|——|——|------|
| orders | uk_orders_order_no | order_no | UNIQUE | 订单号唯一 |

## 12. ACL 防腐层设计

| 上游 | 下游 | ACL 组件 | 转换逻辑 |
|------|------|---------|---------|
| 【上游上下文】 | 【下游上下文】 | 【Adapter名称】 | 【转换逻辑】 |
`;
}

// === Phase 3 Skeleton ===

function genPhase3() {
  const today = new Date().toISOString().split('T')[0];

  return `# 【项目名称】DDD 领域设计文档

> 本文档基于 PRD 文档进行领域驱动设计。
> 本文档 **不包含** 领域事件（Domain Events 机制）和领域工厂（Domain Factories）。

## 文档元数据

| 项目 | 内容 |
|------|------|
| 关联 PRD | 【PRD文档名称】 |
| 术语版本 | V1.0 |
| 创建日期 | ${today} |
| 版本 | V1.0 |
| 作者 | Generator Agent |
| 验证人 | Validator Agent |

---

$(insert_phases_here)

---

## 第三部分：设计验证

### 高内聚 / 低耦合 / 变更影响

| 检查项 | 结果 | 说明 |
|--------|------|------|
| 模块能否独立完成业务目标？ | ❌ 待验证 | 【说明】 |
| 模块间是否只通过接口/ID通信？ | ❌ 待验证 | 【说明】 |
| 新增事件是否需改 >2 个模块？ | ❌ 待验证 | 【说明】 |

---

## 附录

### A. 状态数据字典

| 实体 | 字段 | 编码 | 状态 | 可流转至 |
|------|------|------|------|---------|
| 【实体】 | status | 【CODE】 | 【状态】 | 【状态列表】 |
`;
}

// CLI entry point: generate all phase outputs into a directory

const outputDir = path.dirname(outputPath);
if (!fs.existsSync(outputDir)) {
  fs.mkdirSync(outputDir, { recursive: true });
}

if (outputPath.endsWith('.md')) {
  // If output is a single file → generate combined Phase 3 (full document)
  const phase0 = genPhase0();
  const phase1 = genPhase1();
  const phase2 = genPhase2();
  const fullDoc = `# 【项目名称】DDD 领域设计文档

> 基于 PRD 文档进行领域驱动设计。
> 本文档 **不包含** 领域事件机制和领域工厂。

## 文档元数据

| 项目 | 内容 |
|------|------|
| 关联 PRD | 【PRD文件】 |
| 创建日期 | ${new Date().toISOString().split('T')[0]} |
| 版本 | V1.0 |

---

## 第一部分：业务建模

### PRD 验证

${phase0.replace(/# Phase 0[^\n]*/g, '')}

### 业务建模

${phase1.replace(/# Phase 1[^\n]*/g, '')}

---

## 第二部分：技术建模

${phase2.replace(/# Phase 2[^\n]*/g, '')}
`;
  fs.writeFileSync(outputPath, fullDoc, 'utf-8');
} else {
  // If output is a directory → generate phase-by-phase files
  const dir = outputPath;
  fs.writeFileSync(path.join(dir, 'prd-validation.md'), genPhase0());
  fs.writeFileSync(path.join(dir, '01-business-modeling.md'), genPhase1());
  fs.writeFileSync(path.join(dir, '02-technical-modeling.md'), genPhase2());
}

console.log(`\n✅ Wiki skeleton generated: ${outputPath}`);
console.log('Generator Agent: Fill in the skeleton with actual analysis.');
console.log('Validator Agent: Use checklist-validator.js to check the completed doc.');
