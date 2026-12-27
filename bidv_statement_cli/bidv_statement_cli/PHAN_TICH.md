# Phân tích và thiết kế — BIDV Statement CLI

## 1. Input / Output của từng chức năng & Bẫy dữ liệu

| Chức năng | Input | Output thường | Xử lý bẫy / Lỗi (in sau `Lỗi:`) |
| :--- | :--- | :--- | :--- |
| 1. Xem sao kê | Không có | Danh sách toàn bộ giao dịch theo định dạng `YYYY-MM-DD \| GDxxxx \| <tiền>đ \| <nội dung>` | Sổ rỗng: không in dòng giao dịch nào |
| 2. Thêm giao dịch | `ngày` (`YYYY-MM-DD`), `số tiền` (nguyên khác 0, `[-500000000, 500000000]`), `nội dung` (1–30 ký tự sau `strip`) | `Đã thêm <mã> ở vị trí <i>` (chỉ số từ 0) | Bẫy 4: ngày sai → `Ngày phải có dạng YYYY-MM-DD`; tiền sai → `Số tiền phải là số nguyên khác 0, từ -500000000 đến 500000000`; nội dung sai → `Nội dung phải có từ 1 đến 30 ký tự`. Khi lỗi **không** chèn và **không** tăng `next_no`. |
| 3. Tra khoảng ngày | `từ ngày`, `đến ngày` (`YYYY-MM-DD`) | Các giao dịch trong `[từ, đến]` + `Có <k> giao dịch \| tiền vào <…> \| tiền ra <…>` | Bẫy 2: khoảng rỗng / sổ rỗng → `Có 0 giao dịch \| tiền vào 0đ \| tiền ra 0đ`. Bẫy 3: `từ > đến` → `Khoảng ngày không hợp lệ: <từ> - <đến>`; ngày sai → `Ngày phải có dạng YYYY-MM-DD`. |
| 4. Đo so sánh | Không có (cố định `n = 20000, 40000, 80000`, 200 khoảng ngẫu nhiên) | Bảng `n \| duyệt cả sổ (ms) \| bisect (ms)` | Đảm bảo không dừng vòng lặp; dùng `random.Random(42)` để tái lập |
| 5. Thoát | Chọn `5` | `Sổ có <m> giao dịch. Tạm biệt!` | Thoát sạch khỏi vòng lặp `while True` |

### Luồng chương trình (mã giả)
```text
Khởi tạo stmt = Statement(make_rows())
Lặp vô hạn:
    In menu (lần đầu) hoặc "[menu chính]" (các lần sau)
    Đọc choice
    Nếu choice == "1": in toàn bộ stmt.rows
    Nếu choice == "2": đọc ngày, tiền, nội dung -> gọi stmt.add(...) -> bắt ValueError in "Lỗi: ..."
    Nếu choice == "3": đọc từ_ngày, đến_ngày -> gọi stmt.period(...) & summary(...) -> bắt ValueError in "Lỗi: ..."
    Nếu choice == "4": gọi benchmark((20000, 40000, 80000), 200) -> in bảng
    Nếu choice == "5": in tổng số giao dịch & lời chào -> break
    Ngược lại: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

## 2. Lựa chọn `bisect_left` / `bisect_right` và bảng mốc

- **Mốc trái (`left`) của khoảng `[date_from, date_to]`**: dùng `bisect_left(dates, date_from)` để lấy vị trí đầu tiên `>= date_from`, giữ lại toàn bộ giao dịch ở biên trái.
- **Mốc phải (`right`) của khoảng `[date_from, date_to]`**: dùng `bisect_right(dates, date_to)` để lấy vị trí ngay sau phần tử cuối cùng `<= date_to`, giữ lại toàn bộ giao dịch ở biên phải.
- **Vị trí thêm giao dịch mới**: dùng `bisect_right(dates, tx_date)` để chèn **sau** mọi giao dịch đã có cùng ngày, bảo toàn thứ tự phát sinh trong cùng ngày (Bẫy 4).

### Bảng hai mốc trên sổ mẫu `make_rows()` (8 giao dịch, chỉ số 0..7)
| Trường hợp / Bẫy | Khoảng `[từ, đến]` | `left` (`bisect_left`) | `right` (`bisect_right`) | Số lượng (`right - left`) |
| :--- | :--- | :---: | :---: | :---: |
| Bẫy 1 (2 đầu nhiều GD) | `2026-12-01` – `2026-12-05` | 0 | 6 | 6 (`GD0001`..`GD0006`) |
| Ngày trùng một điểm | `2026-12-05` – `2026-12-05` | 3 | 6 | 3 (`GD0004`..`GD0006`) |
| Bẫy 2 (khoảng rỗng) | `2026-12-06` – `2026-12-07` | 6 | 6 | 0 |
| Bẫy 2 (tháng 11 rỗng) | `2026-11-01` – `2026-11-30` | 0 | 0 | 0 |
| Bẫy 2 (sổ rỗng) | `2026-01-01` – `2026-12-31` | 0 | 0 | 0 |

## 3. List `dates` song song và cái giá phải trả khi thêm giao dịch

- **Vì sao cần `dates` riêng?** `bisect` trong Python không hỗ trợ trực tiếp `key=` trên list tuple theo một trường con ở mọi phiên bản/thói quen chuẩn; tách `dates: list[str]` giúp tìm kiếm nhị phân trực tiếp, gọn và tránh tạo tuple tạm khi tra cứu.
- **Cái giá phải trả khi thêm giao dịch (`add`)**:
  1. Tốn thêm bộ nhớ $O(n)$ cho list `dates` song song.
  2. `list.insert(pos, ...)` trên cả `rows` và `dates` có chi phí dịch chuyển phần tử $O(n)$ (phù hợp với bài toán đọc/tra cứu tần suất rất cao so với ghi).

## 4. Đo hiệu năng chức năng 4 & độ phức tạp

- Phiên bản Python thực thi: `3.10.16` (200 khoảng ngày ngẫu nhiên mỗi mức `n`).

| n | duyệt cả sổ (ms) | bisect (ms) |
| ---: | ---: | ---: |
| 20000 | 741.2 | 1.53 |
| 40000 | 2533.2 | 1.44 |
| 80000 | 4682.9 | 1.71 |

- **Độ phức tạp (mỗi lần tra)**:
  - `period_scan`: thời gian $O(n)$, không gian phụ $O(k)$ (với $k$ là số giao dịch khớp).
  - `Statement.bounds`: thời gian $O(\log n)$, không gian phụ $O(1)$; lát cắt `rows[left:right]` tốn $O(k)$.
- **Nhận xét khi `n` gấp đôi**: `period_scan` tăng xấp xỉ gấp đôi theo quy luật tuyến tính, trong khi `bounds` chỉ tăng thêm đúng một bước so sánh nhị phân ($\log_2(2n) = \log_2(n) + 1$), nên chênh lệch càng nới rộng ở tài khoản lớn.
