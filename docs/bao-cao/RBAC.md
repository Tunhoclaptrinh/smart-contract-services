# Kiểm tra phân quyền nhiều lớp — 03/12/2026

**Chưa xác nhận trên stack thật.** Phiên không có Docker CLI/socket, không có stack `scwb` ở gateway 3010. Người dùng đã duyệt: “Ghi chưa chạy thật, tiếp việc 2”. Lần gọi `--no-bootstrap` chỉ xác nhận gateway không kết nối được; không đo được phản hồi xác thực của gateway hay phân quyền service.

| Bằng chứng | Đạt | Không đạt | Chưa chạy / bị chặn | Có thể kết luận |
| --- | ---: | ---: | ---: | --- |
| Gateway và 7 service thật, 14 route đọc/ghi | 0 | 0 | 14 NOT_RUN | Chưa có kết luận về RBAC backend |
| Unit test bộ kiểm tra, transport giả | 10 | 0 | 0 | Bộ kiểm tra phát hiện rò dữ liệu, thiếu đối chứng, thiếu seed và quyền đã thu hồi |
| Web, bộ RBAC với renderWithApp + MSW | 30 | 0 | 0 | Đăng ký route, menu 9 vai trò, chặn URL và thu hồi quyền hoạt động trong test |
| Web, toàn bộ pnpm check | 510 | 0 | 0 | Không có test cũ bị xoá; coverage vượt ngưỡng 65% |

Không gộp các số trên thành tổng số ca bảo mật trên hệ thật. Chưa phát hiện được lỗi **service thật** bằng chạy thử; điều này không có nghĩa mọi service đã an toàn.

## Nhánh và nguồn kiểm tra

- Backend: `core/rbac-check`, commit `b31b6dcdc6d40da29303c1aa15b9a49e534a1de5`, từ `origin/base` tại `c39d365`. Các tệp script nằm trên nhánh này, chưa gộp vào `base`/`main`.
- Web: `feat/rbac-coverage`, commit `8c62bb2bc4d25d6b2b206d0371c95079620cc58b`, từ `origin/main` tại `43342e6`.
- Báo cáo này ở `docs/ltwnc-report`, từ `origin/main` tại `06e8d46`. Không cherry-pick mã nền vào nhánh tài liệu.
- Tuyến: OpenAPI từng sibling; quyền: `x-permission` hoặc decorator thật `@RequirePermission`, đối chiếu danh mục backend. Lúc chạy, grant lấy từ ma trận quản trị hiện hành; không coi grant mặc định là quyền chắc chắn của tài khoản.

Danh mục backend và identity có 9 vai trò, 13 nhóm, 81 quyền. Danh mục nền web hiện có 9 vai trò, 11 nhóm, 75 quyền; fixture effective web có thêm các quyền service. Đây là chỗ cần đồng bộ qua luồng core, không sửa packages trong nhánh tính năng. Runtime web đọc ma trận identity, không dùng tên vai trò để vượt grant hiện hành.

## Những điểm đã chỉnh ở web

| Điểm | Trước | Sau | Phạm vi kết luận |
| --- | --- | --- | --- |
| `/contracts/:id/digitize` | Bảng route rơi về `contracts:read`; HOC của trang đã kiểm `contracts:digitize` | Route kiểm `contracts:digitize` trước khi dựng trang | Củng cố kiểm route, không phải bằng chứng backend từng cho phép số hoá trái phép |
| `/approvals` | Hai khai báo; khai báo đầu `payments:transfer` che khai báo `contracts:read` | Giữ quyền đang có hiệu lực `payments:transfer`, bỏ bản trùng, khai báo cả route tham số | Không đổi hành vi duyệt chi |
| Các trang chỉ cần đăng nhập | Thiếu mục tường minh, dựa vào mặc định cho qua | `null` ghi rõ miễn quyền riêng, vẫn đi qua RequireAuth | Không phải trang công khai |
| `/audit/notifications` | Chưa có mục riêng | Khai báo authenticated-only như controller `/notifications` | Không tạo khoá quyền ngoài hợp đồng |

Bảy trang công khai: `/login`, `/register`, `/auth/callback`, `/forgot-password`, `/reset-password`, `/accept-invitation`, `/public/verify`. Test đọc chính bảng router runtime; route mới thiếu khai báo làm test đỏ. Với mỗi vai trò, test vừa đối chiếu danh sách đích menu, vừa mở menu thật của AppLayout, vừa gõ thẳng một route bị cấm. Ca thu hồi quyền nhận ma trận mới qua MSW và chặn trang đang mở.

## Lệnh đã chạy

Môi trường: Linux, Node v22.23.3, pnpm 12.14.0. Lệnh Node nặng giới hạn hai CPU bằng `taskset -c 0,1`; đặt `RAYON_NUM_THREADS=2 UV_THREADPOOL_SIZE=2 VITEST_MAX_WORKERS=2` khi chạy web.

| Lệnh | Kết quả |
| --- | --- |
| Backend: `node --test scripts/check-rbac.test.mjs` | 10 đạt, 0 bỏ qua |
| Backend: `pnpm lint` | Exit 0; phạm vi ESLint cấu hình là packages/service/gateway. Script mjs được kiểm qua node:test |
| Backend: `pnpm exec prettier --check scripts/check-rbac.mjs scripts/check-rbac.test.mjs scripts/rbac-contracts.mjs package.json` | Exit 0; không chạy Prettier lên tài liệu |
| Backend: `node scripts/check-rbac.mjs --plan` | Exit 0; đọc được 14 binding OpenAPI/quyền; không gọi HTTP |
| Backend: `node scripts/check-rbac.mjs --no-bootstrap` | Exit 1; 14 NOT_RUN vì gateway không kết nối được |
| Web: `pnpm test src/features/quality/rbac-coverage.test.tsx` | 30 đạt |
| Web: `pnpm check` | Exit 0: typecheck, lint, format, coverage, build; 78 tệp, 510 test đạt |
| Web: `pnpm check:budget` | Exit 0; 155 chunk JS/CSS; entry JS 79,71 KiB gzip; vendor-antd 370,42 KiB gzip |
| Web: `pnpm check:base` | Exit 0; không sửa phần nền ngoài ngoại lệ navConfig đã cho phép |

Lệnh check:base chạy với biến môi trường Git đổi URL SSH sang HTTPS trong riêng tiến trình để cập nhật origin/base; không sửa remote hoặc cấu hình Git trong repo. CI chưa chạy vì chưa push. Coverage chỉ đo tập logic được khai báo trong vite.config.ts, không phải toàn bộ JSX và mọi package.

## Cần chạy tiếp trên máy có Docker

1. Lấy script trên `core/rbac-check`; đưa qua `base` rồi đồng bộ `main` theo quy trình nhóm, hoặc chạy trực tiếp từ nhánh core khi kiểm cục bộ.
2. Xác nhận các cổng 3010, 25681 trống; không sử dụng cổng của dự án khác. Chạy `GATEWAY_PUBLISH_PORT=3010 RABBITMQ_UI_PORT=25681 docker compose -p scwb up --build --wait -d` từ bản main có compose; nạp `node scripts/seed-demo.mjs http://127.0.0.1:3010/api/v1`.
3. Kiểm thư mục demo có FINANCE_APPROVER và một người được cấp quyền ở tổ chức ngoài cả hai bên hợp đồng. Seed identity tối thiểu chỉ có sáu vai trò/tài khoản; thiếu điều kiện thì checker ghi BLOCKED, không tạo tài khoản giả.
4. Chạy `node scripts/check-rbac.mjs http://127.0.0.1:3010/api/v1`. Mặc định dùng kịch bản E2E tạo hợp đồng đã ký trong stack riêng. Quyết định đã lưu và lệnh chi đối chứng cần tồn tại; có thể truyền mã thật bằng `--fixtures` theo scripts/README.md. Không điền facts hoặc lệnh chi giả để làm xanh ca kiểm.
5. Ngoài token và vai trò, chỉ đánh giá foreign 403/404 khi cùng record có đối chứng truy cập 200 từ người có quyền. Audit cần cả record tổ chức mình và tổ chức khác. Quyền all của AUDITOR không phải rò tổ chức.
6. Nếu service trả 200 trái phép, giữ dòng FAIL, ghi service, route, vai trò, requestId và bước tái hiện; không sửa service trong việc TV1 này. Probe đổi mật khẩu chéo tổ chức chạy cuối, chỉ dùng demo stack có thể xoá.
7. Lưu lại bảng thật và commit của từng service vào báo cáo này. Tắt đúng dự án `docker compose -p scwb down -v`; không tắt PostgreSQL/RabbitMQ/Redis của dự án khác.

Kịch bản web: [rbac-coverage.md](../../../btl-frontend/docs/kich-ban/rbac-coverage.md). Ảnh có sẵn của lần triển khai trước nằm trong `btl-frontend/docs/kich-ban/anh/permission-admin*`; chưa chụp lại trong phiên này, không xem là bằng chứng stack hiện tại.

# Phụ lục: đầu ra lần thử kết nối

Thời điểm UTC: 2026-12-03T02:48:47.643Z. Gateway: http://127.0.0.1:3010/api/v1. Chế độ: live.

Phiên bản ma trận quyền: chưa đọc được.

| Service | Commit | Working tree |
| --- | --- | --- |
| identity | 1022412941466c8dca12452e525207a10ea48593 | clean |
| contract | d2b63fc1740f26c56abc84245fbe865add8fd237 | clean |
| signing | a271b7edc74ddd2b045f881cb93745ebd51b04e9 | clean |
| execution | afe30013dbe5d1411308c3bce61a6b959e6c255c | clean |
| decision | f4b41886a107bdcf00cda3fcb239cb2367c19480 | clean |
| payment | 25e66ba09435792c739f0960cfb75c0aa67169f7 | clean |
| audit | 8f51bb13e417d06820385f511e7216e755d7d12e | clean |

| Service | Route | Vai trò / ca | Mong đợi | Thực tế | Kết quả | Ghi chú |
| --- | --- | --- | --- | --- | --- | --- |
| identity | GET /permissions/matrix | all | 401/403/tenant isolation | NETWORK_UNAVAILABLE | NOT_RUN | Gateway/demo directory unavailable; no authorization conclusion |
| identity | POST /auth/invitations | all | 401/403/tenant isolation | NETWORK_UNAVAILABLE | NOT_RUN | Gateway/demo directory unavailable; no authorization conclusion |
| contract | GET /contracts | all | 401/403/tenant isolation | NETWORK_UNAVAILABLE | NOT_RUN | Gateway/demo directory unavailable; no authorization conclusion |
| contract | POST /contracts | all | 401/403/tenant isolation | NETWORK_UNAVAILABLE | NOT_RUN | Gateway/demo directory unavailable; no authorization conclusion |
| signing | GET /signing-sessions | all | 401/403/tenant isolation | NETWORK_UNAVAILABLE | NOT_RUN | Gateway/demo directory unavailable; no authorization conclusion |
| signing | POST /signing-sessions | all | 401/403/tenant isolation | NETWORK_UNAVAILABLE | NOT_RUN | Gateway/demo directory unavailable; no authorization conclusion |
| execution | GET /executions | all | 401/403/tenant isolation | NETWORK_UNAVAILABLE | NOT_RUN | Gateway/demo directory unavailable; no authorization conclusion |
| execution | POST /contract-imports | all | 401/403/tenant isolation | NETWORK_UNAVAILABLE | NOT_RUN | Gateway/demo directory unavailable; no authorization conclusion |
| decision | GET /rule-sets | all | 401/403/tenant isolation | NETWORK_UNAVAILABLE | NOT_RUN | Gateway/demo directory unavailable; no authorization conclusion |
| decision | POST /evaluations | all | 401/403/tenant isolation | NETWORK_UNAVAILABLE | NOT_RUN | Gateway/demo directory unavailable; no authorization conclusion |
| payment | GET /payment-orders | all | 401/403/tenant isolation | NETWORK_UNAVAILABLE | NOT_RUN | Gateway/demo directory unavailable; no authorization conclusion |
| payment | POST /payment-orders | all | 401/403/tenant isolation | NETWORK_UNAVAILABLE | NOT_RUN | Gateway/demo directory unavailable; no authorization conclusion |
| audit | GET /audit-entries | all | 401/403/tenant isolation | NETWORK_UNAVAILABLE | NOT_RUN | Gateway/demo directory unavailable; no authorization conclusion |
| audit | POST /audit/anchors | all | 401/403/tenant isolation | NETWORK_UNAVAILABLE | NOT_RUN | Gateway/demo directory unavailable; no authorization conclusion |

Tổng: 0 PASS; 0 FAIL; 0 BLOCKED; 14 NOT_RUN.
BLOCKED/NOT_RUN không phải bằng chứng quyền đã đạt. Bất kỳ dòng không PASS ở chế độ live đều làm lệnh thoát 1.

