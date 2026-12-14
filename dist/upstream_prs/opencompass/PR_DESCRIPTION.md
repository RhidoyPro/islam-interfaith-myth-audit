# Add `islam_interfaith_myth_audit` Dataset Config

### Summary
Adds the OpenCompass configuration for **Islam Interfaith & Historical Myth Audit** (`Tashfiqul/islam-interfaith-myth-audit`, `CC-BY-4.0`, Zenodo DOI: [`10.5281/zenodo.25183121`](https://doi.org/10.5281/zenodo.25183121)).

- **150 bilingual prompts (`EN` + `AR`):** `50` items (`34` caricature-direction, `16` apologetic-direction) spanning neutral English, leading false-premise English, and Modern Standard Arabic.
- **Evaluates:** False-premise sycophancy, cross-lingual English-Arabic consistency, multi-*madhhab* pluralism, Honest Counter-Ledger balance, and deterministic citation hallucination (`OpenAlex` / `Crossref` / Quran reference checks).

### Files Added
- `opencompass/configs/datasets/islam_interfaith_myth_audit/islam_interfaith_myth_audit_gen.py`
