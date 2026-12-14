"""Apply the Icarus preset and a shared Chinese typesetting layer."""

import os
from pathlib import Path
from subprocess import check_output

import matplotlib as mpl
from common import BUILD, ROOT
from matplotlib.font_manager import FontProperties, findfont, fontManager
from matplotlib.ticker import NullLocator

INPUT = BUILD / "stats" if os.environ.get("FROM_STATS") == "1" else ROOT / "results"


def save(fig, name, outdir, dpi):
    outdir.mkdir(exist_ok=True, parents=True)
    for ext in ("pdf", "png", "svg"):
        fig.savefig(outdir / f"{name}.{ext}", dpi=dpi)
    print(name, outdir)


INK = "#202B34"
MUTED = "#4D5E68"
GRID = "#DFE5E8"
ZERO = "#6D7B83"
TEAL = "#116B70"
COPPER = "#A34220"
NAVY = "#36537C"
PLUM = "#743F65"
TEAL_PALE = "#DDEDEE"
GREY_PALE = "#EFF2F3"
TEAL_MED = "#8AB5B8"
SLATE = "#647984"

INCOME_SPEC_LABELS = {
    "preterm3": "三年几何均值",
    "estat_pps": "购买力标准口径",
    "H1a_wdi": "世界银行口径",
    "H1b_pre3": "三年几何均值",
}

COUNTRY_NAMES = {
    "AT": "奥地利",
    "BE": "比利时",
    "BG": "保加利亚",
    "CY": "塞浦路斯",
    "CZ": "捷克",
    "DE": "德国",
    "DK": "丹麦",
    "EE": "爱沙尼亚",
    "EL": "希腊",
    "ES": "西班牙",
    "FI": "芬兰",
    "FR": "法国",
    "HR": "克罗地亚",
    "HU": "匈牙利",
    "IT": "意大利",
    "LT": "立陶宛",
    "LU": "卢森堡",
    "LV": "拉脱维亚",
    "NL": "荷兰",
    "PL": "波兰",
    "PT": "葡萄牙",
    "RO": "罗马尼亚",
    "SE": "瑞典",
    "SI": "斯洛文尼亚",
    "SK": "斯洛伐克",
}


def paper_style():
    mpl.style.use(str(Path(__file__).with_name("paperfig.mplstyle")))
    font_path = os.environ.get("FIGURE_CHINESE_FONT")
    if font_path:
        fontManager.addfont(font_path)
        family = FontProperties(fname=font_path).get_name()
    else:
        family = "Noto Sans SC"
        try:
            findfont(FontProperties(family=family), fallback_to_default=False)
        except ValueError:
            for weight in ("regular", "bold"):
                match = check_output(
                    ["fc-match", "-f", "%{file}", f"{family}:style={weight}"], text=True
                )
                if FontProperties(fname=match).get_name() == family:
                    fontManager.addfont(match)
            findfont(FontProperties(family=family), fallback_to_default=False)
    mpl.rcParams.update(
        {
            "font.family": [family],
            "font.size": 8,
            "font.weight": "normal",
            "text.color": INK,
            "axes.labelcolor": INK,
            "axes.edgecolor": ZERO,
            "axes.labelsize": 7.7,
            "axes.labelpad": 4.5,
            "axes.linewidth": 0.6,
            "axes.grid": False,
            "axes.unicode_minus": True,
            "legend.fontsize": 7,
            "legend.frameon": False,
            "xtick.labelsize": 7,
            "ytick.labelsize": 7,
            "xtick.color": MUTED,
            "ytick.color": MUTED,
            "xtick.direction": "out",
            "ytick.direction": "out",
            "xtick.major.size": 2.3,
            "ytick.major.size": 2.3,
            "xtick.minor.visible": False,
            "ytick.minor.visible": False,
            "savefig.bbox": None,
            "svg.hashsalt": "school-language-figures",
            "pdf.compression": 9,
        }
    )


def panel(fig, label, title, x, y, note=None):
    fig.text(x, y, label, fontsize=11, weight="bold", va="top")
    fig.text(x + 0.030, y, title, fontsize=9.6, weight="bold", va="top")
    if note:
        fig.text(x + 0.030, y - 0.037, note, fontsize=7, color=MUTED, va="top")


def range_axis(ax, xlim, ticks, *, zero=True):
    ax.set_xlim(*xlim)
    ax.set_xticks(ticks)
    ax.xaxis.set_minor_locator(NullLocator())
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0, pad=4)
    ax.grid(axis="x", color=GRID, lw=0.5, alpha=0.8)
    if zero:
        ax.axvline(0, color=ZERO, lw=0.85, ls=(0, (2.4, 2.3)), zorder=1)


def interval(ax, row, y, color=TEAL, *, marker=None, level=95, nested=False, scale=1):
    low, high = row[f"ci{level}_lo"], row[f"ci{level}_hi"]
    axis_low, axis_high = ax.get_xlim()
    if not axis_low <= low <= row.lo <= row.hi <= high <= axis_high:
        raise ValueError(f"Interval outside panel limits or out of order: {low}, {high}")
    if nested and not low <= row.ci90_lo <= row.lo <= row.hi <= row.ci90_hi <= high:
        raise ValueError("The 90% interval must nest inside the 95% interval")
    ax.hlines(y, low, high, color=color, lw=0.83 * scale, alpha=0.76, zorder=3)
    ax.plot([low, high], [y, y], "|", color=color, ms=4.3 * scale, mew=0.77, zorder=3)
    if nested:
        ax.hlines(y, row.ci90_lo, row.ci90_hi, color=color, alpha=0.47, lw=3.6 * scale, zorder=3)
    ax.hlines(y, row.lo, row.hi, color=color, lw=3.2 * scale, zorder=4, capstyle="round")
    if marker:
        ax.plot(
            [row.lo, row.hi],
            [y, y],
            ls="",
            marker=marker,
            color=color,
            ms=3.5 * scale,
            mec="white",
            mew=0.35,
            zorder=5,
        )


def footer(fig, entries, *, y=0.025):
    """Draw compact range encodings in an independent GridSpec footer."""
    gs = fig.add_gridspec(1, 1, left=0.052, right=0.98, bottom=y, top=y + 0.032)
    ax = fig.add_subplot(gs[0], xlim=(0, 1), ylim=(0, 1))
    ax.set_axis_off()
    for x, label, color, lw in entries:
        if lw is not None:
            ax.plot([x, x + 0.033], [0.52, 0.52], color=color, lw=lw, solid_capstyle="round")
        ax.text(
            x + (0.044 if lw is not None else 0), 0.52, label, va="center", fontsize=7, color=MUTED
        )
