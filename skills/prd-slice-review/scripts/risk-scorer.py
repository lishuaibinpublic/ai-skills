#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
v4.0 切片级风险评分器
基于切片索引 + ID 报告 + 结构报告综合评分
"""

import json
import sys
from pathlib import Path
from typing import Dict, List

def score_risks_v2(slice_index_path: str, id_report_path: str,
                   structure_report_path: str = None) -> Dict:
    """基于切片的风险评分"""
    with open(slice_index_path, 'r', encoding='utf-8') as f:
        slice_index = json.load(f)
    
    with open(id_report_path, 'r', encoding='utf-8') as f:
        id_report = json.load(f)
    
    structure_report = None
    if structure_report_path and Path(structure_report_path).exists():
        with open(structure_report_path, 'r', encoding='utf-8') as f:
            structure_report = json.load(f)
    
    risks = []
    
    for feature in slice_index['features']:
        risk_score = 0
        risk_reasons = []
        
        # 规则 1: 切片规模
        if feature['lineCount'] > 10000:
            risk_score += 30
            risk_reasons.append(f'large_slice (>{10000} lines)')
        elif feature['lineCount'] > 5000:
            risk_score += 15
            risk_reasons.append('medium_slice')
        
        # 规则 2: 模块数量
        module_count = feature.get('moduleCount', 1)
        if module_count > 20:
            risk_score += 20
            risk_reasons.append(f'high_module_count ({module_count})')
        elif module_count > 10:
            risk_score += 10
            risk_reasons.append('medium_module_count')
        
        # 规则 3: 悬空引用
        dangling_in_slice = count_dangling_refs_in_slice(
            id_report.get('dangling_refs', []),
            feature['startLine'],
            feature['endLine']
        )
        if dangling_in_slice > 0:
            risk_score += 25
            risk_reasons.append(f'dangling_refs ({dangling_in_slice})')
        
        # 规则 4: 空白章节
        if structure_report:
            empty_in_slice = count_empty_chapters_in_slice(
                structure_report.get('empty_chapters', []),
                feature['startLine'],
                feature['endLine']
            )
            if empty_in_slice > 0:
                risk_score += 15
                risk_reasons.append(f'empty_chapters ({empty_in_slice})')
        
        risks.append({
            'slice_id': feature['id'],
            'slice_title': feature['title'],
            'line_count': feature['lineCount'],
            'risk_score': risk_score,
            'risk_level': classify_risk_level(risk_score),
            'risk_reasons': risk_reasons
        })
    
    # 排序（高风险优先）
    risks.sort(key=lambda x: x['risk_score'], reverse=True)
    
    return {
        'top_risks': risks[:10],
        'all_slices': risks,
        'threshold': {
            'high': {'min_score': 50, 'count': sum(1 for r in risks if r['risk_level'] == 'high')},
            'medium': {'min_score': 20, 'count': sum(1 for r in risks if r['risk_level'] == 'medium')},
            'low': {'min_score': 0, 'count': sum(1 for r in risks if r['risk_level'] == 'low')}
        }
    }


def classify_risk_level(score: int) -> str:
    if score >= 50:
        return 'high'
    elif score >= 20:
        return 'medium'
    return 'low'


def count_dangling_refs_in_slice(dangling_refs: List[Dict],
                                  start_line: int, end_line: int) -> int:
    return sum(1 for ref in dangling_refs
               if start_line <= ref.get('line', 0) <= end_line)


def count_empty_chapters_in_slice(empty_chapters: List[Dict],
                                   start_line: int, end_line: int) -> int:
    return sum(1 for ch in empty_chapters
               if start_line <= ch.get('line', 0) <= end_line)


if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("Usage: python risk-scorer.py <slice_index.json> <id_report.json> [structure_report.json] [--json]")
        sys.exit(1)
    
    slice_index_path = sys.argv[1]
    id_report_path = sys.argv[2]
    structure_report_path = sys.argv[3] if len(sys.argv) > 3 and not sys.argv[3].startswith('--') else None
    output_json = '--json' in sys.argv
    
    result = score_risks_v2(slice_index_path, id_report_path, structure_report_path)
    
    if output_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"High risk: {result['threshold']['high']['count']}")
        print(f"Medium risk: {result['threshold']['medium']['count']}")
        print(f"Low risk: {result['threshold']['low']['count']}")
