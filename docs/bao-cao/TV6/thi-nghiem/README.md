# Thí nghiệm TV6

| Ca | Kết quả |
| --- | --- |
| F4 đối chứng | [JSON](ket-qua/tv6-2026-12-05-baseline.json) |
| F4 dừng Execution | [JSON](ket-qua/tv6-2026-12-05-outage.json) · [Ảnh dựng từ kết quả](../minh-chung/anh/MS-5-2-ket-qua-f4.png) |
| k6 đọc Audit | [03/12](ket-qua/tv6-k6-audit-baseline-2026-12-03.json) · [05/12, sau khi phục hồi](ket-qua/tv6-2026-12-05-k6.json) |
| Lighthouse do TV6 tự đo | [Số chép từ hai ảnh Chrome DevTools](ket-qua/lighthouse-tv6-tu-do-2026-12-09.json), theo từng cổng và thời điểm hiển thị. |
| Lighthouse Mobile của nhánh tối ưu | [Ba lượt preview cổng 4188](ket-qua/lighthouse-overview-preview-2026-12-09.json), theo kịch bản Web `7a0aed8`. |
| Lighthouse lịch sử | [Sáu mẫu nạp tĩnh và nạp lười](ket-qua/lighthouse-results.json) · [Ba mẫu trên gateway ngày 04/12](ket-qua/lighthouse-2026-12-04-summary.json). |
| Tích hợp | [Decision](ket-qua/tv6-2026-12-07-decision-e2e.json) · [Contract, Signing, Payment](ket-qua/tv6-2026-12-08-main-acceptance.json) · [Nộp chứng từ](ket-qua/tv6-main-evidence-upload.json) |
| Đối chiếu phép đo TV1 | [TN4](ket-qua/tn4-decision-dung.json) · [TN5](ket-qua/tn5-broker-dung.json) |
| F1 của TV4 | [Bản bàn giao 09/12](https://github.com/Tunhoclaptrinh/smart-contract-services/blob/6d1d43a/docs/bao-cao/TV6.md#L56) và [mã kiểm](https://github.com/Tunhoclaptrinh/smart-contract-services-execution/blob/a1a858a/service/test/executions.test.mjs#L1797). Lượt đo dùng Decision giả lập trả 503. |
| F2 của TV5 | [Phase 2.21](ket-qua/tv5-f2-phase221-metrics.md). Lượt dùng Bank Simulator trên môi trường thử cô lập. |
| F3 của TV3 | [Bản bàn giao ca khởi động lại](https://github.com/Tunhoclaptrinh/smart-contract-services/blob/6d1d43a/docs/bao-cao/TV6.md#L58) · [Log phép thử so hai nhóm](../minh-chung/log/signing-f3-2026-12-09.log). Mỗi phép thử có mốc bắt đầu và cỡ mẫu riêng. |
| Ca bổ sung | [Đăng ký tổ chức](ket-qua/tv6-organization-registration.json) · [Chứng từ lỗi](ket-qua/tv6-main-evidence-fault.json) · [Đối chứng trước bảo vệ](ket-qua/tv6-defense-baseline.json) · [Lô neo](ket-qua/tv6-latest-main-anchor.json) |

Chỉ chọn project Docker demo chuyên biệt khi chạy lượt gây lỗi. F4 dừng Execution trước chữ ký cuối và đưa một gói demo lỗi vào queue thuộc project đã chọn. Lệnh wrapper gọi kịch bản F4 có sẵn của Audit. Xem [phương pháp và điều kiện nghiệm thu](../tai-lieu/06_THU_NGHIEM_LOI.md) và [kịch bản gốc](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/experiments/TV6.md#L178).

```powershell
# Chuẩn bị project Compose thử và các biến theo tài liệu kịch bản gốc.
.\thi-nghiem\chay-f4.ps1 -Project tv6-signed-f4
```
