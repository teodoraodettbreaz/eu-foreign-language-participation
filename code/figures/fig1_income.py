"""RQ1–2. GDP targets, direct contrast, and paired endpoint robustness."""

import matplotlib.pyplot as plt
import pandas as pd
from _style import (
    BUILD,
    COPPER,
    GRID,
    INCOME_SPEC_LABELS,
    INPUT,
    MUTED,
    NAVY,
    TEAL,
    TEAL_MED,
    TEAL_PALE,
    ZERO,
    footer,
    interval,
    panel,
    paper_style,
    range_axis,
    save,
)
from matplotlib.patches import Patch

paper_style()
data = INPUT
stats = pd.read_csv(data / "estimates.csv").set_index("id")
fit = pd.read_csv(data / "gdp_envelope.csv")
specs = ["main", "preterm3", "equal_country", "estat_pps"]
labels = [INCOME_SPEC_LABELS.get(spec, stats.loc[f"difference_{spec}", "label"]) for spec in specs]
main = stats.loc["difference_main"]
sample = f"N = {int(main.n)} 对  ·  {int(main.G)} 国"
fig = plt.figure(figsize=(7.20, 5.62))

a_grid = fig.add_gridspec(1, 1, left=0.104, right=0.451, bottom=0.551, top=0.862)
a = fig.add_subplot(a_grid[0])
panel(fig, "a", "经济区间内的普职差距", 0.044, 0.972, f"主分析  ·  {sample}")
a.fill_between(fit.gdp_percent, fit.ci95_lo, fit.ci95_hi, color=TEAL_PALE, lw=0)
a.plot(fit.gdp_percent, fit.ci95_lo, color=TEAL_MED, lw=0.78)
a.plot(fit.gdp_percent, fit.ci95_hi, color=TEAL_MED, lw=0.78)
a.fill_between(fit.gdp_percent, fit.lo, fit.hi, color=TEAL, alpha=0.85, lw=0)
a.plot(fit.gdp_percent, fit.lo, color=TEAL, lw=0.8)
a.plot(fit.gdp_percent, fit.hi, color=TEAL, lw=0.8)
for i in (0, -1):
    point = fit.iloc[i]
    a.vlines(point.gdp_percent, point.ci95_lo, point.ci95_hi, color=TEAL, lw=0.7, zorder=4)
    a.plot(
        [point.gdp_percent] * 2,
        [point.lo, point.hi],
        "o",
        ms=3.1,
        color=TEAL,
        mfc="white",
        mew=0.75,
        zorder=5,
    )
a.axhline(0, color=ZERO, lw=0.8, ls=(0, (3, 2)))
a.set(
    xlim=(73.5, 101.5), ylim=(-2, 82), xticks=[75, 80, 85, 90, 95, 100], yticks=[0, 20, 40, 60, 80]
)
a.set_xlabel("人均国内生产总值相对欧盟均值 (%)")
a.set_ylabel("拟合普职差距 (百分点)")
a.grid(axis="y", color=GRID, lw=0.55, zorder=0)
a.legend(
    handles=[
        Patch(facecolor=TEAL, label="估计范围"),
        Patch(facecolor=TEAL_PALE, edgecolor=TEAL_MED, label="95% 同时置信带"),
    ],
    loc="upper center",
    bbox_to_anchor=(0.53, 1.025),
    ncol=2,
    columnspacing=1,
    handlelength=1.08,
    handletextpad=0.45,
)

b_grid = fig.add_gridspec(1, 1, left=0.653, right=0.909, bottom=0.551, top=0.845)
b = fig.add_subplot(b_grid[0])
panel(fig, "b", "拟合差距变化", 0.513, 0.972, "欧盟均值 100% 减 75%")
range_axis(b, (-25, 28), [-20, -10, 0, 10, 20])
b.axvspan(-25, -20, color=COPPER, alpha=0.09, lw=0)
b.axvline(-20, color=COPPER, lw=0.9, ls=(0, (4, 2)))
b.axvline(20, color=ZERO, lw=0.72, ls=(0, (4, 2)))
for i, key in enumerate(specs):
    row = stats.loc["difference_" + key]
    interval(b, row, 3 - i, color=TEAL if i == 0 else NAVY, marker="o" if i == 0 else None)
    b.text(
        1.043,
        3 - i,
        f"{row.p_adj:.4f}",
        ha="left",
        va="center",
        transform=b.get_yaxis_transform(),
        fontsize=6.8,
        color=MUTED,
    )
b.text(
    1.13,
    1.033,
    "对 −20\n校正 p",
    transform=b.transAxes,
    ha="center",
    va="bottom",
    fontsize=6.55,
    color=MUTED,
)
b.set_yticks([3, 2, 1, 0], labels)
b.set_ylim(-0.62, 3.75)
b.set_xlabel("差距变化 (百分点)")

lower = fig.add_gridspec(1, 2, left=0.195, right=0.957, top=0.350, bottom=0.127, wspace=0.23)
panel(fig, "c", "两端差距的稳健性", 0.044, 0.432)
for i, (code, target, color, marker) in enumerate(
    [("at75", "欧盟均值的 75%", TEAL, "o"), ("at100", "欧盟均值的 100%", COPPER, "s")]
):
    ax = fig.add_subplot(lower[i])
    range_axis(ax, (0, 71), [0, 20, 40, 60])
    ax.axhspan(2.65, 3.35, color=color, alpha=0.065, lw=0, zorder=0)
    for j, key in enumerate(specs):
        interval(ax, stats.loc[f"{code}_{key}"], 3 - j, color, marker=marker)
    ax.set_ylim(-0.62, 3.62)
    ax.set_yticks([3, 2, 1, 0], labels if i == 0 else [""] * 4)
    ax.text(0.02, 1.055, target, transform=ax.transAxes, va="bottom", weight="bold", fontsize=7.8)
    ax.set_xlabel("拟合普职差距 (百分点)")
footer(
    fig,
    [
        (0, "估计范围", TEAL, 3.1),
        (0.20, "95% 同时置信区间", MUTED, 0.8),
        (0.51, "邦费罗尼校正（92 项）", NAVY, None),
    ],
)
save(fig, "fig1_income", outdir=BUILD / "figures", dpi=600)
