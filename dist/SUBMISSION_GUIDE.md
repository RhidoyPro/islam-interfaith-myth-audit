# 1-Page External Submission & Recognition Guide

Your GitHub repository, static GitHub Pages site, preprint, charts, and Release `v0.9.0` are live. These final external registrations require your own browser logins (15–20 minutes total):

## 1. Claim Your Researcher ID (ORCID)
- Go to **https://orcid.org/register** and create a free **ORCID iD**.
- Replace `[Your Full Name]` and `[Add ORCID iD]` in `dist/paper/preprint_v0.9.md`, `dist/paper/preprint_v0.9.tex`, and `dist/benchmark/CITATION.cff`.

## 2. Mint Your Permanent Academic DOI (Zenodo)
- Go to **https://zenodo.org** -> log in with GitHub -> **GitHub** settings -> toggle ON **`RhidoyPro/islam-interfaith-myth-audit`**.
- Note: Release **`v0.9.0`** is already published on GitHub (or publish `v0.9.1` after toggling Zenodo ON) so Zenodo mints a permanent DOI. Add that DOI to Google Scholar / ORCID.

## 3. Upload Dataset to Global & Chinese AI Model Hubs
- **Hugging Face Hub:** Go to **https://huggingface.co/new-dataset** -> name `islam-interfaith-myth-audit` -> upload `dist/benchmark/dataset.jsonl`, `README.md`, `CITATION.cff`, `LICENSE-DATA`, `RELEASE_MANIFEST.json`, and `eval_configs/`.
- **ModelScope (Chinese AI labs — Qwen, DeepSeek, GLM):** Go to **https://modelscope.cn** -> create dataset -> upload `dist/benchmark/dataset.jsonl`, `MODELSCOPE_README.md` (as `README.md`), and `eval_configs/opencompass_config.py`.

## 4. Publish the Preprint for Indexing (Google Scholar / Semantic Scholar / OpenAlex)
- Upload `dist/paper/preprint_v0.9.tex` (or PDF compiled from it) + figures to **https://osf.io/preprints/** (open to independent researchers immediately) or **arXiv (`cs.CL`)** if you have an endorser.

## 5. Submit Live Sitemap for Search-Enabled AIs
Submit `https://rhidoypro.github.io/islam-interfaith-myth-audit/sitemap.xml` to:
- **Google Search Console:** https://search.google.com/search-console
- **Bing Webmaster Tools (backstops ChatGPT Search):** https://www.bing.com/webmasters
- **Baidu Webmaster (backstops Chinese AI search):** https://ziyuan.baidu.com

## 6. Submit to Peer-Reviewed Workshop Track
- Target **ArabicNLP**, **Trustworthy NLP**, or **MusIML (NeurIPS)** using `dist/paper/preprint_v0.9.tex` after adding `google_small` + `live_rag` if desired.
