"""
Tác giả: Lê Trung Hậu
Mô tả: Mô phỏng tấn công 51% (10%-60% sức mạnh) theo số xác nhận k và kịch bản phòng thủ.
"""

import json
import os
import secrets
from datetime import datetime
from typing import Any, Dict, List

try:
    from nakamoto_math import nakamoto_attacker_success_probability
except ImportError:
    from src.nakamoto_math import nakamoto_attacker_success_probability


def run_single_attack_trial(q: float, k: int, max_steps: int = 1000) -> bool:
    """
    Mô phỏng 1 lần cuộc đua giữa kẻ tấn công (sức mạnh q) và mạng trung thực (p = 1 - q).
    - Mạng trung thực cần tạo đủ k block xác nhận.
    - Kẻ tấn công thắng (trả về True) nếu bắt kịp và vượt qua chuỗi trung thực sau khi đã đủ k xác nhận.
    """
    if q <= 0.0:
        return False
    if q >= 1.0 or k <= 0:
        return True

    honest_blocks = 0
    attacker_blocks = 0
    steps = 0

    # Giai đoạn 1: Mạng trung thực tạo đủ k block xác nhận; kẻ tấn công đào bí mật song song
    while honest_blocks < k and steps < max_steps:
        if secrets.randbelow(10000) / 10000 < q:
            attacker_blocks += 1
        else:
            honest_blocks += 1
        steps += 1

    if attacker_blocks >= honest_blocks:
        return True

    # Giai đoạn 2: Sau k xác nhận, kẻ tấn công tiếp tục đua để bắt kịp nhánh trung thực
    while steps < max_steps:
        # Thoát sớm nếu nhánh trung thực dẫn quá xa (> 60 block) khi q < 0.5
        if q < 0.5 and (honest_blocks - attacker_blocks) > 60:
            return False

        if secrets.randbelow(10000) / 10000 < q:
            attacker_blocks += 1
        else:
            honest_blocks += 1
        steps += 1

        if attacker_blocks >= honest_blocks:
            return True

    return False


def simulate_51_attack(
    q_list: List[float],
    k_list: List[int],
    num_trials: int = 1000,
    checkpoint_depth: int | None = None,
) -> Dict[str, Any]:
    """
    Chạy lặp `num_trials` lần cho mỗi cặp (q, k) để tính xác suất tấn công thành công thực nghiệm.
    Nếu `checkpoint_depth` được bật (ví dụ = 6) và k >= checkpoint_depth -> phòng thủ chặn đứng tấn công (xác suất = 0).
    Trả về dictionary kết quả dạng: {str(q): {str(k): success_rate}}
    """
    if num_trials <= 0:
        raise ValueError("num_trials phải là số nguyên dương.")

    results: Dict[str, Any] = {}
    for q in q_list:
        results[str(q)] = {}
        for k in k_list:
            if checkpoint_depth is not None and k >= checkpoint_depth:
                results[str(q)][str(k)] = 0.0
            else:
                wins = sum(1 for _ in range(num_trials) if run_single_attack_trial(q, k))
                results[str(q)][str(k)] = round(wins / num_trials, 4)
    return results


def detect_hashrate_anomaly(q: float, warning_threshold: float = 0.40) -> Dict[str, Any]:
    """
    Cơ chế phòng thủ bổ sung: Giám sát phân bổ hashrate / stake để phát hiện tập trung quyền lực.
    Cảnh báo sớm khi một thực thể/nhóm nắm giữ >= warning_threshold (mặc định 40%).
    """
    if q >= 0.50:
        level = "CRITICAL"
        message = f"Nguy cơ tấn công 51% trực tiếp (sức mạnh {q * 100:.0f}% >= 50%)."
    elif q >= warning_threshold:
        level = "WARNING"
        message = f"Tập trung sức mạnh cao ({q * 100:.0f}% >= {warning_threshold * 100:.0f}%), cần tăng số xác nhận k."
    else:
        level = "NORMAL"
        message = f"Phân bổ sức mạnh an toàn ({q * 100:.0f}% < {warning_threshold * 100:.0f}%)."

    return {"q": q, "level": level, "message": message}


def simulate_attack_trace(
    q: float,
    k: int,
    checkpoint_depth: int | None = None,
    max_steps: int = 60,
) -> Dict[str, Any]:
    """
    Mô phỏng chi tiết 1 kịch bản tấn công (ghi lại diễn biến từng bước) để phục vụ xuất log minh chứng.
    """
    honest_blocks = 0
    attacker_blocks = 0
    events: List[str] = []

    for step in range(1, max_steps + 1):
        if secrets.randbelow(10000) / 10000 < q:
            attacker_blocks += 1
            miner = "Attacker"
        else:
            honest_blocks += 1
            miner = "Honest"

        events.append(
            f"  Step {step:02d}: {miner:<8s} tìm thấy block -> Honest={honest_blocks}, Attacker={attacker_blocks}"
        )

        if honest_blocks >= k:
            if checkpoint_depth is not None and k >= checkpoint_depth:
                return {
                    "q": q,
                    "k": k,
                    "checkpoint_depth": checkpoint_depth,
                    "honest_blocks": honest_blocks,
                    "attacker_blocks": attacker_blocks,
                    "success": False,
                    "blocked_by_checkpoint": True,
                    "events": events,
                }
            if attacker_blocks >= honest_blocks:
                return {
                    "q": q,
                    "k": k,
                    "checkpoint_depth": checkpoint_depth,
                    "honest_blocks": honest_blocks,
                    "attacker_blocks": attacker_blocks,
                    "success": True,
                    "blocked_by_checkpoint": False,
                    "events": events,
                }

    return {
        "q": q,
        "k": k,
        "checkpoint_depth": checkpoint_depth,
        "honest_blocks": honest_blocks,
        "attacker_blocks": attacker_blocks,
        "success": False,
        "blocked_by_checkpoint": False,
        "events": events,
    }


def _load_attack_config(config_path: str | None = None) -> Dict[str, Any]:
    if config_path is None:
        config_path = os.path.abspath(
            os.path.join(os.path.dirname(__file__), "..", "config", "sim_config.json")
        )
    try:
        with open(config_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data["attack_51"]
    except Exception:
        return {
            "attacker_hashrates": [0.1, 0.2, 0.3, 0.4, 0.45, 0.5, 0.55, 0.6],
            "confirmations_k": [1, 2, 3, 6, 10],
            "num_trials": 1000,
            "defense_checkpoint_depth": 6,
        }


def export_attack_log(
    output_path: str | None = None,
    config_path: str | None = None,
) -> str:
    """
    Chạy mô phỏng tấn công 51% trước và sau khi áp dụng cơ chế phòng thủ,
    sau đó xuất kết quả chi tiết ra file log (mặc định: evidence/demo_attack_log.txt).
    """
    cfg = _load_attack_config(config_path)
    q_list: List[float] = cfg["attacker_hashrates"]
    k_list: List[int] = cfg["confirmations_k"]
    num_trials: int = cfg["num_trials"]
    cp_depth: int = cfg["defense_checkpoint_depth"]

    if output_path is None:
        output_path = os.path.abspath(
            os.path.join(os.path.dirname(__file__), "..", "evidence", "demo_attack_log.txt")
        )
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    before_res = simulate_51_attack(q_list=q_list, k_list=k_list, num_trials=num_trials)
    after_res = simulate_51_attack(
        q_list=q_list, k_list=k_list, num_trials=num_trials, checkpoint_depth=cp_depth
    )

    lines: List[str] = []
    lines.append("=" * 78)
    lines.append("NHẬT KÝ MÔ PHỎNG TẤN CÔNG 51% & KỊCH BẢN PHÒNG THỦ (ĐỀ TÀI 29)")
    lines.append(f"Tác giả: Lê Trung Hậu | Thời gian chạy: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append("=" * 78)
    lines.append("")
    lines.append("[1] THÔNG SỐ CẤU HÌNH MÔ PHỎNG")
    lines.append(f"  - Tỷ lệ sức mạnh kẻ tấn công (q): {[f'{int(q*100)}%' for q in q_list]}")
    lines.append(f"  - Số block xác nhận (k)         : {k_list}")
    lines.append(f"  - Số lượt thử mỗi cặp (q, k)    : {num_trials}")
    lines.append(f"  - Ngưỡng Checkpoint phòng thủ   : k >= {cp_depth} (Finality / Max Reorg Depth)")
    lines.append("")

    lines.append("[2] KẾT QUẢ TRƯỚC KHI PHÒNG THỦ (MÔ PHỎNG vs LÝ THUYẾT NAKAMOTO)")
    lines.append("-" * 78)
    lines.append(f"{'q (%)':>7} | {'k':>4} | {'Lý thuyết (%)':>15} | {'Mô phỏng (%)':>15} | {'Chênh lệch (%)':>15}")
    lines.append("-" * 78)
    for q in q_list:
        for k in k_list:
            theo = nakamoto_attacker_success_probability(q, k) * 100
            sim = before_res[str(q)][str(k)] * 100
            diff = abs(sim - theo)
            lines.append(f"{q*100:6.0f}% | {k:4d} | {theo:14.2f}% | {sim:14.2f}% | {diff:14.2f}%")
    lines.append("")

    lines.append(f"[3] KẾT QUẢ SAU KHI BẬT PHÒNG THỦ CHECKPOINT (checkpoint_depth = {cp_depth})")
    lines.append("-" * 78)
    lines.append(f"{'q (%)':>7} | {'k':>4} | {'Trước PT (%)':>14} | {'Sau PT (%)':>14} | {'Trạng thái phòng thủ':<25}")
    lines.append("-" * 78)
    for q in q_list:
        for k in k_list:
            before_pct = before_res[str(q)][str(k)] * 100
            after_pct = after_res[str(q)][str(k)] * 100
            if k >= cp_depth:
                status = "CHẶN ĐỨNG (Checkpoint)"
            elif after_pct == 0.0:
                status = "An toàn (xác suất 0%)"
            else:
                status = "Rủi ro (cần tăng k >= 6)"
            lines.append(f"{q*100:6.0f}% | {k:4d} | {before_pct:13.2f}% | {after_pct:13.2f}% | {status:<25}")
    lines.append("")

    lines.append("[4] CƠ CHẾ GIÁM SÁT TẬP TRUNG HASHRATE / STAKE (CẢNH BÁO SỚM >= 40%)")
    lines.append("-" * 78)
    for q in q_list:
        alert = detect_hashrate_anomaly(q, warning_threshold=0.40)
        lines.append(f"  - q = {q*100:4.0f}% -> [{alert['level']:<8}] {alert['message']}")
    lines.append("")

    lines.append("[5] MINH HỌA DIỄN BIẾN 1 LƯỢT TẤN CÔNG (TRƯỚC vs SAU PHÒNG THỦ)")
    lines.append("-" * 78)
    trace_before = simulate_attack_trace(q=0.55, k=3, checkpoint_depth=None, max_steps=30)
    lines.append(f"* Kịch bản A (Không phòng thủ): q = 55%, k = 3")
    lines.extend(trace_before["events"][:15])
    if len(trace_before["events"]) > 15:
        lines.append(f"  ... ({len(trace_before['events']) - 15} bước tiếp theo)")
    outcome_a = "THÀNH CÔNG (Double-spend / Reorg thành công)" if trace_before["success"] else "THẤT BẠI"
    lines.append(
        f"  => Kết quả: {outcome_a} (Honest={trace_before['honest_blocks']}, Attacker={trace_before['attacker_blocks']})"
    )
    lines.append("")

    trace_after = simulate_attack_trace(q=0.55, k=6, checkpoint_depth=cp_depth, max_steps=30)
    lines.append(f"* Kịch bản B (Có Checkpoint k >= {cp_depth}): q = 55%, k = 6")
    lines.extend(trace_after["events"][:15])
    if len(trace_after["events"]) > 15:
        lines.append(f"  ... ({len(trace_after['events']) - 15} bước tiếp theo)")
    outcome_b = (
        "BỊ CHẶN BỞI CHECKPOINT (Từ chối Reorg vượt quá độ sâu cho phép)"
        if trace_after["blocked_by_checkpoint"]
        else ("THÀNH CÔNG" if trace_after["success"] else "THẤT BẠI")
    )
    lines.append(
        f"  => Kết quả: {outcome_b} (Honest={trace_after['honest_blocks']}, Attacker={trace_after['attacker_blocks']})"
    )
    lines.append("")
    lines.append("=" * 78)
    lines.append("KẾT LUẬN: Việc kết hợp tăng số xác nhận k >= 6 với cơ chế Checkpoint Finality")
    lines.append("và giám sát tập trung hashrate giúp giảm thiểu triệt để rủi ro tấn công 51%.")
    lines.append("=" * 78)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    return output_path


if __name__ == "__main__":
    log_file = export_attack_log()
    print(f"[OK] Đã xuất log mô phỏng tấn công 51% & phòng thủ tại: {log_file}")
