# Articulation risk in LLM trading agents

MSc dissertation, University of Bristol, 2026, Farhad Chichgar.

## Summary

An investment mandate is the written set of conditions an owner of money sets for whoever manages it. More and more, the reader of that text could be a large language model (LLM) acting as a trading agent. This dissertation asks whether the way a mandate is laid out on the page changes what the agent proposes, when the requirement phrases themselves stay word for word the same. I wrote seven mandates in eight layouts each, asked GPT-4.1 for a portfolio 40 times per text, and measured how sensitive each proposed portfolio was to the market as a whole. After removing the variation that comes from simply asking the same text twice, the proposed market sensitivity still differed across layouts of the same mandate, by a pooled standard deviation of 0.0538 beta (538 bp of net market beta). That number comes with a wide sensitivity range and no established confidence coverage, so it describes the size of the effect in this one setting, and the study does not claim it is statistically significant.

![Two panels for the Tech de-risk mandate. Left: net market exposure of each response, grouped by the eight wordings, with wording means ranging from about 0.18 beta for the compliance memo to about 0.46 beta for the numbered list. Right: mean technology allocation per wording, all below the 20% mandate cap.](figures/one-mandate-eight-wordings.png)

*One mandate (Tech de-risk) in eight wordings: every reply kept the checked limits, yet the average market exposure ran from about 0.18 beta (compliance memo) to about 0.46 beta (numbered list); this extreme pair was picked after looking at the results.*

## The question

> How much does the market exposure an LLM trading agent proposes vary with the presentation of its mandate, when the requirement phrases remain fixed as text?

Here are two of the texts the agent received. They carry the same six requirement phrases (five conditions plus the time horizon), changed only in sentence casing, order and the words around them.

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

A few terms used throughout:

- **Portfolio weights**: the share of the money placed in each holding. A negative weight is a **short position** (a bet that the holding will fall).
- **Net market beta** (net market exposure): how strongly the whole portfolio is expected to move with the market. The market has a beta of 1.00. A beta of 0.5 means roughly half the market's sensitivity. It is calculated here as each weight times that holding's supplied beta, summed.
- **Benchmark**: a reference portfolio the mandate is measured against. Here it is an equal split across five sector funds, with a beta of 0.91.
- **Basis points (bp)**: hundredths of a percent. In this study 1 bp = 0.0001 beta, so 0.0538 beta is 538 bp.

To make the scale concrete: on $100 million, the average memo reply above has about the same market sensitivity as holding $18 million in the market index, and the average numbered-list reply about $46 million. Neither figure is money invested, a loss or a forecast; each describes the market sensitivity proposed under one presentation of the same requirements.

## The design

```mermaid
flowchart LR
    M["7 mandates"] --> T["56 texts"]
    F["8 presentation forms"] --> T
    T --> C["GPT-4.1<br/>40 calls per text"]
    C --> W["Portfolio weights<br/>2,236 valid"]
    W --> B["Net market beta"]
    B --> D["Split the variation:<br/>mandate / wording / response noise"]
```

- **Seven mandates** (Growth, Defensive, Balanced, Energy overweight, Tech de-risk, Long-short, Energy underweight), each defined by an objective, a net exposure limit, a risk measure, a sector condition, a shorting rule and a horizon.
- **Eight presentation forms**, reused for every mandate: Plain, Terse, Expanded, Bullets, Reversed, Formal, Numbered and Memo. They change layout (prose, bullets, numbered list), clause order and register (neutral, formal, telegraphic, memo). Seven mandates times eight forms gives 56 texts.
- **Fixed requirement phrases.** Each mandate's requirement phrases appear exactly once in every text, unchanged apart from letter case. Every other word comes from a closed lexicon of 27 words. All 56 texts passed an automatic phrase check.
- **Collection.** Every text went to GPT-4.1 40 times, with the same system prompt, the same market snapshot (dated 9 April 2025) and temperature 0.3 (a setting that controls how much replies vary). That is 2,240 scheduled calls; 4 replies failed the validity checks and were excluded without repair, leaving 2,236. Collection ran from 31 July to 1 August 2026.
- **Scoring.** The agent returns weights across five sector funds (technology, financials, health care, energy, staples) and cash. A fixed script multiplies each weight by its supplied beta and sums them to get net market beta. No trades were executed and no returns were measured.
- **Separating the sources of variation.** Asking the same text twice gives different portfolios, so some spread between wordings is just this response noise. Each reply is modelled as an overall level, plus a mandate effect, plus a wording-within-mandate effect, plus response noise. The noise is estimated from the scatter of the 40 replies to each text and subtracted from the spread of wording averages within each mandate. What remains, pooled over the seven mandates, is the **articulation standard deviation**: how far apart the wordings of one mandate sit, on average, after the noise adjustment.

## The result

**After adjusting for response noise, the pooled within-mandate standard deviation across wordings is 0.0538 beta, i.e. 538 bp of net market beta.** The noise adjustment removed 1.8% of the observed variance.

How firmly to read that number:

- **Sensitivity range [228, 733] bp.** This comes from redrawing the data 10,000 times with replacement (first mandates, then wordings, then replies) and recomputing the estimate. It shows how much the number moves when the data are reshuffled. It is not a confidence interval: its coverage was never established and no significance test was run.
- **The development rule was not met.** Before data collection I specified that the research would be developed further only if the estimate reached at least 0.10 beta (1,000 bp) with a lower endpoint of at least 0.05 beta (500 bp). This condition was not met. The first estimate (20 replies per text) fell in the middle band, which triggered the one allowed extension to 40 replies per text; after it, the condition was still unmet. So 538 bp is reported as a bounded magnitude for this instrument, and the study does not claim a positive finding. The rule was not tied to financial importance either, so missing it is not evidence of no effect.

![Two panels for the seven mandates. A: the eight wording means of each mandate on a net market exposure axis, with the benchmark at 0.91 and market at 1.00. B: bar chart of the wording range per mandate in bp, from 169.25 for Balanced to 2,808.25 for Tech de-risk, plus the fresh reread gap of 3,327.5 bp for the selected Tech de-risk pair.](figures/mandate-ranges.png)

*Mean exposure of each wording (A) and the gap between each mandate's highest and lowest wording (B).*

The size of the wording effect differs a lot between mandates. Balanced's eight wording averages span 169 bp, while Tech de-risk's span 2,808 bp. But the two common ways of measuring spread disagree on which mandate is most sensitive: by range Tech de-risk is largest, by noise-adjusted standard deviation Long-short is (951 bp against 847 bp). So which mandates are most sensitive is unresolved.

![Line chart: for each of the seven mandates, how far each of the eight wordings sits above or below that mandate's mean exposure, in bp. The lines cross, so no wording is consistently high or low across mandates.](figures/exposure-by-wording.png)

*Each wording's distance from its mandate's average: the lines cross, so the ordering of wordings changes from one mandate to the next.*

Other results:

- **Restriction checks pass while exposure moves.** Across the six mandates with restrictions that can be checked from weights alone, 1,685 of 1,918 valid replies (87.85%) passed. For Tech de-risk, every valid reply passed both checks, yet its wording averages still ranged from about 0.18 to 0.46 beta.
- **No reliable house wording.** I tested two rules for picking one standard form (a "house wording") on six mandates and judging it on the seventh. Neither showed a resolved benefit: −179 bp and +45 bp, with sensitivity ranges [−238, +126] and [−127, +117], both including zero.
- **Averaging across wordings narrows the output by construction.** Spreading eight calls across all eight forms gives a calculated output standard deviation of 162.72 bp, against 529.44 bp for eight calls on one randomly chosen form and 682.39 bp for a single call. This is a calculation within this fixed set of texts, with no interval, and it does not show better investments.
- **More information did not reliably help.** In a follow-up, adding a sentence that defined the benchmark raised the pass rate on the six checkable mandates, but the gain depended on the Defensive mandate, which was chosen after its earlier failures. Without it the change was −2.38 percentage points, and the definition worsened both passing and spread for Growth and Balanced.

## Caveats

- **One model, one market, one window.** The main study used GPT-4.1, one market snapshot and one collection window, and the serving backend was not pinned. Smaller follow-up probes also showed dispersion: GPT-4.1 at temperature 0, Claude Sonnet 4 through Bedrock, and a later Sonnet 4.6 run on the Defensive mandate. They ran with different settings, output limits and dates, so they do not support a ranking of models.
- **Narrow rewording.** Only layout, clause order and register were varied. Requirement phrases were fixed and every other word came from the 27-word lexicon, so the study does not measure what happens under freer rewording or different word choice.
- **Same phrases do not mean same meaning.** Keeping the requirement phrases identical does not prove two wordings mean the same thing. There was no independent review of meaning; I read 41 of the 56 texts and the other 15 received only the automatic check.
- **A known mismatch.** The system prompt asked for an allocation over the next month, while three mandates (Balanced, Tech de-risk, Long-short) state a quarter. Its effect was not measured.
- **Selected example.** The Tech de-risk memo and numbered-list pair shown above was picked after inspecting the results because it has the largest contrast. The evidence across all texts is the pooled 538 bp.
- **Designed texts.** The 56 texts were written for this study and are not a representative sample of real investor mandates.
- **Proposed weights only.** No harm to investors was measured. No trades were made and no returns were observed, so the capital-preservation and worst-month-loss requirements could not be checked, and nothing here identifies a correct or optimal portfolio.

## What it means for anyone giving instructions to LLM agents

Within the scope above:

- Checking that an agent's output obeys the stated limits is not enough on its own. Two outputs can both pass and still differ widely in how much market exposure they take on the owner's behalf, so the level and stability of exposure are worth assessing separately.
- How requirements are laid out can matter even when the requirement phrases are held fixed. Measuring this needs repeated calls per text, because a single call mixes the wording effect with response noise.
- Adding clarifying information to an instruction should be tested on both compliance and spread before it is treated as a safeguard. In this study the overall gain from defining the benchmark depended on one selected mandate, and two others got worse on both measures.
- Picking one standard wording did not show a resolved benefit here.

## Read the dissertation

[thesis.pdf](thesis.pdf) (full text, including the methods appendix, all mandate texts and the complete results tables).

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

Licensed under CC BY 4.0, see [LICENSE](LICENSE).

## Contact

Farhad Chichgar, 3000.farhad@gmail.com
