# 大文档审查协议 v2.0

v4.0 统一协议：取代 v3.1 的多阈值设计，使用**单一切片阈值 5000 行** + 功能切片算法。

详细协议参考：`functional-slice-protocol.md`、`routing-protocol.md` v2。

---

## 1. 协议概览

| 文档规模 | 协议 | Token | 语义质量 |
|----------|------|-------|---------|
| < 5000 行 | 标准流程 — 全文加载 + 1 Agent（v3.1 兼容） | ~30K | 100% |
| 5000-50000 行 | v4.0 切片 — 切片后全覆盖审查 | ~30K × 切片数 | ~95% |
| > 50000 行 / > 10MB | v4.0 切片 + 智能采样 | ~30K × 采样数 | 结构 100% + 语义 ~85% |

---

## 2. v4.0 脚本流水线（8 个脚本）

所有脚本零 LLM token 消耗，可处理 100MB+ 文档：

| 脚本 | 用途 | v4.0 状态 |
|------|------|---------|
| `size-check.sh` | 文档规模判定 | 保留 |
| `template-detect.py` v2 | 模板类型识别 | 重写（支持 enterprise） |
| `id-extractor.py` v2 | ID 提取（动态发现） | 重写（通用算法） |
| `structure-checker.py` v2 | 结构/章节检查 | 重写（模块层级理解） |
| `placeholder-counter.py` | 占位符统计 | 保留 |
| `slice-builder.py` | 功能切片生成 | **v4.0 新增** |
| `risk-scorer.py` v2 | 切片级风险评分 | 重写（切片维度） |
| `cross-ref-checker.py` | 跨切片引用图算法 | **v4.0 新增** |

### 执行顺序

```bash
PRD="<prd_path>"
OUT="<output_dir>"

# Step 0: 规模
scripts/size-check.sh "$PRD" > /tmp/size.json

# Step 0.5: 模板
python3 scripts/template-detect.py "$PRD" --json > /tmp/template.json

# Step 0.8: 切片（仅 >= 5000 行）
python3 scripts/slice-builder.py "$PRD" "$OUT"
python3 scripts/id-extractor.py "$PRD" --json > /tmp/ids.json
python3 scripts/structure-checker.py "$PRD" --json > /tmp/structure.json

# Step 0.85: 风险 + 引用
python3 scripts/risk-scorer.py "$OUT/prd/index.json" /tmp/ids.json /tmp/structure.json --json > /tmp/risk.json
python3 scripts/cross-ref-checker.py "$PRD" "$OUT/prd/index.json" --json > /tmp/crossref.json

# Step 0.855: 占位符
python3 scripts/placeholder-counter.py "$PRD" --json > /tmp/placeholder.json
```

---

## 3. 切片模式 vs v3.1 模式对比

| 维度 | v3.1 大文档处理 | v4.0 切片模式 |
|------|---------------|--------------|
| 上下文管理 | 全文加载（溢出）或分段采样 | 切片加载（2K-12K 行/切片，可控） |
| 采样策略 | 随机 5%~10% | 智能分层采样 ≥ 60% |
| 报告组织 | 按 19 条原则（16 文件） | 按切片 + 按原则（双维度，25+ 文件） |
| 问题定位 | "第 X 行有问题" | "{某切片/某模块}有问题" |
| 闭环验证 | 抽象 7×7 矩阵 | 具体 N×M（切片 × 业务域，加权） |

---

## 4. 边界情况处理

| 场景 | 处理策略 |
|------|---------|
| 文档 < 5000 行 | 不切片，使用 v3.1 标准流程 |
| 文档没有 H1 章节 | 按 H2 章节构建切片 |
| 单个模块 > 20000 行 | 按 H2 边界拆分为多个子切片 |
| 文档全是 H2/H3，无 H1 | 按连续 N 个 H2 分组构建切片 |
| slice-builder 运行失败 | 降级到 v3.1 标准流程，记录错误 |
| 切片后总切片数 > 15 | 自动合并相邻相似切片 |

---

## 5. 采样策略细节（> 50000 行启用）

### 5.1 三层采样

```
1. 域多样性保证（必须）：
   - 每种模块类型（overview / functional / integration / non_functional / appendix）
     至少选 1 个切片

2. 高风险切片全覆盖：
   - risk_score >= 50 → 全部审查

3. 中风险切片 50% 采样：
   - 20 <= risk_score < 50 → 抽取 50%

4. 低风险切片 20% 采样：
   - risk_score < 20 → 抽取 20%（至少 1 个）
```

### 5.2 覆盖率目标

- **总体覆盖率**：≥ 60%
- **关键模块覆盖率**：100%（高风险切片）
- **报告标注**：未采样的切片在报告中标注"未审查（低风险）"

---

## 6. 报告大小控制

| 模式 | 切片数 | 报告文件数 | 预计总大小 |
|------|-------|----------|----------|
| Mode A（无切片） | 0 | 16 + 附录 | 80-120 KB |
| Mode B（切片全覆盖） | 10 | 25 + 附录 | 200-350 KB |
| Mode B（切片 + 采样 60%） | 6/10 | 21 + 附录 | 150-250 KB |

超大报告处理：
- 单文件 > 50KB → 自动分页
- 附录数据 > 100KB → 提供摘要 + 完整数据引用

---

## 7. 性能预期

| 文档规模 | 流水线耗时 | 审查耗时 | 报告生成 |
|----------|----------|---------|---------|
| < 5000 行 | < 5s | ~5 min | ~2 min |
| 5000-50000 行 | < 30s | 切片数 × 5 min | ~10 min |
| > 50000 行 | < 60s | 采样数 × 5 min | ~15 min |

---

## 8. v4.0 新增特性一览

1. **统一切片阈值**：5000 行（替代 v3.1 的 2000/20000 双阈值）
2. **脚本流水线扩展**：4 个 → 8 个脚本
3. **切片级并行审查**：每个切片独立 Layer 1 + Layer 2
4. **Sub-agent 提示词**：`prompts/slice-reviewer-prompt.md`
5. **跨切片验证**：N×M 闭环矩阵 + 引用图算法
6. **智能采样**：域多样性 + 风险加权
7. **双维度报告**：切片级 + 原则级
