"""Nghiệp vụ lệnh chuyển tiền chờ xử lý tại Agribank.

Lệnh là tuple (mã lệnh, số tài khoản nhận, số tiền). Lệnh được xử lý theo thứ tự nhập: lấy ở head, nhập ở tail.
Danh sách lệnh là danh sách liên kết đơn có head, tail, size. Không dùng list Python để lưu danh sách lệnh.
"""
import gc
import sys
import timeit

# Giới hạn nghiệp vụ
ACCOUNT_LENGTH = 13
MIN_AMOUNT = 10_000
MAX_AMOUNT = 500_000_000

# Thông báo lỗi (đúng từng chữ như đề)
MSG_ACCOUNT = "Số tài khoản phải gồm 13 chữ số"
MSG_AMOUNT = "Số tiền phải là số nguyên từ 10.000 đến 500.000.000"
MSG_COUNT = "Số lệnh phải là số nguyên dương"
MSG_EMPTY = "Không có lệnh chờ xử lý"


class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class OrderLine:
    """Danh sách liên kết đơn có head, tail, size; issued là số lệnh đã cấp mã."""

    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0
        self.issued = 0

    def add_last(self, value):
        """Thêm value sau tail, tăng size."""
        new_node = Node(value)
        if self.tail is None:
            # Danh sách rỗng: node mới vừa là head vừa là tail
            self.head = new_node
        else:
            # Nối node mới vào sau tail hiện tại
            self.tail.next = new_node
        self.tail = new_node
        self.size += 1

    def remove_first(self):
        """Lấy và trả về giá trị ở head, giảm size; rỗng báo IndexError("danh sách rỗng, không có phần tử để lấy")."""
        if self.head is None:
            raise IndexError("danh sách rỗng, không có phần tử để lấy")
        old_head = self.head
        self.head = old_head.next
        old_head.next = None  # cắt liên kết để node cũ được thu hồi
        self.size -= 1
        if self.head is None:
            # Vừa lấy node cuối cùng: tail cũng phải về None (bẫy 1)
            self.tail = None
        return old_head.value


def money(value):
    """Có sẵn. 2500000 -> "2.500.000đ"."""
    return f"{value:,}".replace(",", ".") + "đ"


def _is_plain_digits(text):
    """True nếu text chỉ gồm chữ số 0-9 (không dấu, không chấm, không rỗng)."""
    return text != "" and text.isascii() and text.isdigit()


def submit(line, account_text, amount_text):
    """Nhập lệnh: tài khoản đủ 13 chữ số, số tiền là số nguyên 10.000 đến 500.000.000. Mã lệnh "LC" + số lệnh đã cấp (4 chữ số).
    Lỗi: "Số tài khoản phải gồm 13 chữ số", "Số tiền phải là số nguyên từ 10.000 đến 500.000.000". Trả về lệnh vừa nhập."""
    account = account_text.strip()
    if not (_is_plain_digits(account) and len(account) == ACCOUNT_LENGTH):
        raise ValueError(MSG_ACCOUNT)

    amount_clean = amount_text.strip()
    # "1.5", "-20000", "" đều không phải chuỗi chữ số thuần
    if not _is_plain_digits(amount_clean):
        raise ValueError(MSG_AMOUNT)
    amount = int(amount_clean)
    if not MIN_AMOUNT <= amount <= MAX_AMOUNT:
        raise ValueError(MSG_AMOUNT)

    # Chỉ cấp mã khi dữ liệu hợp lệ; issued chỉ tăng, nên mã không bao giờ dùng lại
    line.issued += 1
    order = (f"LC{line.issued:04d}", account, amount)
    line.add_last(order)
    return order


def make_line():
    """Có sẵn. Danh sách mẫu 4 lệnh."""
    line = OrderLine()
    for account, amount in [("1500201234567", "2500000"), ("3100205551234", "15000000"),
                            ("1500209876543", "750000"), ("5400201112223", "120000000")]:
        submit(line, account, amount)
    return line


def pending_total(line):
    """Tổng số tiền các lệnh đang chờ, duyệt từ head."""
    total = 0
    current = line.head
    while current is not None:
        total += current.value[2]
        current = current.next
    return total


def process(line, k_text):
    """Xử lý tối đa k lệnh (k nguyên dương) theo thứ tự, trả về list lệnh đã xử lý.
    Lỗi: "Số lệnh phải là số nguyên dương"; không còn lệnh: "Không có lệnh chờ xử lý"."""
    k_clean = k_text.strip()
    if not _is_plain_digits(k_clean) or int(k_clean) <= 0:
        raise ValueError(MSG_COUNT)
    if line.size == 0:
        raise ValueError(MSG_EMPTY)

    k = min(int(k_clean), line.size)  # k lớn hơn số lệnh thì xử lý hết
    processed = []
    for _ in range(k):
        processed.append(line.remove_first())
    return processed


def _drain_list(data):
    """Lấy hết phần tử từ đầu list bằng pop(0)."""
    pop = data.pop
    while data:
        pop(0)


def _drain_line(line):
    """Lấy hết phần tử từ đầu danh sách liên kết bằng remove_first."""
    remove_first = line.remove_first
    while line.size:
        remove_first()


def _time_ms(task):
    """Đo thời gian (ms) chạy task một lần, tắt GC trong lúc đo như timeit."""
    gc_was_on = gc.isenabled()
    gc.disable()
    try:
        start = timeit.default_timer()
        task()
        return (timeit.default_timer() - start) * 1000
    finally:
        if gc_was_on:
            gc.enable()


def bench_drain(sizes, number=1):
    """Với từng n: dựng sẵn list và OrderLine n phần tử (không tính giờ), đo (ms) lấy hết từ đầu bằng pop(0) và bằng remove_first.
    Trả về list bộ (n, ms list, ms danh sách liên kết)."""
    rows = []
    for n in sizes:
        list_ms = 0.0
        line_ms = 0.0
        for _ in range(number):
            # Dựng dữ liệu NGOÀI phần tính giờ (bẫy 2); phải dựng lại mỗi lần vì lần đo trước đã lấy hết
            data = list(range(n))
            line = OrderLine()
            for i in range(n):
                line.add_last(i)
            list_ms += _time_ms(lambda: _drain_list(data))
            line_ms += _time_ms(lambda: _drain_line(line))
        rows.append((n, list_ms / number, line_ms / number))
    return rows


def memory_per_item():
    """Byte cho mỗi phần tử: list = (getsizeof([0] * 1000) - getsizeof([])) / 1000; node = getsizeof(Node(0)) + getsizeof(Node(0).__dict__).
    Không tính bộ nhớ của chính giá trị. Trả về (byte mỗi ô list, byte mỗi node)."""
    slot_bytes = (sys.getsizeof([0] * 1000) - sys.getsizeof([])) / 1000
    sample = Node(0)
    node_bytes = sys.getsizeof(sample) + sys.getsizeof(sample.__dict__)
    return slot_bytes, node_bytes
