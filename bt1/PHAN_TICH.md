# PHÂN TÍCH & THIẾT KẾ — Highlands Membership CLI

## 1. Dữ liệu

- `bills`: list số nguyên (đồng), cũ trước mới sau. Chương trình chạy trên **bản sao** của `SAMPLE_BILLS`.
- Điểm một hóa đơn: `số tiền // 10000`. Tổng điểm → `tier(points)`: Thành viên (< 50), Bạc (≥ 50), Vàng (≥ 100), Kim cương (≥ 200).
- Tiền được in theo kiểu `45.000đ` (hàm `format_money`).

## 2. Input / Output từng chức năng

| Chức năng | Input | Output trường hợp thường | Bẫy |
|---|---|---|---|
| 1. Xem lịch sử | – | Mỗi dòng `i. <tiền>`, rồi `Điểm: <p> - Hạng: <hạng>` | Lịch sử rỗng → `Chưa có hóa đơn nào.` |
| 2. Thêm hóa đơn | Số tiền (chuỗi) | `Đã thêm hóa đơn <tiền>. Điểm mới: <p>.` | Không phải số nguyên hoặc ngoài khoảng 1.000–5.000.000 (`abc`, `1.5`, `999`, `5000001`, `-5`, rỗng) → `Lỗi: Số tiền phải là số nguyên từ 1.000 đến 5.000.000`, lịch sử giữ nguyên. Hóa đơn < 10.000đ vẫn được thêm, nhưng được 0 điểm; đúng 10.000đ được 1 điểm |
| 3. Đếm hóa đơn lớn | Ngưỡng (chuỗi) | `Có <k> hóa đơn từ <ngưỡng> trở lên.` (dùng `>=`) | Không phải số nguyên dương (`0`, `-1`, `x`, `2.5`) → `Lỗi: Ngưỡng phải là số nguyên dương`. Lịch sử rỗng → `Có 0 hóa đơn ...` |
| 4. Hóa đơn lớn nhất | – | `Hóa đơn lớn nhất: <tiền>` | Rỗng → `largest` trả `None` → `Chưa có hóa đơn nào.`; một hóa đơn → chính nó |
| 5. Thoát | – | `Cảm ơn quý khách. Hẹn gặp lại!` | – |
| Menu sai | `9`, `abc`, rỗng | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` rồi hỏi lại | – |

## 3. Luồng chương trình

```
bills ← bản sao SAMPLE_BILLS
in MENU
lặp:
    choice ← input("Chọn chức năng (1-5): ")      (EOF → in lời chào, thoát)
    nếu choice = "5": in lời chào; kết thúc
    nếu choice ∉ {1,2,3,4}: in "Lựa chọn không hợp lệ..."; quay lại hỏi
    gọi chức năng tương ứng   (bắt RecursionError → in lỗi, không dừng)
    in dòng trống, in lại MENU
```

Tách lớp: `tich_diem.py` chỉ tính toán và kiểm tra dữ liệu (`parse_amount`, `parse_threshold` trả `None` khi sai), không có `input()` hay `print()`. Mọi nhập/xuất nằm trong `main.py`.

## 4. Các hàm đệ quy

Cả ba hàm đều tách `bills[0]` (phần tử đầu) và `bills[1:]` (phần còn lại). Phép cắt tạo list mới, nên list gốc không bị đổi.

### `total_points(bills)`
- **Cơ sở:** `bills == []` → `0`.
- **Bước đệ quy:** `bills[0] // 10000 + total_points(bills[1:])`.
- **Vì sao dừng:** mỗi lần gọi, list ngắn đi đúng 1 phần tử, nên sau `n` lần gọi chắc chắn chạm list rỗng.

### `count_big(bills, threshold)`
- **Cơ sở:** `bills == []` → `0`.
- **Bước đệ quy:** `(1 nếu bills[0] >= threshold, ngược lại 0) + count_big(bills[1:], threshold)`.
- **Vì sao dừng:** giống trên, độ dài giảm 1 mỗi lần gọi, còn `threshold` giữ nguyên.

### `largest(bills)`
- **Cơ sở:** `[]` → `None`; `[x]` → `x`.
- **Bước đệ quy:** `m = largest(bills[1:])`, trả `bills[0]` nếu `bills[0] >= m`, ngược lại trả `m`. Phép so sánh viết tay, không dùng `max()`.
- **Vì sao dừng:** độ dài giảm 1 mỗi lần gọi và dừng ở 1 phần tử. List rỗng chỉ rơi vào trường hợp cơ sở `None` khi gọi trực tiếp, nên ta không bao giờ phải so sánh với `None`.

### Chuỗi lời gọi `total_points([45000, 120000, 59000])`

```
total_points([45000, 120000, 59000])
= 4 + total_points([120000, 59000])
        = 12 + total_points([59000])
                = 5 + total_points([])
                        = 0                  ← trường hợp cơ sở
                = 5 + 0 = 5
        = 12 + 5 = 17
= 4 + 17 = 21
```

Lời gọi đi xuống 4 tầng (3 phần tử + 1 tầng cơ sở), sau đó cộng dồn ngược lên và trả về **21**.

## 5. Hội viên có 5.000 hóa đơn thì sao?

- **Tràn ngăn xếp:** mỗi phần tử tạo thêm một tầng gọi hàm. Với 5.000 hóa đơn cần khoảng 5.000 tầng, nhưng Python mặc định chỉ cho khoảng **1.000** tầng (`sys.getrecursionlimit()`). Kết quả là `RecursionError: maximum recursion depth exceeded`. Đã chạy thử `total_points([20000]*5000)` và gặp đúng lỗi này. Python không tối ưu đệ quy đuôi, nên viết lại kiểu đệ quy đuôi cũng không giúp được.
- **Chậm và tốn bộ nhớ:** mỗi lần `bills[1:]` sao chép phần còn lại, mất O(n). Tổng thời gian là n + (n−1) + … ≈ **O(n²)**: khoảng 12,5 triệu phần tử được sao chép cho 5.000 hóa đơn. Trong lúc đệ quy, tất cả các bản sao còn sống trên ngăn xếp cùng lúc.
- **Cách xử lý trong bài:** `main.py` bắt `RecursionError` và in thông báo, để chương trình không bị dừng.
- **Cách khắc phục thực tế:** dùng vòng lặp hoặc `sum()` (O(n), không tốn ngăn xếp). Nếu buộc phải đệ quy thì có hai cách: chia đôi list, `f(trái) + f(phải)`, để độ sâu chỉ còn log₂ n ≈ 13 tầng; hoặc truyền chỉ số thay vì cắt list để bỏ chi phí sao chép. Tăng `sys.setrecursionlimit` chỉ là chữa cháy, vì vẫn có thể làm sập tiến trình.
