"""Probe 4: thêm 9 cờ từ khóa mô tả về đặc điểm xe vào mô hình giá (đề xuất Câu 2)."""
import numpy as np, pandas as pd, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import src.prediction.model_trainer as mt
import src.features.preprocessing as pp
KW = ["kw_one_owner","kw_clean_history","kw_needs_work","kw_new_tires","kw_leather",
      "kw_sunroof","kw_navigation","kw_backup_camera","kw_lifted"]
train, val, test = mt.load_splits()
full = pd.read_pickle(mt.DATA_FILE)[["id"] + KW]
for c in KW: full[c] = pd.to_numeric(full[c], errors="coerce").astype(float)
add = lambda d: d.merge(full, on="id", how="left")
train, val = add(train), add(val)
y = val["price"].to_numpy(float)
def seg(pred, tag):
    e = np.abs(y - pred)
    print(f"{tag:42s} MAE={e.mean():6.0f}  MAPE={(e/y).mean()*100:5.2f}%")
base, _ = mt.fit_model(train, "hgb", augment_frac=0.5)
seg(mt.predict(base, mt.app_view(val)), "Baseline (13 ô hiện tại)")
# mở rộng pipeline: thêm cờ vào cột đầu vào và cột số
mt.RAW_INPUT_COLS = mt.RAW_INPUT_COLS + KW
mt.PRICE_MODEL_NUMERIC = pp.PRICE_MODEL_NUMERIC + KW
rng = np.random.default_rng(42)
tr = train.copy(); m = rng.random(len(tr)) < 0.5; tr.loc[m, KW] = np.nan   # che 50%: người dùng không tick
pipe, _ = mt.fit_model(tr, "hgb", augment_frac=0.5)
seg(mt.predict(pipe, mt.app_view(val)), "+9 cờ, người dùng khai báo đủ")
v2 = val.copy(); v2[KW] = np.nan
seg(mt.predict(pipe, mt.app_view(v2)), "+9 cờ, người dùng không tick ô nào")
nw = val["kw_needs_work"] == 1
for tag, p in [("baseline", mt.predict(base, mt.app_view(val))), ("+9 cờ", mt.predict(pipe, mt.app_view(val)))]:
    print(f"  Xe 'cần sửa' (n={nw.sum()}): MAE {tag} = {np.abs(y[nw]-p[nw]).mean():.0f}")
