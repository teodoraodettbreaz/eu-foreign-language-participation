"""Family size fixed at 80 scalar contrasts and 12 conjunctions."""

from scipy.stats import t

K = 92


def p_at(row, b):
    l, u, s1, s2, df = (row.lo, row.hi, row.se_lo, row.se_hi, row.G - 1)
    if l > b:
        return min(1.0, 2 * t.sf((l - b) / s1, df))
    if u < b:
        return min(1.0, 2 * t.cdf((u - b) / s2, df))
    return 1.0
