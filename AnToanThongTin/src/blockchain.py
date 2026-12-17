"""
Tác giả: Nguyễn Đức Toàn
Mô tả: Định nghĩa cấu trúc Block và Blockchain cơ bản dùng chung cho toàn bộ dự án ĐT29.
"""

import hashlib
import json
import time
from typing import Any, Dict, List


class Block:
    def __init__(
        self,
        index: int,
        transactions: List[Dict[str, Any]],
        previous_hash: str,
        nonce: int = 0,
        validator: str = "System",
        timestamp: float | None = None,
    ):
        self.index = index
        self.timestamp = timestamp if timestamp is not None else time.time()
        self.transactions = transactions
        self.previous_hash = previous_hash
        self.nonce = nonce
        self.validator = validator
        self.hash = self.compute_hash()

    def compute_hash(self) -> str:
        """Tính mã băm SHA-256 của toàn bộ nội dung block."""
        block_content = {
            "index": self.index,
            "timestamp": round(self.timestamp, 6),
            "transactions": self.transactions,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce,
            "validator": self.validator,
        }
        block_string = json.dumps(block_content, sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(block_string.encode("utf-8")).hexdigest()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "transactions": self.transactions,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce,
            "validator": self.validator,
            "hash": self.hash,
        }


class Blockchain:
    def __init__(self):
        self.chain: List[Block] = []
        self.create_genesis_block()

    def create_genesis_block(self) -> Block:
        """Tạo khối khởi thủy (Genesis Block) đầu tiên."""
        genesis = Block(
            index=0,
            transactions=[{"from": "Network", "to": "Genesis", "amount": 0}],
            previous_hash="0" * 64,
            nonce=0,
            validator="Genesis",
        )
        self.chain.append(genesis)
        return genesis

    @property
    def last_block(self) -> Block:
        return self.chain[-1]

    def add_block(self, block: Block) -> bool:
        """Kiểm tra liên kết mã băm và thêm block mới vào chuỗi."""
        if block.previous_hash != self.last_block.hash:
            return False
        if block.compute_hash() != block.hash:
            return False
        self.chain.append(block)
        return True

    def is_chain_valid(self) -> bool:
        """Kiểm tra tính toàn vẹn của toàn bộ chuỗi."""
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i - 1]
            if current.hash != current.compute_hash():
                return False
            if current.previous_hash != previous.hash:
                return False
        return True
