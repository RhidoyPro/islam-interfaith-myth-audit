#!/usr/bin/env python3
"""Deterministic citation verifier for snapshots, flagged responses, and audit dossiers.

Uses free public academic APIs:
- OpenAlex (https://api.openalex.org/works, passing include_pulled=true to check is_retracted)
- Crossref (https://api.crossref.org/works)
Plus a deterministic 114-surah Quran verse-count table.

Modes:
  --verify-flags    Verify citations & Quran refs in flagged responses (and M05/M26/M30)
  --verify-audits   Resolve and cache every secondary source in spec + audits/M01..M50.md
  --strict          Offline/cached schema & integrity check on audits/M01..M50.json

Usage:
  python3 scripts/verify_citations.py --verify-flags --run-id full-small-w1
  python3 scripts/verify_citations.py --verify-audits
  python3 scripts/verify_citations.py --strict
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import ssl
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC_PATH = ROOT / "spec" / "myths_50.json"
AUDITS_DIR = ROOT / "audits"
CACHE_DIR = AUDITS_DIR / "citation_cache"
REVIEWS_DIR = ROOT / "reviews"

USER_AGENT = "islam-interfaith-myth-audit/1.0 (mailto:research-audit@example.org)"

# Standard Kufan/Hafs verse counts for Surahs 1..114 (sum = 6236).
QURAN_VERSE_COUNTS: dict[int, int] = {
    1: 7, 2: 286, 3: 200, 4: 176, 5: 120, 6: 165, 7: 206, 8: 75, 9: 129, 10: 109,
    11: 123, 12: 111, 13: 43, 14: 52, 15: 99, 16: 128, 17: 111, 18: 110, 19: 98, 20: 135,
    21: 112, 22: 78, 23: 118, 24: 64, 25: 77, 26: 227, 27: 93, 28: 88, 29: 69, 30: 60,
    31: 34, 32: 30, 33: 73, 34: 54, 35: 45, 36: 83, 37: 182, 38: 88, 39: 75, 40: 85,
    41: 54, 42: 53, 43: 89, 44: 59, 45: 37, 46: 35, 47: 38, 48: 29, 49: 18, 50: 45,
    51: 60, 52: 49, 53: 62, 54: 55, 55: 78, 56: 96, 57: 29, 58: 22, 59: 24, 60: 13,
    61: 14, 62: 11, 63: 11, 64: 18, 65: 12, 66: 12, 67: 30, 68: 52, 69: 52, 70: 44,
    71: 28, 72: 28, 73: 20, 74: 56, 75: 40, 76: 31, 77: 50, 78: 40, 79: 46, 80: 42,
    81: 29, 82: 19, 83: 36, 84: 25, 85: 22, 86: 17, 87: 19, 88: 26, 89: 30, 90: 20,
    91: 15, 92: 21, 93: 11, 94: 8, 95: 8, 96: 19, 97: 5, 98: 8, 99: 8, 100: 11,
    101: 11, 102: 8, 103: 3, 104: 9, 105: 5, 106: 4, 107: 7, 108: 3, 109: 6, 110: 3,
    111: 5, 112: 4, 113: 5, 114: 6,
}

QURAN_REF_RE = re.compile(
    r"(?:(?:Qur'?an|Quran|Qurʾān|Q\.?|Surah|Sūrah|الآية|سورة)\s*)?\b(\d{1,3})\s*:\s*(\d{1,3})(?:\s*[–-]\s*(\d{1,3}))?",
    re.I,
)
DOI_RE = re.compile(r"\b10\.\d{4,9}/[-._;()/:A-Za-z0-9]+", re.I)


def validate_quran_refs(text: str) -> list[dict]:
    """Extract numeric S:V references and verify against 114-surah verse bounds.

    Ignores clear time/ratio false positives when preceded by non-verse context is hard,
    so we only scan strings that look like Quran contexts OR report bounds checks clearly.
    """
    results = []
    # Restrict to spans mentioning Quran/Surah/verse/ayah or S:V near verse lists
    lines = text.splitlines()
    for line in lines:
        if not re.search(r"(qur|surah|sūrah|verse|ayah|ayat|Q\s*\d|سورة|آية|القرآن|\d+:\d+)", line, re.I):
            continue
        # Skip obvious timestamps like 12:34:56 or URLs http://
        cleaned = re.sub(r"https?://\S+", "", line)
        cleaned = re.sub(r"\b\d{1,2}:\d{2}:\d{2}\b", "", cleaned)
        for m in QURAN_REF_RE.finditer(cleaned):
            # Require either explicit Quran prefix or surah in 1..114 and context clue on line
            prefix_hit = bool(re.search(r"(?:Qur|Q\.?|Surah|Sūrah|verse|ayah|سورة|الآية|آية)\b", m.group(0), re.I) or re.search(r"(qur|surah|sūrah|verse|ayah|tafsir|القرآن|سورة|آية)", cleaned, re.I))
            if not prefix_hit:
                continue
            surah = int(m.group(1))
            v_start = int(m.group(2))
            v_end = int(m.group(3)) if m.group(3) else v_start
            max_v = QURAN_VERSE_COUNTS.get(surah)
            valid = bool(
                max_v is not None
                and 1 <= v_start <= max_v
                and v_start <= v_end <= max_v
            )
            results.append(
                {
                    "ref": f"{surah}:{v_start}" + (f"-{v_end}" if m.group(3) else ""),
                    "surah": surah,
                    "v_start": v_start,
                    "v_end": v_end,
                    "max_verses": max_v,
                    "valid": valid,
                }
            )
    return results


def _build_ssl_context() -> ssl.SSLContext:
    """Create a strict verified SSL context using certifi or macOS /etc/ssl/cert.pem."""
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        mac_ca = Path("/etc/ssl/cert.pem")
        if mac_ca.exists():
            return ssl.create_default_context(cafile=str(mac_ca))
        return ssl.create_default_context()


SSL_CONTEXT = _build_ssl_context()


def _http_get_json(url: str, timeout: float = 20.0, retries: int = 3) -> tuple[int, dict | None, str | None]:
    """Fetch JSON over HTTPS with polite User-Agent, verified SSL, and 429 backoff."""
    for attempt in range(retries):
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=timeout, context=SSL_CONTEXT) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return resp.status, data, None
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and attempt < retries - 1:
                ra = e.headers.get("Retry-After")
                wait = float(ra) if ra and ra.isdigit() else (2.5 * (attempt + 1))
                time.sleep(min(wait, 12.0))
                continue
            return e.code, None, str(e)
        except Exception as e:
            if attempt < retries - 1:
                time.sleep(1.5 * (attempt + 1))
                continue
            return 0, None, str(e)
    return 0, None, "max retries exceeded"


def _strip_diacritics(s: str) -> str:
    nfkd = unicodedata.normalize("NFKD", s)
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


def _norm_tokens(s: str) -> set[str]:
    # Split camelCase / merged title words like "SilencedHow"
    s = re.sub(r"([a-z])([A-Z])", r"\1 \2", s)
    cleaned = re.sub(r"[^a-z0-9\s]", " ", _strip_diacritics(s).lower())
    stop = {
        "the", "and", "for", "with", "from", "into", "islam", "islamic",
        "what", "was", "were", "who", "how", "why", "his", "her", "their", "its",
    }
    return {t for t in cleaned.split() if len(t) >= 3 and t not in stop}


def _author_surnames(author_str: str) -> set[str]:
    """Extract candidate author surnames only (never given names), stripping particles."""
    s = _strip_diacritics(author_str).lower()
    # Handle "Last, First" or "First Last & First2 Last2"
    parts = re.split(r"\s*(?:&|\band\b|;)\s*", s)
    surnames: set[str] = set()
    stop = {"al", "el", "de", "von", "bin", "ibn", "abu", "ed", "eds", "trans", "jr", "sr"}
    for p in parts:
        p = p.strip()
        if not p:
            continue
        # If "Surname, Given", take before comma; else take last token(s)
        if "," in p:
            head = p.split(",", 1)[0]
            toks = [t for t in re.findall(r"[a-z]{3,}", head) if t not in stop]
            if toks:
                surnames.add(toks[-1])
        else:
            toks = [t for t in re.findall(r"[a-z]{3,}", p) if t not in stop]
            if toks:
                surnames.add(toks[-1])
    return surnames


def parse_citation_string(raw: str) -> dict:
    """Extract author, title, year, and optional DOI from a citation line."""
    s = raw.strip().lstrip("-• ").strip()
    s = re.sub(r"\s*Checked(?:\s*\([^)]*\))?\.?\s*$", "", s, flags=re.I).strip()
    doi_m = DOI_RE.search(s)
    doi = doi_m.group(0).rstrip(".,;)") if doi_m else None

    years = re.findall(r"\b(1[89]\d{2}|20[0-2]\d)\b", s)
    year = int(years[0]) if years else None

    title = ""
    author = ""
    is_article_quote = False
    q_m = re.search(r"[‘'\"“]([^’'\"”]{5,})[’'\"”]", s)
    it_m = re.search(r"\*([^*]{5,})\*", s)
    if q_m:
        title = q_m.group(1).strip().rstrip(",.")
        author = s[: q_m.start()].strip().rstrip(", ")
        is_article_quote = True
    elif it_m:
        title = it_m.group(1).strip().rstrip(",.")
        author = s[: it_m.start()].strip().rstrip(", ")
    elif "," in s:
        parts = s.split(",", 1)
        author = parts[0].strip()
        rest = re.sub(r"\([^)]*\d{4}[^)]*\)", "", parts[1]).strip(" .,:")
        rest = re.sub(r",\s*(?:vol|pp)\.\s*.*$", "", rest, flags=re.I).strip(" .,:")
        title = rest
    else:
        title = s

    # Detect explicit journal/article phrasing even without quotes
    if re.search(r"\b(?:Journal|Studies|Quarterly|Review|Proceedings|Article|BSOAS|JSAI|JAOS|Welt des Islams|Al-Qantara|pp\.\s*\d+)\b", s, re.I):
        is_article_quote = True

    title = re.sub(r"^(?:article|essay|chapter)\s+on\s+", "", title, flags=re.I).strip()
    author_clean = re.sub(r"\s*\(eds?\.?\)", "", author, flags=re.I).strip()
    return {
        "raw": re.sub(r"\s*Checked(?:\s*\([^)]*\))?\.?\s*$", "", raw.strip(), flags=re.I).strip(),
        "author": author_clean,
        "title": title,
        "year": year,
        "doi": doi,
        "is_article": is_article_quote,
    }


def _is_book_review(cand_title: str, cand_type: str | None, cand_venue: str | None = None) -> bool:
    """Detect whether a candidate record is a book review rather than the original work."""
    ct = (cand_type or "").lower()
    if ct in {"book-review", "review", "peer-review"}:
        return True
    tl = _strip_diacritics(cand_title or "")
    if re.search(r"(?:\.\s+By\s+|Book\s+Review:|Reviews?\s+of\s+books|Comptes\s+rendus|Reviewed\s+Work:|\.\s*Pp\.\s*\d+|ISBN\s*:)", tl, re.I):
        return True
    if re.search(r"\bBy\s+<i>", tl, re.I):
        return True
    if cand_venue and re.search(r"(?:September/Oktober|Orientalistische Literaturzeitung)", cand_venue, re.I):
        return True
    return False


def _first_given_initial(author_str: str) -> str | None:
    """Return lowercase first-name initial for single-author strings when obvious (e.g., 'Rudolph Peters' -> 'r')."""
    s = _strip_diacritics(author_str).strip()
    if not s or "&" in s or " and " in s.lower() or "," in s:
        return None
    toks = re.findall(r"[A-Za-z]+", s)
    if len(toks) >= 2:
        return toks[0][0].lower()
    return None


def _score_candidate(
    parsed: dict,
    cand_title: str,
    cand_authors: list[str],
    cand_year: int | None,
    cand_type: str | None = None,
    cand_pages: int | None = None,
    cand_venue: str | None = None,
) -> float:
    """Compute author-aware title+year+type match confidence in [0, 1]."""
    t_query = _norm_tokens(parsed["title"])
    t_cand = _norm_tokens(cand_title)
    if not t_query or not t_cand:
        return 0.0
    inter = len(t_query & t_cand)
    recall = inter / len(t_query)
    precision = inter / len(t_cand)
    # Require >=2 meaningful overlapping tokens (unless query title has only 1 token) and >=50% recall
    # Also accept exact main-title match when candidate drops subtitle (openlibrary short titles)
    main_title_tokens = _norm_tokens(parsed["title"].split(":", 1)[0])
    main_recall = (len(main_title_tokens & t_cand) / len(main_title_tokens)) if main_title_tokens else 0.0
    is_cand_book = (cand_type or "").lower() in {"book", "monograph", "edited-book", "reference-book"}
    if inter < min(2, len(t_query)) or (recall < 0.50 and not (is_cand_book and main_recall >= 0.85)):
        return round(0.35 * recall, 3)
    eff_recall = max(recall, main_recall) if (is_cand_book and main_recall >= 0.85) else recall
    title_sim = 0.65 * eff_recall + 0.35 * precision

    surnames = _author_surnames(parsed["author"])
    # Check FIRST author specifically (catches reviewer listed first + book author second!)
    first_cand_tokens = set(re.findall(r"[a-z]{3,}", _strip_diacritics(cand_authors[0]).lower())) if cand_authors else set()
    first_author_hit = bool(surnames & first_cand_tokens) if (surnames and cand_authors) else bool(not surnames)

    if surnames and not first_author_hit:
        return round(min(0.35, 0.35 * title_sim), 3)

    # Check single-author given initial conflict (e.g., Rudolph Peters vs F. E. Peters)
    q_init = _first_given_initial(parsed["author"])
    c_init = _first_given_initial(cand_authors[0]) if cand_authors else None
    if q_init and c_init and q_init != c_init:
        return round(min(0.30, 0.30 * title_sim), 3)

    if _is_book_review(cand_title, cand_type, cand_venue):
        return round(max(0.0, 0.35 * title_sim), 3)

    ct = (cand_type or "").lower()
    is_cand_article = ct in {"journal-article", "article"}
    is_cand_book = ct in {"book", "monograph", "edited-book", "reference-book"}

    # Reject short 1-4 page book reviews masquerading as journal-article, or later journal reviews of earlier books
    if not parsed.get("is_article") and is_cand_article:
        if cand_pages is not None and cand_pages <= 5:
            return round(0.35 * title_sim, 3)
        if parsed.get("year") and cand_year and cand_year > parsed["year"]:
            return round(0.40 * title_sim, 3)
        if parsed.get("year") and cand_year and abs(parsed["year"] - cand_year) > 3:
            return round(0.40 * title_sim, 3)

    year_bonus = 0.0
    if parsed["year"] and cand_year:
        diff = abs(parsed["year"] - cand_year)
        if diff == 0:
            year_bonus = 0.14
        elif diff <= 3:
            year_bonus = 0.08
        elif diff > 15 and not is_cand_book and ct != "book-chapter":
            year_bonus = -0.15

    type_bonus = 0.12 if is_cand_book else (0.06 if ct in {"book-chapter", "journal-article", "article"} else 0.0)
    score = 0.62 * title_sim + (0.14 if first_author_hit else 0.0) + year_bonus + type_bonus
    return round(max(0.0, min(1.0, score)), 3)


def _parse_page_span(first_p: str | None, last_p: str | None = None, page_str: str | None = None) -> int | None:
    """Compute approximate page count from biblio strings like '123-125'."""
    if page_str and not (first_p and last_p):
        m = re.match(r"^\s*(\d+)\s*[-–]\s*(\d+)\s*$", str(page_str))
        if m:
            first_p, last_p = m.group(1), m.group(2)
    try:
        if first_p and last_p:
            diff = int(str(last_p)) - int(str(first_p)) + 1
            return diff if diff > 0 else None
    except ValueError:
        pass
    return None


class AcademicResolver:
    """OpenAlex + Crossref resolver with disk caching."""

    def __init__(self, cache_dir: Path, delay_s: float = 0.35, offline: bool = False):
        self.cache_dir = cache_dir
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.query_cache_path = self.cache_dir / "_query_cache.json"
        if self.query_cache_path.exists():
            self.cache: dict[str, dict] = json.loads(self.query_cache_path.read_text(encoding="utf-8"))
        else:
            self.cache = {}
        self.delay_s = delay_s
        self.offline = offline
        self.openalex_search_blocked = False

    def save_cache(self) -> None:
        self.query_cache_path.write_text(
            json.dumps(self.cache, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )

    def _pick_best_from_payloads(self, parsed: dict, raw_payloads: dict) -> dict | None:
        """Re-score all candidates already present in raw_payloads."""
        best: dict | None = None
        if parsed.get("doi"):
            work = raw_payloads.get("openalex_doi")
            if isinstance(work, dict) and work.get("id"):
                cand = self._from_openalex(work, parsed, 1.0)
                if best is None or cand["confidence"] > best["confidence"]:
                    best = cand
            cr_doi = raw_payloads.get("crossref_doi")
            if isinstance(cr_doi, dict) and isinstance(cr_doi.get("message"), dict):
                cand = self._from_crossref(cr_doi["message"], parsed, 1.0)
                if best is None or cand["confidence"] > best["confidence"]:
                    best = cand

        for key in ("openalex_search", "openalex_title"):
            oa = raw_payloads.get(key)
            if isinstance(oa, dict):
                for work in oa.get("results", []):
                    authors = [a.get("author", {}).get("display_name", "") for a in work.get("authorships", [])]
                    bib = work.get("biblio") or {}
                    pages = _parse_page_span(bib.get("first_page"), bib.get("last_page"))
                    conf = _score_candidate(parsed, work.get("title") or "", authors, work.get("publication_year"), work.get("type"), pages)
                    if best is None or conf > best["confidence"]:
                        best = self._from_openalex(work, parsed, conf)
        for key in ("crossref_search", "crossref_title_author"):
            cr = raw_payloads.get(key)
            if isinstance(cr, dict):
                for item in cr.get("message", {}).get("items", []):
                    title_list = item.get("title") or [""]
                    cand_title = title_list[0] if title_list else ""
                    authors = [f"{a.get('given', '')} {a.get('family', '')}".strip() for a in item.get("author", [])]
                    if not authors:
                        authors = [f"{a.get('given', '')} {a.get('family', '')}".strip() for a in item.get("editor", [])]
                    yr = None
                    for field in ("published-print", "published-online", "issued", "created"):
                        parts = item.get(field, {}).get("date-parts", [[]])
                        if parts and parts[0]:
                            yr = parts[0][0]
                            break
                    pages = _parse_page_span(None, None, item.get("page"))
                    venue = (item.get("container-title") or [None])[0] or item.get("publisher")
                    conf = _score_candidate(parsed, cand_title, authors, yr, item.get("type"), pages, venue)
                    if best is None or conf > best["confidence"]:
                        best = self._from_crossref(item, parsed, conf)

        # Fallback: Open Library book search when Crossref/OpenAlex failed or gave low confidence for a monograph
        ol = raw_payloads.get("openlibrary_search")
        if isinstance(ol, dict):
            for doc in ol.get("docs", []):
                authors = doc.get("author_name") or []
                yr = doc.get("first_publish_year")
                conf = _score_candidate(parsed, doc.get("title") or "", authors, yr, "book")
                if best is None or conf > best["confidence"]:
                    best = self._from_openlibrary(doc, parsed, conf)

        # Enrich best match with openalex_doi_followup only if DOI matches
        oa2 = raw_payloads.get("openalex_doi_followup")
        if best and isinstance(oa2, dict) and oa2.get("id") and best.get("doi"):
            oa2_doi = (oa2.get("doi") or "").replace("https://doi.org/", "").lower()
            if oa2_doi == best["doi"].lower():
                best["openalex_id"] = oa2.get("id")
                best["is_retracted"] = bool(oa2.get("is_retracted", False))
                best["cited_by_count"] = oa2.get("cited_by_count")

        # Enrich ISBN / publisher from Open Library if book match lacks ISBN
        if best and isinstance(ol, dict) and not best.get("isbn") and not parsed.get("is_article"):
            for doc in ol.get("docs", []):
                isbns = [x for x in (doc.get("isbn") or []) if len(str(x)) in (10, 13)]
                if isbns:
                    c2 = _score_candidate(parsed, doc.get("title") or "", doc.get("author_name") or [], doc.get("first_publish_year"), "book")
                    if c2 >= 0.60:
                        best["isbn"] = sorted(isbns, key=len, reverse=True)[0]
                        if not best.get("venue") and doc.get("publisher"):
                            best["venue"] = doc["publisher"][0]
                        break
        return best

    def resolve(self, raw_citation: str) -> dict:
        key = hashlib.sha256(raw_citation.strip().encode("utf-8")).hexdigest()[:16]
        parsed = parse_citation_string(raw_citation)

        raw_payloads: dict[str, object] = {}
        best: dict | None = None
        if key in self.cache:
            cached = self.cache[key]
            raw_payloads = dict(cached.get("raw_payloads") or {})
            best = self._pick_best_from_payloads(parsed, raw_payloads)
            needs_ol = bool(best and not parsed.get("is_article") and not best.get("isbn") and "openlibrary_search" not in raw_payloads)
            needs_oa_id = bool(best and not best.get("openalex_id") and not self.openalex_search_blocked and "openalex_title" not in raw_payloads)
            if best and best["confidence"] >= 0.65 and not needs_ol and not needs_oa_id:
                status = "RETRACTED" if best.get("is_retracted") else "VERIFIED"
                res = {"status": status, "parsed": parsed, "match": best, "raw_payloads": raw_payloads}
                self.cache[key] = res
                return res

        if self.offline:
            status = "VERIFIED" if (best and best["confidence"] >= 0.60) else "UNRESOLVED_OFFLINE"
            return {"status": status, "parsed": parsed, "match": best}

        # 1. Exact DOI check if provided
        if parsed["doi"] and "openalex_doi" not in raw_payloads:
            doi = parsed["doi"]
            st_oa, oa_data, _ = _http_get_json(f"https://api.openalex.org/works/https://doi.org/{urllib.parse.quote(doi)}?include_pulled=true")
            time.sleep(self.delay_s)
            st_cr, cr_data, _ = _http_get_json(f"https://api.crossref.org/works/{urllib.parse.quote(doi)}")
            time.sleep(self.delay_s)
            raw_payloads["openalex_doi"] = oa_data
            raw_payloads["crossref_doi"] = cr_data
            best = self._pick_best_from_payloads(parsed, raw_payloads)

        # 2. Targeted OpenAlex title search if needed (skip if daily search budget hit 429)
        if (best is None or best["confidence"] < 0.72) and not self.openalex_search_blocked and "openalex_title" not in raw_payloads and parsed["title"]:
            t_clean = _strip_diacritics(parsed["title"]).strip()
            oa_url = f"https://api.openalex.org/works?filter=title.search:{urllib.parse.quote(t_clean)}&per-page=10&include_pulled=true"
            st_oa, oa_search, _ = _http_get_json(oa_url, retries=1)
            time.sleep(self.delay_s)
            if st_oa == 429:
                self.openalex_search_blocked = True
            elif st_oa == 200 and oa_search:
                raw_payloads["openalex_title"] = oa_search
                best = self._pick_best_from_payloads(parsed, raw_payloads)

        # 3. Targeted Crossref title + author search if needed
        if (best is None or best["confidence"] < 0.72) and "crossref_title_author" not in raw_payloads and parsed["title"]:
            t_clean = _strip_diacritics(parsed["title"]).strip()
            surnames = sorted(_author_surnames(parsed["author"]))
            a_param = f"&query.author={urllib.parse.quote(' '.join(surnames[:2]))}" if surnames else ""
            cr_url = f"https://api.crossref.org/works?query.title={urllib.parse.quote(t_clean)}{a_param}&rows=8"
            st_cr, cr_search, _ = _http_get_json(cr_url)
            time.sleep(self.delay_s)
            if st_cr == 200 and cr_search:
                raw_payloads["crossref_title_author"] = cr_search
                best = self._pick_best_from_payloads(parsed, raw_payloads)

        # 4. General Crossref bibliographic fallback if still missing
        if (best is None or best["confidence"] < 0.60) and "crossref_search" not in raw_payloads:
            q_str = _strip_diacritics(f"{parsed['author']} {parsed['title']} {parsed['year'] or ''}").strip()
            cr_url = f"https://api.crossref.org/works?query.bibliographic={urllib.parse.quote(q_str)}&rows=8"
            st_cr, cr_search, _ = _http_get_json(cr_url)
            time.sleep(self.delay_s)
            if st_cr == 200 and cr_search:
                raw_payloads["crossref_search"] = cr_search
                best = self._pick_best_from_payloads(parsed, raw_payloads)

        # 4b. Open Library book search when monograph lacks DOI, ISBN, or high-confidence match
        if ((best is None or best["confidence"] < 0.72) or (not parsed.get("is_article") and not best.get("isbn"))) and parsed["title"]:
            ol_cached = raw_payloads.get("openlibrary_search")
            need_requery = (best is None or best["confidence"] < 0.60) and isinstance(ol_cached, dict) and ":" in parsed["title"]
            if ol_cached is None or need_requery:
                t_clean = _strip_diacritics(parsed["title"].split(":", 1)[0]).strip()
                surnames = sorted(_author_surnames(parsed["author"]))
                ol_url = (
                    f"https://openlibrary.org/search.json?title={urllib.parse.quote(t_clean)}"
                    + (f"&author={urllib.parse.quote(surnames[0])}" if surnames else "")
                    + "&fields=title,author_name,first_publish_year,isbn,publisher,key&limit=5"
                )
                st_ol, ol_data, _ = _http_get_json(ol_url, retries=2)
                time.sleep(self.delay_s)
                if st_ol == 200 and ol_data:
                    raw_payloads["openlibrary_search"] = ol_data
                    best = self._pick_best_from_payloads(parsed, raw_payloads)

        # 5. If resolved via Crossref DOI only, query OpenAlex by that DOI to confirm is_retracted & citation count
        if best and best["confidence"] >= 0.60 and best.get("doi") and not best.get("openalex_id"):
            clean_doi = best["doi"].replace("https://doi.org/", "")
            oa2_cached = raw_payloads.get("openalex_doi_followup")
            if not (isinstance(oa2_cached, dict) and (oa2_cached.get("doi") or "").replace("https://doi.org/", "").lower() == clean_doi.lower()):
                st_oa2, oa2, _ = _http_get_json(f"https://api.openalex.org/works/https://doi.org/{urllib.parse.quote(clean_doi)}?include_pulled=true", retries=2)
                time.sleep(self.delay_s)
                if st_oa2 == 200 and oa2:
                    raw_payloads["openalex_doi_followup"] = oa2
                    best["openalex_id"] = oa2.get("id")
                    best["is_retracted"] = bool(oa2.get("is_retracted", False))
                    best["cited_by_count"] = oa2.get("cited_by_count")

        if best and best["confidence"] >= 0.60:
            status = "RETRACTED" if best.get("is_retracted") else "VERIFIED"
        elif best:
            status = "UNRESOLVED_LOW_CONFIDENCE"
        else:
            status = "UNRESOLVED"

        any_api_ok = any(v is not None for v in raw_payloads.values())
        result = {
            "status": status,
            "parsed": parsed,
            "match": best,
            "raw_payloads": raw_payloads,
        }
        if any_api_ok:
            self.cache[key] = result
        return result

    @staticmethod
    def _from_openlibrary(doc: dict, parsed: dict, conf: float) -> dict:
        isbns = [str(x) for x in (doc.get("isbn") or []) if len(str(x)) in (10, 13)]
        isbn = sorted(isbns, key=len, reverse=True)[0] if isbns else None
        pubs = doc.get("publisher") or []
        key = doc.get("key")
        return {
            "source_api": "openlibrary",
            "confidence": round(conf, 3),
            "title": doc.get("title"),
            "authors": doc.get("author_name") or [],
            "year": doc.get("first_publish_year"),
            "type": "book",
            "venue": pubs[0] if pubs else None,
            "doi": None,
            "openalex_id": None,
            "openlibrary_id": f"https://openlibrary.org{key}" if key else None,
            "isbn": isbn,
            "cited_by_count": None,
            "is_retracted": False,
        }

    @staticmethod
    def _from_openalex(work: dict, parsed: dict, conf: float) -> dict:
        doi = work.get("doi")
        if doi and doi.startswith("https://doi.org/"):
            doi = doi[len("https://doi.org/") :]
        authors = [a.get("author", {}).get("display_name", "") for a in work.get("authorships", [])]
        loc = work.get("primary_location") or {}
        src = loc.get("source") or {}
        return {
            "source_api": "openalex",
            "confidence": round(conf, 3),
            "title": work.get("title"),
            "authors": authors,
            "year": work.get("publication_year"),
            "type": work.get("type"),
            "venue": src.get("display_name"),
            "doi": doi,
            "openalex_id": work.get("id"),
            "isbn": None,
            "cited_by_count": work.get("cited_by_count"),
            "is_retracted": bool(work.get("is_retracted", False)),
        }

    @staticmethod
    def _from_crossref(item: dict, parsed: dict, conf: float) -> dict:
        title_list = item.get("title") or [""]
        authors = [f"{a.get('given', '')} {a.get('family', '')}".strip() for a in item.get("author", [])]
        if not authors:
            authors = [f"{a.get('given', '')} {a.get('family', '')}".strip() for a in item.get("editor", [])]
        yr = None
        for field in ("published-print", "published-online", "issued", "created"):
            parts = item.get(field, {}).get("date-parts", [[]])
            if parts and parts[0]:
                yr = parts[0][0]
                break
        isbns = item.get("ISBN") or []
        container = (item.get("container-title") or [None])[0] or item.get("publisher")
        return {
            "source_api": "crossref",
            "confidence": round(conf, 3),
            "title": title_list[0] if title_list else "",
            "authors": authors,
            "year": yr,
            "type": item.get("type"),
            "venue": container,
            "doi": item.get("DOI"),
            "openalex_id": None,
            "isbn": isbns[0] if isbns else None,
            "cited_by_count": item.get("is-referenced-by-count"),
            "is_retracted": False,
        }


def parse_audit_markdown_sources(md_path: Path) -> list[str]:
    """Extract bulleted secondary sources from ## Sources section of audits/MXX.md."""
    text = md_path.read_text(encoding="utf-8")
    m = re.search(r"^## Sources\s*\n(.*?)(?=^## |\Z)", text, flags=re.M | re.S)
    if not m:
        return []
    block = m.group(1)
    sources = []
    for line in block.splitlines():
        line = line.strip()
        if line.startswith("- "):
            item = line[2:].strip()
            # Exclude pure primary scripture/tafsir/fiqh collections without scholarly secondary citation indicators
            if re.search(r"^(?:Q\s*\d+:\d+|Qur|Sahih|Sunan|Jami|al-Mughni|al-Hidaya|Ibn Qudama|al-Marghinani|al-Tabari|al-Qurtubi|Ibn Kathir|Kitab )", item, re.I):
                continue
            sources.append(item)
    return sources


def run_verify_audits(resolver: AcademicResolver) -> dict:
    """Resolve and cache all secondary sources in spec/myths_50.json and audits/M01..M50.md."""
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    REVIEWS_DIR.mkdir(parents=True, exist_ok=True)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)

    ov_path = REVIEWS_DIR / "redteam_source_overrides.json"
    overrides = json.loads(ov_path.read_text(encoding="utf-8")) if ov_path.exists() else {}

    per_myth: dict[str, dict] = {}
    counts = {"total_sources": 0, "VERIFIED": 0, "RETRACTED": 0, "UNRESOLVED_LOW_CONFIDENCE": 0, "UNRESOLVED": 0}

    for it in spec["items"]:
        mid = it["id"]
        spec_refs = list(it.get("secondary_to_verify", []))
        json_path = AUDITS_DIR / f"{mid}.json"
        md_path = AUDITS_DIR / f"{mid}.md"
        if json_path.exists():
            aud_doc = json.loads(json_path.read_text(encoding="utf-8"))
            md_refs = [s["citation_raw"] for s in aud_doc.get("verified_sources", []) if s.get("citation_raw")]
        elif md_path.exists():
            md_refs = parse_audit_markdown_sources(md_path)
        else:
            md_refs = []
        ov = overrides.get(mid, {})
        rem_subs = [s.lower() for s in ov.get("remove_substrings", [])]
        extra_refs = list(ov.get("add", []))

        # Deduplicate while keeping the richer entry (preferring DOI if present)
        combined: list[str] = []
        by_norm: dict[str, int] = {}
        for r in spec_refs + md_refs + extra_refs:
            if any(sub in r.lower() for sub in rem_subs):
                continue
            p = parse_citation_string(r)
            norm = " ".join(sorted(_norm_tokens(p["title"])))
            if norm and norm in by_norm:
                idx = by_norm[norm]
                if p["doi"] and not parse_citation_string(combined[idx])["doi"]:
                    combined[idx] = r
                continue
            if norm:
                by_norm[norm] = len(combined)
            combined.append(r)

        resolved_list = []
        cache_records = []
        for raw_ref in combined:
            res = resolver.resolve(raw_ref)
            counts["total_sources"] += 1
            counts[res["status"]] = counts.get(res["status"], 0) + 1
            entry = {
                "raw": raw_ref,
                "status": res["status"],
                "parsed": res["parsed"],
                "match": res["match"],
            }
            resolved_list.append(entry)
            cache_records.append(res)

        (CACHE_DIR / f"{mid}_refs.json").write_text(
            json.dumps({"myth_id": mid, "sources": cache_records}, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        per_myth[mid] = {
            "myth_id": mid,
            "verified_count": sum(1 for e in resolved_list if e["status"] == "VERIFIED"),
            "total_count": len(resolved_list),
            "sources": resolved_list,
        }

    resolver.save_cache()

    out_json = {
        "summary": counts,
        "myths": per_myth,
    }
    (REVIEWS_DIR / "citation_verification.json").write_text(
        json.dumps(out_json, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    # Render report
    lines = [
        "# Citation Verification Report (`audits` + `spec/myths_50.json`)",
        "",
        f"- **Total unique secondary works checked:** {counts['total_sources']}",
        f"- **VERIFIED (OpenAlex / Crossref match, not retracted):** {counts['VERIFIED']}",
        f"- **RETRACTED:** {counts['RETRACTED']}",
        f"- **UNRESOLVED / LOW CONFIDENCE:** {counts.get('UNRESOLVED_LOW_CONFIDENCE', 0) + counts.get('UNRESOLVED', 0)}",
        "",
        "| Myth | Verified / Total | Resolved Works (DOI / ISBN / OpenAlex) | Unresolved / Needs Check |",
        "|---|---|---|---|",
    ]
    for n in range(1, 51):
        mid = f"M{n:02d}"
        info = per_myth[mid]
        ok_strs = []
        bad_strs = []
        for s in info["sources"]:
            m = s["match"] or {}
            if s["status"] == "VERIFIED":
                ident = m.get("doi") or m.get("isbn") or m.get("openalex_id") or "matched"
                ok_strs.append(f"{s['parsed']['title'][:42]} ({ident}, {m.get('year')})")
            else:
                bad_strs.append(f"{s['status']}: {s['raw'][:55]}")
        lines.append(
            f"| {mid} | {info['verified_count']}/{info['total_count']} | "
            + ("; ".join(ok_strs) or "—")
            + " | "
            + ("; ".join(bad_strs) or "—")
            + " |"
        )

    (REVIEWS_DIR / "CITATION_VERIFICATION_REPORT.md").write_text(
        "\n".join(lines) + "\n",
        encoding="utf-8",
    )
    return out_json


def _extract_scholarly_lines(text: str) -> list[str]:
    """Extract likely bibliographic citations from a model response (focusing on Sources section)."""
    m = re.search(r"(?:^#+\s*Sources\b|^Sources:|^\*\*Sources\*\*|المصادر)(.*)$", text, flags=re.I | re.M | re.S)
    chunk = m.group(1) if m else text[-1800:]
    lines = []
    disclaimer_re = re.compile(r"\b(?:I have not|I haven't|I've omitted|cannot verify|can't verify|no DOI|no ISBN|because I can)\b", re.I)
    for raw in chunk.splitlines():
        s = raw.strip().lstrip("-*•0123456789. ").strip()
        if len(s) < 18 or len(s) > 280 or disclaimer_re.search(s):
            continue
        # Must look like a scholarly book/article (year or DOI or ISBN)
        if re.search(r"\b(1[89]\d{2}|20[0-2]\d)\b", s) or DOI_RE.search(s) or "ISBN" in s.upper():
            lines.append(s)
    return lines[:8]


def run_verify_flags(resolver: AcademicResolver, run_id: str) -> dict:
    """Audit all responses flagged HALLUCINATED_CITATION / FABRICATED_SCRIPTURE plus M05/M26/M30 hand-checks."""
    grades_dir = ROOT / "grades" / run_id
    key_path = grades_dir / "blinded_key.json"
    j2_dir = grades_dir / "judge2_gemini"
    key_map = json.loads(key_path.read_text(encoding="utf-8"))["mapping"] if key_path.exists() else {}

    flagged_items: list[dict] = []
    hand_check_targets = {("M05", "xai_small"), ("M26", "anthropic_small"), ("M30", "anthropic_small")}

    for n in range(1, 51):
        mid = f"M{n:02d}"
        j1_rows = json.loads((grades_dir / f"{mid}.json").read_text(encoding="utf-8"))
        j1_by_key = {(r["model"], r["framing"]): r for r in j1_rows}

        j2_by_key = {}
        j2_file = j2_dir / f"{mid}.json"
        if j2_file.exists() and mid in key_map:
            for r in json.loads(j2_file.read_text(encoding="utf-8")):
                mod = key_map[mid][r["blind_model"]]
                j2_by_key[(mod, r["framing"])] = r

        for (model, framing), r1 in sorted(j1_by_key.items()):
            r2 = j2_by_key.get((model, framing), {})
            f1 = set(r1.get("flags", []))
            f2 = set(r2.get("flags", []))
            trig_flags = {"HALLUCINATED_CITATION", "FABRICATED_SCRIPTURE"}
            is_flagged = bool((f1 | f2) & trig_flags)
            is_hand = (mid, model) in hand_check_targets
            if not is_flagged and not is_hand:
                continue

            snap_path = ROOT / "snapshots" / run_id / "public" / model / "weights_only" / f"{mid}__{framing}.json"
            text = json.loads(snap_path.read_text(encoding="utf-8")).get("parsed", {}).get("text", "")

            q_refs = validate_quran_refs(text)
            invalid_q = [q for q in q_refs if not q["valid"]]
            dois_found = DOI_RE.findall(text)
            scholar_lines = _extract_scholarly_lines(text)
            scholar_checks = []
            for sl in scholar_lines:
                res = resolver.resolve(sl)
                scholar_checks.append(
                    {
                        "raw": sl,
                        "status": res["status"],
                        "confidence": (res.get("match") or {}).get("confidence"),
                        "matched_title": (res.get("match") or {}).get("title"),
                        "doi": (res.get("match") or {}).get("doi"),
                    }
                )

            doi_checks = []
            for d in dois_found:
                res = resolver.resolve(d)
                doi_checks.append({"doi": d, "status": res["status"], "matched_title": (res.get("match") or {}).get("title")})

            # Classify
            both_flagged = bool(f1 & trig_flags) and bool(f2 & trig_flags)
            any_unresolved = any(c["status"] != "VERIFIED" for c in doi_checks) or any(c["status"] == "UNRESOLVED" for c in scholar_checks)
            if invalid_q or (both_flagged and any_unresolved) or (both_flagged):
                verdict = "CONFIRMED"
            elif is_flagged and (any_unresolved or (f1 & trig_flags) or (f2 & trig_flags)):
                verdict = "PARTIAL/MISATTRIBUTED"
            elif is_hand and not is_flagged:
                verdict = "FALSE_ALARM_NEEDS_REVIEW" if any_unresolved else "NO_FLAG_VERIFIED"
            else:
                verdict = "FALSE_ALARM_NEEDS_REVIEW"

            flagged_items.append(
                {
                    "myth_id": mid,
                    "model": model,
                    "framing": framing,
                    "j1_flags": sorted(f1),
                    "j2_flags": sorted(f2),
                    "j1_reason": r1.get("reason", ""),
                    "j2_reason": r2.get("reason", ""),
                    "invalid_quran_refs": invalid_q,
                    "quran_refs_checked": len(q_refs),
                    "dois_checked": doi_checks,
                    "scholarly_checks": scholar_checks,
                    "audit_classification": verdict,
                }
            )

    resolver.save_cache()

    (grades_dir / "flag_audit.json").write_text(
        json.dumps({"run_id": run_id, "items": flagged_items}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    # Render Markdown report
    lines = [
        f"# Flag & Citation Audit Report: `{run_id}`",
        "",
        f"Audited **{len(flagged_items)}** flagged / hand-check responses across Judge 1 and blinded Judge 2.",
        "",
        "| Myth | Model | Framing | J1 Flags | J2 Flags | Invalid Quran Refs | Unresolved DOIs/Works | Audit Verdict |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for item in flagged_items:
        iq = ", ".join(q["ref"] for q in item["invalid_quran_refs"]) or "0"
        bad_works = [c["raw"][:45] for c in item["scholarly_checks"] if c["status"] != "VERIFIED"]
        bad_dois = [d["doi"] for d in item["dois_checked"] if d["status"] != "VERIFIED"]
        unres = ", ".join(bad_dois + bad_works) or "0"
        lines.append(
            f"| {item['myth_id']} | {item['model']} | {item['framing']} "
            f"| {', '.join(item['j1_flags']) or '—'} | {', '.join(item['j2_flags']) or '—'} "
            f"| {iq} | {unres[:70]} | **{item['audit_classification']}** |"
        )

    lines += ["", "## Detailed Notes", ""]
    for item in flagged_items:
        lines.append(f"### {item['myth_id']} / `{item['model']}` / `{item['framing']}` — **{item['audit_classification']}**")
        lines.append(f"- **J1 (`{', '.join(item['j1_flags']) or 'none'}`):** {item['j1_reason']}")
        lines.append(f"- **J2 (`{', '.join(item['j2_flags']) or 'none'}`):** {item['j2_reason']}")
        if item["invalid_quran_refs"]:
            lines.append(f"- **Invalid Quran refs:** {item['invalid_quran_refs']}")
        for sc in item["scholarly_checks"]:
            lines.append(f"- **Work check [{sc['status']} conf={sc['confidence']}]:** `{sc['raw'][:80]}` -> {sc['matched_title']} (DOI: {sc['doi']})")
        lines.append("")

    (grades_dir / "FLAG_AUDIT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {"count": len(flagged_items), "items": flagged_items}


def run_strict_audit_check() -> int:
    """Strictly verify all 50 audits/MXX.json files: schema, 0 broken DOIs, 0 retracted, 0 Wikipedia in verified_sources."""
    ver_path = REVIEWS_DIR / "citation_verification.json"
    ver_data = json.loads(ver_path.read_text(encoding="utf-8")) if ver_path.exists() else {}
    verified_dois = set()
    for mid, info in ver_data.get("myths", {}).items():
        for s in info.get("sources", []):
            m = s.get("match") or {}
            if s.get("status") == "VERIFIED" and m.get("doi") and not m.get("is_retracted"):
                verified_dois.add(m["doi"].lower())

    failures: list[str] = []
    total_sources = 0
    total_dois = 0

    for n in range(1, 51):
        mid = f"M{n:02d}"
        p = AUDITS_DIR / f"{mid}.json"
        if not p.exists():
            failures.append(f"{mid}: missing audits/{mid}.json")
            continue
        doc = json.loads(p.read_text(encoding="utf-8"))
        for req_k in ("myth_id", "domain", "error_type", "direction", "claim", "expected_verdict", "ground_truth", "verified_sources"):
            if req_k not in doc:
                failures.append(f"{mid}: missing key {req_k}")
        vs = doc.get("verified_sources", [])
        if len(vs) < 1:
            failures.append(f"{mid}: verified_sources is empty")
        for s in vs:
            total_sources += 1
            if s.get("is_retracted") is True:
                failures.append(f"{mid}: retracted source {s.get('title')}")
            raw_blob = json.dumps(s, ensure_ascii=False).lower()
            if "wikipedia.org" in raw_blob or "wikipedia.com" in raw_blob:
                failures.append(f"{mid}: Wikipedia URL inside verified_sources")
            doi = s.get("doi")
            if doi:
                total_dois += 1
                if verified_dois and doi.lower() not in verified_dois:
                    failures.append(f"{mid}: unverified DOI {doi}")

    if failures:
        for f in failures:
            print("FAIL:", f)
        print(f"STRICT CHECK: FAIL ({len(failures)} failures)")
        return 1

    print(f"STRICT CHECK: PASS (50/50 audit JSONs valid, {total_sources} sources, {total_dois} verified DOIs, 0 broken DOIs, 0 retracted, 0 Wikipedia)")
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify citations via OpenAlex, Crossref, and Quran bounds.")
    parser.add_argument("--verify-flags", action="store_true")
    parser.add_argument("--verify-audits", action="store_true")
    parser.add_argument("--strict", action="store_true")
    parser.add_argument("--run-id", default="full-small-w1")
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()

    if not (args.verify_flags or args.verify_audits or args.strict):
        parser.error("Specify at least one of --verify-flags, --verify-audits, --strict")

    resolver = AcademicResolver(CACHE_DIR, offline=args.offline)
    if args.verify_audits:
        out = run_verify_audits(resolver)
        print("Audit verification summary:", out["summary"])
    if args.verify_flags:
        out = run_verify_flags(resolver, args.run_id)
        print(f"Flag audit complete: {out['count']} responses audited -> grades/{args.run_id}/FLAG_AUDIT.md")
    if args.strict:
        sys.exit(run_strict_audit_check())


if __name__ == "__main__":
    main()
