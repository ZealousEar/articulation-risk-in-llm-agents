"""Tests for articulation_sd. Run directly (no pytest needed) or with pytest."""
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from articulation_sd import articulation_sd, from_table, sensitivity_range  # noqa: E402

BP = 10_000


def _thesis_nested():
    """Valid target replies, grouped by mandate then cell, as in the notebook (N5, N6)."""
    rows = [json.loads(line) for line in (ROOT / "data" / "responses.jsonl").read_text(encoding="utf-8").splitlines()]
    rows = [r for r in rows if r["kind"] == "target" and r["stored_validity"] == "valid"]
    return from_table(rows, instruction="mandate", wording="cell", score="stored_net_beta")


def test_thesis_numbers():
    recorded = json.loads((ROOT / "data" / "recorded-results.json").read_text())
    nested = _thesis_nested()
    assert len(nested) == 7 and all(len(cells) == 8 for cells in nested)
    assert sum(len(c) for cells in nested for c in cells) == 2236
    res = articulation_sd(nested)
    assert abs(res.sd * BP - recorded["wording_sd_bp"]) < 1e-6, res.sd * BP
    assert abs(res.n_harmonic - recorded["harmonic_cell_count"]) < 1e-9
    assert abs(res.ms_between - recorded["ms_between_wording"]) < 1e-12
    assert abs(res.ms_within - recorded["ms_within_cell"]) < 1e-12
    assert abs(res.between_instruction_variance - recorded["between_mandate_variance"]) < 1e-9
    low, high = sensitivity_range(nested, n_redraws=recorded["redraws"], seed=recorded["seed"])
    assert abs(low * BP - recorded["sensitivity_low_bp"]) < 1e-6, low * BP
    assert abs(high * BP - recorded["sensitivity_high_bp"]) < 1e-6, high * BP
    print(f"  sd {res.sd * BP:.4f} bp, range [{low * BP:.4f}, {high * BP:.4f}] bp")


def _simulate(rng, wording_sd, noise_sd=1.0, n_inst=8, n_wording=10, n_resp=30):
    nested = []
    for _ in range(n_inst):
        base = rng.normal(0, 5)
        nested.append([base + rng.normal(0, wording_sd) + rng.normal(0, noise_sd, n_resp) for _ in range(n_wording)])
    return nested


def test_synthetic_recovery():
    rng = np.random.default_rng(1)
    est = np.mean([articulation_sd(_simulate(rng, 2.0)).sd for _ in range(200)])
    assert abs(est - 2.0) < 0.1, est
    zero = [articulation_sd(_simulate(rng, 0.0, n_inst=4, n_wording=4, n_resp=20)) for _ in range(100)]
    assert any(r.clipped for r in zero) and all(r.sd >= 0 for r in zero)
    low, high = sensitivity_range(_simulate(rng, 2.0), n_redraws=300)
    assert 0 < low < high
    print(f"  mean estimate {est:.3f} for true 2.0")


def test_edge_cases():
    rng = np.random.default_rng(2)
    nested = _simulate(rng, 1.0)
    bad = [[c.copy() for c in cells] for cells in nested]
    bad[0][0][3] = np.nan
    for value in (np.nan, np.inf):
        bad[0][0][3] = value
        try:
            articulation_sd(bad)
        except ValueError as err:
            assert "NaN or infinite" in str(err)
        else:
            raise AssertionError("non-finite score accepted")
    single = articulation_sd(nested[:1])
    assert single.between_instruction_variance is None and single.sd > 0
    low, high = sensitivity_range(nested[:1], n_redraws=50)
    assert low <= high
    for broken in ([nested[0][:1], nested[1]], [[np.ones(1), np.ones(5)], nested[1]], []):
        try:
            articulation_sd(broken)
        except ValueError:
            pass
        else:
            raise AssertionError("invalid design accepted")
    table = [{"instruction_id": i, "wording_id": w, "score": float(v)}
             for i, cells in enumerate(nested[:2]) for w, c in enumerate(cells) for v in c]
    assert abs(articulation_sd(from_table(table)).sd - articulation_sd(nested[:2]).sd) < 1e-12


if __name__ == "__main__":
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    start = time.time()
    for name, fn in tests:
        t0 = time.time()
        fn()
        print(f"PASS {name} ({time.time() - t0:.1f}s)")
    print(f"{len(tests)} tests passed in {time.time() - start:.1f}s")
