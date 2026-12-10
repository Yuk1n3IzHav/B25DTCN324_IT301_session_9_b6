"""Nghiệp vụ lệnh chuyển tiền chờ xử lý tại Agribank.

Lệnh là tuple (mã lệnh, số tài khoản nhận, số tiền). Lệnh được xử lý theo thứ tự nhập: lấy ở head, nhập ở tail.
Danh sách lệnh là danh sách liên kết đơn có head, tail, size. Không dùng list Python để lưu danh sách lệnh.
"""
import sys
import time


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
        node = Node(value)
        if self.tail is None:
            self.head = node
            self.tail = node
        else:
            self.tail.next = node
            self.tail = node
        self.size += 1

    def remove_first(self):
        """Lấy và trả về giá trị ở head, giảm size; rỗng báo IndexError."""
        if self.head is None:
            raise IndexError("danh sách rỗng, không có phần tử để lấy")
        value = self.head.value
        self.head = self.head.next
        self.size -= 1
        if self.head is None:
            self.tail = None
        return value


def money(value):
    """Có sẵn. 2500000 -> "2.500.000đ"."""
    return f"{value:,}".replace(",", ".") + "đ"


def submit(line, account_text, amount_text):
    """Kiểm tra và thêm lệnh mới, trả về tuple lệnh vừa nhập."""
    account = str(account_text).strip()
    if len(account) != 13 or not account.isascii() or not account.isdigit():
        raise ValueError("Số tài khoản phải gồm 13 chữ số")
    try:
        amount_string = str(amount_text).strip()
        if not amount_string or not amount_string.isascii() or not amount_string.isdigit():
            raise ValueError
        amount = int(amount_string)
    except (TypeError, ValueError):
        raise ValueError("Số tiền phải là số nguyên từ 10.000 đến 500.000.000")
    if not 10000 <= amount <= 500000000:
        raise ValueError("Số tiền phải là số nguyên từ 10.000 đến 500.000.000")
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
    """Xử lý tối đa k lệnh theo thứ tự, trả về list lệnh đã xử lý."""
    try:
        text = str(k_text).strip()
        if not text or not text.isascii() or not text.isdigit():
            raise ValueError
        count = int(text)
        if count <= 0:
            raise ValueError
    except (TypeError, ValueError):
        raise ValueError("Số lệnh phải là số nguyên dương")
    if line.size == 0:
        raise ValueError("Không có lệnh chờ xử lý")
    processed = []
    for _ in range(min(count, line.size)):
        processed.append(line.remove_first())
    return processed


def bench_drain(sizes, number=1):
    """Đo riêng thời gian lấy hết từ đầu; khởi tạo dữ liệu nằm ngoài vùng tính giờ."""
    rows = []
    for n in sizes:
        list_elapsed = 0.0
        linked_elapsed = 0.0
        for _ in range(number):
            values = list(range(n))
            start = time.perf_counter()
            while values:
                values.pop(0)
            list_elapsed += time.perf_counter() - start

            line = OrderLine()
            for value in range(n):
                line.add_last(value)
            start = time.perf_counter()
            while line.size:
                line.remove_first()
            linked_elapsed += time.perf_counter() - start
        rows.append((n, list_elapsed * 1000 / number, linked_elapsed * 1000 / number))
    return rows


def memory_per_item():
    """Trả về byte mỗi ô list và mỗi node theo sys.getsizeof, không tính giá trị."""
    slot = (sys.getsizeof([0] * 1000) - sys.getsizeof([])) / 1000
    sample = Node(0)
    node = sys.getsizeof(sample) + sys.getsizeof(sample.__dict__)
    return slot, node
