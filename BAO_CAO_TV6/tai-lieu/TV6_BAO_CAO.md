# Báo cáo TV6 — Nhật ký kiểm toán, toàn vẹn, thông báo và DLQ

**Thành viên** Trần Anh Sáng (TV6) · **Đề tài** Smart Contract Workflow (SCW) · **Ngày** 09/12/2026  
**Ghép báo cáo Microservices** §2.4, §4.1, §4.3, §5.4 và §6.2. **Ghép báo cáo Lập trình Web nâng cao** mục e và f. **Bảo vệ** slide 5, slide 7, demo L7.

## 1. Bài toán

Sau khi hợp đồng được ký, chứng từ được kiểm tra hoặc lệnh chi được đối soát, kiểm toán viên cần biết giao dịch nào đã xảy ra, do ai thực hiện và có thể truy lại qua các service hay không. Nếu phải đọc riêng từng hệ thống, một lần giao lại sự kiện có thể bị hiểu là hai giao dịch. Nếu nội dung nhật ký hoặc liên kết giữa các mục thay đổi mà không được phát hiện, việc đối chiếu trách nhiệm và hồ sơ chi theo mốc sẽ thiếu căn cứ.

Kiểm soát viên cần tra các mục trong phạm vi tổ chức. Thành viên hợp đồng cần nhận đúng thông báo liên quan đến phần việc của mình. Quản trị hệ thống cần nhận diện tin bị cô lập sau khi thử lại và xem hàng đợi gốc trước khi phát lại. Backend tách quyền và áp dụng phạm vi ngay tại đường đọc. [Audit controller](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-controller.ts#L26) · [Phạm vi đọc và thông báo](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-service.ts#L260) · [Ma trận quyền](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/packages/contracts/permissions.json#L655)

## 2. Phạm vi

SCW sử dụng React và Vite ở trình duyệt. Gateway chuyển yêu cầu REST đến từng service. Identity quản lý phiên và quyền. Contract quản lý nội dung hợp đồng, Signing quản lý tài liệu và phiên ký, Execution nhận gói đã ký và theo dõi thực hiện từng mốc, Decision đánh giá dữ kiện theo bộ luật, còn Payment lập và đối soát lệnh chi. Audit nhận sự kiện qua RabbitMQ và phục vụ truy vấn kiểm toán từ kho của mình. Mỗi service nghiệp vụ sở hữu dữ liệu PostgreSQL riêng. Decision dùng Python và FastAPI, các API nghiệp vụ còn lại dùng NestJS. [Compose tích hợp](https://github.com/Tunhoclaptrinh/smart-contract-services/blob/d828be2/compose.yaml) · [Định tuyến Gateway](https://github.com/Tunhoclaptrinh/smart-contract-services/blob/d828be2/gateway/routes.json)

| Mức xác nhận | Nội dung |
| --- | --- |
| Đã chạy kiểm | Nhật ký theo quyền, kiểm chuỗi và chứng thực neo qua Signing, CSV, chống ghi trùng, thông báo đúng đối tượng, thao tác DLQ và F4 trong luồng ký trên stack thử nghiệm. Kết quả và phiên bản của từng lượt được ghi ở phần kiểm thử. |
| Đọc từ mã | Web có Tổng quan kiểm toán, Nhật ký, Kiểm tra toàn vẹn, Thông báo và Hàng đợi lỗi. TV6 hỗ trợ trang Ngoại lệ dùng `GET /exceptions` của Execution và trang Hướng dẫn. Dashboard chung và các bước nghiệp vụ của Execution, Decision, Payment được trình bày tại điểm giao tiếp với Audit. [Route Web](https://github.com/Tunhoclaptrinh/smart-contract-web/blob/d6f159c/src/router.tsx#L84) · [Trang Ngoại lệ](https://github.com/Tunhoclaptrinh/smart-contract-web/blob/d6f159c/src/features/audit/pages/ExceptionQueuePage.tsx) |
| Chưa làm hoặc chưa đo | Audit ghi mốc gửi email mô phỏng và thông báo trong ứng dụng. F4 chưa đo p95 ký trong lúc Execution dừng hoặc số hợp đồng mất ở cấu hình bỏ hàng đợi. [Thông báo mô phỏng](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-service.ts#L226) · [Sổ thí nghiệm](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/experiments/TV6.md#L417) |

Signing cung cấp API ký neo, tra khóa công khai và tải tệp chứng từ. Trên lượt tích hợp ngày 08/12 với Signing `d93f550`, API tải chứng từ trả 404. Lượt đối chứng với `19af373` đã tải và nộp được tệp. Trên `origin/main` ngày 09/12, Signing `1711ebb` có ba tuyến phục vụ tải tệp, đối chiếu biên nhận và đọc nội dung. Kết quả 201 trong bảng nghiệm thu thuộc lượt đối chứng. Execution cung cấp API danh sách ngoại lệ. [Mã tuyến chứng từ](https://github.com/Tunhoclaptrinh/smart-contract-services-signing/blob/1711ebb/service/src/documents.controller.ts) [Chứng thực neo](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/anchor-attestations.ts#L78) · [Nghiệm thu liên service](../tai-lieu/06_THU_NGHIEM_LOI.md#nghiệm-thu-liên-service)

## 3. Quy tắc nghiệp vụ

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

## 4. Thiết kế dữ liệu, API và trạng thái

### 4.1 Dữ liệu

Audit sở hữu PostgreSQL `audit`, schema `audit`. Kiểm thử độc lập dùng kho file. Hai khóa liên hệ chính là UUID sự kiện và cặp nguồn–ID gốc. Audit tra tổ chức và đối tượng từ metadata đã nhận, không đọc trực tiếp kho nghiệp vụ của service khác. [Dữ liệu sở hữu](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/SERVICE.md#dữ-liệu-sở-hữu) · [Mô hình ghi](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-service.ts#L167)

| Collection hoặc kho | Trường và quan hệ |
| --- | --- |
| `audit-copies` | `source` và `entry` đã niêm phong gồm `seq`, `hash`, `prevHash` cùng metadata gốc. Một nguồn có nhiều mục. |
| `audit` | Chuỗi nội bộ. Sự kiện nghiệp vụ dùng ID `event:<UUID>`, `action`, `resource`, `recordId`, `eventSource`, `organizationId`, `requestId`. `source=audit` là chủ chuỗi, còn `eventSource` là service phát. |
| `anchor-jobs` | Một lô neo gồm `id`, `createdAt` và nhiều đầu chuỗi. Mỗi đầu có `source`, `seq`, `hash`, `merkleRoot`. Chứng thực gồm digest, chữ ký, thuật toán, `keyId`. |
| `notifications` | Một sự kiện có thể có nhiều người nhận. ID `<UUID>:<recipientId>`, `subject`, `type`, `readAt` và `simulatedEmailAt`. |
| `processed-messages`, RabbitMQ `*.dlq` | Consumer lưu dấu chống trùng. DLQ do broker lưu, Audit cung cấp metadata và thao tác phát lại trong cùng virtual host. |

### 4.2 API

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

### 4.3 Trạng thái và giao tiếp

- **Chuỗi** được tính lại theo thứ tự `seq`. Mỗi mục phải có SHA-256 đúng và `prevHash` khớp mục trước. Bản neo giúp nhận ra chuỗi bị cắt trước mốc neo hoặc phân kỳ tại mốc neo. Khi có nhiều lô, Audit ưu tiên neo có chữ ký mới nhất của nguồn. Chứng thực có thể là `VERIFIED`, `INVALID`, `UNAVAILABLE`, `UNSIGNED` hoặc `null` khi chưa có neo. [Kiểm chuỗi](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-service.ts#L303) · [Kiểm chữ ký](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/anchor-attestations.ts#L106)
- **Thông báo** bắt đầu với `readAt=null`, chuyển sang thời điểm đọc khi chủ thông báo bấm đánh dấu. Lần gọi tiếp giữ thời điểm đã ghi. [Đánh dấu đọc](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-service.ts#L426)
- **Tin broker** được nhận và xác nhận khi xử lý xong. Lỗi xử lý dẫn đến thử lại rồi vào DLQ. Khi phát lại được, broker xác nhận publish về queue gốc trước khi mục DLQ cũ được xác nhận. [Consumer RabbitMQ](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/packages/nest-common/src/bus.ts#L250) · [Phát lại](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/packages/nest-common/src/bus.ts#L347)

**MS §2.4**. Web gọi HTTP đồng bộ qua gateway để đọc, kiểm chuỗi và xuất CSV. Audit gọi Signing đồng bộ khi cần ký hoặc lấy khóa để trả kết quả xác minh. Ba đường bất đồng bộ qua RabbitMQ là bản sao nhật ký nguồn đến Audit, sự kiện nghiệp vụ đến Audit để ghi dấu và tạo thông báo, và `contract.activated` đến Execution để nhập mốc. Producer phát lên exchange và consumer xử lý theo queue. Audit bỏ qua bản sao tự phát của nó để tránh vòng lặp. [Bảng sự kiện mẫu TV1](../tai-lieu/02_KIEN_TRUC.md) · [Audit consumer](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-service.ts#L148) · [Thiết kế S2](https://github.com/Tunhoclaptrinh/smart-contract-services/blob/f6ad483/docs/PHAN_TICH_THIET_KE.md#L198)

**MS §4.1**. Timeout giới hạn thời gian chờ, circuit breaker ngừng gọi tạm thời khi lỗi liên tiếp và bulkhead giới hạn số yêu cầu đồng thời đến một upstream. [ServiceClient](https://github.com/Tunhoclaptrinh/smart-contract-services/blob/f6ad483/packages/nest-common/src/service-client.ts#L10)

| Đường gọi | Timeout, thử lại và xử lý lỗi |
| --- | --- |
| Gateway → service | Giá trị mặc định trong mã là 10 s, Compose mặc định 30 s. Gateway trả 503 `UPSTREAM_UNAVAILABLE` khi lỗi kết nối hoặc 504 `UPSTREAM_TIMEOUT` khi quá hạn. Không tự gửi lại thao tác nghiệp vụ. [Gateway](https://github.com/Tunhoclaptrinh/smart-contract-services/blob/f6ad483/gateway/src/main.ts#L36) · [Compose](https://github.com/Tunhoclaptrinh/smart-contract-services/blob/f6ad483/compose.yaml#L224) |
| Service → service | `ServiceClient` mặc định 3 s mỗi lượt và tối đa hai lần thử lại với lời gọi an toàn hoặc có khóa chống trùng. Audit đặt `retries: 0` cho client Signing và ánh xạ lỗi kết nối thành `AUDIT_ATTESTATION_UNAVAILABLE`. [ServiceClient](https://github.com/Tunhoclaptrinh/smart-contract-services/blob/f6ad483/packages/nest-common/src/service-client.ts#L160) · [Client Signing](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/anchor-attestations.ts#L65) |
| Service nguồn → RabbitMQ | Outbox giữ tín hiệu cần phát lại sau khi ghi dữ liệu. Relay bản sao audit chỉ tiến con trỏ sau khi publish được xác nhận, nên lần sau có thể phát lại mục cuối. [Outbox](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/packages/nest-common/src/outbox.ts#L79) |
| Audit → RabbitMQ Management | Chờ tối đa 4 s cho mỗi trang danh sách queue. Broker không truy cập được trả 503 `DLQ_BROKER_UNAVAILABLE`. [Quản lý queue](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/broker-queues.ts#L30) · [Xử lý lỗi](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-service.ts#L498) |

## 5. Luồng chính, luồng lỗi và demo L7

1. **Ghi và tra nhật ký.** Service nguồn ghi nhật ký và niêm phong mục. Relay đọc tiếp từ con trỏ và phát `audit.entry`. Audit kiểm mục và lưu bản sao nguyên vẹn. Khi kiểm toán viên lọc theo nguồn, Web gọi qua gateway rồi mở chi tiết mục để đối chiếu `requestId`, `hash` và `prevHash`. Nếu relay phát cùng mục với UUID mới, khóa nguồn–ID gốc vẫn nhận diện bản sao. [Outbox](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/packages/nest-common/src/outbox.ts#L104) · [Consumer](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-service.ts#L167)
2. **Ghi thông báo.** Decision, Signing, Contract, Execution hoặc Payment phát sự kiện với đối tượng nhận đã chốt từ nghiệp vụ. Audit ghi metadata và thông báo trong một giao dịch lưu trữ. Thành viên mở Thông báo và đánh dấu đã đọc. Giao lại cùng UUID giữ nguyên số mục và số thông báo. Nếu sai kiểu `recipientIds`, consumer đưa tin vào đường thử lại. [Giao dịch](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-service.ts#L191) · [Nghiệm thu nguồn nhận](https://github.com/Tunhoclaptrinh/smart-contract-services/blob/f6ad483/docs/bao-cao/TV6.md#L145)
3. **Kiểm chuỗi và neo.** Quản trị tạo lô đầu chuỗi. Audit tính SHA-256 trên JSON chuẩn hóa của lô và nhận chữ ký Ed25519 từ Signing. Kiểm toán viên bấm **Kiểm tra lại**, Audit tính lại chuỗi và kiểm chữ ký với khóa công khai theo `keyId`. Mục có mã sai hiển thị nguồn sai lệch. Nếu Signing đã được cấu hình mà không lấy được bằng chứng, API báo trạng thái chưa xác minh được hoặc lỗi khi tạo neo. [Tạo neo](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-service.ts#L388) · [Chuẩn hóa và ký](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/anchor-attestations.ts#L46)
4. **Lỗi F4.** Dừng Execution trên stack thí nghiệm trước bước ký cuối. Signing và Contract hoàn tất kích hoạt, queue giữ gói hợp lệ cùng một gói demo lỗi. Sau khi Execution bật lại, gói hợp lệ nhập mốc và gói sai được thử ba lần rồi chuyển sang DLQ. Quản trị mở hàng đợi và đối chiếu queue gốc, UUID, số lần thử. [Quy trình F4](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/experiments/TV6.md#L178)

**Trình bày trong ba phút.** Dành 45 giây cho mỗi bước. Trong Nhật ký, so `prevHash` của mục kế tiếp với `hash` của mục trước, sau đó đổi một ký tự. Trong Toàn vẹn, kiểm lại và chỉ sang trạng thái chứng thực. Khi chuyển sang Thông báo, dùng hai phiên demo để trình bày số đếm của người nhận và đối chứng. Kết thúc tại DLQ bằng bảng F4. Nếu khách muốn xác minh PDF đã ký, chuyển sang trang xác minh công khai của TV3 với SHA-256 của tệp. Dùng vai `AUDITOR` và `SYSTEM_ADMIN` trong các phiên riêng, tài khoản mẫu lấy mật khẩu từ biến `seedPassword`. [Kịch bản mã băm](https://github.com/Tunhoclaptrinh/smart-contract-web/blob/d6f159c/docs/kich-ban/tv6-doi-chieu-ma-bam.md) · [Kịch bản trình bày](../minh-chung/HUONG_DAN_TV6.md)

**Slide 5** dùng §4.3 để trình bày Web đọc đồng bộ, Audit gọi Signing khi tạo hoặc kiểm neo và ba đường sự kiện qua broker. **Slide 7** dùng bảng F4 ở §7.3 kèm ảnh DLQ ở §6. Nhấn mạnh cách đo từ lúc bật Execution đến lúc thấy đủ bốn mốc.

Tại Web `fc5a5dc`, mục thông báo có thể dẫn đến màn nghiệp vụ theo loại tài nguyên và quyền phiên. Với sự kiện đánh giá, mã trên bản này đọc `/evaluations/{id}` rồi mở mốc tương ứng hoặc quay về màn được phép. Commit `f7455f5` trên nhánh thử chuyển đích sang chi tiết đánh giá theo đúng `evaluationId`. Bằng chứng nhánh thử được ghi riêng trong hướng dẫn demo. [Mã bản chính](https://github.com/Tunhoclaptrinh/smart-contract-web/blob/fc5a5dc/src/features/audit/notification-target.ts#L64) · [Ca kiểm nhánh thử](../minh-chung/HUONG_DAN_TV6.md#nhánh-thử-thông-báo-đánh-giá)

## 6. Hình minh chứng giao diện

Hình f.1 và f.3 dùng cho mục Web f khi ghép báo cáo. Hình 4.1 minh họa queue gốc và số lần thử cho mục MS §4.3. Ảnh màu sáng giữ kích thước gốc của từng lượt, gồm cả ảnh demo qua gateway 1280×800 và ảnh kiểm sai lệch ở 1440×900. Khoanh đỏ và ảnh cắt giúp đọc tới đúng vị trí. Bộ chụp Web có sẵn kịch bản cho từng vai trò. [Lệnh chụp và kịch bản](https://github.com/Tunhoclaptrinh/smart-contract-web/blob/d6f159c/docs/kich-ban/tv6-audit-workspace.md)

![Nhật ký kiểm toán toàn màn hình](../minh-chung/anh/LT-f-1-nhat-ky.png)

*Hình f.1. Nhật ký, vai trò kiểm toán viên, lọc theo nguồn và mở chi tiết một mục. Ảnh Web qua gateway, 1280×800. [Kịch bản không gian kiểm toán](https://github.com/Tunhoclaptrinh/smart-contract-web/blob/d6f159c/docs/kich-ban/tv6-audit-workspace.md)*

![Nhật ký với ba điểm được đánh dấu](../minh-chung/anh/LT-f-2-nhat-ky-khoanh-so.png)

*Hình f.2. Nhật ký, vai trò kiểm toán viên. Số 1 ở bộ lọc nguồn, số 2 cạnh nút tải CSV, số 3 cạnh liên kết xem chi tiết. Ảnh đánh dấu từ Hình f.1.*

![Kiểm tra toàn vẹn với chuỗi và neo hợp lệ](../minh-chung/anh/LT-f-3-toan-ven-hop-le.png)

*Hình f.3. Kiểm tra toàn vẹn, vai trò kiểm toán viên. Chú ý đầu chuỗi Identity, đối chiếu neo khớp và chữ ký đã xác minh. Ảnh Web qua gateway, 1280×800. [Kịch bản Toàn vẹn](https://github.com/Tunhoclaptrinh/smart-contract-web/blob/d6f159c/docs/kich-ban/tv6-integrity.md)*

![Nguồn Identity báo sai lệch do một bản ghi bị sửa](../minh-chung/anh/LT-f-4-toan-ven-sai.png)

*Hình f.4. Kiểm tra toàn vẹn, vai trò kiểm toán viên, 1440×900. Trên kho file thử cô lập, một bản sao Identity đã niêm phong được đổi nội dung trong khi mã băm lưu giữ nguyên. Audit `4effb1c` trả `ok: false`, lỗi đầu tiên `CONTENT_CHANGED` ở mục số 1. Web hiển thị “Sai lệch” và vị trí bản ghi bị sửa. Ảnh dùng fixture cục bộ gọi hàm xác minh thực. [Kiểm nội dung đã niêm phong](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/packages/nest-common/src/audit-chain.ts#L120) · [Ca kiểm Audit](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/test/audit.test.mjs#L132)*

![Thông báo chứng từ trên máy tính](../minh-chung/anh/LT-f-5-thong-bao.png)

*Hình f.5. Thông báo, vai trò nhà cung cấp, chứng từ đã được xác minh và nút đánh dấu đã đọc. Ảnh Web qua gateway, 1280×800. [Kết quả nộp PDF](../thi-nghiem/ket-qua/tv6-main-evidence-upload.json)*

![Thông báo chứng từ trên điện thoại](../minh-chung/anh/LT-f-6-thong-bao-mobile.png)

*Hình f.6. Thông báo, cùng lượt kiểm của nhà cung cấp tại viewport 390×844, tệp PNG 780×1688.*

![Mã băm bản ghi trước khớp mã tham chiếu](../minh-chung/anh/LT-f-7-ma-bam-khop.png)

*Hình f.7. Đối chiếu mã băm, vai trò kiểm toán viên, hai mã liên kết khớp trong cặp mục liên tiếp. Web qua gateway ở 1280×800. [Kịch bản đối chiếu](https://github.com/Tunhoclaptrinh/smart-contract-web/blob/d6f159c/docs/kich-ban/tv6-doi-chieu-ma-bam.md)*

![Ảnh cắt thông báo hai mã băm khác nhau](../minh-chung/anh/LT-f-8-ma-bam-khac-anh-cat.png)

*Hình f.8. Đối chiếu mã băm, vai trò kiểm toán viên, ảnh cắt ca đổi một ký tự ở mã tham chiếu. Ca này kiểm chức năng so sánh đầu vào. [Báo cáo bước chụp](../minh-chung/HUONG_DAN_TV6.md)*

![Hàng đợi có tin lỗi sau ba lần xử lý](../minh-chung/anh/MS-4-1-tin-loi-dlq.png)

*Hình 4.1. Hàng đợi lỗi, vai trò quản trị hệ thống, một tin demo từ `execution.contracts` sau ba lần xử lý. Ảnh fixture 1440×1000. UUID của lượt F4 trên RabbitMQ nằm trong hồ sơ thí nghiệm Microservices.*

## 7. Kiểm thử và số liệu

### 7.1 Chạy kiểm service và Web

Bộ kiểm ngày 09/12/2026 dùng Audit `4effb1c`, Web `545b0af` và Node v24.19.0. Sau khi đối chiếu `origin/main`, Audit vẫn ở cùng commit. Web đã lên `fc5a5dc` với thay đổi về phản hồi đổi mật khẩu. Mã tính năng Audit, Hướng dẫn, thông báo và cấu hình đo độ phủ giữ nguyên giữa hai commit. Số liệu Web bên dưới vẫn gắn với `545b0af`. Các ca Docker và RabbitMQ được trích từ kết quả của từng lượt nghiệm thu.

Lượt thử trên bản sao từ `fc5a5dc` ghi 29 ca đạt trong 5 tệp và hai lỗi khởi tạo worker Vitest ở tệp Audit tổng hợp và tệp kiểm trang tài khoản. Lượt chạy kết thúc lỗi, số độ phủ của lượt này bị thiếu ca. [Log Web fc5a5dc](../minh-chung/log/web-origin-main-fc5a5dc-2026-12-09.log) Hai tệp trên đạt 42/42 ca khi chạy riêng với một worker và tắt đo độ phủ, gồm ca giữ thông báo đổi mật khẩu trên tuyến đã xác thực. Phạm vi độ phủ trong báo cáo vẫn lấy từ lượt đo hoàn chỉnh trên `545b0af`. [Log chạy riêng](../minh-chung/log/web-origin-main-fc5a5dc-retry-2026-12-09.log)

| Bộ kiểm | Kết quả tại lượt viết báo cáo | Phạm vi |
| --- | --- | --- |
| Audit `pnpm.cmd test` | 90 đạt, 4 bỏ qua, 0 lỗi nhóm chassis và script. Service đạt 11/11, HTTP smoke đạt. [Log chạy lại](../minh-chung/log/audit-recheck-2026-12-09.log) | Kho file, MemoryBus, HTTP cục bộ. Bốn ca hạ tầng cần cấu hình RabbitMQ hoặc PostgreSQL. |
| Web Audit và Hướng dẫn | 49/49 ca trong 5 tệp. [Log Vitest và V8](../minh-chung/log/web-recheck-2026-12-09.log) | Kiểm quyền, mã băm, CSV, ngoại lệ, toàn vẹn, thông báo và hướng dẫn. |
| Web thông báo trên thanh điều hướng | 11/11 ca trong 1 tệp. [Log](../minh-chung/log/web-notification-recheck-2026-12-09.log) | Kiểm hook, nút mở thông báo và đích điều hướng được truyền vào. |
| Build Web | Thành công. [Log build](../minh-chung/log/web-build-recheck-2026-12-09.log) | TypeScript và Vite ở 545b0af. |

Lượt trước `pnpm.cmd coverage` toàn Web trên checkout d6f159c có 768/774 ca đạt. Năm ca hết thời gian 15 giây và một ca kiểm tra lịch sử Git gặp lỗi quyền sở hữu repo. Chạy lại sáu ca riêng với giới hạn 60 giây, tối đa hai worker và `safe.directory` trong tiến trình kiểm Git thì cả sáu đạt. Kết quả độ phủ của toàn bộ lượt local chưa được xác nhận. Độ phủ Audit và số CI lịch sử của Web được ghi riêng theo phạm vi.

```powershell
# Chạy tại btl-backend-audit
pnpm.cmd test
# Chạy tại btl-frontend
pnpm.cmd exec vitest run src/features/audit src/features/guide/GuidePage.test.tsx --pool=threads --maxWorkers=2 --testTimeout=60000
```

Trong môi trường Windows có chủ repo khác tài khoản chạy test, lượt Audit dùng `GIT_CONFIG_COUNT=1`, `GIT_CONFIG_KEY_0=safe.directory` và `GIT_CONFIG_VALUE_0=D:/btl/btl-backend-audit` cho riêng tiến trình. [Cấu hình test Audit](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/package.json#L13)

Kiểm tra bộ Postman `TV6 — Audit` ngày 04/12 trên Audit `d84cc54` đạt 14/14 request và 27/27 assertion. Chạy lại thư mục cùng tên trong collection trên stack demo, điền biến môi trường cục bộ trước khi chạy. [Kết quả và phiên bản](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/experiments/TV6.md#L390) · [Collection](https://github.com/Tunhoclaptrinh/smart-contract-services/blob/f6ad483/postman/smart-contract.postman_collection.json)

```powershell
Set-Location btl-backend
newman run postman/smart-contract.postman_collection.json -e postman/local.postman_environment.json --folder 'TV6 — Audit'
```

### 7.2 Web nâng cao mục e — Lighthouse, kiểm thử và độ phủ

### Hai lượt Lighthouse do TV6 tự đo

Ngày 09/12/2026, TV6 dùng Lighthouse trong Chrome DevTools để kiểm tra `/audit/overview` trên máy cục bộ. Bản preview sau build đạt **98 điểm Performance**, với FCP **1,2 giây** và LCP **1,8 giây**. Mỗi cột dưới đây là một lượt đo thủ công. [Bản chép số liệu từ ảnh](../thi-nghiem/ket-qua/lighthouse-tv6-tu-do-2026-12-09.json)

| Chỉ số | Dev · cổng 5183 · 16:29:42 | Preview sau build · cổng 4188 · 16:52:47 |
| --- | ---: | ---: |
| Performance | 25 | 98 |
| Accessibility | 100 | 100 |
| Best Practices | 100 | 100 |
| SEO | 91 | 92 |
| First Contentful Paint (FCP) | 76,7 s | 1,2 s |
| Largest Contentful Paint (LCP) | 151,4 s | 1,8 s |

Màn Tổng quan trong hai ảnh hiển thị 2.039 và 2.060 mục Nhật ký. Ảnh preview hiển thị khung thiết bị 384 × 650 px. Mức chênh **73 điểm Performance** mô tả hai lần đo ở chế độ chạy và thời điểm khác nhau. Ảnh chụp thiếu cấu hình Lighthouse, TBT, CLS và lượng JavaScript truyền tải. Muốn định lượng tác động riêng của tối ưu mã, cần đo hai bản build với cùng dữ liệu và cấu hình Lighthouse.

### Lượt đo Mobile trên bản preview của nhánh tối ưu

Web nhánh thử tại `7a0aed8` có đường khởi động gọn cho lần mở trực tiếp `/audit/overview` trên màn tối đa 991 px, với phiên kiểm toán viên hợp lệ và quyền đọc nhật ký. Các API `/auth/me`, `/audit/overview` và `/audit-entries` được gọi khi vào trang. Chế độ giao diện đầy đủ có đường dẫn `/audit/overview?workspace=full`. Nhánh chính tra được cục bộ là `fc5a5dc`. [Điểm vào](https://github.com/Tunhoclaptrinh/smart-contract-web/blob/7a0aed8/src/main.tsx#L3) · [Điều kiện quyền và dữ liệu](https://github.com/Tunhoclaptrinh/smart-contract-web/blob/7a0aed8/src/features/audit/overview-entry.ts#L42)

Lighthouse 13.6.0 chạy ba lượt Mobile với throttling mô phỏng trên preview cổng 4188. Ba API trả HTTP 200 ở cả ba lượt. Ba lượt này dùng bộ đo tự động riêng. Ảnh DevTools 98 điểm thuộc lượt tự đo trong bảng trên. [Kịch bản đo](https://github.com/Tunhoclaptrinh/smart-contract-web/blob/7a0aed8/docs/kich-ban/tv6-audit-workspace.md#L24) · [Ba lượt và trung vị](../thi-nghiem/ket-qua/lighthouse-overview-preview-2026-12-09.json)

| Chỉ số | Kết quả |
| --- | --- |
| Performance từng lượt | 90, 99, 99 |
| Performance trung vị | 99 |
| FCP và LCP trung vị | Cùng khoảng 0,62 s |
| TBT trung vị | 129,5 ms |
| CLS trung vị | 0 |
| JavaScript truyền tải | 29.583 byte |

![Tổng quan gọn trên nhánh tối ưu ở 390 px](../minh-chung/anh/LT-e-1-tong-quan-nhanh-390.png)

*Hình e.1. Màn Tổng quan ở 390 px, ảnh kiểm giao diện lưu riêng của nhánh tối ưu. Số Lighthouse ở bảng dùng tệp kết quả đo.*

Chạy lại hai tệp kiểm Audit và điểm vào gọn tại `7a0aed8` đạt 33/33 ca. Bộ kiểm xác nhận hành vi giao diện và điều kiện mở màn. Độ phủ 91,58% trong hồ sơ thuộc lần đo trên `545b0af`. [Log chạy lại](../minh-chung/log/web-overview-7a0aed8-2026-12-09.log)

### Các phép đo lịch sử

Baseline Lighthouse TV6 dùng Lighthouse 13.6.0, Chrome Headless Shell, cùng fixture và cache JavaScript trống, trung vị ba lần mỗi build. Log lịch sử đặt tên cấu hình `eager` và `lazy`. Hash riêng của hai bản fixture chưa được ghi trong kết quả. [Sáu mẫu đo](../thi-nghiem/ket-qua/lighthouse-results.json) · [Phương pháp đo](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/experiments/TV6.md#L51)

| Bản build | Performance | LCP | TBT | CLS | JS truyền tải khi mở Tổng quan |
| --- | ---: | ---: | ---: | ---: | ---: |
| Nạp tĩnh màn Audit | 50 | 5.511 ms | 965 ms | 0,00003 | 599.061 B |
| Nạp lười từng route Audit | 50 | 5.639 ms | 921 ms | 0,00003 | 600.769 B |

![Báo cáo Lighthouse khi các màn Audit nạp tĩnh](../minh-chung/anh/LT-e-1-lighthouse-truoc.png)

*Hình e.2. Lighthouse mobile, lượt 2 của bản nạp tĩnh. Ảnh chụp bản báo cáo dựng từ JSON gốc. Bảng lấy trung vị của cả ba lượt.*

![Báo cáo Lighthouse khi các màn Audit nạp theo route](../minh-chung/anh/LT-e-2-lighthouse-sau.png)

*Hình e.3. Lighthouse mobile, lượt 2 của bản nạp lười. Ảnh chụp bản báo cáo dựng từ JSON gốc.*

LCP là thời gian đến khi phần tử nội dung lớn nhất được hiển thị, TBT là tổng thời gian luồng chính bị chặn và CLS đo độ dịch chuyển bố cục. Đợt đo ghi TBT giảm 44 ms, LCP tăng và điểm Performance giữ 50. Vì vậy kết quả cho thấy đánh đổi khi tách bundle. Route nạp lười hiện được cài ở Web. [Mã route](https://github.com/Tunhoclaptrinh/smart-contract-web/blob/d6f159c/src/router.tsx#L84)

Ở lượt độc lập ngày 04/12, nhóm đo `/audit/overview` ở Web `98223c6`, Vite Preview qua gateway Docker, tài khoản `AUDITOR`, Lighthouse mobile với ba phiên Chrome mới. Trung vị Performance **43**, LCP **4.292,0573 ms**, TBT **835 ms**, CLS **0,2499006711**, JS truyền tải **712.204 B**. Phép đo dữ liệu Docker mô tả hiện trạng của lượt đó. Bảng trước/sau phía trên dùng cùng fixture riêng. [JSON phép đo](../thi-nghiem/ket-qua/lighthouse-2026-12-04-summary.json) · [Cấu hình và các mẫu](https://github.com/Tunhoclaptrinh/smart-contract-services/blob/f6ad483/docs/bao-cao/TV6.md#L255)

```powershell
# Bản production dùng Vite Preview, mở ba phiên Chrome với dữ liệu demo như sổ thí nghiệm.
pnpm.cmd build
pnpm.cmd exec vite preview --host 127.0.0.1 --port 4178
# Trong DevTools Lighthouse, chọn Mobile và đo /audit/overview với phiên AUDITOR.
```

Lượt Node V8 ngày 08/12 tại Audit `a39b844` ghi **91,47% dòng**, **82,43% nhánh**, **97,47% hàm** trên ba module JS `audit-service`, `anchor-attestations`, `broker-queues`. Riêng `broker-queues` đạt 17,78% dòng. HTTP chạy ở tiến trình con ngoài phạm vi báo cáo này. [Log V8](../minh-chung/log/tv6-2026-12-08-audit-coverage.log) · [Phạm vi đo](https://github.com/Tunhoclaptrinh/smart-contract-services/blob/f6ad483/docs/bao-cao/TV6.md#L232)

CI Web ngày 08/12 tại `cd9c934`, run `48013843864`, ghi 742/742 test đạt, độ phủ **87,31% câu lệnh**, **79,31% nhánh**, **87,60% hàm** và **88,62% dòng**. Chạy lại bằng `pnpm.cmd coverage`. Phạm vi cấu hình chỉ gồm state, `Can.tsx`, thư viện chung và `lib`/`hooks` của tính năng. Các số đó mô tả phạm vi CI chung. [Lượt CI Web](https://github.com/Tunhoclaptrinh/smart-contract-web/actions/runs/48013843864) · [Cấu hình Vitest](https://github.com/Tunhoclaptrinh/smart-contract-web/blob/d6f159c/vite.config.ts#L84)

V8 đo lại ngày 09/12 trên Web `545b0af`, với 49/49 ca Audit và Hướng dẫn. Trên các tệp TSX thuộc thư mục Audit, kết quả là **89,56% câu lệnh** (206/230), **78,69% nhánh** (229/291), **85,21% hàm** (98/115) và **91,58% dòng** (196/214). Nhóm test chạy có cả Hướng dẫn, phạm vi đo chỉ lấy tệp TSX của Audit. Bản `d6f159c` ghi 92,41% dòng (195/211) với nhóm test Audit riêng, giữ làm kết quả lịch sử. Hai lượt dùng phiên bản và tập test khác nhau. [Log rà soát](../minh-chung/log/web-recheck-2026-12-09.log) · [Log lịch sử](../minh-chung/log/web-audit-coverage-2026-12-09.log)

```powershell
pnpm.cmd exec vitest run src/features/audit src/features/guide/GuidePage.test.tsx --pool=threads --maxWorkers=2 --testTimeout=60000 --coverage --coverage.include='src/features/audit/**/*.tsx' --coverage.exclude='**/*.test.tsx'
```

```powershell
# Sau khi build, chạy tại btl-backend-audit/service
node --experimental-test-coverage --test-coverage-include='dist/*.js' --test test/*.test.mjs
```

### 7.3 Microservices §5.4 và §6.2 — F4 và đối chiếu phép đo nhóm

Thử ngày 05/12 trên project `tv6-final`, repo cha `95fa7de`, Signing `85361c4`, Execution `8702c41`, Audit `2686297`. Hai lượt dùng cùng quy trình ký có xác nhận thiết bị, mỗi lượt tạo một hợp đồng riêng. Tính phục hồi từ lúc yêu cầu bật Execution đến lần đọc đầu tiên thấy đủ mốc. [Sổ thí nghiệm](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/experiments/TV6.md#L417) · [JSON đối chứng](../thi-nghiem/ket-qua/tv6-2026-12-05-baseline.json) · [JSON gây lỗi](../thi-nghiem/ket-qua/tv6-2026-12-05-outage.json)

| Lượt | Hợp đồng | E2E | Tin chờ lúc Execution dừng | Mốc thực nhận | Hợp đồng mất | DLQ tăng | Thời gian phục hồi |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Đối chứng | `B010-2026-0001` | 10/10 | — | 4/4 | 0 | 0 | — |
| Dừng Execution trước chữ ký cuối | `B010-2026-0002` | 10/10 | 2 | 4/4 | 0 | 1 | 15,275 giây |

Ở lượt dừng, hợp đồng vẫn về `ACTIVE`, Audit có đúng một mục nhập và UUID `8c346118-a134-4271-bd4c-c3e73f9dcb3e` vào `execution.contracts.dlq` sau ba lần xử lý. Cả hai lượt dùng cấu hình hiện hành có broker. Mẫu có một hợp đồng mỗi lượt, đủ để đối chiếu hành vi quan sát được. Số hợp đồng mất nếu bỏ cơ chế hàng đợi, p95 trong lúc dừng và tỷ lệ lỗi dưới tải lớn chưa đo. [Kịch bản F4](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/experiments/signed-f4.mjs) · [Kết quả gốc](../thi-nghiem/ket-qua/tv6-2026-12-05-outage.json)

```powershell
# Đặt URL và biến tài khoản thử theo sổ thí nghiệm, dùng project Compose riêng.
# Chạy từ btl-backend-audit sau khi stack demo có dữ liệu mẫu.
node service/experiments/signed-f4.mjs --project tv6-final --baseline --out .data/f4-baseline.json
node service/experiments/signed-f4.mjs --project tv6-final --out .data/f4-outage.json

# Sau phục hồi, đo riêng đường đọc nhật ký với token AUDITOR của stack thử.
$env:SCENARIO = 'F4'
$env:WORKLOAD_PATH = '/audit-entries'
$env:VUS = '2'
$env:DURATION = '30s'
$env:EXPECTED_STATUSES = '200'
k6 run --summary-export .data/f4-k6.json service/experiments/audit.k6.js
```

k6 sau phục hồi ngày 05/12 đạt **56/56 HTTP 200**, **0% lỗi**, **p95 159,12 ms**, 2 người dùng ảo trong 30 giây. Phép đo baseline ngày 03/12 khi stack hoạt động đạt **59/59**, **0% lỗi**, **p95 57,1 ms**. Hai phép đo khác ngày và điều kiện. Báo cáo dùng 15,275 giây cho thời gian phục hồi Execution ở F4. [k6 ngày 05/12](../thi-nghiem/ket-qua/tv6-2026-12-05-k6.json) · [k6 ngày 03/12](../thi-nghiem/ket-qua/tv6-k6-audit-baseline-2026-12-03.json)

Mã F1–F4 dưới đây theo thí nghiệm nghiệp vụ. Bộ TV1 có các thử nghiệm TN và bộ kiểm tầng nền cũng dùng mã F. Khi ghép báo cáo cần giữ tên tình huống cùng mã. [Thiết kế thí nghiệm nhóm](https://github.com/Tunhoclaptrinh/smart-contract-services/blob/f6ad483/docs/PHAN_TICH_THIET_KE.md#L275) · [Thử nghiệm TV1](../tai-lieu/06_THU_NGHIEM_LOI.md)

| Mã nhóm | Tình huống và bằng chứng đưa vào bản ghép |
| --- | --- |
| F1 · TV4 | Lượt bàn giao 09/12 với Decision giả lập trả HTTP 503. Execution nhận 5/5 lượt ghi chứng từ, p95 14,0 ms. Cả 5 mốc chờ chấm. Sau khi gỡ 503, cả 5 mốc lưu RELEASE từ phản hồi giả lập và vào ELIGIBLE_FOR_PAYMENT sau 10.019,8 ms, còn 0 mốc chờ và 0 HOLD. [Bàn giao F1](https://github.com/Tunhoclaptrinh/smart-contract-services/blob/6d1d43a/docs/bao-cao/TV6.md#L56) · [Mã kiểm F1](https://github.com/Tunhoclaptrinh/smart-contract-services-execution/blob/a1a858a/service/test/executions.test.mjs#L1797) |
| F2 · TV5 | Phase 2.21, Bank Simulator chậm 5 s và cấu hình lỗi 30% (S4). Cả 20/20 lời gọi đầu hết hạn, p95 4.212,29 ms. Worker đối soát đủ 20/20 sau 2.841,44 ms tính từ batch cuối. Có 15 SETTLED, 5 FAILED (25% quan sát) và 0 quyết toán trùng. Lượt này dùng Payment, PostgreSQL và RabbitMQ thật, upstream Execution và Decision giả lập. [Báo cáo TV5](https://github.com/Tunhoclaptrinh/smart-contract-services-payment/blob/22d00e1/docs/bao-cao/TV5_F2_PHASE221.md) · [Bảng số liệu](../thi-nghiem/ket-qua/tv5-f2-phase221-metrics.md) |
| F3 · TV3 | Lượt bàn giao 09/12 trên Signing `4bf5984`: dừng tiến trình sau khi Contract giả lập đã khóa hợp đồng và trước khi Signing nhận phản hồi. Có 1/1 hợp đồng ở SIGNING trước phục hồi, còn 0/1 sau khi mở khóa. Bản bàn giao ghi 2.215,8 ms từ khởi động lại đến UNLOCK. Lượt mở phiên tiếp theo trả HTTP 201. [Bàn giao F3](https://github.com/Tunhoclaptrinh/smart-contract-services/blob/6d1d43a/docs/bao-cao/TV6.md#L58) · [Mã kiểm F3](https://github.com/Tunhoclaptrinh/smart-contract-services-signing/blob/4bf5984/service/test/signing.test.mjs#L526) |
| F4 · TV6 | Execution dừng lúc kích hoạt hợp đồng (S2), số liệu ở bảng trên. |

**Phạm vi và cách đọc số liệu F1, F3.** Số 14,0 ms và 10.019,8 ms của F1 lấy từ bản bàn giao 09/12. Với 5 mẫu, ca kiểm dùng giá trị lớn nhất làm p95 theo cách lấy hạng gần nhất. Tài liệu Execution `a1a858a` ghi một lượt cục bộ khác với 5/5 yêu cầu HTTP 201, p95 49,3 ms và phục hồi khoảng 10,4 giây. TN4 của TV1 cũng là lượt riêng. [Execution SERVICE.md](https://github.com/Tunhoclaptrinh/smart-contract-services-execution/blob/a1a858a/service/SERVICE.md#L204) · [TN4](../thi-nghiem/ket-qua/tn4-decision-dung.json)

Lượt rà soát tại máy trên Execution `a1a858a` đạt 5/5 lượt ghi và chấm lại đủ 5 mốc. p95 ghi chứng từ là 76,5 ms và phục hồi mất 11.952,5 ms theo đồng hồ của ca kiểm. Giữ riêng phép đo này và số liệu bàn giao trong bảng. [Log chạy lại F1](../minh-chung/log/execution-recheck-f1-2026-12-09.log)

F3 trong bảng đo phục hồi sau khi khởi động lại. Kho tệp dùng cấu hình thử `S1_RECOVERY_DELAY_MS=1000` và `RECONCILE_INTERVAL_MS=100`. Hợp đồng trở về `AGREED` và saga ghi `S1_RECOVERY = COMPENSATED`. Một phép thử HTTP khác trên Signing `1711ebb` dùng hai nhóm 20 yêu cầu độc lập: nhóm mở khóa lỗi giữ 20/20 hợp đồng ở `SIGNING`, nhóm mở khóa thành công đưa 20/20 về `AGREED`. Với nhóm thành công, từ lúc gửi yêu cầu đến lúc xác nhận mở khóa, p50 là 4.224,4 ms và p95 là 4.800,5 ms. Hai ca dùng mốc bắt đầu đo khác nhau. [Kịch bản so hai nhóm](https://github.com/Tunhoclaptrinh/smart-contract-services-signing/blob/1711ebb/service/test/signing.test.mjs#L618) · [Log hai nhóm](../minh-chung/log/signing-f3-2026-12-09.log)

Trên Signing `1711ebb`, thử lại ca khởi động lại sau khi build gói chung và service vẫn kết thúc bằng `TimeoutError`. Lượt rà soát này chưa xác nhận lại thời gian phục hồi của F3. [Log thử lại S1](../minh-chung/log/signing-recheck-s1-lan-2-2026-12-09.log)

**TN5 của TV1, đường Identity → Audit.** Ngày 08/12, repo cha `f3dc66b`, Identity `0ed8799`, Audit `4effb1c`. Cả hai cấu hình nhận đủ 50/50 khi chỉ dừng Audit vì queue vẫn tồn tại. Khi dừng RabbitMQ, cấu hình phát một lần mất 50/50. Cấu hình outbox và con trỏ nhận đủ 50/50 sau khi RabbitMQ phục hồi và Audit được khởi động lại. Trong lượt TN5 này, Audit được khởi động lại để đăng ký lại consumer sau khi broker phục hồi. Thử nghiệm đối chiếu này dùng script TN5 của TV1 với stack thử chuyên biệt theo tài liệu. [Log TN5](../thi-nghiem/ket-qua/tn5-broker-dung.json) · [Cách chạy và giới hạn](../tai-lieu/06_THU_NGHIEM_LOI.md)

### 7.4 Nghiệm thu tích hợp với các service nguồn

| Ngày và phiên bản | Ca kiểm, kết quả và cách tra lại |
| --- | --- |
| 07/12 · Execution `412f4ba`, Decision `653d8be`, Audit `a39b844` | `scripts/e2e.mjs` đạt 10/10 trên stack thử nghiệm với dịch vụ ký mô phỏng. Decision trả `HOLD`. Hai hash trong phong bì khớp hồ sơ đánh giá. Hai người được phân công nhận mỗi người 1 thông báo, hai tài khoản đối chứng nhận 0, giao lại cùng UUID giữ số đếm và đúng 1 mục. Kiểm 7/7 nguồn và CSV có metadata sự kiện. [Kịch bản và phiên bản còn lại](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/experiments/TV6.md#L497) · [JSON tổng hợp](../thi-nghiem/ket-qua/tv6-2026-12-07-decision-e2e.json) |
| 08/12 · repo cha `f3dc66b`, Contract `2b4050f`, Signing `d93f550`, Execution `e6d2a0c`, Decision `f4dee75`, Payment `becbfef`, Audit `4effb1c`, Identity `0ed8799` | Hợp đồng `B010-2026-0006` đạt 10/10, 4/4 mốc. Hai lệnh chi được tạo, lúc gửi nhận 504 do Bank Simulator chậm, sau đối soát lần lượt `SETTLED` và `FAILED`. Kiểm sáu loại sự kiện Contract, Signing và Payment. Hai sự kiện chứng từ dùng tài liệu thật với yêu cầu xác minh mẫu. Mỗi tài khoản đã chọn trong danh sách nhận 1, đối chứng nhận 0, phát lại giữ đúng 1 mục mỗi UUID, 7/7 nguồn đạt kiểm tra toàn vẹn. [Các bước và số bản build](https://github.com/Tunhoclaptrinh/smart-contract-services/blob/f6ad483/docs/bao-cao/TV6.md#L145) · [JSON nghiệm thu](../thi-nghiem/ket-qua/tv6-2026-12-08-main-acceptance.json) |
| 08/12 · bản đối chứng Signing `19af373` và cấu hình Compose `3a9f3cc` | Nhà cung cấp tải PDF vào mốc và nộp bằng hai API đều trả 201. Signing phát `evidence.verified`, người nộp nhận 1 thông báo, chủ hợp đồng nhận 0, 7/7 nguồn đạt kiểm tra toàn vẹn. Trang Thông báo kiểm ở 1280 px và 390 px. [JSON kiểm](../thi-nghiem/ket-qua/tv6-main-evidence-upload.json) |
| 08/12 · Identity f5b6b62 | Đăng ký tổ chức demo phát `organization.registered`. Sau phát lại, Audit có đúng 1 mục, 0 thông báo do thiếu danh sách người nhận và 7/7 nguồn đạt kiểm tra. [JSON Identity](../thi-nghiem/ket-qua/tv6-organization-registration.json) |
| 08/12 · thử chứng từ lỗi trên stack demo | Hai API tải và nộp đều trả 201. Ca tệp thay đổi ghi `DOCUMENT_CHANGED`, nhà cung cấp nhận 1 thông báo và tài khoản đối chứng nhận 0. Audit trả 7 nguồn đạt. [JSON chứng từ lỗi](../thi-nghiem/ket-qua/tv6-main-evidence-fault.json) |
| 09/12 · stack tv6-latest | Đối chứng trước bảo vệ: hợp đồng B010-2026-0011 đạt 10/10, ACTIVE, 4/4 mốc, đúng 1 mục nhập, thiếu 0 hợp đồng, DLQ tăng 0. Lượt neo riêng báo 7 nguồn đạt, trong đó 5 nguồn được neo Ed25519. [JSON đối chứng](../thi-nghiem/ket-qua/tv6-defense-baseline.json) · [JSON neo](../thi-nghiem/ket-qua/tv6-latest-main-anchor.json) |

Payment `f2967f5` đã bổ sung nhà cung cấp payOS. Cấu hình mặc định trong mã chọn `SIMULATOR`. Bằng chứng F2 và hai lệnh chi đối chứng ở trên đều thuộc Bank Simulator. [Cấu hình nhà cung cấp](https://github.com/Tunhoclaptrinh/smart-contract-services-payment/blob/f2967f5/service/src/bank-simulator/bank-provider.ts#L29)

Chỉ số `ok` phản ánh kết quả kiểm tra nguồn theo dữ liệu hiện có, kể cả nguồn rỗng. Đọc `sealed` để biết số mục đã niêm phong, `anchor` để biết kết quả đối chiếu đầu chuỗi và `attestation` để biết trạng thái chữ ký. Ngày 09/12 có 7 nguồn trả `ok: true` và 5 nguồn nằm trong lô neo Ed25519. [OpenAPI Audit](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/openapi.yaml#L110)

## 8. Đánh đổi và hạn chế

| Vấn đề | Phương án cân nhắc | Lựa chọn và lý do | Chi phí hoặc giới hạn |
| --- | --- | --- | --- |
| Nhật ký phân tán | Gọi từng service lúc đọc hoặc sao chép qua bus | Giữ bản sao tập trung để bộ lọc và đối chiếu liên service có một điểm đọc. [Collector](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-service.ts#L245) | Dữ liệu đến trễ khi consumer dừng. Phải theo dõi backlog và quản lý bản sao. |
| Giao lại sự kiện | Dựa vào lần giao đầu hoặc dùng khóa chống trùng | Kết hợp UUID phong bì, khóa bản gốc và khóa người nhận để chịu lỗi khi phát lại. [Khóa và giao dịch](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-service.ts#L167) | Quản lý dấu xử lý và phải đối soát khi cùng khóa gốc có hai nội dung. |
| Tin lỗi trong queue | Gửi lại vô hạn hoặc cô lập sau giới hạn | Thử tối đa ba lần khi trình xử lý sự kiện báo lỗi. Phong bì sai định dạng được cô lập ngay. Chỉ phát lại tin có metadata hợp lệ. [Bus](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/packages/nest-common/src/bus.ts#L250) | Cần người vận hành và quyền quản trị broker. Broker Management có giới hạn thời gian chờ. Trong TN5, khởi động lại Audit để đăng ký lại consumer sau sự cố broker. |
| Sửa bản sao hoặc cắt chuỗi | Chỉ kiểm hash nội bộ hoặc thêm neo được ký | Kiểm chuỗi tại Audit và dùng Signing ký đầu chuỗi để có khóa chứng thực riêng. [Neo ký](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/anchor-attestations.ts#L78) | Phụ thuộc khóa theo `keyId` và khả năng truy cập Signing. Các mục sau mốc neo vẫn được kiểm chuỗi và sẽ được ràng buộc bằng chữ ký khi có lần neo mới bao phủ chúng. Chế độ độc lập có thể lưu neo nội bộ chưa ký. |
| Bảo mật thông báo và báo cáo | Gửi cả tổ chức hoặc theo danh sách nghiệp vụ. Xuất CSV thô hoặc CSV metadata. | Service nguồn chốt người nhận, Audit chỉ gửi theo ID và giới hạn CSV vào trường truy vết. [Nhận sự kiện](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-service.ts#L191) · [CSV](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-service.ts#L264) | Danh sách thiếu khiến sự kiện chỉ để lại nhật ký. CSV cần lọc hoặc thu hẹp dữ liệu nếu vượt giới hạn. |
| Chi phí tải Web | Nạp tĩnh các trang hoặc tách theo route | Tách route để các trang có thể nạp khi cần. [Khai báo route](https://github.com/Tunhoclaptrinh/smart-contract-web/blob/d6f159c/src/router.tsx#L84) | Đo lịch sử cho thấy TBT giảm trong khi LCP tăng và điểm tổng giữ nguyên. Lượt tự đo ngày 09/12 trên preview ghi 98 điểm Performance cho Tổng quan. Độ phủ Web chỉ phản ánh các đường dẫn được cấu hình. [Số liệu tự đo](../thi-nghiem/ket-qua/lighthouse-tv6-tu-do-2026-12-09.json) |

**Khai báo AI cho báo cáo Microservices.** Codex hỗ trợ đối chiếu tài liệu và mã nguồn, tìm vị trí dẫn, tổng hợp log và biên soạn bản Markdown. Kết quả đo ghi theo nguồn từng lượt ở mục 7. Các ảnh đã đánh dấu chỉ thêm chỉ dẫn đọc hình.

## 9. Mười câu vấn đáp

| Câu hỏi | Trả lời ngắn | Mở mã |
| --- | --- | --- |
| 1. Vì sao đọc nhật ký qua HTTP, còn ghi từ nguồn qua RabbitMQ? | Người dùng cần phản hồi của bộ lọc ngay. Việc thu thập, sao chép và xử lý thông báo tiếp tục riêng với giao dịch nghiệp vụ. | [Controller:26](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-controller.ts#L26) · [Consumer:148](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-service.ts#L148) |
| 2. Cùng một mục gốc đến bằng hai UUID thì sao? | So cặp nguồn và ID gốc. Hai nội dung giống nhau giữ một bản, khác nhau báo xung đột và giữ bản đã nhận. | [Service:167](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-service.ts#L167) |
| 3. Vì sao có cả `source` và `eventSource`? | `source` xác định chuỗi dùng để xác minh. `eventSource` chỉ nơi phát nghiệp vụ, ví dụ Decision phát và Audit niêm phong nội bộ. | [Service:191](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-service.ts#L191) |
| 4. Đổi một ký tự trong hộp đối chiếu chứng minh điều gì? | Hai giá trị tham chiếu khác nhau. Để kết luận về dữ liệu lưu, kiểm toán viên yêu cầu xác minh chuỗi và chứng thực neo. | [Kiểm nhập mã](https://github.com/Tunhoclaptrinh/smart-contract-web/blob/d6f159c/src/features/audit/audit.test.tsx#L254) · [Verify:342](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-service.ts#L342) |
| 5. Audit thực sự kiểm chữ ký neo thế nào? | Chuẩn hóa lô và tính digest, tra khóa theo `keyId`, đối chiếu định danh khóa rồi xác minh Ed25519 trên byte của digest. | [Chứng thực:46](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/anchor-attestations.ts#L46) · [Kiểm khóa:106](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/anchor-attestations.ts#L106) |
| 6. Cùng tổ chức có mặc định cùng nhận thông báo không? | Quyền đọc inbox gắn với chính tài khoản. Chỉ ID trong `recipientIds` có thông báo. | [Tạo thông báo:215](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-service.ts#L215) · [Đọc inbox:426](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-service.ts#L426) |
| 7. Phát lại DLQ gửi đi đâu và lúc nào bỏ bản cũ? | Gửi trực tiếp về queue gốc, đợi broker xác nhận publish rồi xác nhận mục cũ. | [Bus:347](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/packages/nest-common/src/bus.ts#L347) |
| 8. Bằng chứng nào cho thấy outbox và queue có vai trò riêng? | F4 cho thấy queue giữ gói trong lúc Execution dừng. TN5 dừng cả broker cho thấy outbox giữ mục chưa phát đến lúc broker phục hồi. | [Outbox:104](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/packages/nest-common/src/outbox.ts#L104) · [TN5](../thi-nghiem/ket-qua/tn5-broker-dung.json) |
| 9. Đo 15,275 giây như thế nào? | Từ yêu cầu bật Execution đến lần đọc đầu tiên đủ bốn mốc. Kịch bản k6 đo riêng đường đọc nhật ký sau lúc phục hồi và cho p95 159,12 ms. | [Công cụ F4](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/experiments/signed-f4.mjs) · [JSON F4](../thi-nghiem/ket-qua/tv6-2026-12-05-outage.json) |
| 10. Ai có quyền đọc, kiểm toàn hệ, tải CSV hoặc phát lại? | `AUDITOR` có quyền đọc toàn hệ, kiểm và tải. `ADMIN_AUDITOR` đọc theo tổ chức. `SYSTEM_ADMIN` quản lý DLQ và tạo neo. API kiểm quyền tại từng route. | [Controller:26](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-controller.ts#L26) · [Ma trận quyền:655](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/packages/contracts/permissions.json#L655) |
