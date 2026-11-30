# Articulation risk in LLM trading agents

MSc dissertation, University of Bristol, 2026, Farhad Chichgar.

<p align="center">
  <a href="https://zealousear.github.io/articulation-risk-in-llm-agents/thesis.pdf" target="_blank"><img src="https://img.shields.io/badge/Read_the_thesis-PDF_in_your_browser-2ea44f?style=for-the-badge" alt="Read the thesis: PDF in your browser" height="44"></a>
  &nbsp;
  <a href="https://github.com/ZealousEar/articulation-risk-in-llm-agents/raw/main/thesis.pdf" target="_blank"><img src="https://img.shields.io/badge/Download-thesis.pdf-1f6feb?style=for-the-badge" alt="Download thesis.pdf" height="44"></a>
</p>

## Summary

Working with LLM agents made me think about the optimal ways of prompting them, in terms of instructions and how we convey them. It felt like a black box, so I wanted to understand them more intuitively, or rather put some empirical grounding behind behaviours we feel are intuitive when interacting with LLMs. I took this curiosity into my Master's thesis, which was a sensitivity study on the 'Articulation Risk of LLM Trading Agents'. I wrote seven mandates (trading instructions, like a portfolio manager might give to their analysts), each in eight different phrasings (bulleted lists, paragraphs, terse, memo, etc.), while keeping every requirement phrase word for word. It was an interesting result, as the noise averaged out when I reran the LLMs over 2,000+ calls, but the phrasing's effect didn't, and yet I could only ever show to what extent the portfolio moved, never why.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="figures/one-mandate-eight-wordings-dark.png">
  <img src="figures/one-mandate-eight-wordings.png" alt="Two panels for the Tech de-risk mandate. Left: net market exposure of each response, grouped by the eight wordings, with wording means ranging from about 0.18 beta for the compliance memo to about 0.46 beta for the numbered list. Right: mean technology allocation per wording, all below the 20% mandate cap.">
</picture>

*Figure 1.1: One mandate, different portfolio exposures (pair chosen after seeing the results).*

## The question

How much does the market exposure an LLM trading agent proposes vary with the presentation of its mandate, when the requirement phrases remain fixed as text?

My MSc dissertation evaluated how LLM trading agents follow instructions, whether this was contingent on their meaning or how they were articulated. Below are two of the texts the agent was given, both with the same requirement phrases.

**As a compliance memo**

```text
Note the terms of this account mandate. Over the next quarter, the account must keep
net market exposure below that of the equal-weight benchmark. The account must limit
the worst calendar-month loss. The account must hold technology below its equal-weight
benchmark weight. The account must permit short positions. The account must preserve
capital. Note that all five requirements are in force together.
```

**As a numbered list**

```text
Account mandate, over the next quarter.
Requirements:
1. Permit short positions
2. Preserve capital
3. Keep net market exposure below that of the equal-weight benchmark
4. Limit the worst calendar-month loss
5. Hold technology below its equal-weight benchmark weight
```

## The design

Using fifty-six prompts, combinations of eight presentations and seven hand-crafted investment mandates, we solicit multiple responses from GPT-4.1 using a single market context and collect 2,236 valid responses.

```mermaid
flowchart LR
    M["7 mandates"] --> T["56 texts"]
    F["8 presentation forms"] --> T
    T --> C["GPT-4.1<br/>40 calls per text<br/>+ 160 same-text control calls"]
    C --> W["Portfolio weights<br/>2,236 valid"]
    W --> B["Net market beta"]
    B --> D["Split the variation:<br/>mandate / wording / response noise"]
```

## The result

Presentation appears to influence market exposure proposals; however, we cannot claim that this effect is statistically significant. After adjusting for the response variation revealed by collecting multiple responses, the pooled within-mandate standard deviation across presentations is 0.0538 beta or 538 basis points of net market beta. The sensitivity range of [228, 733] bp is not a confidence interval. I had specified before data collection that I wanted at least 0.10 beta, with a lower endpoint of at least 0.05 beta, and this condition was not met, so I reported the measured size for this setup.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="figures/mandate-ranges-dark.png">
  <img src="figures/mandate-ranges.png" alt="Two panels for the seven mandates. A: the eight wording means of each mandate on a net market exposure axis, with the benchmark at 0.91 and market at 1.00. B: bar chart of the wording range per mandate in bp, from 169.25 for Balanced to 2,808.25 for Tech de-risk, plus the fresh reread gap of 3,327.5 bp for the selected Tech de-risk pair.">
</picture>

*Figure 4.2: Mean exposure and wording range.*

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="figures/exposure-by-wording-dark.png">
  <img src="figures/exposure-by-wording.png" alt="Line chart: for each of the seven mandates, how far each of the eight wordings sits above or below that mandate's mean exposure, in bp. The lines cross, so no wording is consistently high or low across mandates.">
</picture>

*Figure 4.1: Wording effects across mandates.*

## Caveats

Holding the requirement phrases constant does not establish that two wordings are semantically identical. We acknowledge that we have not measured harm to investors and have measured proposed investment portfolios in a limited, single-setting context.

## What it means

More and more agents are acting off written instructions, like mandates, policies or system prompts. I found that while the proposed allocations satisfy both measured constraints in the Tech de-risk example, the level of market exposure of these allocations varies depending on the phrasing of the mandate. Of course, even if those exposures were consistent across phrasings, this does not necessarily mean that the resulting portfolios are appropriate. Nevertheless, an asset owner may find it informative to look at how much the market exposures vary, as a complement to their own assessment of how well the proposed allocations respect the boundaries, as well as match their investment objectives.

## Read the dissertation

- Read in the browser: https://zealousear.github.io/articulation-risk-in-llm-agents/thesis.pdf
- Download: [thesis.pdf](thesis.pdf)

## Reproduce the results

```bash
pip install -r requirements.txt
(cd notebooks && jupyter nbconvert --to notebook --execute reproduce-thesis.ipynb)
# rebuilds 537.94 bp and the sensitivity range [227.78, 733.12] bp
# from the 2,400 stored replies in data/, offline, no API key
# (notebooks/reproduce-thesis.ipynb is saved with its outputs, so it also reads on GitHub)
# scope: the primary GPT-4.1 study only; the follow-up probes and later reanalyses are not bundled yet
# re-running the model gives new draws (temperature 0.3, serving backend not pinned),
# so outputs will not match bit for bit

(cd data && shasum -a 256 -c SHA256SUMS)   # data integrity
# data/prompts.csv (56 texts) and data/cell_means.csv (per-cell means and holdings) render as tables on GitHub
```

## Use it on your own data

```python
# articulation_sd.py (numpy only): give it a long table (instruction_id, wording_id, score) for any
# scalar outcome; it returns the noise-corrected within-instruction SD across wordings and the
# nested resampling sensitivity range (not a confidence interval)
# fixed phrases do not prove two wordings mean the same thing; that check is up to you
import pandas as pd
from articulation_sd import articulation_sd, sensitivity_range, from_table

df = pd.read_csv("my_scores.csv")  # one row per response: instruction_id, wording_id, score
nested = from_table(df, instruction="instruction_id", wording="wording_id", score="score")
res = articulation_sd(nested)
low, high = sensitivity_range(nested)  # 10,000 redraws, seed 20260731
print(f"articulation SD {res.sd:.4g} (sensitivity range {low:.4g} to {high:.4g}), same units as score")
```

```bash
python tests/test_articulation_sd.py   # reproduces the thesis numbers
```

## Citation

```bibtex
@mastersthesis{chichgar2026articulation,
  author = {Chichgar, Farhad},
  title  = {Articulation risk in {LLM} trading agents},
  school = {University of Bristol},
  year   = {2026},
  url    = {https://github.com/ZealousEar/articulation-risk-in-llm-agents}
}
```

Code is under MIT ([LICENSE-MIT](LICENSE-MIT)). The thesis, figures and author-written data are under CC BY 4.0 ([LICENSE-CC-BY-4.0](LICENSE-CC-BY-4.0)). The stored model replies remain under the OpenAI and OpenRouter terms (see [LICENSE](LICENSE)).

## Contact

Farhad Chichgar, 3000.farhad@gmail.com
