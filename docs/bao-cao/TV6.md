# Báo cáo Thành viên 6 — Audit, thông báo và hàng đợi

**Hệ thống** Smart Contract Workflow (SCW). **Ngày cập nhật** 03/12/2026.

## Kiến trúc Microservices

### MS 2.4 · Đồng bộ và bất đồng bộ

Web gọi gateway để đọc nhật ký, xác minh chuỗi, tải báo cáo, xem thông báo và vận hành DLQ. Đây là đường HTTP đồng bộ vì người dùng chờ dữ liệu để thao tác tiếp. Với nghiệp vụ, service nguồn ghi trạng thái và mục audit vào kho của nó. Outbox relay chuyển sự kiện qua RabbitMQ, rồi audit đọc từ `audit.all`. Tách đường ghi nghiệp vụ khỏi consumer cho phép source tiếp tục hoàn tất giao dịch trong lúc audit tạm dừng. Chuỗi audit tập trung cập nhật sau khi consumer xử lý backlog.

```mermaid
flowchart LR
  W[Web] -->|HTTP| G[Gateway]
  G -->|Đọc, xác minh, xuất CSV| A[Audit]
  S[Service nguồn] --> P[(Kho nguồn và outbox)]
  P -.->|Relay phong bì v1| Q[RabbitMQ audit.all]
  Q -.-> A
  A --> D[(Kho audit)]
  Q -.->|Lỗi sau ba lần thử| L[DLQ]
```

### MS 4.1 · Timeout, thử lại và hành vi khi lỗi

| Đường xử lý | Giới hạn và xử lý lỗi |
| --- | --- |
| Gateway → service | Mặc định chờ 10 giây. Lỗi kết nối trả `503 UPSTREAM_UNAVAILABLE`, hết hạn trả `504 UPSTREAM_TIMEOUT`. Gateway không tự gọi lại thao tác nghiệp vụ. |
| Service → service qua `ServiceClient` | Mặc định 3 giây mỗi lần, tối đa hai lần thử lại cho lời gọi idempotent hoặc có khóa chống trùng. |
| Outbox → RabbitMQ | Lỗi publish giữ con trỏ ở mục chưa phát thành công để relay thử lại ở chu kỳ sau. |
| RabbitMQ → consumer | Tin lỗi được thử tối đa ba lần rồi chuyển vào DLQ. Các mục còn lại tiếp tục được xử lý. |
| Audit → RabbitMQ Management | Mỗi trang quản lý queue có giới hạn chờ 4 giây. Khi broker management không truy cập được, API báo `503 DLQ_BROKER_UNAVAILABLE`. |

### MS 4.3 · Chống trùng, tính toàn vẹn và DLQ

RabbitMQ có thể giao lại cùng một tin. Consumer dùng UUID của phong bì để chống trùng. Bản sao `audit.entry` dùng thêm cặp service nguồn và ID mục gốc, vì relay có thể phát cùng một mục với UUID phong bì mới. Nếu cùng khóa nguồn mà nội dung khác nhau, audit giữ bản đã nhận và báo xung đột. Kiểm toàn vẹn tính lại SHA-256 và kiểm chuỗi liên kết cho từng nguồn. Neo Merkle hiện lưu trong kho audit. Chứng thực độc lập qua signing cần hợp đồng `POST /attestations` và khóa công khai tin cậy.

Consumer đăng ký `#` và xử lý phong bì v1 theo metadata chung. `decision.made` có thể tạo thông báo cho `recipientIds`; `rule_set.published` vẫn để lại dấu truy vết khi không có người nhận. Dấu nghiệp vụ dùng chuỗi local do audit niêm phong, giữ nguồn phát riêng và không đưa payload vào báo cáo. Mỗi người nhận có tối đa một thông báo cho cùng UUID. Khi quản trị viên phát lại DLQ, chassis đưa tin về đúng queue gốc và chờ broker xác nhận publish trước khi bỏ mục DLQ cũ.

### MS 5.4 và 6.2 · Thiết kế và kết quả thí nghiệm

| Lượt | Kết quả quan sát |
| --- | --- |
| F4 identity → audit, 30/11 | Tắt audit, đăng nhập 100 lần rồi bật lại. Nhận đủ 100/100 mục, mất 0, DLQ tăng 0. Gửi 100 lượt mất 54,86 giây. Sau khi audit qua kiểm tra sức khỏe, mất 18,56 giây để đối chiếu đủ mục. |
| Đối chứng hợp đồng ký thật, 02/12 | E2E 10/10. Hợp đồng `B010-2026-0005` lên `ACTIVE`, execution nhận đủ 4 mốc, audit ghi đúng một mục nhập hợp đồng, DLQ tăng 0. |
| Thông báo tranh chấp, 02/12 | Mỗi sự kiện mở và giải quyết tạo một thông báo cho mỗi thành viên trong ba thành viên. Quản trị viên cùng tổ chức nhưng ngoài hợp đồng nhận 0. Nhà cung cấp thử giải quyết bị chặn HTTP 403. |
| Decision → audit và export, 03/12 | Dùng facts demo gọi decision trực tiếp qua gateway. Hai lượt gửi cùng facts trả cùng `evaluationId`. Audit ghi đúng một mục `decision.made` và một mục `rule_set.published`. Chuỗi audit hợp lệ. CSV có cả hai mục với `AUDITOR` và trả 403 cho `SYSTEM_ADMIN`, `ADMIN_AUDITOR`. |
| Baseline tải nhật ký k6, 03/12 | `GET /audit-entries` với 2 người dùng ảo trong 30 giây. 59/59 request đạt HTTP 200, tỷ lệ lỗi 0%, p95 57,1 ms. Stack chạy đầy đủ trong lượt đo này. |
| Chạy thử F4 trên luồng ký thật, 03/12 | Hai lượt Docker trên bản `main` đều đạt E2E 10/10. Đối chứng mất 0 hợp đồng và DLQ tăng 0. Khi dừng execution, hợp đồng `B010-2026-0002` vẫn lên `ACTIVE` và có 2 tin chờ. Sau khi bật lại, execution nhận đủ 4/4 mốc sau 9,81 giây, mất 0 hợp đồng, audit ghi đúng một mục nhập. DLQ tăng đúng 1 sau ba lần xử lý tin lỗi. |
| Chạy lại F4 sau cập nhật RBAC và dữ liệu demo, 03/12 | Backend `df691da` và identity `b8e16be`. Hai lượt E2E đều đạt 10/10. Hợp đồng `B010-2026-0004` vẫn lên `ACTIVE` khi execution dừng. Execution phục hồi sau 9.989 ms và nhận đủ 4/4 mốc, mất 0 hợp đồng. Audit ghi đúng một mục nhập và DLQ tăng đúng 1 sau ba lần xử lý tin lỗi. |

Lượt F4 ký thật dùng project Compose riêng. Dừng execution trước chữ ký cuối, gửi một phong bì hợp lệ chứa gói hợp đồng lỗi, rồi xác nhận hợp đồng hợp lệ đã `ACTIVE` và hai tin đang chờ. Tính thời gian phục hồi từ lúc yêu cầu bật lại execution đến lần đọc đầu tiên thấy đủ mốc. Kiểm đúng một mục audit và đối chiếu UUID gói lỗi trong DLQ. Lượt chính thức và số k6 dùng cho báo cáo cuối theo lịch sau 04/12.

## Lập trình Web nâng cao · Kiểm thử và hiệu năng

Các màn TV6 đọc theo quyền của phiên đăng nhập. Kiểm toán viên có thể đọc nhật ký toàn hệ và xác minh chuỗi. Kiểm soát viên chỉ đọc mục của tổ chức. Màn Ngoại lệ hiện báo trạng thái chờ API `GET /exceptions` từ execution. Tải CSV ở `GET /audit-entries/export` dùng quyền xuất và quyền đọc nhật ký, giữ trường truy vết, giới hạn 10.000 dòng và vô hiệu hóa công thức trong ô dữ liệu.

Bộ kiểm thử ngày 03/12 đạt 8/8 ca của service audit. Bộ test chassis và công cụ đạt 79/83 ca, 4 ca phụ thuộc môi trường PostgreSQL hoặc RabbitMQ được bỏ qua trong lượt chạy mặc định. Lượt tích hợp Docker ở bảng trên kiểm chứng riêng đường qua cả PostgreSQL và RabbitMQ.

Màn Nhật ký đã nối API CSV. Lượt kiểm bằng Chrome ngày 03/12 tải được 223 dòng theo bộ lọc `identity` và xác nhận tài khoản chỉ có quyền đọc bị vô hiệu nút tải ở 1280 px và 390 px. Ba ca kiểm riêng của chức năng tải CSV đều đạt. Sau khi cho chú thích Tổng quan xuống dòng, bộ kiểm mobile đạt 21/21 route, gồm Nhật ký và Tổng quan với 0 px tràn ngang.

PR giao diện #38 đã merge cùng kịch bản bấm thử và ảnh 1280 px, 390 px. Lượt chạy lại sau khi main cập nhật đã qua 14/14 tổ hợp kịch bản và kích thước. Bộ Postman `TV6 — Audit` đã đạt 11 request và 20 phép kiểm. Kết quả Lighthouse dưới đây là trung vị ba lần trên mỗi bản build, dùng cùng fixture và cache JavaScript trống.

| Bản build | Performance | LCP | TBT | CLS | JS tải để mở Tổng quan |
| --- | ---: | ---: | ---: | ---: | ---: |
| Nạp tĩnh các màn audit | 50 | 5.511 ms | 965 ms | 0,00003 | 599.061 B |
| Tách các route audit thành bundle lazy | 50 | 5.639 ms | 921 ms | 0,00003 | 600.769 B |

Trong mẫu này, TBT giảm khoảng 44 ms, LCP tăng khoảng 127 ms và tổng JS tải tăng khoảng 1,7 kB. Riêng tài nguyên JavaScript khai báo trong HTML giảm từ 595.108 xuống 593.483 byte gzip. Đây là số đo trên fixture local, với Lighthouse 13.6.0 và Chrome Headless Shell.

## Nguồn để ghép báo cáo và demo

- Kịch bản F4, số liệu chi tiết, chạy Postman và đối chiếu phiên bản nằm trong [sổ thí nghiệm TV6 của audit](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/main/service/experiments/TV6.md).
- Kịch bản bấm thử, ảnh giao diện và kiểm tra phân quyền nằm trong [PR web #38](https://github.com/Tunhoclaptrinh/smart-contract-web/pull/38).
- Công cụ F4, ca mô phỏng và chứng cứ thông báo tranh chấp nằm trong [PR audit #10](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/pull/10).
- Consumer sự kiện nghiệp vụ và xuất CSV đã merge qua [PR audit #11](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/pull/11). Nút tải CSV đã merge qua [PR web #59](https://github.com/Tunhoclaptrinh/smart-contract-web/pull/59).
