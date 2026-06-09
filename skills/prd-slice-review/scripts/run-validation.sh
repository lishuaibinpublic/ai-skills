#!/bin/bash
set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PRD="${1:-examples/sample-large-prd.md}"
TMP="/tmp/prd-validate-$$"
mkdir -p "$TMP"

FAIL_COUNT=0
PASS_COUNT=0

pass() {
    PASS_COUNT=$((PASS_COUNT + 1))
    echo "  PASS: $1"
}

fail() {
    FAIL_COUNT=$((FAIL_COUNT + 1))
    echo "  FAIL: $1"
}

if ! command -v jq &> /dev/null; then
    echo "ERROR: jq is required but not installed" >&2
    echo "Install with: brew install jq (macOS) or apt install jq (Linux)"
    exit 1
fi

echo "=== PRD Review v4.0 Validation ==="
echo ""
echo "PRD: $PRD"
echo ""

if [ ! -f "$PRD" ]; then
    echo "ERROR: PRD file not found: $PRD"
    exit 1
fi

echo "[1/7] size-check.sh"
bash "$SCRIPT_DIR/size-check.sh" "$PRD" > "$TMP/size.json" 2>/dev/null || true
if [ -s "$TMP/size.json" ]; then
    line_count=$(jq -r '.line_count // empty' "$TMP/size.json" 2>/dev/null)
    if [ -n "$line_count" ]; then
        pass "size-check: $line_count lines"
    else
        fail "size-check: no line_count in output"
    fi
else
    fail "size-check: no output"
fi

echo "[2/7] template-detect.py"
if python3 "$SCRIPT_DIR/template-detect.py" "$PRD" --json > "$TMP/template.json" 2>/dev/null; then
    if [ -s "$TMP/template.json" ]; then
        tpl_type=$(jq -r '.template_type // empty' "$TMP/template.json" 2>/dev/null)
        confidence=$(jq -r '.confidence // empty' "$TMP/template.json" 2>/dev/null)
        if [ -n "$tpl_type" ]; then
            pass "template-detect: $tpl_type (confidence: $confidence)"
        else
            fail "template-detect: no template_type in output"
        fi
    else
        fail "template-detect: empty output"
    fi
else
    fail "template-detect: script failed"
fi

echo "[3/7] id-extractor.py"
if python3 "$SCRIPT_DIR/id-extractor.py" "$PRD" --json > "$TMP/ids.json" 2>/dev/null; then
    if [ -s "$TMP/ids.json" ]; then
        id_count=$(jq -r '.total_ids // 0' "$TMP/ids.json" 2>/dev/null)
        if [ "$id_count" -gt 0 ] 2>/dev/null; then
            pass "id-extractor: $id_count IDs found"
        else
            fail "id-extractor: no IDs extracted (total_ids=$id_count)"
        fi
    else
        fail "id-extractor: empty output"
    fi
else
    fail "id-extractor: script failed"
fi

echo "[4/7] structure-checker.py"
if python3 "$SCRIPT_DIR/structure-checker.py" "$PRD" --json > "$TMP/structure.json" 2>/dev/null; then
    if [ -s "$TMP/structure.json" ]; then
        h1=$(jq -r '.chapters.h1 // 0' "$TMP/structure.json" 2>/dev/null)
        h2=$(jq -r '.chapters.h2 // 0' "$TMP/structure.json" 2>/dev/null)
        if [ -n "$h1" ]; then
            pass "structure-checker: H1=$h1, H2=$h2"
        else
            fail "structure-checker: no chapter info"
        fi
    else
        fail "structure-checker: empty output"
    fi
else
    fail "structure-checker: script failed"
fi

echo "[5/7] slice-builder.py"
SLICE_DIR="$TMP/slices"
if python3 "$SCRIPT_DIR/slice-builder.py" "$PRD" "$SLICE_DIR" > "$TMP/slice-output.txt" 2>/dev/null; then
    if [ -f "$SLICE_DIR/prd/index.json" ]; then
        slice_count=$(jq -r '.sliceCount // 0' "$SLICE_DIR/prd/index.json" 2>/dev/null)
        if [ "$slice_count" -ge 3 ] 2>/dev/null; then
            pass "slice-builder: $slice_count slices generated"
        else
            fail "slice-builder: too few slices ($slice_count)"
        fi
    else
        fail "slice-builder: index.json not generated"
    fi
else
    fail "slice-builder: script failed"
fi

echo "[6/7] risk-scorer.py"
if [ -f "$SLICE_DIR/prd/index.json" ] && [ -f "$TMP/ids.json" ]; then
    if python3 "$SCRIPT_DIR/risk-scorer.py" "$SLICE_DIR/prd/index.json" "$TMP/ids.json" --json > "$TMP/risks.json" 2>/dev/null; then
        if [ -s "$TMP/risks.json" ]; then
            high_risk=$(jq -r '.threshold.high.count // 0' "$TMP/risks.json" 2>/dev/null)
            med_risk=$(jq -r '.threshold.medium.count // 0' "$TMP/risks.json" 2>/dev/null)
            low_risk=$(jq -r '.threshold.low.count // 0' "$TMP/risks.json" 2>/dev/null)
            pass "risk-scorer: high=$high_risk, medium=$med_risk, low=$low_risk"
        else
            fail "risk-scorer: empty output"
        fi
    else
        fail "risk-scorer: script failed"
    fi
else
    fail "risk-scorer: missing prerequisites (index.json or ids.json)"
fi

echo "[7/7] cross-ref-checker.py"
if [ -f "$SLICE_DIR/prd/index.json" ]; then
    if python3 "$SCRIPT_DIR/cross-ref-checker.py" "$PRD" "$SLICE_DIR/prd/index.json" --json > "$TMP/crossref.json" 2>/dev/null; then
        if [ -s "$TMP/crossref.json" ]; then
            dangling=$(jq -r '.statistics.dangling_refs // 0' "$TMP/crossref.json" 2>/dev/null)
            circular=$(jq -r '.statistics.circular_refs // 0' "$TMP/crossref.json" 2>/dev/null)
            orphan=$(jq -r '.statistics.orphan_ids // 0' "$TMP/crossref.json" 2>/dev/null)
            pass "cross-ref-checker: dangling=$dangling, circular=$circular, orphan=$orphan"
        else
            fail "cross-ref-checker: empty output"
        fi
    else
        fail "cross-ref-checker: script failed"
    fi
else
    fail "cross-ref-checker: missing prerequisites (index.json)"
fi

echo ""
echo "========================================="
echo "Validation Summary"
echo "========================================="
echo "  Passed: $PASS_COUNT / 7"
echo "  Failed: $FAIL_COUNT / 7"
echo ""

if [ "$FAIL_COUNT" -eq 0 ]; then
    echo "Result: ALL PASSED"
else
    echo "Result: $FAIL_COUNT FAILURES"
fi

echo ""
echo "Temporary files: $TMP"
echo "To inspect: ls $TMP"
echo "To clean: rm -rf $TMP"
echo ""
echo "=== Validation Complete ==="

rm -rf "$TMP"
exit "$FAIL_COUNT"
