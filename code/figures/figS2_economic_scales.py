"""RQ1–3. Formal slope rescaling and supplementary equivalence targets."""

import matplotlib.pyplot as plt
import pandas as pd
from _style import (
    BUILD,
    COPPER,
    INCOME_SPEC_LABELS,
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
from matplotlib.ticker import FuncFormatter

paper_style()
stats = pd.read_csv(INPUT / "estimates.csv").set_index("id")
fig = plt.figure(figsize=(7.2, 5.34))
specs = ["main", "preterm3", "equal_country", "estat_pps"]
base = stats.loc["step10_main"]
panel(
    fig,
    "a",
    "原模型中人均国内生产总值高 10% 对应的变化",
    0.045,
    0.961,
    f"N = {int(base.n)} 对／{int(base.G)} 国  ·  95% 同时置信区间",
)
top = fig.add_gridspec(1, 1, left=0.187, right=0.956, top=0.844, bottom=0.539)
a = fig.add_subplot(top[0])
range_axis(a, (-9, 10), [-8, -4, 0, 4, 8])
labels = []
for i, spec in enumerate(specs):
    row = stats.loc[f"step10_{spec}"]
    labels.append(INCOME_SPEC_LABELS.get(spec, row.label))
    interval(a, row, 3 - i, TEAL if i == 0 else NAVY, marker="o" if i == 0 else None)
a.set_yticks([3, 2, 1, 0], labels)
a.set_ylim(-0.62, 3.62)
a.set_xlabel("普职差距变化 (百分点)")

lower = fig.add_gridspec(
    1, 2, left=0.187, right=0.956, top=0.335, bottom=0.144, wspace=0.53, width_ratios=[1.02, 1]
)
for i, (tag, title, keys, x) in enumerate(
    [
        (
            "b",
            "同一国家人均国内生产总值高 2.66%",
            ["H1a", "H1a_wdi", "H1a_country", "H1a_no_break"],
            0.045,
        ),
        ("c", "同类课程制度下人均国内生产总值高 10%", ["H1b", "H1b_pre3", "H1b_country"], 0.552),
    ]
):
    ax = fig.add_subplot(lower[i])
    base = stats.loc[keys[0]]
    detail = f"主设定 N = {int(base.n)} 对／{int(base.G)} 国"
    panel(fig, tag, title, x, 0.435, detail)
    range_axis(ax, (-5.9, 5.9), [-5, -2.5, 0, 2.5, 5])
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:g}".replace("-", "−")))
    ax.axvspan(-5, 5, color=TEAL, alpha=0.072, lw=0)
    ax.axvline(-5, color=COPPER, lw=0.86, ls=(0, (3.5, 2)))
    ax.axvline(5, color=COPPER, lw=0.86, ls=(0, (3.5, 2)))
    labels = []
    for j, key in enumerate(keys):
        row = stats.loc[key]
        label = "主设定" if j == 0 else INCOME_SPEC_LABELS.get(key, row.label)
        if row.n != base.n:
            label += f"\n{int(row.n)} 对／{int(row.G)} 国"
        labels.append(label)
        interval(
            ax,
            row,
            len(keys) - 1 - j,
            TEAL if j == 0 else NAVY,
            level=90,
            marker="o" if j == 0 else None,
        )
    ax.set_yticks(list(reversed(range(len(keys)))), labels)
    ax.set_ylim(-0.55, len(keys) - 0.45)
    ax.set_xlabel("普职差距变化 (百分点)")
footer(
    fig,
    [
        (0, "估计范围", TEAL, 3),
        (0.20, "面板 b、c 的逐项 90% 置信区间", MUTED, 0.82),
        (0.62, "双侧等价界值 ±5", COPPER, 0.9),
    ],
    y=0.029,
)
save(fig, "figS2_economic_scales", outdir=BUILD / "figures", dpi=600)
