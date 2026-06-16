---
name: figure-engineer
description: Use when results are frozen and you need publication-quality figures for the paper. Every Type 3 figure must pass render_check (no text overlap, no out-of-canvas text, font ≥6.5pt) before it enters the paper.
---

# Figure Engineer

Plan, generate, and validate figures. Use Figure Contract + semantic palette.

<HARD-GATE>
Do NOT let any figure enter the paper as Type 3 until it passes `render_check_and_log()`: no text overlap, no text out of canvas, no font <6.5pt.
</HARD-GATE>

## Figure Types

| Type | Use | In paper? | Quality bar |
|------|-----|-----------|-------------|
| 1 诊断图 | Internal debugging | No | None |
| 2 对比图 | Method comparison | Maybe | Basic |
| 3 论文图 | Core results | **Yes** | **render_check passed** |
| 4 附录图 | Supplementary | Appendix | Publication |

## Figure Contract

Before generating any Type 3 figure, define: id, title, subpanels, axes labels, data source, color scheme, output paths.

## Standards

- Width: 89mm (single) / 183mm (full). Font: Arial, ≥6.5pt. No gridlines. Ticks inward.
- Colors: use semantic palette (`references/figure-contract/semantic_palette.md`).
- Output: SVG (editable vector) + PNG (≥300 DPI).

## Render Check

```python
checks = {
    'text_overlap': False,   # → BLOCKING
    'text_in_canvas': False, # → BLOCKING
    'min_font_size': False,  # → BLOCKING if <6.5pt
}
# All must be True for Type 3
```

**REQUIRED SUB-SKILL:** Use `references/figure-contract/figure_standards.md` for full specifications.
