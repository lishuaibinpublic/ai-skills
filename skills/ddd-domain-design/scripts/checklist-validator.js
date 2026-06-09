#!/usr/bin/env node

/**
 * DDD Checklist Validator
 *
 * Checks a deliverable document against a phase checklist and produces
 * a validation report. Used by Validator Agent in the closed-loop workflow.
 *
 * Usage: node checklist-validator.js <checklist-file> <deliverable-file> <output-report>
 *
 * This is an automated first-pass validator. The Validator Agent should
 * then review the results and add human judgment before making the final
 * PASS/FAIL decision.
 */

const fs = require('fs');
const path = require('path');

const args = process.argv.slice(2);
if (args.length < 3) {
  console.error('Usage: node checklist-validator.js <checklist-file> <deliverable-file> <output-report>');
  console.error('Example: node checklist-validator.js checklists/phase1.md 01-business-modeling.md report-phase1.md');
  process.exit(1);
}

const checklistPath = path.resolve(args[0]);
const deliverablePath = path.resolve(args[1]);
const reportPath = path.resolve(args[2]);

if (!fs.existsSync(checklistPath)) {
  console.error(`Error: Checklist not found at ${checklistPath}`);
  process.exit(1);
}
if (!fs.existsSync(deliverablePath)) {
  console.error(`Error: Deliverable not found at ${deliverablePath}`);
  process.exit(1);
}

const checklist = fs.readFileSync(checklistPath, 'utf-8');
const deliverable = fs.readFileSync(deliverablePath, 'utf-8');

// === Parse Checklist ===

function parseChecklist(markdown) {
  const items = [];
  const regex = /\|\s*(C\d+-\d+)\s*\|\s*([^\|]+)\s*\|\s*(BLOCKER|MINOR)\s*\|\s*([^\|]+)\s*\|/g;
  let match;
  while ((match = regex.exec(markdown)) !== null) {
    items.push({
      id: match[1].trim(),
      description: match[2].trim(),
      severity: match[3].trim(),
      criteria: match[4].trim(),
    });
  }
  return items;
}

const checkItems = parseChecklist(checklist);
if (checkItems.length === 0) {
  console.error('Error: No checklist items found. Verify checklist format.');
  process.exit(1);
}

console.log(`📋 Loaded ${checkItems.length} checklist items`);

// === Automated Checks ===

function checkContentExists(deliverable, item) {
  const desc = item.description.toLowerCase();
  const criteria = item.criteria.toLowerCase();

  // Look for key terms from the description and criteria
  const terms = new Set();

  // Extract meaningful terms from description (Chinese and English nouns)
  const cnTerms = [...desc.matchAll(/[\u4e00-\u9fff]{2,}/g)].map(m => m[0]);
  const enTerms = [...desc.matchAll(/[a-zA-Z]{3,}/g)].map(m => m[0].toLowerCase());

  [...cnTerms, ...enTerms].forEach(t => terms.add(t));

  // Also check criteria for key terms
  const cnCriteria = [...criteria.matchAll(/[\u4e00-\u9fff]{2,}/g)].map(m => m[0]);

  let matchCount = 0;
  for (const term of terms) {
    if (deliverable.includes(term)) {
      matchCount++;
    }
  }

  // Also check for specific patterns
  const patterns = {
    '存在': true,
    '清单': true,
    '图': true,
    '表': true,
    '语句': true,
    '设计': true,
  };

  const hasExistTerms = Object.keys(patterns).some(k => desc.includes(k));
  const hasSpecificPattern = matchCount >= Math.max(1, Math.ceil(terms.size * 0.3));

  return hasExistTerms && (hasSpecificPattern || matchCount > 0);
}

function checkNoPlaceholders(deliverable, item) {
  const placeholderPattern = /【.+?】/g;
  const match = deliverable.match(placeholderPattern);
  if (!match) return true;

  // Check if the placeholders are in meaningful context (not just "待补充")
  const realPlaceholders = match.filter(p =>
    p.includes('待补充') || p.includes('待分析') || p.includes('待确认') || p.includes('待划分') || p.includes('待验证')
  );

  return realPlaceholders.length === 0;
}

function checkNoDomainEvents(deliverable, item) {
  const antiPatterns = [
    '事件总线', 'EventBus', 'event bus',
    '事件订阅', 'EventSubscribe', 'event subscription',
    'EventStore', '事件存储',
    'DomainEvent',
  ];

  return !antiPatterns.some(p => deliverable.includes(p));
}

function checkNoDomainFactory(deliverable, item) {
  const antiPatterns = [
    '领域工厂', 'DomainFactory', 'domain factory',
    '工厂模式', 'Factory Pattern',
  ];
  // Only check for the specific anti-pattern terms, not "工厂" in other contexts
  return !antiPatterns.some(p => deliverable.includes(p));
}

function runCheck(deliverable, item) {
  const desc = item.description.toLowerCase() + item.criteria.toLowerCase();

  if (desc.includes('存在') && (desc.includes('清单') || desc.includes('图') || desc.includes('表') || desc.includes('语句'))) {
    return checkContentExists(deliverable, item) ? 'PASS' : 'FAIL';
  }

  if (desc.includes('占位符')) {
    return checkNoPlaceholders(deliverable, item) ? 'PASS' : 'FAIL';
  }

  if (desc.includes('领域事件') || desc.includes('事件总线') || desc.includes('event')) {
    if (desc.includes('不包含') || desc.includes('无')) {
      return checkNoDomainEvents(deliverable, item) ? 'PASS' : 'FAIL';
    }
  }

  if (desc.includes('领域工厂') || desc.includes('factory')) {
    if (desc.includes('不包含') || desc.includes('无')) {
      return checkNoDomainFactory(deliverable, item) ? 'PASS' : 'FAIL';
    }
  }

  // Default: mark as MANUAL for Validator Agent to check
  return 'MANUAL';
}

// === Run Checks ===

const results = [];
for (const item of checkItems) {
  const status = runCheck(deliverable, item);
  results.push({ ...item, status });
}

// === Generate Report ===

const blockerCount = results.filter(r => r.status === 'FAIL' && r.severity === 'BLOCKER').length;
const minorCount = results.filter(r => r.status === 'FAIL' && r.severity === 'MINOR').length;
const manualCount = results.filter(r => r.status === 'MANUAL').length;
const passCount = results.filter(r => r.status === 'PASS').length;

const verdict = blockerCount > 0 ? 'FAIL' : (minorCount === 0 && manualCount === 0 ? 'PASS' : 'NEEDS_REVIEW');

const today = new Date().toISOString().split('T')[0];

const report = `# DDD Checklist Validation Report (Automated First Pass)

**Checklist**: ${path.basename(checklistPath)}
**Deliverable**: ${path.basename(deliverablePath)}
**Date**: ${today}
**Verdict**: ${verdict}

> ⚠️ This is an automated first pass. The Validator Agent MUST review all MANUAL items
> and confirm the automated PASS/FAIL judgments before making the final decision.

## Summary

| Result | Count |
|--------|-------|
| PASS | ${passCount} |
| FAIL | ${blockerCount + minorCount} (BLOCKER: ${blockerCount}, MINOR: ${minorCount}) |
| MANUAL (需人工检查) | ${manualCount} |

## Results

| 编号 | 检查项 | 严重程度 | 自动化检查 | 通过标准 |
|------|--------|---------|-----------|---------|
${results.map(r => `| ${r.id} | ${r.description} | ${r.severity} | ${r.status} | ${r.criteria} |`).join('\n')}

## Issues Found

${results.filter(r => r.status === 'FAIL').length > 0
  ? results.filter(r => r.status === 'FAIL').map(r => `### ❌ ${r.id} — ${r.severity}
${r.description}

**通过标准**：${r.criteria}
**检查结果**：未在交付物中找到相关内容。

---`).join('\n')
  : 'No automated failures detected. Validator Agent must still review MANUAL items.\n'}

## Items Requiring Manual Review

${manualCount > 0
  ? results.filter(r => r.status === 'MANUAL').map(r => `### 🔍 ${r.id}
${r.description}

**通过标准**：${r.criteria}

自动检查无法覆盖此类项目，需要 Validator Agent 人工审查。

---`).join('\n')
  : 'No manual review items needed.\n'}
`;

fs.writeFileSync(reportPath, report, 'utf-8');
console.log(`\n📝 Validation report written to: ${reportPath}`);
console.log(`   PASS: ${passCount} | FAIL (BLOCKER): ${blockerCount} | FAIL (MINOR): ${minorCount} | MANUAL: ${manualCount}`);
console.log(`   Automated verdict: ${verdict}`);

if (verdict === 'FAIL') {
  console.log('\n❌ Automated check found BLOCKER issues. Validator Agent should review and confirm.');
  process.exit(0);
} else if (verdict === 'NEEDS_REVIEW') {
  console.log('\n⚠️ Some items need manual review. Validator Agent must complete the review before PASS.');
  process.exit(0);
}
