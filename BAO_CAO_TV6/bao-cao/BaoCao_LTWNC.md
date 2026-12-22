# Báo cáo Lập trình Web nâng cao — Phần TV6

**Đề tài** Smart Contract Workflow (SCW)

**Thành viên** Trần Anh Sáng (TV6)

**Ngày** 09/12/2026

**Phạm vi ghép** Mục e về hiệu năng, kiểm thử và độ phủ, mục f về ảnh giao diện.

## Đề tài, vai trò và chức năng

Sau khi hợp đồng được ký, chứng từ được kiểm tra hoặc lệnh chi được đối soát, kiểm toán viên cần biết giao dịch nào đã xảy ra, do ai thực hiện và có thể truy lại qua các service hay không. Nếu phải đọc riêng từng hệ thống, một lần giao lại sự kiện có thể bị hiểu là hai giao dịch. Nếu nội dung nhật ký hoặc liên kết giữa các mục thay đổi mà không được phát hiện, việc đối chiếu trách nhiệm và hồ sơ chi theo mốc sẽ thiếu căn cứ.

Kiểm soát viên cần tra các mục trong phạm vi tổ chức. Thành viên hợp đồng cần nhận đúng thông báo liên quan đến phần việc của mình. Quản trị hệ thống cần nhận diện tin bị cô lập sau khi thử lại và xem hàng đợi gốc trước khi phát lại. Backend tách quyền và áp dụng phạm vi ngay tại đường đọc. [Audit controller](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-controller.ts#L26) · [Phạm vi đọc và thông báo](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-service.ts#L260) · [Ma trận quyền](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/packages/contracts/permissions.json#L655)

Kiểm toán viên dùng Nhật ký, CSV và Kiểm tra toàn vẹn. Thành viên mở Thông báo cá nhân. Quản trị hệ thống tra và phát lại tin đủ điều kiện trong DLQ. Kiểm soát viên đọc nhật ký theo phạm vi tổ chức. [Vai trò và cách thao tác](../minh-chung/HUONG_DAN_TV6.md)

## Kiến trúc giao diện và phân quyền

React và Vite nạp theo route. TanStack Query giữ trạng thái dữ liệu máy chủ và hỗ trợ tải lại. Redux quản lý phiên. Route và thành phần dùng quyền từ phiên đăng nhập. API Audit kiểm quyền và phạm vi bản ghi. [Route giao diện](https://github.com/Tunhoclaptrinh/smart-contract-web/blob/d6f159c/src/router.tsx#L84) · [API](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/src/audit-controller.ts#L26)

Tại Web `fc5a5dc`, mục thông báo có thể dẫn đến màn nghiệp vụ theo loại tài nguyên và quyền phiên. Với sự kiện đánh giá, mã trên bản này đọc `/evaluations/{id}` rồi mở mốc tương ứng hoặc quay về màn được phép. Commit `f7455f5` trên nhánh thử chuyển đích sang chi tiết đánh giá theo đúng `evaluationId`. Bằng chứng nhánh thử được ghi riêng trong hướng dẫn demo. [Mã bản chính](https://github.com/Tunhoclaptrinh/smart-contract-web/blob/fc5a5dc/src/features/audit/notification-target.ts#L64) · [Ca kiểm nhánh thử](../minh-chung/HUONG_DAN_TV6.md#nhánh-thử-thông-báo-đánh-giá)

## Hiệu năng, kiểm thử và độ phủ · Mục e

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

![Độ phủ TSX của Audit](../minh-chung/anh/LT-e-3-test-va-do-phu-audit.png)

*Hình e.4. Ảnh tổng hợp từ log Vitest và V8, phạm vi tính năng Audit ngày 09/12/2026.*

### Kiểm thử Web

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


Kiểm tra bộ Postman `TV6 — Audit` ngày 04/12 trên Audit `d84cc54` đạt 14/14 request và 27/27 assertion. Chạy lại thư mục cùng tên trong collection trên stack demo, điền biến môi trường cục bộ trước khi chạy. [Kết quả và phiên bản](https://github.com/Tunhoclaptrinh/smart-contract-services-audit/blob/4effb1c/service/experiments/TV6.md#L390) · [Collection](https://github.com/Tunhoclaptrinh/smart-contract-services/blob/f6ad483/postman/smart-contract.postman_collection.json)

```powershell
Set-Location btl-backend
newman run postman/smart-contract.postman_collection.json -e postman/local.postman_environment.json --folder 'TV6 — Audit'
```

## Giao diện các màn chính · Mục f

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

## Demo và giới hạn

Trong L7, kiểm toán viên lọc nhật ký, so mã băm liên kết với mục liền trước, sau đó chạy kiểm tra toàn vẹn. Nhà cung cấp mở thông báo chứng từ. Quản trị hệ thống đối chiếu UUID, số lần thử và hàng đợi gốc. Chú thích ảnh chỉ rõ hình chụp qua gateway hay từ dữ liệu mô phỏng. [Hướng dẫn demo](../minh-chung/HUONG_DAN_TV6.md)

Phần Web TV6 cung cấp giao diện truy vết, xác minh và thông báo theo quyền. Bản preview sau build đạt **98 điểm Performance** trong lượt TV6 tự đo trên Tổng quan. Ba lượt Mobile tự động trên nhánh tối ưu có trung vị **99 điểm** khi mở trực tiếp Tổng quan bằng phiên kiểm toán viên. Độ phủ dòng 91,58% áp dụng cho các tệp TSX Audit ở bản 545b0af. [Dữ liệu tự đo](../thi-nghiem/ket-qua/lighthouse-tv6-tu-do-2026-12-09.json) · [Log V8](../minh-chung/log/web-recheck-2026-12-09.log)
