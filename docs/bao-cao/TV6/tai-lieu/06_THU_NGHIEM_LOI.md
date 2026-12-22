# Thử nghiệm lỗi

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

## Nghiệm thu liên service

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
