#!/usr/bin/env python3
"""
概要设计 ID 提取器 — 7 种设计文档 ID + PRD 引用 ID 提取。
处理 100MB+ 文档：逐行流式读取。

用法: python3 id-extractor.py <design_doc> [--prd_refs <prd_id_json>] [--json]
"""

import re
import sys
import json
from collections import defaultdict

# 7 种设计文档 ID
DESIGN_ID_PATTERNS = [
    (re.compile(r'\bSD-\d{3}\b'), 'SD'),
    (re.compile(r'\bSVC-\d{3}\b'), 'SVC'),
    (re.compile(r'\bAPI-\d{3}\b'), 'API'),
    (re.compile(r'\bADR-\d{3}\b'), 'ADR'),
    (re.compile(r'\bNG-\d{3}\b'), 'NG'),
    (re.compile(r'\bCOMP-\d{3}\b'), 'COMP'),
    (re.compile(r'\bDB-\d{3}\b'), 'DB'),
]

# PRD 引用 ID（设计文档中引用的 PRD ID）
PRD_REF_PATTERNS = [
    (re.compile(r'\bD-\d{3}\b'), 'D'),
    (re.compile(r'\bG-\d{3}\b'), 'G'),
    (re.compile(r'\bB-\d{3}\b'), 'B'),
    (re.compile(r'\bC-\d{3}\b'), 'C'),
    (re.compile(r'\bM\d{2}\b'), 'M'),
    (re.compile(r'\bINT-\d{3}\b'), 'INT'),
    (re.compile(r'\bEX-\d{3}\b'), 'EX'),
    (re.compile(r'\bR-\d{3}\b'), 'R'),
    (re.compile(r'\bERR-[A-Z]+-\d{3}\b'), 'ERR'),
    (re.compile(r'\bE-\d{3}\b'), 'E'),
]

# 内部交叉引用规则（17 条）
REFERENCE_RULES = [
    {'source': '2.1', 'ref_field': '关联PRD目标', 'target_type': 'G', 'severity': 'P0'},
    {'source': '2.2', 'ref_field': '关联PRD功能', 'target_type': 'D', 'severity': 'P2'},
    {'source': '4.4.2', 'ref_field': '依赖服务', 'target_type': 'SVC', 'severity': 'P0'},
    {'source': '4.4.2', 'ref_field': '关联PRD功能', 'target_type': 'D', 'severity': 'P0'},
    {'source': '4.7.2', 'ref_field': '关联PRD集成点', 'target_type': 'INT', 'severity': 'P0'},
    {'source': '5.2.1.2', 'ref_field': '关联API ID', 'target_type': 'API', 'severity': 'P0'},
    {'source': '6.1', 'ref_field': '关联功能', 'target_type': 'D', 'severity': 'P0'},
    {'source': '6.1', 'ref_field': '关联服务', 'target_type': 'SVC', 'severity': 'P0'},
    {'source': '6.3', 'ref_field': '集成点ID', 'target_type': 'INT', 'severity': 'P0'},
    {'source': '6.3', 'ref_field': '我方服务', 'target_type': 'SVC', 'severity': 'P0'},
    {'source': '7.x', 'ref_field': '关联ADR', 'target_type': 'ADR', 'severity': 'P2'},
    {'source': '7.x', 'ref_field': '关联PRD异常', 'target_type': 'EX', 'severity': 'P2'},
    {'source': '8.1.1', 'ref_field': '关联PRD实体', 'target_type': 'E', 'severity': 'P2'},
    {'source': '9.2', 'ref_field': '关联ADR', 'target_type': 'ADR', 'severity': 'P2'},
    {'source': '13.1', 'ref_field': '关联PRD异常', 'target_type': 'EX', 'severity': 'P2'},
    {'source': '13.1', 'ref_field': '关联PRD规则', 'target_type': 'R', 'severity': 'P2'},
    {'source': '14.1', 'ref_field': '功能ID/服务ID', 'target_type': 'D/SVC', 'severity': 'P0'},
]


def extract_ids(filepath):
    ids = defaultdict(list)
    prd_refs = defaultdict(list)
    current_chapter = ""
    
    with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
        for line_num, line in enumerate(f, 1):
            chapter_match = re.match(r'^#+\s+(.+)', line)
            if chapter_match:
                current_chapter = chapter_match.group(1).strip()[:80]
            
            # 设计文档自有 ID
            for pattern, id_type in DESIGN_ID_PATTERNS:
                for match in pattern.finditer(line):
                    ids[id_type].append({
                        'id': match.group(0), 'line': line_num,
                        'chapter': current_chapter, 'context': line.strip()[:120]
                    })
            
            # PRD 引用 ID
            for pattern, _ in PRD_REF_PATTERNS:
                for match in pattern.finditer(line):
                    ref_id = match.group(0)
                    if not any(ref_id.startswith(p) for p in ['SD-', 'SVC-', 'API-', 'ADR-', 'NG-', 'COMP-', 'DB-']):
                        prd_refs[ref_id].append(line_num)
    
    return ids, prd_refs


def check_format(ids):
    violations = []
    expected = {
        'SD': r'^SD-\d{3}$', 'SVC': r'^SVC-\d{3}$', 'API': r'^API-\d{3}$',
        'ADR': r'^ADR-\d{3}$', 'NG': r'^NG-\d{3}$', 'COMP': r'^COMP-\d{3}$', 'DB': r'^DB-\d{3}$'
    }
    for id_type, entries in ids.items():
        pattern = expected.get(id_type, r'.*')
        for entry in entries:
            if not re.match(pattern, entry['id']):
                violations.append({
                    'id': entry['id'], 'type': id_type, 'line': entry['line'],
                    'issue': f'格式不符合 {pattern}'
                })
    return violations


def check_uniqueness(ids):
    duplicates = []
    for id_type, entries in ids.items():
        seen = defaultdict(list)
        for entry in entries:
            seen[entry['id']].append(entry['line'])
        for pid, lines in seen.items():
            if len(lines) > 1:
                duplicates.append({'id': pid, 'type': id_type, 'lines': lines})
    return duplicates


def check_adr_sections(ids):
    """检查 ADR 相关的特殊规则"""
    adr_issues = []
    adr_entries = ids.get('ADR', [])
    
    for entry in adr_entries:
        ctx = entry['context']
        # 检查 ADR 基本结构 — 需要更深入的内容检查，此为脚本层面的快速扫描
        if len(ctx) < 20:
            adr_issues.append({
                'adr_id': entry['id'], 'line': entry['line'],
                'issue': 'ADR 条目内容过于简短，可能缺少必备字段（背景/决策/后果/替代方案）'
            })
    
    return adr_issues


def main():
    if len(sys.argv) < 2:
        print("用法: python3 id-extractor.py <design_doc> [--prd_refs <prd_id_json>] [--json]", file=sys.stderr)
        sys.exit(1)
    
    filepath = sys.argv[1]
    prd_refs_file = None
    for i, arg in enumerate(sys.argv):
        if arg == '--prd_refs' and i + 1 < len(sys.argv):
            prd_refs_file = sys.argv[i + 1]
    
    output_json = '--json' in sys.argv or '-j' in sys.argv
    
    ids, prd_refs = extract_ids(filepath)
    format_violations = check_format(ids)
    duplicates = check_uniqueness(ids)
    adr_issues = check_adr_sections(ids)
    
    total = sum(len(v) for v in ids.values())
    by_type = {k: len(v) for k, v in ids.items()}
    
    # 跨文档引用验证（如果有 PRD ID 清单）
    prd_ref_validation = None
    if prd_refs_file:
        with open(prd_refs_file, 'r', encoding='utf-8') as f:
            prd_data = json.load(f)
        prd_defined = set()
        for id_type, entries in prd_data.get('ids', prd_data).items():
            if isinstance(entries, list):
                for e in entries:
                    prd_defined.add(e.get('id', e) if isinstance(e, dict) else e)
        
        invalid_refs = []
        for ref_id, lines in prd_refs.items():
            if ref_id not in prd_defined:
                invalid_refs.append({'ref_id': ref_id, 'lines': lines[:3]})
        prd_ref_validation = {
            'total_refs': len(prd_refs),
            'invalid_refs': invalid_refs,
            'valid_rate': round((1 - len(invalid_refs)/max(len(prd_refs),1)) * 100, 1)
        }
    
    result = {
        'file': filepath,
        'total_ids': total,
        'by_type': by_type,
        'prd_refs': {k: len(v) for k, v in prd_refs.items()} if prd_refs else {},
        'format_violations': format_violations,
        'duplicates': duplicates,
        'adr_issues': adr_issues,
        'prd_ref_validation': prd_ref_validation,
        'summary': {
            'total_design_ids': total,
            'total_prd_refs': len(prd_refs),
            'format_ok': total - len(format_violations),
            'format_bad': len(format_violations),
            'duplicate_pairs': len(duplicates),
            'adr_issues': len(adr_issues)
        }
    }
    
    if output_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"=== 概要设计 ID 提取报告 ===")
        print(f"设计文档 ID 总数: {total}")
        print(f"按类型: {json.dumps(by_type, ensure_ascii=False)}")
        print(f"PRD 引用 ID 种类: {len(prd_refs)}")
        print(f"\n格式违规: {len(format_violations)}")
        for v in format_violations[:10]:
            print(f"  {v['id']} (line {v['line']}): {v['issue']}")
        print(f"\n重复 ID: {len(duplicates)}")
        for d in duplicates[:5]:
            print(f"  {d['id']} 出现在行: {d['lines']}")
        print(f"\nADR 条目问题: {len(adr_issues)}")
        if prd_ref_validation:
            print(f"\n跨文档 PRD 引用: {prd_ref_validation['total_refs']} 个, "
                  f"无效: {len(prd_ref_validation['invalid_refs'])}")

if __name__ == '__main__':
    main()
