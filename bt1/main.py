"""Highlands Membership CLI - chương trình menu."""

import sys

from tich_diem import (
    SAMPLE_BILLS,
    add_bill,
    count_big,
    format_money,
    largest,
    parse_amount,
    parse_threshold,
    tier,
    total_points,
)

MENU = """===== HIGHLANDS COFFEE - THẺ THÀNH VIÊN =====
1. Xem lịch sử và điểm
2. Thêm hóa đơn
3. Đếm hóa đơn lớn
4. Hóa đơn lớn nhất
5. Thoát"""

MSG_EMPTY = "Chưa có hóa đơn nào."
MSG_BAD_AMOUNT = "Lỗi: Số tiền phải là số nguyên từ 1.000 đến 5.000.000"
MSG_BAD_THRESHOLD = "Lỗi: Ngưỡng phải là số nguyên dương"
MSG_BAD_CHOICE = "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
MSG_BYE = "Cảm ơn quý khách. Hẹn gặp lại!"
MSG_TOO_DEEP = "Lỗi: Lịch sử quá dài để tính bằng đệ quy."


def show_history(bills):
    """Chức năng 1: in từng hóa đơn có số thứ tự, rồi điểm và hạng."""
    if not bills:
        print(MSG_EMPTY)
        return
    for index, amount in enumerate(bills, start=1):
        print(f"{index}. {format_money(amount)}")
    points = total_points(bills)
    print(f"Điểm: {points} - Hạng: {tier(points)}")


def add_new_bill(bills):
    """Chức năng 2: nhập số tiền, kiểm tra, thêm vào cuối lịch sử."""
    amount = parse_amount(input("Số tiền hóa đơn (đồng): "))
    if amount is None:
        print(MSG_BAD_AMOUNT)
        return
    add_bill(bills, amount)
    print(f"Đã thêm hóa đơn {format_money(amount)}. "
          f"Điểm mới: {total_points(bills)}.")


def count_big_bills(bills):
    """Chức năng 3: nhập ngưỡng, đếm hóa đơn >= ngưỡng."""
    threshold = parse_threshold(input("Ngưỡng (đồng): "))
    if threshold is None:
        print(MSG_BAD_THRESHOLD)
        return
    count = count_big(bills, threshold)
    print(f"Có {count} hóa đơn từ {format_money(threshold)} trở lên.")


def show_largest(bills):
    """Chức năng 4: in hóa đơn lớn nhất."""
    biggest = largest(bills)
    if biggest is None:
        print(MSG_EMPTY)
    else:
        print(f"Hóa đơn lớn nhất: {format_money(biggest)}")


def main():
    """Vòng lặp menu chính; không dừng vì lỗi nhập liệu."""
    # Đảm bảo in được tiếng Việt trên console Windows
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stdin.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

    bills = list(SAMPLE_BILLS)  # bản sao, không đụng vào dữ liệu mẫu
    actions = {
        "1": show_history,
        "2": add_new_bill,
        "3": count_big_bills,
        "4": show_largest,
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
            continue

        try:
            actions[choice](bills)
        except EOFError:
            print()
            print(MSG_BYE)
            return
        except RecursionError:  # lịch sử quá dài (xem PHAN_TICH.md)
            print(MSG_TOO_DEEP)

        print()
        print(MENU)


if __name__ == "__main__":
    main()
