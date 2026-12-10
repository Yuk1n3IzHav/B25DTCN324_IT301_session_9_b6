"""Chương trình menu dòng lệnh lệnh chuyển tiền chờ Agribank. Chạy: python main.py"""
from lenh_cho import make_line, money, submit, pending_total, process, bench_drain, memory_per_item

SIZES = (10000, 20000, 40000)


def show_menu():
    """In menu chính."""
    print()
    print("===== AGRIBANK - LỆNH CHUYỂN TIỀN CHỜ XỬ LÝ =====")
    print("1. Xem lệnh chờ")
    print("2. Nhập lệnh")
    print("3. Xử lý lệnh")
    print("4. Đo so sánh với list")
    print("5. Thoát")


def main():
    """Vòng lặp menu; lỗi thao tác được thông báo và chương trình tiếp tục."""
    line = make_line()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        try:
            if choice == "1":
                current = line.head
                while current is not None:
                    code, account, amount = current.value
                    print(f"{code} | {account} | {money(amount)}")
                    current = current.next
                print(f"Tổng: {line.size} lệnh, {money(pending_total(line))}")
            elif choice == "2":
                account = input("Tài khoản nhận: ")
                amount = input("Số tiền: ")
                code, _, value = submit(line, account, amount)
                print(f"Đã nhập {code}: {money(value)}. Còn {line.size} lệnh chờ.")
            elif choice == "3":
                k_text = input("Số lệnh cần xử lý: ")
                completed = process(line, k_text)
                for code, _, amount in completed:
                    print(f"Đã xử lý {code}: {money(amount)}")
                print(f"Còn {line.size} lệnh chờ.")
            elif choice == "4":
                print("n | pop(0) (ms) | remove_first (ms)")
                for n, list_ms, linked_ms in bench_drain(SIZES):
                    print(f"{n} | {list_ms:.1f} | {linked_ms:.1f}")
                slot, node = memory_per_item()
                print(f"Bộ nhớ mỗi phần tử: list {slot:g} byte, node {node:g} byte")
            elif choice == "5":
                print("Agribank cảm ơn quý khách!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")
        except ValueError as error:
            print(f"Lỗi: {error}")
        except (EOFError, KeyboardInterrupt):
            print("Agribank cảm ơn quý khách!")
            break


if __name__ == "__main__":
    main()
