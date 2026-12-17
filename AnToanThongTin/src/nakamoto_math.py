"""
Tác giả: Nhật Hào
Mô tả: Tính xác suất tấn công 51% theo công thức lý thuyết trong bài báo Bitcoin của Satoshi Nakamoto (2008).
"""


import math


def nakamoto_attacker_success_probability(q: float, z: int) -> float:
    """
    Nhiệm vụ của Nhật Hào:
    Tính xác suất kẻ tấn công bắt kịp chuỗi Blockchain
    theo công thức Nakamoto.

    q: Tỷ lệ sức mạnh tính toán của kẻ tấn công.
    p: Tỷ lệ sức mạnh tính toán của mạng trung thực.
    z: Số khối xác nhận giao dịch.
    k: Số khối mà kẻ tấn công khai thác được.
    """

    # Kiểm tra dữ liệu đầu vào
    if not isinstance(q, (int, float)) or isinstance(q, bool):
        raise ValueError("q phải là một số thực.")

    if not math.isfinite(q) or not 0 <= q <= 1:
        raise ValueError("q phải thuộc đoạn [0, 1].")

    if not isinstance(z, int) or isinstance(z, bool) or z < 0:
        raise ValueError("z phải là số nguyên không âm.")

    # Xử lý các trường hợp đặc biệt
    if z == 0:
        return 1.0

    if q == 0:
        return 0.0

    if q >= 0.5:
        return 1.0

    # Tỷ lệ sức mạnh của mạng trung thực
    p = 1.0 - q

    # Tham số phân phối Poisson
    lam = z * (q / p)

    total_sum = 1.0

    # Áp dụng công thức Nakamoto từ k = 0 đến z
    for k in range(z + 1):
        poisson = math.exp(-lam) * (lam ** k) / math.factorial(k)

        total_sum -= poisson * (
            1.0 - (q / p) ** (z - k)
        )

    # Đảm bảo xác suất nằm trong đoạn [0, 1]
    return max(0.0, min(1.0, total_sum))


# Chạy thử công thức Nakamoto độc lập

if __name__ == "__main__":

    print("===== XAC SUAT TAN CONG 51% =====")
    print("Theo cong thuc Nakamoto (2008)")

    q_values = [0.1, 0.2, 0.3, 0.4, 0.5, 0.51, 0.6]
    z_values = [1, 2, 3, 6, 10]

    for q in q_values:
        print(f"\nSuc manh ke tan cong: {q:.0%}")

        for z in z_values:
            result = nakamoto_attacker_success_probability(q, z)

            print(
                f"So xac nhan: {z:2d} | "
                f"Xac suat: {result:.6%}"
            )
