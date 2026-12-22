# Hợp đồng API


Các đường dẫn dưới đây có tiền tố `/api/v1`. Danh sách phân trang qua `page`, `limit` khi endpoint có khai báo. Endpoint nội bộ ký neo chạy trực tiếp sang Signing với khóa theo cặp service. [Audit OpenAPI](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/openapi.yaml#L21) · [Audit gọi Signing](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/anchor-attestations.ts#L65)

| Method và đường dẫn | Người dùng hoặc phạm vi | Phản hồi thành công |
| --- | --- | --- |
| GET `/audit-entries` | `AUDITOR` toàn hệ, `ADMIN_AUDITOR` theo tổ chức. Có bộ lọc `source`. | 200 danh sách tóm tắt |
| GET `/audit-entries/export` | `AUDITOR` theo quyền mặc định. Có bộ lọc `source`. | 200 tệp CSV UTF-8 |
| GET `/audit/overview` | Thành viên đăng nhập | 200 các chỉ số theo quyền |
| GET `/audit/verify` | `AUDITOR` | 200 kết quả từng chuỗi |
| GET `/audit/anchors` | `AUDITOR`, `SYSTEM_ADMIN` | 200 danh sách neo |
| POST `/audit/anchors` | `SYSTEM_ADMIN` | 201 lô neo |
| GET `/notifications` | Thành viên đăng nhập, theo ID hiện tại | 200 danh sách thông báo |
| PATCH `/notifications/{id}/read` | Người nhận | 200 thông báo đã cập nhật |
| GET `/dlq` | `SYSTEM_ADMIN` | 200 danh sách tin, queue gốc và số lần thử |
| POST `/dlq/{id}/replay` | `SYSTEM_ADMIN` | 200 kết quả đưa về queue gốc |

Ví dụ rút gọn kết quả xác minh của một nguồn có neo khớp, dùng để minh họa cấu trúc API. [OpenAPI phần xác minh](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/openapi.yaml#L110)

```json
{
  "success": true,
  "data": {
    "chains": [
      {"source": "identity", "ok": true, "anchor": "MATCH", "attestation": "VERIFIED"}
    ]
  }
}
```



## Quy tắc

Các mã `TV6-01` đến `TV6-08` dùng để đối chiếu phần việc này. Quy tắc `BR-U01` của TV1 tương ứng TV6-04 và TV6-05. API kiểm chuỗi trả 200 với kết quả từng nguồn, còn API tạo neo trả 409 khi chuỗi sai. Quy tắc `BR-U02` tương ứng TV6-02. [OpenAPI Audit](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/openapi.yaml#L110)

| Mã | Quy tắc | HTTP hoặc lỗi xử lý | Tệp và dòng | Test chứng minh |
| --- | --- | --- | --- | --- |
| TV6-01 | Kiểm toán viên đọc toàn hệ. Kiểm soát viên đọc theo tổ chức. Màn hình và API lấy quyền từ phiên. | 401 `AUTHENTICATION_REQUIRED`, 403 `PERMISSION_DENIED` | [Controller:26](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-controller.ts#L26) · [Service:277](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-service.ts#L277) | [Ma trận quyền qua HTTP](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/test/audit-http.test.mjs#L12) · [Lọc tổ chức](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/test/audit.test.mjs#L63) |
| TV6-02 | Xuất CSV cần cả quyền xuất và quyền đọc, tối đa 10.000 dòng, vô hiệu ô giống công thức và chỉ xuất trường truy vết. | 403 `PERMISSION_DENIED`, 400 `INVALID_OPTION`, 413 `EXPORT_TOO_LARGE` | [Controller:35](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-controller.ts#L35) · [Service:264](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-service.ts#L264) | [CSV và trường truy vết](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/test/audit.test.mjs#L224) · [Nút tải và ca vượt giới hạn](https://github.com/Tunhoclaptrinh/smart-contract-web/blob/d6f159c/src/features/audit/ActivityLogExport.test.tsx#L27) |
| TV6-03 | Mỗi bản sao audit gốc có khóa `(source, data.id)`. Cùng khóa, cùng nội dung được bỏ qua. Cùng khóa, khác nội dung giữ bản cũ và báo xung đột. | Consumer báo `INVALID_AUDIT_ENTRY` hoặc `AUDIT_ENTRY_CONFLICT` | [Service:167](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-service.ts#L167) | [Relay và giao lại](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/test/audit.test.mjs#L63) |
| TV6-04 | Kiểm toàn vẹn theo từng chuỗi. Nội dung, liên kết hoặc neo sai làm kết quả nguồn có `ok: false`. Quyền kiểm toàn hệ cấp cho `AUDITOR`. | 200 với kết quả từng nguồn, 403 khi thiếu quyền | [Controller:53](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-controller.ts#L53) · [Service:342](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-service.ts#L342) | [Đọc sai lệch sau khi neo](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/test/audit.test.mjs#L132) |
| TV6-05 | Quản trị hệ thống tạo neo. Audit yêu cầu chuỗi đạt và chữ ký hợp lệ nếu đã cấu hình Signing trước khi lưu. | 409 `AUDIT_CHAIN_EMPTY` / `AUDIT_CHAIN_INVALID`, 502 `AUDIT_ATTESTATION_INVALID`, 503 `AUDIT_ATTESTATION_UNAVAILABLE` | [Service:388](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-service.ts#L388) · [Chứng thực:78](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/anchor-attestations.ts#L78) | [Neo ký, khóa và xác minh](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/test/anchor-attestations.test.mjs#L50) |
| TV6-06 | Mỗi sự kiện v1 ghi một mục theo UUID và tối đa một thông báo cho mỗi ID trong `recipientIds`. Danh sách rỗng vẫn có nhật ký. Chỉ chủ thông báo được xem và đánh dấu đọc. | Consumer báo `INVALID_NOTIFICATION_RECIPIENT` nếu danh sách sai kiểu. Đánh dấu mục ngoài quyền trả 404 `NOTIFICATION_NOT_FOUND`. | [Service:191](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-service.ts#L191) · [Service:426](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-service.ts#L426) | [Decision, Payment và giao lại](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/test/audit.test.mjs#L290) |
| TV6-07 | Tin có phong bì hợp lệ được xử lý tối đa ba lần trước khi vào hàng đợi lỗi (DLQ). Tin sai định dạng phong bì vào DLQ ngay. Chỉ quản trị hệ thống phát lại tin đủ metadata về queue gốc. | 403 `PERMISSION_DENIED`, 404 `DLQ_MESSAGE_NOT_FOUND`, 409 `DLQ_MESSAGE_NOT_REPLAYABLE`, 503 `DLQ_BROKER_UNAVAILABLE` | [Controller:89](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-controller.ts#L89) · [Service:498](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-service.ts#L498) · [Bus:347](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/packages/nest-common/src/bus.ts#L347) | [Thử lại và queue gốc](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/test/audit.test.mjs#L403) · [F4](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/test/signed-f4.test.mjs#L10) |
| TV6-08 | Đối chiếu tham chiếu trên Web chỉ nhận SHA-256 đủ 64 ký tự hex. Mã `prevHash` dùng để so với `hash` của mục ngay trước trong cùng chuỗi. | Giao diện báo sai định dạng, khớp hoặc khác. Kiểm cả chuỗi dùng API riêng. | [Nhật ký](https://github.com/Tunhoclaptrinh/smart-contract-web/blob/d6f159c/src/features/audit/ActivityLogPage.tsx) · [Thành phần mã băm](https://github.com/Tunhoclaptrinh/smart-contract-web/blob/d6f159c/src/features/audit/components/AuditHash.tsx) | [Sao chép đủ mã và ba kết quả đối chiếu](https://github.com/Tunhoclaptrinh/smart-contract-web/blob/d6f159c/src/features/audit/audit.test.tsx#L254) · [Kịch bản liên kết hai mục](https://github.com/Tunhoclaptrinh/smart-contract-web/blob/d6f159c/docs/kich-ban/tv6-doi-chieu-ma-bam.md) |
