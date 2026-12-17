# KIỂM THỬ VÀ ĐÁNH GIÁ KẾT QUẢ

**Đề tài 29: Đồng thuận PoW, PoS và tấn công 51%**

**Thành viên thực hiện: Nhật Hào**

## 1. Mục tiêu kiểm thử

Quá trình kiểm thử được thực hiện nhằm đánh giá tính chính xác, tính ổn định và khả năng hoạt động của các chức năng trong phạm vi kiểm thử của chương trình mô phỏng Blockchain.

Các nội dung kiểm thử bao gồm:

- Kiểm tra tính chính xác của công thức xác suất Nakamoto.
- Kiểm tra các trường hợp biên và dữ liệu đầu vào không hợp lệ.
- Đánh giá ảnh hưởng của sức mạnh tính toán và số khối xác nhận.
- Kiểm tra tính toàn vẹn của Blockchain.
- Kiểm tra chức năng tạo và lưu biểu đồ so sánh.

## 2. Phương pháp kiểm thử

Chương trình sử dụng thư viện unittest của Python để xây dựng và thực thi các trường hợp kiểm thử tự động (Unit Testing).

Môi trường thực hiện:

- Hệ điều hành: Windows.
- Ngôn ngữ lập trình: Python 3.13.
- Công cụ phát triển: Visual Studio Code.
- Thư viện kiểm thử: unittest.
- Thư viện trực quan hóa: matplotlib.

## 3. Danh sách các trường hợp kiểm thử

| Mã | Nội dung kiểm thử | Kết quả |
|---|---|---|
| TC01 | Khởi tạo Genesis Block | PASS |
| TC02 | Xác suất khi q = 0 | PASS |
| TC03 | Xác suất khi q = 0,5 | PASS |
| TC04 | Xác suất khi q > 0,5 | PASS |
| TC05 | Đối chiếu kết quả công thức Nakamoto | PASS |
| TC06 | Trường hợp số xác nhận bằng 0 | PASS |
| TC07 | Kiểm tra giá trị q không hợp lệ | PASS |
| TC08 | Kiểm tra số xác nhận không hợp lệ | PASS |
| TC09 | Xác suất giảm khi tăng số xác nhận | PASS |
| TC10 | Xác suất tăng khi tăng hash rate | PASS |
| TC11 | Phát hiện liên kết hash không hợp lệ | PASS |
| TC12 | Phát hiện dữ liệu khối bị thay đổi | PASS |
| TC13 | Kiểm tra chức năng xuất biểu đồ PNG | PASS |
| TC14 | Kiểm tra xử lý dữ liệu biểu đồ rỗng | PASS |

## 4. Kết quả kiểm thử

Sau khi thực hiện bộ kiểm thử tự động, chương trình thu được kết quả:

- Tổng số trường hợp kiểm thử: 14.
- Số trường hợp thành công: 14.
- Số trường hợp thất bại: 0.
- Tỷ lệ kiểm thử thành công: 100%.
- Thời gian thực thi: 0,318 giây.

Kết quả được lưu tại evidence/test_log.txt.

Kết quả trên cho thấy các chức năng được kiểm thử đáp ứng những yêu cầu đã đặt ra. Tuy nhiên, kết quả này không đảm bảo toàn bộ hệ thống không tồn tại lỗi ngoài phạm vi kiểm thử.

## 5. Đánh giá kết quả lý thuyết Nakamoto

Công thức Nakamoto được sử dụng để xác định xác suất kẻ tấn công bắt kịp chuỗi Blockchain của mạng trung thực.

Kết quả tính toán từ chương trình:

| Sức mạnh tấn công | 3 xác nhận | 6 xác nhận | 10 xác nhận |
|---|---:|---:|---:|
| 20% | 10,32% | 1,43% | 0,11% |
| 30% | 32,46% | 13,21% | 4,17% |
| 40% | 66,42% | 50,40% | 36,00% |
| 51% | 100% | 100% | 100% |

Kết quả cho thấy khi sức mạnh tính toán của kẻ tấn công tăng lên, xác suất bắt kịp chuỗi Blockchain cũng tăng theo.

Khi tỷ lệ sức mạnh của kẻ tấn công nhỏ hơn 50%, việc tăng số khối xác nhận giúp giảm xác suất bắt kịp chuỗi.

Khi tỷ lệ sức mạnh đạt từ 50% trở lên, xác suất cuối cùng bắt kịp chuỗi theo mô hình lý thuyết đạt 100% với giả định thời gian không giới hạn.

## 6. Trực quan hóa kết quả

Chương trình sử dụng thư viện matplotlib để xây dựng biểu đồ so sánh xác suất mô phỏng và xác suất lý thuyết Nakamoto.

Biểu đồ được lưu tại:

evidence/chart_pow_vs_theory.png

Biểu đồ hỗ trợ đánh giá mối quan hệ giữa tỷ lệ sức mạnh tính toán, số khối xác nhận và xác suất bắt kịp chuỗi Blockchain.

## 7. Hạn chế và hướng phát triển

- Công thức Nakamoto dựa trên các giả định toán học lý tưởng.
- Kết quả thực nghiệm phụ thuộc vào số lần mô phỏng và điều kiện dừng.
- Bộ kiểm thử chưa bao phủ toàn bộ các tình huống có thể xảy ra.
- Tại thời điểm kiểm thử, dữ liệu mô phỏng tấn công 51% vẫn trả về giá trị mặc định bằng 0. Do đó, chưa thể đưa ra kết luận chính thức về mức độ sai lệch giữa thực nghiệm và lý thuyết.

Trong giai đoạn tiếp theo, cần cập nhật dữ liệu mô phỏng hoàn chỉnh, tăng số lần thực nghiệm và đánh giá sai số giữa hai phương pháp.

## 8. Kết luận

Các chức năng tính toán xác suất Nakamoto, trực quan hóa dữ liệu và kiểm thử tự động đã được triển khai và tích hợp vào chương trình chính.

Bộ kiểm thử đạt tỷ lệ thành công 100% trên 14 trường hợp kiểm thử. Chức năng xuất biểu đồ hoạt động thành công.

Kết quả lý thuyết thể hiện vai trò của số khối xác nhận và sự phân bổ sức mạnh tính toán đối với tính an toàn của Blockchain sử dụng cơ chế Proof of Work.

Việc đánh giá mức độ tương đồng giữa mô phỏng và lý thuyết sẽ được hoàn thiện sau khi có dữ liệu thực nghiệm hợp lệ.      