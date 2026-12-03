# Báo cáo Day 19 — Active Learning

**Minh bạch về AI:** Người học ghi nhận đã được mentor cho phép sử dụng AI, nhưng repository không kèm bằng chứng độc lập về phạm vi cho phép; cần Coach/người học xác nhận quy định áp dụng trước khi nộp. AI hỗ trợ suy luận, huấn luyện, tạo gợi ý và rà nhãn theo ảnh cùng guideline; đây không phải là gán nhãn thủ công hay kiểm định ground truth độc lập bởi con người. Nhãn hiện chưa được một người rà độc lập toàn bộ. Không dùng bộ test để chọn model hoặc tối ưu siêu tham số.

**Trạng thái nộp bài:** Coach yêu cầu tạo fork public và nộp URL; người học đã cung cấp chỉ đạo này cho lần hoàn thiện cuối. Repo hiện tại là fork đúng từ kit giảng viên, đúng tên và GitHub xác nhận public. Nguồn xác nhận là thông tin người học cung cấp, không phải bằng chứng Coach trực tiếp trong repo. Quyền AI theo quy định riêng của lớp chưa được xác minh độc lập; mức hỗ trợ AI được khai báo tại [docs/AI_ASSISTANCE.md](docs/AI_ASSISTANCE.md). Không tự nhận điểm rubric; audit tiêu chí ở [docs/qa/rubric_audit.md](docs/qa/rubric_audit.md).

## 1. Dữ liệu

- **Weight khởi tạo:** `yolo26n.pt` (COCO), được chọn trước khi chạy baseline và phù hợp giới hạn GPU 4 GB.
- **Bộ test:** 30 ảnh từ ba recording, gồm 108 box: 88 `car`, 7 `truck`, 13 `pedestrian`. XML test được khóa trước baseline/train; SHA-256 ghi trong `labels/test.sha256` và khớp XML hiện tại: `da4194606a40206f0238fdff4dee54ada7ce476831858a42e46892f213d87776`.
- **Vòng 0:** giữ nguyên lựa chọn do `al.py init --seed 42` tạo: 20 ảnh phân bố qua các recording của pool, tránh chọn ảnh cùng recording cách nhau dưới 3 giây.
- **Quy ước diễn giải đã áp dụng:** pickup thường gắn `car`; xe kéo/rơ-moóc đứng riêng không gắn; xe buýt/shuttle không gắn. Ở `d19_272`, ảnh cho thấy thân xe dịch vụ/hàng hóa có thang nóc và không thấy kính hông chở khách, nên nhãn `truck` hiện tại phù hợp quy tắc van trong guideline. Pickup ở `d19_037` và `d19_220` được gắn `car` theo guideline.
- **Phân bố train cuối:** 50 ảnh, 166 box: 148 `car`, 7 `truck`, 11 `pedestrian`. Dữ liệu train mất cân bằng rõ rệt: `car` chiếm 89,2% box, `truck` 4,2%, `pedestrian` 6,6%.
- 288 ảnh có kích thước 480 × 300. `python -X utf8 tools/al.py check` xác nhận cấu trúc và các kiểm tra dữ liệu của lab đạt.

## 2. Kết quả theo phase

| Model | Ảnh train | mAP50 | Precision | Recall | F1 | AP50 car | AP50 truck | AP50 pedestrian |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| baseline | 0 | 0.648 | 0.816 | 0.741 | 0.777 | 0.842 | 0.465 | 0.635 |
| round0 | 20 | 0.746 | 0.868 | 0.731 | 0.794 | 0.861 | 0.709 | 0.668 |
| round1 | 35 | 0.768 | 0.882 | 0.833 | 0.857 | 0.911 | 0.752 | 0.642 |
| round2 | 50 | 0.740 | 0.832 | 0.824 | 0.828 | 0.902 | 0.611 | 0.708 |

Các phase dùng cùng test, weight khởi tạo và cấu hình 50 epoch, imgsz 640, batch 8, freeze 23, AdamW. Sau hai sửa đổi nhãn Round 2, model nộp `models/final.pt` được train lại từ `yolo26n.pt`. Theo `results/round2/metrics.json`, round2 có 89 TP, 18 FP và 19 FN trên test. Pedestrian recall là 7/13 = 53,85%. Truck AP50 giảm từ 0,752 ở round1 xuống 0,611 ở round2. Round2 mAP50 thấp hơn round1 (0,740 so với 0,768) nhưng cao hơn baseline (0,648).

## 3. Các vòng active learning và pre-label

| Vòng | Ảnh đã duyệt / được chọn | Box giữ / chỉnh / đổi lớp / thêm / xóa | Ghi chú |
|---|---:|---|---|
| round1 | 15 / 15 | 68 / 0 / 0 / 1 / 4 | Rà crop native và hai khung lân cận xác nhận xe thùng trắng bị che phía sau sedan ở `d19_051` và `d19_060`; box đề xuất cao đúng 16 px. Đề xuất thêm `truck` đang chờ reviewer có thẩm quyền duyệt; chưa áp dụng và chưa dùng cho model/metrics hiện tại. |
| round2 | 15 / 15 | 50 / 1 / 0 / 2 / 3 | Sau rà soát, bỏ box lồng trùng ở `d19_016` và chỉnh box sedan `d19_189`; giữ box riêng của xe phía sau. Các ảnh này và thay đổi đã được tính lại trong kết quả Round 2. |

Cộng lại 120/126 box pre-label được giữ nguyên trước correction QA. Sau rà soát native, Round 2 có thêm một box xóa trùng và một box chỉnh tọa độ; thống kê hiện hành là 50 giữ nguyên, 1 chỉnh, 0 đổi lớp, 2 thêm, 3 xóa theo bộ đếm importer. Lượt rà AI đã so sánh ảnh gốc và overlay XML cho cả 80 ảnh. Box nhỏ ở `d19_115` thuộc một xe riêng bị sedan che khuất; nhận định duplicate đã được rút lại. Test vẫn khóa. Trong lượt QA này không có thay đổi XML chính thức hay tái tạo metric. `d19_125` và `d19_157` có đề xuất bỏ box trailer đứng riêng; cả hai chưa áp dụng và không phản ánh model/metrics hiện hành. Crop native xác nhận `d19_237` đã có box cho phần xe đỏ bị cắt ở mép ảnh; giữ box hiện tại. Ở `d19_137`, vật màu cam là marker công trường, không phải pedestrian. Cụm người ở `d19_249` và vùng chồng lấn tại `d19_084` vẫn cần người rà độc lập. Phương pháp, trạng thái theo ảnh và correction được ghi tại [docs/qa/final_annotation_audit.md](docs/qa/final_annotation_audit.md). Đây không phải là kiểm định ground truth độc lập bởi con người.

## 4. Phân tích

- Từ baseline đến round2, mAP50 tăng 0,092 (0,648 lên 0,740). Round1 đạt mAP50 cao nhất; việc thêm round2 không làm mọi chỉ số tăng. AP50 car tăng từ 0,842 lên 0,902, truck từ 0,465 lên 0,611, pedestrian từ 0,635 lên 0,708 khi so baseline với round2.
- Round2 bỏ sót 11 car, 2 truck và 6 pedestrian. Pedestrian recall thấp (7/13); cảnh che khuất như `d19_266` làm đối tượng khó nhận diện và box có thể bị lệch IoU. Đây là các yếu tố có thể góp phần, chưa có thí nghiệm riêng để xác nhận quan hệ nhân quả.
- **Ví dụ false positive:** ở `d19_253`, model dự đoán `pedestrian` với confidence 0,676 tại box `(440.4,123.0,465.5,181.3)`. Ảnh cho thấy người đang đạp xe ở mép phải; guideline loại cyclist khỏi lớp pedestrian. Dự đoán này không khớp box ground truth nào ở IoU 0,5.
- **Ví dụ false negative:** ở `d19_266`, ground-truth pedestrian `(278,144,298,190)` không có dự đoán cùng lớp đạt IoU 0,5. Người đi bộ nằm cạnh xe tối màu; kích thước nhỏ, độ tương phản thấp và che khuất một phần có thể góp phần, nhưng đây là giả thuyết chứ chưa được kiểm nghiệm riêng.
- Round2 có 12 FP car, 3 FP truck và 3 FP pedestrian theo evaluator. `d19_253` là một ví dụ cụ thể trong số các FP pedestrian.
- **Mất cân bằng lớp là một giả thuyết cần xem xét:** train có 148 car nhưng chỉ 7 truck và 11 pedestrian. Ít mẫu có thể khiến đại diện cho biến thể của truck/pedestrian kém hơn; riêng test cũng chỉ có 7 truck và 13 pedestrian nên AP/recall có thể dao động mạnh. Chưa có ablation cân bằng lớp để kết luận đây là nguyên nhân của biến động metric.
- **Uncertainty sampling là một giả thuyết khác:** vòng chọn theo bất định/đa dạng có thể đưa ảnh giàu thông tin vào train nhưng không đảm bảo tăng tỷ lệ lớp hiếm. Chưa so sánh với chiến lược lấy mẫu đối chứng nên không thể kết luận lấy mẫu gây tăng hoặc giảm metric.
- **Tương quan ảnh:** các ảnh từ cùng recording/chuỗi thời gian có thể gần giống nhau, làm giảm độ độc lập hiệu dụng của mẫu. Test chỉ gồm ba recording; kết quả không đại diện mọi điều kiện đường sá.
- **Giới hạn ground truth:** nhãn được tạo/rà với hỗ trợ AI và chưa được kiểm định độc lập toàn bộ bởi người. Detector gợi ý cùng pretrained COCO có thể mắc lỗi tương quan; metric vì vậy phụ thuộc chất lượng nhãn. Box nhỏ ở `d19_115` được giữ vì crop cho thấy một xe riêng phía sau sedan; không sửa bộ test đã khóa.

## 5. Cấu hình, tái lập và giới hạn

- Metrics round2 ghi nhận test SHA-256 `da4194606a40206f0238fdff4dee54ada7ce476831858a42e46892f213d87776`; hash thực tế của `labels/test.xml` và `labels/test.sha256` khớp. Hash model `models/final.pt` khớp metrics: `19334eceffaeb3401b75143d9befde1d62282eb7aa3231bd155f1a2e48d7706c`. Ba hash training label theo từng vòng cũng khớp `results/round2/metrics.json`; xem báo cáo QC để biết giá trị đầy đủ.
- Cấu hình lưu trong metrics: 50 epoch, imgsz 640, batch 8, freeze 23, AdamW, lr0 0.001, lrf 0.1, seed 19, deterministic bật. Phiên bản môi trường đã kiểm tra: Python 3.11.9, Ultralytics 8.4.215, PyTorch 2.9.1+cu128, Pillow 11.3.0, NumPy 2.2.6, OpenCV 5.1.0.95, PyYAML 6.0.2.
- `data/LICENSE-UDACITY.txt` giữ thông báo MIT của Udacity. `data/ATTRIBUTION.md` nêu ảnh được trích từ bản Kaggle đã resize nhưng chưa xác minh được bản tải/người đăng cụ thể. `LICENSE-CODE.txt` hiện chỉ là chỗ nhắc giảng viên chọn giấy phép; giấy phép mã/notebook chưa được xác định.
- Bản `SUBMISSION.md` trong repo học viên còn ghi mặc định private và yêu cầu xử lý định danh khác với kit giảng viên. Chỉ đạo cập nhật do người học cung cấp là Coach yêu cầu public fork; báo cáo này ghi rõ xuất xứ đó và không sửa tài liệu giảng viên.
- Không phát hiện token/khóa theo lượt quét mẫu các định dạng thường gặp; đây không thay thế dịch vụ secret scanning toàn diện.
- Bộ test chỉ có 30 ảnh từ ba recording và mất cân bằng lớp. Các số đo phản ánh nhãn test hiện có, không chứng minh khả năng tổng quát hoặc ý nghĩa thống kê. Dừng ở round2 theo phạm vi bài; không dùng test để chọn hyperparameter hay model.
