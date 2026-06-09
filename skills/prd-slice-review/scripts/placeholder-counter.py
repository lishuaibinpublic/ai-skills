#!/usr/bin/env python3
"""
占位符统计器 — 5 类占位符 + 核心章节填充率。
逐行流式，100MB+ 文件友好。

用法: python3 placeholder-counter.py <doc_file> [--json]
"""

import re
import sys
import json

PLACEHOLDER_PATTERNS = [
    (re.compile(r'【待补充】'), 'pending'),
    (re.compile(r'【待业务确认】'), 'biz_confirm'),
    (re.compile(r'【待产品经理补充】'), 'pm补充'),
    (re.compile(r'【待确认】'), 'confirm'),
    (re.compile(r'【待分配】'), 'assign'),
]

# 核心章节标识（正则匹配标题行）
CORE_CHAPTERS = {
    '1.1_痛点': re.compile(r'#+\s*(1\.1|一[\.、]|产品背景)'),
    '1.2_目标': re.compile(r'#+\s*(1\.2|产品目标)'),
    '5.x_功能设计': re.compile(r'#+\s*(5\.\d|五[\.、]|详细功能设计)'),
    '3.1.1_泳道图': re.compile(r'#+\s*(3\.1\.1|主业务流程泳道图)'),
    '附录一_错误码': re.compile(r'#+\s*(附录一|错误码字典)'),
}


def count_placeholders(filepath):
    """统计占位符"""
    counts = {key: {'total': 0, 'by_chapter': {}, 'lines': []}
              for _, key in PLACEHOLDER_PATTERNS}
    current_chapter = "前言"
    
    with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
        for line_num, line in enumerate(f, 1):
            m = re.match(r'^#+\s+(.+)', line)
            if m:
                current_chapter = m.group(1).strip()[:60]
            
            for pattern, key in PLACEHOLDER_PATTERNS:
                if pattern.search(line):
                    counts[key]['total'] += 1
                    counts[key]['lines'].append(line_num)
                    counts[key]['by_chapter'][current_chapter] = \
                        counts[key]['by_chapter'].get(current_chapter, 0) + 1
    
    return counts, current_chapter


def check_core_fill_rate(filepath):
    """检查核心章节填充率"""
    core_fill = {}
    in_core = False
    current_core = None
    current_chapter_start = 0
    
    with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
        for line_num, line in enumerate(f, 1):
            for name, pattern in CORE_CHAPTERS.items():
                if pattern.search(line):
                    if current_core:
                        # 保存上一个核心章节的结束
                        core_fill[current_core]['end_line'] = line_num - 1
                    current_core = name
                    in_core = True
                    core_fill[name] = {
                        'start_line': line_num,
                        'end_line': None,
                        'placeholders': 0,
                        'total_lines': 0,
                        'has_blank_template': False
                    }
                    break
            else:
                if in_core and current_core:
                    core_fill[current_core]['total_lines'] += 1
                    for _, key in PLACEHOLDER_PATTERNS:
                        if re.search(r'【待', line):
                            core_fill[current_core]['placeholders'] += 1
                            break
    
    if current_core and core_fill.get(current_core):
        core_fill[current_core]['end_line'] = line_num
    
    # 计算填充率
    for name, info in core_fill.items():
        if info['total_lines'] > 0:
            info['fill_rate'] = round((1 - info['placeholders'] / info['total_lines']) * 100, 1)
        else:
            info['fill_rate'] = 0
    
    return core_fill


def main():
    if len(sys.argv) < 2:
        print("用法: python3 placeholder-counter.py <doc_file> [--json]", file=sys.stderr)
        sys.exit(1)
    
    filepath = sys.argv[1]
    output_json = '--json' in sys.argv or '-j' in sys.argv
    
    counts, _ = count_placeholders(filepath)
    core_fill = check_core_fill_rate(filepath)
    
    total = sum(c['total'] for c in counts.values())
    
    result = {
        'file': filepath,
        'placeholders': {
            key: {'total': info['total'], 'top_chapters': sorted(
                info['by_chapter'].items(), key=lambda x: x[1], reverse=True
            )[:5]}
            for key, info in counts.items()
        },
        'core_fill_rate': core_fill,
        'summary': {
            'total_placeholders': total,
            'by_type': {key: info['total'] for key, info in counts.items()},
            'core_avg_fill_rate': round(
                sum(info.get('fill_rate', 0) for info in core_fill.values()) / max(len(core_fill), 1), 1
            ) if core_fill else 0
        }
    }
    
    if output_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"=== 占位符统计报告 ===")
        print(f"总占位符: {total}")
        for key, info in counts.items():
            print(f"  {key}: {info['total']} 处")
        print(f"\n核心章节填充率:")
        for name, info in core_fill.items():
            print(f"  {name}: {info.get('fill_rate', 0)}% ({info['total_lines']}行, {info['placeholders']}个占位符)")
        
        print(f"\n--- JSON 输出 ---")
        print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
