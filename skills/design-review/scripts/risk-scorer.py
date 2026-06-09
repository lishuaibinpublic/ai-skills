#!/usr/bin/env python3
"""
高风险区域评分器 — 基于结构审查结果，计算每章的风险评分。
输入: Layer 1 脚本产出的 JSON 报告
输出: 按风险评分排序的章节列表

用法: python3 risk-scorer.py <layer1_report.json> [--top N] [--json]
"""

import sys
import json
import re
from collections import defaultdict


class RiskScorer:
    def __init__(self, report):
        self.report = report
        self.chapter_scores = defaultdict(lambda: {
            'dangling_refs': 0,
            'placeholders': 0,
            'blank_templates': 0,
            'format_violations': 0,
            'image_placeholders': 0,
            'p0_missing': False,
            'score': 0.0
        })
    
    def score(self):
        self._score_dangling_refs()
        self._score_placeholders()
        self._score_blank_templates()
        self._score_format_violations()
        self._score_image_placeholders()
        self._normalize()
        return self._rank()
    
    def _score_dangling_refs(self):
        """悬空引用 → 风险"""
        for ref in self.report.get('dangling_refs', []):
            chapter = self._extract_chapter(ref.get('from_context', ''))
            if chapter:
                self.chapter_scores[chapter]['dangling_refs'] += 1
    
    def _score_placeholders(self):
        """占位符 → 风险"""
        if 'placeholders' in self.report:
            for key, info in self.report['placeholders'].items():
                for chapter, count in info.get('by_chapter', {}).items():
                    self.chapter_scores[chapter]['placeholders'] += count
    
    def _score_blank_templates(self):
        """空白模板 → 风险"""
        if 'chart_blocks' in self.report:
            for ct, info in self.report['chart_blocks'].items():
                for item in info.get('items', []):
                    if item.get('is_blank_template'):
                        # 从上下文推断章节
                        chapter = f"line_{item.get('start_line', 0)}"
                        self.chapter_scores[chapter]['blank_templates'] += 1
    
    def _score_format_violations(self):
        """格式违规 → 风险"""
        for v in self.report.get('format_violations', []):
            # 从 ID 类型推断章节
            id_type = v.get('type', '')
            chapter_map = {'P': '1.1_痛点', 'G': '1.2_目标', 'B': '2.1_场景', 'C': '2.2_角色',
                          'D': '2.3_功能', 'M': '4.2_模块', 'R': '5.x_规则', 'EX': '3.2_异常',
                          'INT': '6.2_集成', 'API': '6.3_API', 'ERR': '附录一', 'UC': '5.x_用例'}
            chapter = chapter_map.get(id_type, 'unknown')
            self.chapter_scores[chapter]['format_violations'] += 1
    
    def _score_image_placeholders(self):
        """图片占位符 → 风险"""
        if 'image_placeholders' in self.report:
            for pt, info in self.report['image_placeholders'].items():
                for line in info.get('lines', []):
                    chapter = f"line_{line}"
                    self.chapter_scores[chapter]['image_placeholders'] += 1
    
    def _normalize(self):
        """归一化并计算加权总分"""
        max_dangling = max((s['dangling_refs'] for s in self.chapter_scores.values()), default=1) or 1
        max_placeholders = max((s['placeholders'] for s in self.chapter_scores.values()), default=1) or 1
        max_blank = max((s['blank_templates'] for s in self.chapter_scores.values()), default=1) or 1
        max_format = max((s['format_violations'] for s in self.chapter_scores.values()), default=1) or 1
        max_image = max((s['image_placeholders'] for s in self.chapter_scores.values()), default=1) or 1
        
        for chapter, s in self.chapter_scores.items():
            s['score'] = round(
                (s['dangling_refs'] / max_dangling) * 0.30 +
                (s['placeholders'] / max_placeholders) * 0.20 +
                (s['blank_templates'] / max_blank) * 0.25 +
                (s['format_violations'] / max_format) * 0.15 +
                (s['image_placeholders'] / max_image) * 0.10,
                3
            )
    
    def _rank(self):
        """按风险评分排序"""
        ranked = sorted(
            [{'chapter': ch, **info} for ch, info in self.chapter_scores.items() if info['score'] > 0],
            key=lambda x: x['score'], reverse=True
        )
        return ranked
    
    def _extract_chapter(self, text):
        """从文本片段提取章节名"""
        # 尝试匹配常见章节模式
        patterns = [
            (re.compile(r'(第[一二三四五六七八九十\d]+章)[\s\S]*'), 1),
            (re.compile(r'#+\s*([\d.]+)[\s\S]*'), 1),
        ]
        for pattern, group in patterns:
            m = pattern.search(text)
            if m:
                return m.group(group).strip()[:40]
        return None


def main():
    if len(sys.argv) < 2:
        print("用法: python3 risk-scorer.py <layer1_report.json> [--top N] [--json]", file=sys.stderr)
        sys.exit(1)
    
    filepath = sys.argv[1]
    top_n = 10
    
    for i, arg in enumerate(sys.argv):
        if arg == '--top' and i + 1 < len(sys.argv):
            top_n = int(sys.argv[i + 1])
    
    output_json = '--json' in sys.argv or '-j' in sys.argv
    
    with open(filepath, 'r', encoding='utf-8') as f:
        report = json.load(f)
    
    scorer = RiskScorer(report)
    ranked = scorer.score()
    
    result = {
        'top_risks': ranked[:top_n],
        'total_chapters_scored': len(ranked),
        'threshold': {
            'high': [r for r in ranked if r['score'] >= 0.7],
            'medium': [r for r in ranked if 0.3 <= r['score'] < 0.7],
            'low': [r for r in ranked if r['score'] < 0.3]
        }
    }
    
    if output_json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"=== 高风险区域评分 ===")
        print(f"总评分章节: {len(ranked)}")
        print(f"\n🔴 高风险 (score ≥ 0.7): {len(result['threshold']['high'])} 章")
        for r in result['threshold']['high']:
            print(f"  {r['chapter']}: {r['score']} (悬空:{r['dangling_refs']} 占位符:{r['placeholders']} 空白模板:{r['blank_templates']})")
        print(f"\n🟡 中风险 (0.3-0.7): {len(result['threshold']['medium'])} 章")
        for r in result['threshold']['medium'][:5]:
            print(f"  {r['chapter']}: {r['score']}")
        print(f"\n🟢 低风险 (< 0.3): {len(result['threshold']['low'])} 章")
        
        print(f"\n--- JSON 输出 ---")
        print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    main()
