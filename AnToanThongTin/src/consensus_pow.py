"""
Tác giả: Trần Văn Tú
Mô tả: Mô phỏng mạng nhiều nút chạy cơ chế đồng thuận Proof-of-Work (PoW).
"""

from time import perf_counter
from typing import Any, Dict

from blockchain import Block, Blockchain


def _prefix(difficulty: int) -> str:
    if type(difficulty) is not int or not 0 <= difficulty <= 64:
        raise ValueError("Độ khó phải là số nguyên từ 0 đến 64.")
    return "0" * difficulty


def _next_nonce(block: Block) -> None:
    block.nonce += 1
    block.hash = block.compute_hash()


def mine_block(block: Block, difficulty: int) -> Block:
    """Đào một khối riêng lẻ, bắt đầu từ nonce hiện có."""
    prefix = _prefix(difficulty)
    block.hash = block.compute_hash()
    while not block.hash.startswith(prefix):
        _next_nonce(block)
    return block


def simulate_pow_network(num_nodes: int = 5, difficulty: int = 3,
                         num_blocks: int = 5) -> Dict[str, Any]:
    """Cho mỗi nút thử một nonce mỗi lượt trên đầu chuỗi chung."""
    prefix = _prefix(difficulty)
    if type(num_nodes) is not int or num_nodes < 1:
        raise ValueError("Cần ít nhất một nút PoW.")
    if type(num_blocks) is not int or num_blocks < 0:
        raise ValueError("Số khối mới phải là số nguyên không âm.")

    chain = Blockchain()
    nodes = [f"Node_{i + 1}" for i in range(num_nodes)]
    wins = dict.fromkeys(nodes, 0)
    total_hashes = 0
    blocks = []
    start = perf_counter()
    for height in range(1, num_blocks + 1):
        candidates = {}
        # Đổi nút đi trước mỗi khối để tránh luôn ưu tiên nút đầu danh sách.
        turn = (height - 1) % num_nodes
        while True:
            node = nodes[turn]
            if node not in candidates:
                # Hàm khởi tạo Block đã băm ứng viên ở nonce = 0.
                candidates[node] = Block(height, [], chain.last_block.hash, validator=node)
            else:
                _next_nonce(candidates[node])
            block = candidates[node]
            total_hashes += 1
            if block.hash.startswith(prefix):
                break
            turn = (turn + 1) % num_nodes

        if not chain.add_block(block):
            raise RuntimeError("Khối thắng PoW có liên kết hoặc hash không hợp lệ.")
        wins[node] += 1
        blocks.append({"height": height, "winner": node, "nonce": block.nonce, "hash": block.hash})

    elapsed = perf_counter() - start
    return {
        "mechanism": "PoW", "num_nodes": num_nodes, "difficulty": difficulty,
        "avg_block_time": elapsed / num_blocks if num_blocks else 0.0,
        "total_hashes": total_hashes, "chain_length": len(chain.chain),
        "wins": wins, "blocks": blocks,
    }
