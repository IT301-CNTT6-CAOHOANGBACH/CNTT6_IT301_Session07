# Phân tích và thiết kế: sao kê MB Bank

## 1. Input / Output và trường hợp biên

| Chức năng | Input | Output khi hợp lệ | Bẫy / xử lý |
|---|---|---|---|
| 1. Xem sao kê | `k`, số nguyên không âm | In tối đa `k` giao dịch từ mới nhất đến cũ nhất, định dạng `mã | nội dung | số tiền` | `k` lớn hơn lịch sử thì in toàn bộ; `k = 0` hoặc lịch sử rỗng thì không in giao dịch. `k` sai hoặc âm in `Lỗi: Số giao dịch phải là số nguyên không âm` rồi quay lại menu. |
| 2. Ghi giao dịch | Nội dung và số tiền nguyên khác 0, cho phép dấu `+` / `-` | Thêm `[mã mới, nội dung đã bỏ khoảng trắng thừa ở hai đầu, số tiền]` vào cuối lịch sử; in mã và số tiền | Nội dung rỗng in `Lỗi: Nội dung không được để trống`. Số tiền là `0`, `-0`, số thập phân, chữ hoặc chỉ có dấu in `Lỗi: Số tiền phải là số nguyên khác 0 (âm là tiền ra)`. Lịch sử không đổi khi lỗi. |
| 3. Quan sát dung lượng | `n`, số nguyên từ 1 đến 100 | In dung lượng list ban đầu và tại mỗi lần `getsizeof` đổi | `n` sai hoặc ngoài khoảng in `Lỗi: Số phần tử phải là số nguyên từ 1 đến 100` rồi quay lại menu. Các mốc phụ thuộc phiên bản Python và máy. |
| 4. Đo hai cách | Không cần nhập; dùng `n = 20.000, 40.000, 80.000` | In thời gian trung bình (ms) của cách cũ và cách đọc từ cuối | Dữ liệu lớn được tạo bằng `make_big_txs`; phép đo có thể dao động theo máy và tải hệ thống. |
| 5. Thoát | Lựa chọn `5` | In `Cảm ơn quý khách đã sử dụng MB Bank!` rồi kết thúc | Lựa chọn menu khác `1`–`5` in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` rồi tiếp tục. |

## 2. Luồng chương trình

1. Tạo lịch sử ban đầu bằng `make_txs()`.
2. In menu, đọc lựa chọn; nếu không phải `1`–`5`, báo lỗi và lặp lại.
3. Với lựa chọn 1, kiểm tra `k`, gọi `latest_first`, rồi định dạng và in từng giao dịch.
4. Với lựa chọn 2, đọc nội dung và số tiền; `add_tx` kiểm tra dữ liệu trước khi thêm giao dịch. Báo lỗi mà không kết thúc vòng lặp.
5. Với lựa chọn 3, kiểm tra `n`, gọi `capacity_steps`, rồi in từng mốc dung lượng.
6. Với lựa chọn 4, gọi `benchmark` trên ba kích thước đã định và in kết quả.
7. Với lựa chọn 5, in lời chào tạm biệt và kết thúc.

## 3. Số lần dịch phần tử và độ phức tạp

Khi `statement_slow` chèn từng giao dịch vào đầu list, lần lượt phải dịch `0, 1, 2, ..., n - 1` phần tử. Tổng số phần tử bị dịch là:

`0 + 1 + ... + (n - 1) = n(n - 1) / 2`.

Vì vậy `statement_slow` có thời gian `O(n²)`. `latest_first` duyệt chỉ số từ cuối về đầu và thêm mỗi giao dịch vào kết quả một lần, nên có thời gian `O(n)` và dùng thêm `O(n)` bộ nhớ. Hàm không sửa lịch sử ban đầu.

Đo bằng `timeit` một lượt trên Python 3.12.3, Windows 64-bit:

| n | insert(0) (ms) | Đọc từ cuối (ms) | Tỉ lệ so với n trước: cũ / mới |
|---:|---:|---:|---:|
| 20.000 | 103.7 | 2.15 | — |
| 40.000 | 516.2 | 4.22 | 4.98× / 1.97× |
| 80.000 | 1750.3 | 8.31 | 3.39× / 1.97× |

Số đo thực tế chịu ảnh hưởng của tải máy. Cách mới tăng xấp xỉ hai lần khi n tăng gấp đôi, phù hợp với độ phức tạp tuyến tính; cách cũ tăng nhanh hơn do phải dịch nhiều phần tử.

## 4. Mốc dung lượng list (n = 40)

Đo trực tiếp với `sys.getsizeof` trên cùng máy:

| Số phần tử | getsizeof (byte) | Tăng thêm (byte) |
|---:|---:|---:|
| 0 | 56 | — |
| 1 | 88 | 32 |
| 5 | 120 | 32 |
| 9 | 184 | 64 |
| 17 | 248 | 64 |
| 25 | 312 | 64 |
| 33 | 376 | 64 |

`append` thường chỉ thêm phần tử vào ô trống đã được cấp trước. Thỉnh thoảng list hết chỗ và Python phải cấp vùng nhớ lớn hơn rồi chép các tham chiếu sang đó; việc cấp dư dung lượng khiến các lần cấp phát thưa dần. Tổng chi phí của những lần chép được phân bổ trên nhiều lần thêm, nên `append` có độ phức tạp trung bình/amortized `O(1)` cho mỗi phần tử.
