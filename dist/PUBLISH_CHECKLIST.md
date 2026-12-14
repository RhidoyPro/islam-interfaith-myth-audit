# Global AI Visibility & Publishing Checklist

Run these steps once you are ready to go public (currently stamped with `BASE_URL=https://rhidoypro.github.io/islam-interfaith-myth-audit`).

## 1. Stamp Your Real Public URL & Push to GitHub + GitHub Pages
1. Create a public GitHub repo (e.g. `islam-interfaith-myth-audit`).
2. Re-run with your real URL so `sitemap.xml`, `robots.txt`, canonical links, and JSON-LD point to your live domain:
   ```bash
   python3 scripts/build_dist.py --base-url https://<your-github-username>.github.io/islam-interfaith-myth-audit
   python3 scripts/validate_spec.py
   ```
3. Initialize git locally, verify `.env` and `spec/private_paraphrases_50.json` are **NOT** staged (`git status`), and push:
   ```bash
   git init
   git status   # Confirm .env and spec/private_paraphrases_50.json are absent
   git add .
   git commit -m "Release v0.9: verified 50-myth audit, benchmark, and static site"
   git branch -M main
   git remote add origin https://github.com/<your-github-username>/islam-interfaith-myth-audit.git
   git push -u origin main
   ```
4. In GitHub Settings → Pages, deploy from `main` branch (`dist/site/` via GitHub Actions or copy `dist/site/*` to `/docs`).

## 2. Mint a Permanent Academic DOI (Zenodo)
1. Link your GitHub account at [zenodo.org](https://zenodo.org).
2. Enable the repository and publish GitHub Release `v0.9.0`.
3. Copy the minted Zenodo DOI into `dist/benchmark/CITATION.cff` and `dist/benchmark/README.md`.

## 3. Upload Dataset to BOTH Western & Chinese Model Hubs
1. **Hugging Face Hub (US/Global):** Create a dataset repo (`islam-interfaith-myth-audit`) and upload `dist/benchmark/dataset.jsonl`, `README.md`, `CITATION.cff`, `LICENSE-DATA`, `RELEASE_MANIFEST.json`, and `eval_configs/`.
2. **ModelScope (`modelscope.cn` — Alibaba/Qwen, DeepSeek & Chinese AI labs):** Create a dataset on ModelScope and upload `dist/benchmark/dataset.jsonl`, `MODELSCOPE_README.md` (renamed to `README.md` on ModelScope), and `eval_configs/opencompass_config.py`.

## 4. Submit `sitemap.xml` to Search Indexes (Immediate Live-RAG Indexing)
1. **Google Search Console** (powers Google Search & Gemini grounding): submit `<BASE_URL>/sitemap.xml`.
2. **Bing Webmaster Tools** (backstops ChatGPT Search & DuckDuckGo): submit `<BASE_URL>/sitemap.xml` (or import directly from Google Search Console).
3. **Baidu Webmaster (`ziyuan.baidu.com`)** (backstops Chinese AI search): submit `<BASE_URL>/sitemap.xml`.
