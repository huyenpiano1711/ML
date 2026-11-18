"""Probe 3: per-segment interval coverage — does the CQR proposal address a real gap?"""
import numpy as np, pandas as pd, sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.prediction.model_trainer import load_splits, fit_model, predict, app_view, fit_interval, apply_interval

train, val, test = load_splits()
pipe, _ = fit_model(train, "hgb", augment_frac=0.5)
y_val = val["price"].to_numpy(float); p_val = predict(pipe, app_view(val))
table = fit_interval(y_val, p_val)      # this is what the app ships

y_te = test["price"].to_numpy(float); p_te = predict(pipe, app_view(test))
lo_hi = np.array([apply_interval(p, table) for p in p_te])
inside = (y_te >= lo_hi[:, 0]) & (y_te <= lo_hi[:, 1])
width = lo_hi[:, 1] - lo_hi[:, 0]

print("OVERALL test coverage: %.2f%%  median width %.0f" % (inside.mean()*100, np.median(width)))
edges = [0, 5000, 10000, 20000, 35000, 60000, 1e9]
labs = ["<5k", "5-10k", "10-20k", "20-35k", "35-60k", ">60k"]
rows = []
for i, l in enumerate(labs):
    m = (y_te >= edges[i]) & (y_te < edges[i+1])
    rows.append({"seg": l, "n": int(m.sum()),
                 "coverage%": round(inside[m].mean()*100, 1),
                 "median_width": int(np.median(width[m])),
                 "width/price_%": round(float(np.median(width[m]/y_te[m]))*100, 1)})
print(pd.DataFrame(rows).to_string(index=False))

# also by predicted-price bin (which is what the interval table actually bins on)
print("\nby PREDICTED price bin:")
bins = np.searchsorted(np.quantile(p_te, np.linspace(0, 1, 6)[1:-1]), p_te, side="right")
for b in range(5):
    m = bins == b
    print(f"  bin{b} n={m.sum():6d} coverage={inside[m].mean()*100:5.1f}%  "
          f"median_width={np.median(width[m]):7.0f}  pred_range={p_te[m].min():.0f}-{p_te[m].max():.0f}")
