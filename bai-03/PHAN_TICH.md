# Phân tích và thiết kế: Pharmacity Order Cleanup CLI

## 1. Input / Output

| Chức năng | Input | Output khi thành công | Trường hợp biên / dữ liệu sai |
|---|---|---|---|
| 1. Xem danh sách | Không có; dùng danh sách hiện tại | Mỗi đơn: `<i>. <mã> \| <trạng thái> \| <tiền>`; cuối danh sách là `Tổng: <n> đơn` | Danh sách rỗng in `Chưa có đơn nào.` |
| 2. Nhận đơn | Mã dạng `PC` + 4 chữ số; số tiền là chuỗi số nguyên dương | Thêm `[MÃ_IN_HOA, "MOI", số_tiền]` vào cuối và in `Đã nhận đơn <MÃ>.` | Mã sai: `Lỗi: Mã đơn phải có dạng PC và 4 chữ số`; số tiền sai / không dương: `Lỗi: Số tiền phải là số nguyên dương`. Mã không phân biệt hoa thường, khoảng trắng đầu/cuối được bỏ. |
| 3. Hủy đơn | Mã đơn | Mọi đơn trùng mã đang `MOI` được đổi thành `HUY`; in `Đã hủy <k> đơn.` | Không có đơn phù hợp đang chờ: `Lỗi: Không có đơn <MÃ> đang chờ`. Đơn đã hủy không bị tính hoặc đổi lần nữa. |
| 4.1 Bỏ đơn hủy | Chọn `1` trong menu dọn | `Đã bỏ <k> đơn hủy. Còn <n> đơn.` | Danh sách rỗng / không có đơn hủy: `k = 0`, không lỗi; thứ tự các đơn `MOI` giữ nguyên. |
| 4.2 Gộp đơn trùng | Chọn `2` trong menu dọn | Giữ đơn đầu của mỗi nhóm mã liên tiếp; in `Đã gộp <k> đơn trùng. Còn <n> đơn.` | Danh sách rỗng hoặc một đơn không lỗi; `A, B, A` giữ nguyên vì hai mã `A` không liền nhau. |
| 4.3 Đảo thứ tự | Chọn `3` trong menu dọn | Đảo danh sách tại chỗ; in `Đã đảo thứ tự danh sách.` | Danh sách rỗng / một đơn giữ nguyên, không lỗi. |
| 5. Thoát | Chọn `5` | In `Đã chốt danh sách đơn. Tạm biệt!` rồi dừng | — |
| Menu chính | Chuỗi lựa chọn | Chọn chức năng từ 1 đến 5 | Chuỗi không phải số: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`; số ngoài khoảng: `Lựa chọn không hợp lệ.`; tiếp tục hiện menu. |
| Menu dọn | Chọn `1`, `2`, hoặc `3` | Thực hiện thao tác tương ứng | Giá trị khác: `Lựa chọn không hợp lệ.`; quay lại menu chính. |

Các hàm nghiệp vụ chỉ thao tác dữ liệu và trả kết quả hoặc ném `ValueError`; việc nhập/xuất được thực hiện ở `main.py`.

## 2. Luồng chương trình

```text
Khởi tạo orders bằng make_orders()
Lặp:
    In menu chính, đọc lựa chọn
    Nếu không phải số: báo lựa chọn sai, lặp lại
    Nếu 1: in danh sách và tổng số
    Nếu 2: đọc mã + tiền, gọi add_order; báo thành công hoặc Lỗi: <thông báo>
    Nếu 3: đọc mã, gọi cancel_order; báo số đơn hủy hoặc Lỗi: <thông báo>
    Nếu 4:
        In menu dọn, đọc lựa chọn
        1: gọi drop_cancelled
        2: gọi merge_duplicates
        3: gọi reverse_in_place
        khác: báo lựa chọn không hợp lệ
    Nếu số ngoài 1-5: báo lựa chọn không hợp lệ, lặp lại
    Nếu 5: in lời chào tạm biệt và kết thúc
```

`compact` và `drop_cancelled` đọc từng đơn theo chỉ số tăng dần. Với `compact`, mỗi đơn `MOI` gặp ở chỉ số đọc `r` được đưa tới chỉ số ghi `w` (vị trí đang là `HUY`); hai vị trí đổi chỗ. Vì các đơn `MOI` được xử lý từ trái sang phải và vị trí ghi cũng tăng dần, thứ tự tương đối của các đơn `MOI` không đổi. Phần đuôi chỉ còn các đơn `HUY`. `drop_cancelled` chỉ ghi đè các đơn còn lại rồi cắt phần đuôi một lần.

`merge_duplicates` dùng chỉ số ghi để giữ đơn đầu tiên của từng nhóm mã liền nhau, sau đó cắt đuôi một lần. `reverse_in_place` đổi cặp đầu-cuối bằng hai chỉ số đi vào giữa.

## 3. Chạy tay `compact` trên 9 đơn mẫu

Ký hiệu `M` là `MOI`, `H` là `HUY`; mã trong ngoặc vuông giữ nguyên cả mã và trạng thái. Chỉ số bắt đầu từ 0. `w` là chỉ số ghi kế tiếp. Mỗi lần đổi chỗ có hai phép gán vào list; bỏ qua bước không đổi chỗ thì số lần gán bằng 0.

Danh sách ban đầu:

`[1001M, 1002H, 1003M, 1003M, 1004H, 1005M, 1005M, 1005M, 1006M]`

| Chỉ số đọc `r` | Chỉ số ghi `w` / thao tác | Danh sách sau bước | Số gán ở bước | Lũy kế |
|---:|---|---|---:|---:|
| 0 | 0; `MOI`, đã đúng vị trí | `[1001M, 1002H, 1003M, 1003M, 1004H, 1005M, 1005M, 1005M, 1006M]` | 0 | 0 |
| 1 | 1; `HUY`, bỏ qua | `[1001M, 1002H, 1003M, 1003M, 1004H, 1005M, 1005M, 1005M, 1006M]` | 0 | 0 |
| 2 | 1; đổi `1003M` với `1002H` | `[1001M, 1003M, 1002H, 1003M, 1004H, 1005M, 1005M, 1005M, 1006M]` | 2 | 2 |
| 3 | 2; đổi `1003M` với `1002H` | `[1001M, 1003M, 1003M, 1002H, 1004H, 1005M, 1005M, 1005M, 1006M]` | 2 | 4 |
| 4 | 3; `HUY`, bỏ qua | `[1001M, 1003M, 1003M, 1002H, 1004H, 1005M, 1005M, 1005M, 1006M]` | 0 | 4 |
| 5 | 3; đổi `1005M` với `1002H` | `[1001M, 1003M, 1003M, 1005M, 1004H, 1002H, 1005M, 1005M, 1006M]` | 2 | 6 |
| 6 | 4; đổi `1005M` với `1004H` | `[1001M, 1003M, 1003M, 1005M, 1005M, 1002H, 1004H, 1005M, 1006M]` | 2 | 8 |
| 7 | 5; đổi `1005M` với `1002H` | `[1001M, 1003M, 1003M, 1005M, 1005M, 1005M, 1004H, 1002H, 1006M]` | 2 | 10 |
| 8 | 6; đổi `1006M` với `1002H` | `[1001M, 1003M, 1003M, 1005M, 1005M, 1005M, 1006M, 1002H, 1004H]` | 2 | 12 |

Kết quả: 7 đơn `MOI` đầu danh sách, 2 đơn `HUY` ở cuối (thứ tự của hai đơn hủy không cần giữ); tổng cộng **12 lần gán phần tử vào list**. Các đơn `MOI` vẫn theo thứ tự ban đầu.

## 4. Bỏ đơn hủy: `remove` so với dồn tại chỗ

| Cách | Số phần tử bị dịch khi có 200.000 đơn, xen kẽ 100.000 đơn hủy | Độ phức tạp |
|---|---:|---|
| Xóa từng đơn bằng `remove` / `del` trong vòng lặp | Xấp xỉ `100.000 × 100.000 = 10.000.000.000` lần dịch trong trường hợp xen kẽ | `O(n²)` trong trường hợp xấu; mỗi lần xóa phải dịch phần tử phía sau |
| Dồn tại chỗ | Duyệt tối đa 200.000 phần tử; ghi đè các đơn còn lại, rồi cắt đuôi một lần | `O(n)` thời gian, `O(1)` bộ nhớ phụ |

Sau khi dồn, `del orders[w:]` chỉ xóa một đoạn ở cuối. Không còn phần tử nào phía sau đoạn bị xóa cần dịch sang trái, nên chi phí là giải phóng các tham chiếu trong đoạn đuôi (tối đa tuyến tính tổng thể) và không gây chuỗi dịch lặp lại. Vì vậy thao tác cắt đuôi **một lần** phù hợp với mục tiêu `O(n)`, khác hẳn xóa từng phần tử ở giữa trong vòng lặp.
