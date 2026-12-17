"""
Tác giả: Nhật Hào
Mô tả: Bộ kiểm thử (>= 10 test case: chuẩn, biên, lỗi) cho Đề tài 29.
Chạy bằng lệnh: python -m unittest discover -s ../tests
"""

import os
import sys
import unittest
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from blockchain import Block, Blockchain
from visualizer import plot_simulation_vs_theory
from nakamoto_math import nakamoto_attacker_success_probability


class TestDT29(unittest.TestCase):
    def test_01_genesis_block(self):
        bc = Blockchain()
        self.assertEqual(len(bc.chain), 1)
        self.assertTrue(bc.is_chain_valid())

    def test_02_nakamoto_q_zero(self):
        self.assertEqual(nakamoto_attacker_success_probability(0.0, 6), 0.0)

    def test_03_nakamoto_q_half(self):
        self.assertEqual(nakamoto_attacker_success_probability(0.5, 6), 1.0)

    def test_04_nakamoto_q_above_half(self):
        self.assertEqual(nakamoto_attacker_success_probability(0.6, 10), 1.0)

    def test_05_reference_value(self):
        self.assertAlmostEqual(nakamoto_attacker_success_probability(0.1, 2), 0.0509778928, places=9)

    def test_06_zero_confirmations(self):
        self.assertEqual(nakamoto_attacker_success_probability(0, 0), 1.0)

    def test_07_invalid_q(self):
        for q in (-0.1, 1.1, float('nan')):
            with self.subTest(q=q), self.assertRaises(ValueError):
                nakamoto_attacker_success_probability(q, 2)

    def test_08_invalid_z(self):
        for z in (-1, 1.5):
            with self.subTest(z=z), self.assertRaises(ValueError):
                nakamoto_attacker_success_probability(0.1, z)

    def test_09_probability_decreases_with_confirmations(self):
        self.assertGreater(nakamoto_attacker_success_probability(0.3, 2), nakamoto_attacker_success_probability(0.3, 6))

    def test_10_probability_increases_with_hashrate(self):
        self.assertLess(nakamoto_attacker_success_probability(0.1, 6), nakamoto_attacker_success_probability(0.3, 6))

    def test_11_reject_wrong_previous_hash(self):
        bc = Blockchain()
        self.assertFalse(bc.add_block(Block(1, [], 'wrong')))

    def test_12_detect_tampering(self):
        bc = Blockchain()
        block = Block(1, [], bc.last_block.hash)
        self.assertTrue(bc.add_block(block))
        block.nonce += 1
        self.assertFalse(bc.is_chain_valid())

    def test_13_plot_png(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'chart.png'
            plot_simulation_vs_theory({'0.1': {'2': 0.05}, '0.3': {'2': 0.4}}, str(path))
            self.assertEqual(path.read_bytes()[:8], b'\x89PNG\r\n\x1a\n')

    def test_14_plot_empty(self):
        with self.assertRaises(ValueError):
            plot_simulation_vs_theory({})


if __name__ == "__main__":
    unittest.main()
