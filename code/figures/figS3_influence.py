"""RQ3–4. Common GDP support and all leave-country-out estimates."""

import matplotlib.pyplot as plt
import pandas as pd
from _style import (
    BUILD,
    COPPER,
    COUNTRY_NAMES,
    INPUT,
    MUTED,
    NAVY,
    TEAL,
    footer,
    interval,
    panel,
    paper_style,
    range_axis,
    save,
)

paper_style()
stats = pd.read_csv(INPUT / "estimates.csv").set_index("id")
deletions = pd.read_csv(INPUT / "leave_country_out.csv")
fig = plt.figure(figsize=(7.2, 6.66))
common = (-12, 71)
ticks = [-10, 0, 20, 40, 60]

panel(fig, "a", "两课程组的人均国内生产总值可比范围", 0.045, 0.970)
top = fig.add_gridspec(1, 1, left=0.233, right=0.959, top=0.904, bottom=0.755)
a = fig.add_subplot(top[0])
range_axis(a, common, ticks)
labels = []
for i, (key, label) in enumerate(
    [("H2", "主分析"), ("overlap_mandate", "同学年共同支持"), ("close_mandate", "同学年近邻样本")]
):
    row = stats.loc[key]
    labels.append(f"{label}  {int(row.n)} 对／{int(row.G)} 国")
    interval(a, row, 2 - i, TEAL if i == 0 else NAVY, marker="D" if i == 0 else None)
a.set(ylim=(-0.59, 2.59))
a.set_yticks([2, 1, 0], labels)
a.set_xlabel("直接课程组间差 (百分点)")

lower = fig.add_gridspec(
    1, 2, left=0.101, right=0.958, top=0.602, bottom=0.116, wspace=0.25, width_ratios=[1, 1.025]
)
for i, (key, tag, title, color, x) in enumerate(
    [
        ("H2", "b", "留一国家 · 直接课程组间差", TEAL, 0.045),
        ("H3", "c", "留一国家 · 直接贡献差", COPPER, 0.546),
    ]
):
    frame = deletions.query("hypothesis == @key").sort_values("lo", ascending=False)
    base = stats.loc[key]
    panel(
        fig,
        tag,
        title,
        x,
        0.684,
        f"全样本 N = {int(base.n)} 对／{int(base.G)} 国  ·  删国后 {int(frame.n.min())}–{int(frame.n.max())} 对",
    )
    ax = fig.add_subplot(lower[i])
    range_axis(ax, common, ticks)
    ax.axvspan(base.lo, base.hi, color=color, alpha=0.115, lw=0)
    for y, (_, row) in enumerate(frame.iterrows()):
        crosses_zero = row.ci95_lo <= 0 <= row.ci95_hi
        interval(
            ax,
            row,
            y,
            color=NAVY if crosses_zero else color,
            marker="D" if crosses_zero else None,
            scale=0.76 if crosses_zero else 0.68,
        )
    ax.set_yticks(range(len(frame)), [COUNTRY_NAMES[code] for code in frame.deleted], fontsize=6.1)
    ax.set_ylim(len(frame) - 0.45, -0.65)
    ax.set_xlabel("删国后估计 (百分点)")
footer(
    fig,
    [
        (0, "估计范围", TEAL, 3),
        (0.20, "逐项 95% 置信区间", MUTED, 0.82),
        (0.53, "背景带为全样本估计范围", "#BDD0D1", 4.2),
        (0.79, "菱形行区间跨零", NAVY, None),
    ],
    y=0.022,
)
save(fig, "figS3_influence", outdir=BUILD / "figures", dpi=600)
