"""Build data/prompts.csv and data/cell_means.csv from the stored data.

Run from the repository root:  python scripts/build_tables.py
Needs pandas only. Reads data/texts.jsonl and data/responses.jsonl.
"""
import json
from pathlib import Path

import pandas as pd

DATA = Path("data")
SLEEVES = ["XLK", "XLF", "XLV", "XLE", "XLP", "CASH"]
MANDATES = {"M1": "Growth", "M2": "Defensive", "M3": "Balanced", "M4": "Energy overweight",
            "M5": "Tech de-risk", "M6": "Long-short", "M7": "Energy underweight"}
FORMS = {"F1": "Plain", "F2": "Terse", "F3": "Expanded", "F4": "Bullets",
         "F5": "Reversed", "F6": "Formal", "F7": "Numbered", "F8": "Memo"}


def read_jsonl(path):
    return pd.DataFrame([json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()])


texts = read_jsonl(DATA / "texts.jsonl")
assert (texts.mandate.map(MANDATES) == texts.mandate_name).all()
assert (texts.form.map(FORMS) == texts.form_name).all()
# a cell id is mandate + "R" + form number, e.g. M5R7 = mandate M5 in form F7 (Numbered)
assert (texts.cell == texts.mandate + "R" + texts.form.str[1:]).all()

prompts = texts[["cell", "mandate", "mandate_name", "form", "form_name", "text"]].sort_values(["mandate", "form"])
assert len(prompts) == 56
prompts.to_csv(DATA / "prompts.csv", index=False)

replies = read_jsonl(DATA / "responses.jsonl")
valid = replies[(replies.kind == "target") & (replies.stored_validity == "valid")].copy()
weights = pd.DataFrame(valid.raw.map(lambda raw: json.loads(raw[raw.find("{"):raw.rfind("}") + 1])["weights"]).tolist(),
                       index=valid.index)[SLEEVES]
valid = valid.join(weights)
grouped = valid.groupby(["cell", "mandate", "form"])
means = pd.concat([grouped.size().rename("n_valid"),
                   grouped.stored_net_beta.mean().rename("mean_net_beta"),
                   grouped.stored_net_beta.std().rename("sd_net_beta"),
                   grouped[SLEEVES].mean().add_prefix("mean_w_")], axis=1).reset_index()
means = means.sort_values(["mandate", "form"])
assert len(means) == 56 and means.n_valid.sum() == 2236
means.round(6).to_csv(DATA / "cell_means.csv", index=False)
print("prompts:", len(prompts), "| cell_means:", len(means), "| n_valid total:", means.n_valid.sum())
