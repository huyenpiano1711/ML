# Bàn giao dữ liệu – data-v3

Bản dữ liệu dùng chung cho các phần dự đoán giá, gợi ý xe và giao diện, khớp với code trên `main` từ PR #11
(chia tập theo nhóm xe, lọc ngoại lai sau khi chia). Tải ở mục **Releases** của repo, giải nén tại thư mục gốc repo
theo hướng dẫn trong `README.md`.

## Release nào chứa file nào

| Release | File | Ghi chú |
|---|---|---|
| `data-v3` | `autowise_data_processed.zip` | **Bản dùng hiện tại**: `vehicles_clean` và `vehicles_filled`, 201.434 dòng |
| `data-v3` | `recommendation_catalog.pkl` | Danh mục gợi ý 184.790 xe, đặt vào `data/processed/` |
| `data_v1_on_publish` | `vehicles_raw.zip`, `autowise_data_interim.zip` | Dữ liệu gốc và dữ liệu trung gian, không đổi |
| `data_v1_on_publish` | `car_images_unique_part1..3.zip` | 6.842 ảnh, không đổi |
| `data_v1_on_publish` | `autowise_data_processed.zip` | **Bản cũ, không dùng nữa** (198.514 dòng, đã bị bước G1 cũ lọc trên toàn bộ dữ liệu) |
| `data-v2` | `recommendation_catalog.pkl` | **Bản cũ, không dùng nữa** (26/10/2026) |

File chia tập `data/splits/*_ids.csv` trên `main` tạo từ bản 201.434 dòng. Dùng `autowise_data_processed.zip` của
`data_v1_on_publish` sẽ thiếu 2.920 tin có trong các file chia tập, nên không chạy lại ra đúng mô hình và số liệu.

## Các file

| File | Kích thước | Mô tả |
|---|---|---|
| `data/raw/vehicles.csv` | 426.880 × 26 | Dữ liệu gốc Craigslist (Kaggle) |
| `data/interim/desc_features.csv` | 426.880 × 16 | `id` + 15 đặc trưng từ cột mô tả (`desc_*`, 12 cờ `kw_*`) |
| `data/interim/vins_to_decode.csv` | 96.267 dòng | VIN hợp lệ đã gửi tra cứu |
| `data/interim/vin_decoded.csv` | 96.267 dòng | Kết quả giải mã VIN từ API NHTSA vPIC |
| `data/processed/vehicles_clean.pkl` / `.csv` | 201.434 × 48 | Dữ liệu sau 15 bước làm sạch, kèm 29 đặc trưng mới |
| `data/processed/vehicles_filled.pkl` / `.csv` | 201.434 × 65 | **Dữ liệu dùng cho mô hình**: dữ liệu sạch + 5 cột thông số đã điền + đặc trưng từ VIN |
| `data/processed/recommendation_catalog.pkl` | 184.790 xe | Danh mục cho phần gợi ý (C01), ảnh đã khớp với `assets/car_images_unique/` |
| `assets/car_images_unique/` | 6.842 ảnh | Ảnh minh họa theo khóa `hang_dong_nam.jpg` (ví dụ `ford_f150_2015.jpg`). 269 ảnh sai nội dung được liệt kê ở `assets/removed_images.csv`; danh mục gợi ý không dùng các ảnh này, có thể xóa khỏi máy |

Khóa chính của mọi bảng là `id` (mã tin đăng, `int64`). Nên đọc file `.pkl` vì giữ đúng kiểu dữ liệu và nhanh hơn `.csv`.

## Cột chính trong `vehicles_filled.pkl`

- **Mục tiêu:** `price` (USD, 1.000–150.000), `log_price` = log(1 + price).
- **Thông tin xe:** `manufacturer`, `model_base`, `make_model`, `year`, `car_age`, `odometer`, `condition`, `title_status`, `paint_color`, `state`, `seller_type`.
- **Thông số đã điền:** `drive_filled`, `cylinders_filled`, `type_filled`, `fuel_filled`, `transmission_filled`. Giá trị gốc vẫn ở cột không có hậu tố; nguồn của giá trị điền ở cột `*_source`: `listing`, `vin`, `group` hoặc `unknown`.
- **Từ VIN** (chỉ có ở 48% số tin): `vin_trim`, `vin_displacement_l`, `vin_engine_hp`, `vin_doors`, `vin_decoded`.

Mô tả đầy đủ từng cột: `reports/data_dictionary.csv`.

## Chia tập (`data/splits/`, đã có trên git)

| Tập | Số dòng | Dùng cho |
|---|---|---|
| train | 141.828 | Huấn luyện; đã loại 2.052 tin ngoại lai giá (ngưỡng học trên chính train) |
| val | 28.777 | So sánh mô hình, chỉnh tham số, tính khoảng giá 80% |
| test | 28.777 | Đánh giá cuối, chỉ dùng một lần |

- Các tin cùng hãng + dòng + năm + số dặm (gần như chắc chắn là một xe đăng lại) luôn nằm chung một tập: 0 xe test có bản trùng trong train.
- Ngoại lai giá chỉ bị loại khỏi train. 442 tin ở val và 498 tin ở test vượt ngưỡng được giữ lại, chỉ đánh dấu ở cột `is_outlier` của `reports/eval_outlier_flags.csv`.
- Chi tiết: `scripts/12_split_data.py`, `reports/split_summary.csv`.

## Lưu ý khi dùng

- **Rò rỉ dữ liệu:** cột `*_filled` có nguồn `group` được tính trên toàn bộ dữ liệu. Khi huấn luyện, dùng `GroupModeImputer` (`src/features`) fit trên tập train, như trong `src/prediction/model_trainer.py`.
- **Bước G1** (ngoại lai giá theo hãng + dòng + năm) không còn nằm trong `03_preprocess.py`; bước này chạy trong `12_split_data.py`, sau khi chia tập: ngưỡng học trên train và chỉ loại 2.052 tin khỏi train; val/test giữ nguyên.
- `condition` và `paint_color` còn khoảng 38% và 28% `unknown`; nhóm chủ đích không điền hai cột này.
- Giá là giá niêm yết tại Mỹ năm 2021, không phải giá giao dịch.
- Ảnh là ảnh minh họa dòng xe từ Wikimedia Commons, không phải ảnh thật của từng tin; nhiều ảnh không đúng đời xe. Khi hiển thị, ghi "ảnh minh họa" kèm tác giả và giấy phép.

## Tạo lại từ dữ liệu gốc

Bản `data-v3` được tạo bằng code trên `main` (commit `820157c`) từ `vehicles_raw.zip` và `autowise_data_interim.zip`:

```
cd scripts
python 03_preprocess.py      # 426.880 -> 201.434 dòng
python 08_fill_specs.py      # -> vehicles_filled.pkl
python 12_split_data.py      # cho ra đúng các file data/splits/*_ids.csv đang có trên git
cd ..
python -m src.recommendation.build_catalog   # -> recommendation_catalog.pkl, 184.790 xe
```

Kiểm tra lại: với bản này, mô hình `models/price_prediction/final_pipeline.joblib` cho đúng số liệu trong
`metrics.json` (MAE test 2.498,46 USD, R² 0,8647; theo đường của ứng dụng 2.638,88 USD).

## Kiểm tra toàn vẹn (SHA-256)

Bản `data-v3`:

```
94b1923bea72b48692180d2122382e65f036e3a1a0c814de70da9656707d4336  autowise_data_processed.zip
3505590d73ff47a83848c8828314b75d5e2e5dcce2689a875430c69b149d359b  recommendation_catalog.pkl
```

Bản `data_v1_on_publish` (các file vẫn dùng):

```
94eb41fd17540876b1bb24745a01486818b42628c8d5f921dd4f6a9dce4cfb82  autowise_data_interim.zip
7c56d482520443d789d0e0388538a50e6ae5399a39952e3dedf1ee2ba742c6a1  car_images_unique_part1.zip
f8831f8e2dff3804d60703e73b88d4e2d87e8e53fb7297f0658f795dd81b6d5c  car_images_unique_part2.zip
f61e464390a5a9cfc22d6c0e47463341abb4cc9eece323a27f2ac15cb496d12f  car_images_unique_part3.zip
d3370a19e160117d95e279d6f601626a0aed80f42af7a97ef6db22434ac504c3  vehicles_raw.zip
```
