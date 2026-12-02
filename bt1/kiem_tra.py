"""Bộ kiểm tra 7 mục cho Highlands Membership CLI. Chạy: python kiem_tra.py"""

import ast
import inspect
import os
import subprocess
import sys

import tich_diem as td

HERE = os.path.dirname(os.path.abspath(__file__))
results = []


def check(name, func):
    """Chạy một mục kiểm tra, ghi nhận ĐẠT/TRƯỢT."""
    try:
        func()
        results.append((name, True, ""))
    except Exception as exc:  # noqa: BLE001
        results.append((name, False, f"{type(exc).__name__}: {exc}"))


def t1_tier_and_points():
    assert td.tier(0) == "Thành viên" and td.tier(49) == "Thành viên"
    assert td.tier(50) == "Bạc" and td.tier(100) == "Vàng"
    assert td.tier(200) == "Kim cương"
    assert td.bill_points(9999) == 0 and td.bill_points(10000) == 1
    assert td.format_money(45000) == "45.000đ"
    assert td.format_money(5000000) == "5.000.000đ"


def t2_total_points():
    assert td.total_points([]) == 0
    assert td.total_points([9000]) == 0
    assert td.total_points([10000]) == 1
    assert td.total_points(td.SAMPLE_BILLS) == 51
    assert td.total_points([45000, 120000, 59000]) == 21


def t3_count_big():
    assert td.count_big([], 1000) == 0
    assert td.count_big([60000], 60000) == 1  # bằng ngưỡng cũng tính
    assert td.count_big(td.SAMPLE_BILLS, 60000) == 3
    assert td.count_big(td.SAMPLE_BILLS + [95000], 60000) == 4


def t4_largest():
    assert td.largest([]) is None
    assert td.largest([35000]) == 35000
    assert td.largest(td.SAMPLE_BILLS) == 210000
    assert td.largest([5, 9, 9, 1]) == 9


def t5_recursive_no_loop():
    for func in (td.total_points, td.count_big, td.largest):
        tree = ast.parse(inspect.getsource(func))
        nodes = list(ast.walk(tree))
        assert not any(isinstance(n, (ast.For, ast.While, ast.comprehension))
                       for n in nodes), f"{func.__name__} có vòng lặp"
        calls = [n.func.id for n in nodes
                 if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)]
        assert func.__name__ in calls, f"{func.__name__} không gọi đệ quy"
        assert "max" not in calls and "sum" not in calls, \
            f"{func.__name__} dùng max/sum"


def t6_no_mutation_and_validation():
    bills = list(td.SAMPLE_BILLS)
    td.total_points(bills)
    td.count_big(bills, 50000)
    td.largest(bills)
    assert bills == td.SAMPLE_BILLS, "lịch sử bị thay đổi"
    for bad in ["abc", "1.5", "999", "5000001", "-5000", ""]:
        assert td.parse_amount(bad) is None, bad
    assert td.parse_amount("1000") == 1000
    assert td.parse_amount("5000000") == 5000000
    for bad in ["0", "-1", "x", "2.5"]:
        assert td.parse_threshold(bad) is None, bad
    assert td.parse_threshold("60000") == 60000


def t7_run_main():
    keys = ["1", "2", "95000", "3", "60000", "4",
            "2", "abc", "2", "500", "3", "0", "9", "", "5"]
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    proc = subprocess.run(
        [sys.executable, os.path.join(HERE, "main.py")],
        input="\n".join(keys) + "\n", capture_output=True,
        text=True, encoding="utf-8", timeout=20, cwd=HERE, env=env)
    out = proc.stdout
    expected = [
        "===== HIGHLANDS COFFEE - THẺ THÀNH VIÊN =====",
        "1. 45.000đ", "6. 65.000đ",
        "Điểm: 51 - Hạng: Bạc",
        "Đã thêm hóa đơn 95.000đ. Điểm mới: 60.",
        "Có 4 hóa đơn từ 60.000đ trở lên.",
        "Hóa đơn lớn nhất: 210.000đ",
        "Lỗi: Số tiền phải là số nguyên từ 1.000 đến 5.000.000",
        "Lỗi: Ngưỡng phải là số nguyên dương",
        "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.",
        "Cảm ơn quý khách. Hẹn gặp lại!",
    ]
    assert proc.returncode == 0, proc.stderr
    missing = [line for line in expected if line not in out]
    assert not missing, f"thiếu: {missing}"
    assert out.count("Lỗi: Số tiền") == 2


TESTS = [
    ("Hạng thẻ, điểm từng hóa đơn, định dạng tiền", t1_tier_and_points),
    ("total_points (kể cả rỗng, < 10.000đ)", t2_total_points),
    ("count_big (bằng ngưỡng cũng tính)", t3_count_big),
    ("largest (rỗng -> None, không max())", t4_largest),
    ("Ba hàm đệ quy, không vòng lặp", t5_recursive_no_loop),
    ("Không đổi lịch sử, kiểm tra dữ liệu sai", t6_no_mutation_and_validation),
    ("Chạy main.py với dãy phím có dữ liệu sai", t7_run_main),
]

if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass
    for test_name, test_func in TESTS:
        check(test_name, test_func)
    passed = 0
    for i, (name, ok, err) in enumerate(results, start=1):
        passed += ok
        print(f"[{'ĐẠT ' if ok else 'TRƯỢT'}] {i}. {name}" + (f" -> {err}" if err else ""))
    print(f"\nKết quả: {passed}/{len(results)} mục đạt.")
    sys.exit(0 if passed == len(results) else 1)
