"""
Tác giả: Nhật Hào
Mô tả: Vẽ biểu đồ so sánh xác suất mô phỏng vs lý thuyết Nakamoto và lưu ra thư mục evidence/.
"""

from pathlib import Path
import math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from nakamoto_math import nakamoto_attacker_success_probability


def plot_simulation_vs_theory(sim_results: dict, output_path: str = '../evidence/chart_pow_vs_theory.png') -> None:
    if not sim_results:
        raise ValueError('Không có dữ liệu mô phỏng')
    rows = sorted((float(q), {int(k): float(v) for k, v in row.items()}) for q, row in sim_results.items())
    ks = sorted({k for _, row in rows for k in row})
    if not ks or any(not 0 <= q <= 1 or any(k < 0 or not math.isfinite(v) or not 0 <= v <= 1 for k,v in row.items()) for q,row in rows):
        raise ValueError('Dữ liệu xác suất không hợp lệ')
    fig, ax = plt.subplots(figsize=(10, 6))
    try:
        for k in ks:
            qs = [q for q,row in rows if k in row]
            sim = [row[k]*100 for q,row in rows if k in row]
            line, = ax.plot([q*100 for q in qs], sim, 'o-', label=f'Mô phỏng k={k}')
            ax.plot([q*100 for q in qs], [100*nakamoto_attacker_success_probability(q,k) for q in qs], '--', color=line.get_color(), label=f'Lý thuyết k={k}')
        ax.set(xlabel='Tỷ lệ sức mạnh kẻ tấn công q (%)', ylabel='Xác suất bắt kịp (%)', title='So sánh mô phỏng và lý thuyết Nakamoto', ylim=(-2,102))
        ax.grid(alpha=.25); ax.legend(ncol=2, fontsize=8); fig.tight_layout()
        path = Path(output_path)
        if output_path == '../evidence/chart_pow_vs_theory.png':
            path = Path(__file__).resolve().parents[1] / 'evidence/chart_pow_vs_theory.png'
        path.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(path, dpi=180)
        print(f'[Visualizer] Đã lưu biểu đồ: {path}')
    finally:
        plt.close(fig)
