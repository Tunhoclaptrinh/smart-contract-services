# Cấu hình PayOS QR cho demo

Hướng dẫn nghiệp vụ và môi trường cho nhánh runtime; không thay tệp cấu hình mẫu hoặc tài liệu chung của chassis.

## Biến môi trường

Đặt khóa trong `.env` cục bộ của repo backend; không đưa khóa thật vào Git:

```dotenv
BANK_PROVIDER=PAYOS_QR
PAYOS_QR_ENABLED=true
PAYOS_QR_CLIENT_ID=
PAYOS_QR_API_KEY=
PAYOS_QR_CHECKSUM_KEY=
PAYOS_RETURN_BASE_URL=http://127.0.0.1:5173
PAYOS_TIMEOUT_MS=10000
PAYOS_QR_TTL_SECONDS=900
```

## Luồng chạy và webhook

Mã PayOS QR đã có trong `main` của Payment và frontend. Compose chuyển các biến
`PAYOS_QR_CLIENT_ID`, `PAYOS_QR_API_KEY`, `PAYOS_QR_CHECKSUM_KEY` từ `.env` vào Payment.
Đặt `BANK_PROVIDER=SIMULATOR`, `PAYOS_QR_ENABLED=choice` khi đã có đủ ba khóa để giao diện
cho chọn QR hoặc ngân hàng mô phỏng; để `PAYOS_QR_ENABLED=false` khi chưa cấu hình.
Chỉ dùng QR thật: đặt `BANK_PROVIDER=PAYOS_QR`, `PAYOS_QR_ENABLED=true`. Ở chế độ này,
Compose chỉ khởi động Payment, không khởi động tiến trình ngân hàng mô phỏng bên cạnh.
`PAYOS_RETURN_BASE_URL` mặc định là `http://127.0.0.1:5173`, trùng giao diện local.
Thay biến môi trường cần tạo lại container Payment, không chỉ restart.

Webhook của kênh PayOS trỏ tới `https://<gateway-public>/api/v1/payos/webhook`.
Gateway chỉ mở POST đúng đường dẫn đó không cần Bearer; Payment xác thực chữ ký webhook.
Localhost không nhận được callback từ bên ngoài nếu chưa có đường dẫn public. Có thể kiểm tra
trạng thái bằng nút đối soát gọi `POST /payment-orders/{id}/qr-collection/reconcile` khi cần.
QR thu tiền và chi cho nhà cung cấp là hai nghiệp vụ riêng; trạng thái `COLLECTED` không tự
khẳng định nhà cung cấp đã được chi tiền. Chế độ Simulator mới mô phỏng việc chi;
chế độ QR chỉ thu tiền qua PayOS. `LIVE_PAYOUT_ENABLED` được giữ `false`.
