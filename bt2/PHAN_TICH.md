# PHÂN TÍCH VÀ THIẾT KẾ — Techcombank Savings CLI

Quy tắc tính (số nguyên, đồng): `lãi một tháng = số dư * lãi suất (điểm cơ bản) // 120000`.
Lãi được nhập vào gốc, tháng sau tính lãi trên số dư mới.
Lãi suất lưu bằng **điểm cơ bản** (6,5%/năm → 650) để mọi phép tính đều là số nguyên.

## 1. Input / Output từng chức năng

| Chức năng | Input | Output trường hợp thường | Trường hợp đặc biệt / bẫy |
|---|---|---|---|
| Menu | chuỗi `1`–`5` | gọi chức năng tương ứng | khác `1`–`5` (kể cả rỗng) → `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`; chọn 2–4 khi chưa nhập dữ liệu → `Chưa nhập tiền gửi và lãi suất (chức năng 1).` |
| 1. Nhập | tiền gửi (`parse_money`), lãi suất %/năm (`parse_rate`, nhận `6,5` hoặc `6.5`) | `Đã lưu: gửi 100.000.000đ, lãi 6.50%/năm.` | tiền sai → `Lỗi: Số tiền phải là số nguyên dương, tối đa 1.000.000.000.000`; lãi sai → `Lỗi: Lãi suất phải là số từ 0 đến 20, tối đa 2 chữ số thập phân`. Nhập sai thì giữ nguyên dữ liệu cũ. Lãi 0% là hợp lệ. |
| 2. Số dư sau n tháng | n (1–600) | `Sau 12 tháng: 106.697.178đ` | n sai → `Lỗi: Số tháng phải là số nguyên từ 1 đến 600`; lãi 0 → số dư không đổi (không phải lỗi). |
| 3. Số tháng đạt mục tiêu | số tiền mục tiêu (`parse_money`) | `Cần 13 tháng để đạt 106.697.179đ.` | **Bẫy 3**: mục tiêu ≤ tiền gửi → `Cần 0 tháng để đạt …`. **Bẫy 1**: lãi tháng = 0 → `Lỗi: Số dư không tăng, không bao giờ đạt mục tiêu` (báo ngay ở tầng đầu tiên). **Bẫy 2**: > 600 tháng → `Lỗi: Cần hơn 600 tháng để đạt mục tiêu`. Mục tiêu sai → lỗi số tiền. |
| 4. Bảng cuối năm | số năm (1–50) | mỗi năm một dòng `Năm 1: 106.697.178đ` | số năm sai → `Lỗi: Số năm phải là số nguyên từ 1 đến 50`. |
| 5. Thoát | — | `Cảm ơn quý khách đã tin dùng Techcombank. Hẹn gặp lại!` | Hết dữ liệu vào (EOF) cũng thoát êm. |

## 2. Luồng chương trình

```
account ← {} (rỗng)
in MENU
lặp mãi:
    đọc lựa chọn (EOF → chào, thoát)
    nếu "5": chào, thoát
    nếu không thuộc 1..4: in lỗi menu
    ngược lại nếu chọn 2..4 mà account rỗng: in "Chưa nhập ..."
    ngược lại:
        thử chạy chức năng
            (hàm parse_* và months_to_reach ném ValueError(thông báo) khi sai/bẫy)
        bắt ValueError e → in "Lỗi: " + e
    in dòng trống + MENU
```

Hàm nghiệp vụ trong `tiet_kiem.py` không gọi `input()`/`print()`: chúng trả về giá trị hoặc ném `ValueError`; `main.py` lo việc nhập/in.

## 3. Các hàm đệ quy

### `balance_after(balance, rate_bp, months)`
- **Cơ sở:** `months == 0` → trả về `balance`.
- **Đệ quy:** `balance_after(balance + lãi(balance), rate_bp, months - 1)`.
- **Dừng:** `months` là số tự nhiên và giảm đúng 1 mỗi tầng → sau `months` tầng chắc chắn về 0, **không phụ thuộc lãi** (lãi 0 thì số dư đứng yên, nhưng `months` vẫn giảm). Tối đa 600 + 1 tầng.

### `months_to_reach(balance, rate_bp, target, months_left=600)`
- **Cơ sở 1:** `balance >= target` → 0 (bẫy 3).
- **Cơ sở 2:** `lãi(balance) == 0` → ném `ValueError("Số dư không tăng, ...")` (bẫy 1).
- **Cơ sở 3:** `months_left == 0` → ném `ValueError("Cần hơn 600 tháng ...")` (bẫy 2).
- **Đệ quy:** `1 + months_to_reach(balance + lãi, rate_bp, target, months_left - 1)`.
- **Dừng:**
  - Bản thử đầu tiên bị treo vì khi lãi = 0, lời gọi tiếp theo nhận **đúng cùng tham số** (`balance` không đổi) → không tiến về cơ sở. Cơ sở 2 chặn trường hợp này ngay ở tầng đầu.
  - Nếu lãi > 0 ở tầng đầu thì số dư tăng dần nên lãi ở các tầng sau cũng > 0 (lãi đồng biến theo số dư) → cơ sở 2 chỉ có thể xảy ra ở tầng đầu, tức báo "ngay".
  - Ngoài ra `months_left` giảm 1 mỗi tầng nên dù thế nào cũng về 0 → **luôn dừng**, kể cả khi số dư tăng rất chậm.

### `yearly_table(balance, rate_bp, years)`
- **Cơ sở:** `years == 0` → `[]`.
- **Đệ quy:** `cuoi_nam = balance_after(balance, rate_bp, 12)`; trả về `[cuoi_nam] + yearly_table(cuoi_nam, rate_bp, years - 1)`.
- **Dừng:** `years` giảm 1 mỗi tầng, tối đa 50 tầng. Mỗi tầng gọi thêm `balance_after` sâu 13 tầng (nhưng nó trả về trước khi đệ quy tiếp), nên độ sâu tối đa khoảng 51 + 13 = 64.
- Dùng lại số dư cuối năm trước làm điểm xuất phát, nên tổng cộng chỉ tính 12·years tháng, không phải tính lại từ đầu cho mỗi năm.

## 4. Độ sâu đệ quy của `months_to_reach` và giới hạn 600

- Mỗi tầng ứng với một tháng; `months_left` bắt đầu từ 600 và giảm 1 mỗi tầng. Trường hợp xấu nhất là các tầng `months_left = 600, 599, …, 0`, tức **tối đa 601 tầng gọi** (tầng cuối hoặc trả về 0, hoặc ném "Cần hơn 600 tháng").
- Python mặc định giới hạn khoảng **1000 tầng** (`sys.getrecursionlimit()`). 601 tầng cộng vài tầng của `main` vẫn nằm dưới giới hạn đó, nên **không bao giờ có `RecursionError`**.
- Nếu không đặt giới hạn: lãi suất 0,01%/năm cho 100 triệu mà mục tiêu 1.000 tỷ thì cần hàng chục nghìn tháng, tức hàng chục nghìn tầng → `RecursionError`. Giới hạn 600 tháng (50 năm, cũng là giới hạn nghiệp vụ hợp lý) biến tình huống đó thành một thông báo nghiệp vụ rõ ràng.
- Tương tự `balance_after` sâu tối đa 601 tầng vì số tháng nhập bị giới hạn 1–600.

## 5. Kiểm thử

`python kiem_tra.py` gồm 6 mục: hàm đọc/định dạng; `balance_after`; `months_to_reach` với cả 3 bẫy (kể cả đúng 600 tháng); `yearly_table`; kiểm tra AST (không vòng lặp, có tự gọi, module không gọi `input`/`print`); chạy `main.py` với một loạt phím có dữ liệu sai.
