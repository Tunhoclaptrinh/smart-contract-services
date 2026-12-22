# Bộ báo cáo TV6

**Đề tài** Smart Contract Workflow (SCW) · **Thành viên** Trần Anh Sáng (TV6) · **Ngày** 09/12/2026

| Thư mục | Nội dung |
| --- | --- |
| [bao-cao](bao-cao/) | Hai phần nộp riêng cho Microservices và Lập trình Web nâng cao. Mỗi môn có Markdown, DOCX, PDF và tệp `nguon_*.md` để chỉnh sửa. |
| [tai-lieu](tai-lieu/) | 01 nghiệp vụ, 02 kiến trúc, 03 backend, 04 giao diện và hiệu năng, 05 API, 06 thử nghiệm lỗi, 07 ca kiểm và vấn đáp. Có [bản TV6 tổng hợp](tai-lieu/TV6_BAO_CAO.md) theo chín mục. |
| [minh-chung](minh-chung/) | Hướng dẫn, ảnh giao diện và test, kịch bản trình duyệt, log kiểm thử. |
| [thi-nghiem](thi-nghiem/) | F4, Lighthouse, k6 và kết quả tích hợp. |
| [hinh](hinh/) | Lệnh chụp lại Web và dựng ảnh kết quả từ log thật. |

## Mở bản nộp

- **Microservices.** [PDF](bao-cao/BaoCao_Microservices.pdf) · [Word](bao-cao/BaoCao_Microservices.docx) · [Nguồn](bao-cao/nguon_BaoCao_Microservices.md)
- **Lập trình Web nâng cao.** [PDF](bao-cao/BaoCao_LTWNC.pdf) · [Word](bao-cao/BaoCao_LTWNC.docx) · [Nguồn](bao-cao/nguon_BaoCao_LTWNC.md)
- **Demo, test và vấn đáp.** [Kịch bản trình bày trước thầy](DEMO_TV6_TRUOC_THAY.md) · [Hướng dẫn TV6](minh-chung/HUONG_DAN_TV6.md) · [Kịch bản và câu hỏi](tai-lieu/07_KICH_BAN_TEST.md)

Các bản nộp chứa phần của TV6 để trưởng nhóm ghép vào báo cáo chung. Các tệp chạy lại test dùng checkout SCW cùng cấp. Các ảnh và số liệu đi kèm có thể xem trực tiếp từ hồ sơ này.

Lượt rà soát ngày 09/12 đối chiếu `origin/main` của chín repo. Bản chính Web là `fc5a5dc`, bộ kiểm Web trong báo cáo chạy trên `545b0af`, và Audit được kiểm lại trên `4effb1c`. [Phạm vi rà soát](bao-cao/GHI_CHU.md#phạm-vi-rà-soát-ngày-09122026)

Lượt Lighthouse tự đo trên preview sau build đạt **98 điểm Performance** cho Tổng quan kiểm toán, với FCP **1,2 giây** và LCP **1,8 giây**. Lượt trên dev ghi **25 điểm**. Bộ ba lượt Lighthouse Mobile tự động trên preview đạt **90, 99 và 99 điểm**. [Chỉ số và cấu hình](tai-lieu/04_GIAO_DIEN_VA_HIEU_NANG.md#hai-lượt-lighthouse-do-tv6-tự-đo)
