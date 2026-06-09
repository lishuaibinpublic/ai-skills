#!/usr/bin/env python3

import re
import sys
import json
from pathlib import Path
from typing import Tuple, Dict, Optional

def detect_template_v2(prd_path: str) -> Dict:
    content = Path(prd_path).read_text(encoding='utf-8')
    
    seven_layer_score = detect_seven_layer(content)
    if seven_layer_score >= 0.7:
        return {
            'template_type': 'seven_layer',
            'confidence': seven_layer_score,
            'recommended_action': 'full_review',
            'detected_structure': {}
        }
    
    enterprise_patterns = detect_enterprise_patterns(content)
    if enterprise_patterns['confidence'] > 0.7:
        return {
            'template_type': 'enterprise',
            'confidence': enterprise_patterns['confidence'],
            'detected_structure': {
                'id_system': enterprise_patterns['id_system'],
                'module_pattern': enterprise_patterns['module_pattern'],
                'functional_unit_pattern': enterprise_patterns['functional_unit_pattern'],
                'fixed_template_structure': enterprise_patterns['fixed_template_structure']
            },
            'recommended_action': 'enterprise_review'
        }
    
    light_score = detect_light_structure(content)
    if light_score >= 0.7:
        return {
            'template_type': 'light',
            'confidence': light_score,
            'recommended_action': 'direct_review',
            'detected_structure': {}
        }
    
    return {
        'template_type': 'unknown',
        'confidence': 0.3,
        'recommended_action': 'user_dialog',
        'detected_structure': {}
    }


def detect_enterprise_patterns(content: str) -> Dict:
    patterns = {
        'id_system': None,
        'module_pattern': None,
        'functional_unit_pattern': None,
        'fixed_template_structure': False,
        'confidence': 0.0
    }
    
    id_patterns = discover_id_patterns(content)
    if id_patterns and id_patterns['count'] > 10:
        patterns['id_system'] = {
            'discovered_patterns': id_patterns['patterns'],
            'count': id_patterns['count'],
            'examples': id_patterns['examples'][:5]
        }
        patterns['confidence'] += 0.3
    
    h1_count = len(re.findall(r'^# ', content, re.MULTILINE))
    if h1_count > 20:
        patterns['module_pattern'] = {
            'count': h1_count,
            'sample': get_h1_samples(content, 5)
        }
        patterns['confidence'] += 0.2
    
    functional_units = detect_functional_units(content)
    if functional_units and functional_units['count'] > 50:
        patterns['functional_unit_pattern'] = {
            'count': functional_units['count'],
            'format': functional_units['format']
        }
        patterns['confidence'] += 0.3
    
    if has_fixed_template_structure(content):
        patterns['fixed_template_structure'] = True
        patterns['confidence'] += 0.2
    
    return patterns


def discover_id_patterns(content: str) -> Optional[Dict]:
    candidate_patterns = [
        r'\b([A-Z][\w-]{1,8}-\d{2,5})\b',
        r'\b([A-Z][\w-]{1,8}-[A-Z]-\d{2,5})\b',
        r'\b([A-Z]{2,6}\d{3,5})\b',
        r'\b([A-Z]{2,4}-[A-Z]{1,3}-\d{2,5})\b'
    ]
    
    all_matches = {}
    
    for pattern in candidate_patterns:
        matches = re.findall(pattern, content)
        if len(matches) > 5:
            prefix_count = {}
            for match in matches:
                prefix = re.match(r'([A-Z][\w-]*?)-?\d', match)
                if prefix:
                    prefix_str = prefix.group(1)
                    prefix_count[prefix_str] = prefix_count.get(prefix_str, 0) + 1
            
            top_prefixes = sorted(prefix_count.items(), key=lambda x: x[1], reverse=True)[:3]
            
            all_matches[pattern] = {
                'total': len(matches),
                'top_prefixes': top_prefixes,
                'examples': matches[:5]
            }
    
    if not all_matches:
        return None
    
    best_pattern = max(all_matches.items(), key=lambda x: x[1]['total'])
    
    return {
        'regex': best_pattern[0],
        'count': best_pattern[1]['total'],
        'patterns': best_pattern[1]['top_prefixes'],
        'examples': best_pattern[1]['examples']
    }


def detect_functional_units(content: str) -> Optional[Dict]:
    h2_count = len(re.findall(r'^## ', content, re.MULTILINE))
    
    if h2_count > 50:
        h2_titles = re.findall(r'^## (.+)$', content, re.MULTILINE)
        
        id_pattern_found = False
        for title in h2_titles[:20]:
            if re.match(r'^[A-Z][\w-]*-?\d', title) or re.match(r'^#{1}\d', title):
                id_pattern_found = True
                break
        
        return {
            'count': h2_count,
            'format': 'h2_with_id' if id_pattern_found else 'h2_titled',
            'examples': h2_titles[:5]
        }
    
    h3_count = len(re.findall(r'^### ', content, re.MULTILINE))
    if h3_count > 50:
        return {
            'count': h3_count,
            'format': 'h3_units',
            'examples': re.findall(r'^### (.+)$', content, re.MULTILINE)[:5]
        }
    
    return None


def has_fixed_template_structure(content: str) -> bool:
    template_keywords = [
        '功能描述', '前置条件', '后置条件', '字段说明', '业务规则',
        '异常情况', '交互说明', 'UI界面', '原型图', '使用场景',
        'functional description', 'prerequisites', 'field specification'
    ]
    
    keyword_counts = {}
    for kw in template_keywords:
        count = len(re.findall(re.escape(kw), content, re.IGNORECASE))
        if count > 0:
            keyword_counts[kw] = count
    
    if len(keyword_counts) >= 3:
        counts = list(keyword_counts.values())
        avg = sum(counts) / len(counts)
        deviated_count = sum(1 for c in counts if abs(c - avg) / avg > 0.5)
        
        if deviated_count / len(counts) < 0.5:
            return True
    
    return False


def get_h1_samples(content: str, n: int) -> list:
    matches = re.findall(r'^# (.+)$', content, re.MULTILINE)
    return matches[:n]


def detect_seven_layer(content: str) -> float:
    seven_layer_keywords = [
        '需求标识', '可视化设计', '业务目标', '业务痛点',
        '业务场景', '业务流程', '业务功能', '业务规则',
        '跨域逻辑闭环', '验收标准'
    ]
    
    found = sum(1 for kw in seven_layer_keywords if kw in content)
    return found / len(seven_layer_keywords)


def detect_light_structure(content: str) -> float:
    light_features = [
        len(content.split('\n')) < 3000,
        re.search(r'用户故事|User Story', content, re.IGNORECASE) is not None,
        len(re.findall(r'^## ', content, re.MULTILINE)) < 20
    ]
    return sum(light_features) / len(light_features)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python template-detect.py <prd_path> [--json]")
        sys.exit(1)
    
    prd_path = sys.argv[1]
    output_json = '--json' in sys.argv
    
    result = detect_template_v2(prd_path)
    
    if output_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"Template type: {result['template_type']}")
        print(f"Confidence: {result['confidence']}")
        print(f"Recommended action: {result['recommended_action']}")
