"""Module nghiệp vụ sao kê tài khoản BIDV (BIDV Statement CLI)."""

import bisect
from datetime import date
import random
import re
import time

_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
MIN_AMOUNT = -500_000_000
MAX_AMOUNT = 500_000_000


def make_rows():
    """Dữ liệu mẫu ban đầu của sổ sao kê (có sẵn)."""
    return [
        ("2026-12-01", "GD0001", 15_000_000, "Nhận lương"),
        ("2026-12-01", "GD0002", -350_000, "Thanh toán điện"),
        ("2026-12-03", "GD0003", -1_200_000, "Chuyển khoản"),
        ("2026-12-05", "GD0004", -89_000, "Mua sắm online"),
        ("2026-12-05", "GD0005", 2_000_000, "Nhận chuyển khoản"),
        ("2026-12-05", "GD0006", -45_000, "Cà phê"),
        ("2026-12-08", "GD0007", -5_000_000, "Gửi tiết kiệm"),
        ("2026-12-10", "GD0008", -150_000, "Nạp điện thoại"),
    ]


def period_scan(rows, date_from, date_to):
    """Duyệt tuyến tính toàn bộ rows để lấy giao dịch trong [date_from, date_to] (có sẵn)."""
    return [r for r in rows if date_from <= r[0] <= date_to]


def fake_rows(rng, n):
    """Sinh ngẫu nhiên n giao dịch đã xếp theo ngày (có sẵn)."""
    contents = [
        "Nhận lương", "Thanh toán điện", "Chuyển khoản", "Mua sắm online",
        "Nhận chuyển khoản", "Cà phê", "Gửi tiết kiệm", "Nạp điện thoại",
    ]
    dates_list = []
    for _ in range(n):
        month = rng.randint(1, 12)
        day = rng.randint(1, 28)
        dates_list.append(f"2026-{month:02d}-{day:02d}")
    dates_list.sort()
    rows = []
    for idx, d in enumerate(dates_list, start=1):
        code = f"GD{idx:04d}" if idx < 10000 else f"GD{idx}"
        sign = -1 if rng.random() < 0.65 else 1
        amount = sign * rng.randint(1, 500) * 1000
        content = contents[idx % len(contents)]
        rows.append((d, code, amount, content))
    return rows


def validate_date(value):
    """Kiểm tra chuỗi ngày YYYY-MM-DD hợp lệ theo lịch."""
    if not isinstance(value, str) or not _DATE_RE.match(value):
        raise ValueError("Ngày phải có dạng YYYY-MM-DD")
    parts = value.split("-")
    year, month, day = int(parts[0]), int(parts[1]), int(parts[2])
    try:
        date(year, month, day)
    except ValueError as exc:
        raise ValueError("Ngày phải có dạng YYYY-MM-DD") from exc
    return value


def validate_amount(raw_amount):
    """Kiểm tra số tiền là số nguyên khác 0 trong [-500000000, 500000000]."""
    if isinstance(raw_amount, bool):
        raise ValueError("Số tiền phải là số nguyên khác 0, từ -500000000 đến 500000000")
    if isinstance(raw_amount, int):
        amount = raw_amount
    elif isinstance(raw_amount, str):
        text = raw_amount.strip()
        if not text:
            raise ValueError("Số tiền phải là số nguyên khác 0, từ -500000000 đến 500000000")
        if text.startswith("+"):
            text = text[1:]
        if text.startswith("-"):
            digits = text[1:]
            sign = -1
        else:
            digits = text
            sign = 1
        if not digits.isdigit():
            raise ValueError("Số tiền phải là số nguyên khác 0, từ -500000000 đến 500000000")
        amount = sign * int(digits)
    else:
        raise ValueError("Số tiền phải là số nguyên khác 0, từ -500000000 đến 500000000")

    if amount == 0 or amount < MIN_AMOUNT or amount > MAX_AMOUNT:
        raise ValueError("Số tiền phải là số nguyên khác 0, từ -500000000 đến 500000000")
    return amount


def validate_content(raw_content):
    """Kiểm tra nội dung sau khi strip có độ dài từ 1 đến 30 ký tự."""
    if not isinstance(raw_content, str):
        raise ValueError("Nội dung phải có từ 1 đến 30 ký tự")
    content = raw_content.strip()
    if len(content) < 1 or len(content) > 30:
        raise ValueError("Nội dung phải có từ 1 đến 30 ký tự")
    return content


def format_vnd(amount):
    """Định dạng số tiền kiểu Việt Nam, ví dụ 15000000 -> 15.000.000đ."""
    sign = "-" if amount < 0 else ""
    digits = f"{abs(amount):,}".replace(",", ".")
    return f"{sign}{digits}đ"


def format_row(row):
    """Định dạng một dòng giao dịch theo chuẩn CLI."""
    tx_date, code, amount, content = row
    return f"{tx_date} | {code} | {format_vnd(amount)} | {content}"


class Statement:
    """Quản lý sổ sao kê với rows và list ngày song song dates."""

    def __init__(self, rows=None):
        initial = list(rows) if rows is not None else []
        self.rows = initial
        self.dates = [r[0] for r in initial]
        max_num = 0
        for _, code, _, _ in initial:
            if code.startswith("GD") and code[2:].isdigit():
                num = int(code[2:])
                if num > max_num:
                    max_num = num
        self.next_no = max_num + 1

    def bounds(self, date_from, date_to):
        """Tìm cặp chỉ số (left, right) cho [date_from, date_to] bằng bisect (không vòng lặp)."""
        validate_date(date_from)
        validate_date(date_to)
        if date_from > date_to:
            raise ValueError(f"Khoảng ngày không hợp lệ: {date_from} - {date_to}")
        left = bisect.bisect_left(self.dates, date_from)
        right = bisect.bisect_right(self.dates, date_to)
        return left, right

    def period(self, date_from, date_to):
        """Trả về danh sách giao dịch trong khoảng [date_from, date_to]."""
        left, right = self.bounds(date_from, date_to)
        return self.rows[left:right]

    def summary(self, date_from, date_to):
        """Trả về (số giao dịch, tổng tiền vào, tổng tiền ra) trong [date_from, date_to]."""
        items = self.period(date_from, date_to)
        count = len(items)
        money_in = 0
        money_out = 0
        for _, _, amount, _ in items:
            if amount > 0:
                money_in += amount
            elif amount < 0:
                money_out += amount
        return count, money_in, money_out

    def add(self, tx_date, raw_amount, raw_content):
        """Thêm giao dịch mới đúng vị trí theo ngày (sau các giao dịch cùng ngày)."""
        valid_date = validate_date(tx_date)
        amount = validate_amount(raw_amount)
        content = validate_content(raw_content)

        # bisect_right đặt giao dịch mới sau mọi giao dịch có cùng ngày.
        pos = bisect.bisect_right(self.dates, valid_date)
        code = f"GD{self.next_no:04d}"
        row = (valid_date, code, amount, content)

        self.rows.insert(pos, row)
        self.dates.insert(pos, valid_date)
        self.next_no += 1
        return code, pos


def benchmark(sizes=(20000, 40000, 80000), queries=200):
    """Đo thời gian (ms) của period_scan và bounds trên các kích thước sổ giả."""
    rng = random.Random(42)
    results = []
    for n in sizes:
        rows = fake_rows(rng, n)
        stmt = Statement(rows)
        pairs = []
        for _ in range(queries):
            d1 = f"2026-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}"
            d2 = f"2026-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}"
            pairs.append((min(d1, d2), max(d1, d2)))

        t0 = time.perf_counter()
        for d1, d2 in pairs:
            period_scan(rows, d1, d2)
        scan_ms = (time.perf_counter() - t0) * 1000.0

        t1 = time.perf_counter()
        for d1, d2 in pairs:
            stmt.bounds(d1, d2)
        bisect_ms = (time.perf_counter() - t1) * 1000.0

        results.append((n, scan_ms, bisect_ms))
    return results
