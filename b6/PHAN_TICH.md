# PHÂN TÍCH – AGRIBANK PENDING TRANSFERS CLI

## 1. Dữ liệu và thiết kế

Mỗi lệnh có dạng tuple `(mã lệnh, tài khoản nhận, số tiền)`. `OrderLine` là danh sách liên kết đơn gồm `head`, `tail`, `size` và bộ đếm `issued` để mã lệnh không bị dùng lại sau khi xử lý.

| Chức năng | Input | Output / xử lý |
|---|---|---|
| 1. Xem lệnh chờ | Không | Duyệt từ `head`, in từng lệnh và tổng số lệnh, tổng tiền. Danh sách rỗng in tổng 0 lệnh, 0đ. |
| 2. Nhập lệnh | Tài khoản, số tiền | Tài khoản phải đúng 13 chữ số; tiền phải là số nguyên từ 10.000 đến 500.000.000. Hợp lệ thì cấp mã tiếp theo và thêm ở `tail`; sai thì in lỗi, không thay đổi hàng chờ. |
| 3. Xử lý lệnh | Số nguyên dương `k` | Lấy tối đa `k` lệnh từ `head` theo FIFO, in từng lệnh và số còn lại. `k` lớn hơn số lệnh thì lấy hết. |
| 4. Đo | Không | So sánh thời gian lấy hết 10.000, 20.000, 40.000 phần tử từ đầu; đo bộ nhớ mỗi ô list và mỗi node. |
| 5. Thoát | Không | In lời cảm ơn và kết thúc vòng lặp. |

### Luồng chương trình

1. Tạo hàng chờ mẫu bằng `make_line()` (4 lệnh).
2. Lặp: in menu, nhận lựa chọn và thực hiện chức năng tương ứng.
3. Nhập lệnh: kiểm tra tài khoản trước, kiểm tra số tiền sau; chỉ cấp mã và thêm node khi cả hai hợp lệ.
4. Xử lý: kiểm tra `k`; nếu hàng chờ rỗng báo lỗi. Lặp tối đa `min(k, size)` lần gọi `remove_first()`.
5. Lựa chọn không hợp lệ hoặc dữ liệu sai chỉ in thông báo; vòng lặp tiếp tục. Chọn 5 thì thoát.

### Các trường hợp biên

- Xử lý node cuối: `head` trở thành `None`, đồng thời đặt `tail = None` và `size = 0`. Nhập tiếp sẽ tạo node đầu/cuối mới; bộ đếm `issued` không giảm nên mã không trùng.
- `add_last()` và `remove_first()` chỉ cập nhật một số liên kết/con trỏ, không duyệt danh sách và không dùng list Python.
- Tài khoản thiếu/thừa 13 chữ số hoặc có ký tự không phải chữ số: báo `Số tài khoản phải gồm 13 chữ số`.
- Tiền rỗng, thập phân, âm, không phải số nguyên hoặc ngoài khoảng: báo `Số tiền phải là số nguyên từ 10.000 đến 500.000.000`.
- `k` rỗng, không phải số nguyên dương hoặc bằng 0: báo `Số lệnh phải là số nguyên dương`. Hàng chờ rỗng: báo `Không có lệnh chờ xử lý`.
- Menu ngoài 1–5: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` và tiếp tục.

## 2. Độ phức tạp

| Thao tác | Độ phức tạp |
|---|---:|
| `list.pop(0)` | O(n), do phải dịch các phần tử còn lại |
| `OrderLine.remove_first()` | O(1), chỉ chuyển `head` sang node kế tiếp |
| Lấy hết n phần tử bằng `pop(0)` | O(n²) |
| Lấy hết n phần tử bằng `remove_first()` | O(n) |
| `add_last()` | O(1), nhờ có `tail` |

## 3. Đo thời gian thực tế

Đo trên môi trường chạy bài hiện tại bằng `time.perf_counter()`. Dữ liệu list và danh sách liên kết được tạo **trước** khi bắt đầu tính giờ; vùng đo chỉ gồm thao tác lấy hết phần tử. Mỗi trường hợp chạy một lượt.

| n | `pop(0)` (ms) | `remove_first` (ms) |
|---:|---:|---:|
| 10.000 | 4,9 | 1,0 |
| 20.000 | 19,6 | 2,3 |
| 40.000 | 77,4 | 4,1 |

Khi n gấp đôi:

- `pop(0)`: tăng khoảng **4,0 lần** (10k→20k) và **3,9 lần** (20k→40k), phù hợp xu hướng O(n²).
- `remove_first`: tăng khoảng **2,4 lần** và **1,8 lần**, gần xu hướng tuyến tính O(n). Sai khác do thời gian đo ngắn và nhiễu của hệ thống.

## 4. Bộ nhớ thực tế

Đo bằng `sys.getsizeof` theo công thức đề bài:

- Một ô list: **8 byte**.
- Một node: **136 byte** (kích thước đối tượng `Node` cộng `__dict__`, không tính giá trị được lưu).
- Chênh lệch: `136 - 8 = 128` byte/phần tử. Với 40.000 lệnh: `128 × 40.000 = 5.120.000` byte, xấp xỉ **5.000 KiB** (4,88 MiB).

Node tốn bộ nhớ hơn vì ngoài tham chiếu đến giá trị, mỗi node còn là một đối tượng Python có phần quản lý thuộc tính và tham chiếu `next`. Ô list chủ yếu lưu một tham chiếu đến đối tượng.

## 5. Kết luận

Danh sách liên kết đơn dùng nhiều bộ nhớ hơn, nhưng thêm cuối và lấy đầu đều O(1), phù hợp hàng đợi FIFO có lượng lệnh lớn. Với Agribank, nếu ưu tiên tốc độ xử lý liên tục từ đầu và chấp nhận phần bộ nhớ tăng thêm, `OrderLine` là lựa chọn phù hợp hơn `list.pop(0)`. Số đo bộ nhớ và thời gian có thể khác trên máy/Python khác; chức năng 4 đo lại trực tiếp trên máy chạy chương trình.
