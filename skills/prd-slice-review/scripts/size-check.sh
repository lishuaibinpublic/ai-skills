#!/bin/bash
# PRD 文档大小检测脚本 v4.0
# 用途: 判断 PRD 是否触发大文档处理协议（Phase -1 预提取）
# 用法: ./size-check.sh <prd_file_path>
#
# v4.0 变更:
#   - 统一阈值: 5000 行（替代 v3.1 的 2000 行）
#   - stdout 仅输出严格的 JSON，避免污染调用者解析
#   - 所有提示/警告写到 stderr
#   - 始终以 exit 0 退出（不再用 exit code 信号）

set -e

PRD_FILE="${1:-PRD.md}"

if [ ! -f "$PRD_FILE" ]; then
    echo '{"error": "File not found"}' >&2
    exit 1
fi

# 获取文件大小（KB）
FILE_SIZE_KB=$(du -k "$PRD_FILE" | cut -f1)

# 获取行数
LINE_COUNT=$(wc -l < "$PRD_FILE" | tr -d ' ')

# 判定（v4.0 统一 5000 行阈值）
LARGE_DOC=false
REASON=""

if [ "$FILE_SIZE_KB" -gt 50 ]; then
    LARGE_DOC=true
    REASON="文件大小 ${FILE_SIZE_KB}KB > 50KB 阈值"
elif [ "$LINE_COUNT" -gt 5000 ]; then
    LARGE_DOC=true
    REASON="行数 ${LINE_COUNT} > 5000 行阈值（v4.0 统一阈值）"
fi

# JSON 输出（stdout, 严格 JSON 格式，无额外文本）
cat <<EOF
{
  "file": "$PRD_FILE",
  "size_kb": $FILE_SIZE_KB,
  "line_count": $LINE_COUNT,
  "large_doc": $LARGE_DOC,
  "reason": "$REASON",
  "threshold_size_kb": 50,
  "threshold_lines": 5000
}
EOF

# v4.0: 提示信息写 stderr，exit code 不传信号（始终 0）
if [ "$LARGE_DOC" = true ]; then
    echo "⚠️  大文档模式: 启用 Phase -1 预提取" >&2
else
    echo "✅ 标准文档模式: 直接进入 Phase 0 审查" >&2
fi

exit 0
