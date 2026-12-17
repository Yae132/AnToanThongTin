"""
Tác giả: Trần Văn Tú
Mô tả: Mô phỏng mạng nhiều nút chạy cơ chế đồng thuận Proof-of-Stake (PoS).
Lưu ý Rubric: Nên dùng module `secrets` để chọn ngẫu nhiên an toàn.
"""

import secrets
from time import perf_counter
from typing import Any, Dict

from blockchain import Block, Blockchain


def _total_stake(validators: Dict[str, int]) -> int:
    if not isinstance(validators, dict) or not validators:
        raise ValueError("Cần danh sách validator có stake.")
    for node, stake in validators.items():
        if not isinstance(node, str) or not node.strip():
            raise ValueError("Tên validator phải là chuỗi có nội dung.")
        if type(stake) is not int or stake < 0:
            raise ValueError("Stake phải là số nguyên không âm.")
    total = sum(validators.values())
    if total == 0:
        raise ValueError("Tổng stake phải lớn hơn 0.")
    return total


def _draw(validators: Dict[str, int], total: int) -> str:
    ticket = secrets.randbelow(total)
    upper = 0
    for node, stake in validators.items():
        upper += stake
        if ticket < upper:
            return node
    raise RuntimeError("Không tìm thấy validator ứng với vé đã rút.")


def select_validator(validators: Dict[str, int]) -> str:
    """Chọn một validator với xác suất bằng stake của nút chia tổng stake."""
    return _draw(validators, _total_stake(validators))


def simulate_pos_network(validators: Dict[str, int], num_blocks: int = 10) -> Dict[str, Any]:
    """Bốc thăm theo stake và nối một khối lên chuỗi chung ở mỗi vòng."""
    total = _total_stake(validators)
    if type(num_blocks) is not int or num_blocks < 0:
        raise ValueError("Số khối mới phải là số nguyên không âm.")
    chain = Blockchain()
    wins = dict.fromkeys(validators, 0)
    blocks = []
    start = perf_counter()
    for height in range(1, num_blocks + 1):
        node = _draw(validators, total)
        block = Block(height, [], chain.last_block.hash, validator=node)
        if not chain.add_block(block):
            raise RuntimeError("Khối PoS có liên kết hoặc hash không hợp lệ.")
        wins[node] += 1
        blocks.append({"height": height, "winner": node, "hash": block.hash})

    elapsed = perf_counter() - start
    return {
        "mechanism": "PoS", "num_validators": len(validators),
        "avg_block_time": elapsed / num_blocks if num_blocks else 0.0,
        "chain_length": len(chain.chain), "wins": wins, "blocks": blocks,
    }
