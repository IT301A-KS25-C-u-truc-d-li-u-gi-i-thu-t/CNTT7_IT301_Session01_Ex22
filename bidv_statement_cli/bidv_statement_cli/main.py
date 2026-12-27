"""Chương trình CLI mô phỏng sao kê tài khoản BIDV SmartBanking."""

from sao_ke import Statement, benchmark, format_row, format_vnd, make_rows


def print_menu():
    """In menu chính của ứng dụng."""
    print("===== BIDV - SAO KÊ TÀI KHOẢN =====")
    print("1. Xem sao kê")
    print("2. Thêm giao dịch")
    print("3. Tra giao dịch theo khoảng ngày")
    print("4. Đo so sánh hai cách tra")
    print("5. Thoát")


def main():
    """Vòng lặp điều khiển giao diện dòng lệnh."""
    stmt = Statement(make_rows())
    first_menu = True

    while True:
        if first_menu:
            print_menu()
            first_menu = False
        else:
            print()
            print("[menu chính]")

        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            for row in stmt.rows:
                print(format_row(row))

        elif choice == "2":
            tx_date = input("Ngày (YYYY-MM-DD): ").strip()
            raw_amount = input("Số tiền (âm là tiền ra): ").strip()
            raw_content = input("Nội dung: ")
            try:
                code, pos = stmt.add(tx_date, raw_amount, raw_content)
            except ValueError as err:
                print(f"Lỗi: {err}")
            else:
                print(f"Đã thêm {code} ở vị trí {pos}")

        elif choice == "3":
            date_from = input("Từ ngày (YYYY-MM-DD): ").strip()
            date_to = input("Đến ngày (YYYY-MM-DD): ").strip()
            try:
                items = stmt.period(date_from, date_to)
                count, money_in, money_out = stmt.summary(date_from, date_to)
            except ValueError as err:
                print(f"Lỗi: {err}")
            else:
                for row in items:
                    print(format_row(row))
                print(
                    f"Có {count} giao dịch | tiền vào {format_vnd(money_in)} "
                    f"| tiền ra {format_vnd(money_out)}"
                )

        elif choice == "4":
            table = benchmark((20000, 40000, 80000), 200)
            print("n | duyệt cả sổ (ms) | bisect (ms)")
            for n, scan_ms, bisect_ms in table:
                print(f"{n} | {scan_ms:.1f} | {bisect_ms:.2f}")

        elif choice == "5":
            print(f"Sổ có {len(stmt.rows)} giao dịch. Tạm biệt!")
            break

        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
