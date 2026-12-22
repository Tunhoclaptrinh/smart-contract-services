# Quy ước viết tài liệu và báo cáo (dùng cho cả nhóm)

Mọi phần trong thư mục này, của người hay của công cụ AI, theo đúng quy ước dưới đây.

## 1. Hai lớp tài liệu

| Lớp | Thư mục | Độ dài | Để làm gì |
| --- | --- | --- | --- |
| Tài liệu chi tiết | `tai-lieu/` | không giới hạn | hiểu sâu, ôn vấn đáp, làm nguồn cho báo cáo |
| Báo cáo nộp | `bao-cao/` | theo đề | nộp: Microservices ≥ 30 trang; Web nâng cao ≤ 20 trang nội dung |

Đề gốc: `docs/de-bai/` ở thư mục làm việc chung. Kế hoạch mục, người viết, số trang:
`btl-backend/docs/BAO_CAO_VA_BAO_VE.md` §4, §5.

## 2. Sự thật

1. Mã trên `origin/main` là nguồn đúng. Tài liệu cũ nói khác mã thì viết theo mã và ghi chỗ lệch.
2. Mỗi khẳng định kỹ thuật kèm nguồn: `repo/đường/dẫn.ts:dòng`.
3. Số liệu chỉ ghi khi đã đo hoặc đã đọc từ log thật, kèm lệnh chạy lại, ngày, commit.
4. Chưa làm, chưa đo thì ghi đúng như vậy. Không bịa, không làm tròn có lợi.
5. Phân biệt ba mức: **đã chạy kiểm**, **đọc từ mã**, **thiết kế chưa có mã**.
6. Không ghi mật khẩu, khoá, token. Tài khoản mẫu: ghi email, mật khẩu ghi "biến `seedPassword`".

## 3. Văn phong

- Tiếng Việt có dấu; tên mã, trạng thái, mã lỗi giữ nguyên tiếng Anh trong `dấu code`.
- Giọng báo cáo ("hệ thống", "nhóm"), không "tôi", không quảng cáo.
- Thuật ngữ lần đầu xuất hiện thì giải thích một câu.
- Mỗi quyết định thiết kế trả lời đủ bốn ý: **vấn đề → phương án đã cân nhắc → chọn gì, vì sao →
  cái giá phải trả**.
- Trích mã ≤ 15 dòng, kèm đường dẫn (đề Web cấm dán mã dài).

## 4. Khung một phần việc (mẫu cho mọi thành viên)

1. Bài toán của phần này: ai dùng, đau ở đâu, nếu làm sai thì mất gì.
2. Phạm vi: đã làm, chưa làm.
3. Quy tắc nghiệp vụ: bảng `mã | quy tắc | mã lỗi HTTP | nơi cài | test chứng minh`.
4. Thiết kế: dữ liệu (bảng, quan hệ), API (method, đường dẫn, mã trạng thái), máy trạng thái.
5. Luồng chính và luồng lỗi: sơ đồ tuần tự Mermaid.
6. Giao diện: ảnh tổng thể, ảnh khoanh số đỏ, ảnh cắt; ca thành công và ca lỗi.
7. Kiểm thử: số test, lệnh chạy, kết quả.
8. Đánh đổi và hạn chế.
9. Câu hỏi vấn đáp dự kiến, trả lời ngắn, kèm chỗ mở mã.

## 5. Hình

- Chụp 1440×900, chế độ sáng, dữ liệu mẫu, từ web chạy qua gateway.
- Tên: `MS-<chương>-<số>-<mô-tả>.png`, `LT-<mục>-<số>-<mô-tả>.png`.
- Chú thích dưới hình: "Hình x.y. <màn>, vai trò <vai trò>, <điểm cần nhìn>".
- Sơ đồ: tệp `.drawio` trong `so-do/drawio/`, ảnh `.png` trong `so-do/`; thành viên nộp Mermaid cũng được. Một sơ đồ ≤ 15 nút để in A4 đọc
  được.

## 6. Khai báo công cụ AI

Đề Microservices bắt buộc khai báo trong báo cáo. Ai dùng AI phải giải thích được từng phần mã và
chữ mình nộp.

## 7. Trước khi coi là xong

- [ ] Mỗi số liệu có lệnh chạy lại.
- [ ] Mỗi đường dẫn mã mở được.
- [ ] Mỗi hình có chú thích và được dẫn trong chữ.
- [ ] Không còn câu "chưa nối", "chưa có" nào sai với mã hiện tại.
- [ ] Người viết đọc lại và trả lời được câu hỏi ở mục 9 mà không nhìn tài liệu.
