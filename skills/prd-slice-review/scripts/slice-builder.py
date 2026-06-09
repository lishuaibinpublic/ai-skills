#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import re
import json
from pathlib import Path
from typing import Dict, List, Optional


def build_slices(prd_path: str, output_dir: str, 
                 min_slice_lines: int = 2000,
                 max_slice_lines: int = 12000,
                 target_slice_count: int = 10) -> List[Dict]:
    content = Path(prd_path).read_text(encoding='utf-8')
    lines = content.split('\n')
    
    structure = parse_markdown_structure(content)
    modules = identify_modules(structure, lines)
    module_keywords = detect_module_keywords(modules)
    
    slices = merge_modules_into_slices(
        modules, 
        min_lines=min_slice_lines,
        max_lines=max_slice_lines,
        target_count=target_slice_count,
        keywords=module_keywords
    )
    
    slices = handle_oversized_modules(slices, lines, max_slice_lines)
    
    output_path = Path(output_dir)
    prd_dir = output_path / 'prd'
    prd_dir.mkdir(parents=True, exist_ok=True)
    
    for slice_info in slices:
        generate_slice_file(lines, slice_info, prd_dir)
    
    generate_slice_index(prd_path, slices, prd_dir)
    
    return slices


def parse_markdown_structure(content: str) -> Dict:
    structure = {
        'h1': [],
        'h2': [],
        'h3': []
    }
    
    for i, line in enumerate(content.split('\n')):
        if line.startswith('# ') and not line.startswith('## '):
            structure['h1'].append({
                'title': line[2:].strip(),
                'line': i + 1
            })
        elif line.startswith('## ') and not line.startswith('### '):
            structure['h2'].append({
                'title': line[3:].strip(),
                'line': i + 1
            })
        elif line.startswith('### ') and not line.startswith('#### '):
            structure['h3'].append({
                'title': line[4:].strip(),
                'line': i + 1
            })
    
    return structure


def detect_module_keywords(modules: List[Dict]) -> Dict[str, List[str]]:
    keywords = {
        'overview': [],
        'functional': [],
        'integration': [],
        'non_functional': [],
        'appendix': []
    }
    
    word_freq = {}
    for module in modules:
        title = module['title'].lower()
        words = re.findall(r'[\w\u4e00-\u9fff]+', title)
        for word in words:
            if len(word) > 1:
                word_freq[word] = word_freq.get(word, 0) + 1
    
    for word, freq in word_freq.items():
        if freq >= 2:
            if any(kw in word for kw in ['概述', '介绍', '背景', 'overview', 'intro']):
                keywords['overview'].append(word)
            elif any(kw in word for kw in ['功能', '需求', 'feature', 'requirement']):
                keywords['functional'].append(word)
            elif any(kw in word for kw in ['集成', '接口', 'integration', 'interface', 'api']):
                keywords['integration'].append(word)
            elif any(kw in word for kw in ['非功能', '性能', '安全', 'non-functional', 'nfr']):
                keywords['non_functional'].append(word)
            elif any(kw in word for kw in ['附录', '附件', 'appendix', 'attachment']):
                keywords['appendix'].append(word)
    
    return keywords


def classify_module(title: str, keywords: Dict[str, List[str]]) -> str:
    title_lower = title.lower()
    
    for category, kws in keywords.items():
        if any(kw in title_lower for kw in kws):
            return category
    
    if any(word in title_lower for word in ['概述', 'overview', 'intro', '背景']):
        return 'overview'
    elif any(word in title_lower for word in ['集成', 'integration', '接口', 'api']):
        return 'integration'
    elif any(word in title_lower for word in ['非功能', 'non-functional', '性能', '安全']):
        return 'non_functional'
    elif any(word in title_lower for word in ['附录', 'appendix', '附件']):
        return 'appendix'
    else:
        return 'functional'


def identify_modules(structure: Dict, lines: List[str]) -> List[Dict]:
    h1_headings = structure['h1']
    modules = []
    
    for i, heading in enumerate(h1_headings):
        start_line = heading['line']
        end_line = h1_headings[i+1]['line'] - 1 if i+1 < len(h1_headings) else len(lines)
        
        modules.append({
            'title': heading['title'],
            'start_line': start_line,
            'end_line': end_line,
            'line_count': end_line - start_line + 1
        })
    
    return modules


def merge_modules_into_slices(modules: List[Dict], keywords: Dict,
                               min_lines: int, max_lines: int,
                               target_count: int) -> List[Dict]:
    slices = []
    current_slice = None
    
    for module in modules:
        module_type = classify_module(module['title'], keywords)
        
        if module_type in ['overview', 'appendix', 'non_functional']:
            if current_slice:
                slices.append(current_slice)
                current_slice = None
            
            slices.append({
                'id': f'feature-{len(slices)+1:02d}',
                'title': module['title'],
                'modules': [module],
                'start_line': module['start_line'],
                'end_line': module['end_line'],
                'line_count': module['line_count'],
                'type': module_type
            })
            continue
        
        if module['line_count'] >= max_lines * 0.8:
            if current_slice:
                slices.append(current_slice)
                current_slice = None
            
            slices.append({
                'id': f'feature-{len(slices)+1:02d}',
                'title': module['title'],
                'modules': [module],
                'start_line': module['start_line'],
                'end_line': module['end_line'],
                'line_count': module['line_count'],
                'type': module_type
            })
            continue
        
        if current_slice is None:
            current_slice = {
                'id': f'feature-{len(slices)+1:02d}',
                'title': module['title'],
                'modules': [module],
                'start_line': module['start_line'],
                'end_line': module['end_line'],
                'line_count': module['line_count'],
                'type': module_type
            }
        elif current_slice['line_count'] + module['line_count'] < max_lines:
            current_slice['title'] += f' / {module["title"]}'
            current_slice['modules'].append(module)
            current_slice['end_line'] = module['end_line']
            current_slice['line_count'] += module['line_count']
        else:
            slices.append(current_slice)
            current_slice = {
                'id': f'feature-{len(slices)+1:02d}',
                'title': module['title'],
                'modules': [module],
                'start_line': module['start_line'],
                'end_line': module['end_line'],
                'line_count': module['line_count'],
                'type': module_type
            }
    
    if current_slice:
        slices.append(current_slice)
    
    while len(slices) > target_count * 1.5:
        slices = merge_adjacent_slices(slices)
    
    return slices


def handle_oversized_modules(slices: List[Dict], lines: List[str], 
                              max_lines: int) -> List[Dict]:
    expanded_slices = []
    
    for slice_info in slices:
        if slice_info['line_count'] > max_lines * 1.5:
            sub_slices = split_by_h2(slice_info, lines, max_lines)
            expanded_slices.extend(sub_slices)
        else:
            expanded_slices.append(slice_info)
    
    return expanded_slices


def split_by_h2(slice_info: Dict, lines: List[str], max_lines: int) -> List[Dict]:
    content = '\n'.join(lines[slice_info['start_line']-1 : slice_info['end_line']])
    
    h2_headings = []
    for match in re.finditer(r'^## ', content, re.MULTILINE):
        line_idx = content[:match.start()].count('\n')
        h2_headings.append(line_idx + slice_info['start_line'])
    
    if len(h2_headings) < 2:
        return [slice_info]
    
    sub_slices = []
    for i in range(0, len(h2_headings), 3):
        start = h2_headings[i]
        end = h2_headings[i+3] if i+3 < len(h2_headings) else slice_info['end_line']
        
        sub_slices.append({
            'id': f'{slice_info["id"]}-{len(sub_slices)+1}',
            'title': f'{slice_info["title"]} (Part {len(sub_slices)+1})',
            'modules': slice_info['modules'],
            'start_line': start,
            'end_line': end,
            'line_count': end - start + 1,
            'type': slice_info['type']
        })
    
    return sub_slices


def merge_adjacent_slices(slices: List[Dict]) -> List[Dict]:
    if len(slices) < 2:
        return slices
    
    merged = []
    i = 0
    while i < len(slices):
        if i + 1 < len(slices) and slices[i]['type'] == slices[i+1]['type']:
            new_slice = {
                'id': f'feature-{len(merged)+1:02d}',
                'title': f'{slices[i]["title"]} / {slices[i+1]["title"]}',
                'modules': slices[i]['modules'] + slices[i+1]['modules'],
                'start_line': slices[i]['start_line'],
                'end_line': slices[i+1]['end_line'],
                'line_count': slices[i]['line_count'] + slices[i+1]['line_count'],
                'type': slices[i]['type']
            }
            merged.append(new_slice)
            i += 2
        else:
            merged.append(slices[i])
            i += 1
    
    return merged


def generate_slice_file(lines: List[str], slice_info: Dict, output_dir: Path):
    slice_content = '\n'.join(lines[slice_info['start_line']-1 : slice_info['end_line']])
    output_file = output_dir / f"{slice_info['id']}.md"
    output_file.write_text(slice_content, encoding='utf-8')


def generate_slice_index(prd_path: str, slices: List[Dict], output_dir: Path):
    prd_name = Path(prd_path).stem
    
    index = {
        'taskId': f'REQ-{prd_name}',
        'title': f'{prd_name} PRD',
        'mode': 'expanded',
        'totalLines': sum(s['line_count'] for s in slices),
        'sliceCount': len(slices),
        'features': []
    }
    
    for slice_info in slices:
        index['features'].append({
            'id': slice_info['id'],
            'title': slice_info['title'],
            'path': f"prd/{slice_info['id']}.md",
            'startLine': slice_info['start_line'],
            'endLine': slice_info['end_line'],
            'lineCount': slice_info['line_count'],
            'moduleCount': len(slice_info['modules']),
            'type': slice_info['type']
        })
    
    output_file = output_dir / 'index.json'
    output_file.write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding='utf-8')


if __name__ == '__main__':
    import sys
    if len(sys.argv) < 3:
        print("Usage: python slice-builder.py <prd_path> <output_dir> [options]")
        print("Options:")
        print("  --min-lines N      Min slice lines (default: 2000)")
        print("  --max-lines N      Max slice lines (default: 12000)")
        print("  --target-count N   Target slice count (default: 10)")
        sys.exit(1)
    
    prd_path = sys.argv[1]
    output_dir = sys.argv[2]
    
    min_lines = 2000
    max_lines = 12000
    target_count = 10
    
    i = 3
    while i < len(sys.argv):
        if sys.argv[i] == '--min-lines' and i+1 < len(sys.argv):
            min_lines = int(sys.argv[i+1])
            i += 2
        elif sys.argv[i] == '--max-lines' and i+1 < len(sys.argv):
            max_lines = int(sys.argv[i+1])
            i += 2
        elif sys.argv[i] == '--target-count' and i+1 < len(sys.argv):
            target_count = int(sys.argv[i+1])
            i += 2
        else:
            i += 1
    
    slices = build_slices(prd_path, output_dir, min_lines, max_lines, target_count)
    print(f"\nTotal slices: {len(slices)}")
    for s in slices:
        print(f"  {s['id']}: {s['title']} ({s['line_count']} lines, {s['type']})")
