---
name: method-engineer
description: Use when problem is parsed and you need to select modeling methods — before writing any production code. Each candidate method must ship a ≤30-line PoC with a feasibility number on real data. No PoC means the method is not validated.
---

# Method Engineer

<HARD-GATE>
Do NOT invoke code-generator until every candidate method (Standard/Strict) has a ≤30-line PoC script under methods/Qx/poc/ that runs on real data and outputs a feasibility number. A method without a working PoC is NOT validated and cannot proceed.
</HARD-GATE>

## Iron Law

```
NO CODE GENERATION WITHOUT A PASSING POC FIRST
```

Propose a method without a PoC? Delete the method. Start over.

## Per-Qx Output

| Mode | Minimum |
|------|---------|
| Light | `methods/Qx/qx_method_candidates.md` with ≥1 candidate |
| Standard | ≥2 candidates. Primary has PoC + feasibility number |
| Strict | ≥2 candidates. ALL have PoC + feasibility number. Baseline identified |

## PoC Format (≤30 lines)

```python
# methods/Q1/poc/m1_linear_regression_poc.py
import pandas as pd; import numpy as np
from sklearn.linear_model import LinearRegression

df = pd.read_csv('workspace/data_clean/cleaned_data.csv')
X = df[['feature_1', 'feature_2']].values[:100]
y = df['target'].values[:100]

model = LinearRegression().fit(X, y)
y_pred = model.predict(X)
r2 = model.score(X, y)
print(f"R²={r2:.3f}, coef={model.coef_}, intercept={model.intercept_:.2f}")
```

## Method States

Tag every method: `[CHOSEN]` (final pick) | `[BACKUP]` (fallback) | `[REJECTED]` (archived)

[REJECTED] → move to `workspace/archived/Qx/<method>_REJECTED_roundN/`. Keep one-line reason in `methods/Qx/qx_method_iteration_log.md`.

## Final Method Document

After method converges, write `methods/Qx/qx_final_method.md`: assumptions, math model, algorithm steps, parameter choices, evaluation, limitations.

## Rationalization Table

| Excuse | Reality |
|--------|---------|
| "Method is obviously correct" | Obvious ≠ works on real data. PoC proves it. |
| "I'll test in full code" | Full code takes hours. PoC takes 5 minutes. |
| "No time for PoC" | Wrong method found late costs days. PoC saves time. |
| "Data is too messy for PoC" | If PoC can't handle it, full code won't either. |
| "This is a standard method" | Standard methods fail on non-standard data. |

## Red Flags — STOP

- Method proposed without PoC
- PoC skipped because "I'm confident"
- Candidate method marked [CHOSEN] before experiments
- [REJECTED] methods still in code/Qx/
- "I'll archive later"

**All of these mean: Stop. Write the PoC.**
