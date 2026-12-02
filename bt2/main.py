"""Techcombank Savings CLI - chương trình menu."""

import sys

from tiet_kiem import (
    balance_after,
    format_money,
    format_rate,
    months_to_reach,
    parse_money,
    parse_months,
    parse_rate,
    parse_years,
    yearly_table,
)

MENU = """===== TECHCOMBANK - TIẾT KIỆM TÍCH LŨY =====
1. Nhập tiền gửi và lãi suất
2. Số dư sau n tháng
3. Số tháng để đạt mục tiêu
4. Bảng số dư cuối mỗi năm
5. Thoát"""

MSG_NO_DATA = "Chưa nhập tiền gửi và lãi suất (chức năng 1)."
MSG_BAD_CHOICE = "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
MSG_BYE = "Cảm ơn quý khách đã tin dùng Techcombank. Hẹn gặp lại!"


def enter_deposit(account):
    """Chức năng 1: nhập tiền gửi và lãi suất, lưu vào account."""
    principal = parse_money(input("Tiền gửi (đồng): "))
    rate_bp = parse_rate(input("Lãi suất (%/năm): "))
    # Chỉ lưu khi cả hai đều hợp lệ
    account["principal"] = principal
    account["rate_bp"] = rate_bp
    print(f"Đã lưu: gửi {format_money(principal)}, "
          f"lãi {format_rate(rate_bp)}/năm.")


def show_balance_after(account):
    """Chức năng 2: số dư sau n tháng."""
    months = parse_months(input("Số tháng: "))
    result = balance_after(account["principal"], account["rate_bp"], months)
    print(f"Sau {months} tháng: {format_money(result)}")


def show_months_to_reach(account):
    """Chức năng 3: số tháng để đạt mục tiêu (bẫy 1, 2, 3 nằm trong hàm)."""
    target = parse_money(input("Số tiền mục tiêu (đồng): "))
    months = months_to_reach(account["principal"], account["rate_bp"], target)
    print(f"Cần {months} tháng để đạt {format_money(target)}.")


def show_yearly_table(account):
    """Chức năng 4: bảng số dư cuối mỗi năm."""
    years = parse_years(input("Số năm: "))
    balances = yearly_table(account["principal"], account["rate_bp"], years)
    for year, amount in enumerate(balances, start=1):
        print(f"Năm {year}: {format_money(amount)}")


def main():
    """Vòng lặp menu chính; không dừng vì lỗi ở bất kỳ thao tác nào."""
    # Đảm bảo in/đọc được tiếng Việt trên console Windows
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stdin.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

    account = {}  # rỗng cho tới khi chạy chức năng 1
    actions = {
        "1": enter_deposit,
        "2": show_balance_after,
        "3": show_months_to_reach,
        "4": show_yearly_table,
    }

    print(MENU)
    while True:
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
        except EOFError:  # hết dữ liệu vào -> thoát êm
            print()
            print(MSG_BYE)
            return

        if choice == "5":
            print(MSG_BYE)
            return
        if choice not in actions:
            print(MSG_BAD_CHOICE)
        elif choice != "1" and not account:
            print(MSG_NO_DATA)
        else:
            try:
                actions[choice](account)
            except ValueError as exc:  # dữ liệu sai hoặc bẫy 1, 2
                print(f"Lỗi: {exc}")
            except EOFError:
                print()
                print(MSG_BYE)
                return

        print()
        print(MENU)


if __name__ == "__main__":
    main()
