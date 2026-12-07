# Phân tích và thiết kế: sơ đồ ghế CGV

## 1. Input / Output

| Chức năng | Input | Output khi hợp lệ | Bẫy / lỗi |
|---|---|---|---|
| `make_hall` | `rows`, `cols` là số nguyên | Phòng toàn `"."`, các hàng là list riêng | Nếu `rows` không thuộc 1–26, `cols` không thuộc 1–30 hoặc không phải số nguyên: `ValueError("Kích thước phòng không hợp lệ")` |
| Xem sơ đồ | Không có | In sơ đồ từ `render`, sau đó `Còn trống <a>/<n> ghế` | Không có |
| `parse_seat` | Tên ghế, ví dụ `C5` (không phân biệt hoa thường; bỏ khoảng trắng đầu/cuối) | Chỉ số 0-based `(2, 4)` với `C5` | Sai định dạng: `ValueError("Ghế không hợp lệ")`; hàng hoặc số ghế ngoài phòng: `ValueError("Ghế ngoài phòng chiếu")` |
| Đặt ghế / `book` | Tên ghế | Đánh dấu `"X"` và trả về tên ghế chuẩn; CLI in `Đã đặt ghế C5.` | Ghế đã đặt: `ValueError("Ghế C5 đã có người đặt")`; lỗi tên ghế dùng thông báo của `parse_seat` |
| Hủy ghế / `cancel` | Tên ghế | Đánh dấu `"."` và trả về tên ghế chuẩn; CLI in `Đã hủy ghế C5.` | Ghế trống: `ValueError("Ghế C5 chưa được đặt")`; lỗi tên ghế dùng thông báo của `parse_seat` |
| `free_count` | Phòng ghế | Trả về `(số ghế trống, tổng số ghế)` | Không có |
| Tìm khối / `find_block` | Số nguyên `k` | Trả về `(ghế đầu, ghế cuối)` theo thứ tự hàng A→... rồi trái→phải | Không đủ ghế liền nhau: trả `None`; CLI in `Không còn đủ ghế liền nhau.` |
| Menu | Lựa chọn `1`–`5` | Thực hiện chức năng tương ứng; `5` in lời chào và thoát | Lựa chọn khác hoặc không phải số: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |
| Nhập số người | Số nguyên `k` trong 1–10 | Gọi tìm khối ghế | Không phải số nguyên hoặc ngoài 1–10: `Lỗi: Số người phải là số nguyên từ 1 đến 10` |

## 2. Luồng chương trình

1. Tạo sơ đồ mẫu 5 hàng × 10 ghế riêng biệt; đặt lần lượt A3, A4, C5, C6, C7, E1.
2. In menu, đọc lựa chọn:
   - `1`: in sơ đồ và tổng số ghế trống.
   - `2` / `3`: đọc tên ghế, gọi `book` / `cancel`; bắt `ValueError` ở giao diện và in `Lỗi: <thông báo>`.
   - `4`: đọc `k`, xác nhận là số nguyên 1–10; tìm khối ghế đầu tiên hoặc in thông báo không đủ ghế.
   - `5`: in lời chào và kết thúc.
   - Lựa chọn khác: in thông báo không hợp lệ rồi quay lại menu.
3. Sau mọi thao tác không phải thoát, quay lại bước in menu; dữ liệu sai không kết thúc chương trình.

## 3. Sơ đồ tham chiếu; kiểm chứng bằng is

### Cách tạo sai: `[["."] * 3] * 2`

```text
hall ──┬──> hàng 0 ──┐
       │             ├──> [".", ".", "."]
       └──> hàng 1 ──┘
```

Hai phần tử ngoài trỏ đến cùng một list hàng, vì vậy `hall[0] is hall[1]` là `True`. Sửa một ô qua hàng 0 cũng thấy thay đổi qua hàng 1.

### Cách dùng: tạo list riêng cho từng hàng

```text
hall ──┬──> hàng 0 ──> [".", ".", "."]
       └──> hàng 1 ──> [".", ".", "."]
```

Tạo bằng `[["."] * cols for _ in range(rows)]`. Khi `rows >= 2`, `hall[0] is hall[1]` là `False`, nên sửa hàng này không ảnh hưởng hàng kia.

Ví dụ kiểm chứng trong Python:

```python
bad = [["."] * 3] * 2
good = [["."] * 3 for _ in range(2)]
print(bad[0] is bad[1])    # True
print(good[0] is good[1])  # False
```

## 4. Công thức chỉ số và Big-O

Với tên ghế `C5`, chỉ số hàng là `ord("C") - ord("A") = 2`; chỉ số ghế là `int("5") - 1 = 4`. Do đó truy cập là `hall[2][4]`.

| Thao tác | Big-O theo R hàng, C ghế/hàng | Lý do |
|---|---|---|
| Tạo phòng | `O(RC)` | Tạo tất cả ô ghế |
| Đặt / hủy ghế | `O(L)` để kiểm tra tên ghế, sau đó `O(1)` để đọc/ghi | `L` là độ dài chuỗi tên ghế; truy cập `hall[hàng][ghế]` là trực tiếp. Với tên ghế chuẩn trong phòng tối đa 30 cột, `L` bị chặn hằng số nên tổng thời gian là `O(1)` theo R, C |
| Đếm ghế trống | `O(RC)` | Duyệt toàn bộ các ô để đếm |
| Tìm khối k ghế | `O(RC)` | Mỗi hàng duyệt đúng một lượt, tổng cộng tối đa R×C ô |
