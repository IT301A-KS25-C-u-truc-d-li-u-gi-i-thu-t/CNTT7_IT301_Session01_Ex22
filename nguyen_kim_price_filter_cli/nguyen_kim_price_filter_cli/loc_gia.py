"""Các nghiệp vụ lọc và quản lý danh mục sản phẩm Nguyễn Kim."""

from bisect import bisect_left
import re


def make_catalog():
    """Tạo danh mục mẫu đã xếp theo giá rồi theo mã."""
    return [
        (2490000, "NK1007", "Nồi chiên không dầu"),
        (3990000, "NK1002", "Máy lọc không khí"),
        (3990000, "NK1005", "Lò vi sóng"),
        (6490000, "NK1001", "Máy giặt 8kg"),
        (8990000, "NK1004", "Tủ lạnh 300L"),
        (8990000, "NK1008", "Điều hòa 1HP"),
        (12990000, "NK1003", "Tivi 55 inch"),
        (24990000, "NK1006", "Laptop văn phòng"),
    ]


def check_price(value):
    """Đổi giá có dấu chấm thành số nguyên và kiểm tra giới hạn."""
    if isinstance(value, int):
        price = value
    else:
        raw = str(value).strip()
        # Chỉ chấp nhận chữ số, có thể phân tách hàng nghìn bằng dấu chấm.
        if not raw or not re.fullmatch(r"\d+(?:\.\d{3})*", raw):
            raise ValueError("Giá phải là số nguyên từ 0 đến 200000000")
        price = int(raw.replace(".", ""))
    if price < 0 or price > 200000000:
        raise ValueError("Giá phải là số nguyên từ 0 đến 200000000")
    return price


def in_range(catalog, low, high):
    """Lấy các sản phẩm có giá nằm trong đoạn đóng [low, high]."""
    if low > high:
        raise ValueError(
            f"Khoảng giá không hợp lệ: {low:,.0f}đ - {high:,.0f}đ".replace(",", ".")
        )
    start = bisect_left(catalog, (low,))
    stop = bisect_left(catalog, (high + 1,))
    return catalog[start:stop]


def below(catalog, price):
    """Lấy sản phẩm có giá nhỏ hơn hẳn price."""
    stop = bisect_left(catalog, (price,))
    return catalog[:stop]


def at_least(catalog, price):
    """Lấy sản phẩm có giá lớn hơn hoặc bằng price."""
    start = bisect_left(catalog, (price,))
    return catalog[start:]


def suggest(catalog, budget):
    """Trả về sản phẩm đắt nhất không vượt ngân sách và sản phẩm rẻ nhất vượt ngân sách."""
    split = bisect_left(catalog, (budget + 1,))
    best = catalog[split - 1] if split > 0 else None
    next_product = catalog[split] if split < len(catalog) else None
    return best, next_product


def add_product(catalog, codes, price_text, code_text, name_text):
    """Kiểm tra và chèn sản phẩm theo thứ tự giá, mã; trả về bản ghi và vị trí 0-based."""
    price = check_price(price_text)
    code = str(code_text).strip().upper()
    name = str(name_text).strip()

    if not re.fullmatch(r"NK\d{4}", code):
        raise ValueError("Mã sản phẩm phải có dạng NK và 4 chữ số")
    if code in codes:
        raise ValueError(f"Mã sản phẩm đã có: {code}")
    if not 1 <= len(name) <= 40:
        raise ValueError("Tên sản phẩm phải có từ 1 đến 40 ký tự")

    record = (price, code, name)
    position = bisect_left(catalog, (price, code, ""))
    catalog.insert(position, record)
    codes.add(code)
    return record, position
