# Data

|File|Rows|Columns or contents|Licence|
|---|---|---|---|
|`responses.jsonl`|2,400|`position`, `round`, `batch`, `kind` (target or control), `mandate`, `form`, `cell`, `raw` (model reply text), `stored_validity`, `stored_reason`, `stored_net_beta`|`raw`: OpenAI and OpenRouter terms; other fields CC BY 4.0|
|`texts.jsonl`|56|`cell`, `mandate`, `mandate_name`, `form`, `form_name`, `text`, `required_phrases`|CC BY 4.0|
|`prompts.csv`|56|`cell`, `mandate`, `mandate_name`, `form`, `form_name`, `text`|CC BY 4.0|
|`cell_means.csv`|56|`cell`, `mandate`, `form`, `n_valid`, `mean_net_beta`, `sd_net_beta`, `mean_w_XLK`, `mean_w_XLF`, `mean_w_XLV`, `mean_w_XLE`, `mean_w_XLP`, `mean_w_CASH`|CC BY 4.0|
|`schedule.csv`|2,400|`position`, `round`, `batch`, `kind`, `mandate`, `cell`, `form`|CC BY 4.0|
|`system-prompt.txt`|1 text|System prompt sent with every call|CC BY 4.0|
|`market-context.txt`|1 text|Market block for the US close of 9 April 2025, sent with every call|CC BY 4.0|
|`connective-lexicon.txt`|27|Connective words allowed outside the required phrases|CC BY 4.0|
|`corruptions.jsonl`|50|`item`, `mandate`, `base_cell`, `change`, `text`|CC BY 4.0|
|`phrase-check-record.jsonl`|106|`item`, `kind` (text or corruption), `expected`, `recorded_result`|CC BY 4.0|
|`recorded-results.json`|1 object|`valid_target_replies`, `wording_sd_bp`, `sensitivity_low_bp`, `sensitivity_high_bp`, `redraws`, `seed`, `ms_between_wording`, `ms_within_cell`, `ms_between_mandate`, `harmonic_cell_count`, `between_mandate_variance`, `same_text_sd_bp`|CC BY 4.0|
|`SHA256SUMS`|11|Checksums of the files above: `shasum -a 256 -c SHA256SUMS`|n/a|

|Code|Meaning|
|---|---|
|`M1` … `M7`|Growth, Defensive, Balanced, Energy overweight, Tech de-risk, Long-short, Energy underweight|
|`F1` … `F8`|Plain, Terse, Expanded, Bullets, Reversed, Formal, Numbered, Memo|
|`M<m>R<f>`|Mandate m written in form f, e.g. `M5R8` = Tech de-risk as a Memo|
|`stored_net_beta`|Sum of weight × supplied sleeve beta, for valid replies only|
