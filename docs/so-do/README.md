# Sơ đồ AutoWise AI – bản vẽ lại trên draw.io và bpmn.io

- `drawio/` – mở bằng https://app.diagrams.net hoặc draw.io Desktop.
  - `AutoWise_UseCase.drawio` – 9 tab: 0. Tổng quan · 1. Nhóm tài khoản (UC01–UC05) · 2. Nhóm tư vấn xe (UC06–UC10) · 3. Nhóm quản trị (UC11–UC17) · 4. UC02 Đăng nhập và bảo mật · 5. UC06 Ước tính giá và tìm xe · 6. UC12 Quản lý người dùng · 7. UC13–UC14 Mô hình giá · 8. UC16 Phân khúc K-Means
  - `AutoWise_DFD.drawio` – 2 tab: DFD mức 0, DFD mức 1 (ký pháp Gane–Sarson)
  - `AutoWise_ERD.drawio`, `AutoWise_KienTruc.drawio`, `AutoWise_KienTrucBackend.drawio`, `AutoWise_QuyTrinhNghienCuu.drawio`, `AutoWise_TuanTu_UC06.drawio`
- `bpmn/` – 13 quy trình BPMN 2.0, mở bằng https://demo.bpmn.io (kéo thả file) hoặc Camunda Modeler.
- `hinh-anh/` – ảnh PNG (x2) của từng sơ đồ / từng tab, cùng tên để chèn vào báo cáo.

## Đối chiếu với hình trong ML_Draft.docx (số hình theo bản cũ)

| Hình hiện tại | File mới |
|---|---|
| 3.1 Quy trình nghiên cứu | drawio/AutoWise_QuyTrinhNghienCuu.drawio |
| 3.2 Kiến trúc Backend | drawio/AutoWise_KienTrucBackend.drawio |
| 3.11 Use case | drawio/AutoWise_UseCase.drawio (tab 0; các tab còn lại là bổ sung) |
| 3.12 BPMN Đăng nhập và phân quyền | bpmn/AW_BPMN02_DangNhapPhanQuyen.bpmn |
| 3.13 BPMN Ước tính giá và tìm xe | bpmn/AW_BPMN04_UocTinhGiaTimXe.bpmn |
| 3.14 BPMN Huấn luyện lại và triển khai mô hình | bpmn/AW_BPMN09_HuanLuyenTrienKhaiMoHinh.bpmn |
| 3.15 – 3.16 DFD mức 0, mức 1 | drawio/AutoWise_DFD.drawio |
| 3.17 ERD | drawio/AutoWise_ERD.drawio |
| 3.18 Kiến trúc phân lớp | drawio/AutoWise_KienTruc.drawio |
| 3.19 Sơ đồ tuần tự UC06 | drawio/AutoWise_TuanTu_UC06.drawio |
| (mới) BPMN 01, 03, 05–08, 10–13 | đăng ký; hồ sơ/đổi mật khẩu/đăng xuất; chi tiết–lưu–so sánh; lịch sử; xuất PDF; quản lý người dùng; dashboard; khám phá dữ liệu; nhật ký; K-Means |

## Kiểm tra đã chạy
- BPMN: bpmnlint (bộ luật recommended của bpmn.io) – 0 lỗi, 0 cảnh báo; không đường nào cắt nhau hoặc đi xuyên hình.
- Use case, DFD, ERD, quy trình nghiên cứu, kiến trúc Backend: 0 đường cắt nhau, 0 đường xuyên hình. Kiến trúc phân lớp có 1 chỗ giao nhau, vẽ bằng nét nhảy (cầu vồng).

## Điểm chỉnh so với hình cũ để đúng ký pháp – nhóm nên sửa câu tương ứng trong mục 3.6.2
- Bỏ «include» UC06 → UC02 và UC08 → UC07: "đã đăng nhập" và "đã có xe đã lưu" là điều kiện trước (đã ghi trong đặc tả), không phải hành vi được gọi mỗi lần, nên vẽ «include» là sai nghĩa UML. UC07 «extend» cả UC06 và UC08 (nút DETAILS), UC10 «extend» cả UC06 và UC09.
- Quản trị viên kế thừa (generalization) Người dùng thay vì nối lại từng UC chung.
- BPMN Ước tính giá: cổng song song (+) sau khi có kết quả đổi thành cổng XOR "Thao tác tiếp?", vì người dùng chọn một thao tác chứ không làm đồng thời.
- Mọi BPMN có cổng XOR gộp trước task có từ 2 luồng vào; kho dữ liệu vẽ bằng Data Store gắn association nét chấm.
- Hình 3.1 cập nhật số liệu theo nội dung hiện tại (15 bước làm sạch, 201.434 tin × 65 cột, danh mục 184.790 xe, 301 test) thay cho số cũ trong hình (16 bước, 198.514 tin, 191.196 xe).
- Hình 3.2 cập nhật theo mục 3.6.1 (VehicleInput, AnalysisResult, 4 service, feature_schema.json), bỏ ghi chú "hiện trạng: gọi trực tiếp" đã lỗi thời.

## Cập nhật 12/11/2026 (khớp với code trên nhánh feature/year-list-and-handoff)
- Hình 3.1 (Quy trình nghiên cứu): 301 test; ảnh minh họa 8.709 tệp → 6.842 ảnh khác nhau → dùng 6.573 ảnh (đã loại 269 ảnh sai trong `assets/removed_images.csv`).
- DFD mức 1: mũi tên hai chiều cho các xử lý vừa đọc vừa ghi kho (1.0 ↔ users, login_history, audit_log; 6.0 ↔ searches, favorites; quản trị viên ↔ 3.0); xử lý 1.0 đổi tên "Xác thực, tài khoản và nhật ký" để có luồng cho UC17.
- Sơ đồ tuần tự UC06: vẽ lại theo `AutoWiseMainWindowEx.analyzeVehicle` và `AppService._analyze` – thêm ResultsController, alternative_service, image_service, bước `estimate_card_prices` (nhãn LOW PRICE) và khung `opt` cho bước lưu lịch sử.
- BPMN 04: lưu lịch sử trước rồi mới hiển thị (đúng thứ tự trong code), chỉ lưu khi có giá hoặc xe gợi ý; sự kiện "Chuyển BPMN 07" nằm hẳn trong làn Người dùng; sửa nhãn bị ngắt chữ.
- Ảnh PNG của các sơ đồ trên được xuất lại từ chính file nguồn (draw.io viewer 24.7.17 và bpmn-js 17.11.1).
