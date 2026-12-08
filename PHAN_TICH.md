# Phân tích và thiết kế: lệnh chờ Agribank

## 1. Input / Output

Một lệnh là tuple `(mã lệnh, tài khoản nhận, số tiền)`, ví dụ `("LC0001", "1500201234567", 2500000)`.
Các hàm nghiệp vụ trong `lenh_cho.py` không gọi `input()`/`print()`: gặp dữ liệu sai thì `raise ValueError(<thông báo>)`.
`main.py` bắt lỗi và in `Lỗi: <thông báo>`, rồi quay lại menu.

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| Menu | Lựa chọn (`str`, bỏ khoảng trắng hai đầu) | Chạy chức năng 1–5 | Khác `1`..`5` (`x`, `0`, rỗng, `6`…): `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |
| 1. Xem lệnh chờ | Không có | Mỗi lệnh một dòng `LC0001 \| 1500201234567 \| 2.500.000đ`, cuối cùng `Tổng: 4 lệnh, 138.250.000đ` | Danh sách rỗng (sau khi xử lý hết): chỉ in `Tổng: 0 lệnh, 0đ` |
| 2. Nhập lệnh | Tài khoản nhận (`str`), Số tiền (`str` → `int`) | `Đã nhập LC0005: 5.000.000đ. Còn 5 lệnh chờ.` | Tài khoản rỗng, không đủ hoặc thừa 13 chữ số, có chữ cái (`15002077`, `150020777888a`, `15002077788891`): `Lỗi: Số tài khoản phải gồm 13 chữ số`. Số tiền nhỏ hơn 10.000, lớn hơn 500.000.000, thập phân `1.5`, âm `-20000`, rỗng: `Lỗi: Số tiền phải là số nguyên từ 10.000 đến 500.000.000`. Khi lỗi thì không cấp mã. **Bẫy 1:** nhập sau khi đã lấy hết thì mã vẫn tăng tiếp (`LC0006`…), không quay lại `LC0001` |
| 3. Xử lý lệnh | Số lệnh k (`str` → `int`) | Mỗi lệnh `Đã xử lý LC0001: 2.500.000đ`, cuối cùng `Còn 3 lệnh chờ.`. Nếu k lớn hơn số lệnh thì xử lý hết, cuối cùng `Còn 0 lệnh chờ.` | k không phải số nguyên dương (`0`, `-1`, `x`, `1.5`, rỗng): `Lỗi: Số lệnh phải là số nguyên dương`. k hợp lệ nhưng không còn lệnh: `Lỗi: Không có lệnh chờ xử lý` (kiểm tra k trước, rồi mới kiểm tra danh sách rỗng) |
| 4. Đo so sánh | Không có | Bảng `n \| pop(0) (ms) \| remove_first (ms)` cho n = 10.000, 20.000, 40.000 và dòng `Bộ nhớ mỗi phần tử: list 8 byte, node 136 byte` | **Bẫy 2:** dữ liệu được dựng ngoài phần tính giờ. **Bẫy 3:** số byte lấy bằng `sys.getsizeof` trên chính máy đang chạy, không chép số của đề |
| 5. Thoát | Không có | `Agribank cảm ơn quý khách!` | Hết dữ liệu nhập (EOF) hoặc Ctrl+C: cũng in lời chào rồi thoát, không in Traceback |

**Hàm `OrderLine.remove_first`** trả về giá trị ở head. Nếu danh sách rỗng thì báo `IndexError("danh sách rỗng, không có phần tử để lấy")`.
**Bẫy 1:** khi lấy node cuối cùng, `head`, `tail` về `None` và `size` về 0, nên lần `add_last` sau đặt node mới làm cả head lẫn tail.

## 2. Luồng chương trình

```
line ← make_line()                 # 4 lệnh mẫu, issued = 4
lặp mãi:
    in menu; đọc choice (EOF/Ctrl+C → in lời chào, thoát)
    nếu choice = "5": in "Agribank cảm ơn quý khách!", thoát
    thử:
        "1": duyệt từ head đến tail, in từng lệnh; in "Tổng: size lệnh, money(pending_total)"
        "2": đọc tài khoản, số tiền → submit(line, ...)
               submit: strip, kiểm tra 13 chữ số ASCII → kiểm tra số tiền là chuỗi chữ số và trong [10.000; 500.000.000]
                       issued += 1; mã = "LC" + issued (4 chữ số); add_last(lệnh)
             in "Đã nhập <mã>: <tiền>. Còn <size> lệnh chờ."
        "3": đọc k → process(line, k)
               process: k không phải số nguyên dương → lỗi; size = 0 → lỗi
                        lặp min(k, size) lần: remove_first()
             in từng "Đã xử lý ..."; in "Còn <size> lệnh chờ."
        "4": bench_drain(SIZES) → in bảng; memory_per_item() → in dòng bộ nhớ
        khác: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
    bắt ValueError/IndexError e: in "Lỗi: " + e     # không bao giờ dừng chương trình
```

`bench_drain`: với mỗi n, (a) dựng `list(range(n))` và một `OrderLine` n phần tử, phần này **không** tính giờ.
(b) Tắt GC, bấm giờ đúng vòng `while data: data.pop(0)`. (c) Bấm giờ đúng vòng `while line.size: line.remove_first()`.
Dữ liệu được dựng lại cho mỗi lần đo vì lần đo trước đã lấy hết.

## 3. Thời gian

| Thao tác | list | Danh sách liên kết | Lý do |
|---|---|---|---|
| Lấy một phần tử ở đầu | `pop(0)`: **O(n)** | `remove_first`: **O(1)** | list là mảng con trỏ liền nhau. Bỏ ô 0 thì phải dời n−1 con trỏ còn lại lên một ô (memmove). Danh sách liên kết chỉ đổi `head = head.next`, không dời gì |
| Lấy hết n phần tử | (n−1) + (n−2) + … + 0 = n(n−1)/2 → **O(n²)** | n × O(1) → **O(n)** | Lý thuyết: n gấp đôi thì list chậm gấp **4**, danh sách liên kết chậm gấp **2** |

Máy đo: Apple M4, macOS (Darwin 25.6), **Python 3.14.5**. Kết quả chức năng 4, chạy 3 lần, các số lệch nhau không quá 0,2 ms ở cột nhỏ và 2 ms ở cột lớn:

| n | pop(0) (ms) | remove_first (ms) |
|---|---|---|
| 10.000 | 3,6 | 0,6 |
| 20.000 | 17,3 | 1,2 |
| 40.000 | 86,2 | 2,3 |

**Khi n gấp đôi:**

- `pop(0)`: 10k → 20k tăng ×4,8; 20k → 40k tăng ×5,0. Gần ×4 của O(n²); hơi hơn ×4 vì mảng lớn hơn thì memmove ít trúng cache hơn.
- `remove_first`: 10k → 20k tăng ×2,0; 20k → 40k tăng ×1,9. Đúng ×2 của O(n).
- Ở n = 40.000, `remove_first` nhanh hơn khoảng **37 lần**, và khoảng cách còn tăng khi n tăng. Ước lượng ngoại suy (chưa đo) cho 100.000 lệnh: `pop(0)` ≈ 86 × 2,5² ≈ 540 ms, `remove_first` ≈ 6 ms.

## 4. Bộ nhớ

Theo công thức trong docstring, đo bằng `sys.getsizeof` trên máy này (Python 3.14.5):

| | Công thức | Kết quả |
|---|---|---|
| Mỗi ô list | `(getsizeof([0]*1000) − getsizeof([])) / 1000` = (8056 − 56) / 1000 | **8 byte** |
| Mỗi node | `getsizeof(Node(0)) + getsizeof(Node(0).__dict__)` = 48 + 88 | **136 byte** |

(Đề đo trên Python 3.10 được 152 byte. Python 3.11+ cất thuộc tính ngay trong đối tượng nên nhỏ hơn.
Lưu ý: trên 3.14, nếu gọi hàm ngay sau khi khởi động, chưa tạo node nào, `__dict__` báo 296 byte vì chưa dựng bảng khóa dùng chung.
Trong chương trình, chức năng 4 đo sau khi đã dựng hàng chục nghìn node, nên số ổn định là 136 byte, 3 lần chạy đều ra 136.)

**Vì sao node tốn hơn:**

- Một ô list chỉ là **một con trỏ** 8 byte trỏ tới giá trị, nằm liền nhau trong một mảng duy nhất.
- Một node là **một đối tượng Python riêng**, gồm:
  - phần đầu đối tượng: bộ đếm tham chiếu, con trỏ kiểu, chỗ cho GC;
  - hai thuộc tính `value` và `next`, tức thêm một con trỏ `next` mà list không cần;
  - một `__dict__` để giữ tên thuộc tính.
- Mỗi node được cấp phát riêng, nên còn tốn thêm phần quản lý của bộ cấp phát.
- Cả hai cách đều trỏ tới **cùng một tuple lệnh**, nên phần giá trị không tính.

**Với 40.000 lệnh:**

- list: 40.000 × 8 = 320.000 B ≈ **312,5 KiB**
- danh sách liên kết: 40.000 × 136 = 5.440.000 B ≈ **5.312,5 KiB** (≈ 5,2 MiB)
- chênh lệch: 40.000 × 128 = 5.120.000 B ≈ **5.000 KiB (≈ 4,9 MiB)**. Theo số 152 byte của máy đề (3.10): 40.000 × 144 ≈ 5.625 KiB.

## 5. Kết luận

- Chuyên viên vận hành nói đúng: mỗi node tốn khoảng **17 lần** bộ nhớ so với một ô list (136 so với 8 byte). Với 40.000 lệnh, phần dôi ra chỉ khoảng **5 MB**, rất nhỏ so với RAM của một máy chủ ngân hàng.
- Đổi lại, xử lý cuối ngày theo kiểu nhập trước xử lý trước nhanh hơn rõ rệt:
  - lấy hết 40.000 lệnh mất **2,3 ms** thay vì **86 ms**;
  - quan trọng hơn, thời gian chỉ tăng **tuyến tính** khi số lệnh tăng, còn `pop(0)` tăng **bình phương**. Ngày cao điểm lệnh tăng gấp đôi thì list chậm gấp 4–5 lần, càng về sau càng chậm, đúng với triệu chứng "xử lý chậm dần".
- **Khuyến nghị cho Agribank:** giữ cách cài bằng danh sách liên kết có `head`, `tail`, `size`:
  - nhập ở tail và lấy ở head đều O(1), không bao giờ phải duyệt;
  - mã lệnh lấy từ bộ đếm `issued` chỉ tăng, nên không trùng hay dùng lại sau khi xử lý.
- Nếu sau này cần tiết kiệm bộ nhớ, có thể:
  - thêm `__slots__ = ("value", "next")` cho `Node` để bỏ `__dict__`;
  - hoặc dùng `collections.deque`: cũng lấy và nhập hai đầu O(1), nhưng gom phần tử theo khối nên tốn ít bộ nhớ hơn.

  Tuyệt đối không quay lại `list.pop(0)` cho hàng đợi lớn.
