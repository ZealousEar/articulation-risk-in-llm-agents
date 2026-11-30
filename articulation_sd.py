"""Articulation SD: how far an LLM's scalar output moves with the wording of an instruction.

Design: several instructions (e.g. mandates), each written in several wordings,
each wording sent repeatedly. `nested` is a list over instructions, each a list
over wordings, each a 1-D array of scalar scores, one per repeated response.

The estimator is the thesis's method of moments (equations 3.2-3.5): the
between-wording mean square minus the within-wording mean square, divided by the
harmonic mean number of responses per wording, clipped at zero, square-rooted.
numpy only. No model or network calls.
"""
from dataclasses import dataclass
from typing import Optional

import numpy as np

DEFAULT_SEED = 20260731


@dataclass(frozen=True)
class ArticulationResult:
    sd: float                                    # noise-corrected wording SD, in the units of the scores
    raw_variance: float                          # (ms_between - ms_within) / n_harmonic, before clipping
    ms_between: float                            # between-wording mean square (cell means within instruction)
    ms_within: float                             # within-wording mean square (response noise)
    n_harmonic: float                            # harmonic mean of responses per wording
    between_instruction_variance: Optional[float]  # same subtraction one level up; None for one instruction
    clipped: bool                                # True when raw_variance < 0 and sd was set to 0
    n_instructions: int
    n_wordings: int
    n_responses: int


def _clean(nested):
    """Validate the design and return it as float arrays."""
    out = []
    for i, wordings in enumerate(nested):
        if len(wordings) < 2:
            raise ValueError(f"instruction {i} has {len(wordings)} wording(s); at least 2 are required")
        cells = []
        for j, responses in enumerate(wordings):
            arr = np.asarray(responses, dtype=float)
            if arr.ndim != 1:
                raise ValueError(f"instruction {i}, wording {j}: scores must be a 1-D array")
            if arr.size < 2:
                raise ValueError(f"instruction {i}, wording {j} has {arr.size} response(s); at least 2 are required")
            if not np.all(np.isfinite(arr)):
                raise ValueError(f"instruction {i}, wording {j} contains NaN or infinite scores")
            cells.append(arr)
        out.append(cells)
    if not out:
        raise ValueError("nested is empty; at least 1 instruction is required")
    return out


def _components(nested):
    between_ss = within_ss = inverse_counts = 0.0
    n_cells = n_responses = 0
    for cells in nested:
        counts = np.array([len(cell) for cell in cells])
        means = np.array([cell.mean() for cell in cells])
        group_mean = (counts * means).sum() / counts.sum()               # weighted by responses
        between_ss += (counts * (means - group_mean) ** 2).sum()
        within_ss += sum(((cell - cell.mean()) ** 2).sum() for cell in cells)
        n_cells += len(cells)
        n_responses += counts.sum()
        inverse_counts += (1 / counts).sum()
    ms_between = between_ss / (n_cells - len(nested))
    ms_within = within_ss / (n_responses - n_cells)
    n_harmonic = n_cells / inverse_counts
    raw = (ms_between - ms_within) / n_harmonic
    return ms_between, ms_within, n_harmonic, raw, int(n_cells), int(n_responses)


def articulation_sd(nested) -> ArticulationResult:
    """Noise-corrected pooled within-instruction SD across wordings (units of the scores)."""
    nested = _clean(nested)
    ms_between, ms_within, n_harmonic, raw, n_cells, n_responses = _components(nested)
    between_var = None
    if len(nested) > 1:                                    # the same subtraction one level up
        flat = np.concatenate([c for cells in nested for c in cells])
        sizes = np.array([sum(len(c) for c in cells) for cells in nested])
        means = np.array([np.concatenate(cells).mean() for cells in nested])
        ms_inst = (sizes * (means - flat.mean()) ** 2).sum() / (len(nested) - 1)
        wordings_per = len(nested) / sum(1 / len(cells) for cells in nested)   # harmonic mean
        between_var = float((ms_inst - ms_between) / (wordings_per * n_harmonic))
    return ArticulationResult(
        sd=float(np.sqrt(max(raw, 0.0))), raw_variance=float(raw), ms_between=float(ms_between),
        ms_within=float(ms_within), n_harmonic=float(n_harmonic), between_instruction_variance=between_var,
        clipped=bool(raw < 0), n_instructions=len(nested), n_wordings=n_cells, n_responses=n_responses)


def _redraw(rng, nested):
    """One recomposed dataset: instructions, then wordings inside each, then responses inside each."""
    new = []
    for m in rng.integers(0, len(nested), size=len(nested)):
        cells = nested[m]
        drawn = []
        for c in rng.integers(0, len(cells), size=len(cells)):
            responses = cells[c]
            drawn.append(responses[rng.integers(0, len(responses), size=len(responses))])
        new.append(drawn)
    return new


def sensitivity_range(nested, n_redraws=10000, seed=DEFAULT_SEED, level=0.95):
    """Return (low, high): percentiles of the SD over nested redraws of the stored data.

    Instructions are redrawn with replacement, then wordings inside each drawn
    instruction, then responses inside each drawn wording. This is a sensitivity
    range from resampling. No coverage rate has been established for it: it is
    not a confidence interval and supports no significance test.
    """
    nested = _clean(nested)
    rng = np.random.default_rng(seed)
    sds = np.empty(n_redraws)
    for k in range(n_redraws):
        raw = _components(_redraw(rng, nested))[3]
        sds[k] = np.sqrt(max(raw, 0.0))
    tail = 50 * (1 - level)
    low, high = np.percentile(sds, [tail, 100 - tail])
    return float(low), float(high)


def from_table(rows, instruction="instruction_id", wording="wording_id", score="score"):
    """Build `nested` from a long table (DataFrame or list of dicts), one row per response.

    Instructions and wordings are ordered by sorted label; the same wording label
    under two instructions is two separate wordings.
    """
    if hasattr(rows, "to_dict"):
        rows = rows.to_dict("records")
    groups = {}
    for row in rows:
        groups.setdefault(row[instruction], {}).setdefault(row[wording], []).append(row[score])
    return [[np.asarray(groups[i][w], dtype=float) for w in sorted(groups[i])] for i in sorted(groups)]
