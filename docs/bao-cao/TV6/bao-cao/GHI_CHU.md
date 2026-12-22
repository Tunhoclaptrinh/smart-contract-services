# Ghi chú ghép báo cáo

- Microservices dùng các phần §2.4, §4.1, §4.3, §5.4 và §6.2. Web nâng cao dùng mục e và f. Chọn hình Nhật ký, Toàn vẹn và các hình test tương ứng khi dàn trang báo cáo nhóm.
- Sửa tệp `nguon_*.md` rồi chạy `py -B bao-cao/ghep.py` từ thư mục `BAO_CAO_TV6`. Bộ xuất DOCX dùng mẫu định dạng TV1. Bộ xuất PDF dùng Chromium cục bộ. Nếu máy thiếu trình tìm thấy tự động, đặt `TV6_CHROME` tới tệp thực thi Chrome hoặc Chromium.
- Hình trình duyệt giữ kích thước gốc của lượt chụp. Ca chuỗi sai 1440×900 đi từ kho thử cô lập qua mã xác minh Audit. Ảnh kết quả test được dựng từ log, có ghi phạm vi và dòng tổng kết.
- Kết quả F4 lấy từ lượt Docker nghiệm thu ngày 05/12/2026. Các đường dẫn mã là permalink theo commit được đối chiếu hoặc theo lần đo. Tệp minh chứng đi cùng bộ báo cáo trong `minh-chung` và `thi-nghiem/ket-qua`. Dùng bản Markdown để mở các liên kết nội bộ. PDF giữ liên kết tới mã nguồn và bỏ đường dẫn tệp tuyệt đối của máy xuất.

## Phạm vi rà soát ngày 09/12/2026

| Nội dung | Mốc dùng để đối chiếu |
| --- | --- |
| Ref `origin/main` có ở máy | Backend `d828be2`, Identity `f5b6b62`, Contract `8f10c15`, Signing `1711ebb`, Execution `a1a858a`, Decision `f4dee75`, Payment `f2967f5`, Audit `4effb1c`, Web `fc5a5dc`. Lượt rà soát lại gặp lỗi kết nối cổng 443 khi tra ref trên GitHub. |
| Kiểm Audit và Web | Log Audit, Vitest Audit và Hướng dẫn, kiểm thông báo thanh điều hướng và build Web được lưu từ lượt trước. Trên bản sao Web `fc5a5dc`, hai tệp gặp lỗi khởi tạo worker đạt 42/42 ca khi chạy riêng. [Thư mục log](../minh-chung/log/) |
| Bằng chứng từ các lượt trước | Ảnh trình duyệt, F4, Lighthouse và ca ký/neo qua nhiều service. Đối chứng trước bảo vệ ngày 09/12 dùng project `tv6-latest`. Hai số 7 nguồn đạt kiểm tra và 5 nguồn được neo mô tả hai cột khác nhau của kết quả. |
| Nhánh thử | `f7455f5` mở thẳng đánh giá từ thông báo. Bản chính Web `fc5a5dc` tra đánh giá rồi mở màn mốc nếu phiên có quyền. Lượt kiểm Web dùng `545b0af`, với cùng mã xử lý đích thông báo. |
| Bàn giao F1 và F3 | Đọc từ nhánh báo cáo `6d1d43a`. Bảng báo cáo dùng số bàn giao. Lượt chạy lại F1 đạt 5/5, còn ca khởi động lại Signing kết thúc bằng timeout. Mục thí nghiệm ghi riêng phép thử F3 so hai nhóm. [Tài liệu thí nghiệm](../tai-lieu/06_THU_NGHIEM_LOI.md) |
| Cập nhật Lighthouse | Mục e ghi hai lượt DevTools của TV6 trên dev và preview sau build, lần lượt đạt 25 và 98 điểm. Ba lượt Mobile tự động trên nhánh tối ưu `7a0aed8` đạt 90, 99 và 99 điểm. [Kết quả và nguồn](../thi-nghiem/README.md) |

Nếu Git trên Windows báo khác chủ sở hữu checkout, chỉ với repo đã tin cậy có thể đặt `GIT_CONFIG_COUNT=1`, `GIT_CONFIG_KEY_0=safe.directory` và `GIT_CONFIG_VALUE_0` theo đường dẫn tuyệt đối dạng `D:/btl/btl-backend-audit` trong tiến trình chạy Audit. Lần kiểm này dùng cấu hình theo tiến trình.
