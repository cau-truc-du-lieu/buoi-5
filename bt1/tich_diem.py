"""Highlands Membership - các hàm nghiệp vụ tích điểm.

Ba hàm total_points, count_big, largest được viết bằng ĐỆ QUY
(tách phần tử đầu bills[0] và phần còn lại bills[1:]), không dùng vòng lặp,
không làm thay đổi list lịch sử truyền vào.
Các hàm ở đây KHÔNG gọi input() hay print().
"""

# Lịch sử hóa đơn mẫu (đồng), cũ trước mới sau
SAMPLE_BILLS = [45000, 120000, 59000, 35000, 210000, 65000]

# Giới hạn số tiền hợp lệ của một hóa đơn
MIN_AMOUNT = 1000
MAX_AMOUNT = 5000000

# Mỗi 10.000đ được 1 điểm
POINT_UNIT = 10000


# ---------------------------------------------------------------- Có sẵn
def tier(points):
    """(Có sẵn) Trả về hạng thẻ theo tổng điểm."""
    if points >= 200:
        return "Kim cương"
    if points >= 100:
        return "Vàng"
    if points >= 50:
        return "Bạc"
    return "Thành viên"


# ---------------------------------------------------------------- Tiện ích
def bill_points(amount):
    """Điểm của một hóa đơn: số tiền // 10000 (dưới 10.000đ được 0 điểm)."""
    return amount // POINT_UNIT


def format_money(amount):
    """Định dạng số tiền kiểu Việt Nam: 45000 -> '45.000đ'."""
    return f"{amount:,}".replace(",", ".") + "đ"


def parse_amount(text):
    """Đọc số tiền hóa đơn từ chuỗi nhập.

    Trả về số nguyên nếu hợp lệ (1.000 - 5.000.000), ngược lại trả về None.
    """
    text = text.strip()
    # Chỉ chấp nhận chuỗi toàn chữ số (loại '1.5', 'abc', '-5', '')
    if not text.isdigit():
        return None
    amount = int(text)
    if amount < MIN_AMOUNT or amount > MAX_AMOUNT:
        return None
    return amount


def parse_threshold(text):
    """Đọc ngưỡng từ chuỗi nhập. Trả về số nguyên dương hoặc None."""
    text = text.strip()
    if not text.isdigit():
        return None
    threshold = int(text)
    if threshold <= 0:
        return None
    return threshold


def add_bill(bills, amount):
    """Thêm hóa đơn mới vào cuối lịch sử (chức năng 2 cố ý sửa lịch sử)."""
    bills.append(amount)
    return bills


# ---------------------------------------------------------------- Đệ quy
def total_points(bills):
    """Tổng điểm của mọi hóa đơn (đệ quy).

    Cơ sở : list rỗng -> 0 điểm.
    Đệ quy: điểm(hóa đơn đầu) + total_points(phần còn lại).
    """
    if not bills:
        return 0
    return bill_points(bills[0]) + total_points(bills[1:])


def count_big(bills, threshold):
    """Đếm số hóa đơn có số tiền >= threshold (đệ quy).

    Cơ sở : list rỗng -> 0.
    Đệ quy: (1 nếu hóa đơn đầu >= ngưỡng, ngược lại 0) + count_big(phần còn lại).
    """
    if not bills:
        return 0
    first_counts = 1 if bills[0] >= threshold else 0
    return first_counts + count_big(bills[1:], threshold)


def largest(bills):
    """Hóa đơn lớn nhất (đệ quy, không dùng max()).

    Cơ sở : list rỗng -> None; list một phần tử -> chính phần tử đó.
    Đệ quy: so sánh hóa đơn đầu với largest(phần còn lại).
    """
    if not bills:
        return None
    if len(bills) == 1:
        return bills[0]
    rest_largest = largest(bills[1:])
    return bills[0] if bills[0] >= rest_largest else rest_largest
