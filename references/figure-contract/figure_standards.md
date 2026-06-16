# 图表标准 — Figure Standards

数学建模论文图表应符合 SCI/Nature 级别的学术出版标准。

## 尺寸规范

| 类型 | 宽度 | 高度 | 适用场景 |
|------|------|------|---------|
| 单栏 | 89 mm | 60-80 mm | 简单的单图 |
| 1.5栏 | 130 mm | 70-90 mm | 中等复杂度 |
| 双栏（全宽） | 183 mm | 80-120 mm | 复杂多面板图 |

## 字体规范

| 元素 | 字体 | 字号 | 字重 |
|------|------|------|------|
| 图标题 | Arial / Helvetica | 9-10 pt | Bold |
| 轴标签 | Arial / Helvetica | 7-8 pt | Regular |
| 刻度数字 | Arial / Helvetica | 6.5-7 pt | Regular |
| 图例 | Arial / Helvetica | 6.5-7 pt | Regular |
| 面板标签 (a)(b)(c) | Arial / Helvetica | 9 pt | Bold |
| 图上标注 | Arial / Helvetica | 6.5 pt min | Regular |

**关键规则**：字号绝对不低于 6.5pt——否则打印后无法阅读。

## 坐标轴规范

```
✅ 刻度线朝内 (xtick.direction='in')
✅ 无网格线 或 极淡灰色 (alpha=0.15)
✅ 轴标签包含单位 — "时间 (天)" 而非 "时间"
✅ 科学计数法用于大数/小数 — 10³ 而非 1000
✅ 轴范围留 5-10% 余白 — 数据不贴轴边界
```

## 图例规范

```
✅ 置于图内空白处（不遮挡数据）
✅ 优先右上角或左上角
✅ 边框可选（通常不需要）
✅ 顺序与数据出现顺序一致
```

## 输出格式

| 格式 | 用途 | 要求 |
|------|------|------|
| SVG | 可编辑矢量图（论文排版用） | 所有 Type 3/4 图必须输出 |
| PNG | 高分辨率位图 | ≥300 DPI |
| PDF | LaTeX 用户可选 | 矢量格式 |

**双格式输出**：每张图同时输出 SVG + PNG。

## Render Check

每张 Type 3 图在交付前必须通过以下检查：

| 检查项 | 方法 | 阻塞级别 |
|--------|------|---------|
| 无文字重叠 | bounding box 检测 | **BLOCKING** |
| 文字不出界 | canvas 边界检查 | **BLOCKING** |
| 字号 ≥ 6.5pt | 字体大小检查 | **BLOCKING** |
| 坐标轴有标签 | 检查 label 非空 | WARNING |
| 有图例（多系列时） | 检查 legend 存在 | WARNING |

## 常见 Figure 类型模板

### 1. Line Chart (Trend / Fit)

```python
fig, ax = plt.subplots(figsize=(3.5, 2.5))  # 89mm ≈ 3.5in
ax.plot(x, y_observed, 'o', color='#2C3E50', markersize=3, label='Observed')
ax.plot(x, y_fitted, '-', color='#3498DB', linewidth=1.2, label='Fitted')
ax.set_xlabel('Time (days)', fontsize=8)
ax.set_ylabel('Output (units)', fontsize=8)
ax.legend(fontsize=7, frameon=False)
ax.tick_params(direction='in', labelsize=7)
```

### 2. Bar Chart (Comparison)

```python
fig, ax = plt.subplots(figsize=(3.5, 2.5))
colors = ['#3498DB', '#E67E22', '#27AE60', '#E74C3C']
ax.bar(x, height, color=colors, width=0.6, edgecolor='white')
```

### 3. Scatter Plot (Correlation)

```python
fig, ax = plt.subplots(figsize=(3.5, 3.5))  # 正方形
ax.scatter(x, y, c='#3498DB', s=20, alpha=0.6, edgecolors='none')
```

### 4. Heatmap

```python
fig, ax = plt.subplots(figsize=(4, 3))
im = ax.imshow(data, cmap='RdBu_r', aspect='auto')
cbar = plt.colorbar(im, ax=ax, shrink=0.8)
```

### 5. Multi-Panel Figure

```python
fig, axes = plt.subplots(2, 2, figsize=(7.2, 5.5))  # 183mm ≈ 7.2in
for i, ax in enumerate(axes.flat):
    ax.text(-0.1, 1.05, f'({chr(97+i)})', transform=ax.transAxes, fontsize=9, fontweight='bold')
```

## 配色检查清单

- [ ] 红绿色盲能否区分？（用蓝色代替绿色与红色对比）
- [ ] 打印后黑白是否可区分？（明度有梯度差异）
- [ ] 同一语义在全文图中颜色是否一致？
- [ ] 网格线是否已去除或极淡？
