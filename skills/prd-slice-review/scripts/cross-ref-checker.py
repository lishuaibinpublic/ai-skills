#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
v4.0 跨切片引用验证器（图遍历算法）

构建 ID 引用有向图，执行：
1. 悬空节点检测（dangling refs）
2. 循环引用检测（cycle detection）
3. 孤立节点检测（orphan IDs - 定义但从未被引用）
4. 跨切片引用矩阵（哪些切片引用了哪些切片）
"""

import re
import json
import sys
from pathlib import Path
from typing import Dict, List, Set, Tuple
from collections import defaultdict


def check_cross_refs(prd_path: str, slice_index_path: str) -> Dict:
    """跨切片引用验证（图算法）"""
    content = Path(prd_path).read_text(encoding='utf-8')
    
    with open(slice_index_path, 'r', encoding='utf-8') as f:
        slice_index = json.load(f)
    
    # 步骤 1: 构建 ID 定义图（ID → 所在切片）
    id_definitions = build_id_definitions(content, slice_index['features'])
    
    # 步骤 2: 构建 ID 引用图（有向边：引用位置 → 目标 ID）
    ref_edges = build_reference_edges(content, slice_index['features'])
    
    # 步骤 3: 悬空引用检测
    dangling = find_dangling_references(id_definitions, ref_edges)
    
    # 步骤 4: 循环引用检测（DFS）
    cycles = find_circular_references(ref_edges)
    
    # 步骤 5: 孤立 ID 检测（已定义但从未被引用）
    orphans = find_orphan_ids(id_definitions, ref_edges)
    
    # 步骤 6: 跨切片引用矩阵
    cross_slice_matrix = build_cross_slice_matrix(ref_edges, id_definitions,
                                                   slice_index['features'])
    
    return {
        'statistics': {
            'total_ids_defined': len(id_definitions),
            'total_references': len(ref_edges),
            'dangling_refs': len(dangling),
            'circular_refs': len(cycles),
            'orphan_ids': len(orphans),
            'cross_slice_refs': sum(row['count'] for row in cross_slice_matrix)
        },
        'dangling_references': dangling[:50],
        'circular_references': cycles[:20],
        'orphan_ids': orphans[:50],
        'cross_slice_matrix': cross_slice_matrix,
        'summary': {
            'healthy': len(dangling) == 0 and len(cycles) == 0,
            'critical_issues': len(dangling) + len(cycles),
            'warnings': len(orphans)
        }
    }


def build_id_definitions(content: str, features: List[Dict]) -> Dict[str, Dict]:
    """
    构建 ID 定义映射：ID → {slice_id, line, context}
    
    使用与 id-extractor.py 相同的动态模式发现算法，
    确保 cross-ref-checker 能识别 id-extractor 找到的所有 ID。
    每个 ID 的首次出现位置作为"定义"位置。
    """
    definitions = {}
    
    # 动态发现 ID 模式（与 id-extractor.py 一致）
    candidate_regexes = [
        r'\b([A-Z][\w-]{2,10}-\d{3,5})\b',
        r'\b([A-Z]{2,6}-[A-Z-]+-\d{3,5})\b',
        r'\b([A-Z]{2,6}\d{3,5})\b',
        r'\b([DFR]\d{2})\b',
    ]
    
    # 收集所有匹配的 ID 及其首次出现位置
    id_first_occurrence = {}
    
    for regex in candidate_regexes:
        for match in re.finditer(regex, content):
            id_val = match.group(1)
            line_num = content[:match.start()].count('\n') + 1
            
            # 保留首次出现（作为"定义"位置）
            if id_val not in id_first_occurrence:
                id_first_occurrence[id_val] = {
                    'line': line_num,
                    'context': match.group(0).strip()
                }
    
    # 构建最终定义映射，关联切片
    for id_val, info in id_first_occurrence.items():
        slice_id = find_slice_for_line(features, info['line'])
        definitions[id_val] = {
            'slice_id': slice_id,
            'line': info['line'],
            'context': info['context']
        }
    
    return definitions


def build_reference_edges(content: str, features: List[Dict]) -> List[Dict]:
    """
    构建引用边（有向图）
    
    只匹配真正的 PRD ID（以 ASCII 大写字母开头），
    并且 keyword 和 ID 之间必须有分隔符（空白/冒号）。
    """
    edges = []
    
    # 真正的 ID 引用模式：
    # - ID 必须以 ASCII 大写字母开头（排除中文词如"条件-10"）
    # - 关键词和 ID 之间至少有一个分隔符（空白/冒号/中英文冒号）
    ref_patterns = [
        r'(?:详见|参见|参考|see|ref|同)[\s:：]+([A-Z][\w-]*-\d{2,5})',
        r'(?:依赖|前置)[\s:：]+([A-Z][\w-]*-\d{2,5})',
    ]
    
    for pattern in ref_patterns:
        for match in re.finditer(pattern, content, re.IGNORECASE):
            ref_id = match.group(1)
            line_num = content[:match.start()].count('\n') + 1
            source_slice = find_slice_for_line(features, line_num)
            
            edges.append({
                'source_id': None,
                'target_id': ref_id,
                'source_slice': source_slice,
                'line': line_num,
                'context': match.group(0)
            })
    
    return edges


def find_slice_for_line(features: List[Dict], line_num: int) -> str:
    """定位行号所属切片"""
    for f in features:
        if f['startLine'] <= line_num <= f['endLine']:
            return f['id']
    return 'unknown'


def find_dangling_references(definitions: Dict, edges: List[Dict]) -> List[Dict]:
    """悬空引用检测"""
    defined_ids = set(definitions.keys())
    dangling = []
    
    for edge in edges:
        if edge['target_id'] not in defined_ids:
            dangling.append({
                'target_id': edge['target_id'],
                'source_slice': edge['source_slice'],
                'line': edge['line'],
                'context': edge['context']
            })
    
    return dangling


def find_circular_references(edges: List[Dict]) -> List[List[str]]:
    """
    循环引用检测 - DFS 算法
    构建源 ID → 目标 ID 的有向图，检测环
    """
    # 构建邻接表
    graph = defaultdict(set)
    for edge in edges:
        if edge['source_id'] and edge['target_id']:
            graph[edge['source_id']].add(edge['target_id'])
    
    # DFS 检测环
    cycles = []
    visited: Set[str] = set()
    recursion_stack: Set[str] = set()
    
    def dfs(node: str, path: List[str]):
        visited.add(node)
        recursion_stack.add(node)
        path.append(node)
        
        for neighbor in graph[node]:
            if neighbor not in visited:
                dfs(neighbor, path)
            elif neighbor in recursion_stack:
                # 发现环
                cycle_start = path.index(neighbor)
                cycles.append(path[cycle_start:] + [neighbor])
        
        path.pop()
        recursion_stack.remove(node)
    
    for node in list(graph.keys()):
        if node not in visited:
            dfs(node, [])
    
    return cycles


def find_orphan_ids(definitions: Dict, edges: List[Dict]) -> List[Dict]:
    """孤立 ID 检测（已定义但从未被引用）"""
    referenced_ids = {edge['target_id'] for edge in edges}
    defined_ids = set(definitions.keys())
    
    orphans = []
    for id_val in defined_ids - referenced_ids:
        orphans.append({
            'id': id_val,
            'slice_id': definitions[id_val]['slice_id'],
            'line': definitions[id_val]['line']
        })
    
    return orphans


def build_cross_slice_matrix(edges: List[Dict], definitions: Dict,
                              features: List[Dict]) -> List[Dict]:
    """构建跨切片引用矩阵"""
    matrix = []
    slice_ids = [f['id'] for f in features]
    
    for source_slice in slice_ids:
        refs_by_target_slice = defaultdict(int)
        
        for edge in edges:
            if edge['source_slice'] == source_slice:
                target_id = edge['target_id']
                if target_id in definitions:
                    target_slice = definitions[target_id]['slice_id']
                    if target_slice != source_slice:
                        refs_by_target_slice[target_slice] += 1
        
        for target_slice, count in refs_by_target_slice.items():
            matrix.append({
                'source_slice': source_slice,
                'target_slice': target_slice,
                'count': count
            })
    
    return matrix


if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("Usage: python cross-ref-checker.py <prd_path> <slice_index.json> [--json]")
        sys.exit(1)
    
    result = check_cross_refs(sys.argv[1], sys.argv[2])
    
    if '--json' in sys.argv:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        s = result['statistics']
        print(f"Defined IDs: {s['total_ids_defined']}")
        print(f"References: {s['total_references']}")
        print(f"Dangling: {s['dangling_refs']}")
        print(f"Circular: {s['circular_refs']}")
        print(f"Orphan: {s['orphan_ids']}")
        print(f"Cross-slice refs: {s['cross_slice_refs']}")
