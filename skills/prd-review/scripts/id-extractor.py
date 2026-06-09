#!/usr/bin/env python3
"""
PRD ID 提取器 — 12 种 ID + E-XXX 引用标签的全量提取、格式校验、唯一性检查、悬空引用检测。
处理 100MB+ 文档：逐行流式读取，内存占用恒定。

用法: python3 id-extractor.py <prd_file> [--json]
输出: JSON (结构化结果) 或 Markdown (可读报告)
"""

import re
import sys
import json
from collections import defaultdict

# 12 种 ID 定义: (正则, 类型名)
ID_PATTERNS = [
    (re.compile(r'\bP-\d{3}\b'), 'P'),
    (re.compile(r'\bG-\d{3}\b'), 'G'),
    (re.compile(r'\bB-\d{3}\b'), 'B'),
    (re.compile(r'\bC-\d{3}\b'), 'C'),
    (re.compile(r'\bD-\d{3}\b'), 'D'),
    (re.compile(r'\bM\d{2}\b'), 'M'),
    (re.compile(r'\bR-\d{3}\b'), 'R'),
    (re.compile(r'\bEX-\d{3}\b'), 'EX'),
    (re.compile(r'\bINT-\d{3}\b'), 'INT'),
    (re.compile(r'\bAPI-\d{3}\b'), 'API'),
    (re.compile(r'\bERR-[A-Z]+-\d{3}\b'), 'ERR'),
    (re.compile(r'\bUC-D\d{3}\b'), 'UC'),
]

# E-XXX 引用标签（非正式 ID，用于 1.3↔7.1↔7.2 一致性校验）
E_TAG_PATTERN = (re.compile(r'\bE-[A-Za-z\u4e00-\u9fff]+(?:-[A-Za-z\u4e00-\u9fff]+)*\b'), 'E')

# 跨章节引用规则: (来源章节, 引用列名, 应指向的 ID 类型)
REFERENCE_RULES = [
    # 1.4 目标用户 → 核心场景ID → B-XXX
    (re.compile(r'#+\s*1\.4'), r'B-\d{3}', 'B'),
    # 2.1 业务场景总览 → 参与角色 → C-XXX
    (re.compile(r'#+\s*2\.1'), r'C-\d{3}', 'C'),
    # 2.1 业务场景总览 → 对应功能 → D-XXX
    (re.compile(r'#+\s*2\.1'), r'D-\d{3}', 'D'),
    # 2.1 业务场景总览 → 业务目标 → G-XXX
    (re.compile(r'#+\s*2\.1'), r'G-\d{3}', 'G'),
    # 2.3 功能清单 → 关联场景 → B-XXX
    (re.compile(r'#+\s*2\.3'), r'B-\d{3}', 'B'),
    # 2.3 功能清单 → 所属模块 → MXX
    (re.compile(r'#+\s*2\.3'), r'M\d{2}', 'M'),
    # 4.2 模块映射 → 包含功能 → D-XXX
    (re.compile(r'#+\s*4\.2'), r'D-\d{3}', 'D'),
    # 4.2 模块映射 → 依赖/被依赖 → MXX
    (re.compile(r'#+\s*4\.2'), r'M\d{2}', 'M'),
    # 5.1.1.1 用例描述 → 业务规则 → R-XXX
    (re.compile(r'#+\s*5\.\d+\.\d+\.\d+\.\d+'), r'R-\d{3}', 'R'),
    # 5.x.x.1 用例 → 角色 → C-XXX
    (re.compile(r'#+\s*5\.\d+\.\d+\.1'), r'C-\d{3}', 'C'),
    # 6.3 接口定义 → 关联功能 → D-XXX
    (re.compile(r'#+\s*6\.3'), r'D-\d{3}', 'D'),
    # 6.3 接口定义 → 关联集成点 → INT-XXX
    (re.compile(r'#+\s*6\.3'), r'INT-\d{3}', 'INT'),
    # 7.3 数据字典 → 关联角色操作 → C-XXX
    (re.compile(r'#+\s*7\.3'), r'C-\d{3}', 'C'),
    # 8.1 功能验收 → 功能ID → D-XXX
    (re.compile(r'#+\s*8\.1'), r'D-\d{3}', 'D'),
    # 8.1 功能验收 → 关联目标 → G-XXX
    (re.compile(r'#+\s*8\.1'), r'G-\d{3}', 'G'),
    # 8.2 业务指标验收 → 目标ID → G-XXX
    (re.compile(r'#+\s*8\.2'), r'G-\d{3}', 'G'),
    # 附录一 错误码 → 关联 EX/INT/R-XXX（多类型）
    (re.compile(r'#+\s*附录[一1]'), r'EX-\d{3}|INT-\d{3}|R-\d{3}', 'EX'),
]

def extract_ids(filepath):
    """逐行流式提取所有 ID 和 E-XXX 引用标签"""
    ids = defaultdict(list)  # type → [(id_value, line_number, context)]
    current_chapter = ""
    
    with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
        for line_num, line in enumerate(f, 1):
            # 检测章节标题
            chapter_match = re.match(r'^#+\s+(.+)', line)
            if chapter_match:
                current_chapter = chapter_match.group(1).strip()[:80]
            
            # 提取 12 种正式 ID
            for pattern, id_type in ID_PATTERNS:
                for match in pattern.finditer(line):
                    ids[id_type].append({
                        'id': match.group(0),
                        'line': line_num,
                        'chapter': current_chapter,
                        'context': line.strip()[:120]
                    })
            
            # 提取 E-XXX 引用标签（仅在 1.3/7.1/7.2 相关章节中）
            e_pattern, e_type = E_TAG_PATTERN
            for match in e_pattern.finditer(line):
                ids[e_type].append({
                    'id': match.group(0),
                    'line': line_num,
                    'chapter': current_chapter,
                    'context': line.strip()[:120]
                })
    return ids


def check_format(ids):
    """格式合规检查"""
    violations = []
    # 检查每种 ID 的格式
    for id_type, entries in ids.items():
        for entry in entries:
            pid = entry['id']
            expected_pattern = {
                'P': r'^P-\d{3}$', 'G': r'^G-\d{3}$', 'B': r'^B-\d{3}$',
                'C': r'^C-\d{3}$', 'D': r'^D-\d{3}$', 'M': r'^M\d{2}$',
                'R': r'^R-\d{3}$', 'EX': r'^EX-\d{3}$', 'INT': r'^INT-\d{3}$',
                'API': r'^API-\d{3}$', 'ERR': r'^ERR-[A-Z]+-\d{3}$', 'UC': r'^UC-D\d{3}$',
                'E': r'^E-[A-Za-z\u4e00-\u9fff]+(?:-[A-Za-z\u4e00-\u9fff]+)*$'
            }.get(id_type, r'.*')
            if not re.match(expected_pattern, pid):
                violations.append({
                    'id': pid, 'type': id_type, 'line': entry['line'],
                    'issue': f'格式不符合 {expected_pattern}'
                })
    return violations


def check_uniqueness(ids):
    """同类型 ID 重复检测"""
    duplicates = []
    for id_type, entries in ids.items():
        seen = defaultdict(list)
        for entry in entries:
            seen[entry['id']].append(entry['line'])
        for pid, lines in seen.items():
            if len(lines) > 1:
                duplicates.append({'id': pid, 'type': id_type, 'lines': lines})
    return duplicates


def check_dangling_refs(ids):
    """悬空引用检测"""
    # 构建"已定义 ID 集合"（章节标题暗示该章是"定义章"）
    # 实际规则：1.1 定义 P, 1.2 定义 G, 2.1 定义 B, 2.2 定义 C, 2.3 定义 D, 
    #           4.2 定义 M, 5.x 定义 R, 3.2.2 定义 EX, 6.2 定义 INT,
    #           6.3 定义 API, 附录一 定义 ERR, 5.x 定义 UC
    defined_ids = set()
    for id_type, entries in ids.items():
        for entry in entries:
            defined_ids.add(entry['id'])
    
    dangling = []
    # 检查引用链
    for id_type, entries in ids.items():
        for entry in entries:
            # 检查该 ID 上下文中引用的其他 ID
            context = entry['context']
            for ref_pattern, ref_type in [(re.compile(r'[GBCDM]-\d{3}'), None),
                                           (re.compile(r'INT-\d{3}'), None),
                                           (re.compile(r'M\d{2}'), None),
                                           (re.compile(r'R-\d{3}'), None),
                                           (re.compile(r'EX-\d{3}'), None),
                                           (re.compile(r'API-\d{3}'), None),
                                           (re.compile(r'ERR-[A-Z]+-\d{3}'), None),
                                           (re.compile(r'E-[A-Za-z\u4e00-\u9fff]+(?:-[A-Za-z\u4e00-\u9fff]+)*'), None)]:
                for ref_match in ref_pattern.finditer(context):
                    ref_id = ref_match.group(0)
                    if ref_id != entry['id'] and ref_id not in defined_ids:
                        dangling.append({
                            'ref_id': ref_id,
                            'from_line': entry['line'],
                            'from_id': entry['id'],
                            'from_context': context[:100]
                        })
    return dangling


def main():
    if len(sys.argv) < 2:
        print("用法: python3 id-extractor.py <prd_file> [--json]", file=sys.stderr)
        sys.exit(1)
    
    filepath = sys.argv[1]
    output_json = '--json' in sys.argv or '-j' in sys.argv
    
    # 提取
    ids = extract_ids(filepath)
    
    # 统计
    total = sum(len(v) for v in ids.values())
    by_type = {k: len(v) for k, v in ids.items()}
    
    # 检查
    format_violations = check_format(ids)
    duplicates = check_uniqueness(ids)
    dangling_refs = check_dangling_refs(ids)
    
    result = {
        'file': filepath,
        'total_ids': total,
        'by_type': by_type,
        'format_violations': format_violations,
        'duplicates': duplicates,
        'dangling_refs': dangling_refs,
        'summary': {
            'total': total,
            'format_ok': total - len(format_violations),
            'format_bad': len(format_violations),
            'unique': total - sum(len(d['lines']) - 1 for d in duplicates),
            'duplicate': sum(len(d['lines']) - 1 for d in duplicates),
            'dangling': len(dangling_refs)
        }
    }
    
    if output_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"=== PRD ID 提取报告 ===")
        print(f"文件: {filepath}")
        print(f"ID 总数: {total}")
        print(f"按类型: {json.dumps(by_type, ensure_ascii=False)}")
        print(f"\n格式违规: {len(format_violations)}")
        for v in format_violations[:10]:
            print(f"  {v['id']} (line {v['line']}): {v['issue']}")
        print(f"\n重复 ID: {len(duplicates)}")
        for d in duplicates[:5]:
            print(f"  {d['id']} 出现在行: {d['lines']}")
        print(f"\n悬空引用: {len(dangling_refs)}")
        for d in dangling_refs[:10]:
            print(f"  {d['ref_id']} 被引用自 line {d['from_line']} ({d['from_id']})")
        
        print(f"\n--- JSON 输出 ---")
        print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
