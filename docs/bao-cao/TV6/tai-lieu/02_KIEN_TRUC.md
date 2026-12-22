# Kiến trúc Audit

## Giao tiếp

Web gọi HTTP đồng bộ qua gateway để đọc, kiểm chuỗi và xuất CSV. Audit gọi Signing đồng bộ khi cần ký hoặc lấy khóa để trả kết quả xác minh. Ba đường bất đồng bộ qua RabbitMQ là bản sao nhật ký nguồn đến Audit, sự kiện nghiệp vụ đến Audit để ghi dấu và tạo thông báo, và `contract.activated` đến Execution để nhập mốc. Producer phát lên exchange và consumer xử lý theo queue. Audit bỏ qua bản sao tự phát của nó để tránh vòng lặp. [Bảng sự kiện mẫu TV1](../tai-lieu/02_KIEN_TRUC.md) · [Audit consumer](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-service.ts#L148) · [Thiết kế S2](https://github.com/Tunhoclaptrinh/smart-contract-services/blob/f6ad483/docs/PHAN_TICH_THIET_KE.md#L198)



## Dữ liệu

Audit sở hữu PostgreSQL `audit`, schema `audit`. Kiểm thử độc lập dùng kho file. Hai khóa liên hệ chính là UUID sự kiện và cặp nguồn–ID gốc. Audit tra tổ chức và đối tượng từ metadata đã nhận, không đọc trực tiếp kho nghiệp vụ của service khác. [Dữ liệu sở hữu](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/SERVICE.md#dữ-liệu-sở-hữu) · [Mô hình ghi](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-service.ts#L167)

| Collection hoặc kho | Trường và quan hệ |
| --- | --- |
| `audit-copies` | `source` và `entry` đã niêm phong gồm `seq`, `hash`, `prevHash` cùng metadata gốc. Một nguồn có nhiều mục. |
| `audit` | Chuỗi nội bộ. Sự kiện nghiệp vụ dùng ID `event:<UUID>`, `action`, `resource`, `recordId`, `eventSource`, `organizationId`, `requestId`. `source=audit` là chủ chuỗi, còn `eventSource` là service phát. |
| `anchor-jobs` | Một lô neo gồm `id`, `createdAt` và nhiều đầu chuỗi. Mỗi đầu có `source`, `seq`, `hash`, `merkleRoot`. Chứng thực gồm digest, chữ ký, thuật toán, `keyId`. |
| `notifications` | Một sự kiện có thể có nhiều người nhận. ID `<UUID>:<recipientId>`, `subject`, `type`, `readAt` và `simulatedEmailAt`. |
| `processed-messages`, RabbitMQ `*.dlq` | Consumer lưu dấu chống trùng. DLQ do broker lưu, Audit cung cấp metadata và thao tác phát lại trong cùng virtual host. |



## Trạng thái


- **Chuỗi** được tính lại theo thứ tự `seq`. Mỗi mục phải có SHA-256 đúng và `prevHash` khớp mục trước. Bản neo giúp nhận ra chuỗi bị cắt trước mốc neo hoặc phân kỳ tại mốc neo. Khi có nhiều lô, Audit ưu tiên neo có chữ ký mới nhất của nguồn. Chứng thực có thể là `VERIFIED`, `INVALID`, `UNAVAILABLE`, `UNSIGNED` hoặc `null` khi chưa có neo. [Kiểm chuỗi](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-service.ts#L303) · [Kiểm chữ ký](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/anchor-attestations.ts#L106)
- **Thông báo** bắt đầu với `readAt=null`, chuyển sang thời điểm đọc khi chủ thông báo bấm đánh dấu. Lần gọi tiếp giữ thời điểm đã ghi. [Đánh dấu đọc](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-service.ts#L426)
- **Tin broker** được nhận và xác nhận khi xử lý xong. Lỗi xử lý dẫn đến thử lại rồi vào DLQ. Khi phát lại được, broker xác nhận publish về queue gốc trước khi mục DLQ cũ được xác nhận. [Consumer RabbitMQ](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/packages/nest-common/src/bus.ts#L250) · [Phát lại](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/packages/nest-common/src/bus.ts#L347)
