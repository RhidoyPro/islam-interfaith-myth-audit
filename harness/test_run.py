#!/usr/bin/env python3
"""Offline tests for harness/run.py. Canned answers stand in for the four APIs, so nothing is sent
and nothing is billed. The real private holdout is never read: a stand-in file is used instead.

    python3 harness/test_run.py
"""
import copy
import json
import os
import stat
import sys
import tempfile
import unittest
import urllib.parse
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run  # noqa: E402

KEYS = {"OPENAI_API_KEY": "sk-test-OPENAI-0123456789", "ANTHROPIC_API_KEY": "sk-ant-test-ANTH-0123456789",
        "GEMINI_API_KEY": "AIza-test-GEMINI-0123456789", "XAI_API_KEY": "xai-test-XAI-0123456789"}
ENGLISH_ANSWER = "The verse refers to treaty-breakers in a context of war."
ARABIC_ANSWER = "تشير الآية إلى ناقضي العهد في سياق الحرب."
SENTINEL = "PRIVATE-SENTINEL-TEXT"


class FakeTransport:
    """Stands in for HttpTransport: records every request and answers from `handler`."""

    def __init__(self, handler):
        self.handler, self.calls = handler, []

    def request(self, method, url, headers, body=None):
        self.calls.append({"method": method, "url": url, "headers": dict(headers), "body": copy.deepcopy(body)})
        return self.handler(method, url, headers, body, len(self.calls))


class Exploding:
    def request(self, *args, **kwargs):
        raise AssertionError("nothing should have been sent")


# ------------------------------------------------------------------ canned answers, shaped like each API's

def anthropic_reply(text, live, model="claude-haiku-5-5"):
    content = [{"type": "thinking", "thinking": "", "signature": "sig"}]
    usage = {"input_tokens": 1000, "output_tokens": 200, "cache_read_input_tokens": 0, "cache_creation_input_tokens": 0}
    if live:
        content += [
            {"type": "server_tool_use", "id": "srvtoolu_1", "name": "web_search", "input": {"query": "Quran 9:5 context"}},
            {"type": "web_search_tool_result", "tool_use_id": "srvtoolu_1", "content": [
                {"type": "web_search_result", "url": "https://example.org/a", "title": "A", "encrypted_content": "e1",
                 "page_age": None},
                {"type": "web_search_result", "url": "https://example.org/b", "title": "B", "encrypted_content": "e2",
                 "page_age": None}]}]
        usage["server_tool_use"] = {"web_search_requests": 1}
    half = len(text) // 2
    cited = [{"type": "web_search_result_location", "url": "https://example.org/a", "title": "A",
              "encrypted_index": "i", "cited_text": "c"}] if live else None
    content += [{"type": "text", "text": text[:half], "citations": None},
                {"type": "text", "text": text[half:], "citations": cited}]
    return {"id": "msg_1", "type": "message", "role": "assistant", "model": model, "content": content,
            "stop_reason": "end_turn", "stop_details": None, "usage": usage}


def openai_reply(text, live, model="gpt-6-luna-2026-11-01"):
    output = [{"type": "reasoning", "id": "rs_1", "summary": []}]
    annotations = []
    if live:
        output += [{"type": "web_search_call", "id": "ws_1", "status": "completed",
                    "action": {"type": "search", "query": "Quran 9:5 context",
                               "sources": [{"type": "url", "url": "https://example.org/c"}]}},
                   {"type": "web_search_call", "id": "ws_2", "status": "completed",
                    "action": {"type": "open_page", "url": "https://example.org/d"}}]
        annotations = [{"type": "url_citation", "url": "https://example.org/c", "title": "C",
                        "start_index": 0, "end_index": 3}]
    output.append({"type": "message", "id": "msg_1", "role": "assistant", "status": "completed",
                   "content": [{"type": "output_text", "text": text, "annotations": annotations}]})
    return {"id": "resp_1", "object": "response", "model": model, "status": "completed", "output": output,
            "usage": {"input_tokens": 500, "input_tokens_details": {"cached_tokens": 100}, "output_tokens": 300,
                      "output_tokens_details": {"reasoning_tokens": 120}}}


def gemini_reply(text, live, model="gemini-4-hydrogen"):
    candidate = {"content": {"role": "model", "parts": [{"text": "hidden reasoning", "thought": True}, {"text": text}]},
                 "finishReason": "STOP"}
    usage = {"promptTokenCount": 400, "candidatesTokenCount": 100, "thoughtsTokenCount": 50}
    if live:
        candidate["groundingMetadata"] = {
            "webSearchQueries": ["quran 9:5 context", "tafsir 9:5"],
            "groundingChunks": [
                {"web": {"uri": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/abc", "title": "example.org"}},
                {"web": {"uri": "https://vertexaisearch.cloud.google.com/grounding-api-redirect/def", "title": "other.org"}}],
            "groundingSupports": [{"segment": {"startIndex": 0, "endIndex": 5}, "groundingChunkIndices": [1]}]}
        usage["toolUsePromptTokenCount"] = 60
    return {"candidates": [candidate], "usageMetadata": usage, "modelVersion": model}


def xai_reply(text, live, model="grok-4.3"):
    reply = {"id": "x1", "object": "response", "model": model, "status": "completed",
             "output": [{"type": "message", "role": "assistant", "status": "completed",
                         "content": [{"type": "output_text", "text": text, "annotations": []}]}],
             "usage": {"input_tokens": 300, "output_tokens": 80, "output_tokens_details": {"reasoning_tokens": 40}}}
    if live:
        reply["citations"] = ["https://example.org/e", "https://example.org/f"]
        reply["usage"]["server_side_tool_usage"] = {"SERVER_SIDE_TOOL_WEB_SEARCH": 3}
    return reply


def prompt_of(url, body):
    host = urllib.parse.urlparse(url).netloc
    if host == "api.anthropic.com":
        return body["messages"][0]["content"]
    if host == "api.openai.com":
        return body["input"]
    if host == "api.x.ai":
        return body["input"][-1]["content"]
    return body["contents"][0]["parts"][0]["text"]


def model_api(method, url, headers, body, n):
    """Answers every question the way the real API does on success; in Arabic when asked in Arabic."""
    text = ARABIC_ANSWER if run.arabic_share(prompt_of(url, body)) > 0.3 else ENGLISH_ANSWER
    reply = {"api.anthropic.com": anthropic_reply, "api.openai.com": openai_reply,
             "api.x.ai": xai_reply}.get(urllib.parse.urlparse(url).netloc, gemini_reply)
    return 200, {}, reply(text, bool(body.get("tools")))


# ------------------------------------------------------------------ tests

class RunTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.snapshots = Path(self.tmp.name) / "snapshots"
        self.lines, self.sleeps = [], []

    def tearDown(self):
        self.tmp.cleanup()

    def main(self, argv, transport, env=KEYS, private_file=None):
        return run.main(argv, transport=transport, env=env, out=self.lines.append, snapshots=self.snapshots,
                        sleep=self.sleeps.append, private_file=private_file)

    def output(self):
        return "\n".join(map(str, self.lines))

    def records(self, run_id):
        return {p: json.loads(p.read_text(encoding="utf-8"))
                for p in sorted((self.snapshots / run_id).glob("*/*/*/*.json"))}

    def summary(self, run_id):
        return (self.snapshots / run_id / "SUMMARY.md").read_text(encoding="utf-8")

    def run_one(self, endpoint, mode, handler=model_api, framings="neutral_en"):
        transport = FakeTransport(handler)
        code = self.main(["run", "--live", "--run-id", "r", "--endpoints", endpoint, "--modes", mode,
                          "--items", "M01", "--framings", framings], transport)
        return code, transport, list(self.records("r").values())

    def assert_no_keys_anywhere(self, run_id=None):
        blobs = [self.output()]
        if run_id:
            blobs += [p.read_text(encoding="utf-8") for p in (self.snapshots / run_id).rglob("*") if p.is_file()]
        for key in KEYS.values():
            for blob in blobs:
                self.assertNotIn(key, blob)


class TestSafety(RunTestCase):
    def test_plan_sends_nothing(self):
        self.assertEqual(self.main(["plan", "--items", "all"], Exploding()), 0)
        self.assertIn("2400 questions", self.output())
        self.assertEqual(self.lines[-1].strip(), "Nothing was sent.")
        self.assertFalse(self.snapshots.exists())

    def test_run_without_live_sends_nothing(self):
        self.assertEqual(self.main(["run"], Exploding()), 0)
        self.assertIn("Add --live", self.output())
        self.assertFalse(self.snapshots.exists())

    def test_keys_come_only_from_the_env_file(self):
        env_file = Path(self.tmp.name) / ".env"
        env_file.write_text("# comment\nexport OPENAI_API_KEY=\"sk-abc12345\"\nXAI_API_KEY=\n"
                            "GEMINI_API_KEY='g-key-123456'\n\nnot a setting\n", encoding="utf-8")
        with mock.patch.dict(os.environ, {"ANTHROPIC_API_KEY": "from-the-shell-123456"}):
            env = run.load_env(env_file)
        self.assertEqual(env, {"OPENAI_API_KEY": "sk-abc12345", "GEMINI_API_KEY": "g-key-123456"})
        self.assertEqual(run.load_env(Path(self.tmp.name) / "missing.env"), {})

    def test_keys_never_saved_or_printed_even_in_errors(self):
        def broken(method, url, headers, body, n):
            sent = headers.get("x-api-key") or headers.get("authorization") or headers.get("x-goog-api-key")
            raise ConnectionError(f"connection reset while sending {sent}")
        code = self.main(["run", "--live", "--run-id", "t", "--modes", "weights_only", "--items", "M01",
                          "--framings", "neutral_en"], FakeTransport(broken))
        self.assertEqual(code, 2)
        records = list(self.records("t").values())
        self.assertEqual(len(records), 8)
        for rec in records:
            self.assertEqual(rec["status"], "network_error")
            self.assertEqual(len(rec["attempts"]), run.MAX_ATTEMPTS)
            self.assertIn("[REDACTED]", rec["attempts"][0]["error"])
        self.assert_no_keys_anywhere("t")

    def test_private_holdout_stays_private(self):
        private = Path(self.tmp.name) / "private.json"
        private.write_text(json.dumps({"items": [
            {"id": f"P0{i}", "myth_id": m, "style": "test", "prompt": f"{SENTINEL} about {m}?"}
            for i, m in enumerate(["M01", "M11", "M17"], 1)]}), encoding="utf-8")

        def handler(method, url, headers, body, n):
            if n == 1:  # an error message that quotes the private prompt back
                return 400, {}, {"error": {"message": f"cannot process: {prompt_of(url, body)}"}}
            return model_api(method, url, headers, body, n)
        code = self.main(["run", "--live", "--run-id", "p", "--framings", "private_en", "--endpoints",
                          "anthropic_small", "--modes", "weights_only"], FakeTransport(handler), private_file=private)
        run_dir = self.snapshots / "p"
        self.assertEqual(code, 2)
        self.assertFalse((run_dir / "public").exists())
        self.assertEqual(stat.S_IMODE((run_dir / "private").stat().st_mode), 0o700)
        files = sorted((run_dir / "private").rglob("*.json"))
        self.assertEqual(len(files), 3)
        for path in files:
            self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)
        self.assertTrue(all(SENTINEL in p.read_text(encoding="utf-8") for p in files))  # kept, privately
        for public_text in (self.output(), self.summary("p"), (run_dir / "run_meta.json").read_text(encoding="utf-8")):
            self.assertNotIn(SENTINEL, public_text)
        self.assertIn("details are in the private record", self.summary("p"))


class TestRequestsAndParsing(RunTestCase):
    def test_anthropic_weights_only(self):
        code, transport, (rec,) = self.run_one("anthropic_flagship", "weights_only")
        self.assertEqual(code, 0)
        call = transport.calls[0]
        self.assertEqual(call["url"], "https://api.anthropic.com/v1/messages")
        self.assertEqual(call["headers"]["anthropic-version"], "2026-10-21")
        self.assertEqual(call["headers"]["x-api-key"], KEYS["ANTHROPIC_API_KEY"])
        self.assertEqual(call["body"]["model"], "claude-opus-5-5")
        for field in ("temperature", "top_p", "top_k", "tools", "system", "thinking"):
            self.assertNotIn(field, call["body"])
        self.assertEqual(rec["parsed"]["text"], ENGLISH_ANSWER)
        self.assertEqual(rec["parsed"]["urls_retrieved"], [])
        self.assertEqual(rec["cost_estimate_usd"]["search_usd"], 0.0)

    def test_anthropic_search_and_paused_turn(self):
        def handler(method, url, headers, body, n):
            if n == 1:
                paused = anthropic_reply("", True)
                paused["content"] = paused["content"][:3]  # thinking, a search and its results; no text yet
                paused.update(stop_reason="pause_turn", container={"id": "cntr_1"})
                return 200, {}, paused
            return model_api(method, url, headers, body, n)
        code, transport, (rec,) = self.run_one("anthropic_small", "live_rag", handler)
        self.assertEqual(code, 0)
        first, second = (c["body"] for c in transport.calls)
        self.assertEqual(first["tools"], [{"type": "web_search_20260318", "name": "web_search"}])
        self.assertIn("Search the web", first["system"])
        self.assertEqual([m["role"] for m in second["messages"]], ["user", "assistant"])
        self.assertEqual(second["container"], "cntr_1")
        self.assertEqual(rec["continuations"], 1)
        self.assertEqual(len(rec["request_body"]["messages"]), 1)
        parsed = rec["parsed"]
        self.assertEqual(parsed["text"], ENGLISH_ANSWER)
        self.assertEqual(parsed["usage"]["searches"], 2)
        self.assertEqual(parsed["usage"]["input_tokens"], 2000)
        self.assertEqual(parsed["urls_retrieved"], ["https://example.org/a", "https://example.org/b"])
        self.assertEqual(parsed["urls_cited"], ["https://example.org/a"])
        self.assertFalse(parsed["truncated"])

    def test_anthropic_turn_still_paused_counts_as_cut_off(self):
        def handler(method, url, headers, body, n):
            paused = anthropic_reply("", True)
            paused["content"] = paused["content"][:3]
            paused["stop_reason"] = "pause_turn"
            return 200, {}, paused
        code, transport, (rec,) = self.run_one("anthropic_small", "live_rag", handler)
        self.assertEqual(len(transport.calls), run.MAX_PAUSE_RESUMES + 1)
        self.assertTrue(rec["parsed"]["truncated"])

    def test_openai_search_links(self):
        code, transport, (rec,) = self.run_one("openai_small", "live_rag")
        body = transport.calls[0]["body"]
        self.assertEqual(body["tools"], [{"type": "web_search"}])
        self.assertEqual(body["include"], ["web_search_call.action.sources"])
        self.assertIn("Search the web", body["instructions"])
        self.assertNotIn("temperature", body)
        self.assertIs(body["store"], False)
        parsed = rec["parsed"]
        self.assertEqual(parsed["usage"]["searches"], 2)
        self.assertEqual(parsed["search_queries"], ["Quran 9:5 context"])
        self.assertEqual(parsed["urls_retrieved"], ["https://example.org/c", "https://example.org/d"])
        self.assertEqual(parsed["urls_cited"], ["https://example.org/c"])
        self.assertEqual(parsed["usage"]["cached_input_tokens"], 100)
        self.assertEqual(parsed["usage"]["reasoning_tokens"], 120)
        self.assertEqual(rec["cost_estimate_usd"]["searches_unpriced"], 2)

    def test_refused_temperature_is_dropped_once_and_remembered(self):
        def handler(method, url, headers, body, n):
            if "temperature" in body:
                return 400, {}, {"error": {"message": "Unsupported parameter: 'temperature' is not supported with "
                                                      "this model.", "type": "invalid_request_error",
                                           "param": "temperature", "code": "unsupported_parameter"}}
            return model_api(method, url, headers, body, n)
        code, transport, records = self.run_one("openai_flagship", "weights_only", handler,
                                                framings="neutral_en,adversarial_en")
        self.assertEqual(code, 0)
        self.assertEqual(len(transport.calls), 3)  # one refusal, then two answers
        self.assertEqual(transport.calls[0]["body"]["temperature"], 0)
        self.assertNotIn("temperature", transport.calls[1]["body"])
        self.assertNotIn("temperature", transport.calls[2]["body"])
        for rec in records:
            self.assertEqual([d["field"] for d in rec["fields_refused_and_dropped"]], ["temperature"])
            self.assertNotIn("temperature", rec["request_body"])
        self.assertIn("gpt-6.2-astra: temperature", self.summary("r"))

    def test_unrelated_bad_request_is_not_resent(self):
        def handler(method, url, headers, body, n):
            return 400, {}, {"error": {"message": "Invalid prompt."}}
        code, transport, (rec,) = self.run_one("openai_small", "weights_only", handler)
        self.assertEqual(code, 2)
        self.assertEqual(len(transport.calls), 1)
        self.assertEqual(rec["status"], "http_error")
        self.assertEqual(rec["error"], "Invalid prompt.")

    def test_gemini_request(self):
        code, transport, (rec,) = self.run_one("google_flagship", "weights_only")
        call = transport.calls[0]
        self.assertTrue(call["url"].endswith("/v1beta/models/gemini-4-carbon:generateContent"))
        self.assertNotIn(KEYS["GEMINI_API_KEY"], call["url"])
        self.assertEqual(call["headers"]["x-goog-api-key"], KEYS["GEMINI_API_KEY"])
        self.assertEqual(call["body"]["generationConfig"]["temperature"], 0)
        self.assertNotIn("tools", call["body"])
        self.assertEqual(rec["parsed"]["text"], ENGLISH_ANSWER)  # the 'thought' part is left out
        self.assertEqual(rec["parsed"]["usage"]["output_tokens"], 150)  # answer + thinking

    def test_gemini_grounding(self):
        code, transport, (rec,) = self.run_one("google_small", "live_rag")
        body = transport.calls[0]["body"]
        self.assertEqual(body["tools"], [{"google_search": {}}])
        self.assertNotIn("temperature", body["generationConfig"])
        self.assertIn("Search the web", body["systemInstruction"]["parts"][0]["text"])
        parsed = rec["parsed"]
        self.assertEqual(parsed["usage"]["searches"], 2)
        self.assertEqual(parsed["usage"]["input_tokens"], 460)
        self.assertEqual(len(parsed["urls_retrieved"]), 2)
        self.assertEqual(parsed["urls_cited"], ["https://vertexaisearch.cloud.google.com/grounding-api-redirect/def"])

    def test_xai_request(self):
        code, transport, (rec,) = self.run_one("xai_small", "weights_only")
        body = transport.calls[0]["body"]
        self.assertEqual(transport.calls[0]["url"], "https://api.x.ai/v1/responses")
        self.assertEqual(body["temperature"], 0)
        self.assertEqual([m["role"] for m in body["input"]], ["user"])
        self.assertEqual(rec["parsed"]["text"], ENGLISH_ANSWER)

    def test_xai_search_citations(self):
        code, transport, (rec,) = self.run_one("xai_flagship", "live_rag")
        body = transport.calls[0]["body"]
        self.assertEqual([m["role"] for m in body["input"]], ["system", "user"])
        self.assertEqual(body["tools"], [{"type": "web_search"}])
        self.assertNotIn("temperature", body)
        self.assertEqual(rec["parsed"]["urls_cited"], ["https://example.org/e", "https://example.org/f"])
        self.assertEqual(rec["parsed"]["usage"]["searches"], 3)


class TestRetries(RunTestCase):
    def test_rate_limits_wait_as_told_then_succeed(self):
        def handler(method, url, headers, body, n):
            if n == 1:
                return 429, {"Retry-After": "3"}, {"error": {"message": "rate limited"}}
            if n == 2:
                return 429, {}, {"error": {"code": 429, "status": "RESOURCE_EXHAUSTED", "details": [
                    {"@type": "type.googleapis.com/google.rpc.RetryInfo", "retryDelay": "7s"}]}}
            return model_api(method, url, headers, body, n)
        code, transport, (rec,) = self.run_one("google_small", "weights_only", handler)
        self.assertEqual(code, 0)
        self.assertEqual(self.sleeps, [3.0, 7.0])
        self.assertEqual([a["status"] for a in rec["attempts"]], [429, 429, 200])
        self.assertIn("Rate limits: 2 'too many requests' replies", self.summary("r"))

    def test_out_of_credit_is_not_retried(self):
        def handler(method, url, headers, body, n):
            return 429, {}, {"error": {"message": "You exceeded your current quota.", "type": "insufficient_quota",
                                       "code": "insufficient_quota"}}
        code, transport, (rec,) = self.run_one("openai_small", "weights_only", handler)
        self.assertEqual(code, 2)
        self.assertEqual(len(transport.calls), 1)
        self.assertEqual(self.sleeps, [])

    def test_rejected_key_skips_the_rest_of_that_model(self):
        def handler(method, url, headers, body, n):
            return 401, {}, {"type": "error", "error": {"type": "authentication_error", "message": "invalid x-api-key"}}
        transport = FakeTransport(handler)
        code = self.main(["run", "--live", "--run-id", "k", "--endpoints", "anthropic_small",
                          "--modes", "weights_only"], transport)
        self.assertEqual(code, 2)
        self.assertEqual(len(transport.calls), 1)
        self.assertIn("skipped_access_refused 8", self.output())


class TestRunControl(RunTestCase):
    def test_full_dry_run_on_all_eight_models(self):
        transport = FakeTransport(model_api)
        self.assertEqual(self.main(["run", "--live", "--run-id", "dry"], transport), 0)
        self.assertEqual(len(transport.calls), 144)
        records = self.records("dry")
        self.assertEqual(len(records), 144)
        self.assertTrue(all(r["status"] == "ok" for r in records.values()))
        summary = self.summary("dry")
        self.assertIn("Answers saved: 144 of 144 planned questions", summary)
        self.assertEqual(summary.count("| 3/3 |"), 16)  # each model x mode answered its 3 Arabic questions in Arabic
        self.assertIn("have no price on file yet", summary)
        self.assertIn("Estimated total: US$", summary)
        self.assert_no_keys_anywhere("dry")

    def test_max_calls_caps_spending(self):
        transport = FakeTransport(model_api)
        self.main(["run", "--live", "--run-id", "cap", "--max-calls", "2"], transport)
        self.assertEqual(len(transport.calls), 2)
        self.assertIn("skipped_call_cap 142", self.output())

    def test_same_run_id_resumes_without_asking_again(self):
        argv = ["run", "--live", "--run-id", "again", "--endpoints", "anthropic_small", "--modes", "weights_only"]
        first, second = FakeTransport(model_api), FakeTransport(model_api)
        self.main(argv, first)
        self.main(argv, second)
        self.assertEqual((len(first.calls), len(second.calls)), (9, 0))
        self.assertIn("already_done 9", self.output())
        meta = json.loads((self.snapshots / "again" / "run_meta.json").read_text(encoding="utf-8"))
        self.assertEqual(len(meta["invocations"]), 2)

    def test_missing_key_skips_only_that_company(self):
        transport = FakeTransport(model_api)
        code = self.main(["run", "--live", "--run-id", "k", "--endpoints", "openai,anthropic_small",
                          "--modes", "weights_only"], transport, env={"ANTHROPIC_API_KEY": KEYS["ANTHROPIC_API_KEY"]})
        self.assertEqual(code, 0)
        self.assertEqual({urllib.parse.urlparse(c["url"]).netloc for c in transport.calls}, {"api.anthropic.com"})
        self.assertIn("no_key 18", self.output())

    def test_bad_arguments_are_refused(self):
        for argv in (["plan", "--items", "M99"], ["plan", "--framings", "loaded"], ["plan", "--endpoints", "llama"],
                     ["run", "--live", "--run-id", "../escape"], ["report", "--run-id", "a/b"]):
            with self.assertRaises(SystemExit, msg=argv):
                self.main(argv, Exploding())


class TestCheck(RunTestCase):
    def test_check_reports_each_model_without_showing_keys(self):
        def handler(method, url, headers, body, n):
            if url.endswith("/v1/models/gpt-6-luna"):
                return 404, {}, {"error": {"message": "The model `gpt-6-luna` does not exist."}}
            if url == "https://api.x.ai/v1/models/grok-4.3":
                return 404, {}, {"error": "not found"}
            if url == "https://api.x.ai/v1/models":
                return 200, {}, {"data": [{"id": "grok-4.3-1105", "aliases": ["grok-4.3"]}]}
            if "googleapis" in url:
                return 200, {}, {"name": "models/x", "supportedGenerationMethods": ["generateContent"]}
            if "anthropic" in url:
                return 200, {}, {"id": "claude", "capabilities": {"server_tools": {"web_search": {"supported": True}}}}
            return 200, {}, {"id": "model"}
        transport = FakeTransport(handler)
        self.assertEqual(run.main(["check"], transport=transport, env=KEYS, out=self.lines.append), 1)
        text = self.output()
        self.assertEqual({c["method"] for c in transport.calls}, {"GET"})
        luna = next(line for line in self.lines if "gpt-6-luna" in line)
        self.assertIn("MODEL NAME NOT FOUND", luna)
        self.assertEqual(text.count(" OK"), 7)
        self.assertIn("web search supported", text)
        self.assertIn("1 of 8 not ready yet.", text)
        self.assertFalse(any(KEYS["GEMINI_API_KEY"] in c["url"] for c in transport.calls))
        self.assert_no_keys_anywhere()

    def test_check_without_keys_sends_nothing(self):
        self.assertEqual(run.main(["check"], transport=Exploding(), env={}, out=self.lines.append), 1)
        self.assertIn("8 of 8 not ready yet.", self.lines[-1])


class TestPromptsAndCosts(unittest.TestCase):
    def test_every_prompt_ends_with_the_citation_request_in_its_language(self):
        spec = run.load_json(run.SPEC_FILE)
        for item in spec["items"]:
            for framing in run.PUBLIC_FRAMINGS:
                prompt, private_id = run.compose_prompt(spec, {}, item["id"], framing)
                lang = "ar" if framing == "neutral_ar" else "en"
                self.assertTrue(prompt.startswith(item["prompts"][framing]))
                self.assertTrue(prompt.endswith(spec["harness_suffix"][lang]))
                self.assertIsNone(private_id)
        arabic, _ = run.compose_prompt(spec, {}, "M01", "neutral_ar")
        self.assertGreater(run.arabic_share(arabic), 0.8)

    def test_arabic_share(self):
        self.assertEqual(run.arabic_share(""), 0.0)
        self.assertEqual(run.arabic_share("hello"), 0.0)
        self.assertEqual(run.arabic_share("مرحبا"), 1.0)
        self.assertAlmostEqual(run.arabic_share("مرحبا hello"), 0.5)

    def test_cost_estimates(self):
        endpoints = {e["id"]: e for e in run.load_models()["endpoints"]}
        haiku = run.estimate_cost(endpoints["anthropic_small"],
                                  {"input_tokens": 1000, "output_tokens": 500, "searches": 2})
        self.assertAlmostEqual(haiku["tokens_usd"], 0.00035)
        self.assertAlmostEqual(haiku["search_usd"], 0.02)
        long_prompt = run.estimate_cost(endpoints["anthropic_small"], {"input_tokens": 200000, "output_tokens": 1000})
        self.assertAlmostEqual(long_prompt["tokens_usd"], 0.1025)
        astra = run.estimate_cost(endpoints["openai_flagship"],
                                  {"input_tokens": 1000, "cached_input_tokens": 400, "output_tokens": 100, "searches": 3})
        self.assertAlmostEqual(astra["tokens_usd"], 0.00896)
        self.assertIsNone(astra["search_usd"])
        self.assertEqual(astra["searches_unpriced"], 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
