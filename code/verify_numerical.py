"""Independent LP audit on processed counts in tenths of a pupil."""

import numpy as np
import pandas as pd
from common import DATA, KEY, OUT, panel, save
from scipy import sparse
from scipy.optimize import linprog


def solve_lp(data, totals, eng):
    # Variables are numbers of single-language and multilingual learners in each named column,
    # plus a pooled residual of non-specified language registrations. No formula for h is used.
    n = len(totals)
    s, m, den, tot, cols = map(np.array, zip(*totals))
    K = cols.shape[1]
    assert n == 2 * len(data)
    I = sparse.eye(K, format="csr")
    ones = np.ones((1, K))
    block = sparse.vstack([sparse.hstack([I, I]), sparse.csr_matrix(np.hstack([ones, ones * 0]))])
    A = sparse.kron(sparse.eye(n), block, format="csr")
    b = np.column_stack([cols, s]).ravel()
    cap = np.tile(m[:, None], (1, K))
    cap[:, -1] = cols[:, -1]
    ub = np.column_stack([cols, cap]).ravel()
    bounds = np.column_stack([np.zeros_like(ub), ub])
    # Verify raw cohort mass at each feasible solution. Each named language can appear at most M
    # times among multi-language pupils, and T-S can give each one at least two different languages.
    assert np.all(tot - s >= 2 * m)

    def extremes(weights):
        v = np.zeros((n, 2 * K))
        v[:, K + eng] = 100 * np.column_stack([weights, -weights]).ravel() / den
        results = []
        for sig in [1, -1]:
            sol = linprog(
                sig * v.ravel(),
                A_eq=A,
                b_eq=b,
                bounds=bounds,
                method="highs",
                options={
                    "dual_feasibility_tolerance": 1.0e-10,
                    "primal_feasibility_tolerance": 1.0e-9,
                },
            )
            assert sol.success, sol.message
            mat = sol.x.reshape(n, -1)
            assert np.max(abs(mat - np.rint(mat))) < 1e-6
            assert np.allclose(mat[:, K:].sum(axis=1), tot - s, rtol=0, atol=1e-7)
            assert np.all(mat[:, K:-1] <= m[:, None] + 1e-7)
            results.append(sig * sol.fun)
        return results

    a = pd.read_csv(OUT / "income_weights.csv")
    model = pd.read_csv(OUT / "fit_endpoints.csv")
    rows = []
    for (spec, param), q in a.groupby(["spec", "parameter"]):
        mrg = data[["geo", "time"]].merge(q, how="left", on=["geo", "time"], validate="1:1")
        expected = model[(model.spec == spec) & (model.parameter == param)].iloc[0]
        l, u = extremes(mrg.weight.to_numpy())
        err = max(abs(expected.lo - l), abs(expected.hi - u))
        assert err < 1e-7
        rows.append(dict(spec=spec, parameter=param, lp_min=l, lp_max=u, max_error=err))
    assert len(rows) == 12
    return rows


def run():
    d = panel()
    named = pd.read_csv(DATA / "named_counts.csv").set_index(KEY + ["isced11"])
    assert named.columns[-1] == "pooled_count"
    totals = []
    for row in d.itertuples():
        for program, track in [("ED34", "g"), ("ED35", "v")]:
            vals = named.loc[(row.geo, row.time, program)].fillna(0).to_numpy()
            counts = np.rint(vals * 10).astype(int)
            s, m, n, total = [
                round(10 * getattr(row, v + "_" + track)) for v in ("S", "M", "N", "total_count")
            ]
            assert counts.sum() == total
            totals.append((s, m, n, total, counts))
    rows = solve_lp(d, totals, named.columns.get_loc("ENG"))
    save(pd.DataFrame(rows), "linear_program_check.csv")
