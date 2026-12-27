"""Giao diện dòng lệnh Nguyễn Kim Price Filter CLI."""

from loc_gia import (
    make_catalog, check_price, in_range, below, at_least,
    suggest, add_product,
)


def format_price(price):
    """Định dạng số nguyên theo nhóm hàng nghìn bằng dấu chấm."""
    return f"{price:,}".replace(",", ".") + "đ"


def show_products(products):
    """In danh sách sản phẩm theo thứ tự hiện tại."""
    for index, (price, code, name) in enumerate(products, start=1):
        print(f"{index}. {code} | {name} | {format_price(price)}")
    print(f"Có {len(products)} sản phẩm")


def show_menu():
    print("===== NGUYỄN KIM - LỌC SẢN PHẨM THEO GIÁ =====")
    print("1. Xem danh mục")
    print("2. Lọc theo giá")
    print("3. Gợi ý theo ngân sách")
    print("4. Thêm sản phẩm")
    print("5. Thoát")


def filter_menu(catalog):
    print("1. Trong khoảng giá")
    print("2. Dưới mức giá")
    print("3. Từ mức giá trở lên")
    print("4. Quay lại")
    choice = input("Chọn cách lọc (1-4): ").strip()

    if choice == "4":
        return
    if choice not in ("1", "2", "3"):
        print("Lỗi: Lựa chọn lọc phải từ 1 đến 4")
        return

    try:
        if choice == "1":
            low = check_price(input("Giá từ: "))
            high = check_price(input("Giá đến: "))
            show_products(in_range(catalog, low, high))
        elif choice == "2":
            price = check_price(input("Giá: "))
            show_products(below(catalog, price))
        else:
            price = check_price(input("Giá: "))
            show_products(at_least(catalog, price))
    except ValueError as error:
        print(f"Lỗi: {error}")


def show_suggestion(catalog):
    try:
        budget = check_price(input("Ngân sách: "))
        best, next_product = suggest(catalog, budget)
        if best is None:
            print("Vừa túi tiền nhất: không có")
        else:
            price, code, name = best
            print(f"Vừa túi tiền nhất: {code} | {name} | {format_price(price)}")
        if next_product is None:
            print("Rẻ nhất vượt ngân sách: không có")
        else:
            price, code, name = next_product
            print(f"Rẻ nhất vượt ngân sách: {code} | {name} | {format_price(price)}")
    except ValueError as error:
        print(f"Lỗi: {error}")


def add_from_input(catalog, codes):
    try:
        price_text = input("Giá sản phẩm: ")
        code = input("Mã sản phẩm: ")
        name = input("Tên sản phẩm: ")
        record, position = add_product(catalog, codes, price_text, code, name)
        print(f"Đã thêm {record[1]} ở vị trí {position + 1}")
    except ValueError as error:
        print(f"Lỗi: {error}")


def main():
    catalog = make_catalog()
    codes = {record[1] for record in catalog}

    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()

        if choice == "1":
            show_products(catalog)
        elif choice == "2":
            filter_menu(catalog)
        elif choice == "3":
            show_suggestion(catalog)
        elif choice == "4":
            add_from_input(catalog, codes)
        elif choice == "5":
            print(f"Danh mục có {len(catalog)} sản phẩm. Tạm biệt!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
