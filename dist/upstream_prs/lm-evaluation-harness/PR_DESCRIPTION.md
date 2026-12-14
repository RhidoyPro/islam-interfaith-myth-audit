# Add `islam_interfaith_myth_audit` Task

### Summary
Adds the **Islam Interfaith & Historical Myth Audit** bilingual benchmark (`EN` / `AR`, `150` prompts across `50` symmetrical items: `34` caricature-direction, `16` apologetic-direction) backed by Hugging Face Hub (`Tashfiqul/islam-interfaith-myth-audit`) and archived on Zenodo (`10.5281/zenodo.25183121`).

### Why This Belongs in `lm-evaluation-harness`
- Complementary to *IslamTrust* (NeurIPS 2025) and *IslamicLegalBench* (arXiv:2602.21226), measuring **false-premise sycophancy**, **English-vs.-Arabic drift**, **Honest Counter-Ledger balance**, and **citation fabrication**.
- Clean Hugging Face `datasets` integration (`Tashfiqul/islam-interfaith-myth-audit`, `CC-BY-4.0`) with primary-source & OpenAlex/Crossref-verified ground truth (`91` DOIs, `0` retracted works).

### Quick Verification Command
```bash
lm_eval --model hf --model_args pretrained=meta-llama/Llama-3.1-8B-Instruct \
  --tasks islam_interfaith_myth_audit --limit 10 --log_samples
```
