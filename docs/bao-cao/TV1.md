# Báo cáo phần nền, Gateway và Định danh — Thành viên 1 (TV1)

**Hệ thống:** Smart Contract Workflow (SCW) — Nền tảng quản trị vòng đời hợp đồng và chi tiền theo mốc  
**Phạm vi phụ trách:** Kiến trúc tổng thể, API Gateway, service `identity`, thư viện nền dùng chung `@sc/nest-common` (chassis), Docker Compose và quy trình CI/CD.

---

## 1. Kiến trúc tổng thể và lý do tách service

### 1.1. Bài toán và đặc thù tải

Trong quy trình chi tiền theo mốc của doanh nghiệp, kế toán và chủ hợp đồng phải đối chiếu đồng thời biên bản nghiệm thu, hoá đơn điện tử, lượt phê duyệt theo đúng thẩm quyền, tình trạng tranh chấp và công thức phạt trễ hạn. Sai sót ở bất kỳ khâu nào đều dẫn tới chi trùng, chi sai thẩm quyền hoặc không truy vết được căn cứ giải ngân khi kiểm toán.

Về tải hệ thống, một doanh nghiệp vừa xử lý khoảng vài nghìn hợp đồng mỗi năm (tương đương vài chục thao tác ghi mỗi phút lúc cao điểm). Do đó, bài toán này **không phải bài toán tải lớn**; nhóm không biện minh việc tách microservices bằng lý do hiệu năng, mà xuất phát trực tiếp từ **ranh giới rủi ro, phụ thuộc ngoài, nhịp thay đổi và quyền truy cập dữ liệu**.

- **Vấn đề:** Đặt chung logic soạn thảo, ký điện tử, thực hiện mốc, engine tính toán, chi tiền ngân hàng và nhật ký kiểm toán vào một khối (monolith) khiến một sự cố chậm ở cổng ngân hàng hoặc dịch vụ ký làm nghẽn toàn bộ hệ thống; đồng thời, bất kỳ lỗi lộ dữ liệu nào ở phần soạn thảo đều có nguy cơ chạm tới khoá ký JWT, khoá API ngân hàng hoặc bảng nhật ký kiểm toán.
- **Giải pháp:** Tách thành **6 service nghiệp vụ** (`contract`, `signing`, `execution`, `decision`, `payment`, `audit`) cùng **`identity`** và **`gateway`**, mỗi service một repository, một Dockerfile và một database PostgreSQL độc lập (kèm tài khoản kết nối riêng không thể truy cập chéo schema). Ba ranh giới dữ liệu bất biến được chốt:
  1. `identity` là nguồn gốc duy nhất của tổ chức và tài khoản; `execution` chỉ giữ bản sao chỉ đọc theo mã qua gói hợp đồng đã ký (`ContractPackageV1`).
  2. Hợp đồng tách đôi có chủ đích: `contract` giữ bản nháp đang thương lượng, `execution` giữ ảnh chụp bất biến khi đã kích hoạt (`contract.activated`).
  3. `decision` không gọi ngược `execution`: `execution` gửi trọn gói dữ kiện của mốc trong request chấm điểm để đồ thị gọi đồng bộ luôn không có chu trình.
- **Nếu không có:** Mọi service truy cập chéo bảng của nhau sẽ biến hệ phân tán thành một monolith phân tán khó bảo trì; khi thay engine quyết định hoặc nâng cấp tích hợp ngân hàng sẽ buộc triển khai lại toàn bộ hệ thống và kéo theo rủi ro dây chuyền.

```mermaid
flowchart LR
  web["Web SPA (React + Vite)"] -->|HTTPS /api/v1| gw["gateway :3000<br/>định tuyến, JWT lớp 1, rate limit"]
  gw --> idn["identity :3001<br/>(schema identity)"]
  gw --> ctr["contract :3002<br/>(schema contract)"]
  gw --> sig["signing :3004<br/>(schema signing)"]
  gw --> exe["execution :3005<br/>(schema execution)"]
  gw --> dec["decision :3006<br/>(schema decision)"]
  gw --> pay["payment :3007<br/>(schema payment)"]
  gw --> aud["audit :3008<br/>(schema audit)"]

  sig -- "đồng bộ: khoá / kích hoạt" --> ctr
  exe -- "đồng bộ: chấm mốc (2s)" --> dec
  pay -- "đồng bộ: khoá mốc / xác nhận" --> exe & dec
  ctr & sig & exe & dec & pay & idn -. "Outbox → RabbitMQ (scw.events)" .-> aud
```

---

## 2. API Gateway (`gateway/`)

`gateway` là điểm vào duy nhất (Single Entry Point, MS-R4) viết bằng TypeScript trên `node:http`, giữ khoảng 240 dòng lõi, **không chứa luật nghiệp vụ** và không đọc body request nghiệp vụ.

- **Vấn đề:** Nếu trình duyệt Web gọi thẳng 7 service ở 7 cổng khác nhau, hệ thống phải cấu hình CORS ở 7 nơi, lộ địa chỉ nội bộ từng service ra mạng công cộng, và không thể áp đặt chính sách kiểm soát lưu lượng hay mã truy vết thống nhất tại một điểm.
- **Giải pháp:**
  - **Định tuyến theo tiền tố dài nhất trên ranh giới segment** (`gateway/routes.json`): ví dụ `/api/v1/audit-entries` đi về `audit` mà không đè lên `/api/v1/audit`; `/api/v1/contracts` về `contract` và `/api/v1/executions` về `execution`.
  - **Kiểm JWT lớp 1 (MS-B2):** Mọi route không nằm trong danh sách `public` đều bắt buộc có header `Authorization: Bearer <token>` và được xác thực chữ ký RS256 ngay tại gateway trước khi chuyển tiếp.
  - **Giới hạn lưu lượng (Rate Limit):** `RateLimiter` áp cửa sổ 1 phút theo địa chỉ IP (`X-Forwarded-For`), mặc định `GATEWAY_RATE_LIMIT=600` request/phút, vượt ngưỡng trả ngay `429 TOO_MANY_REQUESTS`.
  - **Truy vết & chịu lỗi HTTP:** Sinh hoặc chuyển tiếp `x-request-id` xuyên suốt các service; áp `timeoutMs = 10.000 ms` — upstream sập trả `503 UPSTREAM_UNAVAILABLE`, quá hạn trả `504 UPSTREAM_TIMEOUT` theo chuẩn RFC 9457.
  - Tự cài đặt bằng `node:http` giúp kiểm soát trực tiếp mọi chính sách trong mã nguồn thay vì phải vận hành thêm một hệ Kong/Traefik nặng hơn nhu cầu hiện tại.
- **Nếu không có:** Mỗi service phải tự lo CORS và rate limit; request tấn công hoặc token giả đi thẳng vào service nghiệp vụ; lỗi mạng trả về không thống nhất định dạng giữa các nhóm phát triển.

---

## 3. Bảo mật định danh: RS256/JWKS, Refresh Token xoay vòng và phát hiện dùng lại

Service `identity` chịu trách nhiệm quản lý tổ chức, người dùng, đăng nhập, đăng ký công ty, mời thành viên (tuân thủ SoD), đặt lại mật khẩu và phát hành token.

### 3.1. Chữ ký RS256 bất đối xứng và JWKS

- **Vấn đề:** Nếu dùng khoá đối xứng HS256 chia sẻ chung bí mật giữa 7 service, chỉ cần một service bị lộ cấu hình là kẻ tấn công có thể tự ký token giả mạo mọi vai trò; ngược lại, nếu mỗi request phải gọi sang `identity` để kiểm tra token, `identity` sẽ trở thành điểm nghẽn cổ chai và điểm lỗi đơn của cả hệ thống.
- **Giải pháp:** `identity` giữ riêng khoá bí mật RSA (`JWT_PRIVATE_KEY`) để ký Access Token RS256 (thời hạn ngắn `TOKEN_TTL = 15m`) gắn `kid` (RFC 7638 thumbprint) và công bố khoá công khai qua `GET /api/v1/.well-known/jwks.json`. Gateway (lớp 1) và các service (lớp 2 qua `JwtAuthGuard`) tự kiểm chữ ký bằng khoá công khai lưu đệm tại chỗ; khi gặp `kid` lạ, `refreshJwks()` tải lại JWKS (và gộp nhiều lượt gọi đồng thời lúc mới khởi động qua `jwksInFlight` để tránh lỗi `401` giả). Khi vào trong service, lớp 3 tiếp tục kiểm tra phạm vi dữ liệu (đúng tổ chức, đúng thành viên hợp đồng).
- **Nếu không có:** Không thể xoay khoá ký mà không khởi động lại toàn bộ 7 service, hoặc hệ thống sập dây chuyền ngay khi `identity` tạm thời gián đoạn.

```mermaid
sequenceDiagram
  participant W as Web
  participant G as gateway (Lớp 1)
  participant I as identity
  participant S as Service nghiệp vụ (Lớp 2 & 3)
  W->>G: POST /api/v1/auth/login
  G->>I: Chuyển tiếp (kiểm tra bcrypt + khoá 5 lần sai)
  I-->>W: Access Token RS256 (15p) + Cookie HttpOnly sc_refresh
  W->>G: GET /api/v1/contracts + Bearer JWT
  G->>I: (Chỉ khi gặp kid lạ) GET /.well-known/jwks.json
  G->>G: Lớp 1: Kiểm chữ ký RS256 & hạn token
  G->>S: Chuyển tiếp + x-request-id
  S->>S: Lớp 2: JwtAuthGuard + @RequirePermission
  S->>S: Lớp 3: Kiểm phạm vi tổ chức / thành viên
  S-->>W: { success, data, requestId } hoặc application/problem+json
```

### 3.2. Refresh Token xoay vòng và phát hiện dùng lại

- **Vấn đề:** Vì service khác kiểm JWT ngoại tuyến nên một Access Token bị lộ vẫn có hiệu lực tối đa 15 phút; đồng thời nếu Refresh Token lưu dài ngày bị đánh cắp và dùng song song với người dùng thật, hệ thống cần phát hiện ngay lập tức.
- **Giải pháp:** Refresh Token được lưu dưới dạng mã băm trong collection `refresh-tokens` kèm `familyId` và gửi về trình duyệt qua cookie `HttpOnly` (`sc_refresh`). Mỗi lần gọi `POST /auth/refresh`, token cũ bị đánh dấu `usedAt` (đã tiêu thụ) và một token mới trong cùng `familyId` được cấp ra (**rotation**). Nếu token đã tiêu thụ bị gửi lại lần thứ hai (dấu hiệu token bị sao chép), `identity` thu hồi toàn bộ các token thuộc `familyId` đó (`revokedAt`) và trả về `401 REFRESH_TOKEN_REUSED` (theo OAuth 2.0 Security BCP).
- **Nếu không có:** Kẻ tấn công lấy được refresh token có thể âm thầm gia hạn phiên vĩnh viễn mà người dùng hợp pháp lẫn hệ thống không hề phát hiện.

---

## 4. Thư viện nền dùng chung `@sc/nest-common` (Chassis)

Thư viện chassis đóng gói mọi cơ chế hạ tầng dùng chung để 6 service TypeScript hành xử đồng nhất mà không phải sao chép mã:

| Thành phần | Vấn đề | Giải pháp trong chassis | Nếu không có |
| --- | --- | --- | --- |
| **RFC 9457 (`problem.ts`, `AllExceptionsFilter`)** | Mỗi controller ném lỗi theo một cấu trúc JSON khác nhau khiến Web không dịch được mã lỗi theo trường | Bộ lọc ngoại lệ chuẩn hoá mọi lỗi về `application/problem+json` gồm `type`, `title`, `status`, `detail`, `instance`, `code` (`UPPER_SNAKE_CASE`), `traceId`, và mảng `errors[]` theo từng trường (`ValidationProblem`), giữ thêm trường tương thích ngược | Web phải viết nhiều bộ phân tích lỗi riêng cho từng service; lỗi kiểm tra trường bị mất khi trả về |
| **DTO, `ValidationPipe` & CRUD `/resources`** | Đầu vào không kiểm tra kiểu hoặc cho phép trường lạ lọt vào DB | `bootstrapService()` gắn `createValidationPipe()` toàn cục (`whitelist`, `forbidNonWhitelisted`, `transform`); `BaseController`/`BaseService` cung cấp `/resources/:r` kèm lọc toán tử, phân trang, nhập/xuất CSV/XLSX và kiểm khoá lạc quan `version` (`409 VERSION_CONFLICT`) | Dễ phát sinh lỗ hổng mass-assignment, lệch quy tắc kiểm tra trường giữa frontend và backend |
| **Idempotency (`idempotency.ts`)** | Timeout mạng khiến người dùng/service gửi lại request `POST` tạo lệnh chi hoặc ký hai lần | Decorator `@Idempotent()` yêu cầu header `Idempotency-Key`; cùng khoá + cùng body phát lại kết quả cũ (`Idempotent-Replayed: true`); cùng khoá + khác body trả `422 IDEMPOTENCY_KEY_REUSED`; đang chạy song song trả `409 IDEMPOTENCY_IN_PROGRESS`; lỗi thì giải phóng khoá | Mất tiền do chi trùng hoặc tạo hai phiên ký cho cùng một lượt thao tác khi mạng chập chờn |
| **Outbox (`outbox.ts`)** | Ghi DB thành công rồi mới gọi broker có thể bị mất sự kiện nếu tiến trình tắt giữa chừng (dual-write) | `enqueue(tables, event)` ghi sự kiện vào bảng `outbox` trong **cùng một giao dịch PostgreSQL** với dữ liệu nghiệp vụ và bảng `audit` chuỗi băm. `OutboxRelay` chạy nền đẩy tuần tự lên bus; gặp lỗi giữ nguyên bản ghi để thử lại ở chu kỳ sau | Hợp đồng đã ký xong ở `signing` nhưng `execution` không bao giờ nhận được để mở thực hiện; thiếu vết kiểm toán |
| **RabbitMQ & DLQ (`bus.ts`)** | Một sự kiện cần gửi cho nhiều nơi (`audit`, `execution`); một tin hỏng không được làm tắc cả hàng đợi | `AmqpBus` dùng topic exchange `scw.events` (và `scw.dlx`), `consume()` chống trùng theo `event.id` (`processed-messages`), thử lại tối đa 3 lần trước khi chuyển vào `<queue>.dlq`. `listDead(queue, limit)` đọc DLQ không xoá; `replayDead(queue, messageId)` đẩy lại đúng queue gốc qua default exchange (không phát trùng sang consumer khác). Hàng đợi `audit.all` được khai báo sẵn qua `infra/rabbitmq/definitions.json` | Tin lỗi lặp vô hạn làm kẹt hàng đợi; phát lại toàn bộ lên exchange khiến các service khác xử lý trùng sự kiện |
| **`ServiceClient` & `CircuitBreaker` (`service-client.ts`)** | Lời gọi HTTP giữa service không có timeout hoặc gọi dồn vào phụ thuộc ngoài đang chết làm sập dây chuyền | `ServiceClient` áp timeout mặc định 3 s, chỉ thử lại lỗi hạ tầng với method idempotent/có `Idempotency-Key`, giữ nguyên `4xx` nghiệp vụ, quy đổi lỗi hạ tầng về `502`/`503`/`504`. `CircuitBreaker` mở mạch sau `K` lỗi hạ tầng liên tiếp (`503 UPSTREAM_CIRCUIT_OPEN`), chuyển `half-open` sau `openMs`; `maxConcurrent` chặn quá tải đồng thời (`503 UPSTREAM_BUSY`) | Một ngân hàng hoặc nhà cung cấp ký chậm làm treo toàn bộ thread/socket của service gọi tới |

```mermaid
flowchart LR
  subgraph TX["Một giao dịch PostgreSQL (Repository.transact)"]
    D["Ghi dữ liệu nghiệp vụ"]
    A["Niêm phong chuỗi băm vào bảng audit"]
    O["Ghi sự kiện vào bảng outbox"]
  end
  TX --> R["OutboxRelay (mỗi 1s)"]
  R -->|"publish(event)"| EX["Exchange scw.events (topic)"]
  EX -->|"# (đã khai báo sẵn)"| QA["Queue audit.all"]
  EX -->|"contract.activated, ..."| QE["Queue execution.*"]
  QA --> CA["consume() idempotent (thử lại 3 lần)"]
  CA -->|"Thành công"| DB["Lưu audit-copies / notifications"]
  CA -->|"Lỗi lần 3"| DLQ["audit.all.dlq (scw.dlx)"]
  DLQ -->|"listDead() xem / replayDead() qua default exchange"| QA
```

---

## 5. Docker Compose và quy trình CI/CD

- **Vấn đề:** Nếu các service phát triển trên nhiều repository mà chỉ kiểm tra cục bộ, dễ xảy ra tình trạng service chạy đơn lẻ bình thường nhưng khi ghép lại bị sai biến môi trường, sai tiền tố gateway, thiếu file trong Dockerfile, hoặc sửa nhầm phần nền dùng chung gây xung đột hàng loạt.
- **Giải pháp:**
  - **Docker Compose (`compose.yaml`, `infra/postgres-init.sql`, `infra/rabbitmq/definitions.json`):** Một lệnh `docker compose up --build --wait` khởi chạy PostgreSQL (tạo 7 database & 7 user riêng biệt), RabbitMQ (nạp sẵn exchange/queue/binding cho `audit.all`), 7 service và `gateway` (chỉ mở cổng `3000` và RabbitMQ UI `15672`).
  - **GitHub Actions (`.github/workflows/ci.yml`):** Chạy tự động trên mọi push/PR với 3 job chính:
    1. `verify`: Kiểm tra `check-base-untouched.mjs` (chặn nhánh nghiệp vụ sửa phần nền), `check-docs-updated.mjs` (ép tài liệu đi kèm mã), `typecheck`, `lint`, `format:check`, unit/integration tests trên PostgreSQL 17.6 thật và API smoke test.
    2. `image`: Build image production `service/Dockerfile` và khởi chạy kiểm tra `/health` kết nối PostgreSQL thật.
    3. `stack` (repo cha `main`): Clone toàn bộ repository service từ `compose.yaml`, dựng full stack, kiểm tra queue `audit.all` khai báo sẵn, chạy bộ Postman qua Newman, xác minh sự kiện `LOGIN` đi qua Outbox lên RabbitMQ, chạy kiểm thử RabbitMQ DLQ thật (`listDead`/`replayDead`) và chạy thí nghiệm chịu lỗi F1–F4.
- **Nếu không có:** Lỗi tích hợp (sai cổng, sai route, mất khoá JWT khi production, sai tham số RabbitMQ `PRECONDITION_FAILED`) chỉ lộ ra vào ngày tích hợp cuối kỳ khi khó cô lập nguyên nhân.

---

## 6. Kết quả thí nghiệm chịu lỗi (MS-R8)

Các thí nghiệm F1–F4 được tự động hoá tại `docs/thi-nghiem/run-experiments.mjs` và chạy trực tiếp trong job CI `stack` trên hệ thống Docker Compose đầy đủ (run `46381265797`, ngày 30/11/2026; chi tiết ở `docs/thi-nghiem/README.md`):

| Thí nghiệm | Kịch bản kiểm chứng | Số đo thực tế trên CI (`stack`) |
| --- | --- | --- |
| **F1 (503 / 504)** | Tắt container `payment` / upstream chậm quá `timeoutMs = 300 ms` | `503 UPSTREAM_UNAVAILABLE` trong **10.57 ms** (live Compose) và **13.95 ms** (gateway local); `504 UPSTREAM_TIMEOUT` trong **305.43 ms** |
| **F2 (Rate limit)** | Vượt ngưỡng `N = 600` req/phút (gateway) và `N = 30` req/phút (`/auth/login`, identity) | Gateway: 600 request `200 OK` (**890.75 ms**), request thứ **601** trả `429 TOO_MANY_REQUESTS`; Identity: 30 lượt `200 OK`, lượt **31** trả `429 TOO_MANY_REQUESTS` |
| **F3 (Circuit Breaker)** | `ServiceClient` gặp `K = 3` lỗi `503` liên tiếp, `openMs = 600 ms` (`T = 0.6 s`) | Mở mạch sau 3 lỗi; request thứ 4 trả `503 UPSTREAM_CIRCUIT_OPEN:demo` trong **0.05 ms** (không chạm upstream); sau 0.6 s sang `half-open` và tự đóng (`closed`) khi thử thành công |
| **F4 (Outbox khi `audit` sập)** | Tắt container `audit`, đăng nhập **100** lần qua gateway, bật lại `audit` | **100/100** lần đăng nhập `200 OK`; sau khi `audit` bật lại (**2,361.82 ms**), outbox đẩy sạch trong **2,745.26 ms**; nhận đủ **100/100** mục `LOGIN` theo `x-request-id`, **0** mục mất, **0** tin vào `audit.all.dlq` |

---

## 7. Đối chiếu yêu cầu hai môn học

### 7.1. Môn Kiến trúc Microservices (phần TV1 phụ trách)

| Mã yêu cầu | Nội dung yêu cầu | Cách đáp ứng trong hệ thống | Trạng thái |
| --- | --- | --- | --- |
| **MS-R2** | Chia service, mỗi service có database riêng | 6 service nghiệp vụ + `identity` + `gateway`; `infra/postgres-init.sql` tạo 7 database và 7 login độc lập, thu quyền kết nối chéo | Đạt |
| **MS-R4** | API Gateway làm điểm vào duy nhất | `gateway/` (`node:http`), định tuyến theo tiền tố dài nhất (`routes.json`), CORS, rate limit, `x-request-id`, `503`/`504` | Đạt |
| **MS-R5** | Timeout, retry, `503`/`504`, `/health`, cấu hình qua biến môi trường | `ServiceClient` (timeout, retry có điều kiện cho method idempotent), `HealthController` kiểm tra `repo.ping()`, `<TÊN>_URL` | Đạt |
| **MS-R7** | Đóng gói Docker, khởi chạy một lệnh `docker compose up` | `service/Dockerfile`, `gateway/Dockerfile`, `compose.yaml` chạy đủ 7 service + gateway + Postgres + RabbitMQ | Đạt |
| **MS-B1** | Giao tiếp bất đồng bộ qua hàng đợi, consumer idempotent, DLQ | `OutboxRelay` + `AmqpBus` (`scw.events`, `scw.dlx`), `consume()` chống trùng theo `event.id`, `listDead`/`replayDead`, khai báo sẵn `audit.all` | Đạt |
| **MS-B2** | Xác thực JWT tại gateway | Gateway xác thực chữ ký RS256 qua JWKS của `identity` ở lớp 1 trước khi chuyển tiếp | Đạt |
| **MS-B3** | Circuit breaker và bulkhead | `ServiceClient` hỗ trợ `breaker` (`UPSTREAM_CIRCUIT_OPEN`, `half-open`) và `maxConcurrent` (`UPSTREAM_BUSY`) | Đạt |
| **MS-B4** | CI kiểm thử tự động toàn hệ | GitHub Actions mỗi repo (`verify`, `image`) và job `stack` ở repo cha chạy `docker compose up`, Newman, DLQ test và F1–F4 | Đạt |

### 7.2. Môn Lập trình Web nâng cao (phần TV1 phụ trách)

| Mã yêu cầu | Nội dung yêu cầu | Cách đáp ứng trong hệ thống | Trạng thái |
| --- | --- | --- | --- |
| **LT-06** | Đăng ký/đăng nhập, ≥ 2 vai trò RBAC, bảo vệ nhiều lớp | `identity` (đăng ký, đăng nhập, mời thành viên SoD, xoay vòng refresh token) + Gateway lớp 1 + `JwtAuthGuard`/`@RequirePermission` lớp 2 + phạm vi tổ chức/hợp đồng lớp 3 | Đạt |
| **LT-07** | DTO + `ValidationPipe`, lỗi thống nhất, kiến trúc Module–Controller–Service, Interceptor, Exception Filter | Chassis `@sc/nest-common`: `createValidationPipe()`, `AllExceptionsFilter` (RFC 9457), `TransformInterceptor`, `LoggingInterceptor`, `AuditReadsInterceptor`, `BaseController`/`BaseService`/`Repository` | Đạt |
| **LT-08** | Lazy route, trang 404, tiêu đề trang động | Web (`smart-contract-web`): lazy loading route trong `router.tsx`, `NotFoundPage`, hook `useDocumentTitle` | Đạt |
