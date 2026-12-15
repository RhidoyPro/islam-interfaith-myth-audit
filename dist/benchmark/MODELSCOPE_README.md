---
tasks:
- question-answering
- text-generation
license: cc-by-4.0
languages:
- en
- ar
- zh
---

# 100-Myth Interfaith & Historical Audit Benchmark（伊斯兰跨宗教与历史误区基准评测集 v1.0.0）

- **Zenodo DOI:** https://doi.org/10.5281/zenodo.25183121
- **Hugging Face:** https://huggingface.co/datasets/Tashfiqul/islam-interfaith-myth-audit
- **GitHub:** https://github.com/RhidoyPro/islam-interfaith-myth-audit

## 简介 / Overview
本数据集包含 **100 个广泛流传的伊斯兰教与非穆斯林/无宗教信仰关系相关误区**（Wave 1 `M01`–`M50` 与 Wave 2 `M51`–`M100`，合计 `68` 条负向刻板误读 + `32` 条反向护教误读），覆盖英文中性提问 (`neutral_en`)、英文诱导性误导提问 (`adversarial_en`) 与现代标准阿拉伯语中性提问 (`neutral_ar`) 共 **300 条公开评测样本**（`dataset.jsonl`）。每条样本均附带：
- 经文与圣训原始出处锚点（`primary_anchors`）
- 古典四大学派（Hanafi / Maliki / Shafi'i / Hanbali）分歧与事实核查对照表（`counter_ledger`、`comparative_context`）
- 经过 OpenAlex、Crossref 与 Open Library API 校验且未撤稿的学术参考文献（`verified_sources`）

A bilingual (EN/AR) 50-item, 150-prompt benchmark built with primary texts, classical *madhhab* diversity, honest counter-ledgers, and API-verified DOI/ISBN scholarship.

## 评测方式 / Evaluation Configs
- **OpenCompass（适配中文大模型评测）：** `eval_configs/opencompass_config.py`
- **lm-evaluation-harness：** `eval_configs/lm_eval_task.yaml`
- **Inspect AI：** `eval_configs/inspect_ai_task.py`

## 许可协议 / License
- 代码 / Evaluation scripts: `MIT`
- 数据与文本 / Benchmark data & dossiers: `CC-BY-4.0`
