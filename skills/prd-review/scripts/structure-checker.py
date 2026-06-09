#!/usr/bin/env python3
"""
文档结构检查器 — 章节编号连续性、标题一致性、图表代码块存在性检测。
流式处理，支持 100MB+ 文件。

用法: python3 structure-checker.py <doc_file> [--json]
"""

import re
import sys
import json
from collections import defaultdict

def extract_chapters(filepath):
    """提取所有章节标题和行号"""
    chapters = []
    with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
        for line_num, line in enumerate(f, 1):
            m = re.match(r'^(#{1,4})\s+(.+)', line)
            if m:
                level = len(m.group(1))
                title = m.group(2).strip()
                chapters.append({
                    'level': level,
                    'title': title,
                    'line': line_num,
                    'number': _extract_number(title)
                })
    return chapters

def _extract_number(title):
    """从标题中提取章节号"""
    m = re.match(r'[一二三四五六七八九十]+[、.．]\s*', title)
    if m:
        return m.group(0).strip()
    m = re.match(r'(\d+[\.\d]*)', title)
    if m:
        return m.group(0)
    m = re.match(r'(附录[一二三四五六七八九十]+)', title)
    if m:
        return m.group(0)
    return title[:20]

def check_numbering(chapters):
    """检查编号连续性（中文数字序号的连续）"""
    issues = []
    cn_nums = {'一':1,'二':2,'三':3,'四':4,'五':5,'六':6,'七':7,'八':8,'九':9,'十':10,
               '十一':11,'十二':12,'十三':13,'十四':14}
    
    # 检查一级标题编号
    h1_chapters = [ch for ch in chapters if ch['level'] == 1]
    for i in range(len(h1_chapters) - 1):
        current = h1_chapters[i]['number']
        nxt = h1_chapters[i+1]['number']
        # 尝试中文数字
        c_cur = cn_nums.get(current.replace('、','').replace('.','').strip(), None)
        c_nxt = cn_nums.get(nxt.replace('、','').replace('.','').strip(), None)
        if c_cur is not None and c_nxt is not None:
            if c_nxt != c_cur + 1:
                issues.append({
                    'type': 'chapter_number_skip',
                    'from': h1_chapters[i]['title'],
                    'from_line': h1_chapters[i]['line'],
                    'to': h1_chapters[i+1]['title'],
                    'to_line': h1_chapters[i+1]['line'],
                    'detail': f'从 "{current}" 跳到 "{nxt}", 预期 "{_num_to_cn(c_cur+1)}"'
                })
    return issues

def _num_to_cn(n):
    cn = {1:'一',2:'二',3:'三',4:'四',5:'五',6:'六',7:'七',8:'八',9:'九',10:'十',
          11:'十一',12:'十二',13:'十三',14:'十四'}
    return cn.get(n, str(n))

def check_chart_blocks(filepath):
    """检测代码块存在性"""
    charts = defaultdict(list)
    in_block = False
    block_type = None
    block_content = []
    block_start = 0
    
    with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
        for line_num, line in enumerate(f, 1):
            if line.strip().startswith('```'):
                if not in_block:
                    in_block = True
                    block_type = line.strip()[3:].strip()
                    block_content = []
                    block_start = line_num
                else:
                    in_block = False
                    content = '\n'.join(block_content)
                    chart_type = _classify_block(block_type, content)
                    if chart_type:
                        charts[chart_type].append({
                            'start_line': block_start,
                            'end_line': line_num,
                            'lines': line_num - block_start,
                            'is_blank_template': _is_blank_template(chart_type, content),
                            'node_count': _count_nodes(chart_type, content)
                        })
            elif in_block:
                block_content.append(line)
    
    return dict(charts)

def _classify_block(block_type, content):
    """分类代码块类型"""
    if 'mxgraphmodel' in block_type.lower() or 'xml' in block_type.lower():
        if '<mxGraphModel' in content:
            return 'mxgraphmodel_xml'
    if 'mermaid' in block_type.lower():
        if 'graph' in content[:100]:
            return 'mermaid_graph'
        if 'erdiagram' in content[:100]:
            return 'mermaid_er'
        if 'sequencediagram' in content[:100]:
            return 'mermaid_sequence'
        if 'classdiagram' in content[:100]:
            return 'mermaid_class'
        return 'mermaid'
    if 'html' in block_type.lower():
        return 'html_prototype'
    return None

def _is_blank_template(chart_type, content):
    """检测是否为空白模板"""
    content_lower = content.lower().strip()
    if chart_type == 'mxgraphmodel_xml':
        # 检查是否有业务节点（非泳道定义的 mxCell）
        step_nodes = len(re.findall(r'(?:step|activity|task)', content_lower))
        return step_nodes < 3
    if chart_type.startswith('mermaid'):
        # 检查是否全是占位符
        placeholders = len(re.findall(r'【.*?】', content))
        real_nodes = len(re.findall(r'[A-Za-z_]\w*\[', content))
        return real_nodes < 3 or (placeholders > 0 and placeholders >= real_nodes)
    if chart_type == 'html_prototype':
        has_body = '<body>' in content_lower and '</body>' in content_lower
        body_empty = len(re.findall(r'<body>\s*</body>', content_lower)) > 0
        return not has_body or body_empty
    return False

def _count_nodes(chart_type, content):
    """统计节点数"""
    if chart_type == 'mxgraphmodel_xml':
        return len(re.findall(r'<mxCell[^>]*value=', content))
    if chart_type.startswith('mermaid'):
        return len(re.findall(r'\w+\s*[\[{(]', content))
    return 0

def check_image_placeholders(filepath):
    """检测图片占位符"""
    patterns = [
        (re.compile(r'点击图片可查看'), 'click_to_view_image'),
        (re.compile(r'\.(png|jpg|jpeg|webp|gif)\b', re.IGNORECASE), 'image_file_ref'),
        (re.compile(r'!\[.*?\]\(.*?\.(png|jpg)\)'), 'markdown_image'),
        (re.compile(r'base64,'), 'base64_image'),
        (re.compile(r'<!--\s*【待.*?补充.*?】\s*-->'), 'placeholder_comment'),
    ]
    
    found = defaultdict(list)
    with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
        for line_num, line in enumerate(f, 1):
            for pattern, ptype in patterns:
                if pattern.search(line):
                    found[ptype].append(line_num)
    return dict(found)

def main():
    if len(sys.argv) < 2:
        print("用法: python3 structure-checker.py <doc_file> [--json]", file=sys.stderr)
        sys.exit(1)
    
    filepath = sys.argv[1]
    output_json = '--json' in sys.argv or '-j' in sys.argv
    
    chapters = extract_chapters(filepath)
    numbering_issues = check_numbering(chapters)
    chart_blocks = check_chart_blocks(filepath)
    image_placeholders = check_image_placeholders(filepath)
    
    # 统计
    total_charts = sum(len(v) for v in chart_blocks.values())
    blank_templates = sum(1 for v in chart_blocks.values() for c in v if c['is_blank_template'])
    total_images = sum(len(v) for v in image_placeholders.values())
    
    result = {
        'file': filepath,
        'chapters': {
            'total': len(chapters),
            'h1': sum(1 for c in chapters if c['level'] == 1),
            'h2': sum(1 for c in chapters if c['level'] == 2),
            'h3': sum(1 for c in chapters if c['level'] == 3),
        },
        'numbering_issues': numbering_issues,
        'chart_blocks': {k: {
            'count': len(v),
            'blank': sum(1 for c in v if c['is_blank_template']),
            'items': v
        } for k, v in chart_blocks.items()},
        'image_placeholders': {k: {'count': len(v), 'lines': v} for k, v in image_placeholders.items()},
        'summary': {
            'total_chapters': len(chapters),
            'numbering_issues': len(numbering_issues),
            'total_chart_blocks': total_charts,
            'blank_templates': blank_templates,
            'total_image_placeholder_types': len(image_placeholders),
            'total_image_placeholders': total_images
        }
    }
    
    if output_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"=== 文档结构检查报告 ===")
        print(f"章节: {result['chapters']['h1']} 一级, {result['chapters']['h2']} 二级, {result['chapters']['h3']} 三级")
        print(f"编号问题: {len(numbering_issues)}")
        for issue in numbering_issues[:5]:
            print(f"  {issue['detail']} (line {issue['from_line']}→{issue['to_line']})")
        print(f"\n图表代码块: {total_charts} 个, 空白模板: {blank_templates} 个")
        for ct, info in chart_blocks.items():
            print(f"  {ct}: {len(info)} 个 (空白: {sum(1 for c in info if c['is_blank_template'])})")
        print(f"\n图片占位符: {total_images} 处")
        for pt, info in image_placeholders.items():
            print(f"  {pt}: {len(info)} 处")
        
        print(f"\n--- JSON 输出 ---")
        print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
