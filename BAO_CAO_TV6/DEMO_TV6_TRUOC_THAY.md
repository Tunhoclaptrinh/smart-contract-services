# Kịch bản demo TV6 trước thầy

**Cả nhóm có 15–20 phút.** Phần TV6 dùng khoảng **2 phút 30 giây**. Dùng kịch bản ngắn bên dưới khi trình chiếu. Các mục chi tiết phía sau dùng để tập và trả lời câu hỏi.

## Bản trình chiếu 2 phút 30 giây

Ví dụ xuyên suốt là một lượt đăng nhập demo. **Identity** xác nhận người đăng nhập. **Audit của TV6** giữ một dòng lịch sử để người có quyền tra lại. Mỗi dòng có mã băm, giống dấu vân tay của nội dung, và có lưu mã băm của dòng liền trước để kiểm liên kết. **Signing của TV3** ký xác nhận một mốc đã lưu để Audit đối chiếu về sau.

| Thời gian | Bấm gì | Nói gì |
| --- | --- | --- |
| 0:00–0:15 | Mở [Tổng quan](http://127.0.0.1:4188/audit/overview) bằng `auditor@scw.vn`. | “Em phụ trách phần kiểm toán. Em sẽ dùng một lượt đăng nhập để cho thấy hệ thống ghi lại việc gì, kiểm tra lịch sử ra sao và ai được xem.” |
| 0:15–0:50 | Bấm **Xem nhật ký**, chọn dòng **Đăng nhập tài khoản demo**, bấm **Xem chi tiết**. Nếu danh sách đông, dùng tab Nhật ký đã lọc sẵn nguồn `identity`. | “Đây là sổ lịch sử. Em có thể tìm lại thao tác, tài khoản và thời điểm. Mỗi bản ghi có một mã băm, giống dấu vân tay của dữ liệu.” |
| 0:50–1:25 | Bấm **Sao chép** cạnh mã băm bản ghi, rồi **Đối chiếu**. Dán mã, bấm **So sánh mã băm**. Đổi một ký tự `0–9` hoặc `a–f` thành một ký tự hợp lệ khác, rồi bấm lại. | “Mã giống nhau thì báo khớp. Em đổi một ký tự trong ô nhập để minh hoạ trường hợp khác. Trong thực tế, em dán mã tham chiếu lấy từ bằng chứng đã lưu.” |
| 1:25–2:05 | Mở tab [Toàn vẹn](http://127.0.0.1:4188/integrity), bấm **Kiểm tra lại**. Chỉ vào thẻ `contract` và dòng chữ ký đã xác minh. | “Ở đây hệ thống kiểm cả chuỗi. Mỗi dòng lưu dấu vân tay của dòng trước, nên khi kiểm lại có thể phát hiện chỗ lệch. Mốc có chữ ký của Signing giúp đối chiếu phần lịch sử đã được neo.” |
| 2:05–2:30 | Chuyển cửa sổ ẩn danh đã mở Toàn vẹn bằng `supplier@phuminh.vn`. Chỉ vào màn hình báo thiếu quyền. | “Cùng đường dẫn, kiểm toán viên được kiểm toàn hệ còn nhà cung cấp bị chặn. Đó là ba việc chính phần em làm: ghi lịch sử, kiểm tra lịch sử và kiểm soát người được xem.” |

Nếu chỉ có **2 phút**, mở thẳng Nhật ký từ tab đã lọc, trình bày một lần so sánh mã rồi chuyển sang Toàn vẹn và kết thúc bằng màn bị chặn quyền. Phần thông báo, Ngoại lệ, Hàng đợi lỗi và Lighthouse có sẵn trong tài liệu để mở nếu thầy hỏi.

## 1. Mở sẵn trước khi tới lượt

Web chạy ở [cổng 4188](http://127.0.0.1:4188/login). Dùng Chrome ở mức thu phóng 100%, đóng DevTools và để tiếng Việt. Trên trang đăng nhập, bấm **Tài khoản demo** ở góc trên, nhập email vào ô tìm kiếm rồi bấm đúng dòng tài khoản. Hệ thống đăng nhập ngay. Nếu có lớp hướng dẫn ban đầu, đóng lớp đó trước khi demo.

| Phiên Chrome | Tài khoản | Tab nên ghim |
| --- | --- | --- |
| Cửa sổ thường | `auditor@scw.vn` · kiểm toán viên | [Tổng quan](http://127.0.0.1:4188/audit/overview) · [Nhật ký](http://127.0.0.1:4188/audit/entries) · [Toàn vẹn](http://127.0.0.1:4188/integrity) · [Hướng dẫn mã băm](http://127.0.0.1:4188/guide/integrity) |
| Một cửa sổ ẩn danh | `supplier@phuminh.vn` · nhà cung cấp | [Toàn vẹn bị chặn](http://127.0.0.1:4188/integrity) · [Thông báo](http://127.0.0.1:4188/audit/notifications) |
| Hồ sơ Chrome riêng, nếu demo Ngoại lệ | `owner@novaan.vn` · chủ hợp đồng | [Ngoại lệ](http://127.0.0.1:4188/exceptions) |
| Hồ sơ Chrome riêng, nếu demo DLQ | `sysadmin@scw.vn` · quản trị hệ thống | [Hàng đợi lỗi](http://127.0.0.1:4188/audit/dlq) |

Các tab dùng chung hồ sơ Chrome sẽ dùng cùng tài khoản. Hai cửa sổ ẩn danh cùng Chrome cũng chia sẻ phiên ẩn danh. Chỉ cần chuẩn bị hai phiên đầu cho phần chính. Nếu quên đường menu, mở tab đã ghim rồi tiếp tục nói.

## 2. Kịch bản bấm và lời thoại

### A. Tổng quan và truy vết · 1 phút

1. Dùng tài khoản kiểm toán viên, mở **Tổng quan**. Chỉ vào số **Nhật ký**, **Thông báo chưa đọc** và danh sách **Nhật ký gần đây**. Nói: “Em phụ trách kiểm toán. Khi hệ thống có thao tác, ví dụ một người đăng nhập, em cần tra được ai làm, làm gì, lúc nào. Trang Tổng quan cho em biết có bao nhiêu bản ghi và đưa em đến hoạt động gần đây.”
2. Bấm **Xem nhật ký**. Ở bộ lọc dịch vụ, chọn **Identity** (dịch vụ tài khoản). Tìm một dòng **Đăng nhập tài khoản demo**, rồi bấm **Xem chi tiết** ở cuối dòng. Có thể chọn một dòng mới trong cùng nguồn nếu số thứ tự đã thay đổi.
3. Chỉ vào **Dịch vụ nguồn**, **Số thứ tự**, **Request ID** và hai mã băm. Nói: “Nguồn cho biết chuỗi thuộc dịch vụ nào. Số thứ tự cho biết vị trí trong chuỗi. Request ID giúp đội kỹ thuật tìm cùng yêu cầu khi xem log ở những chỗ khác.”

### B. Mã băm và ba trường hợp đối chiếu · 2 phút

1. Trong chi tiết dòng, tìm **Mã băm bản ghi**. Bấm biểu tượng **Sao chép** cạnh mã. Ngay cạnh đó bấm **Đối chiếu**. Dán bằng `Ctrl+V` vào ô **Mã băm tham chiếu (64 ký tự hex)**, rồi bấm **So sánh mã băm**. Thấy **Hai mã băm khớp nhau**.
2. Trong ô vừa dán, nhấn `End`, xoá ký tự cuối. Nếu ký tự vừa xoá là `0` thì gõ `1`, nếu khác `0` thì gõ `0`. Bấm **So sánh mã băm**. Thấy **Hai mã băm khác nhau**. Nói: “Em chỉ sửa bản sao trong ô này để minh hoạ hai giá trị khác nhau. Bản ghi của hệ thống vẫn như cũ.”
3. Nếu thầy muốn xem kiểm tra định dạng, xoá ô rồi nhập `abc`, bấm lại. Hệ thống yêu cầu **64 ký tự hex**. Đây là kiểm định dạng trước khi so sánh.
4. Bấm **Hướng dẫn sử dụng mã băm** trong hộp đối chiếu để mở trang hướng dẫn. Nói: “Mã băm giống dấu vân tay của nội dung. Màn hình có thể rút gọn mã để dễ đọc, nhưng nút sao chép lấy đủ 64 ký tự. Em gửi mã kèm nguồn và số thứ tự cho người cần đối chiếu.”

**Nếu thầy hỏi sao chép rồi dán chính nó để làm gì**, nói: “Lần đầu em minh hoạ cách dùng chức năng. Trong thực tế, em dán mã tham chiếu lấy từ bằng chứng đã lưu hoặc từ đồng nghiệp. Nếu muốn kiểm liên kết, em lấy mã bản ghi ở mục `n−1` và so với **Mã băm bản ghi trước** của mục `n`, trong cùng nguồn. Nếu muốn kiểm cả lịch sử, em dùng màn Toàn vẹn.”

### C. Kiểm tra toàn vẹn và neo có chữ ký · 1–2 phút

1. Mở tab **Toàn vẹn**, bấm **Kiểm tra lại**. Trong dữ liệu demo hiện tại, `contract` có chuỗi hợp lệ, đối chiếu neo khớp và chữ ký đã xác minh. `identity` báo sai lệch `SEQUENCE_GAP` tại mục số 1. Nếu thầy hỏi, giải thích đó là kết quả kiểm liên tục của chuỗi, còn chữ ký neo có kết quả kiểm riêng.
2. Tìm thẻ **contract**, mở phần **Đầu chuỗi và mã băm**. Kéo xuống **Mốc neo đã ghi**. Chỉ vào nguồn, số thứ tự và mã băm neo. Nếu hai mã đầu chuỗi hôm nay và neo khác số thứ tự, nói rằng hệ thống vẫn tiếp tục ghi thêm sau thời điểm tạo neo. Muốn so trực tiếp phải cùng nguồn và cùng số thứ tự.
3. Nói: “Em hình dung mỗi nguồn là một quyển sổ. Mỗi dòng cất dấu vân tay của chính nó và của dòng đứng trước. Audit dò từ đầu để tìm chỗ lệch nếu có. Tại một thời điểm, Audit gom các đầu chuỗi thành một lô và gửi một mã băm của cả lô sang Signing ký. Khi kiểm lại, Audit dùng khoá công khai của Signing để xác minh chữ ký và đối chiếu vị trí đã neo.”
4. Nếu thầy hỏi có xoá sửa được dữ liệu hay không, nói: “Mục tiêu là phát hiện thay đổi khi kiểm lại. Nếu một mục bị sửa, phép kiểm chuỗi có thể chỉ ra sai lệch. Neo đã ký là điểm đối chiếu độc lập cho phần đã được neo.” Có thể mở [ảnh minh chứng chuỗi sai](minh-chung/anh/LT-f-4-toan-ven-sai.png) nếu thầy muốn xem một ca lỗi thật trong môi trường kiểm thử.

### D. Phân quyền và đúng người nhận · 1–2 phút

1. Chuyển sang cửa sổ nhà cung cấp đã chuẩn bị. Mở cùng [đường dẫn Toàn vẹn](http://127.0.0.1:4188/integrity). Chỉ vào trang báo thiếu quyền. Nói: “Cùng một địa chỉ, kiểm toán viên được kiểm toàn hệ. Nhà cung cấp bị chặn, kể cả khi biết đường dẫn.”
2. Vẫn tài khoản đó, mở **Thông báo**. Tìm một mục **Đến lượt bạn ký** hoặc **Hợp đồng đã có hiệu lực**. Trong lượt chuẩn bị có thông báo cho hợp đồng `B010-2026-0009`. Nếu mục đang **Chưa đọc**, có thể bấm **Đánh dấu đã đọc**. Nếu muốn giữ mục đó cho buổi bảo vệ, chỉ tay vào nút trong lúc tập.
3. Nói: “Khi đến lượt ký, dịch vụ ký gửi sự kiện kèm danh sách ID người nhận. Audit tạo thông báo cho các ID trong danh sách. Nhận lại cùng sự kiện thì hệ thống nhận diện ID cũ để tránh thông báo trùng.” Cùng một nhà cung cấp có thể vừa bị chặn ở Toàn vẹn, vừa xem được thông báo của chính mình.

### E. Các màn mở thêm khi thầy hỏi · 1–2 phút

- **Ngoại lệ chứng từ.** Trong phiên chủ hợp đồng, mở [Ngoại lệ](http://127.0.0.1:4188/exceptions). Ở **Tất cả**, tìm `TV4-EXCEPTION-DEMO`. Bấm **Chờ xử lý**, chỉ vào dòng mốc `:2`, rồi chỉ các cột lý do, chứng từ, đề xuất và số tiền. Có thể bấm **Mở truy vết và xử lý** để sang màn mốc. Nói: “TV6 làm bảng tra cứu và dẫn tới mốc. Execution của TV4 giữ hồ sơ và xử lý nghiệp vụ.” Khi tập, thử tìm `khong-co-ho-so-nay` rồi xoá bộ lọc để thấy trạng thái rỗng có chủ đích.
- **Hàng đợi lỗi.** Dùng tài khoản quản trị hệ thống. Lượt diễn tập thấy một tin ở hàng đợi `execution.contracts`, với **3 lần thử**. Nói: “Thông điệp xử lý lỗi nhiều lần được đưa vào hàng đợi lỗi để người quản trị xem. Nếu đủ điều kiện, hệ thống đưa lại đúng hàng đợi gốc.” Chỉ mở xác nhận rồi huỷ để giữ dữ liệu demo. Màn từng trả lỗi khi đọc RabbitMQ. Nếu gặp lại, bấm **Thử lại** một lần, sau đó dùng [ảnh DLQ từ lượt nghiệm thu](minh-chung/anh/MS-4-1-tin-loi-dlq.png) nếu cần.
- **Hiệu năng.** Mở [mục hiệu năng](tai-lieu/04_GIAO_DIEN_VA_HIEU_NANG.md#hai-lượt-lighthouse-do-tv6-tự-đo). Nói: “Bản preview sau build của Tổng quan đạt 98 điểm Lighthouse trong lượt em tự đo. Nội dung đầu tiên hiện ở 1,2 giây, phần nội dung lớn nhất ở 1,8 giây. Một bộ đo Mobile tự động khác đạt 90, 99 và 99 điểm. Điểm trên cổng dev là 25, đo ở chế độ khác.” Có sẵn số liệu để trình bày mà không cần chạy Lighthouse trực tiếp trong giờ bảo vệ.

## 3. Phân biệt phần mình và phần các dịch vụ khác

| Ai làm | Nói ngắn gọn |
| --- | --- |
| **TV6 · Audit và Web kiểm toán** | Lưu và tra nhật ký, kiểm chuỗi băm, đối chiếu neo, phát thông báo theo danh sách nhận, màn Hàng đợi lỗi, Tổng quan và giao diện tra cứu Ngoại lệ/Hướng dẫn. |
| **Identity** | Xác thực tài khoản. Lượt đăng nhập được dùng làm ví dụ dễ thấy khi truy vết ở Audit. |
| **TV3 · Signing** | Ký hợp đồng và ký xác nhận mã băm neo riêng cho Audit. Trang công khai xác minh PDF ở `/public/verify` thuộc luồng ký. |
| **TV4 · Execution** | Xử lý mốc, chứng từ và ngoại lệ. Web của TV6 dùng dữ liệu đó để hiển thị bảng Ngoại lệ. |
| **TV5 · Decision và Payment** | Xử lý kết quả đánh giá và thanh toán. Khi có sự kiện kèm người nhận, Audit tiếp nhận theo cùng cơ chế thông báo. |

**Một câu mở đầu** “Em phụ trách phần kiểm toán. Em sẽ cho thầy xem cách đi từ một thao tác đăng nhập tới bản ghi, kiểm tra bản ghi có còn nguyên vẹn và chứng minh người dùng thường không mở được chức năng kiểm toán toàn hệ.”

**Một câu chốt** “Phần em giúp trả lời ba câu hỏi. Ai đã làm gì, lịch sử đã ghi có còn khớp và người nào được xem kết quả.”

## 4. Ba câu thầy có thể hỏi

1. **Fingerprint của Audit và mã băm PDF khác nhau ở đâu?** Audit băm dữ liệu bản ghi để kiểm nhật ký. Đối tác băm tệp PDF đã ký để xác minh tài liệu ở trang công khai của Signing. Mục Hướng dẫn chỉ rõ dùng mã nào ở từng nơi.
2. **Ca F4 của em thử lỗi gì?** “Bọn em tắt Execution lúc hợp đồng sắp ký xong. Hàng đợi giữ hai thông điệp lúc Execution dừng. Khi bật lại, Execution nhập đủ bốn mốc trong khoảng 15,3 giây. Ca có một tin lỗi riêng được chuyển vào DLQ sau ba lần thử.” Dùng hình nghiệm thu để trình bày ca này. [Minh chứng F4](minh-chung/anh/MS-5-2-ket-qua-f4.png)
3. **Chữ ký neo giúp gì?** Bên Signing ký dấu vân tay của cả lô neo. Audit có thể dùng khoá công khai để kiểm mốc đã ký. Ai sửa lô neo sẽ tạo ra một giá trị khác và chữ ký cũ sẽ không còn hợp lệ với giá trị đó.
