# Phương pháp hỗ trợ AI và khả năng tái lập

Bài làm được thực hiện với AI Agent. Người học ghi nhận mentor đã cho phép sử dụng AI, nhưng repository không có tài liệu độc lập xác nhận phạm vi cho phép; cần xác nhận quy định lớp áp dụng trước khi nộp. Không ghi nhận thao tác AI là thao tác gán/duyệt thủ công của con người. Chưa có xác nhận của Coach về ngoại lệ public hoặc URL repo chứa thông tin định danh; không suy diễn rằng đã có ngoại lệ như vậy. Không thay lịch sử upstream, không đưa tên thật hoặc MSSV vào báo cáo; các commit mới dùng bí danh GitHub và noreply.

## Dữ liệu và nhãn

288 ảnh gốc được giải mã và đối chiếu SHA-256 với manifest kit: 258 pool, 30 test, tất cả 480×300; không trùng byte, không giao recording giữa test và pool. Không sửa ảnh, manifest, checker hay evaluator.

YOLO11m COCO ở kích thước inference 960 và RT-DETR-l COCO ở 640 sinh ứng viên tại máy, confidence tối thiểu 0,12. Các model này không được fine-tune trên ảnh test. Dự đoán chỉ là gợi ý: rà ảnh không box, đối chiếu overlay, kiểm lớp, loại vật dưới16px, kiểm crop phóng to cho trường hợp khó, sửa/thêm/xóa và rà overlay cuối. Chỉ xuất reviewed sau quyết định theo ảnh; ghi chú từng ảnh lưu trong hồ sơ QA. Không dùng YOLO26n đang đánh giá để tạo ground truth test. Hai detector hỗ trợ cùng pretrained COCO nên vẫn có thể mắc lỗi tương quan.

Các ví dụ thực tế: pickup ở `d19_037` và `d19_220` là car; trailer phía sau không gán. Ở `d19_272`, nhãn truck cho xe có thân tiện ích/thang nóc được giữ lại; subtype cần Coach xác nhận vì guideline không nêu motorhome rõ ràng. `d19_106` và `d19_184` có biển báo bị model nhận nhầm thành xe. `d19_116` và `d19_195` có trụ cứu hỏa bị nhận nhầm thành người. `d19_137` có cone bị nhận thành người; công nhân thật được RT-DETR phát hiện và xác nhận bằng crop. Người đang ngồi trên xe đạp ở mép phải `d19_253` không thuộc pedestrian. Capo xe quay bị cả hai detector nhận nhầm thành car ở nhiều ảnh và được loại.

Các giới hạn được giữ công khai: hình nhỏ sát 16px có thể khác nhau 1–2px khi xác định cạnh; crop native của `d19_115` cho thấy box nhỏ là xe riêng bị sedan che khuất, nên giữ nguyên bộ test đã khóa; box sedan ở `d19_189` đã được chỉnh sau khi đo trên ảnh native và pipeline Round 2 đã chạy lại. Subtype của xe ở `d19_272` cần xác nhận theo guideline. Chưa có kiểm định nhãn độc lập bởi con người; không tuyên bố accuracy/completeness 100%.

## Protocol chính thức

Round0 dùng nguyên danh sách `al.py init --seed 42`: lấy luân phiên qua bảy recording pool, đúng20 ảnh, cách nhau≥3 giây. Không dùng test để chọn ảnh hoặc chọn cấu hình. Round1/2 giữ nguyên danh sách do vòng trước sinh ra.

Weight khởi tạo đã chọn trước baseline: `yolo26n.pt`, phù hợp RTX3050Ti4GB. Python3.11.9, PyTorch2.9.1+cu128, Ultralytics8.4.215 (đúng bản notebook), Pillow11.3.0. Giữ CONFIG trong tools/train.py, train lại từ COCO mỗi vòng trên nhãn tích lũy; dùng last.pt của vòng cuối. Test đã chốt trong commit11d4118 trước khi chạy baseline/training và không sửa sau đó.

Windows CLI dùng `python -X utf8` để tránh lỗi UnicodeEncodeError của console; đây là thiết lập mã hóa, không thay protocol. Chi tiết phiên bản thực chạy và cấu hình nằm trong metrics.json của từng vòng.

## Nguồn công cụ

- [Ultralytics RT-DETR](https://docs.ultralytics.com/models/rtdetr/).
- [Ultralytics YOLO26](https://docs.ultralytics.com/models/yolo26/).
- Model hỗ trợ dùng cho bài học/nghiên cứu theo giấy phép của upstream; ảnh được xử lý tại máy, không tải lên dịch vụ inference bên ngoài.
- Giấy phép và attribution dữ liệu kit được giữ nguyên; hạn chế truy xuất bản Kaggle đã được nêu trong data/ATTRIBUTION.md.
