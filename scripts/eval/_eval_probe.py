"""Probe: test the claims in TraLoiCauHoi_AutoWise_Nhom5.docx against the real data/pipeline."""
import numpy as np, pandas as pd, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.prediction import model_trainer as mt
from src.prediction.model_trainer import RAW_INPUT_COLS, load_splits, fit_model, predict, app_view

train, val, test = load_splits()
print("train/val/test:", len(train), len(val), len(test))

pipe, sec = fit_model(train, "hgb", augment_frac=0.5)
print(f"fit {sec:.1f}s")

def seg_stats(df, pred, label):
    y = df["price"].to_numpy(float)
    err = np.abs(y - pred)
    res = y - pred
    out = []
    labs = ["<5k", "5-10k", "10-20k", "20-35k", "35-60k", ">60k"]
    edges = [0, 5000, 10000, 20000, 35000, 60000, 1e9]
    for i, l in enumerate(labs):
        m = (y >= edges[i]) & (y < edges[i+1])
        if m.sum() == 0:
            continue
        out.append({"seg": l, "n": int(m.sum()), "MAE": round(err[m].mean(), 0),
                    "MAPE%": round((err[m]/y[m]).mean()*100, 1),
                    "med_resid": round(np.median(res[m]), 0),
                    "underpred%": round((res[m] > 0).mean()*100, 1)})
    print(f"\n--- {label} ---")
    print(pd.DataFrame(out).to_string(index=False))
    print(f"overall MAE={err.mean():.0f}  MAPE={ (err/y).mean()*100:.2f}%")

pv = predict(pipe, app_view(val))
seg_stats(val, pv, "BASE HGB log (app path) on val")

from src.features.preprocessing import LUXURY, EXOTIC
def add_tier(d):
    d = d.copy()
    d["brand_tier"] = np.select([d["manufacturer"].isin(EXOTIC), d["manufacturer"].isin(LUXURY)],
                                ["exotic", "luxury"], default="mainstream")
    return d
val = add_tier(val); train = add_tier(train); test = add_tier(test)

# ---- Claim 1: is the >60k error really about "missing trim"? Check what >60k actually is
v = val.copy(); v["pred"] = pv
hi = v[v["price"] > 60000]
print("\n>60k composition by brand_tier:")
print(hi["brand_tier"].value_counts().to_string())
print(">60k is truck/pickup share:",
      round(hi["type"].isin(["truck", "pickup"]).mean()*100, 1), "%")
print("luxury+exotic share of >60k:", round((hi["brand_tier"] != "mainstream").mean()*100, 1), "%")
print("MAE for truck/pickup >60k:", round(np.abs(hi.loc[hi['type'].isin(['truck','pickup']), 'price'] - hi.loc[hi['type'].isin(['truck','pickup']), 'pred']).mean(), 0))
lux = hi[hi["brand_tier"] != "mainstream"]
print("MAE for luxury/exotic >60k:", round(np.abs(lux["price"] - lux["pred"]).mean(), 0), " n=", len(lux))

# ---- Claim 2: per-segment models by brand_tier (the answer's direction 1)
from sklearn.ensemble import HistGradientBoostingRegressor
from src.prediction.model_trainer import build_pipeline
res = {}
for tier in ["mainstream", "luxury", "exotic"]:
    tr = train[train["brand_tier"] == tier]
    va = val[val["brand_tier"] == tier]
    if len(tr) < 500 or len(va) < 50:
        print(f"skip tier {tier}: train={len(tr)} val={len(va)}")
        continue
    p2, _ = fit_model(tr, "hgb", augment_frac=0.5)
    pr = predict(p2, app_view(va))
    mae = np.abs(va["price"].to_numpy(float) - pr).mean()
    res[tier] = (len(tr), len(va), round(mae, 0))
print("\nPer-tier models (train n, val n, MAE):", res)
base_by_tier = {}
for tier in res:
    va = val[val["brand_tier"] == tier]
    pr = predict(pipe, app_view(va))
    base_by_tier[tier] = round(np.abs(va["price"].to_numpy(float) - pr).mean(), 0)
print("Base model MAE by same tier:", base_by_tier)
