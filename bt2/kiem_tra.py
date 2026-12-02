"""Bộ kiểm tra 6 mục cho Techcombank Savings CLI. Chạy: python kiem_tra.py"""

import ast
import inspect
import os
import subprocess
import sys

import tiet_kiem as tk

HERE = os.path.dirname(os.path.abspath(__file__))
results = []


def check(name, func):
    """Chạy một mục kiểm tra, ghi nhận ĐẠT/TRƯỢT."""
    try:
        func()
        results.append((name, True, ""))
    except Exception as exc:  # noqa: BLE001
        results.append((name, False, f"{type(exc).__name__}: {exc}"))


def raises(func, *args, msg=None):
    """True nếu func(*args) ném ValueError (đúng thông báo msg nếu có)."""
    try:
        func(*args)
    except ValueError as exc:
        return msg is None or str(exc) == msg
    return False


def t1_parse_and_format():
    assert tk.parse_money("100000000") == 100000000
    assert tk.parse_money("100.000.000") == 100000000
    for bad in ["", "abc", "0", "-5", "1,5", "1000000000001"]:
        assert raises(tk.parse_money, bad, msg=tk.MSG_BAD_MONEY), bad
    assert tk.parse_rate("6,5") == 650 and tk.parse_rate("6.5") == 650
    assert tk.parse_rate("0") == 0 and tk.parse_rate("20") == 2000
    assert tk.parse_rate("4.75") == 475
    for bad in ["", "x", "-1", "20.01", "6.555", "6.", ".5"]:
        assert raises(tk.parse_rate, bad, msg=tk.MSG_BAD_RATE), bad
    assert tk.parse_months("600") == 600
    for bad in ["0", "601", "abc", "1.5"]:
        assert raises(tk.parse_months, bad, msg=tk.MSG_BAD_MONTHS), bad
    assert tk.parse_years("50") == 50
    for bad in ["0", "51", ""]:
        assert raises(tk.parse_years, bad, msg=tk.MSG_BAD_YEARS), bad
    assert tk.format_money(106697178) == "106.697.178đ"
    assert tk.format_rate(650) == "6.50%" and tk.format_rate(5) == "0.05%"


def t2_balance_after():
    assert tk.balance_after(100000000, 650, 0) == 100000000
    assert tk.balance_after(100000000, 650, 1) == 100541666
    assert tk.balance_after(100000000, 650, 12) == 106697178
    assert tk.balance_after(100000000, 0, 600) == 100000000
    assert tk.balance_after(100, 650, 600) == 100  # 100*650//120000 = 0


def t3_months_to_reach():
    assert tk.months_to_reach(100000000, 650, 100000000) == 0   # bẫy 3
    assert tk.months_to_reach(100000000, 650, 50000000) == 0    # bẫy 3
    assert tk.months_to_reach(100000000, 650, 106697178) == 12
    assert tk.months_to_reach(100000000, 650, 106697179) == 13
    # Bẫy 1: lãi 0% hoặc số dư quá nhỏ
    assert raises(tk.months_to_reach, 100000000, 0, 200000000, msg=tk.MSG_NEVER)
    assert raises(tk.months_to_reach, 100, 650, 200, msg=tk.MSG_NEVER)
    # Bẫy 2: cần hơn 600 tháng, không được RecursionError
    assert raises(tk.months_to_reach, 100000000, 1, 10 ** 12,
                  msg=tk.MSG_TOO_LONG)
    # Đúng 600 tháng vẫn đạt
    exact = tk.balance_after(100000000, 100, 600)
    assert tk.months_to_reach(100000000, 100, exact) == 600


def t4_yearly_table():
    assert tk.yearly_table(100000000, 650, 0) == []
    table = tk.yearly_table(100000000, 650, 3)
    assert table == [tk.balance_after(100000000, 650, 12 * y) for y in (1, 2, 3)]
    assert table[0] == 106697178
    assert len(tk.yearly_table(100000000, 2000, 50)) == 50


def t5_recursive_no_loop():
    for func in (tk.balance_after, tk.months_to_reach, tk.yearly_table):
        tree = ast.parse(inspect.getsource(func))
        nodes = list(ast.walk(tree))
        assert not any(isinstance(n, (ast.For, ast.While, ast.comprehension))
                       for n in nodes), f"{func.__name__} có vòng lặp"
        calls = [n.func.id for n in nodes
                 if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)]
        assert func.__name__ in calls, f"{func.__name__} không gọi đệ quy"
    module_calls = [n.func.id for n in ast.walk(ast.parse(inspect.getsource(tk)))
                    if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)]
    assert "input" not in module_calls and "print" not in module_calls, \
        "tiet_kiem.py gọi input()/print()"


def t6_run_main():
    keys = ["2",                              # chưa nhập dữ liệu
            "1", "abc",                       # tiền sai
            "1", "100000000", "25",           # lãi suất sai
            "1", "100000000", "6,5",
            "2", "12", "2", "0", "2", "x",
            "3", "100000000",                 # bẫy 3
            "3", "106697179",
            "3", "100000000000",              # bẫy 2 (> 600 tháng)
            "4", "3", "4", "51",
            "9", "",
            "1", "100000000", "0",
            "3", "200000000",                 # bẫy 1
            "5"]
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    proc = subprocess.run(
        [sys.executable, os.path.join(HERE, "main.py")],
        input="\n".join(keys) + "\n", capture_output=True,
        text=True, encoding="utf-8", timeout=20, cwd=HERE, env=env)
    out = proc.stdout
    expected = [
        "===== TECHCOMBANK - TIẾT KIỆM TÍCH LŨY =====",
        "Chưa nhập tiền gửi và lãi suất (chức năng 1).",
        "Lỗi: " + tk.MSG_BAD_MONEY,
        "Lỗi: " + tk.MSG_BAD_RATE,
        "Đã lưu: gửi 100.000.000đ, lãi 6.50%/năm.",
        "Sau 12 tháng: 106.697.178đ",
        "Lỗi: " + tk.MSG_BAD_MONTHS,
        "Cần 0 tháng để đạt 100.000.000đ.",
        "Cần 13 tháng để đạt 106.697.179đ.",
        "Cần hơn 600 tháng để đạt mục tiêu",
        "Năm 1: 106.697.178đ",
        "Năm 3: ",
        "Lỗi: " + tk.MSG_BAD_YEARS,
        "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.",
        "Đã lưu: gửi 100.000.000đ, lãi 0.00%/năm.",
        "Số dư không tăng, không bao giờ đạt mục tiêu",
    ]
    assert proc.returncode == 0, proc.stderr
    assert "Traceback" not in out + proc.stderr, proc.stderr
    missing = [line for line in expected if line not in out]
    assert not missing, f"thiếu: {missing}"
    assert out.count("Lỗi: " + tk.MSG_BAD_MONTHS) == 2
    assert out.count("Lựa chọn không hợp lệ") == 2


TESTS = [
    ("Đọc/định dạng tiền, lãi suất, số tháng, số năm", t1_parse_and_format),
    ("balance_after (0 tháng, 12 tháng, lãi 0)", t2_balance_after),
    ("months_to_reach (bẫy 1, 2, 3)", t3_months_to_reach),
    ("yearly_table (rỗng, 3 năm, 50 năm)", t4_yearly_table),
    ("Ba hàm đệ quy, không vòng lặp, không input/print", t5_recursive_no_loop),
    ("Chạy main.py với dãy phím có dữ liệu sai", t6_run_main),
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
