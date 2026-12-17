# Bảng so sánh PoW và PoS

Trần Văn Tú · ĐT29

Mỗi lượt tạo 10 khối mới trên một chuỗi chung trong một tiến trình Python. PoW dùng 5 nút luân phiên và độ khó 3. PoS dùng 4 validator với stake 50/30/15/5. Riêng phép đo này tăng số khối PoW từ 5 lên 10 để hai cơ chế có cùng khối lượng đầu ra. Cấu hình demo của nhóm vẫn dùng được trực tiếp.

| Lượt | PoW · số lần thử hash | PoW · ms/khối | PoS · ms/khối |
|---:|---:|---:|---:|
| 1 | 25057 | 10.654 | 0.030 |
| 2 | 24185 | 10.637 | 0.014 |
| 3 | 27625 | 11.866 | 0.012 |
| 4 | 43944 | 18.949 | 0.031 |
| 5 | 57245 | 24.665 | 0.012 |
| Trung bình | 35611.2 | 15.354 | 0.020 |

Cả hai chuỗi đều dài 11 sau mỗi lượt, tính cả khối khởi thủy. PoW tính mỗi lần thử nonce của mọi nút, kể cả nonce 0. PoS chọn người tạo khối theo stake và vẫn băm nội dung để liên kết các khối. Thời gian đo gồm tạo khối, kiểm tra khi nối chuỗi và ghi thống kê trong vòng lặp. Kết quả phụ thuộc máy chạy và yếu tố ngẫu nhiên.
