"""RQ1–2. Coverage, GDP support, and diagnostics that delimit applicability."""

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from _style import (
    BUILD,
    COPPER,
    COUNTRY_NAMES,
    GRID,
    INPUT,
    MUTED,
    NAVY,
    TEAL,
    ZERO,
    interval,
    panel,
    paper_style,
    range_axis,
    save,
)
from matplotlib.patches import Patch, Rectangle
from matplotlib.ticker import FixedFormatter, FixedLocator

paper_style()
data = INPUT
coverage = pd.read_csv(data / "coverage_grid.csv").set_index("geo")
support = pd.read_csv(data / "income_support.csv").query("spec == 'main'")
app = pd.read_csv(data / "applicability.csv").set_index("spec")
deletions = app.loc[app.index.str.startswith("delete_")].sort_values("p_joint_x92")
fig = plt.figure(figsize=(7.2, 6.68))

panel(
    fig,
    "a",
    "候选国家与学年覆盖",
    0.045,
    0.974,
    f"{int((coverage == 'main').sum().sum())} 对纳入／{coverage.size} 对候选  ·  25 国",
)
a_grid = fig.add_gridspec(1, 1, left=0.121, right=0.519, top=0.897, bottom=0.504)
a = fig.add_subplot(a_grid[0])
keys = {
    "main": ("纳入", TEAL, None),
    "arithmetic": ("人数不相容", "#E3B995", "//"),
    "additional_conflict": ("其他统计冲突", "#D4CEDB", "..."),
    "definition_or_break": ("口径或断点", "#BAC9D7", "xx"),
    "different_time_unit": ("学年口径不同", "#F2EEE9", "\\\\"),
}
for y, vals in enumerate(coverage.itertuples(index=False, name=None)):
    for x, code in enumerate(vals):
        _, color, hatch = keys[code]
        a.add_patch(
            Rectangle(
                (x - 0.5, y - 0.5),
                1,
                1,
                facecolor=color,
                edgecolor="white" if code == "main" else "#F7F8F9",
                hatch=hatch,
                lw=0.49,
            )
        )
a.set(xlim=(-0.5, len(coverage.columns) - 0.5), ylim=(len(coverage) - 0.5, -0.5))
a.set_xticks(range(0, 11, 2), coverage.columns[::2])
a.set_yticks(range(len(coverage)), [COUNTRY_NAMES[code] for code in coverage.index], fontsize=5.95)
a.set_xlabel("学年结束年")
a.set_ylabel("国家")
a.tick_params(length=0, pad=2)
a.spines[["bottom", "left"]].set_visible(False)
handles = [
    Patch(
        facecolor=color,
        hatch=hatch,
        edgecolor="#F7F8F9",
        label=f"{label} {int((coverage == code).sum().sum())}",
    )
    for code, (label, color, hatch) in keys.items()
]
a.legend(
    handles=handles,
    loc="upper left",
    bbox_to_anchor=(-0.025, -0.172),
    ncol=3,
    handlelength=1.18,
    handletextpad=0.35,
    columnspacing=0.63,
    borderaxespad=0,
    labelspacing=0.44,
    fontsize=6.2,
)

panel(fig, "b", "各学年人均国内生产总值的样本范围", 0.564, 0.974, "主分析样本的年内最小值与最大值")
b_grid = fig.add_gridspec(1, 1, left=0.621, right=0.957, top=0.894, bottom=0.504)
b = fig.add_subplot(b_grid[0])
range_axis(b, (30, 290), [50, 75, 100, 150, 200, 250], zero=False)
b.axvspan(75, 100, color=TEAL, alpha=0.12, lw=0)
b.vlines([75, 100], 2013.5, 2024.5, color=TEAL, ls=(0, (3, 2)), lw=0.8)
for row in support.itertuples():
    b.hlines(row.time, row.min * 100, row.max * 100, color=NAVY, lw=1.28)
    b.plot([row.min * 100, row.max * 100], [row.time, row.time], "o", ms=2.5, color=NAVY, alpha=0.9)
b.set_ylim(2024.64, 2013.4)
b.set_yticks(support.time)
b.set_xlabel("人均国内生产总值相对欧盟均值 (%)")

panel(fig, "c", "样本和口径诊断", 0.045, 0.375, "95% 置信区间（未校正）")
c_grid = fig.add_gridspec(1, 1, left=0.235, right=0.519, top=0.291, bottom=0.129)
c = fig.add_subplot(c_grid[0])
range_axis(c, (-33, 39), [-20, 0, 20])
c.axvline(-20, color=COPPER, ls=(0, (4, 2)), lw=0.87)
c_labels = []
for i, (spec, label) in enumerate(
    [
        ("main", "主分析"),
        ("original_E_and_counts", "原门数界"),
        ("relax_notes", "放宽口径"),
        ("balanced_max", "平衡样本"),
    ]
):
    row = app.loc[spec].rename({"outer95_lo": "ci95_lo", "outer95_hi": "ci95_hi"})
    interval(c, row, 3 - i, TEAL if i == 0 else NAVY, scale=0.89)
    c_labels.append(f"{label}  {int(row.n)} 对／{int(row.G)} 国")
c.set_ylim(-0.62, 3.63)
c.set_yticks([3, 2, 1, 0], c_labels)
c.set_xlabel("差距变化 (百分点)")

panel(
    fig,
    "d",
    "删一国后的联合检验",
    0.564,
    0.375,
    f"N = {int(deletions.n.min())}–{int(deletions.n.max())} 对  ·  每次保留 21 国",
)
d_grid = fig.add_gridspec(1, 1, left=0.632, right=0.947, top=0.291, bottom=0.129)
d = fig.add_subplot(d_grid[0])
ranks = np.arange(1, len(deletions) + 1)
as_flag = deletions.p_joint_x92.gt(0.10).to_numpy()
d.set_yscale("log")
d.axhline(0.10, color=COPPER, ls=(0, (4, 2)), lw=0.95)
d.axhline(app.loc["main", "p_joint_x92"], color=ZERO, ls=(0, (2, 2)), lw=0.85)
d.vlines(ranks, 0.004, deletions.p_joint_x92, color=GRID, lw=0.65)
d.scatter(ranks[~as_flag], deletions.p_joint_x92[~as_flag], s=11, color=NAVY, marker="o", zorder=3)
d.scatter(ranks[as_flag], deletions.p_joint_x92[as_flag], s=20, color=COPPER, marker="D", zorder=3)
d.set(xlim=(0.05, 22.95), ylim=(0.004, 0.235), xticks=[1, 5, 10, 15, 22])
d.yaxis.set_major_locator(FixedLocator([0.005, 0.01, 0.02, 0.05, 0.1, 0.2]))
d.yaxis.set_major_formatter(FixedFormatter(["0.005", "0.01", "0.02", "0.05", "0.10", "0.20"]))
d.grid(axis="y", color=GRID, lw=0.45, zorder=0)
d.set_xlabel("删国后按联合 p 排序")
d.set_ylabel("联合 p（按 92 倍缩放）")
focus = ["LU", "FI", "BG"]
shares = "  ·  ".join(
    f"{COUNTRY_NAMES[code]} {100 * app.loc['delete_' + code, 'removed_leverage']:.1f}%"
    for code in focus
)
fig.text(
    0.595,
    0.027,
    f"所删国家的人均国内生产总值年内变异占比\n{shares}",
    color=MUTED,
    va="bottom",
    fontsize=6.55,
)
save(fig, "figS1_income_diagnostics", outdir=BUILD / "figures", dpi=600)
