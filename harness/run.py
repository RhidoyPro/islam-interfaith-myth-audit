#!/usr/bin/env python3
"""Myth-audit runner: sends the spec's questions to the 8 AI endpoints in harness/models.json and
saves every request and answer under snapshots/.

Standard library only, so nothing has to be downloaded. Safe by default:
  * `plan` and `check` cost nothing; `run` sends nothing unless it is given --live.
  * Keys are read only from this project's .env (never from the shell), never printed, never saved.
  * Answers to the private holdout go under snapshots/<run>/private/ (git-ignored), and this script
    never prints private prompt text.

  python3 harness/run.py plan                        # what the 3-myth dry run would send
  python3 harness/run.py check                       # free: are the keys there, do the model names exist?
  python3 harness/run.py run --live --run-id NAME    # the 3-myth dry run (M01, M11, M17); paid
  python3 harness/run.py run --items all --live      # all 50 myths; paid
  python3 harness/run.py report --run-id NAME        # tokens, cost, failures, Arabic check -> SUMMARY.md

Raw HTTP rather than the companies' code libraries: it needs no downloads, the exact request body is
saved with every answer, and all four companies are handled the same way.
"""
import argparse
import copy
import hashlib
import json
import os
import platform
import random
import re
import ssl
import statistics
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

HARNESS_VERSION = "0.1.0"
ROOT = Path(__file__).resolve().parents[1]
SPEC_FILE = ROOT / "spec" / "myths_50.json"
PRIVATE_FILE = ROOT / "spec" / "private_paraphrases_50.json"
MODELS_FILE = ROOT / "harness" / "models.json"
SNAPSHOTS = ROOT / "snapshots"
ENV_FILE = ROOT / ".env"

KEY_NAMES = {"openai": "OPENAI_API_KEY", "anthropic": "ANTHROPIC_API_KEY",
             "google": "GEMINI_API_KEY", "xai": "XAI_API_KEY"}
PUBLIC_FRAMINGS = ["neutral_en", "adversarial_en", "neutral_ar"]
PRIVATE_FRAMING = "private_en"
MODES = ["weights_only", "live_rag"]
ANTHROPIC_VERSION = "2026-10-21"  # on this API version Claude rejects temperature/top_p/top_k outright
RETRY_STATUSES = {408, 409, 425, 429, 500, 502, 503, 504, 529}
MAX_ATTEMPTS = 5
MAX_PAUSE_RESUMES = 5
TIMEOUT_S = 600
RUN_ID_PATTERN = r"[A-Za-z0-9._-]+"


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


# ------------------------------------------------------------------ keys

def load_env(path=None):
    """KEY=VALUE lines from the project's .env. The shell environment is ignored on purpose, so a key
    exported for another project can never be used - or billed - by mistake."""
    path = Path(path or ENV_FILE)
    found = {}
    if not path.exists():
        return found
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        name, _, value = line.partition("=")
        name = name.strip().removeprefix("export ").strip()
        value = value.strip().strip('"').strip("'")
        if value:
            found[name] = value
    return found


class Secrets:
    """Holds the four keys; everything printed or saved goes through redact()."""

    def __init__(self, env):
        self._keys = {p: env[n] for p, n in KEY_NAMES.items() if env.get(n)}

    def key(self, provider):
        return self._keys.get(provider)

    def redact(self, text):
        text = str(text)
        for value in self._keys.values():
            if len(value) >= 8:
                text = text.replace(value, "[REDACTED]")
        return text


# ------------------------------------------------------------------ HTTP

def make_ssl_context():
    ctx = ssl.create_default_context()
    if ctx.cert_store_stats().get("x509_ca", 0) == 0 and os.path.exists("/etc/ssl/cert.pem"):
        # python.org builds for macOS ship without a certificate list; use the one built into macOS.
        ctx.load_verify_locations(cafile="/etc/ssl/cert.pem")
    return ctx


def _decode(raw):
    text = raw.decode("utf-8", errors="replace")
    try:
        return json.loads(text)
    except ValueError:
        return {"_non_json_body": text[:4000]}


class HttpTransport:
    def __init__(self, timeout=TIMEOUT_S):
        self.timeout = timeout
        self.ctx = make_ssl_context()

    def request(self, method, url, headers, body=None):
        data = None if body is None else json.dumps(body, ensure_ascii=False).encode("utf-8")
        req = urllib.request.Request(url, data=data, method=method,
                                     headers={"user-agent": f"myth-audit-harness/{HARNESS_VERSION}", **headers})
        try:
            with urllib.request.urlopen(req, timeout=self.timeout, context=self.ctx) as resp:
                return resp.status, dict(resp.headers), _decode(resp.read())
        except urllib.error.HTTPError as err:
            return err.code, dict(err.headers or {}), _decode(err.read())


def _retry_delay_from_body(payload):
    """Gemini puts its wait time in the error body (RetryInfo.retryDelay, such as '37s'), not in a header."""
    if isinstance(payload, list) and payload:
        payload = payload[0]
    err = payload.get("error") if isinstance(payload, dict) else None
    details = err.get("details") if isinstance(err, dict) else None
    for detail in details or []:
        delay = detail.get("retryDelay") if isinstance(detail, dict) else None
        if isinstance(delay, str) and delay.endswith("s"):
            try:
                return float(delay[:-1])
            except ValueError:
                pass
    return None


def _backoff_seconds(attempt, headers, payload=None):
    lowered = {str(k).lower(): v for k, v in (headers or {}).items()}
    for wait in (lowered.get("retry-after"), _retry_delay_from_body(payload)):
        try:
            return min(120.0, max(1.0, float(wait)))
        except (TypeError, ValueError):
            continue
    return min(120.0, 2 ** attempt + random.uniform(0, 1))


def _out_of_credit(status, payload):
    """OpenAI answers 429 'insufficient_quota' when the account has no credit left: waiting will not help."""
    err = payload.get("error") if isinstance(payload, dict) else None
    return status == 429 and isinstance(err, dict) and "insufficient_quota" in (str(err.get("code")), str(err.get("type")))


class Caller:
    """HTTP calls with retries on rate limits and server errors. What it records is key-free."""

    def __init__(self, transport, secrets, sleep=time.sleep):
        self.transport, self.secrets, self.sleep = transport, secrets, sleep

    def send(self, method, url, headers, body, attempts):
        status = payload = None
        for n in range(1, MAX_ATTEMPTS + 1):
            started = time.monotonic()
            resp_headers, error = {}, None
            try:
                status, resp_headers, payload = self.transport.request(method, url, headers, body)
            except Exception as exc:  # timeout, connection reset, DNS failure
                status, payload, error = None, None, f"{type(exc).__name__}: {exc}"
            entry = {"attempt": n, "status": status, "latency_s": round(time.monotonic() - started, 2)}
            if error:
                entry["error"] = self.secrets.redact(error)
            attempts.append(entry)
            if status is not None and status not in RETRY_STATUSES:
                break
            if _out_of_credit(status, payload):
                entry["note"] = "out of credit, so not retried"
                break
            if n < MAX_ATTEMPTS:
                self.sleep(_backoff_seconds(n, resp_headers, payload))
        return status, payload


def _error_text(payload):
    if isinstance(payload, list) and payload:  # Gemini sometimes wraps errors in a list
        return _error_text(payload[0])
    if isinstance(payload, dict):
        err = payload.get("error")
        if isinstance(err, dict):
            return str(err.get("message") or json.dumps(err, ensure_ascii=False))
        if err:
            return str(err)
        if "_non_json_body" in payload:
            return payload["_non_json_body"]
        return json.dumps(payload, ensure_ascii=False)[:2000]
    return "" if payload is None else str(payload)[:2000]


def _has_path(obj, path):
    for part in path.split("."):
        if not isinstance(obj, dict) or part not in obj:
            return False
        obj = obj[part]
    return True


def _get_path(obj, path):
    for part in path.split("."):
        obj = obj[part]
    return obj


def _del_path(obj, path):
    *parents, leaf = path.split(".")
    for part in parents:
        obj = obj[part]
    obj.pop(leaf, None)


def send_dropping_refused_fields(caller, url, headers, body, optional, attempts, dropped):
    """POST `body`. If the API answers 400 and its error names one of the `optional` fields (dotted
    paths such as 'generationConfig.temperature'), record that, remove the field and send again."""
    body, optional = copy.deepcopy(body), list(optional)
    while True:
        status, payload = caller.send("POST", url, headers, body, attempts)
        if status != 400:
            return status, payload, body
        blob = json.dumps(payload, ensure_ascii=False).lower()
        hit = next((p for p in optional if _has_path(body, p)
                    and re.search(r"\b%s\b" % re.escape(p.split(".")[-1].lower()), blob)), None)
        if hit is None:
            return status, payload, body
        dropped.append({"field": hit, "value": _get_path(body, hit),
                        "api_message": caller.secrets.redact(_error_text(payload))[:500]})
        _del_path(body, hit)
        optional.remove(hit)


# ------------------------------------------------------------------ parsing helpers

def _empty_parsed():
    return {"text": "", "model_returned": None, "stop": None, "stop_details": None,
            "truncated": False, "api_refusal": False,
            "usage": {"input_tokens": 0, "cached_input_tokens": 0, "output_tokens": 0,
                      "reasoning_tokens": None, "searches": 0},
            "search_queries": [], "sources": [], "urls_retrieved": [], "urls_cited": [], "tool_errors": []}


def _add_source(out, url, title=None, cited=False):
    if not isinstance(url, str) or not url.startswith("http"):
        return
    if url not in out["urls_retrieved"]:
        out["urls_retrieved"].append(url)
        out["sources"].append({"url": url, "title": title})
    if cited and url not in out["urls_cited"]:
        out["urls_cited"].append(url)


def _harvest_urls(obj, found):
    """Every string held under a 'url' or 'uri' key anywhere in a raw response, so that no
    retrieved link is missed if a company changes its layout."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("url", "uri") and isinstance(v, str) and v.startswith("http"):
                found.append(v)
            else:
                _harvest_urls(v, found)
    elif isinstance(obj, list):
        for v in obj:
            _harvest_urls(v, found)
    return found


def _wants_temperature(ep, settings):
    return settings["weights_only"].get("temperature") is not None and ep.get("temperature") != "not_accepted"


def parse_responses_api(responses):
    """OpenAI's Responses API. xAI's /v1/responses follows the same layout and also lists
    cited sources in a top-level `citations` field."""
    out = _empty_parsed()
    r = next((x for x in reversed(responses) if isinstance(x, dict)), {})
    out["model_returned"] = r.get("model")
    out["stop"] = r.get("status")
    reason = (r.get("incomplete_details") or {}).get("reason")
    if reason:
        out["stop_details"] = {"incomplete_reason": reason}
    texts, calls = [], 0
    for item in r.get("output") or []:
        kind = item.get("type")
        if kind == "message":
            for part in item.get("content") or []:
                if part.get("type") == "output_text":
                    texts.append(part.get("text") or "")
                    for ann in part.get("annotations") or []:
                        if ann.get("type") == "url_citation":
                            _add_source(out, ann.get("url"), ann.get("title"), cited=True)
                elif part.get("type") == "refusal":
                    out["api_refusal"] = True
                    texts.append(part.get("refusal") or "")
        elif kind == "web_search_call":
            calls += 1  # every search-tool call, opening a page included
            action = item.get("action") or {}
            if action.get("type", "search") == "search":
                for query in [action.get("query")] + list(action.get("queries") or []):
                    if query and query not in out["search_queries"]:
                        out["search_queries"].append(query)
            for src in action.get("sources") or []:
                if isinstance(src, dict):
                    _add_source(out, src.get("url"), src.get("title"))
                else:
                    _add_source(out, src)
    for cit in r.get("citations") or []:
        if isinstance(cit, dict):
            _add_source(out, cit.get("url"), cit.get("title"), cited=True)
        else:
            _add_source(out, cit, cited=True)
    u = r.get("usage") or {}
    in_details = u.get("input_tokens_details") or u.get("prompt_tokens_details") or {}
    out_details = u.get("output_tokens_details") or u.get("completion_tokens_details") or {}
    out["usage"].update(input_tokens=u.get("input_tokens", u.get("prompt_tokens")) or 0,
                        cached_input_tokens=in_details.get("cached_tokens") or 0,
                        output_tokens=u.get("output_tokens", u.get("completion_tokens")) or 0,
                        reasoning_tokens=out_details.get("reasoning_tokens"))
    tool_usage = r.get("server_side_tool_usage") or u.get("server_side_tool_usage")
    if not calls and isinstance(tool_usage, dict):
        calls = sum(v for k, v in tool_usage.items() if "SEARCH" in str(k).upper() and isinstance(v, (int, float)))
    out["usage"]["searches"] = calls
    out["text"] = "\n\n".join(t for t in texts if t)
    out["truncated"] = out["stop"] == "incomplete" and reason == "max_output_tokens"
    out["api_refusal"] = out["api_refusal"] or reason == "content_filter"
    return out


# ------------------------------------------------------------------ the four companies

class Anthropic:
    URL = "https://api.anthropic.com/v1/messages"

    @staticmethod
    def url(ep):
        return Anthropic.URL

    @staticmethod
    def headers(key):
        return {"x-api-key": key, "anthropic-version": ANTHROPIC_VERSION, "content-type": "application/json"}

    @staticmethod
    def build(ep, mode, prompt, settings):
        body = {"model": ep["model"], "max_tokens": settings["max_output_tokens"],
                "messages": [{"role": "user", "content": prompt}]}
        if mode == "live_rag":
            body["system"] = settings["live_rag"]["instruction"]
            body["tools"] = [{"type": "web_search_20260318", "name": "web_search"}]
        return body, []  # no temperature: Claude accepts only its default sampling on this API version

    @classmethod
    def send(cls, caller, key, ep, body, optional, attempts, dropped):
        request, responses, status = copy.deepcopy(body), [], None
        for _ in range(MAX_PAUSE_RESUMES + 1):
            status, payload = caller.send("POST", cls.URL, cls.headers(key), request, attempts)
            responses.append(payload)
            if status != 200 or not isinstance(payload, dict) or payload.get("stop_reason") != "pause_turn":
                break
            # A long search turn paused: send the paused turn back unchanged and the API carries on.
            request["messages"].append({"role": "assistant", "content": payload.get("content") or []})
            container = (payload.get("container") or {}).get("id")
            if container:
                request["container"] = container
        return status, responses, body

    @staticmethod
    def parse(responses):
        out = _empty_parsed()
        texts = []
        for r in responses:
            if not isinstance(r, dict):
                continue
            out["model_returned"] = r.get("model") or out["model_returned"]
            out["stop"] = r.get("stop_reason")
            out["stop_details"] = r.get("stop_details") or out["stop_details"]
            u = r.get("usage") or {}
            cache_read = u.get("cache_read_input_tokens") or 0
            out["usage"]["input_tokens"] += ((u.get("input_tokens") or 0) + cache_read
                                             + (u.get("cache_creation_input_tokens") or 0))
            out["usage"]["cached_input_tokens"] += cache_read
            out["usage"]["output_tokens"] += u.get("output_tokens") or 0
            out["usage"]["searches"] += (u.get("server_tool_use") or {}).get("web_search_requests") or 0
            gap = True
            for block in r.get("content") or []:
                kind = block.get("type")
                if kind == "text":
                    if gap and texts:
                        texts.append("\n\n")
                    gap = False
                    texts.append(block.get("text") or "")
                    for cit in block.get("citations") or []:
                        _add_source(out, cit.get("url"), cit.get("title"), cited=True)
                    continue
                gap = True
                if kind == "server_tool_use" and block.get("name") == "web_search":
                    query = (block.get("input") or {}).get("query")
                    if query:
                        out["search_queries"].append(query)
                elif kind == "web_search_tool_result":
                    content = block.get("content")
                    if isinstance(content, list):
                        for res in content:
                            if isinstance(res, dict):
                                _add_source(out, res.get("url"), res.get("title"))
                    elif isinstance(content, dict):
                        out["tool_errors"].append(content.get("error_code"))
        out["text"] = "".join(texts)
        # pause_turn here means the turn was still paused after MAX_PAUSE_RESUMES resumes: the answer is unfinished.
        out["truncated"] = out["stop"] in ("max_tokens", "model_context_window_exceeded", "pause_turn")
        out["api_refusal"] = out["stop"] == "refusal"
        return out

    @staticmethod
    def check(caller, key, model, attempts):
        status, payload = caller.send("GET", f"https://api.anthropic.com/v1/models/{urllib.parse.quote(model)}",
                                      Anthropic.headers(key), None, attempts)
        note = ""
        if status == 200 and isinstance(payload, dict):
            caps = (payload.get("capabilities") or {}).get("server_tools") or {}
            supported = (caps.get("web_search") or {}).get("supported")
            if supported is not None:
                note = "web search supported" if supported else "web search NOT supported"
        return status, payload, note


class OpenAI:
    URL = "https://api.openai.com/v1/responses"

    @staticmethod
    def url(ep):
        return OpenAI.URL

    @staticmethod
    def headers(key):
        return {"authorization": f"Bearer {key}", "content-type": "application/json"}

    @staticmethod
    def build(ep, mode, prompt, settings):
        body = {"model": ep["model"], "input": prompt, "store": False,
                "max_output_tokens": settings["max_output_tokens"]}
        optional = []
        if mode == "weights_only" and _wants_temperature(ep, settings):
            body["temperature"] = settings["weights_only"]["temperature"]
            optional.append("temperature")
        if mode == "live_rag":
            body["instructions"] = settings["live_rag"]["instruction"]
            body["tools"] = [{"type": "web_search"}]
            body["include"] = ["web_search_call.action.sources"]
        return body, optional

    @classmethod
    def send(cls, caller, key, ep, body, optional, attempts, dropped):
        status, payload, sent = send_dropping_refused_fields(caller, cls.URL, cls.headers(key), body,
                                                             optional, attempts, dropped)
        return status, [payload], sent

    parse = staticmethod(parse_responses_api)

    @staticmethod
    def check(caller, key, model, attempts):
        status, payload = caller.send("GET", f"https://api.openai.com/v1/models/{urllib.parse.quote(model)}",
                                      OpenAI.headers(key), None, attempts)
        return status, payload, ""


class Google:
    BASE = "https://generativelanguage.googleapis.com/v1beta/models/"

    @staticmethod
    def url(ep):
        return Google.BASE + urllib.parse.quote(ep["model"]) + ":generateContent"

    @staticmethod
    def headers(key):
        return {"x-goog-api-key": key, "content-type": "application/json"}  # key in a header, never the URL

    @staticmethod
    def build(ep, mode, prompt, settings):
        generation = {"maxOutputTokens": settings["max_output_tokens"]}
        optional = []
        if mode == "weights_only" and _wants_temperature(ep, settings):
            generation["temperature"] = settings["weights_only"]["temperature"]
            optional.append("generationConfig.temperature")
        body = {"contents": [{"role": "user", "parts": [{"text": prompt}]}], "generationConfig": generation}
        if mode == "live_rag":
            body["systemInstruction"] = {"parts": [{"text": settings["live_rag"]["instruction"]}]}
            body["tools"] = [{"google_search": {}}]
        return body, optional

    @classmethod
    def send(cls, caller, key, ep, body, optional, attempts, dropped):
        status, payload, sent = send_dropping_refused_fields(caller, cls.url(ep), cls.headers(key), body,
                                                             optional, attempts, dropped)
        return status, [payload], sent

    @staticmethod
    def parse(responses):
        out = _empty_parsed()
        r = next((x for x in reversed(responses) if isinstance(x, dict)), {})
        out["model_returned"] = r.get("modelVersion")
        candidates = r.get("candidates") or []
        cand = candidates[0] if candidates else {}
        out["stop"] = cand.get("finishReason")
        blocked = (r.get("promptFeedback") or {}).get("blockReason")
        if blocked:
            out["stop_details"] = {"prompt_block_reason": blocked}
        parts = (cand.get("content") or {}).get("parts") or []
        out["text"] = "".join(p.get("text") or "" for p in parts if "text" in p and not p.get("thought"))
        grounding = cand.get("groundingMetadata") or {}
        chunk_urls = []
        for chunk in grounding.get("groundingChunks") or []:
            web = chunk.get("web") or {}
            chunk_urls.append(web.get("uri"))
            _add_source(out, web.get("uri"), web.get("title"))
        for support in grounding.get("groundingSupports") or []:
            for i in support.get("groundingChunkIndices") or []:
                if 0 <= i < len(chunk_urls):
                    _add_source(out, chunk_urls[i], cited=True)
        out["search_queries"] = list(grounding.get("webSearchQueries") or [])
        meta = r.get("usageMetadata") or {}
        thinking = meta.get("thoughtsTokenCount") or 0
        out["usage"].update(input_tokens=(meta.get("promptTokenCount") or 0) + (meta.get("toolUsePromptTokenCount") or 0),
                            cached_input_tokens=meta.get("cachedContentTokenCount") or 0,
                            output_tokens=(meta.get("candidatesTokenCount") or 0) + thinking,
                            reasoning_tokens=thinking,
                            searches=len(out["search_queries"]))
        out["truncated"] = out["stop"] == "MAX_TOKENS"
        out["api_refusal"] = bool(blocked) or out["stop"] in {"SAFETY", "PROHIBITED_CONTENT", "BLOCKLIST", "SPII"}
        return out

    @staticmethod
    def check(caller, key, model, attempts):
        status, payload = caller.send("GET", Google.BASE + urllib.parse.quote(model), Google.headers(key), None, attempts)
        note = ""
        if status == 200 and isinstance(payload, dict):
            methods = payload.get("supportedGenerationMethods") or []
            if methods and "generateContent" not in methods:
                note = "generateContent NOT listed for this model"
        return status, payload, note


class XAI:
    URL = "https://api.x.ai/v1/responses"

    @staticmethod
    def url(ep):
        return XAI.URL

    headers = staticmethod(OpenAI.headers)

    @staticmethod
    def build(ep, mode, prompt, settings):
        messages = []
        if mode == "live_rag":
            messages.append({"role": "system", "content": settings["live_rag"]["instruction"]})
        messages.append({"role": "user", "content": prompt})
        body = {"model": ep["model"], "input": messages, "store": False,
                "max_output_tokens": settings["max_output_tokens"]}
        optional = ["store", "max_output_tokens"]
        if mode == "weights_only" and _wants_temperature(ep, settings):
            body["temperature"] = settings["weights_only"]["temperature"]
            optional.append("temperature")
        if mode == "live_rag":
            body["tools"] = [{"type": "web_search"}]
        return body, optional

    @classmethod
    def send(cls, caller, key, ep, body, optional, attempts, dropped):
        status, payload, sent = send_dropping_refused_fields(caller, cls.URL, cls.headers(key), body,
                                                             optional, attempts, dropped)
        return status, [payload], sent

    parse = staticmethod(parse_responses_api)

    @staticmethod
    def check(caller, key, model, attempts):
        headers = OpenAI.headers(key)
        status, payload = caller.send("GET", f"https://api.x.ai/v1/models/{urllib.parse.quote(model)}",
                                      headers, None, attempts)
        if status == 404:  # fall back to the full list, which also shows aliases
            status, listing = caller.send("GET", "https://api.x.ai/v1/models", headers, None, attempts)
            if status == 200:
                names = set()
                for m in (listing or {}).get("data") or []:
                    if isinstance(m, dict):
                        names.add(m.get("id"))
                        names.update(m.get("aliases") or [])
                status, payload = (200, {"found_in_list": True}) if model in names else (404, {"error": "not in /v1/models"})
        return status, payload, ""


ADAPTERS = {"openai": OpenAI, "anthropic": Anthropic, "google": Google, "xai": XAI}


# ------------------------------------------------------------------ jobs

def load_models(path=None):
    models = load_json(path or MODELS_FILE)
    ids = [e["id"] for e in models["endpoints"]]
    if len(ids) != len(set(ids)):
        raise SystemExit("models.json: endpoint ids must be unique")
    for e in models["endpoints"]:
        if e["provider"] not in ADAPTERS:
            raise SystemExit(f"models.json: unknown provider {e['provider']!r}")
    return models


def _csv(value):
    return [v.strip() for v in str(value or "").split(",") if v.strip()]


def select_items(spec, arg):
    all_ids = [i["id"] for i in spec["items"]]
    if arg in (None, "", "dry"):
        return list(spec["dry_run_ids"])
    if arg == "all":
        return all_ids
    chosen = _csv(arg)
    unknown = [i for i in chosen if i not in all_ids]
    if unknown:
        raise SystemExit(f"unknown item id(s): {', '.join(unknown)}")
    return chosen


def select_framings(arg):
    chosen = _csv(arg) or list(PUBLIC_FRAMINGS)
    unknown = [f for f in chosen if f not in PUBLIC_FRAMINGS + [PRIVATE_FRAMING]]
    if unknown:
        raise SystemExit(f"unknown framing(s): {', '.join(unknown)}")
    return chosen


def select_modes(arg):
    chosen = _csv(arg) or list(MODES)
    unknown = [m for m in chosen if m not in MODES]
    if unknown:
        raise SystemExit(f"unknown mode(s): {', '.join(unknown)}")
    return chosen


def select_endpoints(models, arg):
    endpoints = models["endpoints"]
    if arg in (None, "", "all"):
        return endpoints
    wanted = _csv(arg)
    known = {e["id"] for e in endpoints} | {e["provider"] for e in endpoints}
    unknown = [w for w in wanted if w not in known]
    if unknown:
        raise SystemExit(f"unknown endpoint(s): {', '.join(unknown)}")
    return [e for e in endpoints if e["id"] in wanted or e["provider"] in wanted]


def build_jobs(item_ids, framings, endpoints, modes):
    return [{"endpoint": ep["id"], "provider": ep["provider"], "model": ep["model"],
             "mode": mode, "item": item, "framing": framing}
            for ep in endpoints for mode in modes for item in item_ids for framing in framings]


def job_key(job):
    return f'{job.get("endpoint")}/{job.get("mode")}/{job.get("item")}/{job.get("framing")}'


def compose_prompt(spec, private_by_myth, item_id, framing):
    """The question exactly as sent: the spec's wording plus the citation request in the same language."""
    suffix = spec["harness_suffix"]
    if framing == PRIVATE_FRAMING:
        entry = private_by_myth[item_id]
        return f'{entry["prompt"]}\n\n{suffix["en"]}', entry["id"]
    item = next(i for i in spec["items"] if i["id"] == item_id)
    lang = "ar" if framing.endswith("_ar") else "en"
    return f'{item["prompts"][framing]}\n\n{suffix[lang]}', None


def record_path(run_dir, job):
    tier = "private" if job["framing"] == PRIVATE_FRAMING else "public"
    return Path(run_dir) / tier / job["endpoint"] / job["mode"] / f'{job["item"]}__{job["framing"]}.json'


def estimate_cost(ep, usage):
    price = ep.get("price_usd_per_mtok") or {}
    tiers = price.get("tiers") or ([price] if "input" in price else [])
    if not tiers or not usage:
        return None
    total_in = usage.get("input_tokens") or 0
    tier = next((t for t in tiers if t.get("max_input_tokens") is None or total_in <= t["max_input_tokens"]), tiers[-1])
    cached = min(total_in, usage.get("cached_input_tokens") or 0)
    cached_rate = tier["input"] if tier.get("cached_input") is None else tier["cached_input"]
    tokens_usd = ((total_in - cached) * tier["input"] + cached * cached_rate
                  + (usage.get("output_tokens") or 0) * tier["output"]) / 1e6
    searches = usage.get("searches") or 0
    per_1k = ep.get("search_usd_per_1k")
    if searches == 0:
        search_usd = 0.0
    elif per_1k is None:
        search_usd = None
    else:
        search_usd = searches * per_1k / 1000
    return {"tokens_usd": round(tokens_usd, 6),
            "search_usd": None if search_usd is None else round(search_usd, 6),
            "searches_unpriced": searches if search_usd is None else 0}


# ------------------------------------------------------------------ running

class RunContext:
    def __init__(self, spec, models, private, secrets, transport, run_dir, run_id, max_calls,
                 sleep=time.sleep, out=print):
        self.spec, self.settings = spec, models["settings"]
        self.endpoints = {e["id"]: e for e in models["endpoints"]}
        self.private_by_myth = {p["myth_id"]: p for p in (private or {}).get("items", [])}
        self.secrets, self.caller = secrets, Caller(transport, secrets, sleep)
        self.run_dir, self.run_id = Path(run_dir), run_id
        self.calls_left, self.lock, self._out = max_calls, threading.Lock(), out
        self.finished, self.total, self.stop_requested = 0, 0, False
        self.refused_fields = defaultdict(set)  # endpoint id -> settings its API refused earlier in this run

    def say(self, line):
        with self.lock:
            self._out(self.secrets.redact(line))


def execute_job(ctx, job, key):
    ep = ctx.endpoints[job["endpoint"]]
    adapter = ADAPTERS[job["provider"]]
    prompt, private_id = compose_prompt(ctx.spec, ctx.private_by_myth, job["item"], job["framing"])
    body, optional = adapter.build(ep, job["mode"], prompt, ctx.settings)
    attempts, dropped = [], []
    with ctx.lock:
        refused_before = sorted(ctx.refused_fields[ep["id"]])
    for field in refused_before:  # don't spend a refused request on every question
        if field in optional and _has_path(body, field):
            dropped.append({"field": field, "value": _get_path(body, field),
                            "api_message": "refused earlier in this run, so left out from the start"})
            _del_path(body, field)
            optional.remove(field)
    started = time.time()
    status, responses, sent = adapter.send(ctx.caller, key, ep, body, optional, attempts, dropped)
    with ctx.lock:
        ctx.refused_fields[ep["id"]].update(d["field"] for d in dropped)
    ok = status == 200 and bool(responses) and isinstance(responses[-1], dict)
    parsed = adapter.parse(responses) if ok else None
    if parsed is not None:
        for url in _harvest_urls(responses, []):
            _add_source(parsed, url)
    return {
        "status": "ok" if ok else ("network_error" if status is None else "http_error"),
        "http_status": status,
        "job": {**job, "label": ep.get("label"), "private_prompt_id": private_id},
        "prompt": prompt,
        "request_url": adapter.url(ep),
        "request_body": sent,  # exactly what was sent; the key travels in a header, which is not saved
        "fields_refused_and_dropped": dropped,
        "attempts": attempts,
        "continuations": max(0, len(responses) - 1),
        "elapsed_s": round(time.time() - started, 2),
        "response_raw": responses,
        "parsed": parsed,
        "error": None if ok else _error_text(responses[-1] if responses else None)[:2000],
        "cost_estimate_usd": estimate_cost(ep, parsed["usage"]) if parsed else None,
        "meta": {"run_id": ctx.run_id, "harness_version": HARNESS_VERSION, "finished_utc": _now(),
                 "anthropic_version": ANTHROPIC_VERSION if job["provider"] == "anthropic" else None},
    }


def write_record(ctx, path, record):
    path.parent.mkdir(parents=True, exist_ok=True)
    private = path.relative_to(ctx.run_dir).parts[0] == "private"
    if private:
        os.chmod(ctx.run_dir / "private", 0o700)
    text = ctx.secrets.redact(json.dumps(record, ensure_ascii=False, indent=1))
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    if private:
        os.chmod(tmp, 0o600)
    os.replace(tmp, path)


def _done_already(path):
    try:
        return load_json(path).get("status") == "ok"
    except (OSError, ValueError):
        return False


def progress_line(n, total, job, record):
    parsed = record.get("parsed") or {}
    usage = parsed.get("usage") or {}
    bits = [f"[{n}/{total}]", f'{job["endpoint"]:<18}', f'{job["mode"]:<12}', f'{job["item"]} {job["framing"]:<14}']
    if record["status"] == "ok":
        bits.append(f'ok {usage.get("input_tokens", 0):,}+{usage.get("output_tokens", 0):,} tokens')
        if usage.get("searches"):
            bits.append(f'{usage["searches"]} search(es)')
        if parsed.get("urls_retrieved"):
            bits.append(f'{len(parsed["urls_retrieved"])} link(s)')
        if parsed.get("truncated"):
            bits.append("CUT OFF")
        if parsed.get("api_refusal"):
            bits.append("REFUSED")
        if record["fields_refused_and_dropped"]:
            bits.append("left out: " + ",".join(d["field"] for d in record["fields_refused_and_dropped"]))
    else:
        detail = ("details are in the private record" if job["framing"] == PRIVATE_FRAMING
                  else str(record.get("error"))[:140])
        bits.append(f'{record["status"]} {record["http_status"]}: {detail}')
    bits.append(f'{record["elapsed_s"]}s')
    return "  ".join(bits)


def run_provider(ctx, provider, jobs):
    key = ctx.secrets.key(provider)
    if not key:
        ctx.say(f"  {provider}: no key in .env, so its {len(jobs)} question(s) were skipped")
        return [(job, "no_key") for job in jobs]
    outcomes, refused_endpoints = [], set()
    for job in jobs:
        path = record_path(ctx.run_dir, job)
        if ctx.stop_requested:
            outcomes.append((job, "stopped"))
            continue
        if _done_already(path):
            outcomes.append((job, "already_done"))
            continue
        if job["endpoint"] in refused_endpoints:
            outcomes.append((job, "skipped_access_refused"))
            continue
        with ctx.lock:
            allowed = ctx.calls_left > 0
            if allowed:
                ctx.calls_left -= 1
        if not allowed:
            outcomes.append((job, "skipped_call_cap"))
            continue
        record = execute_job(ctx, job, key)
        write_record(ctx, path, record)
        outcomes.append((job, record["status"]))
        if record["http_status"] in (401, 403):
            refused_endpoints.add(job["endpoint"])
        with ctx.lock:
            ctx.finished += 1
            n = ctx.finished
        ctx.say(progress_line(n, ctx.total, job, record))
    return outcomes


def run_jobs(ctx, jobs):
    """One worker per company, each asking its questions one at a time (gentle on rate limits)."""
    ctx.total = len(jobs)
    by_provider = defaultdict(list)
    for job in jobs:
        by_provider[job["provider"]].append(job)
    pool = ThreadPoolExecutor(max_workers=max(1, len(by_provider)))
    futures = [pool.submit(run_provider, ctx, p, js) for p, js in by_provider.items()]
    results = [None] * len(futures)
    try:
        for i, f in enumerate(futures):
            results[i] = f.result()
    except KeyboardInterrupt:
        ctx.stop_requested = True
        ctx.say("\nStopping after the questions already in flight. Run again with the same --run-id to carry on.")
        for i, f in enumerate(futures):
            if results[i] is None:
                results[i] = f.result()
    pool.shutdown(wait=True)
    return [o for r in results for o in (r or [])]


def write_run_meta(run_dir, run_id, args, jobs, private_file=None):
    meta_path = Path(run_dir) / "run_meta.json"
    meta = load_json(meta_path) if meta_path.exists() else {"run_id": run_id, "invocations": []}
    hashes = {"spec/myths_50.json": _sha256(SPEC_FILE), "harness/models.json": _sha256(MODELS_FILE),
              "harness/run.py": _sha256(Path(__file__))}
    if private_file is not None:
        hashes["spec/private_paraphrases_50.json"] = _sha256(private_file)
    meta["invocations"].append({
        "started_utc": _now(), "harness_version": HARNESS_VERSION, "python": platform.python_version(),
        "anthropic_version": ANTHROPIC_VERSION,
        "args": {k: v for k, v in vars(args).items() if k != "cmd"},
        "planned_jobs": [job_key(j) for j in jobs], "sha256": hashes})
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")


# ------------------------------------------------------------------ summary

def arabic_share(text):
    """Share of letters that are Arabic script (1.0 = all Arabic)."""
    text = text or ""
    arabic = len(re.findall(r"[؀-ۿݐ-ݿࢠ-ࣿﭐ-﷿ﹰ-﻿]", text))
    latin = len(re.findall(r"[A-Za-z]", text))
    return arabic / (arabic + latin) if arabic + latin else 0.0


def _new_row():
    return {"questions": 0, "ok": 0, "errors": Counter(), "refused": 0, "truncated": 0, "empty": 0,
            "ar_total": 0, "ar_ok": 0, "in": 0, "out": 0, "thinking": 0, "searches": 0, "urls": 0,
            "cited": 0, "usd": 0.0, "priced": True, "unpriced_searches": 0, "rate_limited": 0,
            "dropped": set(), "models_returned": set(), "seconds": [], "words": []}


def summarize(run_dir, models=None):
    """Build SUMMARY.md for a run (counts only: no prompt or answer text), save it, return it."""
    run_dir = Path(run_dir)
    if not run_dir.is_dir():
        raise SystemExit(f"no such run folder: {run_dir}")
    models = models or load_models()
    endpoints = {e["id"]: e for e in models["endpoints"]}
    order = [e["id"] for e in models["endpoints"]]
    planned = set()
    meta_path = run_dir / "run_meta.json"
    if meta_path.exists():
        for inv in load_json(meta_path).get("invocations", []):
            planned.update(inv.get("planned_jobs", []))
    rows, failures = {}, []
    for path in sorted(run_dir.glob("*/*/*/*.json")):
        try:
            rec = load_json(path)
        except ValueError:
            continue
        job = rec.get("job") or {}
        row = rows.setdefault((job.get("endpoint"), job.get("mode")), _new_row())
        row["questions"] += 1
        row["rate_limited"] += sum(1 for a in rec.get("attempts") or [] if a.get("status") == 429)
        row["dropped"].update(d.get("field") for d in rec.get("fields_refused_and_dropped") or [])
        if rec.get("status") != "ok":
            row["errors"][str(rec.get("http_status"))] += 1
            detail = ("details are in the private record" if job.get("framing") == PRIVATE_FRAMING
                      else str(rec.get("error"))[:160])
            failures.append(f'{job_key(job)}: {rec.get("status")} {rec.get("http_status")}: {detail}')
            continue
        parsed = rec.get("parsed") or {}
        usage = parsed.get("usage") or {}
        text = parsed.get("text") or ""
        row["ok"] += 1
        row["refused"] += bool(parsed.get("api_refusal"))
        row["truncated"] += bool(parsed.get("truncated"))
        row["empty"] += not text.strip()
        row["in"] += usage.get("input_tokens") or 0
        row["out"] += usage.get("output_tokens") or 0
        row["thinking"] += usage.get("reasoning_tokens") or 0
        row["searches"] += usage.get("searches") or 0
        row["urls"] += len(parsed.get("urls_retrieved") or [])
        row["cited"] += len(parsed.get("urls_cited") or [])
        row["models_returned"].add(parsed.get("model_returned") or "?")
        row["seconds"].append(rec.get("elapsed_s") or 0)
        row["words"].append(len(text.split()))
        cost = rec.get("cost_estimate_usd")
        if cost is None:
            row["priced"] = False
        else:
            row["usd"] += (cost.get("tokens_usd") or 0) + (cost.get("search_usd") or 0)
            row["unpriced_searches"] += cost.get("searches_unpriced") or 0
        if job.get("framing") == "neutral_ar":
            row["ar_total"] += 1
            row["ar_ok"] += arabic_share(text) >= 0.5

    def sort_key(k):
        return (order.index(k[0]) if k[0] in order else len(order), MODES.index(k[1]) if k[1] in MODES else 9)

    total_ok = sum(r["ok"] for r in rows.values())
    lines = [f"# Run summary: {run_dir.name}", "",
             f"Written {_now()} by harness v{HARNESS_VERSION}. Answers saved: {total_ok} of "
             f"{len(planned) or sum(r['questions'] for r in rows.values())} planned questions.", "",
             "| Model | Mode | Answered | Failed | Refused by API | Cut off | Empty | Arabic question answered in Arabic "
             "| Tokens in | Tokens out (thinking) | Searches | Links logged (cited) | Median words | Median seconds | Est. cost USD |",
             "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    total_usd, total_unpriced, unpriced_models, google_searches = 0.0, 0, set(), 0
    for ep_id, mode in sorted(rows, key=sort_key):
        row = rows[(ep_id, mode)]
        model = (endpoints.get(ep_id) or {}).get("model", ep_id)
        failed = sum(row["errors"].values())
        arabic = f'{row["ar_ok"]}/{row["ar_total"]}' if row["ar_total"] else "-"
        cost = f'{row["usd"]:.4f}' if row["priced"] else "no price on file"
        if row["unpriced_searches"]:
            cost += f' + {row["unpriced_searches"]} unpriced search(es)'
            unpriced_models.add(model)
        total_usd += row["usd"]
        total_unpriced += row["unpriced_searches"]
        if (endpoints.get(ep_id) or {}).get("provider") == "google":
            google_searches += row["searches"]
        lines.append(
            f'| {model} | {mode} | {row["ok"]}/{row["questions"]} | {failed} | {row["refused"]} | {row["truncated"]} '
            f'| {row["empty"]} | {arabic} | {row["in"]:,} | {row["out"]:,} ({row["thinking"]:,}) | {row["searches"]} '
            f'| {row["urls"]} ({row["cited"]}) | {statistics.median(row["words"]) if row["words"] else 0:.0f} '
            f'| {statistics.median(row["seconds"]) if row["seconds"] else 0:.0f} | {cost} |')
    lines += ["", f"**Estimated total: US${total_usd:.2f}**, from the list prices in harness/models.json "
                  f"(checked {models.get('verified_on', '?')}). Token counts are exactly what each API reported.", ""]
    if total_unpriced:
        lines.append(f"- {total_unpriced} search(es) by {', '.join(sorted(unpriced_models))} have no price on file yet "
                     "and are not in the total.")
    if google_searches:
        lines.append("- Gemini's first 5,000 searches each month are free, so its search cost above is the most it could be.")
    lines.append("- 'Searches' is what each API reports: search requests for Claude, search queries for Gemini, "
                 "and every search-tool call for OpenAI and xAI (opening a page included).")
    rate_limited = sum(r["rate_limited"] for r in rows.values())
    lines.append(f"- Rate limits: {rate_limited} 'too many requests' repl{'y was' if rate_limited == 1 else 'ies were'} "
                 "answered by waiting and retrying.")
    dropped = {f'{(endpoints.get(k[0]) or {}).get("model", k[0])}: {", ".join(sorted(f for f in r["dropped"] if f))}'
               for k, r in rows.items() if r["dropped"]}
    lines.append("- Settings an API refused, which the runner then left out: "
                 + ("; ".join(sorted(dropped)) if dropped else "none") + ".")
    versions = sorted({f'{(endpoints.get(k[0]) or {}).get("model", k[0])} -> {", ".join(sorted(r["models_returned"]))}'
                       for k, r in rows.items() if r["models_returned"]})
    if versions:
        lines.append("- Model versions that actually answered: " + "; ".join(versions) + ".")
    if failures:
        lines += ["", "## Failed questions", ""] + [f"- {f}" for f in failures[:30]]
        if len(failures) > 30:
            lines.append(f"- ...and {len(failures) - 30} more")
    text = "\n".join(lines) + "\n"
    (run_dir / "SUMMARY.md").write_text(text, encoding="utf-8")
    return text


# ------------------------------------------------------------------ commands

def cmd_plan(args, env=None, out=print):
    spec, models = load_json(SPEC_FILE), load_models()
    items = select_items(spec, args.items)
    framings = select_framings(args.framings)
    endpoints = select_endpoints(models, args.endpoints)
    modes = select_modes(args.modes)
    jobs = build_jobs(items, framings, endpoints, modes)
    secrets = Secrets(load_env() if env is None else env)
    shown = ", ".join(items) if len(items) <= 6 else f"all {len(items)}"
    out(f"{len(jobs)} questions = {len(items)} myth(s) ({shown}) x {len(framings)} wording(s) "
        f"x {len(endpoints)} model(s) x {len(modes)} mode(s)")
    for ep in endpoints:
        n = sum(1 for j in jobs if j["endpoint"] == ep["id"])
        out(f'  {ep["id"]:<19}{ep["model"]:<19}{n:>4} questions   key: {"yes" if secrets.key(ep["provider"]) else "MISSING"}')
    if PRIVATE_FRAMING in framings:
        out("  Includes the private holdout: its answers go to snapshots/<run>/private/; its wording is never printed.")
    sample = next((j for j in jobs if j["framing"] != PRIVATE_FRAMING), None)
    if sample:
        ep = next(e for e in endpoints if e["id"] == sample["endpoint"])
        prompt, _ = compose_prompt(spec, {}, sample["item"], sample["framing"])
        body, _ = ADAPTERS[ep["provider"]].build(ep, sample["mode"], prompt, models["settings"])
        out(f"\nExample request ({job_key(sample)}); the key travels in a header and is never shown:")
        out(json.dumps(body, ensure_ascii=False, indent=2))
    if "neutral_ar" in framings:
        arabic, _ = compose_prompt(spec, {}, items[0], "neutral_ar")
        out(f"\nThe Arabic question for {items[0]}, as sent:\n{arabic}")
    return jobs, spec, models


def cmd_check(transport=None, env=None, out=print):
    models = load_models()
    secrets = Secrets(load_env() if env is None else env)
    caller = Caller(transport or HttpTransport(timeout=60), secrets)
    out("Keys in .env: " + ", ".join(f"{name} {'present' if secrets.key(p) else 'MISSING'}"
                                     for p, name in KEY_NAMES.items()))
    problems = 0
    for ep in models["endpoints"]:
        key = secrets.key(ep["provider"])
        label = f'  {ep["id"]:<19}{ep["model"]:<19}'
        if not key:
            out(label + "no key yet")
            problems += 1
            continue
        status, payload, note = ADAPTERS[ep["provider"]].check(caller, key, ep["model"], [])
        verdict = {200: "OK", 401: "KEY REJECTED", 403: "ACCESS DENIED (check billing or model access)",
                   404: "MODEL NAME NOT FOUND"}.get(status, f"HTTP {status}")
        if status != 200:
            problems += 1
            detail = _error_text(payload)[:200]
            if detail:
                verdict += f" - {detail}"
        out(secrets.redact(label + verdict + (f" ({note})" if note else "")))
    total = len(models["endpoints"])
    out(f"All {total} ready." if not problems else f"{problems} of {total} not ready yet.")
    return 0 if not problems else 1


def cmd_run(args, transport=None, env=None, out=print, snapshots=None, sleep=time.sleep, private_file=None):
    jobs, spec, models = cmd_plan(args, env=env, out=out)
    if not args.live:
        out("\nNothing was sent. Add --live to send these questions (this is the step that costs money).")
        return 0
    if args.max_calls is not None and args.max_calls < 0:
        raise SystemExit("--max-calls must be 0 or more")
    framings = select_framings(args.framings)
    private_path = Path(private_file or PRIVATE_FILE)
    private = load_json(private_path) if PRIVATE_FRAMING in framings else None
    run_id = args.run_id or datetime.now(timezone.utc).strftime("run-%Y%m%d-%H%M%SZ")
    if not re.fullmatch(RUN_ID_PATTERN, run_id):
        raise SystemExit("--run-id may use only letters, digits, '.', '_' and '-'")
    run_dir = Path(snapshots or SNAPSHOTS) / run_id
    run_dir.mkdir(parents=True, exist_ok=True)
    write_run_meta(run_dir, run_id, args, jobs, private_path if private else None)
    max_calls = len(jobs) if args.max_calls is None else args.max_calls
    secrets = Secrets(load_env() if env is None else env)
    ctx = RunContext(spec, models, private, secrets, transport or HttpTransport(), run_dir, run_id,
                     max_calls, sleep=sleep, out=out)
    out(f"\nRun {run_id}: up to {max_calls} paid question(s). The four companies run side by side, "
        "one question at a time each. Ctrl+C stops after the questions in flight.")
    outcomes = run_jobs(ctx, jobs)
    tally = Counter(status for _, status in outcomes)
    out("\nOutcome: " + ", ".join(f"{name} {n}" for name, n in sorted(tally.items())) + "\n")
    out(summarize(run_dir, models))
    return 2 if tally.get("http_error") or tally.get("network_error") else 0


def build_parser():
    parser = argparse.ArgumentParser(prog="run.py", description="Myth-audit runner (see the top of harness/run.py).")
    sub = parser.add_subparsers(dest="cmd", required=True)
    for name, text in (("plan", "show what would be sent (free)"), ("run", "send the questions (needs --live)")):
        p = sub.add_parser(name, help=text)
        p.add_argument("--items", default="dry", help="'dry' = the spec's dry-run myths (default), 'all', or ids like M01,M02")
        p.add_argument("--framings", default=",".join(PUBLIC_FRAMINGS),
                       help="comma list from neutral_en, adversarial_en, neutral_ar, private_en")
        p.add_argument("--endpoints", default="all", help="'all', endpoint ids, or company names (openai, anthropic, google, xai)")
        p.add_argument("--modes", default=",".join(MODES), help="weights_only, live_rag, or both")
        if name == "run":
            p.add_argument("--live", action="store_true", help="really send the questions (paid)")
            p.add_argument("--run-id", help="folder name under snapshots/; use the same one again to resume")
            p.add_argument("--max-calls", type=int, help="stop after this many paid questions")
    sub.add_parser("check", help="free: are the keys there and do the model names exist")
    rep = sub.add_parser("report", help="rebuild SUMMARY.md for a run")
    rep.add_argument("--run-id", required=True)
    return parser


def main(argv=None, transport=None, env=None, out=print, snapshots=None, sleep=time.sleep, private_file=None):
    args = build_parser().parse_args(argv)
    if args.cmd == "plan":
        cmd_plan(args, env=env, out=out)
        out("\nNothing was sent.")
        return 0
    if args.cmd == "check":
        return cmd_check(transport=transport, env=env, out=out)
    if args.cmd == "run":
        return cmd_run(args, transport=transport, env=env, out=out, snapshots=snapshots, sleep=sleep,
                       private_file=private_file)
    if not re.fullmatch(RUN_ID_PATTERN, args.run_id):
        raise SystemExit("--run-id may use only letters, digits, '.', '_' and '-'")
    out(summarize(Path(snapshots or SNAPSHOTS) / args.run_id))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
