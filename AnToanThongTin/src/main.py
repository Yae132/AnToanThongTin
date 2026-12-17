"""
Tác giả: Nguyễn Đức Toàn
Mô tả: Chương trình điều khiển chính (CLI) tích hợp toàn bộ chức năng của Đề tài 29.
Chạy bằng lệnh: python main.py (tại thư mục src/)
"""

import json
import os
from blockchain import Blockchain
from consensus_pow import simulate_pow_network
from consensus_pos import simulate_pos_network
from attack_51 import simulate_51_attack
from nakamoto_math import nakamoto_attacker_success_probability
from visualizer import plot_simulation_vs_theory


def load_config() -> dict:
    config_path = os.path.join(os.path.dirname(__file__), "..", "config", "sim_config.json")
    try:
        with open(config_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"[Cảnh báo] Không đọc được file cấu hình ({e}), dùng thông số mặc định.")
        return {
            "pow": {"num_nodes": 5, "difficulty": 3, "num_blocks": 5},
            "pos": {"validators": {"Node_A": 50, "Node_B": 30, "Node_C": 20}, "num_blocks": 10},
            "attack_51": {
                "attacker_hashrates": [0.1, 0.2, 0.3, 0.4, 0.5, 0.6],
                "confirmations_k": [1, 2, 3, 6],
                "num_trials": 500,
                "defense_checkpoint_depth": 6,
            },
        }


def main():
    config = load_config()
    while True:
        print("\n" + "=" * 55)
        print("  ĐỀ TÀI 29: ĐỒNG THUẬN PoW, PoS & TẤN CÔNG 51%")
        print("=" * 55)
        print("1. Kiểm tra lõi Blockchain (Genesis & Toàn vẹn chuỗi)")
        print("2. Mô phỏng mạng đồng thuận PoW & PoS")
        print("3. Mô phỏng Tấn công 51% & So sánh công thức Nakamoto")
        print("4. Mô phỏng Phòng thủ (Cơ chế Checkpoint)")
        print("5. Xuất biểu đồ so sánh ra thư mục evidence/")
        print("0. Thoát chương trình")
        print("-" * 55)

        try:
            choice = input("Nhập lựa chọn của bạn (0-5): ").strip()

            if choice == "0":
                print("Đã thoát chương trình. Chúc nhóm bảo vệ tốt nha!")
                break

            elif choice == "1":
                bc = Blockchain()
                print(f"[OK] Đã khởi tạo Blockchain. Genesis Hash: {bc.last_block.hash}")
                print(f"[OK] Trạng thái toàn vẹn chuỗi: {bc.is_chain_valid()}")

            elif choice == "2":
                pow_res = simulate_pow_network(**config["pow"])
                pos_res = simulate_pos_network(**config["pos"])
                print("\n--- KẾT QUẢ MÔ PHỎNG ĐỒNG THUẬN ---")
                print("PoW:", pow_res)
                print("PoS:", pos_res)

            elif choice == "3":
                atk_cfg = config["attack_51"]
                sim_res = simulate_51_attack(
                    q_list=atk_cfg["attacker_hashrates"],
                    k_list=atk_cfg["confirmations_k"],
                    num_trials=atk_cfg["num_trials"],
                )
                print("\n--- SO SÁNH XÁC SUẤT TẤN CÔNG (MÔ PHỎNG vs LÝ THUYẾT) ---")
                for q in atk_cfg["attacker_hashrates"]:
                    for k in atk_cfg["confirmations_k"]:
                        theo = nakamoto_attacker_success_probability(q, k)
                        sim = sim_res.get(str(q), {}).get(str(k), 0.0)
                        print(f"q={q*100:4.0f}% | k={k:2d} -> Lý thuyết: {theo*100:6.2f}% | Mô phỏng: {sim*100:6.2f}%")

            elif choice == "4":
                atk_cfg = config["attack_51"]
                cp = atk_cfg["defense_checkpoint_depth"]
                def_res = simulate_51_attack(
                    q_list=atk_cfg["attacker_hashrates"],
                    k_list=atk_cfg["confirmations_k"],
                    num_trials=atk_cfg["num_trials"],
                    checkpoint_depth=cp,
                )
                print(f"\n--- KẾT QUẢ SAU KHI BẬT PHÒNG THỦ CHECKPOINT (k >= {cp}) ---")
                print(def_res)

            elif choice == "5":
                atk_cfg = config["attack_51"]
                sim_res = simulate_51_attack(
                    q_list=atk_cfg["attacker_hashrates"],
                    k_list=atk_cfg["confirmations_k"],
                    num_trials=atk_cfg["num_trials"],
                )
                plot_simulation_vs_theory(sim_res)

            else:
                print("[Lỗi] Vui lòng chỉ nhập số từ 0 đến 5!")

        except ValueError:
            print("[Lỗi] Dữ liệu nhập không hợp lệ, vui lòng thử lại!")
        except Exception as e:
            print(f"[Lỗi hệ thống] Đã bắt lỗi an toàn: {e}")


if __name__ == "__main__":
    main()
