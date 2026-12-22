# Hướng dẫn, kịch bản và minh chứng TV6

## 1. Chuẩn bị

Mở Web demo qua gateway SCW. Dùng các phiên trình duyệt riêng cho `auditor@scw.vn`, `sysadmin@scw.vn`, `controller@novaan.vn` và `supplier@phuminh.vn`. Tài khoản mẫu lấy mật khẩu từ biến `seedPassword` trong môi trường demo. Chuẩn bị ít nhất hai mục nhật ký có số thứ tự liền nhau trong cùng nguồn và một mốc đã có kết quả xác minh chứng từ.

## 2. Demo L7

| Bước | Thao tác | Kết quả cần thấy |
| --- | --- | --- |
| 1 | Vai kiểm toán viên mở `/audit/entries`, lọc một nguồn và bấm **Xem chi tiết**. | Có request ID, hash của mục và hash trước. So hash trước với hash của mục liền trước trong cùng nguồn. [Nhật ký](anh/LT-f-2-nhat-ky-khoanh-so.png) |
| 2 | Dán mã tham chiếu đầy đủ, sau đó đổi một ký tự. Thử thêm một giá trị ngắn. | Hiện lần lượt khớp, khác, và báo sai định dạng. [Khớp](anh/LT-f-7-ma-bam-khop.png) · [Khác](anh/LT-f-8-ma-bam-khac-anh-cat.png) |
| 3 | Mở `/integrity`, bấm **Kiểm tra lại** và xem đầu chuỗi. | Chuỗi Identity trong ảnh demo có neo khớp và chữ ký được xác minh. Fixture sai lệch hiển thị `CONTENT_CHANGED` ở mục đầu. [Ca đúng](anh/LT-f-3-toan-ven-hop-le.png) · [Ca lỗi](anh/LT-f-4-toan-ven-sai.png) |
| 4 | Dùng vai kiểm soát viên, tra Nhật ký rồi mở trực tiếp `/integrity`. | Nhật ký chỉ trong tổ chức. Mở kiểm toàn hệ bị chặn. |
| 5 | Dùng vai nhà cung cấp, mở `/audit/notifications` và đánh dấu mục xác minh chứng từ là đã đọc. | Mục đúng người nhận xuất hiện, thao tác thay đổi trạng thái. [Ảnh máy tính](anh/LT-f-5-thong-bao.png) · [Ảnh điện thoại](anh/LT-f-6-thong-bao-mobile.png) |
| 6 | Dùng vai quản trị hệ thống, mở `/audit/dlq`. | Xem queue gốc và số lần thử. Ảnh ghi một tin demo với ba lần xử lý. F4 dùng UUID riêng trong JSON nghiệm thu. [Ảnh DLQ](anh/MS-4-1-tin-loi-dlq.png) · [Số liệu F4](../thi-nghiem/ket-qua/tv6-2026-12-05-outage.json) |

TV3 phụ trách trang khách xác minh PDF tại `/public/verify`. Kiểm toán viên dùng hash của bản ghi Audit khi truy vết. Khách dùng SHA-256 của chính tệp PDF đã ký.

### Nhánh thử thông báo đánh giá

Trên Web `545b0af`, thông báo đánh giá dùng ID để đọc đánh giá và mở mốc tương ứng khi quyền cho phép. Nhánh thử `f7455f5` đưa chủ hợp đồng vào thẳng chi tiết đánh giá. Kịch bản của nhánh thử ghi kết quả ở 1280 px và 390 px, gồm ca chủ hợp đồng mở đúng đánh giá và ca nhà cung cấp bị chặn. Xác định nhánh đang chạy trước khi trình bày bước này. [Kịch bản và ảnh nhánh thử](THU_THONG_BAO_DANH_GIA.md)

## 3. Kiểm thử kỹ thuật

Chạy `minh-chung/chay-test.ps1` từ PowerShell với các repo SCW cùng cấp. Script chạy bộ Audit, chạy nhóm Web Audit và Hướng dẫn với V8, và kiểm riêng thông báo trên thanh điều hướng. Kết quả được ghi vào `minh-chung/lan-chay`.

| Minh chứng | Phạm vi |
| --- | --- |
| [Ảnh test Audit](anh/MS-5-1-test-audit.png) và [log](log/audit-recheck-2026-12-09.log) | 11/11 ca service, 90 ca nền đạt, 4 bỏ qua do thiếu hạ tầng, smoke HTTP đạt. |
| [Ảnh độ phủ Web](anh/LT-e-3-test-va-do-phu-audit.png) và [log](log/web-recheck-2026-12-09.log) | 49/49 ca Audit và Hướng dẫn, độ phủ 91,58% dòng trên các tệp TSX của Audit tại Web 545b0af. [Kiểm riêng thông báo](log/web-notification-recheck-2026-12-09.log). |
| [Lighthouse trước](anh/LT-e-1-lighthouse-truoc.png) và [Lighthouse sau](anh/LT-e-2-lighthouse-sau.png) | Ảnh từ mỗi mẫu Lighthouse thứ hai. Dùng trung vị ba lượt trên mỗi cấu hình khi ghi bảng tổng. |
| [Ảnh tổng hợp F4](anh/MS-5-2-ket-qua-f4.png) | Trích từ JSON đối chứng và gây lỗi ngày 05/12. Dùng bằng chứng này khi stack demo chưa có tin lỗi. |
| [Tải CSV được](anh/LT-f-9-csv-da-tai.png) và [bị chặn tải](anh/LT-f-10-csv-bi-chan.png) | Kiểm toán viên tải theo bộ lọc nguồn. Vai thiếu quyền xuất được kiểm ở kịch bản riêng. |
| [Chặn quyền Toàn vẹn](anh/LT-c-1-toan-ven-bi-chan.png) và [Hướng dẫn](anh/LT-f-11-huong-dan.png) | Kiểm quyền khi mở thẳng route và nội dung hướng dẫn đối chiếu. |

## 4. Chụp lại

Chạy `hinh/chup-giao-dien.ps1` để dùng công cụ chụp của Web với kịch bản đã đóng gói. Chuẩn bị Web, gateway và đăng nhập demo theo [kịch bản upstream](https://github.com/Tunhoclaptrinh/smart-contract-web/blob/d6f159c/docs/kich-ban/tv6-audit-workspace.md). Truyền `-WebUrl` nếu dùng cổng khác, hoặc đặt `CHROME_BIN` nếu công cụ gốc cần đường dẫn trình duyệt. Ảnh mới được lưu riêng khỏi ảnh nghiệm thu.
