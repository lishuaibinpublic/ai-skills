#!/bin/bash
# PRD 文档大小检测脚本
# 用途: 判断 PRD 是否触发大文档处理协议（Phase -1 预提取）
# 用法: ./size-check.sh <prd_file_path>

set -e

PRD_FILE="${1:-PRD.md}"

if [ ! -f "$PRD_FILE" ]; then
    echo "ERROR: File not found: $PRD_FILE"
    exit 1
fi

# 获取文件大小（KB）
FILE_SIZE_KB=$(du -k "$PRD_FILE" | cut -f1)

# 获取行数
LINE_COUNT=$(wc -l < "$PRD_FILE" | tr -d ' ')

# 判定
LARGE_DOC=false

if [ "$FILE_SIZE_KB" -gt 50 ]; then
    LARGE_DOC=true
    REASON="文件大小 ${FILE_SIZE_KB}KB > 50KB 阈值"
elif [ "$LINE_COUNT" -gt 2000 ]; then
    LARGE_DOC=true
    REASON="行数 ${LINE_COUNT} > 2000 行阈值"
fi

# JSON 输出（供脚本调用解析）
cat <<EOF
{
  "file": "$PRD_FILE",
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
    echo "✅ 标准文档模式: 直接进入 Phase 0 审查"
    exit 0
fi
