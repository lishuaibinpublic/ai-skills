#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
v4.0 通用结构检查器
理解多层级 PRD 结构（概述层 → 模块层 → 功能单元层）
"""

import re
import json
import sys
from pathlib import Path
from typing import Dict, List

def check_structure_v2(prd_path: str) -> Dict:
    """通用版结构检查"""
    content = Path(prd_path).read_text(encoding='utf-8')
    lines = content.split('\n')
    
    chapters = parse_all_headings(content)
    level_issues = check_level_continuity(chapters)
    empty_chapters = find_empty_chapters(chapters, lines)
    duplicates = find_content_duplicates(chapters, lines)
    chart_blocks = detect_chart_blocks(content)
    image_refs = detect_image_references(content)
    module_hierarchy = analyze_module_hierarchy(chapters)
    
    return {
        'file': prd_path,
        'chapters': {
            'total': sum(len(v) for v in chapters.values()),
            'h1': len(chapters['h1']),
            'h2': len(chapters['h2']),
            'h3': len(chapters['h3'])
        },
        'module_hierarchy': module_hierarchy,
        'numbering_issues': level_issues,
        'empty_chapters': empty_chapters,
        'duplicates': duplicates,
        'chart_blocks': chart_blocks,
        'image_placeholders': image_refs,
        'summary': {
            'total_chapters': sum(len(v) for v in chapters.values()),
            'level_issues': len(level_issues),
            'empty_chapters': len(empty_chapters),
            'duplicates': len(duplicates),
            'image_count': image_refs['count']
        }
    }


def parse_all_headings(content: str) -> Dict[str, List[Dict]]:
    """解析所有标题"""
    chapters = {'h1': [], 'h2': [], 'h3': []}
    
    for i, line in enumerate(content.split('\n')):
        if re.match(r'^# [^#]', line):
            chapters['h1'].append({'title': line[2:].strip(), 'line': i+1})
        elif re.match(r'^## [^#]', line):
            chapters['h2'].append({'title': line[3:].strip(), 'line': i+1})
        elif re.match(r'^### [^#]', line):
            chapters['h3'].append({'title': line[4:].strip(), 'line': i+1})
    
    return chapters


def check_level_continuity(chapters: Dict) -> List[Dict]:
    """检查层级连续性：H1 后不能直接跳到 H3（跳过 H2）"""
    issues = []
    all_headings = []
    for level in ['h1', 'h2', 'h3']:
        for h in chapters[level]:
            all_headings.append({'level': level, **h})
    
    all_headings.sort(key=lambda x: x['line'])
    
    level_order = {'h1': 1, 'h2': 2, 'h3': 3}
    for i in range(1, len(all_headings)):
        prev = all_headings[i-1]
        curr = all_headings[i]
        if level_order[curr['level']] - level_order[prev['level']] > 1:
            issues.append({
                'type': 'level_skip',
                'line': curr['line'],
                'from': prev['title'],
                'to': curr['title']
            })
    
    return issues


def find_empty_chapters(chapters: Dict, lines: List[str]) -> List[Dict]:
    """检测空白/无意义章节"""
    empty = []
    
    for level in ['h1', 'h2']:
        heading_list = chapters[level]
        for i, h in enumerate(heading_list):
            start = h['line']
            end = heading_list[i+1]['line'] - 1 if i+1 < len(heading_list) else len(lines)
            section_content = '\n'.join(lines[start:end]).strip()
            
            section_body = '\n'.join(lines[start:end]).split('\n', 1)[1].strip() if start < end else ''
            
            if len(section_body) < 50:
                empty.append({
                    'title': h['title'],
                    'line': h['line'],
                    'level': level,
                    'content_length': len(section_body)
                })
    
    return empty


def find_content_duplicates(chapters: Dict, lines: List[str]) -> List[Dict]:
    """检测重复/拼接内容（基于标题相似度）"""
    duplicates = []
    seen_titles = {}
    
    for level in ['h1', 'h2']:
        for h in chapters[level]:
            title = h['title']
            if title in seen_titles:
                duplicates.append({
                    'title': title,
                    'level': level,
                    'lines': [seen_titles[title], h['line']]
                })
            else:
                seen_titles[title] = h['line']
    
    return duplicates


def detect_chart_blocks(content: str) -> Dict:
    """检测图表代码块（Mermaid/PlantUML/mxGraphModel）"""
    return {
        'mermaid': len(re.findall(r'```mermaid', content)),
        'plantuml': len(re.findall(r'```plantuml|@startuml', content)),
        'mxgraphmodel': len(re.findall(r'mxGraphModel', content)),
        'total': (
            len(re.findall(r'```mermaid', content)) +
            len(re.findall(r'```plantuml|@startuml', content)) +
            len(re.findall(r'mxGraphModel', content))
        )
    }


def detect_image_references(content: str) -> Dict:
    """检测图片引用"""
    patterns = {
        'markdown_image': len(re.findall(r'!\[.*?\]\(.*?\)', content)),
        'html_img': len(re.findall(r'<img\s', content)),
        'media_file_ref': len(re.findall(r'media/\w+\.\w+', content))
    }
    return {
        'by_type': patterns,
        'count': sum(patterns.values())
    }


def analyze_module_hierarchy(chapters: Dict) -> Dict:
    """分析模块层级结构（概述层 → 模块层 → 功能单元层）"""
    return {
        'layer_count': sum(1 for v in chapters.values() if v),
        'h1_modules': len(chapters['h1']),
        'h2_units': len(chapters['h2']),
        'h3_subunits': len(chapters['h3']),
        'avg_h2_per_h1': round(len(chapters['h2']) / max(1, len(chapters['h1'])), 1),
        'avg_h3_per_h2': round(len(chapters['h3']) / max(1, len(chapters['h2'])), 1)
    }


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python structure-checker.py <prd_path> [--json]")
        sys.exit(1)
    
    prd_path = sys.argv[1]
    output_json = '--json' in sys.argv
    
    result = check_structure_v2(prd_path)
    
    if output_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"Total chapters: {result['chapters']['total']}")
        print(f"H1/H2/H3: {result['chapters']['h1']}/{result['chapters']['h2']}/{result['chapters']['h3']}")
        print(f"Level issues: {len(result['numbering_issues'])}")
        print(f"Empty chapters: {len(result['empty_chapters'])}")
        print(f"Duplicate titles: {len(result['duplicates'])}")
