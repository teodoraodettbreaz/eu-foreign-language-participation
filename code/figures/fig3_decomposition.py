"""RQ4. Stage shares, symmetric contributions, and two robustness families."""

import matplotlib.pyplot as plt
import pandas as pd
from _style import (
    BUILD,
    COPPER,
    INPUT,
    MUTED,
    NAVY,
    PLUM,
    TEAL,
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
main = stats.loc["H3"]
fig = plt.figure(figsize=(7.2, 6.38))
common = (-10, 57)
ticks = [-10, 0, 20, 40]
colors = [COPPER, TEAL, NAVY]
marks = ["s", "o", "D"]

a_grid = fig.add_gridspec(1, 1, left=0.176, right=0.444, bottom=0.548, top=0.860)
a = fig.add_subplot(a_grid[0])
panel(
    fig,
    "a",
    "普职学生的两类修读比例",
    0.044,
    0.968,
    f"主分析  ·  N = {int(main.n)} 对  ·  {int(main.G)} 国",
)
range_axis(a, (0, 102), [0, 25, 50, 75, 100], zero=False)
for line, prefix in [(1, "english"), (0, "conditional")]:
    for suffix, off, color, marker in [("g", 0.15, TEAL, "o"), ("v", -0.15, COPPER, "s")]:
        interval(a, stats.loc[f"{prefix}_{suffix}"], line + off, color=color, marker=marker)
a.axhline(0.5, lw=0.5, color="#D6DEE1")
a.set_yticks([1, 0], ["英语修读率", "英语学习者\n兼学率"])
a.set_ylim(-0.45, 1.68)
a.set_xlabel("修读比例 (%)")
a.legend(
    handles=[
        Line2D([], [], color=TEAL, marker="o", lw=1.35, ms=4, label="普教"),
        Line2D([], [], color=COPPER, marker="s", lw=1.35, ms=4, label="职教"),
    ],
    loc="upper left",
    bbox_to_anchor=(0, 1.026),
    ncol=2,
    handlelength=1.35,
    handletextpad=0.45,
    columnspacing=1.20,
)

b_grid = fig.add_gridspec(1, 1, left=0.650, right=0.964, bottom=0.548, top=0.860)
b = fig.add_subplot(b_grid[0])
panel(
    fig,
    "b",
    "对称分解及直接贡献差",
    0.510,
    0.968,
    f"直接贡献差  霍尔姆校正 p 值 = {main.p_adj:.4f}",
)
range_axis(b, common, ticks)
for i, (key, color, marker) in enumerate(
    zip(["coverage", "joint_stage", "H3", "gap"], colors + [PLUM], marks + ["^"])
):
    interval(b, stats.loc[key], 3 - i, color=color, marker=marker)
b.axhspan(0.63, 1.37, lw=0, color=NAVY, alpha=0.065, zorder=0)
b.set_yticks([3, 2, 1, 0], ["英语覆盖贡献", "条件兼学贡献", "直接贡献差", "总普职差距"])
b.set_ylim(-0.55, 3.62)
b.set_xlabel("贡献及差距 (百分点)")

lower = fig.add_gridspec(
    1, 2, left=0.178, right=0.966, bottom=0.133, top=0.394, wspace=0.50, width_ratios=[1.18, 1]
)
c = fig.add_subplot(lower[0])
panel(fig, "c", "权重与替换顺序", 0.044, 0.460, f"N = {int(main.n)} 对  ·  {int(main.G)} 国")
range_axis(c, common, ticks)
group_specs = [
    ("各国等权", ("coverage_country", "joint_stage_country", "H3_country")),
    ("先换英语修读率", ("coverage_first", "joint_second", "excess_E_first")),
    ("先换条件兼学率", ("coverage_second", "joint_first", "excess_Q_first")),
]
for i, (_, keys) in enumerate(group_specs):
    y = 2 - i
    if i != 2:
        c.axhline(y - 0.5, color="#D6DEE1", lw=0.55)
    for key, color, mark, dy in zip(keys, colors, marks, [0.24, 0, -0.24]):
        interval(c, stats.loc[key], y + dy, color=color, marker=mark, scale=0.79)
c.set_yticks([2, 1, 0], [group for group, _ in group_specs])
c.set_ylim(-0.48, 2.47)
c.set_xlabel("贡献及直接差 (百分点)")
c.legend(
    handles=[
        Line2D([], [], color=co, marker=mark, lw=1.4, ms=3.6, label=label)
        for co, mark, label in zip(colors, marks, ["覆盖贡献", "兼学贡献", "直接差"])
    ],
    loc="upper left",
    bbox_to_anchor=(-0.02, -0.224),
    ncol=3,
    handlelength=1.32,
    columnspacing=0.9,
    handletextpad=0.35,
    borderaxespad=0,
)

d = fig.add_subplot(lower[1])
adj = stats.loc["fine_excess"]
panel(
    fig,
    "d",
    "统一职教专业构成",
    0.584,
    0.460,
    f"N = {int(adj.n)} 对／{int(adj.G)} 国  ·  调整后 p = {adj.p_raw:.4f}",
)
range_axis(d, common, ticks)
for i, key in enumerate(["fine_excess_raw", "fine_excess", "fine_excess_shift"]):
    row = stats.loc[key]
    interval(d, row, 2 - i, color=PLUM if i == 1 else NAVY, marker="D", nested=True)
d.set_yticks([2, 1, 0], ["调整前", "调整后", "直接变化"])
d.set_ylim(-0.48, 2.47)
d.set_xlabel("贡献差及直接变化 (百分点)")
footer(
    fig,
    [
        (0, "估计范围", TEAL, 3.1),
        (0.20, "逐项 95% 置信区间", MUTED, 0.82),
        (0.50, "面板 d 的 90% 置信区间", "#B69BAE", 3.6),
    ],
    y=0.014,
)
save(fig, "fig3_decomposition", outdir=BUILD / "figures", dpi=600)
