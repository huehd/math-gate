# 语义调色板 — Semantic Palette

数学建模论文图表应使用**语义一致**的颜色体系，而非 Excel 默认配色。

## 核心原则

1. **颜色有含义** — 红色=negative/danger，绿色=positive/normal，不混用
2. **色盲友好** — 避免红绿对比（最常见的色盲类型）
3. **灰度可区分** — 打印后不同颜色应有不同的明度

## 标准语义映射

| 语义 | 颜色名 | Hex | RGB | 使用场景 |
|------|--------|-----|-----|---------|
| Negative / Danger / Failure | Red | `#E74C3C` | (231,76,60) | Degradation curves, fault points, threshold violations |
| Alert / Warning | Orange | `#F39C12` | (243,156,18) | Warning lines, caution zones |
| Normal / Safe / Baseline | Green | `#2ECC71` | (46,204,113) | Normal state, control group, baseline |
| Estimate / Model fit | Blue | `#3498DB` | (52,152,219) | Model curves, estimated values |
| Prediction / Future | Purple | `#9B59B6` | (155,89,182) | Predicted values, confidence intervals |
| Threshold / Boundary | Grey dashed | `#7F8C8D` | (127,140,141) | Threshold lines, phase boundaries |
| Observed / Data | Black | `#2C3E50` | (44,62,80) | Data points, scatter markers |
| Method A | Blue | `#3498DB` | — | Multi-method comparison |
| Method B | Orange | `#E67E22` | — | Multi-method comparison |
| Method C | Green | `#27AE60` | — | Multi-method comparison |
| Method D | Red | `#E74C3C` | — | Multi-method comparison |
| Baseline | Black dashed | `#2C3E50` | — | Baseline comparison |

## 多方法对比调色板（色盲友好）

来自 [ColorBrewer](https://colorbrewer2.org/) 的 Set1 / Dark2：

```
#3498DB 蓝    #E67E22 橙    #27AE60 绿    #E74C3C 红
#8E44AD 紫    #F1C40F 黄    #1ABC9C 青    #E91E63 粉
```

## 使用方式

```python
# matplotlib 配置
import matplotlib.pyplot as plt

SEMANTIC_COLORS = {
    'negative': '#E74C3C',    # failure, danger, degradation
    'warning': '#F39C12',
    'positive': '#2ECC71',    # normal, safe, baseline
    'estimate': '#3498DB',
    'prediction': '#9B59B6',
    'threshold': '#7F8C8D',
    'observed': '#2C3E50',
}

# 设置默认样式
plt.rcParams.update({
    'font.family': 'Arial',
    'font.size': 8,
    'axes.linewidth': 0.8,
    'axes.grid': False,  # 无网格线优先
    'xtick.direction': 'in',
    'ytick.direction': 'in',
})
```

## 常见错误

- ❌ 用红+绿表示"好 vs 坏"——红绿色盲看不到差异
- ❌ 用 Excel 默认的亮蓝、亮橙、灰色——太刺眼
- ❌ 同一语义在不同图中用不同颜色——破坏一致性
- ✅ 红+蓝（色盲友好）或红+灰
- ✅ 语义一致的颜色体系
