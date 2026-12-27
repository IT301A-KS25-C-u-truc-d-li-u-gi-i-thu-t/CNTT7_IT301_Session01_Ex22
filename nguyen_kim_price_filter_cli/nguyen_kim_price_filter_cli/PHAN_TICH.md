# PHÂN TÍCH – NGUYỄN KIM PRICE FILTER CLI

## 1. Dữ liệu và quy ước

Mỗi sản phẩm là bộ `(giá, mã, tên)`. Danh mục luôn tăng dần theo giá, sau đó tăng dần theo mã. Giá được lưu bằng số nguyên đồng; khi hiển thị, các nhóm hàng nghìn được phân tách bằng dấu chấm.

`make_catalog()` tạo 8 sản phẩm mẫu. `check_price()` nhận số nguyên hoặc chuỗi số có dấu chấm phân nhóm hàng nghìn, sau đó kiểm tra miền từ 0 đến 200.000.000.

## 2. Input/Output từng chức năng

| Chức năng | Input | Output bình thường | Trường hợp biên / lỗi |
|---|---|---|---|
| 1. Xem danh mục | Lựa chọn `1` | In lần lượt mã, tên, giá; cuối danh sách in `Có n sản phẩm` | Danh mục rỗng in `Có 0 sản phẩm` |
| 2. Lọc trong khoảng | Hai giá `từ`, `đến` | Danh sách có `từ <= giá <= đến` | Hai đầu được tính; khoảng không có kết quả in `Có 0 sản phẩm`; `từ > đến` báo `Khoảng giá không hợp lệ` |
| 2. Lọc dưới mức | Một giá `mốc` | Danh sách có `giá < mốc` | Mốc bằng giá sản phẩm thì sản phẩm đó không được lấy; mốc thấp hơn mọi giá trả danh sách rỗng |
| 2. Lọc từ mức trở lên | Một giá `mốc` | Danh sách có `giá >= mốc` | Mốc cao hơn mọi giá trả danh sách rỗng |
| 3. Gợi ý ngân sách | Một ngân sách | Sản phẩm đắt nhất không vượt ngân sách và sản phẩm rẻ nhất vượt ngân sách | Ngân sách dưới giá nhỏ nhất: dòng đầu `không có`; trên hoặc bằng giá lớn nhất: dòng sau `không có`; danh mục rỗng: cả hai `không có` |
| 4. Thêm sản phẩm | Giá, mã `NK` + 4 chữ số, tên 1–40 ký tự | Chèn đúng thứ tự giá/mã, in vị trí bắt đầu từ 1 | Giá sai, mã sai/trùng hoặc tên sai: báo lỗi, danh mục không thay đổi |
| 5. Thoát | Lựa chọn `5` | In số sản phẩm hiện có và kết thúc | — |

## 3. Luồng chương trình

1. Khởi tạo danh mục và tập mã đã tồn tại.
2. In menu chính; đọc lựa chọn.
3. Với lựa chọn xem danh mục, in danh sách.
4. Với lựa chọn lọc, chạy menu phụ. Mỗi thao tác đọc giá, kiểm tra bằng `check_price`, gọi hàm nghiệp vụ và bắt `ValueError` để chương trình tiếp tục.
5. Với lựa chọn gợi ý, kiểm tra ngân sách rồi in hai kết quả độc lập.
6. Với lựa chọn thêm, kiểm tra dữ liệu, tìm vị trí chèn bằng tìm kiếm nhị phân, cập nhật danh sách và tập mã.
7. Với lựa chọn thoát, in số sản phẩm và dừng vòng lặp.

## 4. Thiết kế các mốc tìm kiếm nhị phân

Dùng `bisect_left(catalog, (mốc,))`. Python so sánh tuple từ trái sang phải. `(mốc,)` có một phần tử; khi so sánh với bản ghi `(giá, mã, tên)` có cùng giá, tuple ngắn hơn đứng trước tuple dài hơn. Vì vậy mốc `(mốc,)` nằm trước **tất cả** sản phẩm có giá đúng bằng mốc.

Với danh mục mẫu, các vị trí chèn (đánh số từ 0) là:

| Mốc | Vị trí `bisect_left(catalog, (mốc,))` | Giải thích |
|---:|---:|---|
| 3.990.000 | 1 | Trước NK1002 và NK1005 |
| 4.000.000 | 3 | Sau hai sản phẩm 3.990.000 |
| 8.990.000 | 4 | Trước NK1004 và NK1008 |
| 9.000.000 | 6 | Sau hai sản phẩm 8.990.000 |

Cách lấy lát cắt:

- `below(c, p)`: `c[:bisect_left(c, (p,))]`, lấy mọi giá nhỏ hơn `p`.
- `at_least(c, p)`: `c[bisect_left(c, (p,)):]`, lấy mọi giá từ `p` trở lên.
- `in_range(c, low, high)`: bắt đầu tại `bisect_left(c, (low,))`, kết thúc tại `bisect_left(c, (high + 1,))`; lát cắt lấy cả hai đầu.
- `suggest(c, budget)`: tìm `split = bisect_left(c, (budget + 1,))`. Phần tử `split - 1` là sản phẩm cuối cùng có giá không vượt ngân sách; phần tử `split` là sản phẩm đầu tiên có giá vượt ngân sách.

## 5. Vì sao dùng `giá đến + 1`

Giá là số nguyên đồng. Mốc `high + 1` là giá nguyên đầu tiên lớn hơn `high`, nên `bisect_left(c, (high + 1,))` trả về vị trí ngay sau toàn bộ sản phẩm có giá `high`. Do đó lát cắt bao gồm cả sản phẩm có giá đúng bằng cận trên.

Nếu dùng `bisect_right(catalog, (high,))`, tuple `(high,)` vẫn ngắn hơn các tuple `(high, mã, tên)`. `bisect_right` sẽ đặt điểm chèn sau các phần tử bằng tuple `(high,)`, nhưng các bản ghi có giá `high` không bằng tuple một phần tử đó; kết quả có thể dừng **trước** nhóm sản phẩm giá `high`, làm mất cận trên. Có thể dùng khóa đầy đủ với `bisect_right`, nhưng ở bài này mốc `high + 1` kết hợp `bisect_left` rõ ràng và thống nhất.

## 6. Độ phức tạp

Gọi `n` là số sản phẩm và `k` là số phần tử kết quả:

- Tìm mốc bằng `bisect_left`: `O(log n)`.
- Lọc bằng lát cắt: `O(log n + k)` do cần tạo danh sách kết quả.
- Gợi ý ngân sách: `O(log n)` thời gian, `O(1)` bộ nhớ phụ.
- Thêm sản phẩm: tìm vị trí `O(log n)`, nhưng chèn vào list phải dịch chuyển phần tử nên `O(n)` thời gian; cập nhật tập mã trung bình `O(1)`.
- Không có vòng lặp trong các hàm truy vấn `in_range`, `below`, `at_least`, `suggest`; không dùng `sort()`, `sorted()` hoặc `bisect` dạng chèn.

## 7. Chạy chương trình và kiểm tra

Trong thư mục bài làm, chạy:

```bash
python main.py
```

Đặt tệp `kiem_tra.py` do giảng viên cung cấp cùng thư mục, sau đó chạy:

```bash
python kiem_tra.py
```
