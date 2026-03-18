#!/usr/bin/env python3
import argparse
import os
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable
from matplotlib.collections import LineCollection

def read_klabels(filename):
    """读取KLABELS文件"""
    labels = []
    try:
        with open(filename, 'r') as f:
            next(f)
            for line in f:
                line = line.strip()
                if not line: break
                parts = line.split()
                if len(parts) >= 2:
                    labels.append((parts[0], float(parts[-1])))
    except FileNotFoundError:
        print(f"Warning: {filename} not found")
    return labels

def read_pband(filename):
    """解析PBAND.dat文件"""
    bands_data = []
    current_band = []
    
    with open(filename, 'r') as f:
        for line in f:
            if line.startswith('# Band-Index'):
                if current_band:
                    bands_data.append(np.array(current_band))
                current_band = []
            elif not line.startswith('#'):
                parts = list(map(float, line.strip().split()))
                if len(parts) >= 11:
                    current_band.append(parts)
    return bands_data

def plot_fatband(args):
    # 自动生成文件名和标题
    base_name = os.path.splitext(os.path.basename(args.input))[0]
    output_file = f"{base_name}.png" if not args.output else args.output
    title = base_name.replace("_", " ") if not args.title else args.title

    # 读取数据
    bands_data = read_pband(args.input)
    k_labels = read_klabels("KLABELS") if args.klabels else []

    # 收集所有权重值
    all_weights = np.concatenate([b[:, args.orbital+2] for b in bands_data])
    max_weight = all_weights.max() if all_weights.size > 0 else 1.0
    min_weight = all_weights.min() if all_weights.size > 0 else 0.0

    # 创建画布和颜色映射
    fig, ax = plt.subplots(figsize=(5, 4))
    cmap = plt.cm.viridis
#    norm = Normalize(vmin=min_weight, vmax=max_weight)
    norm = Normalize(vmin=0, vmax=0.5, clip=True)

    # 增强点大小对比参数
    size_power = 100  # 非线性缩放指数
    base_size = args.scale * 1.0  # 基础大小倍增

    # 绘制能带
    for band in bands_data:
        if band.shape[0] < 2: continue
        
        x = band[:, 0]
        y = band[:, 1]
        weights = band[:, args.orbital+2]
        
        # 应用权重筛选
        mask = weights >= args.cutoff
        x_filt = x[mask]
        y_filt = y[mask]
        weights_filt = weights[mask]
        
        # 非线性大小计算 (增强对比)
        sizes = base_size * (weights_filt - min_weight)/(max_weight - min_weight)  ** (1/size_power)
        # sizes = 10000 * ( weights_filt  ) ** 3

        # 绘制线段
        points = np.array([x, y]).T.reshape(-1, 1, 2)
        segments = np.concatenate([points[:-1], points[1:]], axis=1)
        lc = LineCollection(segments, linewidths=1.0, colors='black')
        ax.add_collection(lc)
        
        # 绘制筛选后的点
        if len(x_filt) > 0:
            sc = ax.scatter(x_filt, y_filt, s=sizes, c=weights_filt, 
                           cmap=cmap, norm=norm, alpha=1.0, 
                           edgecolors='none', zorder=3)

    # 添加cutoff标注
#    cutoff_text = f"Weight cutoff: {args.cutoff:.2f}"
#    ax.text(0.98, 0.02, cutoff_text, transform=ax.transAxes,
#           ha='right', va='bottom', fontsize=10, 
#           bbox=dict(facecolor='white', alpha=0.8))

    ax.axhline(0, color='gray', linestyle='--', linewidth=1.5)

    # 添加其他元素
    if k_labels:
        for label, kpos in k_labels:
            ax.axvline(kpos, color='gray', ls='--', lw=1)
            ax.text(kpos, args.y_range[0]-0.05*(args.y_range[1]-args.y_range[0]),
                   label, ha='center', va='top', fontsize=16)

    # 添加colorbar
    sm = ScalarMappable(cmap=cmap, norm=norm)
    sm.set_array([])
    cbar = plt.colorbar(sm, ax=ax, pad=0.02)
    cbar.ax.tick_params(labelsize=16)
    # cbar.set_label("Projection Weight", fontsize=12)

    # 设置坐标轴
    ax.set_xlim(0, max(b[:,0].max() for b in bands_data))
    ax.set_ylim(args.y_range[0], args.y_range[1])
    # ax.set_ylabel("E-Ef (eV)", fontsize=12)
    # ax.set_title(title, fontsize=14, pad=20)

    ax.set_xticks([])
    ax.set_xticklabels([])
    ax.tick_params(axis='y', labelsize=16)
    
    plt.tight_layout()
    plt.savefig(output_file, dpi=300) #, bbox_inches='tight')
    print(f"Plot saved to {output_file}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Enhanced Fat Band Plotter")
    parser.add_argument("-i", "--input", required=True, help="Input filename")
    parser.add_argument("-o", "--output", help="Output filename")
    parser.add_argument("-t", "--title", help="Custom title")
    parser.add_argument("-y", "--y_range", nargs=2, type=float, default=[-5,5],
                      metavar=("YMIN","YMAX"), help="Energy range")
    parser.add_argument("--scale", type=float, default=100,
                      help="Base size multiplier")
    parser.add_argument("--cutoff", type=float, default=0,
                      help="Minimum weight to display (default: 0)")
    parser.add_argument("--orbital", type=int, default=9,
                      help="Orbital index (0-9)")
    parser.add_argument("--no-klabels", action="store_false", dest="klabels",
                      help="Disable k-labels")
    parser.set_defaults(klabels=True)
    
    args = parser.parse_args()
    
    if args.y_range[0] >= args.y_range[1]:
        raise ValueError("Invalid y-range: YMIN must be less than YMAX")
    
    plot_fatband(args)


