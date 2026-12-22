# Nhánh thử f7455f5 · Minh chứng điều hướng thông báo

Kết quả bên dưới ghi từ nhánh thử Web f7455f5. Kịch bản dùng stack demo. Bản Web chính 545b0af có hành vi điều hướng khác, được mô tả trong hướng dẫn TV6.

Dùng stack Docker demo với tài khoản `owner@novaan.vn` có quyền `engine:read` và `supplier@phuminh.vn`
thiếu quyền này. Chuẩn bị một `decision.made` đã được Audit gửi cho chủ hợp đồng. Lấy đúng
`subject.id` của thông báo từ `GET /api/v1/notifications` để đối chiếu với mã đánh giá trên màn đích.

1. Đăng nhập chủ hợp đồng và mở **Thông báo**. Mong đợi thấy mục **Mốc đã được đánh giá**.
2. Bấm tiêu đề thông báo. Mong đợi mở **Tra cứu đánh giá quyết định** ở `/decisions/evaluations/<evaluationId>`.
3. So mã đánh giá trên trang với `subject.id`. Mong đợi hai mã giống nhau và trang hiển thị kết quả đã lưu.
4. Mở cùng đường dẫn bằng một phiên nhà cung cấp. Mong đợi màn báo thiếu quyền và không hiển thị kết quả.

Chạy kịch bản trình duyệt cho bước 1–3 tại 1280 px và 390 px trên stack đã có thông báo mẫu.

```powershell
pnpm screenshots --scenario ../BAO_CAO_TV6/minh-chung/kich-ban/tv6-thong-bao-danh-gia.scenario.json
```

Route thông báo đã có trong bộ kiểm bố cục 390 px. Có thể chạy riêng bằng lệnh dưới đây.

```powershell
pnpm build
$env:MOBILE_ROUTES = '/audit/notifications'
pnpm test:mobile
```

Lượt nghiệm thu dùng đánh giá `b70c941d-ab7e-4b35-8ab2-4d6e8353c5d7` của mốc `B010-2026-0007:4`.
Trang hiển thị đúng mã ở cả hai độ rộng. Nhà cung cấp bị chặn trên giao diện và API trả HTTP 403.
Màn Thông báo đo 0 px tràn ngang ở độ rộng 390 px với dữ liệu mẫu.

| Kết quả                       | 1280 px                                                                  | 390 px                                                                  |
| ----------------------------- | ------------------------------------------------------------------------ | ----------------------------------------------------------------------- |
| Chủ hợp đồng mở đúng đánh giá | [Ảnh bước 3](anh/tv6-thong-bao-danh-gia-1280-08-chi-tiet-danh-gia.png)   | [Ảnh bước 3](anh/tv6-thong-bao-danh-gia-390-08-chi-tiet-danh-gia.png)   |
| Nhà cung cấp bị chặn          | [Ảnh bước 4](anh/tv6-thong-bao-danh-gia-bi-chan-1280-03-thieu-quyen.png) | [Ảnh bước 4](anh/tv6-thong-bao-danh-gia-bi-chan-390-03-thieu-quyen.png) |
