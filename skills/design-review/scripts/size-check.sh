#!/bin/bash
# 概要设计文档大小检测脚本
# 用途: 判断设计文档是否触发大文档处理协议（Phase -1 预提取）
# 用法: ./size-check.sh <design_doc_path>

set -e

DOC_FILE="${1:-design.md}"

if [ ! -f "$DOC_FILE" ]; then
    echo "ERROR: File not found: $DOC_FILE"
    exit 1
fi

FILE_SIZE_KB=$(du -k "$DOC_FILE" | cut -f1)
LINE_COUNT=$(wc -l < "$DOC_FILE" | tr -d ' ')

LARGE_DOC=false

if [ "$FILE_SIZE_KB" -gt 50 ]; then
    LARGE_DOC=true
    REASON="文件大小 ${FILE_SIZE_KB}KB > 50KB 阈值"
elif [ "$LINE_COUNT" -gt 2000 ]; then
    LARGE_DOC=true
    REASON="行数 ${LINE_COUNT} > 2000 行阈值"
fi

cat <<EOF
{
  "file": "$DOC_FILE",
  "size_kb": $FILE_SIZE_KB,
  "line_count": $LINE_COUNT,
  "large_doc": $LARGE_DOC,
  "reason": "$REASON",
  "threshold_size_kb": 50,
  "threshold_lines": 2000
}
EOF

if [ "$LARGE_DOC" = true ]; then
    echo ""
    echo "⚠️  大文档模式: 启用 Phase -1 预提取"
    exit 2
else
    echo ""
    echo "✅ 标准文档模式: 直接进入 Step 1 审查"
    exit 0
fi
