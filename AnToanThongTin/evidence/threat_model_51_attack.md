# MÔ HÌNH MỐI ĐE DỌA (THREAT MODEL) — TẤN CÔNG 51% & CƠ CHẾ PHÒNG THỦ

- **Đề tài:** Đề tài 29 — Cơ chế đồng thuận PoW, PoS và Tấn công 51%
- **Người thực hiện phần Threat Model:** Lê Trung Hậu
- **Người nhận (tích hợp báo cáo):** Nguyễn Đức Toàn
- **Tệp liên quan:** `src/attack_51.py`, `src/nakamoto_math.py`, `evidence/demo_attack_log.txt`

---

## 1. Mục tiêu bảo mật & Tài sản cần bảo vệ (Assets)

| Tài sản (Asset) | Mô tả | Yêu cầu bảo mật |
|---|---|---|
| **Tính bất biến của sổ cái (Ledger Immutability)** | Lịch sử các khối (Block) và giao dịch đã được mạng lưới xác nhận. | Không thể bị viết lại hay đảo ngược sau khi đạt ngưỡng xác nhận. |
| **Tính toàn vẹn giao dịch (Transaction Integrity)** | Tính hợp lệ của giao dịch chuyển tài sản, không bị chi tiêu hai lần. | Chống **Double-Spending** và đảm bảo liên kết mã băm SHA-256. |
| **Tính nhất quán đồng thuận (Consensus Consistency)** | Toàn bộ các nút trung thực thống nhất trên cùng một chuỗi chính (Canonical Chain). | Không bị phân tách chuỗi kéo dài hoặc tái tổ chức chuỗi sâu (Deep Reorg). |
| **Tính khả dụng (Availability)** | Khả năng người dùng gửi giao dịch và được đưa vào khối mới kịp thời. | Chống kiểm duyệt giao dịch (Censorship) và từ chối dịch vụ (DoS). |

---

## 2. Đối tượng đe dọa & Giả định năng lực (Threat Actors & Assumptions)

- **Đối tượng đe dọa (Attacker):** Một thợ đào đơn lẻ, một nhóm thợ đào cấu kết (Mining Pool), hoặc thực thể thuê sức mạnh tính toán (Hashrate Rental) kiểm soát tỷ lệ sức mạnh `q` trong khoảng **10% – 60%** tổng sức mạnh mạng lưới (với PoS là tỷ lệ Stake tương ứng).
- **Khả năng của kẻ tấn công:**
  - Đào một nhánh chuỗi bí mật (Private Fork) song song với chuỗi công khai của mạng trung thực.
  - Giữ kín các khối đã đào được và chỉ công bố khi nhánh bí mật bắt kịp hoặc vượt qua độ dài nhánh trung thực để kích hoạt tái tổ chức chuỗi (Chain Reorganization).
  - Thực hiện giao dịch thanh toán trên chuỗi công khai, chờ người bán xác nhận sau `k` khối, rồi công bố nhánh bí mật không chứa giao dịch đó (hoặc chứa giao dịch chuyển tiền về lại ví của mình).
- **Giới hạn giả định:** Kẻ tấn công **không** phá vỡ được hàm băm mật mã SHA-256 và **không** giả mạo được chữ ký số của người dùng khác; mục tiêu tấn công tập trung vào **lớp đồng thuận (Consensus Layer)**.

---

## 3. Phân tích các kịch bản tấn công (Threat Vectors & STRIDE)

| Kịch bản đe dọa | Phân loại STRIDE | Cơ chế hoạt động | Mức độ tác động |
|---|---|---|---|
| **T1. Chi tiêu kép (Double-Spending)** | Tampering (Giả mạo dữ liệu sổ cái) | Kẻ tấn công gửi tiền cho nạn nhân trên chuỗi chính; sau `k` xác nhận, công bố chuỗi bí mật dài hơn để xóa giao dịch cũ. | **Nghiêm trọng** (Mất tài sản trực tiếp) |
| **T2. Tái tổ chức chuỗi sâu (Deep Reorg)** | Tampering / Repudiation | Lợi dụng quy tắc chuỗi dài nhất (Longest Chain Rule) để thay thế hàng loạt khối đã xác nhận. | **Cao** (Mất niềm tin, phá vỡ finality) |
| **T3. Kiểm duyệt giao dịch (Censorship)** | Denial of Service | Khi `q > 50%`, kẻ tấn công liên tục đào chuỗi riêng hoặc tạo khối rỗng, loại bỏ giao dịch của địa chỉ mục tiêu. | **Cao** (Ngưng trệ dịch vụ) |
| **T4. Tập trung hóa Pool / Stake** | Elevation of Privilege | Một mining pool hoặc validator nắm giữ `q >= 40%` sức mạnh mạng, tạo nguy cơ cấu kết vượt ngưỡng 50%. | **Trung bình – Cao** (Tiền đề cho T1–T3) |

---

## 4. Đánh giá rủi ro định lượng (Dựa trên mô hình Nakamoto & Thực nghiệm)

Theo công thức xác suất của Satoshi Nakamoto (2008) và kết quả mô phỏng thực nghiệm 1.000 lượt/cặp `(q, k)` trong `evidence/demo_attack_log.txt`:

1. **Khi `q < 50%` và `k` nhỏ (`k = 1..3`):**
   - Với `q = 10%`, `k = 1`: xác suất thành công vẫn lên tới **~18.5% – 20.5%**.
   - Với `q = 30%`, `k = 3`: xác suất thành công lên tới **~32.5% – 34.3%**.
   - Với `q = 40%`, `k = 3`: xác suất thành công lên tới **~66%**.
   - $\Rightarrow$ **Rủi ro Cao**: Chỉ chờ 1–3 xác nhận là không an toàn trước các đối thủ có từ 20%–40% sức mạnh.
2. **Khi `q >= 50%` (Tấn công đa số thực sự) và chưa có phòng thủ:**
   - Xác suất bắt kịp chuỗi trung thực tiến tới **~98% – 100%** bất kể `k` lớn đến đâu (`k = 6` hay `k = 10`).
   - $\Rightarrow$ **Rủi ro Nghiêm trọng**: Quy tắc chuỗi dài nhất thuần túy không thể chống đỡ nếu thiếu cơ chế đóng băng khối (Finality).

---

## 5. Ma trận phòng thủ & Giảm thiểu rủi ro (Mitigations)

| Biện pháp phòng thủ | Cơ chế triển khai trong dự án | Hiệu quả giảm thiểu rủi ro |
|---|---|---|
| **M1. Tăng ngưỡng xác nhận `k`** | Yêu cầu tối thiểu `k >= 6` xác nhận cho các giao dịch giá trị cao. | Giảm xác suất thành công của `q = 10%` từ **20.46%** (`k=1`) xuống còn **0.02%** (`k=6`). |
| **M2. Cơ chế Checkpoint / Max Reorg Depth** | Thiết lập `checkpoint_depth = 6` trong `config/sim_config.json` và `src/attack_51.py`. Các nút từ chối mọi nhánh fork có độ sâu tái tổ chức `>= 6`. | Chặn đứng **100%** các cuộc tấn công Reorg sâu (`k >= 6`), đưa xác suất thành công về **0.00%** ngay cả khi `q = 55% – 60%`. |
| **M3. Giám sát tập trung Hashrate / Stake** | Hàm `detect_hashrate_anomaly()` cảnh báo `WARNING` khi `q >= 40%` và `CRITICAL` khi `q >= 50%`. | Phát hiện sớm nguy cơ tập trung quyền lực để cộng đồng/sàn giao dịch kịp thời nâng `k` hoặc tạm dừng nạp/rút. |
| **M4. Cơ chế Slashing (đối với PoS)** | Phạt tịch thu tài sản đặt cọc (stake) nếu validator ký xác nhận cho 2 nhánh song song (equivocation). | Tăng chi phí kinh tế của kẻ tấn công, triệt tiêu bài toán *Nothing-at-Stake*. |

---

## 6. Kết luận

Mô hình mối đe dọa cho thấy bản chất của tấn công 51% là cuộc đua xác suất trên lớp đồng thuận. Khi kết hợp **tăng số xác nhận `k >= 6`**, áp dụng **Checkpoint Finality (`checkpoint_depth = 6`)**, và **giám sát bất thường tỷ lệ sức mạnh (`>= 40%`)**, hệ thống chuyển từ trạng thái dễ bị tổn thương (xác suất bị reorg lên đến 100% khi `q >= 50%`) sang trạng thái an toàn với các giao dịch đã qua ngưỡng checkpoint (`0.00%` thành công trong mô phỏng).
