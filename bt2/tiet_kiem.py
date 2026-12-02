"""Techcombank Savings - các hàm nghiệp vụ tiết kiệm tích lũy.

Quy tắc (số nguyên, đồng):
    lãi một tháng = số dư * lãi suất (điểm cơ bản) // 120000
Tiền lãi mỗi tháng được nhập vào gốc.

Ba hàm balance_after, months_to_reach, yearly_table viết bằng ĐỆ QUY,
không dùng vòng lặp. Các hàm ở đây KHÔNG gọi input() hay print():
dữ liệu sai được báo bằng ValueError kèm thông báo để main.py in ra.
"""

# Giới hạn nghiệp vụ
MAX_MONTHS = 600          # tối đa 600 tháng (50 năm)
MAX_YEARS = 50
MAX_MONEY = 1000000000000  # 1.000 tỷ đồng
MAX_RATE_BP = 2000         # 20%/năm = 2000 điểm cơ bản
RATE_DIVISOR = 120000      # 12 tháng * 10000 (điểm cơ bản -> tỷ lệ)

# Thông báo lỗi (main.py in dạng "Lỗi: <thông báo>")
MSG_BAD_MONEY = "Số tiền phải là số nguyên dương, tối đa 1.000.000.000.000"
MSG_BAD_RATE = "Lãi suất phải là số từ 0 đến 20, tối đa 2 chữ số thập phân"
MSG_BAD_MONTHS = "Số tháng phải là số nguyên từ 1 đến 600"
MSG_BAD_YEARS = "Số năm phải là số nguyên từ 1 đến 50"
MSG_NEVER = "Số dư không tăng, không bao giờ đạt mục tiêu"
MSG_TOO_LONG = "Cần hơn 600 tháng để đạt mục tiêu"


# ---------------------------------------------------------------- Có sẵn
def parse_money(text):
    """(Có sẵn) Đọc số tiền (đồng) từ chuỗi nhập.

    Chấp nhận chữ số, cho phép dấu chấm phân cách nghìn ('100.000.000').
    Trả về số nguyên 1 .. 1.000.000.000.000.
    Sai -> ValueError("Số tiền phải là số nguyên dương, tối đa 1.000.000.000.000").
    """
    digits = text.strip().replace(".", "")
    if not digits.isdigit():
        raise ValueError(MSG_BAD_MONEY)
    amount = int(digits)
    if amount <= 0 or amount > MAX_MONEY:
        raise ValueError(MSG_BAD_MONEY)
    return amount


def parse_rate(text):
    """(Có sẵn) Đọc lãi suất %/năm, trả về số điểm cơ bản (6,5 -> 650).

    Chấp nhận dấu phẩy hoặc dấu chấm thập phân, tối đa 2 chữ số sau dấu.
    Phạm vi 0 .. 20 (%/năm); 0% hợp lệ.
    Sai -> ValueError("Lãi suất phải là số từ 0 đến 20, tối đa 2 chữ số thập phân").
    """
    text = text.strip().replace(",", ".")
    whole, _, frac = text.partition(".")
    if not whole.isdigit() or (frac and not frac.isdigit()) or len(frac) > 2:
        raise ValueError(MSG_BAD_RATE)
    if text.endswith("."):  # '6.' không hợp lệ
        raise ValueError(MSG_BAD_RATE)
    rate_bp = int(whole) * 100 + int(frac.ljust(2, "0") or "0")
    if rate_bp > MAX_RATE_BP:
        raise ValueError(MSG_BAD_RATE)
    return rate_bp


# ---------------------------------------------------------------- Tiện ích
def parse_months(text):
    """Đọc số tháng 1..600. Sai -> ValueError(MSG_BAD_MONTHS)."""
    text = text.strip()
    if not text.isdigit() or not 1 <= int(text) <= MAX_MONTHS:
        raise ValueError(MSG_BAD_MONTHS)
    return int(text)


def parse_years(text):
    """Đọc số năm 1..50. Sai -> ValueError(MSG_BAD_YEARS)."""
    text = text.strip()
    if not text.isdigit() or not 1 <= int(text) <= MAX_YEARS:
        raise ValueError(MSG_BAD_YEARS)
    return int(text)


def format_money(amount):
    """Định dạng tiền kiểu Việt Nam: 100000000 -> '100.000.000đ'."""
    return f"{amount:,}".replace(",", ".") + "đ"


def format_rate(rate_bp):
    """Định dạng lãi suất từ điểm cơ bản: 650 -> '6.50%'."""
    return f"{rate_bp // 100}.{rate_bp % 100:02d}%"


def monthly_interest(balance, rate_bp):
    """Lãi một tháng = số dư * lãi suất (điểm cơ bản) // 120000."""
    return balance * rate_bp // RATE_DIVISOR


# ---------------------------------------------------------------- Đệ quy
def balance_after(balance, rate_bp, months):
    """Số dư sau `months` tháng, lãi nhập gốc hằng tháng (đệ quy).

    Cơ sở : months == 0 -> số dư hiện tại.
    Đệ quy: balance_after(số dư + lãi tháng này, rate_bp, months - 1).
    Dừng  : months giảm 1 mỗi tầng, tối đa 600 tầng.
    """
    if months == 0:
        return balance
    new_balance = balance + monthly_interest(balance, rate_bp)
    return balance_after(new_balance, rate_bp, months - 1)


def months_to_reach(balance, rate_bp, target, months_left=MAX_MONTHS):
    """Số tháng ít nhất để số dư >= target (đệ quy).

    Cơ sở 1: balance >= target           -> 0 tháng (kể cả lúc mới gửi).
    Cơ sở 2: lãi tháng này == 0           -> ValueError(MSG_NEVER) ngay.
    Cơ sở 3: months_left == 0 (hết 600)  -> ValueError(MSG_TOO_LONG).
    Đệ quy : 1 + months_to_reach(số dư + lãi, rate_bp, target, months_left - 1).
    Dừng   : months_left giảm 1 mỗi tầng -> tối đa 601 tầng gọi.
    """
    if balance >= target:
        return 0
    interest = monthly_interest(balance, rate_bp)
    if interest == 0:
        # Số dư không đổi -> nếu gọi tiếp sẽ lặp lại đúng trạng thái này mãi
        raise ValueError(MSG_NEVER)
    if months_left == 0:
        raise ValueError(MSG_TOO_LONG)
    return 1 + months_to_reach(balance + interest, rate_bp, target,
                               months_left - 1)


def yearly_table(balance, rate_bp, years):
    """List số dư cuối năm 1..years (đệ quy).

    Cơ sở : years == 0 -> [].
    Đệ quy: số dư cuối năm nay = balance_after(balance, rate_bp, 12),
            nối với yearly_table(số dư đó, rate_bp, years - 1).
    Dừng  : years giảm 1 mỗi tầng, tối đa 50 tầng (+12 tầng của balance_after).
    """
    if years == 0:
        return []
    end_of_year = balance_after(balance, rate_bp, 12)
    return [end_of_year] + yearly_table(end_of_year, rate_bp, years - 1)
