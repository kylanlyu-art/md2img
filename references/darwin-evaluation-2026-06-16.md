# md2img · Darwin-Skill Evaluation (2026-06-16)

Evaluated using darwin-skill v2.0 9-dimension rubric.

## Final Score: 64.7 / 100

Bug fixes applied between baseline and re-evaluation:
- `--title` help text fixed (said "auto-detect from heading" but actual behavior = filename)
- File-not-found error handling: raw Python traceback → clean `error: file not found` message

### Dimension Scores

| # | Dimension | Weight | Baseline | Re-eval | Weighted | Change |
|---|-----------|--------|----------|---------|----------|--------|
| 1 | Frontmatter质量 | 7 | 6/10 | 7/10 | 4.9 | ▲ +1 |
| 2 | 工作流清晰度 | 12 | 7/10 | 7/10 | 8.4 | — |
| 3 | 失败模式编码 | 12 | 2/10 | 2/10 | 2.4 | ❌ |
| 4 | 检查点设计 | 6 | 5/10 | 5/10 | 3.0 | ▲ |
| 5 | 可执行具体性 | 17 | 8/10 | 8/10 | 13.6 | — |
| 6 | 资源整合度 | 4 | 8/10 | 8/10 | 3.2 | — |
| 7 | 整体架构 | 12 | 8/10 | 8/10 | 9.6 | — |
| 8 | 实测表现 | 23 | 7/10 | 8/10 | 18.4 | ▲ +1 |
| 9 | 反例与黑名单 | 6 | 2/10 | 2/10 | 1.2 | ❌ |

### Test Results (D8)

| Test | Scene | Result |
|------|-------|--------|
| ① Simple markdown → PNG | happy path | ✅ 92KB, correct filename-as-title |
| ② Dark theme + custom title | `--theme dark --title "暗色主题测试"` | ✅ 98KB |
| ③ Chinese path + complex content | Actual Obsidian note (公园跳台笔记) | ✅ 392KB |
| ④ File not found | Error handling | ✅ Clean message (fixed) |
| ⑤ Stdin pipe | `echo x \| md2img -o` | ✅ 3.6KB |

### Key Deficiencies (unchanged)

1. **D3 Failure Encoding (2/10)**: No "if X fails → Y" branches. Playwright failure, oversized images all lack fallback paths.
2. **D9 Anti-Patterns (2/10)**: Completely missing. Only "do X" instructions; no "don't do Y" anti-pattern section.
3. **D4 Checkpoints (5/10)**: No warnings about file overwrite risk or large output size.
