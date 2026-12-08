"""Chương trình menu dòng lệnh lệnh chuyển tiền chờ Agribank. Chạy: python main.py"""
from lenh_cho import make_line, money, submit, pending_total, process, bench_drain, memory_per_item

SIZES = (10000, 20000, 40000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== AGRIBANK - LỆNH CHUYỂN TIỀN CHỜ XỬ LÝ =====")
    print("1. Xem lệnh chờ")
    print("2. Nhập lệnh")
    print("3. Xử lý lệnh")
    print("4. Đo so sánh với list")
    print("5. Thoát")


def format_order(order):
    """("LC0001", "1500201234567", 2500000) -> "LC0001 | 1500201234567 | 2.500.000đ"."""
    code, account, amount = order
    return f"{code} | {account} | {money(amount)}"


def format_bytes(value):
    """8.0 -> "8", 8.5 -> "8.5"."""
    return f"{value:g}"


def view_orders(line):
    """Chức năng 1: in từng lệnh từ head đến tail rồi dòng tổng."""
    current = line.head
    while current is not None:
        print(format_order(current.value))
        current = current.next
    print(f"Tổng: {line.size} lệnh, {money(pending_total(line))}")


def add_order(line):
    """Chức năng 2: đọc tài khoản và số tiền, nhập lệnh mới."""
    account_text = input("Tài khoản nhận: ")
    amount_text = input("Số tiền: ")
    code, _, amount = submit(line, account_text, amount_text)
    print(f"Đã nhập {code}: {money(amount)}. Còn {line.size} lệnh chờ.")


def process_orders(line):
    """Chức năng 3: đọc k, xử lý k lệnh theo thứ tự nhập."""
    k_text = input("Số lệnh cần xử lý: ")
    for code, _, amount in process(line, k_text):
        print(f"Đã xử lý {code}: {money(amount)}")
    print(f"Còn {line.size} lệnh chờ.")


def run_benchmark():
    """Chức năng 4: đo thời gian lấy hết n phần tử và bộ nhớ mỗi phần tử."""
    print("Đang đo, vui lòng chờ...")
    print("n | pop(0) (ms) | remove_first (ms)")
    for n, list_ms, line_ms in bench_drain(SIZES):
        print(f"{n} | {list_ms:.1f} | {line_ms:.1f}")
    slot_bytes, node_bytes = memory_per_item()
    print(f"Bộ nhớ mỗi phần tử: list {format_bytes(slot_bytes)} byte, node {format_bytes(node_bytes)} byte")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    line = make_line()
    actions = {"1": view_orders, "2": add_order, "3": process_orders}
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
        except (EOFError, KeyboardInterrupt):
            # Hết dữ liệu nhập hoặc bấm Ctrl+C: thoát êm, không in Traceback
            print()
            print("Agribank cảm ơn quý khách!")
            return

        if choice == "5":
            print("Agribank cảm ơn quý khách!")
            return

        try:
            if choice in actions:
                actions[choice](line)
            elif choice == "4":
                run_benchmark()
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except (ValueError, IndexError) as error:
            # Lỗi dữ liệu nghiệp vụ: báo và quay lại menu
            print(f"Lỗi: {error}")
        except (EOFError, KeyboardInterrupt):
            print()
            print("Agribank cảm ơn quý khách!")
            return


if __name__ == "__main__":
    main()
