# Giao diện và hiệu năng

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

## Điều hướng từ thông báo

Tại Web `fc5a5dc`, mục thông báo có thể dẫn đến màn nghiệp vụ theo loại tài nguyên và quyền phiên. Với sự kiện đánh giá, mã trên bản này đọc `/evaluations/{id}` rồi mở mốc tương ứng hoặc quay về màn được phép. Commit `f7455f5` trên nhánh thử chuyển đích sang chi tiết đánh giá theo đúng `evaluationId`. Bằng chứng nhánh thử được ghi riêng trong hướng dẫn demo. [Mã bản chính](https://github.com/Tunhoclaptrinh/smart-contract-web/blob/fc5a5dc/src/features/audit/notification-target.ts#L64) · [Ca kiểm nhánh thử](../minh-chung/HUONG_DAN_TV6.md#nhánh-thử-thông-báo-đánh-giá)

## Độ phủ và lệnh chạy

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
