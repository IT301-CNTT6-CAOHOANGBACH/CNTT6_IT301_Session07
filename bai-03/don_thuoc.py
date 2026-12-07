"""Nghiệp vụ danh sách đơn đặt thuốc online trong ngày của Pharmacity.

Mỗi đơn là một list [mã đơn, trạng thái "MOI" hoặc "HUY", số tiền]. Các thao tác dọn danh sách làm TẠI CHỖ
(sửa chính list, không tạo list mới), trong MỘT lượt duyệt, không gọi pop/remove/insert trong vòng lặp.
"""

SAMPLE = [
    ["PC1001", "MOI", 120000], ["PC1002", "HUY", 45000], ["PC1003", "MOI", 89000], ["PC1003", "MOI", 89000],
    ["PC1004", "HUY", 230000], ["PC1005", "MOI", 56000], ["PC1005", "MOI", 56000], ["PC1005", "MOI", 56000], ["PC1006", "MOI", 310000],
]


def make_orders():
    """Có sẵn. Trả về bản sao danh sách mẫu (có đơn hủy và đơn bị gửi trùng liền nhau)."""
    return [o[:] for o in SAMPLE]


def money(amount):
    """Có sẵn. 120000 -> "120.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def add_order(orders, code, amount_text):
    """Thêm đơn mới trạng thái "MOI" vào cuối. Lỗi: "Mã đơn phải có dạng PC và 4 chữ số", "Số tiền phải là số nguyên dương"."""
    order_code = str(code).strip().upper()
    if (
        len(order_code) != 6
        or order_code[:2] != "PC"
        or not all("0" <= digit <= "9" for digit in order_code[2:])
    ):
        raise ValueError("Mã đơn phải có dạng PC và 4 chữ số")

    amount_string = str(amount_text).strip()
    if not amount_string or not all("0" <= digit <= "9" for digit in amount_string):
        raise ValueError("Số tiền phải là số nguyên dương")

    amount = int(amount_string)
    if amount <= 0:
        raise ValueError("Số tiền phải là số nguyên dương")

    order = [order_code, "MOI", amount]
    orders.append(order)
    return order


def cancel_order(orders, code):
    """Chuyển mọi đơn có mã code đang "MOI" sang "HUY", trả về số đơn đã hủy; không có đơn nào để hủy báo
    ValueError("Không có đơn <MÃ> đang chờ")."""
    order_code = str(code).strip().upper()
    cancelled_count = 0
    for order in orders:
        if order[0] == order_code and order[1] == "MOI":
            order[1] = "HUY"
            cancelled_count += 1

    if cancelled_count == 0:
        raise ValueError(f"Không có đơn {order_code} đang chờ")
    return cancelled_count


def compact(orders):
    """Dồn các đơn "MOI" lên đầu, giữ nguyên thứ tự giữa chúng; các đơn "HUY" về cuối (thứ tự giữa chúng không quan trọng).
    Tại chỗ, một lượt. Trả về bộ (số đơn "MOI", số lần gán phần tử vào list)."""
    write_index = 0
    assignment_count = 0

    # Mỗi đơn MOI đổi chỗ với đơn HUY ở vị trí trống sớm nhất.
    for read_index in range(len(orders)):
        if orders[read_index][1] == "MOI":
            if read_index != write_index:
                cancelled_order = orders[write_index]
                orders[write_index] = orders[read_index]
                orders[read_index] = cancelled_order
                assignment_count += 2
            write_index += 1

    return write_index, assignment_count


def drop_cancelled(orders):
    """Bỏ mọi đơn "HUY" khỏi danh sách (tại chỗ: dồn rồi cắt phần đuôi một lần), trả về số đơn đã bỏ."""
    original_length = len(orders)
    write_index = 0

    # Ghi đè tuần tự các đơn còn hiệu lực, không dịch list sau từng lần xóa.
    for read_index in range(original_length):
        if orders[read_index][1] == "MOI":
            if read_index != write_index:
                orders[write_index] = orders[read_index]
            write_index += 1

    del orders[write_index:]
    return original_length - write_index


def merge_duplicates(orders):
    """Gộp các đơn liền nhau có cùng mã (hệ thống gửi trùng): giữ đơn đầu tiên của mỗi nhóm liền nhau. Tại chỗ, một lượt.
    Trả về số đơn đã bỏ."""
    original_length = len(orders)
    if original_length < 2:
        return 0

    write_index = 1
    for read_index in range(1, original_length):
        if orders[read_index][0] != orders[write_index - 1][0]:
            if read_index != write_index:
                orders[write_index] = orders[read_index]
            write_index += 1

    del orders[write_index:]
    return original_length - write_index


def reverse_in_place(orders):
    """Đảo ngược thứ tự danh sách tại chỗ bằng hai chỉ số đi từ hai đầu vào giữa; không dùng reverse(), [::-1], reversed()."""
    left_index = 0
    right_index = len(orders) - 1

    while left_index < right_index:
        orders[left_index], orders[right_index] = orders[right_index], orders[left_index]
        left_index += 1
        right_index -= 1
