#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
v4.0 通用 ID 提取器
自动发现企业自定义 ID 体系，不依赖硬编码前缀
"""

import re
import json
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

def extract_ids_v2(prd_path: str) -> Dict:
    """通用版 ID 提取（动态发现模式）"""
    content = Path(prd_path).read_text(encoding='utf-8')
    
    # 1. 动态发现 ID 模式（不硬编码）
    discovered_patterns = discover_all_id_patterns(content)
    
    # 2. 提取所有 ID（基于发现的模式）
    all_ids = []
    for pattern_info in discovered_patterns:
        for match in re.finditer(pattern_info['regex'], content):
            line_num = content[:match.start()].count('\n') + 1
            all_ids.append({
                'id': match.group(1),
                'line': line_num,
                'pattern_type': pattern_info['type'],
                'regex': pattern_info['regex']
            })
    
    # 3. 统计重复
    id_counts = {}
    for id_info in all_ids:
        id_val = id_info['id']
        if id_val not in id_counts:
            id_counts[id_val] = []
        id_counts[id_val].append(id_info['line'])
    
    duplicates = {k: v for k, v in id_counts.items() if len(v) > 1}
    
    # 4. 检查悬空引用（通用算法）
    dangling_refs = find_dangling_refs(content, id_counts)
    
    # 5. 统计 by_type
    by_type = {}
    for id_info in all_ids:
        ptype = id_info['pattern_type']
        by_type[ptype] = by_type.get(ptype, 0) + 1
    
    return {
        'file': prd_path,
        'total_ids': len(all_ids),
        'by_type': by_type,
        'discovered_patterns': [
            {'type': p['type'], 'regex': p['regex'], 'count': p['count']}
            for p in discovered_patterns
        ],
        'duplicates': duplicates,
        'dangling_refs': dangling_refs,
        'summary': {
            'total': len(all_ids),
            'unique': len(id_counts),
            'duplicate': len(duplicates),
            'dangling': len(dangling_refs)
        }
    }


def discover_all_id_patterns(content: str) -> List[Dict]:
    """
    通用 ID 模式发现算法
    按特异性从高到低尝试多种模式
    """
    candidate_regexes = [
        # (正则, 描述, 优先级)
        (r'\b([A-Z][\w-]{2,10}-\d{3,5})\b', 'PREFIX-NNN', 1),
        (r'\b([A-Z]{2,6}-[A-Z-]+-\d{3,5})\b', 'PRJ-SUB-NNN', 2),
        (r'\b([A-Z]{2,6}\d{3,5})\b', 'PREFIXNNN', 3),
        (r'\b([D|F|R]\d{2})\b', 'D|F|R NN (七层)', 4),
    ]
    
    discovered = []
    
    for regex, desc, priority in candidate_regexes:
        matches = re.findall(regex, content)
        if len(matches) >= 5:  # 至少 5 个匹配
            # 按前缀聚类
            prefix_count = {}
            for match in matches:
                prefix = re.match(r'([A-Z][\w-]*?)-?\d', match)
                if prefix:
                    p = prefix.group(1)
                    prefix_count[p] = prefix_count.get(p, 0) + 1
            
            discovered.append({
                'type': desc,
                'regex': regex,
                'count': len(matches),
                'prefixes': prefix_count,
                'examples': matches[:5]
            })
    
    # 按匹配数量排序
    discovered.sort(key=lambda x: x['count'], reverse=True)
    
    return discovered


def find_dangling_refs(content: str, id_counts: Dict[str, List[int]]) -> List[Dict]:
    """
    通用悬空引用检测算法
    检测 '详见 {ID}' 或 '参见 {ID}' 中 ID 不存在的引用
    
    只匹配真正的 PRD ID（以 ASCII 大写字母开头），
    并且关键词和 ID 之间必须有分隔符。
    """
    dangling = []
    
    # 真正的 ID 引用模式（排除中文词如"条件-10"）
    ref_patterns = [
        r'(?:详见|参见|参考|see|ref|同)[\s:：]+([A-Z][\w-]*-\d{2,5})',
        r'(?:同|类似|参见)[\s:：]+([A-Z][\w-]*-\d{2,5})',
    ]
    
    for ref_pattern in ref_patterns:
        for match in re.finditer(ref_pattern, content, re.IGNORECASE):
            ref_id = match.group(1)
            if ref_id not in id_counts:
                line_num = content[:match.start()].count('\n') + 1
                context_start = max(0, match.start() - 50)
                context_end = min(len(content), match.end() + 50)
                dangling.append({
                    'ref_id': ref_id,
                    'line': line_num,
                    'context': content[context_start:context_end]
                })
    
    return dangling


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python id-extractor.py <prd_path> [--json]")
        sys.exit(1)
    
    prd_path = sys.argv[1]
    output_json = '--json' in sys.argv
    
    result = extract_ids_v2(prd_path)
    
    if output_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"Total IDs: {result['total_ids']}")
        print(f"By type: {result['by_type']}")
        print(f"Unique: {result['summary']['unique']}")
        print(f"Duplicates: {result['summary']['duplicate']}")
        print(f"Dangling refs: {result['summary']['dangling']}")
