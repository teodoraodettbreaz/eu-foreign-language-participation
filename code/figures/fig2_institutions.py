"""RQ3. Standardized course-rule groups and two robustness specifications."""

import matplotlib.pyplot as plt
import pandas as pd
from _style import (
    BUILD,
    COPPER,
    GRID,
    INPUT,
    MUTED,
    NAVY,
    TEAL,
    ZERO,
    footer,
    interval,
    panel,
    paper_style,
    range_axis,
    save,
)
from matplotlib.lines import Line2D

paper_style()
stats = pd.read_csv(INPUT / "estimates.csv").set_index("id")
ecdf = pd.read_csv(INPUT / "policy_ecdf.csv")
main = stats.loc["H2"]
course_groups = ["普教必修更长组", "其余组", "直接组间差"]
tones = [TEAL, COPPER, NAVY]
markers = ["o", "s", "D"]
fig = plt.figure(figsize=(7.2, 5.52))


def model_panel(ax, key, show_labels=True):
    range_axis(ax, (-5, 73), [0, 20, 40, 60])
    for i, (suffix, color, marker) in enumerate(zip(["_level1", "_level0", ""], tones, markers)):
        row = stats.loc[key + suffix]
        interval(ax, row, 2 - i, color=color, marker=marker)
        if not suffix:
            ax.axhspan(-0.37, 0.37, color=NAVY, alpha=0.065, lw=0, zorder=0)
    ax.set(ylim=(-0.59, 2.58))
    ax.set_yticks([2, 1, 0], course_groups if show_labels else [""] * 3)
    ax.set_xlabel("普职差距及组间差 (百分点)")


top = fig.add_gridspec(
    1, 2, left=0.186, right=0.963, top=0.830, bottom=0.520, wspace=0.51, width_ratios=[1.18, 1]
)
a = fig.add_subplot(top[0])
panel(
    fig,
    "a",
    "相同人均国内生产总值和学年分布下的差距",
    0.044,
    0.971,
    f"主分析  ·  N = {int(main.n)} 对  ·  {int(main.G)} 国",
)
model_panel(a, "H2")
a.text(
    0.01,
    1.047,
    f"直接组间差  原始 p = {main.p_raw:.4f}   霍尔姆校正 p 值 = {main.p_adj:.4f}",
    transform=a.transAxes,
    va="bottom",
    fontsize=6.7,
    color=MUTED,
)

b = fig.add_subplot(top[1])
panel(fig, "b", "原始配对差距的累积分布", 0.579, 0.971)
lines = []
for group, color, ls, name in [(1, TEAL, "-", "普教必修更长组"), (0, COPPER, "--", "其余组")]:
    rows = ecdf[ecdf.mandate.eq(group)]
    b.fill_between(rows.x, rows.flo, rows.fhi, step="post", color=color, alpha=0.115, lw=0)
    b.step(rows.x, rows.flo, where="post", lw=1, ls=ls, color=color)
    b.step(rows.x, rows.fhi, where="post", lw=1, ls=ls, color=color)
    first = rows.iloc[0]
    lines.append(
        Line2D(
            [],
            [],
            color=color,
            ls=ls,
            lw=1.35,
            label=f"{name}  {int(first.n)} 对／{int(first.G)} 国",
        )
    )
b.axvline(0, color=ZERO, lw=0.72, ls=(0, (2, 2)))
b.set(xlim=(-40, 100), ylim=(0, 103), xticks=[-40, 0, 40, 80, 100], yticks=[0, 25, 50, 75, 100])
b.grid(axis="y", color=GRID, lw=0.48)
b.set_xlabel("普职兼学差距 (百分点)")
b.set_ylabel("累积配对比例 (%)")
b.legend(
    handles=lines,
    loc="lower left",
    bbox_to_anchor=(0, 1.022),
    fontsize=6.55,
    handlelength=1.5,
    handletextpad=0.45,
    borderaxespad=0,
    labelspacing=0.23,
)

panel(
    fig,
    "c",
    "匹配与权重稳健性",
    0.044,
    0.416,
    f"主分析与核验合并  霍尔姆校正 p 值 = {main.p_bundle:.4f}",
)
lower = fig.add_gridspec(1, 2, left=0.186, right=0.963, top=0.292, bottom=0.124, wspace=0.24)
for i, key in enumerate(["H2_exact", "H2_country"]):
    ax = fig.add_subplot(lower[i])
    row = stats.loc[key]
    model_panel(ax, key, show_labels=i == 0)
    ax.text(
        0,
        1.062,
        f"{row.label}   N = {int(row.n)} 对／{int(row.G)} 国   p = {row.p_raw:.4f}",
        transform=ax.transAxes,
        fontsize=7,
        va="bottom",
        color=MUTED,
    )
footer(
    fig,
    [
        (0, "估计范围", TEAL, 3.1),
        (0.20, "逐项 95% 置信区间", MUTED, 0.8),
        (0.53, "累积分布带为可行包络", COPPER, None),
    ],
)
save(fig, "fig2_institutions", outdir=BUILD / "figures", dpi=600)
