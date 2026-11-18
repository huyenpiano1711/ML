"""Probe 2: which of the answers' proposed fixes would actually work?"""
import numpy as np, pandas as pd, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from src.prediction.model_trainer import load_splits, fit_model, predict, app_view
from src.features.preprocessing import LUXURY, EXOTIC

train, val, test = load_splits()
def add_tier(d):
    d = d.copy()
    d["brand_tier"] = np.select([d["manufacturer"].isin(EXOTIC), d["manufacturer"].isin(LUXURY)],
                                ["exotic", "luxury"], default="mainstream")
    return d
train, val, test = add_tier(train), add_tier(val), add_tier(test)

y = val["price"].to_numpy(float)
SEG = [("<=60k", y <= 60000), (">60k", y > 60000)]

pipe, _ = fit_model(train, "hgb", augment_frac=0.5)
pv = predict(pipe, app_view(val))
print("=== BASELINE (single HGB log, app path) ===")
for l, m in SEG:
    e = np.abs(y[m] - pv[m]); print(f"  {l:6s} n={m.sum():6d} MAE={e.mean():8.0f} MAPE={(e/y[m]).mean()*100:6.2f}%")

# --------- attempt 1: separately trained HGB for high price, routed by a first-stage prediction
print("\n=== ATTEMPT 1: two-stage (common pred -> route -> specialist HGB on >40k) ===")
tr_hi = train[train["price"] > 40000]
print("  train >40k n =", len(tr_hi))
pipe_hi, _ = fit_model(tr_hi, "hgb", augment_frac=0.5)
pr_hi = predict(pipe_hi, app_view(val))
route = pv > 40000
mix = np.where(route, pr_hi, pv)
e = np.abs(y - mix); print(f"  overall MAE={e.mean():.0f} (base {np.abs(y-pv).mean():.0f})")
for l, m in SEG:
    ee = np.abs(y[m] - mix[m]); print(f"  {l:6s} n={m.sum():6d} MAE={ee.mean():8.0f} MAPE={(ee/y[m]).mean()*100:6.2f}%")

# --------- attempt 2: global multiplicative recalibration for high segment (cheap, safe)
print("\n=== ATTEMPT 2: global scale correction on routed high segment ===")
for c in [1.05, 1.10, 1.15, 1.20, 1.25]:
    mix2 = np.where(pv > 40000, pv * c, pv)
    e2 = np.abs(y - mix2)
    hi = np.abs(y[y > 60000] - mix2[y > 60000]).mean()
    lo = np.abs(y[y <= 60000] - mix2[y <= 60000]).mean()
    print(f"  c={c:.2f} overall={e2.mean():7.0f}  <=60k MAE={lo:7.0f}  >60k MAE={hi:7.0f}")

# --------- attempt 3: quantile (median) loss
print("\n=== ATTEMPT 3: quantile loss (median) instead of squared error ===")
from sklearn.ensemble import HistGradientBoostingRegressor
from src.prediction.model_trainer import build_pipeline, mask_optional
for q in [None, 0.5]:
    p3 = build_pipeline("hgb", None, log_target=True) if q is None else None
    if q is None:
        pr3 = pv
        tag = "L2 (baseline)"
    else:
        # rebuild with quantile loss & log target
        import sklearn.pipeline as skp
        from src.prediction.model_trainer import clean_params
        from src.features.preprocessing import FeatureEngineer, GroupModeImputer, PRICE_MODEL_NUMERIC, PRICE_MODEL_CATEGORICAL, PRICE_MODEL_HIGH_CARD
        from sklearn.compose import ColumnTransformer
        from sklearn.preprocessing import OrdinalEncoder
        from sklearn.pipeline import Pipeline
        from sklearn.compose import TransformedTargetRegressor
        cat = PRICE_MODEL_CATEGORICAL; high = PRICE_MODEL_HIGH_CARD
        enc = OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1,
                             encoded_missing_value=-1, max_categories=250)
        prep = ColumnTransformer([("cat", enc, cat + high), ("num", "passthrough", PRICE_MODEL_NUMERIC)])
        reg = HistGradientBoostingRegressor(loss="quantile", quantile=q, categorical_features=list(range(len(cat+high))),
                                            random_state=42, learning_rate=0.08, max_iter=600,
                                            max_leaf_nodes=80, min_samples_leaf=25, l2_regularization=0.5)
        pp = Pipeline([("feature_eng", FeatureEngineer()), ("group_imputer", GroupModeImputer(cols=["drive","cylinders","type","fuel","transmission"])),
                       ("prep", prep), ("reg", reg)])
        pp = TransformedTargetRegressor(regressor=pp, func=np.log1p, inverse_func=np.expm1)
        d = mask_optional(train, 0.5)
        pp.fit(d[["manufacturer","model_base","year","type","odometer","condition","fuel","transmission","drive","cylinders","paint_color","title_status","state"]], d["price"].to_numpy(float))
        pr3 = np.maximum(100.0, pp.predict(app_view(val)[["manufacturer","model_base","year","type","odometer","condition","fuel","transmission","drive","cylinders","paint_color","title_status","state"]]))
        tag = "quantile q=0.5"
    e3 = np.abs(y - pr3)
    hi = np.abs(y[y>60000]-pr3[y>60000]).mean(); lo = np.abs(y[y<=60000]-pr3[y<=60000]).mean()
    print(f"  {tag:18s} overall={e3.mean():7.0f}  <=60k={lo:7.0f}  >60k={hi:7.0f}  MAPE={(e3/y).mean()*100:5.2f}%")
