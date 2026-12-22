# Kiểm thử, demo và vấn đáp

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

## Demo L7

1. **Ghi và tra nhật ký.** Service nguồn ghi nhật ký và niêm phong mục. Relay đọc tiếp từ con trỏ và phát `audit.entry`. Audit kiểm mục và lưu bản sao nguyên vẹn. Khi kiểm toán viên lọc theo nguồn, Web gọi qua gateway rồi mở chi tiết mục để đối chiếu `requestId`, `hash` và `prevHash`. Nếu relay phát cùng mục với UUID mới, khóa nguồn–ID gốc vẫn nhận diện bản sao. [Outbox](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/packages/nest-common/src/outbox.ts#L104) · [Consumer](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-service.ts#L167)
2. **Ghi thông báo.** Decision, Signing, Contract, Execution hoặc Payment phát sự kiện với đối tượng nhận đã chốt từ nghiệp vụ. Audit ghi metadata và thông báo trong một giao dịch lưu trữ. Thành viên mở Thông báo và đánh dấu đã đọc. Giao lại cùng UUID giữ nguyên số mục và số thông báo. Nếu sai kiểu `recipientIds`, consumer đưa tin vào đường thử lại. [Giao dịch](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-service.ts#L191) · [Nghiệm thu nguồn nhận](https://github.com/Tunhoclaptrinh/smart-contract-services/blob/f6ad483/docs/bao-cao/TV6.md#L145)
3. **Kiểm chuỗi và neo.** Quản trị tạo lô đầu chuỗi. Audit tính SHA-256 trên JSON chuẩn hóa của lô và nhận chữ ký Ed25519 từ Signing. Kiểm toán viên bấm **Kiểm tra lại**, Audit tính lại chuỗi và kiểm chữ ký với khóa công khai theo `keyId`. Mục có mã sai hiển thị nguồn sai lệch. Nếu Signing đã được cấu hình mà không lấy được bằng chứng, API báo trạng thái chưa xác minh được hoặc lỗi khi tạo neo. [Tạo neo](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-service.ts#L388) · [Chuẩn hóa và ký](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/anchor-attestations.ts#L46)
4. **Lỗi F4.** Dừng Execution trên stack thí nghiệm trước bước ký cuối. Signing và Contract hoàn tất kích hoạt, queue giữ gói hợp lệ cùng một gói demo lỗi. Sau khi Execution bật lại, gói hợp lệ nhập mốc và gói sai được thử ba lần rồi chuyển sang DLQ. Quản trị mở hàng đợi và đối chiếu queue gốc, UUID, số lần thử. [Quy trình F4](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/experiments/TV6.md#L178)

**Trình bày trong ba phút.** Dành 45 giây cho mỗi bước. Trong Nhật ký, so `prevHash` của mục kế tiếp với `hash` của mục trước, sau đó đổi một ký tự. Trong Toàn vẹn, kiểm lại và chỉ sang trạng thái chứng thực. Khi chuyển sang Thông báo, dùng hai phiên demo để trình bày số đếm của người nhận và đối chứng. Kết thúc tại DLQ bằng bảng F4. Nếu khách muốn xác minh PDF đã ký, chuyển sang trang xác minh công khai của TV3 với SHA-256 của tệp. Dùng vai `AUDITOR` và `SYSTEM_ADMIN` trong các phiên riêng, tài khoản mẫu lấy mật khẩu từ biến `seedPassword`. [Kịch bản mã băm](https://github.com/Tunhoclaptrinh/smart-contract-web/blob/d6f159c/docs/kich-ban/tv6-doi-chieu-ma-bam.md) · [Kịch bản trình bày](../minh-chung/HUONG_DAN_TV6.md)

**Slide 5** dùng §4.3 để trình bày Web đọc đồng bộ, Audit gọi Signing khi tạo hoặc kiểm neo và ba đường sự kiện qua broker. **Slide 7** dùng bảng F4 ở §7.3 kèm ảnh DLQ ở §6. Nhấn mạnh cách đo từ lúc bật Execution đến lúc thấy đủ bốn mốc.

## Mười câu vấn đáp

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
